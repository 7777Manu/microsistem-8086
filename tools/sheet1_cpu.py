"""Plansa 1 - UNITATEA CENTRALA (8086 + 8284A + demultiplexare adrese + buffere date)"""
from eeda import Sheet
import symbols as S

TITLE = "UNITATEA CENTRALA"


def build(meta):
    sh = Sheet("1-unitate-centrala", TITLE, "A3")

    # ---------------------------------------------------------- componente
    u2 = sh.place(S.CLK8284, 200, 150, "U2", "8284A")      # generator de tact
    u1 = sh.place(S.CPU8086, 500, 90, "U1", "8086")        # microprocesor
    # NOTA: coloana de circuite este decalata cu 5 unitati pe verticala fata de
    # randurile de pini ale procesorului, ca niciun capat de fir sa nu cada pe
    # un alt fir (altfel ar aparea scurtcircuite in schema).
    u3 = sh.place(S.LS373, 1100, 65, "U3", "74LS373")      # A0 - A7
    u4 = sh.place(S.LS373, 1100, 245, "U4", "74LS373")     # A8 - A15
    u5 = sh.place(S.LS373, 1100, 425, "U5", "74LS373")     # A16-A19, BHE#
    u6 = sh.place(S.LS245, 1100, 605, "U6", "74LS245")     # D0 - D7
    u7 = sh.place(S.LS245, 1100, 785, "U7", "74LS245")     # D8 - D15

    sh.place(S.XTAL, 248, 55, "Q1", "15 MHz")
    c1 = sh.place(S.C_V, 165, 110, "C1", "20pF")
    c2 = sh.place(S.C_V, 335, 110, "C2", "20pF")
    r1 = sh.place(S.R_V, 93, 420, "R1", "10k")
    c3 = sh.place(S.C_V, 145, 500, "C3", "10uF")
    sw1 = sh.place(S.SW_PUSH, 210, 462, "SW1", "RESET")

    # ------------------------------------------------- oscilator cu cuart
    sh.wire("X1", u2.p("X1"), (240, 70))
    sh.wire("X2", u2.p("X2"), (290, 70))
    sh.wire("X1", (240, 100), (180, 100), c1.p(1))
    sh.wire("GND", c1.p(2), (180, 160))
    sh.netlabel(180, 160, "GND", "middle", dy=12)
    sh.wire("X2", (290, 100), (350, 100), c2.p(1))
    sh.wire("GND", c2.p(2), (350, 160))
    sh.netlabel(350, 160, "GND", "middle", dy=12)

    # ----------------------------------------------- circuitul de RESET
    sh.wire("RESIN", u2.p("RES#"), (40, 180), (40, 480), (200, 480))
    sh.wire("VCC", r1.p(1), (100, 380))
    sh.netlabel(100, 380, "VCC", "middle", dy=-10)
    sh.wire("RESIN", r1.p(2), (100, 480))
    sh.wire("RESIN", (160, 480), c3.p(1))
    sh.wire("GND", c3.p(2), (160, 560))
    sh.netlabel(160, 560, "GND", "middle", dy=12)
    sh.wire("GND", sw1.p(2), (320, 480), (320, 550))
    sh.netlabel(320, 550, "GND", "middle", dy=12)

    # --------------------------------------------- 8284A: intrari fixate
    for pin, net in [("F/C#", "GND"), ("EFI", "GND"), ("CSYNC", "GND"),
                     ("ASYNC#", "VCC"), ("RDY1", "VCC"), ("AEN1#", "GND"),
                     ("RDY2", "GND"), ("AEN2#", "VCC")]:
        x, y = u2.p(pin)
        sh.wire(net, (x, y), (x - 20, y))
        sh.netlabel(x - 20, y, net, "end", dx=-6, dy=0)
    for pin, net in [("VCC", "VCC"), ("GND", "GND")]:
        x, y = u2.p(pin)
        sh.wire(net, (x, y), (x, y + 20))
        sh.netlabel(x, y + 20, net, "middle", dy=12)

    # ------------------------------------------ 8284A -> 8086 (tact/reset)
    sh.wire("RESET", u2.p("RESET"), (360, 180), (360, 140), u1.p("RESET"))
    sh.wire("RESET", (360, 180), (360, 290))
    sh.netlabel(360, 290, "RESET", "start", dx=6)
    sh.wire("CLK", u2.p("CLK"), (390, 210), (390, 120), u1.p("CLK"))
    sh.wire("READY", u2.p("READY"), (410, 310), (410, 160), u1.p("READY"))
    sh.wire("PCLK", u2.p("PCLK"), (380, 230), (380, 340))
    sh.netlabel(380, 340, "PCLK", "start", dx=6)

    # ------------------------------------- 8086: intrari fixate / alimentare
    for pin, net in [("MN/MX#", "VCC"), ("NMI", "GND"), ("INTR", "GND"),
                     ("TEST#", "GND"), ("HOLD", "GND"),
                     ("VCC", "VCC"), ("GND1", "GND"), ("GND2", "GND")]:
        x, y = u1.p(pin)
        sh.wire(net, (x, y), (x - 20, y))
        sh.netlabel(x - 20, y, net, "end", dx=-6, dy=0)

    # --------------------------------------------- magistrala AD0 .. AD15
    for k in range(16):
        net = f"AD{k}"
        xc = 780 + 10 * k
        src = u1.p(f"AD{k}")
        if k < 8:
            lat = u3.p(f"D{k + 1}")
            buf = u6.p(f"A{k + 1}")
        else:
            lat = u4.p(f"D{k - 7}")
            buf = u7.p(f"A{k - 7}")
        sh.wire(net, src, (xc, src[1]))                      # iesire procesor
        sh.wire(net, (xc, src[1]), (xc, buf[1]))             # canal vertical
        sh.wire(net, (xc, lat[1]), lat)                      # spre latch adrese
        sh.wire(net, (xc, buf[1]), buf)                      # spre buffer date

    # ------------------------------------- A16..A19 + BHE# -> latch-ul U5
    for k, pin in enumerate(["A16", "A17", "A18", "A19", "BHE#"]):
        net = pin + "m"
        xc = 940 + 10 * k
        src = u1.p(pin)
        dst = u5.p(f"D{k + 1}")
        sh.wire(net, src, (xc, src[1]))
        sh.wire(net, (xc, src[1]), (xc, dst[1]))
        sh.wire(net, (xc, dst[1]), dst)

    ys_nc = [u5.p(p)[1] for p in ["D6", "D7", "D8"]]          # intrari nefolosite
    for y in ys_nc:
        sh.wire("GND", (u5.p("D6")[0], y), (1040, y))
    sh.wire("GND", (1040, min(ys_nc)), (1040, max(ys_nc) + 20))
    sh.netlabel(1040, max(ys_nc) + 20, "GND", "middle", dy=12)

    # ------------------------------------------------------- ALE -> LE
    xale = 990
    y_al = u1.p("ALE")[1]
    ys = [u3.p("LE")[1], u4.p("LE")[1], u5.p("LE")[1]]
    sh.wire("ALE", u1.p("ALE"), (xale, y_al))
    sh.wire("ALE", (xale, min(min(ys), y_al)), (xale, max(max(ys), y_al)))
    for y in ys:
        sh.wire("ALE", (xale, y), (u3.p("LE")[0], y))

    for u in (u3, u4, u5):                                   # OC# -> masa
        x, y = u.p("OC#")
        sh.wire("GND", (x, y), (x - 30, y))
        sh.netlabel(x - 30, y, "GND", "end", dx=-6)

    # --------------------------------------- DT/R# si DEN# -> 74LS245
    for pin, xc, dst in [("DT/R#", 1000, "DIR"), ("DEN#", 1010, "OE#")]:
        src = u1.p(pin)
        d6, d7 = u6.p(dst), u7.p(dst)
        sh.wire(pin, src, (xc, src[1]))
        sh.wire(pin, (xc, src[1]), (xc, d7[1]))
        sh.wire(pin, (xc, d6[1]), d6)
        sh.wire(pin, (xc, d7[1]), d7)

    # ------------------------------------ RD#, WR#, M/IO# -> alte planse
    for pin in ["RD#", "WR#", "M/IO#"]:
        x, y = u1.p(pin)
        sh.wire(pin, (x, y), (x + 50, y))
        sh.netlabel(x + 50, y, pin, "start", dx=6)

    # ---------------------------------- iesiri: magistralele de adrese/date
    out = []
    for k in range(8):
        out.append((u3.p(f"Q{k + 1}"), f"A{k}"))
        out.append((u4.p(f"Q{k + 1}"), f"A{k + 8}"))
        out.append((u6.p(f"B{k + 1}"), f"D{k}"))
        out.append((u7.p(f"B{k + 1}"), f"D{k + 8}"))
    for k, nm in enumerate(["A16", "A17", "A18", "A19", "BHE#"]):
        out.append((u5.p(f"Q{k + 1}"), nm))
    for (x, y), nm in out:
        sh.wire(nm, (x, y), (x + 40, y))
        sh.netlabel(x + 40, y, nm, "start", dx=6)

    # pini nefolositi
    for u, pins in [(u1, ["HLDA", "INTA#"]), (u2, ["OSC"]),
                    (u5, ["Q6", "Q7", "Q8"])]:
        for pn in pins:
            x, y = u.p(pn)
            dx = 8 if u.p(pn)[0] > u.x else -8
            sh.text(x + dx, y, "NC", 6, "start" if dx > 0 else "end", "#808080")

    # ----------------------------------------------------------- adnotari
    sh.text(790, 50, "MAGISTRALA MULTIPLEXATA AD0-AD15", 9, "start", "#000080")
    sh.text(1270, 45, "MAGISTRALA DE ADRESE", 9, "start", "#000080")
    sh.text(1270, 585, "MAGISTRALA DE DATE", 9, "start", "#000080")
    notes = [
        "NOTE:",
        "1. Tact: cuart 15 MHz; 8284A imparte la 3 -> CLK = 5 MHz,",
        "   PCLK = 2,5 MHz (tactul interfetei seriale).",
        "2. RESET: grupul R1-C3 mentine RES# in 0 mai mult de 4 perioade",
        "   CLK dupa alimentare; SW1 = reset manual.",
        "3. U3-U5 (74LS373) memoreaza A0-A19 si BHE# pe frontul cazator",
        "   al semnalului ALE (demultiplexarea magistralei AD0-AD15).",
        "4. U6-U7 (74LS245) separa si amplifica magistrala de date:",
        "   DT/R# fixeaza sensul, DEN# valideaza transferul.",
        "5. Mod MINIM (MN/MX# = 1): RD#, WR#, M/IO# sunt date de 8086.",
        "6. '#' in numele unui semnal = semnal activ pe nivel 0.",
        "7. Alimentarea circuitelor 74LSxx nu este figurata: VCC = +5 V",
        "   (pin 20 la DIP-20), GND (pin 10); cate 100 nF de decuplare.",
    ]
    for i, t in enumerate(notes):
        sh.text(60, 640 + i * 20, t, 10 if i == 0 else 8.5, "start")

    sh.frame(TITLE, "", meta["date"], meta["name"], meta["group"], "1 / 5")
    sh.auto_junctions()
    return sh
