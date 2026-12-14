"""Plansa 2 - CONECTAREA MEMORIILOR (128 KB EPROM 27C2048 + 64 KB SRAM 62512)"""
from eeda import Sheet
import symbols as S

TITLE = "CONECTAREA MEMORIILOR"

# canale verticale pentru semnalele de comanda
CH_RD, CH_WR, CH_CSE, CH_CSL, CH_CSH, CH_GNDA = 800, 810, 820, 830, 840, 850
X_ADDR0 = 640          # primul canal de adresa (A1)
X_MEMPIN = 880         # coloana punctelor de conexiune din stanga memoriilor
X_DATA0 = 1100         # primul canal de date (D0)
X_DLAB = 1320          # eticheta magistralei de date


def build(meta):
    sh = Sheet("2-memorie", TITLE, "A3")

    u8 = sh.place(S.EPROM27C2048, 900, 80, "U8", "27C2048")      # EPROM 128 KB
    u9 = sh.place(S.SRAM62512, 900, 410, "U9", "62512 par")      # SRAM D0-D7
    u10 = sh.place(S.SRAM62512, 900, 730, "U10", "62512 impar")  # SRAM D8-D15
    u11 = sh.place(S.LS138, 300, 300, "U11", "74LS138")        # decodificator
    g1 = sh.place(S.gate_or2(1, 2, 3), 520, 315, "U12A", "74LS32")
    g2 = sh.place(S.gate_or2(4, 5, 6), 520, 440, "U12B", "74LS32")
    g3 = sh.place(S.gate_or2(9, 10, 8), 520, 550, "U12C", "74LS32")

    sh.text(900, 50, "EPROM 128 KB (64 K cuvinte x 16 biti)", 9, "start", "#000080")
    sh.text(250, 280, "DECODIFICATOR DE MEMORIE", 9, "start", "#000080")

    # ------------------------------------------------- magistrala de adrese
    # A1..A16 intra din stanga, pe randurile pinilor de adresa ai EPROM-ului
    for k in range(1, 17):
        net = f"A{k}"
        xc = X_ADDR0 + 10 * (k - 1)
        row = u8.p(f"A{k - 1}")[1]          # A1 -> A0 EPROM, ... A16 -> A15 EPROM
        sh.wire(net, (60, row), (X_MEMPIN, row))
        sh.netlabel(60, row, net, "end", dx=-6)
        if k <= 15:                          # A1..A15 merg si la cele doua SRAM-uri
            r9 = u9.p(f"A{k - 1}")[1]
            r10 = u10.p(f"A{k - 1}")[1]
            sh.wire(net, (xc, row), (xc, r10))
            sh.wire(net, (xc, r9), (X_MEMPIN, r9))
            sh.wire(net, (xc, r10), (X_MEMPIN, r10))
        else:                                # A16 merge si la poarta U12A
            sh.wire(net, (xc, row), (xc, 390), (470, 390),
                    (470, g1.p("B")[1]), g1.p("B"))

    # intrarile de adresa nefolosite (jumatatea superioara a capsulelor) -> masa
    gnd_rows = [u8.p("A16")[1], u9.p("A15")[1], u10.p("A15")[1]]
    for r in gnd_rows:
        sh.wire("GND", (X_MEMPIN, r), (CH_GNDA, r))
    sh.wire("GND", (CH_GNDA, min(gnd_rows)), (CH_GNDA, 1000))
    sh.netlabel(CH_GNDA, 1000, "GND", "middle", dy=12)

    # ------------------------------------------------- magistrala de date
    for k in range(16):
        net = f"D{k}"
        xc = X_DATA0 + 10 * k
        row = u8.p(f"Q{k}")[1]
        sh.wire(net, u8.p(f"Q{k}"), (X_DLAB, row))
        sh.netlabel(X_DLAB, row, net, "start", dx=6)
        if k < 8:
            r = u9.p(f"IO{k}")[1]
            ram = u9
        else:
            r = u10.p(f"IO{k - 8}")[1]
            ram = u10
        sh.wire(net, (xc, row), (xc, r))
        sh.wire(net, (xc, r), ram.p(f"IO{k if k < 8 else k - 8}"))

    # --------------------------------------------- decodificatorul 74LS138
    for pin, net, ln in [("A", "A17", 40), ("B", "A18", 70), ("C", "A19", 100),
                         ("G1", "M/IO#", 40), ("G2A#", "GND", 70),
                         ("G2B#", "GND", 100)]:
        x, y = u11.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)
    for pin in ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]:
        x, y = u11.p(pin)
        sh.text(x + 8, y, "NC", 6, "start", "#808080")

    # Y7# = selectie EPROM (A19 A18 A17 = 111 -> E0000h ... FFFFFh)
    y7 = u11.p("Y7")
    sh.wire("CSEPROM#", y7, (CH_CSE, y7[1]))
    sh.wire("CSEPROM#", (CH_CSE, y7[1]), (CH_CSE, u8.p("E")[1]))
    sh.wire("CSEPROM#", (CH_CSE, u8.p("E")[1]), u8.p("E"))

    # Y0# + A16 -> SELSRAM# (00000h ... 0FFFFh)
    y0 = u11.p("Y0")
    sh.wire("Y0#", y0, g1.p("A"))
    sh.wire("SELSRAM#", g1.p("Y"), (620, g1.p("Y")[1]), (620, 660), (460, 660),
            (460, g2.p("A")[1]), g2.p("A"))
    sh.wire("SELSRAM#", (460, g2.p("A")[1]), (460, g3.p("A")[1]), g3.p("A"))

    # A0 si BHE# selecteaza octetul par / impar
    for g, net in [(g2, "A0"), (g3, "BHE#")]:
        x, y = g.p("B")
        sh.wire(net, (x, y), (x - 110, y))
        sh.netlabel(x - 110, y, net, "end", dx=-6)

    # iesirile portilor -> CS# ale memoriilor
    sh.wire("CSL#", g2.p("Y"), (CH_CSL, g2.p("Y")[1]), (CH_CSL, u9.p("CS")[1]),
            u9.p("CS"))
    sh.wire("CSH#", g3.p("Y"), (CH_CSH, g3.p("Y")[1]), (CH_CSH, u10.p("CS")[1]),
            u10.p("CS"))

    # ------------------------------------------------ RD# si WR# (comenzi)
    rd_rows = [u8.p("G")[1], u9.p("OE")[1], u10.p("OE")[1]]
    sh.wire("RD#", (CH_RD, 50), (CH_RD, max(rd_rows)))
    sh.netlabel(CH_RD, 50, "RD#", "middle", dy=-10)
    for r in rd_rows:
        sh.wire("RD#", (CH_RD, r), (X_MEMPIN, r))
    wr_rows = [u9.p("WE")[1], u10.p("WE")[1]]
    sh.wire("WR#", (CH_WR, 90), (CH_WR, max(wr_rows)))
    sh.netlabel(CH_WR, 90, "WR#", "middle", dy=-10)
    for r in wr_rows:
        sh.wire("WR#", (CH_WR, r), (X_MEMPIN, r))

    # ------------------------------------------------------- alimentare
    vpp = u8.p("VPP")
    vcc8 = u8.p("VCC")
    sh.wire("VCC", vpp, (870, vpp[1]), (870, vpp[1] + 30), (vcc8[0], vpp[1] + 30),
            vcc8)
    for u in (u8, u9, u10):
        for pin, net in [("VCC", "VCC"), ("VSS", "GND")]:
            x, y = u.p(pin)
            sh.wire(net, (x, y), (x, y + 20))
            sh.netlabel(x, y + 20, net, "middle", dy=12)

    # ------------------------------------------------ harta de memorie
    tx, ty = 150, 700
    sh.text(tx, ty, "HARTA DE MEMORIE", 10, "start", "#000080")
    rows = [
        ("Zona", "Adrese", "Capacitate", "Selectie"),
        ("SRAM", "00000h - 0FFFFh", "64 KB", "Y0# + A16 = 0"),
        ("EPROM", "E0000h - FFFFFh", "128 KB", "Y7# = 0 (A19A18A17 = 111)"),
    ]
    cw = [90, 160, 100, 220]
    for i, r in enumerate(rows):
        yy = ty + 20 + i * 26
        xx = tx
        for j, c in enumerate(r):
            sh.rect(xx, yy, cw[j], 26)
            sh.text(xx + 6, yy + 13, c, 8 if i else 8, "start")
            xx += cw[j]

    notes = [
        "NOTE:",
        "1. 27C2048 = 128 K x 16 biti. Se foloseste jumatatea inferioara (A16 = 0),",
        "   adica 64 K cuvinte = 128 KB, intervalul E0000h - FFFFFh.",
        "2. 62512 = 64 K x 8 biti. Din fiecare capsula se foloseste jumatatea",
        "   inferioara (A15 = 0): 2 x 32 KB = 64 KB, intervalul 00000h - 0FFFFh.",
        "3. Memoria SRAM este organizata pe doi octeti: U9 (par) este selectat cu",
        "   A0 = 0, U10 (impar) cu BHE# = 0; astfel 8086 poate scrie si un singur",
        "   octet, si un cuvant de 16 biti.",
        "4. EPROM-ul fiind numai pentru citire, nu are nevoie de selectie pe octet:",
        "   se citeste intotdeauna cuvantul, iar 8086 ia octetul cerut.",
        "5. SELSRAM# = Y0# + A16 ; CSL# = SELSRAM# + A0 ; CSH# = SELSRAM# + BHE#.",
        "6. M/IO# = 1 valideaza decodificatorul (ciclu de memorie).",
        "7. U12 = 74LS32 (4 porti SAU); poarta a patra, U12D (pinii 11, 12, 13),",
        "   este nefolosita - intrarile ei se leaga la masa.",
        "8. Alimentarea: VCC = +5 V, GND la fiecare capsula, cu 100 nF de decuplare.",
    ]
    for i, t in enumerate(notes):
        sh.text(tx, 825 + i * 20, t, 10 if i == 0 else 8.5, "start")

    sh.frame(TITLE, "", meta["date"], meta["name"], meta["group"], "2 / 5")
    sh.auto_junctions()
    return sh
