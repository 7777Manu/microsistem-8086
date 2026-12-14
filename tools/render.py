"""
render.py - randare proprie a planselor: PDF vectorial (A3/A4) si PNG raster
(pentru verificare vizuala, fara dependinte externe).
"""
from __future__ import annotations

import zlib
import struct

# latimi Helvetica (1/1000 em) pentru ASCII 32..126
_HW = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333,
       278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278,
       584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278,
       500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944,
       667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556,
       278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500,
       278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584]


def text_width(s, size_pt):
    w = 0
    for ch in s:
        o = ord(ch)
        w += _HW[o - 32] if 32 <= o <= 126 else 556
    return w / 1000.0 * size_pt


# --------------------------------------------------------------------- PDF --
def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in "()\\":
            out.append("\\" + ch)
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append("?")
    return "".join(out)


def _page_stream(prims, h_pt, k=0.72):
    """k = pt / unitate (0.01 inch = 0.72 pt)"""
    def X(v):
        return v * k

    def Y(v):
        return h_pt - v * k

    buf = ["0.6 w", "1 J", "1 j"]
    cur = None
    for p in prims:
        col = p.get("color") or p.get("stroke") or "#000000"
        r, g, b = (int(col[1:3], 16) / 255, int(col[3:5], 16) / 255,
                   int(col[5:7], 16) / 255)
        if p["t"] == "line":
            if cur != (r, g, b):
                buf.append(f"{r:.3f} {g:.3f} {b:.3f} RG")
                cur = (r, g, b)
            pts = p["pts"]
            buf.append(f"{X(pts[0][0]):.2f} {Y(pts[0][1]):.2f} m")
            for x, y in pts[1:]:
                buf.append(f"{X(x):.2f} {Y(y):.2f} l")
            buf.append("S")
        elif p["t"] == "rect":
            if cur != (r, g, b):
                buf.append(f"{r:.3f} {g:.3f} {b:.3f} RG")
                cur = (r, g, b)
            buf.append(f"{X(p['x']):.2f} {Y(p['y'] + p['h']):.2f} "
                       f"{p['w'] * k:.2f} {p['h'] * k:.2f} re S")
        elif p["t"] in ("dot", "circ"):
            rr = p["r"] * k
            cx, cy = X(p["x"]), Y(p["y"])
            c = 0.5523 * rr
            buf.append(f"{r:.3f} {g:.3f} {b:.3f} RG")
            buf.append(f"{r:.3f} {g:.3f} {b:.3f} rg")
            cur = None
            buf.append(f"{cx + rr:.2f} {cy:.2f} m")
            buf.append(f"{cx + rr:.2f} {cy + c:.2f} {cx + c:.2f} {cy + rr:.2f} {cx:.2f} {cy + rr:.2f} c")
            buf.append(f"{cx - c:.2f} {cy + rr:.2f} {cx - rr:.2f} {cy + c:.2f} {cx - rr:.2f} {cy:.2f} c")
            buf.append(f"{cx - rr:.2f} {cy - c:.2f} {cx - c:.2f} {cy - rr:.2f} {cx:.2f} {cy - rr:.2f} c")
            buf.append(f"{cx + c:.2f} {cy - rr:.2f} {cx + rr:.2f} {cy - c:.2f} {cx + rr:.2f} {cy:.2f} c")
            buf.append("f" if p["t"] == "dot" else "S")
            buf.append("0 0 0 rg")
        elif p["t"] == "text":
            size = p["size"] * k * 1.3889  # pt EasyEDA -> pt reali
            w = text_width(p["s"], size)
            x = X(p["x"])
            if p["anchor"] == "middle":
                x -= w / 2
            elif p["anchor"] == "end":
                x -= w
            y = Y(p["y"]) - size * 0.36
            buf.append("BT")
            buf.append(f"{r:.3f} {g:.3f} {b:.3f} rg")
            buf.append(f"/F1 {size:.2f} Tf")
            buf.append(f"1 0 0 1 {x:.2f} {y:.2f} Tm")
            buf.append(f"({_esc(p['s'])}) Tj")
            buf.append("ET")
            buf.append("0 0 0 rg")
            cur = None
    return "\n".join(buf)


def write_pdf(path, sheets):
    """sheets: lista de obiecte Sheet (au .prims, .w, .h)"""
    objs = []  # continutul obiectelor, index 1-based

    def add(o):
        objs.append(o)
        return len(objs)

    font_id = None
    page_ids = []
    contents = []
    for sh in sheets:
        w_pt, h_pt = sh.w * 0.72, sh.h * 0.72
        contents.append((w_pt, h_pt, _page_stream(sh.prims, h_pt)))

    # obiecte: 1 catalog, 2 pages, apoi pentru fiecare pagina: page + content, apoi font
    n_pages = len(contents)
    cat_id = 1
    pages_id = 2
    next_id = 3
    page_objs = []
    for i, (w_pt, h_pt, stream) in enumerate(contents):
        pid = next_id
        cid = next_id + 1
        next_id += 2
        page_ids.append(pid)
        page_objs.append((pid, cid, w_pt, h_pt, stream))
    font_id = next_id

    body = {}
    body[cat_id] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>"
    kids = " ".join(f"{p} 0 R" for p in page_ids)
    body[pages_id] = f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>"
    for pid, cid, w_pt, h_pt, stream in page_objs:
        body[pid] = (f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox "
                     f"[0 0 {w_pt:.2f} {h_pt:.2f}] /Resources << /Font << /F1 "
                     f"{font_id} 0 R >> >> /Contents {cid} 0 R >>")
        data = zlib.compress(stream.encode("latin-1", "replace"))
        body[cid] = ("<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(data),
                     data, "\nendstream")
    body[font_id] = ("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                     "/Encoding /WinAnsiEncoding >>")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for i in sorted(body):
        offsets[i] = len(out)
        out += f"{i} 0 obj\n".encode()
        v = body[i]
        if isinstance(v, tuple):
            out += v[0].encode()
            out += v[1]
            out += v[2].encode()
        else:
            out += v.encode()
        out += b"\nendobj\n"
    xref = len(out)
    mx = max(body) + 1
    out += f"xref\n0 {mx}\n".encode()
    out += b"0000000000 65535 f \n"
    for i in range(1, mx):
        out += f"{offsets.get(i, 0):010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {mx} /Root {cat_id} 0 R >>\nstartxref\n"
            f"{xref}\n%%EOF\n").encode()
    with open(path, "wb") as f:
        f.write(out)


# --------------------------------------------------------------------- PNG --
# font vectorial simplu (cutie 6 x 10, baza la y=10)
F = {
    "A": [[(0, 10), (3, 0), (6, 10)], [(1.2, 6), (4.8, 6)]],
    "B": [[(0, 0), (0, 10)], [(0, 0), (4, 0), (5.5, 1.5), (5.5, 3.5), (4, 5), (0, 5)],
          [(0, 5), (4.3, 5), (6, 6.5), (6, 8.5), (4.3, 10), (0, 10)]],
    "C": [[(6, 2), (4, 0), (2, 0), (0, 2), (0, 8), (2, 10), (4, 10), (6, 8)]],
    "D": [[(0, 0), (0, 10)], [(0, 0), (3, 0), (5.5, 2.5), (5.5, 7.5), (3, 10), (0, 10)]],
    "E": [[(6, 0), (0, 0), (0, 10), (6, 10)], [(0, 5), (4.5, 5)]],
    "F": [[(6, 0), (0, 0), (0, 10)], [(0, 5), (4.5, 5)]],
    "G": [[(6, 2), (4, 0), (2, 0), (0, 2), (0, 8), (2, 10), (4, 10), (6, 8), (6, 5.5), (3.2, 5.5)]],
    "H": [[(0, 0), (0, 10)], [(6, 0), (6, 10)], [(0, 5), (6, 5)]],
    "I": [[(1, 0), (5, 0)], [(3, 0), (3, 10)], [(1, 10), (5, 10)]],
    "J": [[(5, 0), (5, 8), (3.5, 10), (1.5, 10), (0, 8)]],
    "K": [[(0, 0), (0, 10)], [(6, 0), (0.5, 5.5)], [(2, 4), (6, 10)]],
    "L": [[(0, 0), (0, 10), (6, 10)]],
    "M": [[(0, 10), (0, 0), (3, 5), (6, 0), (6, 10)]],
    "N": [[(0, 10), (0, 0), (6, 10), (6, 0)]],
    "O": [[(2, 0), (4, 0), (6, 2), (6, 8), (4, 10), (2, 10), (0, 8), (0, 2), (2, 0)]],
    "P": [[(0, 10), (0, 0), (4, 0), (6, 2), (6, 4), (4, 6), (0, 6)]],
    "Q": [[(2, 0), (4, 0), (6, 2), (6, 8), (4, 10), (2, 10), (0, 8), (0, 2), (2, 0)],
          [(3.5, 7), (6.2, 11)]],
    "R": [[(0, 10), (0, 0), (4, 0), (6, 2), (6, 4), (4, 6), (0, 6)], [(3, 6), (6, 10)]],
    "S": [[(6, 2), (4, 0), (2, 0), (0, 2), (0, 4), (2, 5), (4, 5), (6, 6), (6, 8), (4, 10), (2, 10), (0, 8)]],
    "T": [[(0, 0), (6, 0)], [(3, 0), (3, 10)]],
    "U": [[(0, 0), (0, 8), (2, 10), (4, 10), (6, 8), (6, 0)]],
    "V": [[(0, 0), (3, 10), (6, 0)]],
    "W": [[(0, 0), (1.2, 10), (3, 4.5), (4.8, 10), (6, 0)]],
    "X": [[(0, 0), (6, 10)], [(6, 0), (0, 10)]],
    "Y": [[(0, 0), (3, 5), (6, 0)], [(3, 5), (3, 10)]],
    "Z": [[(0, 0), (6, 0), (0, 10), (6, 10)]],
    "0": [[(2, 0), (4, 0), (6, 2), (6, 8), (4, 10), (2, 10), (0, 8), (0, 2), (2, 0)],
          [(1, 8.5), (5, 1.5)]],
    "1": [[(1, 2), (3, 0), (3, 10)], [(1, 10), (5, 10)]],
    "2": [[(0, 2), (2, 0), (4, 0), (6, 2), (6, 4), (0, 10), (6, 10)]],
    "3": [[(0, 0), (6, 0), (3, 4.5)], [(3, 4.5), (5, 4.5), (6, 6), (6, 8.5), (4, 10), (2, 10), (0, 8.5)]],
    "4": [[(4.5, 10), (4.5, 0), (0, 7), (6, 7)]],
    "5": [[(6, 0), (0, 0), (0, 4.5), (4, 4.5), (6, 6), (6, 8.5), (4, 10), (2, 10), (0, 9)]],
    "6": [[(5, 0), (2, 0), (0, 3), (0, 8), (2, 10), (4, 10), (6, 8), (6, 6.5), (4, 5), (1, 5), (0, 6)]],
    "7": [[(0, 0), (6, 0), (2.5, 10)]],
    "8": [[(2, 5), (0, 3.5), (0, 1.5), (2, 0), (4, 0), (6, 1.5), (6, 3.5), (4, 5), (2, 5)],
          [(2, 5), (0, 6.5), (0, 8.5), (2, 10), (4, 10), (6, 8.5), (6, 6.5), (4, 5)]],
    "9": [[(1, 10), (4, 10), (6, 7), (6, 2), (4, 0), (2, 0), (0, 2), (0, 3.5), (2, 5), (5, 5), (6, 4)]],
    " ": [],
    "-": [[(1, 5.5), (5, 5.5)]],
    "_": [[(0, 10), (6, 10)]],
    "+": [[(1, 5.5), (5, 5.5)], [(3, 3.5), (3, 7.5)]],
    "/": [[(0, 10), (6, 0)]],
    "\\": [[(0, 0), (6, 10)]],
    "#": [[(1.5, 1), (0.8, 9)], [(4.2, 1), (3.5, 9)], [(0, 4), (5.5, 4)], [(0, 7), (5.5, 7)]],
    ".": [[(2.6, 9.4), (3.4, 9.4), (3.4, 10), (2.6, 10), (2.6, 9.4)]],
    ",": [[(3.4, 9), (2.4, 11.5)]],
    ":": [[(2.8, 3.4), (3.4, 3.4)], [(2.8, 7.4), (3.4, 7.4)]],
    ";": [[(2.8, 3.4), (3.4, 3.4)], [(3.4, 7.4), (2.4, 9.5)]],
    "(": [[(4.5, 0), (2, 3), (2, 7), (4.5, 10)]],
    ")": [[(1.5, 0), (4, 3), (4, 7), (1.5, 10)]],
    "[": [[(4.5, 0), (2, 0), (2, 10), (4.5, 10)]],
    "]": [[(1.5, 0), (4, 0), (4, 10), (1.5, 10)]],
    "~": [[(0, 5.6), (1.5, 4.2), (3, 5.6), (4.5, 4.2)]],
    "*": [[(3, 2), (3, 7)], [(0.8, 3), (5.2, 6)], [(5.2, 3), (0.8, 6)]],
    "=": [[(0.5, 4), (5.5, 4)], [(0.5, 7), (5.5, 7)]],
    "<": [[(5, 2), (1, 5.5), (5, 9)]],
    ">": [[(1, 2), (5, 5.5), (1, 9)]],
    "!": [[(3, 0), (3, 7)], [(3, 9.4), (3, 10)]],
    "?": [[(0.5, 2), (2, 0), (4, 0), (5.5, 2), (5.5, 3.5), (3, 6), (3, 7)], [(3, 9.4), (3, 10)]],
    "%": [[(0, 10), (6, 0)], [(0.3, 0.5), (1.8, 0.5), (1.8, 2.5), (0.3, 2.5), (0.3, 0.5)],
          [(4.2, 7.5), (5.7, 7.5), (5.7, 9.5), (4.2, 9.5), (4.2, 7.5)]],
    "&": [[(6, 10), (1.5, 4), (1.5, 2), (3, 0.5), (4.3, 2), (0.5, 7), (1, 9.5), (3.5, 10), (6, 7)]],
    "'": [[(3, 0), (3, 3)]],
    '"': [[(2, 0), (2, 3)], [(4, 0), (4, 3)]],
    "|": [[(3, 0), (3, 10)]],
    "@": [[(5, 7), (3, 7), (2.5, 5), (4, 4), (5, 5), (5, 7), (6, 6), (6, 3), (4, 0), (2, 0), (0, 2), (0, 8), (2, 10), (5, 10)]],
    "$": [[(5.5, 2), (4, 0.8), (2, 0.8), (0.5, 2), (0.5, 4), (2, 5), (4, 5), (5.5, 6), (5.5, 8), (4, 9.2), (2, 9.2), (0.5, 8)], [(3, 0), (3, 10)]],
}
_LOW = {"a": "A", "b": "B", "c": "C", "d": "D", "e": "E", "f": "F", "g": "G",
        "h": "H", "i": "I", "j": "J", "k": "K", "l": "L", "m": "M", "n": "N",
        "o": "O", "p": "P", "q": "Q", "r": "R", "s": "S", "t": "T", "u": "U",
        "v": "V", "w": "W", "x": "X", "y": "Y", "z": "Z",
        "ă": "A", "â": "A", "î": "I", "ș": "S", "ț": "T", "Ă": "A", "Â": "A",
        "Î": "I", "Ș": "S", "Ț": "T", "≥": "=", "°": "O"}


class Raster:
    def __init__(self, w, h, scale=1.0, bg=(255, 255, 255)):
        self.W = int(w * scale)
        self.H = int(h * scale)
        self.s = scale
        self.buf = bytearray(bg * (self.W * self.H))

    def px(self, x, y, c):
        if 0 <= x < self.W and 0 <= y < self.H:
            i = (y * self.W + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def line(self, x0, y0, x1, y1, c, lw=1):
        x0, y0, x1, y1 = (int(round(x0 * self.s)), int(round(y0 * self.s)),
                          int(round(x1 * self.s)), int(round(y1 * self.s)))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(lw):
                for oy in range(lw):
                    self.px(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        cx, cy, r = cx * self.s, cy * self.s, max(1, r * self.s)
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.px(x, y, c)

    def circle(self, cx, cy, r, c):
        import math
        n = max(8, int(r * self.s * 4))
        pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
               for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], c)

    def text(self, x, y, s, size, anchor, c):
        # size = pt EasyEDA -> inaltime in unitati
        hgt = size * 1.3889
        sc = hgt / 10.0
        adv = 7.0 * sc
        total = len(s) * adv
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        y0 = y - hgt * 0.5
        for ch in s:
            g = F.get(ch) or F.get(_LOW.get(ch, ""), None)
            if g:
                for poly in g:
                    for a, b in zip(poly, poly[1:]):
                        self.line(x + a[0] * sc, y0 + a[1] * sc,
                                  x + b[0] * sc, y0 + b[1] * sc, c)
            x += adv

    def png(self, path):
        raw = bytearray()
        stride = self.W * 3
        for y in range(self.H):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 6)

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.W, self.H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)


def _rgb(col):
    return (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16))


def write_png(path, sheet, scale=1.4, crop=None):
    """crop = (x, y, w, h) in unitati, pentru detalii"""
    if crop:
        cx, cy, cw, ch = crop
    else:
        cx, cy, cw, ch = 0, 0, sheet.w, sheet.h
    r = Raster(cw, ch, scale)
    for p in sheet.prims:
        col = _rgb(p.get("color") or p.get("stroke") or "#000000")
        if p["t"] == "line":
            for a, b in zip(p["pts"], p["pts"][1:]):
                r.line(a[0] - cx, a[1] - cy, b[0] - cx, b[1] - cy, col)
        elif p["t"] == "rect":
            x, y, w, h = p["x"] - cx, p["y"] - cy, p["w"], p["h"]
            r.line(x, y, x + w, y, col)
            r.line(x + w, y, x + w, y + h, col)
            r.line(x + w, y + h, x, y + h, col)
            r.line(x, y + h, x, y, col)
        elif p["t"] == "dot":
            r.disc(p["x"] - cx, p["y"] - cy, p["r"], col)
        elif p["t"] == "circ":
            r.circle(p["x"] - cx, p["y"] - cy, p["r"], col)
        elif p["t"] == "text":
            r.text(p["x"] - cx, p["y"] - cy, p["s"], p["size"], p["anchor"], col)
    r.png(path)
