"""Plansa 3 - INTERFATA SERIALA (8251A) SI DECODIFICAREA ADRESELOR DE I/O"""
from eeda import Sheet
import symbols as S

TITLE = "INTERFATA SERIALA SI DECODIFICAREA I/O"


def build(meta):
    sh = Sheet("3-interfata-seriala", TITLE, "A3")
    sh.globals = {"PCLK", "A7", "A2", "A1", "RD#", "WR#", "RESET", "M/IO#"}

    # ------------------------------------------------------- componente
    u13 = sh.place(S.USART8251, 820, 80, "U13", "8251A")
    u15 = sh.place(S.MAX232, 1150, 140, "U15", "MAX232")
    j1 = sh.place(S.DB9, 1480, 180, "J1", "DB9-F")
    u21 = sh.place(S.LS393, 1250, 540, "U21", "74LS393")

    # logica de decodificare
    inv = []
    for k, (a, y) in enumerate([(1, 2), (3, 4), (5, 6), (9, 8), (11, 10), (13, 12)]):
        inv.append(S.inverter(a, y))
    u18a = sh.place(inv[0], 100, 620, "U18A", "74LS04")
    u18b = sh.place(inv[1], 100, 700, "U18B", "74LS04")
    u18c = sh.place(inv[2], 100, 780, "U18C", "74LS04")
    u18d = sh.place(inv[3], 100, 860, "U18D", "74LS04")
    u18e = sh.place(inv[4], 100, 940, "U18E", "74LS04")
    u18f = sh.place(inv[5], 700, 900, "U18F", "74LS04")
    u17 = sh.place(S.LS30, 300, 440, "U17", "74LS30")
    u16 = sh.place(S.LS138, 560, 560, "U16", "74LS138")
    u19a = sh.place(S.gate_or2(1, 2, 3), 300, 820, "U19A", "74LS32")
    u19b = sh.place(S.gate_or2(4, 5, 6), 920, 600, "U19B", "74LS32")
    u19c = sh.place(S.gate_or2(9, 10, 8), 1100, 600, "U19C", "74LS32")
    u19d = sh.place(S.gate_or2(12, 13, 11), 1100, 740, "U19D", "74LS32")
    s1 = sh.place(S.SW_SPDT_L, 780, 620, "S1", "")
    s2 = sh.place(S.SW_SPDT_L, 780, 760, "S2", "")
    r2 = sh.place(S.R_V, 843, 560, "R2", "10k")
    r3 = sh.place(S.R_V, 843, 700, "R3", "10k")

    c4 = sh.place(S.C_H, 1180, 45, "C4", "1uF")
    c5 = sh.place(S.C_H, 1260, 45, "C5", "1uF")
    c6 = sh.place(S.C_V, 1385, 110, "C6", "1uF")
    c7 = sh.place(S.C_V, 1285, 430, "C7", "1uF")

    # --------------------------------------------- magistrala de date D0-D7
    for k in range(8):
        net = f"D{k}"
        xc = 700 + 10 * k
        row = u13.p(f"D{k}")[1]
        ytop = 40 + (k % 4) * 15
        sh.wire(net, (xc, ytop), (xc, row), (u13.p(f"D{k}")[0], row))
        sh.netlabel(xc, ytop, net, "middle", dy=-10)

    # ------------------------------------------- 8251: comenzi si alimentare
    for pin, net, ln in [("C/D#", "A1", 60), ("RD#", "RD#", 80),
                         ("WR#", "WR#", 100), ("CLK", "PCLK", 60),
                         ("RESET", "RESET", 80)]:
        x, y = u13.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)
    for pin, net in [("VCC", "VCC"), ("GND", "GND")]:
        x, y = u13.p(pin)
        sh.wire(net, (x, y), (x, y + 20))
        sh.netlabel(x, y + 20, net, "middle", dy=12)
    for pin in ["TxRDY", "RxRDY", "TxEMPTY", "SYNDET", "DTR#"]:
        x, y = u13.p(pin)
        sh.text(x + 8, y, "NC", 6, "start", "#808080")
    x, y = u13.p("DSR#")
    sh.wire("GND", (x, y), (1110, y))
    sh.netlabel(1110, y, "GND", "start", dx=6)

    # ---------------------------------------------- 8251 <-> MAX232 <-> DB9
    sh.wire("TXD", u13.p("TxD"), (1030, u13.p("TxD")[1]),
            (1030, u15.p("T1IN")[1]), u15.p("T1IN"))
    sh.wire("RXD", u15.p("R1OUT"), (1050, u15.p("R1OUT")[1]),
            (1050, u13.p("RxD")[1]), u13.p("RxD"))
    sh.wire("RTS", u13.p("RTS#"), (1070, u13.p("RTS#")[1]),
            (1070, u15.p("T2IN")[1]), u15.p("T2IN"))
    sh.wire("CTS", u15.p("R2OUT"), (1090, u15.p("R2OUT")[1]),
            (1090, u13.p("CTS#")[1]), u13.p("CTS#"))

    sh.wire("TXD232", u15.p("T1OUT"), (1410, u15.p("T1OUT")[1]),
            (1410, j1.p("TXD")[1]), j1.p("TXD"))
    sh.wire("RXD232", j1.p("RXD"), (1430, j1.p("RXD")[1]),
            (1430, u15.p("R1IN")[1]), u15.p("R1IN"))
    sh.wire("RTS232", u15.p("T2OUT"), (1420, u15.p("T2OUT")[1]),
            (1420, j1.p("RTS")[1]), j1.p("RTS"))
    sh.wire("CTS232", j1.p("CTS"), (1440, j1.p("CTS")[1]),
            (1440, u15.p("R2IN")[1]), u15.p("R2IN"))
    for pin in ["DCD", "DTR", "DSR", "RI"]:
        x, y = j1.p(pin)
        sh.text(x - 8, y, "NC", 6, "end", "#808080")
    for pin in ["GND", "SHLD"]:
        x, y = j1.p(pin)
        sh.wire("GND", (x, y), (x - 60, y))
        sh.netlabel(x - 60, y, "GND", "end", dx=-6)

    # pompa de sarcina a MAX232
    sh.wire("C1P", u15.p("C1+"), c4.p(1))
    sh.wire("C1N", u15.p("C1-"), c4.p(2))
    sh.wire("C2P", u15.p("C2+"), c5.p(1))
    sh.wire("C2N", u15.p("C2-"), c5.p(2))
    sh.wire("V+", u15.p("V+"), (1330, 60), (1400, 60), c6.p(1))
    sh.wire("GND", c6.p(2), (1400, 170))
    sh.netlabel(1400, 170, "GND", "middle", dy=12)
    sh.wire("V-", u15.p("V-"), (1300, u15.p("V-")[1] + 20), c7.p(1))
    sh.wire("GND", c7.p(2), (1300, 490))
    sh.netlabel(1300, 490, "GND", "middle", dy=12)
    for pin, net in [("VCC", "VCC"), ("GND", "GND")]:
        x, y = u15.p(pin)
        sh.wire(net, (x, y), (x, y + 20))
        sh.netlabel(x, y + 20, net, "middle", dy=12)

    # --------------------------------------------- generatorul de tact baud
    x, y = u21.p("CLK")
    sh.wire("PCLK", (x, y), (x - 40, y))
    sh.netlabel(x - 40, y, "PCLK", "end", dx=-6)
    x, y = u21.p("CLR")
    sh.wire("GND", (x, y), (x - 70, y))
    sh.netlabel(x - 70, y, "GND", "end", dx=-6)
    sh.wire("BAUDCLK", u21.p("QD"), (1420, u21.p("QD")[1]), (1420, 430),
            (1010, 430), (1010, 150), u13.p("TxC#"))
    sh.wire("BAUDCLK", (1010, 170), u13.p("RxC#"))
    for pin in ["QA", "QB", "QC"]:
        x, y = u21.p(pin)
        sh.text(x + 8, y, "NC", 6, "start", "#808080")

    # -------------------------------------- conditia generala de adresa I/O
    for u, net in [(u18a, "A15"), (u18b, "A14"), (u18c, "A13"), (u18d, "A12"),
                   (u18e, "M/IO#")]:
        x, y = u.p("A")
        sh.wire(net, (x, y), (x - 20, y))
        sh.netlabel(x - 20, y, net, "end", dx=-6)

    for k, (u, pin, xc) in enumerate([(u18a, "E", 180), (u18b, "F", 200),
                                      (u18c, "G", 220), (u18d, "H", 240)]):
        sy = u.p("Y")[1]
        dy = u17.p(pin)[1]
        sh.wire(f"N{pin}", u.p("Y"), (xc, sy), (xc, dy), u17.p(pin))

    for pin, net, ln in [("A", "A11", 160), ("B", "A6", 130), ("C", "A5", 100),
                         ("D", "A4", 70)]:
        x, y = u17.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)

    # ---------------------------------------------- decodificatorul 74LS138
    sh.wire("GIO#", u17.p("Y"), (500, 540), (500, u16.p("G2A#")[1]),
            u16.p("G2A#"))
    for pin, net, ln in [("A", "A8", 80), ("B", "A9", 110), ("C", "A10", 140)]:
        x, y = u16.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)
    sh.wire("NMIO", u18e.p("Y"), (520, 960), (520, u16.p("G1")[1]), u16.p("G1"))
    for pin, net, ln in [("A", "A3", 20), ("B", "A0", 50)]:
        x, y = u19a.p(pin)
        sh.wire(net, (x, y), (x - ln, y))
        sh.netlabel(x - ln, y, net, "end", dx=-6)
    sh.wire("A30#", u19a.p("Y"), (510, 845), (510, u16.p("G2B#")[1]),
            u16.p("G2B#"))
    for pin in ["Y0", "Y1", "Y6", "Y7"]:
        x, y = u16.p(pin)
        sh.text(x + 8, y, "NC", 6, "start", "#808080")

    # ------------------------------- microcomutatoarele S1 (8251) / S2 (8255)
    for net, dy, xc, sw, swp in [("Y2#", "Y2", 740, s1, "P2"),
                                 ("Y3#", "Y3", 730, s1, "P3"),
                                 ("Y4#", "Y4", 720, s2, "P3"),
                                 ("Y5#", "Y5", 710, s2, "P2")]:
        src = u16.p(dy)
        dst = sw.p(swp)
        sh.wire(net, src, (xc, src[1]), (xc, dst[1]), dst)
    sh.wire("SEL51#", r2.p(2), (850, s1.p("C")[1]), s1.p("C"))
    sh.wire("VCC", r2.p(1), (850, 520))
    sh.netlabel(850, 520, "VCC", "middle", dy=-10)
    sh.wire("SEL55#", r3.p(2), (850, s2.p("C")[1]), s2.p("C"))
    sh.wire("VCC", r3.p(1), (850, 660))
    sh.netlabel(850, 660, "VCC", "middle", dy=-10)

    # ------------------------------------- portile finale de selectie CS#
    sh.wire("SEL51#", (850, s1.p("C")[1]), (880, 650), (880, u19b.p("A")[1]),
            u19b.p("A"))
    sh.wire("A7N", u18f.p("Y"), (890, 920), (890, u19b.p("B")[1]), u19b.p("B"))
    sh.wire("A7", u18f.p("A"), (620, 920))
    sh.netlabel(620, 920, "A7", "end", dx=-6)
    sh.wire("T1", u19b.p("Y"), (1060, u19b.p("Y")[1]), (1060, u19c.p("A")[1]),
            u19c.p("A"))
    x, y = u19c.p("B")
    sh.wire("A2", (x, y), (x - 40, y))
    sh.netlabel(x - 40, y, "A2", "end", dx=-6)
    sh.wire("CS8251#", u19c.p("Y"), (1180, u19c.p("Y")[1]), (1180, 500),
            (790, 500), (790, 260), u13.p("CS#"))

    sh.wire("SEL55#", (850, s2.p("C")[1]), (880, 790), (880, u19d.p("A")[1]),
            u19d.p("A"))
    x, y = u19d.p("B")
    sh.wire("A7", (x, y), (x - 50, y))
    sh.netlabel(x - 50, y, "A7", "end", dx=-6)
    sh.wire("CS8255#", u19d.p("Y"), (1230, u19d.p("Y")[1]))
    sh.netlabel(1230, u19d.p("Y")[1], "CS8255#", "start", dx=6)

    # ------------------------------------------------------------ adnotari
    sh.text(820, 55, "INTERFATA SERIALA", 9, "start", "#000080")
    sh.text(100, 420, "DECODIFICAREA ADRESELOR DE INTRARE/IESIRE", 10, "start",
            "#000080")
    sh.text(760, 595, "S1: 8251", 8, "start", "#000080")
    sh.text(760, 735, "S2: 8255", 8, "start", "#000080")
    sh.text(1250, 515, "TACT BAUD (PCLK / 16)", 9, "start", "#000080")

    tx, ty = 980, 870
    sh.text(tx, ty, "ADRESELE INTERFETELOR", 10, "start", "#000080")
    rows = [("Circuit", "S = poz. 1", "S = poz. 2", "Registre"),
            ("8251A", "0AF0h - 0AF2h", "0BF0h - 0BF2h", "A1 = C/D#"),
            ("8255A", "0D70h - 0D76h", "0C70h - 0C76h", "A2,A1 = A1,A0")]
    cw = [90, 150, 150, 160]
    for i, r in enumerate(rows):
        yy = ty + 20 + i * 26
        xx = tx
        for jj, c in enumerate(r):
            sh.rect(xx, yy, cw[jj], 26)
            sh.text(xx + 6, yy + 13, c, 8, "start")
            xx += cw[jj]

    notes = [
        "NOTE:",
        "1. Validarea generala a zonei de I/O: U17 (74LS30) da 0 cand",
        "   A15..A12 = 0, A11 = 1 si A6 = A5 = A4 = 1; U19A adauga",
        "   conditia A3 = 0 si A0 = 0 (porturi la adrese pare).",
        "2. U16 decodifica A10, A9, A8: Y2 = 0A--h, Y3 = 0B--h,",
        "   Y4 = 0C--h, Y5 = 0D--h; M/IO# = 0 valideaza decodificatorul.",
        "3. S1 alege 0AF0h (poz. 1-2, A8 = 0) sau 0BF0h (poz. 1-3, A8 = 1).",
        "   S2 alege 0D70h (poz. 1-2, A8 = 1) sau 0C70h (poz. 1-3, A8 = 0).",
        "   R2, R3 = rezistente de ridicare pe nodul comun al comutatorului.",
        "4. CS8251# = SEL51# + A7# + A2 ; CS8255# = SEL55# + A7.",
        "5. Tact baud: PCLK (2,5 MHz) / 16 = 156,25 kHz; cu factorul 16",
        "   programat in 8251 rezulta 9766 bauzi (eroare 1,7% fata de 9600),",
        "   iar cu factorul 64 rezulta 2441 bauzi (fata de 2400).",
        "6. C4, C5, C6, C7 = 1 uF (pompa de sarcina a MAX232).",
        "7. Alimentare: VCC = +5 V si GND la toate capsulele, 100 nF decuplare.",
    ]
    for i, t in enumerate(notes):
        sh.text(60, 60 + i * 20, t, 10 if i == 0 else 8.5, "start")

    sh.frame(TITLE, "", meta["date"], meta["name"], meta["group"], "3 / 5")
    sh.auto_junctions()
    return sh
