"""Plansa 5 - AFISAJ CU 7 SEGMENTE, 6 RANGURI (multiplexat)"""
from eeda import Sheet
import symbols as S

TITLE = "MODULUL DE AFISARE CU 6 RANGURI"

SEGS = ["A", "B", "C", "D", "E", "F", "G", "DP"]
DISP_X = [600, 760, 920, 1080, 1240, 1400]
DISP_Y = 560


def build(meta):
    sh = Sheet("5-afisaj", TITLE, "A3")

    u22 = sh.place(S.LS244_20, 300, 150, "U22", "74LS244")
    u24 = sh.place(S.HC238, 200, 700, "U24", "74HC238")
    u25 = sh.place(S.ULN2803, 420, 700, "U25", "ULN2803")
    disp = [sh.place(S.SEG7, x, DISP_Y, f"DS{i + 1}", "7SEG-CC")
            for i, x in enumerate(DISP_X)]

    # ------------------------------------- PA0-PA7 -> driverul de segmente
    for k in range(8):
        x, y = u22.p(f"A{k + 1}")
        sh.wire(f"PA{k}", (x, y), (x - 60, y))
        sh.netlabel(x - 60, y, f"PA{k}", "end", dx=-6)
    for pin, ln in [("1OE#", 40), ("2OE#", 70)]:
        x, y = u22.p(pin)
        sh.wire("GND", (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, "GND", "end", dx=-6)

    # rezistente de limitare + magistrala de segmente spre cele 6 afisaje
    for i, nm in enumerate(SEGS):
        y = u22.p(f"Y{i + 1}")[1]
        r = sh.place(S.R_H, 470, y - 7, f"R{10 + i}", "330",
                     show_value=False)
        sh.wire(f"SG{nm}", u22.p(f"Y{i + 1}"), r.p(1))
        xend = DISP_X[-1] + 5 + 10 * i
        sh.wire(f"SEG{nm}", r.p(2), (xend, y))
        for dx in DISP_X:
            xd = dx + 5 + 10 * i
            sh.wire(f"SEG{nm}", (xd, y), (xd, DISP_Y - 20))

    # --------------------------------- PB0-PB2 -> 74HC238 -> ULN2803 -> catozi
    for k, pin in enumerate(["A", "B", "C"]):
        x, y = u24.p(pin)
        sh.wire(f"PB{k}", (x, y), (x - 60 - 30 * k, y))
        sh.netlabel(x - 60 - 30 * k, y, f"PB{k}", "end", dx=-6)
    x, y = u24.p("G1")
    sh.wire("VCC", (x, y), (x - 40, y))
    sh.netlabel(x - 40, y, "VCC", "end", dx=-6)
    for pin, ln in [("G2A#", 70), ("G2B#", 100)]:
        x, y = u24.p(pin)
        sh.wire("GND", (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, "GND", "end", dx=-6)
    for k in range(6):
        src = u24.p(f"Y{k}")
        dst = u25.p(f"I{k + 1}")
        xc = 390 - 10 * k
        sh.wire(f"SEL{k}", src, (xc, src[1]), (xc, dst[1]), dst)
    for pin in ["Y6", "Y7"]:
        x, y = u24.p(pin)
        sh.text(x + 8, y, "NC", 6, "start", "#808080")
    for pin in ["I7", "I8", "O7", "O8"]:
        x, y = u25.p(pin)
        right = x > u25.x
        sh.text(x + (8 if right else -8), y, "NC", 6,
                "start" if right else "end", "#808080")
    x, y = u25.p("GND")
    sh.wire("GND", (x, y), (x, y + 20))
    sh.netlabel(x, y + 20, "GND", "middle", dy=12)
    x, y = u25.p("COM")
    sh.wire("VCC", (x, y), (x, y + 20))
    sh.netlabel(x, y + 20, "VCC", "middle", dy=12)

    # iesirile de putere -> catozii comuni ai afisajelor
    for j, d in enumerate(disp):
        sh.wire(f"CC{j + 1}", d.p("CC1"), d.p("CC2"))
        src = u25.p(f"O{j + 1}")
        xj = d.p("CC1")[0]
        yc = 880 + 15 * j
        sh.wire(f"CC{j + 1}", src, (570 + 10 * j, src[1]),
                (570 + 10 * j, yc), (xj, yc), d.p("CC1"))

    # ------------------------------------------------------------ adnotari
    sh.text(300, 120, "DRIVER DE SEGMENTE (a, b, c, d, e, f, g, dp)", 9,
            "start", "#000080")
    sh.text(60, 520, "AFISAJ CU 7 SEGMENTE, 6 RANGURI, CATOD COMUN", 9,
            "start", "#000080")
    sh.text(60, 545, "(catozii comuni: pinii 3 si 8 ai fiecarui afisaj)", 8,
            "start", "#808080")
    sh.text(440, 130, "R10 - R17 = 330", 8, "start", "#000080")
    sh.text(200, 670, "SELECTIA RANGULUI", 9, "start", "#000080")

    notes = [
        "NOTE:",
        "1. Afisare multiplexata: pentru fiecare rang se scrie codul celor 8",
        "   segmente in PA, apoi numarul rangului (0-5) in PB0-PB2.",
        "2. U24 (74HC238) are iesiri active pe 1 si activeaza un singur rang;",
        "   U25 (ULN2803) absoarbe curentul catodului comun (pana la 500 mA).",
        "3. R10-R17 = 330 ohm: curent de cca 10 mA / segment (factor de umplere",
        "   1/6, deci cca 1,7 mA mediu - luminozitate buna pentru afisaje de 0,56\").",
        "4. Reimprospatarea: 300-600 intreruperi (sau cicluri) pe secunda,",
        "   adica 50-100 Hz pe rang, ca afisajul sa nu palpaie.",
        "5. Segmentele celor 6 afisaje sunt legate in paralel; numai catodul",
        "   comun selecteaza rangul activ.",
        "6. Pinii 3 si 8 ai fiecarui afisaj sunt catozii comuni (legati impreuna).",
        "7. Alimentare: VCC = +5 V, GND la toate capsulele, 100 nF decuplare.",
    ]
    for i, t in enumerate(notes):
        sh.text(60, 880 + i * 18, t, 10 if i == 0 else 8.5, "start")

    sh.frame(TITLE, "", meta["date"], meta["name"], meta["group"], "5 / 5")
    sh.auto_junctions()
    return sh
