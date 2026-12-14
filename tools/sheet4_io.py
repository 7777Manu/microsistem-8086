"""Plansa 4 - INTERFATA PARALELA (8255A), MINITASTATURA CU 12 TASTE, 6 LED-URI"""
from eeda import Sheet
import symbols as S

TITLE = "INTERFATA PARALELA, TASTATURA SI LED-URI"

COL_X = [1000, 1160, 1320]          # liniile de coloana ale tastaturii
KEY_Y = [700, 760, 820, 880]        # randurile de taste
LED_Y = [420, 460, 500, 540, 580, 620]


def build(meta):
    sh = Sheet("4-interfata-paralela", TITLE, "A3")

    u14 = sh.place(S.PPI8255, 300, 120, "U14", "8255A")

    # ----------------------------------------- magistrala de date si comenzi
    for k in range(8):
        xc = 120 + 10 * k
        row = u14.p(f"D{k}")[1]
        ytop = 40 + (k % 4) * 15
        sh.wire(f"D{k}", (xc, ytop), (xc, row), u14.p(f"D{k}"))
        sh.netlabel(xc, ytop, f"D{k}", "middle", dy=-10)
    for pin, net, ln in [("RD#", "RD#", 60), ("WR#", "WR#", 80),
                         ("CS#", "CS8255#", 100), ("A0", "A1", 60),
                         ("A1", "A2", 80), ("RESET", "RESET", 60)]:
        x, y = u14.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)
    for pin, net in [("VCC", "VCC"), ("GND", "GND")]:
        x, y = u14.p(pin)
        sh.wire(net, (x, y), (x, y + 20))
        sh.netlabel(x, y + 20, net, "middle", dy=12)

    # ----------- PA0-PA7 -> conectorul interfetei paralele J2 si plansa 5
    j2 = sh.place(S.HDR10, 800, 135, "J2", "PARALEL")
    for k in range(8):
        x, y = u14.p(f"PA{k}")
        dst = j2.p(str(k + 1))
        xc = 630 - 10 * k
        sh.wire(f"PA{k}", (x, y), (xc, y), (xc, dst[1]), dst)
        sh.netlabel(700, dst[1], f"PA{k}", "middle", dy=-9)
    # PB7 = strobul interfetei paralele (comun cu LED6)
    x, y = u14.p("PB7")
    sh.wire("PB7", (x, y), (700, y), (700, j2.p("9")[1]), j2.p("9"))
    sh.netlabel(700, j2.p("9")[1], "PB7", "middle", dy=-9)
    sh.text(760, j2.p("9")[1] - 9, "= STROBE#", 7, "start", "#808080")
    sh.wire("GND", j2.p("10"), (740, j2.p("10")[1]))
    sh.netlabel(740, j2.p("10")[1], "GND", "end", dx=-6)
    for k in range(3):
        x, y = u14.p(f"PB{k}")
        sh.wire(f"PB{k}", (x, y), (x + 40 + 30 * k, y))
        sh.netlabel(x + 40 + 30 * k, y, f"PB{k}", "start", dx=6)

    # ------------------------------------------------- cele 6 LED-uri
    for i, (pin, yrow) in enumerate(zip(["PC0", "PC1", "PC2", "PC3", "PB6",
                                         "PB7"], LED_Y)):
        src = u14.p(pin)
        xc = 580 + 10 * i
        led = sh.place(S.LED_HR, 680, yrow - 10, f"LED{i + 1}", "")
        r = sh.place(S.R_H, 760, yrow - 7, f"R{20 + i}", "1k5")
        sh.wire(pin, src, (xc, src[1]), (xc, yrow), led.p("K"))
        sh.wire(f"LA{i + 1}", led.p("A"), r.p(1))
        sh.wire("VCC", r.p(2), (870, yrow))
    sh.wire("VCC", (870, LED_Y[0]), (870, LED_Y[-1]))
    sh.netlabel(870, LED_Y[0], "VCC", "middle", dy=-10)

    # ------------------------------------------- minitastatura (3 x 4 taste)
    for c, xc in enumerate(COL_X):
        sh.wire(f"COL{c}", (xc, 660 + 10 * c), (xc, KEY_Y[-1] + 40))
    for r, yr in enumerate(KEY_Y):
        for c, xc in enumerate(COL_X):
            sw = sh.place(S.SW_PUSH, xc + 10, yr - 18, f"K{r * 3 + c + 1}", "")
            sh.wire(f"COL{c}", (xc, yr), sw.p(1))
            sh.wire(f"ROW{r}", sw.p(2), (xc + 60, yr + 20))
        sh.wire(f"ROW{r}", (900 + 10 * r, yr + 20), (1400 + 50 * r, yr + 20))

    # coloanele <- PB3-PB5
    for c, pin in enumerate(["PB3", "PB4", "PB5"]):
        src = u14.p(pin)
        xch = 640 + 10 * c
        sh.wire(f"COL{c}", src, (xch, src[1]), (xch, 660 + 10 * c),
                (COL_X[c], 660 + 10 * c))
    # liniile -> PC4-PC7, cu rezistente de ridicare
    for r, pin in enumerate(["PC4", "PC5", "PC6", "PC7"]):
        src = u14.p(pin)
        xch = 900 + 10 * r
        sh.wire(f"ROW{r}", src, (xch, src[1]), (xch, KEY_Y[r] + 20))
        rp = sh.place(S.R_V, 1393 + 50 * r, KEY_Y[r] - 40, f"R{30 + r}", "10k")
        sh.wire("VCC", rp.p(1), (1400 + 50 * r, KEY_Y[r] - 80))
        sh.netlabel(1400 + 50 * r, KEY_Y[r] - 80, "VCC", "middle", dy=-10)

    # ------------------------------------------------------------ adnotari
    sh.text(300, 95, "INTERFATA PARALELA 8255A", 9, "start", "#000080")
    sh.text(660, 390, "6 LED-URI", 9, "start", "#000080")
    sh.text(1000, 640, "MINITASTATURA 12 TASTE", 9, "start", "#000080")
    sh.text(620, 115, "PA0-PA7: conectorul paralel J2 si plansa 5 (afisaj)", 8,
            "start", "#808080")
    sh.text(560, 275, "PB0-PB2: spre plansa 5", 8, "start", "#808080")

    notes = [
        "NOTE:",
        "1. Cuvantul de comanda 88h programeaza 8255 in modul 0 cu:",
        "   PA iesire, PB iesire, PC inferior iesire, PC superior intrare.",
        "2. Repartizarea pinilor:",
        "   PA0-PA7 = codul celor 8 segmente (plansa 5);",
        "   PB0-PB2 = codul rangului de afisare (plansa 5);",
        "   PB3-PB5 = coloanele minitastaturii (iesiri);",
        "   PC0-PC3 = LED1-LED4;  PB6, PB7 = LED5, LED6;",
        "   PC4-PC7 = liniile minitastaturii (intrari).",
        "3. LED-urile sunt comandate prin absorbtie de curent: anodul la",
        "   +5 V prin 1,5 k, catodul in pinul portului; nivel 0 = LED aprins.",
        "4. Scanarea tastaturii: se pune pe rand o singura coloana in 0",
        "   (celelalte in 1) si se citeste portul C superior; o tasta apasata",
        "   da 0 pe linia ei. R30-R33 (10 k) mentin liniile in 1 in repaus.",
        "5. Cele 12 contacte: K1-K3 (linia 0), K4-K6 (linia 1),",
        "   K7-K9 (linia 2), K10-K12 (linia 3).",
        "6. J2 = conectorul interfetei paralele: PA0-PA7 (datele) si PB7 ca",
        "   strob STROBE# (acelasi pin comanda si LED6 - impulsul de strob este",
        "   mai scurt de 10 us, deci nu se vede pe LED).",
        "7. Alimentare: VCC = +5 V si GND la toate capsulele, 100 nF decuplare.",
    ]
    for i, t in enumerate(notes):
        sh.text(60, 640 + i * 20, t, 10 if i == 0 else 8.5, "start")

    sh.frame(TITLE, "", meta["date"], meta["name"], meta["group"], "4 / 5")
    sh.auto_junctions()
    return sh
