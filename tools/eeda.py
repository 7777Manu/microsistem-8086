"""
eeda.py - generator de scheme electronice in format EasyEDA (Standard Edition)
+ randare proprie in SVG / PDF / PNG pentru verificare vizuala.

Model:
    Symbol   - definitia unui simbol (corp + pini)
    Sheet    - o plansa (A3/A4): simboluri plasate, fire, jonctiuni, etichete
    Sheet.easyeda_doc() -> dict (dataStr EasyEDA)
    Sheet.svg() / Sheet.pdf_page() / Sheet.png()

Unitati: 1 unitate = 0.01 inch (ca in EasyEDA). Pas pini = 10 unitati.
A3 = 1654 x 1169 unitati, A4 = 1169 x 827 unitati.
"""
from __future__ import annotations

import json
import zlib
import struct
from dataclasses import dataclass, field

# ------------------------------------------------------------------ culori --
C_WIRE = "#008800"
C_PIN = "#880000"
C_BODY = "#880000"
C_TEXT = "#000000"
C_NET = "#000080"
C_PNAME = "#0000FF"
C_FRAME = "#000000"
C_GRAPH = "#880000"

GLOBAL_NETS = {"GND", "VCC", "VDD", "VSS", "+5V"}

PINLEN = 20
GRID = 10

PAPER = {
    "A3": (1654, 1169),
    "A4": (1169, 827),
    "A2": (2339, 1654),
}


def _n(v):
    """numar fara .0 inutil"""
    if isinstance(v, float) and abs(v - round(v)) < 1e-6:
        v = int(round(v))
    return v


# ------------------------------------------------------------------ simbol --
@dataclass
class PinDef:
    num: str
    name: str
    side: str  # 'L','R','T','B'
    off: float  # deplasare pe latura, fata de coltul stanga-sus al corpului
    inv: bool = False  # bula de negare
    clk: bool = False  # triunghi de ceas
    length: float = PINLEN
    show_name: bool = True
    show_num: bool = True
    label: str = ""  # text afisat (daca difera de name)

    @property
    def text(self):
        return self.label or self.name


@dataclass
class Symbol:
    name: str
    w: float
    h: float
    pins: list
    prefix: str = "U"
    package: str = ""
    graphics: list = field(default_factory=list)  # relative la coltul corpului
    body: bool = True
    show_numbers: bool = True
    name_at: str = "top"  # "top" | "bottom" | "none"
    name_dy: float = 0

    def pin(self, key) -> PinDef:
        for p in self.pins:
            if p.name == key:
                return p
        for p in self.pins:
            if p.num == str(key):
                return p
        raise KeyError(f"{self.name}: pinul {key!r} nu exista")


class Inst:
    """Instanta plasata a unui simbol."""

    def __init__(self, sym: Symbol, x: float, y: float, des: str):
        self.sym = sym
        self.x = x
        self.y = y
        self.des = des
        self._pts = {}  # name/num -> (x, y) punct de conexiune

    def p(self, key):
        k = str(key)
        if k in self._pts:
            return self._pts[k]
        raise KeyError(f"{self.des} ({self.sym.name}): pinul {key!r} nu exista")

    # alias scurt
    __call__ = p

    @property
    def box(self):
        return (self.x, self.y, self.sym.w, self.sym.h)


# ------------------------------------------------------------------ plansa --
class Sheet:
    def __init__(self, fname: str, title: str, paper="A3"):
        self.fname = fname
        self.title = title
        self.w, self.h = PAPER[paper]
        self.shapes = []  # stringuri EasyEDA
        self.prims = []  # primitive pentru randare proprie
        self._id = 0
        self.segs = []  # [(x1,y1,x2,y2,net)]
        self.pinpts = []  # [(x,y,ref,net_intent)]
        self.netlabels = []  # [(x,y,name)]
        self.insts = []
        self.notes = []
        self.globals = set()

    # -- utilitare ---------------------------------------------------------
    def gid(self):
        self._id += 1
        return f"gge{self._id}"

    def prim(self, **kw):
        self.prims.append(kw)

    # -- grafica simpla ----------------------------------------------------
    def rect(self, x, y, w, h, stroke=C_FRAME, fill="none", width=1):
        self.shapes.append(
            f"R~{_n(x)}~{_n(y)}~0~0~{_n(w)}~{_n(h)}~{stroke}~{width}~0~{fill}~{self.gid()}~0"
        )
        self.prim(t="rect", x=x, y=y, w=w, h=h, stroke=stroke, fill=fill, lw=width)

    def polyline(self, pts, stroke=C_GRAPH, fill="none", width=1):
        s = " ".join(f"{_n(x)} {_n(y)}" for x, y in pts)
        self.shapes.append(f"PL~{s}~{stroke}~{width}~0~{fill}~{self.gid()}~0")
        self.prim(t="line", pts=list(pts), color=stroke, lw=width)

    def text(self, x, y, s, size=9, anchor="start", color=C_TEXT, baseline="middle"):
        self.shapes.append(
            f"T~L~{_n(x)}~{_n(y)}~0~{color}~Arial~{size}pt~~~~comment~{s}~1~{anchor}~{self.gid()}~0"
        )
        self.prim(t="text", x=x, y=y, s=s, size=size, anchor=anchor, color=color,
                  baseline=baseline)

    # -- fire --------------------------------------------------------------
    def wire(self, net, *pts, color=C_WIRE):
        """Trage un fir (polilinie) apartinand retelei `net`."""
        pts = [(round(float(x)), round(float(y))) for x, y in pts]
        s = " ".join(f"{x} {y}" for x, y in pts)
        self.shapes.append(f"W~{s}~{color}~1~0~none~{self.gid()}~0")
        self.prim(t="line", pts=pts, color=color, lw=1)
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.segs.append((a[0], a[1], b[0], b[1], net))
        return pts

    def junction(self, x, y, color=C_WIRE):
        self.shapes.append(f"J~{_n(x)}~{_n(y)}~2.5~{color}~{self.gid()}~0")
        self.prim(t="dot", x=x, y=y, r=2.5, color=color)

    def netlabel(self, x, y, name, anchor="start", rot=0, color=C_NET, dx=6, dy=-6):
        """Eticheta de retea; punctul (x,y) trebuie sa fie pe fir."""
        self.shapes.append(
            f"N~{_n(x)}~{_n(y)}~{rot}~{color}~{name}~{anchor}~Arial~8pt~~~{self.gid()}~0"
        )
        self.netlabels.append((round(x), round(y), name))
        self.prim(t="text", x=x + dx, y=y + dy, s=name, size=8, anchor=anchor,
                  color=color, baseline="middle")
        self.prim(t="dot", x=x, y=y, r=1.6, color=color)

    # -- plasare simboluri -------------------------------------------------
    def place(self, sym: Symbol, x, y, des, value=None, show_value=True):
        inst = Inst(sym, x, y, des)
        sub = []
        gid = self.gid()
        val = sym.name if value is None else value

        if sym.body:
            sub.append(
                f"R~{_n(x)}~{_n(y)}~0~0~{_n(sym.w)}~{_n(sym.h)}~{C_BODY}~1~0~none~{self.gid()}~0"
            )
            self.prim(t="rect", x=x, y=y, w=sym.w, h=sym.h, stroke=C_BODY,
                      fill="none", lw=1)

        for g in sym.graphics:
            if g[0] == "line":
                pts = [(x + px, y + py) for px, py in g[1]]
                s = " ".join(f"{_n(a)} {_n(b)}" for a, b in pts)
                sub.append(f"PL~{s}~{C_GRAPH}~1~0~none~{self.gid()}~0")
                self.prim(t="line", pts=pts, color=C_GRAPH, lw=1)
            elif g[0] == "poly":  # poligon umplut
                pts = [(x + px, y + py) for px, py in g[1]]
                s = " ".join(f"{_n(a)} {_n(b)}" for a, b in pts)
                sub.append(f"PG~{s}~{C_GRAPH}~1~0~{C_GRAPH}~{self.gid()}~0")
                self.prim(t="line", pts=pts + [pts[0]], color=C_GRAPH, lw=1)
            elif g[0] == "text":
                _, tx, ty, ts, tsize, tanc = g
                sub.append(
                    f"T~L~{_n(x + tx)}~{_n(y + ty)}~0~{C_GRAPH}~Arial~{tsize}pt~~~~comment~{ts}~1~{tanc}~{self.gid()}~0"
                )
                self.prim(t="text", x=x + tx, y=y + ty, s=ts, size=tsize,
                          anchor=tanc, color=C_GRAPH, baseline="middle")

        for p in sym.pins:
            cx, cy, ex, ey = self._pin_geom(x, y, sym, p)
            inst._pts[p.name] = (cx, cy)
            inst._pts[p.num] = (cx, cy)
            sub.append(self._pin_string(cx, cy, ex, ey, p, sym))
            self.pinpts.append((cx, cy, f"{des}.{p.name}", None))

        # nume componenta + valoare
        if sym.name_at in ("inside", "inside-mid", "inside-bottom"):
            if sym.name_at == "inside":
                rows = ((des, y + 11), (val, y + sym.h - 9))
            elif sym.name_at == "inside-bottom":
                rows = ((des, y + sym.h - 11), (val, y + sym.h - 24))
            else:
                rows = ((des, y + sym.h / 2 - 8 + sym.name_dy),
                        (val, y + sym.h / 2 + 7 + sym.name_dy))
            for txt, ty in rows:
                if not txt:
                    continue
                sub.append(
                    f"T~L~{_n(x + sym.w / 2)}~{_n(ty)}~0~{C_NET}~Arial~9pt~~~~comment~{txt}~1~middle~{self.gid()}~0"
                )
                self.prim(t="text", x=x + sym.w / 2, y=ty, s=txt, size=9,
                          anchor="middle", color=C_NET, baseline="middle")
        elif sym.name_at != "none":
            ty = y - 12 + sym.name_dy if sym.name_at == "top" else y + sym.h + 14 + sym.name_dy
            sub.append(
                f"T~L~{_n(x + sym.w / 2)}~{_n(ty)}~0~{C_NET}~Arial~9pt~~~~comment~{des}~1~middle~{self.gid()}~0"
            )
            self.prim(t="text", x=x + sym.w / 2, y=ty, s=des, size=9,
                      anchor="middle", color=C_NET, baseline="middle")
            if show_value and val:
                ty2 = ty - 13 if sym.name_at == "top" else ty + 13
                sub.append(
                    f"T~L~{_n(x + sym.w / 2)}~{_n(ty2)}~0~{C_NET}~Arial~9pt~~~~comment~{val}~1~middle~{self.gid()}~0"
                )
                self.prim(t="text", x=x + sym.w / 2, y=ty2, s=val, size=9,
                          anchor="middle", color=C_NET, baseline="middle")

        bom_name = val if val else sym.name
        attrs = (f"package`{sym.package}`nameDisplay`0`name`{bom_name}`"
                 f"pre`{des}`spicePre`{sym.prefix}`Contributor`PM`")
        head = f"LIB~{_n(x)}~{_n(y)}~{attrs}~~0~{gid}~~~0"
        self.shapes.append("#@$".join([head] + sub))
        self.insts.append(inst)
        return inst

    def _pin_geom(self, x, y, sym, p: PinDef):
        """returneaza (conn_x, conn_y, edge_x, edge_y)"""
        if p.side == "L":
            ex, ey = x, y + p.off
            return ex - p.length, ey, ex, ey
        if p.side == "R":
            ex, ey = x + sym.w, y + p.off
            return ex + p.length, ey, ex, ey
        if p.side == "T":
            ex, ey = x + p.off, y
            return ex, ey - p.length, ex, ey
        ex, ey = x + p.off, y + sym.h
        return ex, ey + p.length, ex, ey

    def _pin_string(self, cx, cy, ex, ey, p: PinDef, sym: Symbol):
        rot = {"L": 0, "R": 180, "T": 90, "B": 270}[p.side]
        if p.side == "L":
            path = f"M {_n(cx)} {_n(cy)} h {_n(p.length)}"
            nx, ny, nanc = ex + 6, ey, "start"
            ux, uy, uanc = ex - 5, ey - 5, "end"
            bub = (ex - 4, ey)
            clk = [(ex, ey - 4), (ex + 7, ey), (ex, ey + 4)]
        elif p.side == "R":
            path = f"M {_n(cx)} {_n(cy)} h {_n(-p.length)}"
            nx, ny, nanc = ex - 6, ey, "end"
            ux, uy, uanc = ex + 5, ey - 5, "start"
            bub = (ex + 4, ey)
            clk = [(ex, ey - 4), (ex - 7, ey), (ex, ey + 4)]
        elif p.side == "T":
            path = f"M {_n(cx)} {_n(cy)} v {_n(p.length)}"
            nx, ny, nanc = ex, ey + 10, "middle"
            ux, uy, uanc = ex + 5, ey - 6, "start"
            bub = (ex, ey - 4)
            clk = [(ex - 4, ey), (ex, ey + 7), (ex + 4, ey)]
        else:
            path = f"M {_n(cx)} {_n(cy)} v {_n(-p.length)}"
            nx, ny, nanc = ex, ey - 10, "middle"
            ux, uy, uanc = ex + 5, ey + 10, "start"
            bub = (ex, ey + 4)
            clk = [(ex - 4, ey), (ex, ey - 7), (ex + 4, ey)]

        show_name = 1 if (p.show_name and p.name and not p.name.startswith("_")) else 0
        show_num = 1 if (p.show_num and sym.show_numbers) else 0
        nm = p.text if show_name else ""

        segs = [
            f"P~show~0~{p.num}~{_n(cx)}~{_n(cy)}~{rot}~{self.gid()}~0",
            f"{_n(cx)}~{_n(cy)}",
            f"{path}~{C_PIN}",
            f"{show_name}~{_n(nx)}~{_n(ny)}~0~{nm}~{nanc}~~7pt",
            f"{show_num}~{_n(ux)}~{_n(uy)}~0~{p.num}~{uanc}~~6pt",
            f"{1 if p.inv else 0}~{_n(bub[0])}~{_n(bub[1])}",
            f"{1 if p.clk else 0}~M {_n(clk[0][0])} {_n(clk[0][1])} L {_n(clk[1][0])} {_n(clk[1][1])} L {_n(clk[2][0])} {_n(clk[2][1])}",
        ]
        # randare proprie
        self.prim(t="line", pts=[(cx, cy), (ex, ey)], color=C_PIN, lw=1)
        if show_name:
            self.prim(t="text", x=nx, y=ny, s=nm, size=7, anchor=nanc,
                      color=C_PNAME, baseline="middle")
        if show_num:
            self.prim(t="text", x=ux, y=uy, s=p.num, size=6, anchor=uanc,
                      color=C_TEXT, baseline="middle")
        if p.inv:
            self.prim(t="circ", x=bub[0], y=bub[1], r=4, color=C_PIN)
        if p.clk:
            self.prim(t="line", pts=clk, color=C_PIN, lw=1)
        return "^^".join(segs)

    # -- cadru + indicator -------------------------------------------------
    def frame(self, title, subtitle="", date="", name="", group="", sheet_no=""):
        m = 20
        self.rect(m, m, self.w - 2 * m, self.h - 2 * m, C_FRAME)
        self.rect(m + 8, m + 8, self.w - 2 * m - 16, self.h - 2 * m - 16, C_FRAME)
        # zone 1..n pe orizontala, A..D pe verticala
        cols = 6 if self.w > 1300 else 4
        rows = 4
        cw = (self.w - 2 * m - 16) / cols
        rh = (self.h - 2 * m - 16) / rows
        for i in range(1, cols):
            xx = m + 8 + i * cw
            self.polyline([(xx, m), (xx, m + 8)], C_FRAME)
            self.polyline([(xx, self.h - m - 8), (xx, self.h - m)], C_FRAME)
        for i in range(cols):
            xx = m + 8 + (i + 0.5) * cw
            self.text(xx, m + 4, str(i + 1), 7, "middle")
            self.text(xx, self.h - m - 4, str(i + 1), 7, "middle")
        for i in range(1, rows):
            yy = m + 8 + i * rh
            self.polyline([(m, yy), (m + 8, yy)], C_FRAME)
            self.polyline([(self.w - m - 8, yy), (self.w - m, yy)], C_FRAME)
        for i in range(rows):
            yy = m + 8 + (i + 0.5) * rh
            self.text(m + 4, yy, "ABCD"[i], 7, "middle")
            self.text(self.w - m - 4, yy, "ABCD"[i], 7, "middle")

        # indicator (title block) dreapta-jos
        bw, bh = 560, 100
        bx, by = self.w - m - 8 - bw, self.h - m - 8 - bh
        self.rect(bx, by, bw, bh, C_FRAME)
        self.polyline([(bx, by + 34), (bx + bw, by + 34)], C_FRAME)
        self.polyline([(bx, by + 66), (bx + bw, by + 66)], C_FRAME)
        for cx in (130, 300, 450):
            self.polyline([(bx + cx, by + 66), (bx + cx, by + bh)], C_FRAME)
        self.polyline([(bx + 90, by + 34), (bx + 90, by + 66)], C_FRAME)
        self.text(bx + 6, by + 12, "UNIVERSITATEA POLITEHNICA", 7, "start")
        self.text(bx + 6, by + 25, "PROIECTAREA CU MICROPROCESOARE", 7, "start")
        self.text(bx + 300, by + 18, "MICROSISTEM CU MICROPROCESORUL 8086", 8, "start")
        self.text(bx + 6, by + 44, "TITLU", 6, "start")
        self.text(bx + 100, by + 52, title.upper(), 11, "start")
        for cx, lab, val in ((0, "DATA", date), (130, "AUTOR", name),
                             (300, "GRUPA", group), (450, "PLANSA", sheet_no)):
            self.text(bx + cx + 6, by + 76, lab, 6, "start")
            self.text(bx + cx + 6, by + 91, val, 8, "start")
        if subtitle:
            self.text(m + 20, m + 24, subtitle, 11, "start")

    # -- verificari --------------------------------------------------------
    def auto_junctions(self):
        """Pune punct de jonctiune acolo unde capatul unui fir atinge alt fir."""
        ends = {}
        for (x1, y1, x2, y2, net) in self.segs:
            ends.setdefault((x1, y1), 0)
            ends[(x1, y1)] += 1
            ends.setdefault((x2, y2), 0)
            ends[(x2, y2)] += 1
        done = set()
        for (px, py), cnt in ends.items():
            touching = 0
            for (x1, y1, x2, y2, net) in self.segs:
                if _on_seg(px, py, x1, y1, x2, y2):
                    touching += 1
            if touching >= 3 and (px, py) not in done:
                done.add((px, py))
                self.junction(px, py)
        return len(done)

    def check(self, verbose=True):
        """Extrage netlista din geometrie si o compara cu intentia (numele retelelor)."""
        parent = {}

        def find(a):
            parent.setdefault(a, a)
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        nodes = set()
        for (x1, y1, x2, y2, net) in self.segs:
            nodes.add((x1, y1))
            nodes.add((x2, y2))
        for (x, y, ref, _n2) in self.pinpts:
            nodes.add((x, y))
        for (x, y, nm) in self.netlabels:
            nodes.add((x, y))
        for nd in nodes:
            find(nd)

        for (x1, y1, x2, y2, net) in self.segs:
            union((x1, y1), (x2, y2))
            for nd in nodes:
                if _on_seg(nd[0], nd[1], x1, y1, x2, y2):
                    union(nd, (x1, y1))

        # grupuri geometrice
        groups = {}
        for nd in nodes:
            groups.setdefault(find(nd), set()).add(nd)

        # nume de retea per grup (din segmente + etichete)
        gnames = {}
        for (x1, y1, x2, y2, net) in self.segs:
            if net:
                gnames.setdefault(find((x1, y1)), set()).add(net)
        for (x, y, nm) in self.netlabels:
            gnames.setdefault(find((x, y)), set()).add(nm)

        problems = []
        for g, names in gnames.items():
            if len(names) > 1:
                pins = sorted(ref for (px, py, ref, _z) in self.pinpts
                              if find((px, py)) == g)
                problems.append(f"SCURT: retelele {sorted(names)} sunt unite "
                                f"(pini: {pins[:8]})")

        # o retea cu acelasi nume trebuie sa fie un singur grup
        byname = {}
        for g, names in gnames.items():
            for nm in names:
                byname.setdefault(nm, []).append(g)
        for nm, gs in byname.items():
            if len(gs) > 1 and nm not in (GLOBAL_NETS | self.globals):
                problems.append(f"RUPT: reteaua {nm} apare in {len(gs)} grupuri separate")

        # pini neconectati
        unconn = []
        for (x, y, ref, _z) in self.pinpts:
            g = find((x, y))
            if len(groups.get(g, ())) <= 1:
                unconn.append(ref)

        if verbose:
            print(f"[{self.fname}] grupuri={len(groups)} retele={len(byname)} "
                  f"pini={len(self.pinpts)} segmente={len(self.segs)}")
            for p in problems:
                print("   !!", p)
            if unconn:
                print(f"   .. pini neconectati ({len(unconn)}): {', '.join(sorted(unconn))}")
        return problems, unconn

    def check_overlaps(self, verbose=True):
        """Semnaleaza simboluri suprapuse si fire care traverseaza corpuri."""
        bad = []
        bs = [(i.x, i.y, i.sym.w, i.sym.h, i.des) for i in self.insts]
        for a in range(len(bs)):
            for b in range(a + 1, len(bs)):
                x1, y1, w1, h1, d1 = bs[a]
                x2, y2, w2, h2, d2 = bs[b]
                if (x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1):
                    bad.append(f"simboluri suprapuse: {d1} / {d2}")
        for (x1, y1, x2, y2, net) in self.segs:
            for (bx, by, bw, bh, des) in bs:
                if _seg_in_box(x1, y1, x2, y2, bx + 2, by + 2, bw - 4, bh - 4):
                    bad.append(f"fir prin corpul {des}: ({x1},{y1})-({x2},{y2}) [{net}]")
        if verbose:
            for b in sorted(set(bad)):
                print("   !!", b)
        return sorted(set(bad))

    # -- iesiri ------------------------------------------------------------
    def easyeda_doc(self):
        return {
            "head": {
                "docType": "1",
                "editorVersion": "6.5.46",
                "newgId": True,
                "c_para": {"Prefix Start": "1"},
                "c_spiceCmd": "null",
                "hasIdFlag": True,
                "x": "0",
                "y": "0",
                "portOfADImportHack": "",
                "importFlag": 0,
                "transformList": "",
            },
            "canvas": f"CA~{self.w}~{self.h}~#FFFFFF~yes~#CCCCCC~5~{self.w}~{self.h}~line~5~pixel~5~0~0",
            "shape": self.shapes,
            "BBox": {"x": 0, "y": 0, "width": self.w, "height": self.h},
            "colors": {},
        }

    def write_easyeda(self, path):
        doc = {"schematics": [{"docType": 1, "title": self.title,
                               "description": "", "dataStr": self.easyeda_doc()}]}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)

    def write_easyeda_raw(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.easyeda_doc(), f, ensure_ascii=False)

    # ---- SVG
    def svg(self):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" '
               f'height="{self.h}" viewBox="0 0 {self.w} {self.h}">',
               '<rect width="100%" height="100%" fill="#ffffff"/>']
        for p in self.prims:
            if p["t"] == "line":
                pts = " ".join(f"{_n(a)},{_n(b)}" for a, b in p["pts"])
                out.append(f'<polyline points="{pts}" fill="none" stroke="{p["color"]}" '
                           f'stroke-width="{p.get("lw", 1)}"/>')
            elif p["t"] == "rect":
                out.append(f'<rect x="{_n(p["x"])}" y="{_n(p["y"])}" width="{_n(p["w"])}" '
                           f'height="{_n(p["h"])}" fill="{p["fill"]}" stroke="{p["stroke"]}" '
                           f'stroke-width="{p.get("lw", 1)}"/>')
            elif p["t"] in ("dot", "circ"):
                fill = p["color"] if p["t"] == "dot" else "none"
                out.append(f'<circle cx="{_n(p["x"])}" cy="{_n(p["y"])}" r="{p["r"]}" '
                           f'fill="{fill}" stroke="{p["color"]}" stroke-width="1"/>')
            elif p["t"] == "text":
                anc = {"start": "start", "middle": "middle", "end": "end"}[p["anchor"]]
                sz = p["size"] * 1.3889
                txt = (p["s"].replace("&", "&amp;").replace("<", "&lt;")
                       .replace(">", "&gt;"))
                out.append(f'<text x="{_n(p["x"])}" y="{_n(p["y"] + sz * 0.35)}" '
                           f'font-family="Arial,Helvetica" font-size="{sz:.1f}" '
                           f'fill="{p["color"]}" text-anchor="{anc}">{txt}</text>')
        out.append("</svg>")
        return "\n".join(out)

    def write_svg(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.svg())


def _on_seg(px, py, x1, y1, x2, y2, eps=0.6):
    """punctul este pe segment (inclusiv capete)?"""
    if abs(x1 - x2) < eps:  # vertical
        if abs(px - x1) > eps:
            return False
        return min(y1, y2) - eps <= py <= max(y1, y2) + eps
    if abs(y1 - y2) < eps:  # orizontal
        if abs(py - y1) > eps:
            return False
        return min(x1, x2) - eps <= px <= max(x1, x2) + eps
    # oblic
    cross = (px - x1) * (y2 - y1) - (py - y1) * (x2 - x1)
    if abs(cross) > eps * max(abs(x2 - x1), abs(y2 - y1), 1):
        return False
    return (min(x1, x2) - eps <= px <= max(x1, x2) + eps
            and min(y1, y2) - eps <= py <= max(y1, y2) + eps)


def _seg_in_box(x1, y1, x2, y2, bx, by, bw, bh):
    """segmentul intra in dreptunghi (verificare simpla pe esantioane)?"""
    n = max(2, int(max(abs(x2 - x1), abs(y2 - y1)) / 5))
    for i in range(n + 1):
        t = i / n
        px = x1 + (x2 - x1) * t
        py = y1 + (y2 - y1) * t
        if bx < px < bx + bw and by < py < by + bh:
            return True
    return False
