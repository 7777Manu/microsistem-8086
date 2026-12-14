"""
symbols.py - biblioteca de simboluri folosita in schemele microsistemului 8086.

Numerele de pini corespund capsulelor DIP standard. Pentru memoriile 27C2048 si
62512 numerele de pini nu sunt afisate (se preiau din catalogul producatorului);
pe schema apar numai numele semnalelor, ca in schemele clasice de microsistem.
Conventie: numele terminat cu '#' = semnal activ pe 0 (bula de negare pe pin).
"""
from eeda import Symbol, PinDef


def P(num, name, side, off, **kw):
    return PinDef(str(num), name, side, off, **kw)


# ----------------------------------------------------------- 8086 ----------
CPU8086 = Symbol(
    name="8086",
    package="DIP-40",
    w=180, h=390,
    name_at="inside",
    pins=[
        # stanga: comenzi / ceas / alimentare
        P(19, "CLK", "L", 30),
        P(21, "RESET", "L", 50),
        P(22, "READY", "L", 70),
        P(33, "MN/MX#", "L", 100, inv=False),
        P(17, "NMI", "L", 130),
        P(18, "INTR", "L", 150),
        P(23, "TEST#", "L", 170, inv=True),
        P(31, "HOLD", "L", 200),
        P(30, "HLDA", "L", 220),
        P(24, "INTA#", "L", 240, inv=True),
        P(40, "VCC", "L", 280),
        P(1, "GND1", "L", 300, label="GND"),
        P(20, "GND2", "L", 320, label="GND"),
        # dreapta: magistrala multiplexata + comenzi
        P(16, "AD0", "R", 20), P(15, "AD1", "R", 30), P(14, "AD2", "R", 40),
        P(13, "AD3", "R", 50), P(12, "AD4", "R", 60), P(11, "AD5", "R", 70),
        P(10, "AD6", "R", 80), P(9, "AD7", "R", 90), P(8, "AD8", "R", 100),
        P(7, "AD9", "R", 110), P(6, "AD10", "R", 120), P(5, "AD11", "R", 130),
        P(4, "AD12", "R", 140), P(3, "AD13", "R", 150), P(2, "AD14", "R", 160),
        P(39, "AD15", "R", 170),
        P(38, "A16", "R", 190), P(37, "A17", "R", 200), P(36, "A18", "R", 210),
        P(35, "A19", "R", 220), P(34, "BHE#", "R", 230, inv=True),
        P(25, "ALE", "R", 250),
        P(32, "RD#", "R", 280, inv=True),
        P(29, "WR#", "R", 300, inv=True),
        P(28, "M/IO#", "R", 320),
        P(27, "DT/R#", "R", 340),
        P(26, "DEN#", "R", 360, inv=True),
    ],
)

# ----------------------------------------------------------- 8284A ---------
CLK8284 = Symbol(
    name="8284A",
    package="DIP-18",
    w=130, h=240,
    name_at="inside-mid",
    pins=[
        P(11, "RES#", "L", 30, inv=True),
        P(13, "F/C#", "L", 70),
        P(14, "EFI", "L", 90),
        P(1, "CSYNC", "L", 110),
        P(15, "ASYNC#", "L", 130, inv=True),
        P(4, "RDY1", "L", 160),
        P(3, "AEN1#", "L", 180, inv=True),
        P(6, "RDY2", "L", 200),
        P(7, "AEN2#", "L", 220, inv=True),
        P(17, "X1", "T", 40),
        P(16, "X2", "T", 90),
        P(10, "RESET", "R", 30),
        P(8, "CLK", "R", 60),
        P(2, "PCLK", "R", 80),
        P(12, "OSC", "R", 100),
        P(5, "READY", "R", 160),
        P(18, "VCC", "B", 30, show_name=False),
        P(9, "GND", "B", 90, show_name=False),
    ],
)

# --------------------------------------------------------- 74LS373 --------
LS373 = Symbol(
    name="74LS373",
    package="DIP-20",
    w=110, h=160,
    name_at="inside",
    pins=[
        P(1, "OC#", "L", 20, inv=True),
        P(11, "LE", "L", 40),
        P(3, "D1", "L", 70), P(4, "D2", "L", 80), P(7, "D3", "L", 90),
        P(8, "D4", "L", 100), P(13, "D5", "L", 110), P(14, "D6", "L", 120),
        P(17, "D7", "L", 130), P(18, "D8", "L", 140),
        P(2, "Q1", "R", 70), P(5, "Q2", "R", 80), P(6, "Q3", "R", 90),
        P(9, "Q4", "R", 100), P(12, "Q5", "R", 110), P(15, "Q6", "R", 120),
        P(16, "Q7", "R", 130), P(19, "Q8", "R", 140),
    ],
)

# --------------------------------------------------------- 74LS245 --------
LS245 = Symbol(
    name="74LS245",
    package="DIP-20",
    w=110, h=160,
    name_at="inside",
    pins=[
        P(1, "DIR", "L", 20),
        P(19, "OE#", "L", 40, inv=True),
        P(2, "A1", "L", 70), P(3, "A2", "L", 80), P(4, "A3", "L", 90),
        P(5, "A4", "L", 100), P(6, "A5", "L", 110), P(7, "A6", "L", 120),
        P(8, "A7", "L", 130), P(9, "A8", "L", 140),
        P(18, "B1", "R", 70), P(17, "B2", "R", 80), P(16, "B3", "R", 90),
        P(15, "B4", "R", 100), P(14, "B5", "R", 110), P(13, "B6", "R", 120),
        P(12, "B7", "R", 130), P(11, "B8", "R", 140),
    ],
)

# --------------------------------------------------------- 74LS244 --------
LS244 = Symbol(
    name="74LS244",
    package="DIP-20",
    w=110, h=160,
    name_at="inside",
    pins=[
        P(1, "1OE#", "L", 20, inv=True),
        P(19, "2OE#", "L", 40, inv=True),
        P(2, "A1", "L", 70), P(4, "A2", "L", 80), P(6, "A3", "L", 90),
        P(8, "A4", "L", 100), P(11, "A5", "L", 110), P(13, "A6", "L", 120),
        P(15, "A7", "L", 130), P(17, "A8", "L", 140),
        P(18, "Y1", "R", 70), P(16, "Y2", "R", 80), P(14, "Y3", "R", 90),
        P(12, "Y4", "R", 100), P(9, "Y5", "R", 110), P(7, "Y6", "R", 120),
        P(5, "Y7", "R", 130), P(3, "Y8", "R", 140),
    ],
)

# --------------------------------------------------------- 74LS138 --------
def _dec(name, inv_out=True):
    return Symbol(
        name=name,
        package="DIP-16",
        w=110, h=155,
        name_at="inside",
        pins=[
            P(1, "A", "L", 30), P(2, "B", "L", 40), P(3, "C", "L", 50),
            P(6, "G1", "L", 90),
            P(4, "G2A#", "L", 110, inv=True),
            P(5, "G2B#", "L", 120, inv=True),
            P(15, "Y0", "R", 30, inv=inv_out), P(14, "Y1", "R", 40, inv=inv_out),
            P(13, "Y2", "R", 50, inv=inv_out), P(12, "Y3", "R", 60, inv=inv_out),
            P(11, "Y4", "R", 70, inv=inv_out), P(10, "Y5", "R", 80, inv=inv_out),
            P(9, "Y6", "R", 90, inv=inv_out), P(7, "Y7", "R", 100, inv=inv_out),
        ],
    )


LS138 = _dec("74LS138", True)
HC238 = _dec("74HC238", False)

# ---------------------------------------------------------- 74LS30 -------
LS30 = Symbol(
    name="74LS30",
    package="DIP-14",
    w=80, h=200,
    name_at="inside",
    pins=[
        P(1, "A", "L", 30), P(2, "B", "L", 50), P(3, "C", "L", 70),
        P(4, "D", "L", 90), P(5, "E", "L", 110), P(6, "F", "L", 130),
        P(11, "G", "L", 150), P(12, "H", "L", 170),
        P(8, "Y", "R", 100, inv=True),
    ],
    graphics=[("text", 40, 20, "&", 12, "middle")],
)


# ------------------------------------------------- porti elementare -------
def gate_or2(a, b, y, power=None, name="74LS32"):
    pins = [P(a, "A", "L", 15), P(b, "B", "L", 35), P(y, "Y", "R", 25)]
    if power:
        pins += [P(power[0], "VCC", "B", 15), P(power[1], "GND", "B", 45)]
    return Symbol(name=name, package="DIP-14", w=60, h=50, pins=pins,
                  graphics=[("text", 30, 25, ">=1", 9, "middle")])


def gate_nor2(a, b, y, power=None, name="74LS02"):
    pins = [P(a, "A", "L", 15), P(b, "B", "L", 35), P(y, "Y", "R", 25, inv=True)]
    if power:
        pins += [P(power[0], "VCC", "B", 15), P(power[1], "GND", "B", 45)]
    return Symbol(name=name, package="DIP-14", w=60, h=50, pins=pins,
                  graphics=[("text", 30, 25, ">=1", 9, "middle")])


def gate_and2(a, b, y, power=None, name="74LS08"):
    pins = [P(a, "A", "L", 15), P(b, "B", "L", 35), P(y, "Y", "R", 25)]
    if power:
        pins += [P(power[0], "VCC", "B", 15), P(power[1], "GND", "B", 45)]
    return Symbol(name=name, package="DIP-14", w=60, h=50, pins=pins,
                  graphics=[("text", 30, 25, "&", 10, "middle")])


def gate_nor4(a, b, c, d, y, power=None, name="74LS25"):
    pins = [P(a, "A", "L", 20), P(b, "B", "L", 40), P(c, "C", "L", 60),
            P(d, "D", "L", 80), P(y, "Y", "R", 50, inv=True)]
    if power:
        pins += [P(power[0], "VCC", "B", 20), P(power[1], "GND", "B", 60)]
    return Symbol(name=name, package="DIP-16", w=70, h=100, pins=pins,
                  graphics=[("text", 35, 30, ">=1", 9, "middle")])


def inverter(a, y, power=None, name="74LS04"):
    pins = [P(a, "A", "L", 20), P(y, "Y", "R", 20, inv=True)]
    if power:
        pins += [P(power[0], "VCC", "B", 10), P(power[1], "GND", "B", 30)]
    return Symbol(name=name, package="DIP-14", w=40, h=40, pins=pins,
                  graphics=[("text", 20, 20, "1", 10, "middle")])


# --------------------------------------------------------- memorii -------
EPROM27C2048 = Symbol(
    name="27C2048",
    package="DIP-40",
    w=150, h=260,
    show_numbers=False,
    name_at="inside",
    pins=[
        P("A0", "A0", "L", 20), P("A1", "A1", "L", 30), P("A2", "A2", "L", 40),
        P("A3", "A3", "L", 50), P("A4", "A4", "L", 60), P("A5", "A5", "L", 70),
        P("A6", "A6", "L", 80), P("A7", "A7", "L", 90), P("A8", "A8", "L", 100),
        P("A9", "A9", "L", 110), P("A10", "A10", "L", 120), P("A11", "A11", "L", 130),
        P("A12", "A12", "L", 140), P("A13", "A13", "L", 150), P("A14", "A14", "L", 160),
        P("A15", "A15", "L", 170), P("A16", "A16", "L", 180),
        P("E", "E#", "L", 200, inv=True),
        P("G", "G#", "L", 220, inv=True),
        P("VPP", "Vpp", "L", 240),
        P("Q0", "Q0", "R", 20), P("Q1", "Q1", "R", 30), P("Q2", "Q2", "R", 40),
        P("Q3", "Q3", "R", 50), P("Q4", "Q4", "R", 60), P("Q5", "Q5", "R", 70),
        P("Q6", "Q6", "R", 80), P("Q7", "Q7", "R", 90),
        P("Q8", "Q8", "R", 100), P("Q9", "Q9", "R", 110), P("Q10", "Q10", "R", 120),
        P("Q11", "Q11", "R", 130), P("Q12", "Q12", "R", 140), P("Q13", "Q13", "R", 150),
        P("Q14", "Q14", "R", 160), P("Q15", "Q15", "R", 170),
        P("VCC", "VCC", "B", 40, show_name=False),
        P("VSS", "GND", "B", 100, show_name=False),
    ],
)


SRAM62512 = Symbol(
    name="62512",
    package="DIP-32",
    w=150, h=250,
    show_numbers=False,
    name_at="inside",
    pins=[
        P("A0", "A0", "L", 20), P("A1", "A1", "L", 30), P("A2", "A2", "L", 40),
        P("A3", "A3", "L", 50), P("A4", "A4", "L", 60), P("A5", "A5", "L", 70),
        P("A6", "A6", "L", 80), P("A7", "A7", "L", 90), P("A8", "A8", "L", 100),
        P("A9", "A9", "L", 110), P("A10", "A10", "L", 120), P("A11", "A11", "L", 130),
        P("A12", "A12", "L", 140), P("A13", "A13", "L", 150), P("A14", "A14", "L", 160),
        P("A15", "A15", "L", 170),
        P("CS", "CS#", "L", 190, inv=True),
        P("OE", "OE#", "L", 210, inv=True),
        P("WE", "WE#", "L", 230, inv=True),
        P("IO0", "I/O0", "R", 20), P("IO1", "I/O1", "R", 30), P("IO2", "I/O2", "R", 40),
        P("IO3", "I/O3", "R", 50), P("IO4", "I/O4", "R", 60), P("IO5", "I/O5", "R", 70),
        P("IO6", "I/O6", "R", 80), P("IO7", "I/O7", "R", 90),
        P("VCC", "VCC", "B", 40, show_name=False),
        P("VSS", "GND", "B", 100, show_name=False),
    ],
)


# ----------------------------------------------------------- 8255A -------
PPI8255 = Symbol(
    name="8255A",
    package="DIP-40",
    w=160, h=300,
    name_at="inside",
    pins=[
        P(34, "D0", "L", 20), P(33, "D1", "L", 30), P(32, "D2", "L", 40),
        P(31, "D3", "L", 50), P(30, "D4", "L", 60), P(29, "D5", "L", 70),
        P(28, "D6", "L", 80), P(27, "D7", "L", 90),
        P(5, "RD#", "L", 120, inv=True),
        P(36, "WR#", "L", 140, inv=True),
        P(6, "CS#", "L", 160, inv=True),
        P(9, "A0", "L", 190), P(8, "A1", "L", 200),
        P(35, "RESET", "L", 230),
        P(4, "PA0", "R", 20), P(3, "PA1", "R", 30), P(2, "PA2", "R", 40),
        P(1, "PA3", "R", 50), P(40, "PA4", "R", 60), P(39, "PA5", "R", 70),
        P(38, "PA6", "R", 80), P(37, "PA7", "R", 90),
        P(18, "PB0", "R", 110), P(19, "PB1", "R", 120), P(20, "PB2", "R", 130),
        P(21, "PB3", "R", 140), P(22, "PB4", "R", 150), P(23, "PB5", "R", 160),
        P(24, "PB6", "R", 170), P(25, "PB7", "R", 180),
        P(14, "PC0", "R", 200), P(15, "PC1", "R", 210), P(16, "PC2", "R", 220),
        P(17, "PC3", "R", 230), P(13, "PC4", "R", 240), P(12, "PC5", "R", 250),
        P(11, "PC6", "R", 260), P(10, "PC7", "R", 270),
        P(26, "VCC", "B", 30, show_name=False),
        P(7, "GND", "B", 90, show_name=False),
    ],
)

# ----------------------------------------------------------- 8251A -------
USART8251 = Symbol(
    name="8251A",
    package="DIP-28",
    w=150, h=300,
    name_at="inside",
    pins=[
        P(28, "D0", "L", 20), P(27, "D1", "L", 30), P(1, "D2", "L", 40),
        P(2, "D3", "L", 50), P(5, "D4", "L", 60), P(6, "D5", "L", 70),
        P(7, "D6", "L", 80), P(8, "D7", "L", 90),
        P(12, "C/D#", "L", 120),
        P(13, "RD#", "L", 140, inv=True),
        P(10, "WR#", "L", 160, inv=True),
        P(11, "CS#", "L", 180, inv=True),
        P(20, "CLK", "L", 210),
        P(21, "RESET", "L", 230),
        P(19, "TxD", "R", 20), P(3, "RxD", "R", 40),
        P(9, "TxC#", "R", 70, inv=True), P(25, "RxC#", "R", 90, inv=True),
        P(15, "TxRDY", "R", 120), P(14, "RxRDY", "R", 140),
        P(18, "TxEMPTY", "R", 160), P(16, "SYNDET", "R", 180),
        P(17, "CTS#", "R", 210, inv=True), P(22, "DSR#", "R", 230, inv=True),
        P(23, "DTR#", "R", 250, inv=True), P(24, "RTS#", "R", 270, inv=True),
        P(26, "VCC", "B", 30, show_name=False),
        P(4, "GND", "B", 90, show_name=False),
    ],
)

# ---------------------------------------------------------- MAX232 ------
MAX232 = Symbol(
    name="MAX232",
    package="DIP-16",
    w=200, h=240,
    name_at="inside-mid",
    name_dy=-20,
    pins=[
        P(1, "C1+", "T", 20), P(3, "C1-", "T", 60),
        P(4, "C2+", "T", 100), P(5, "C2-", "T", 140),
        P(2, "V+", "T", 180),
        P(11, "T1IN", "L", 140), P(10, "T2IN", "L", 160),
        P(12, "R1OUT", "L", 190), P(9, "R2OUT", "L", 210),
        P(14, "T1OUT", "R", 140), P(7, "T2OUT", "R", 160),
        P(13, "R1IN", "R", 190), P(8, "R2IN", "R", 210),
        P(16, "VCC", "B", 30, show_name=False),
        P(15, "GND", "B", 90, show_name=False),
        P(6, "V-", "B", 150),
    ],
)



# -------------------------------------------------------- ULN2803 ------
ULN2803 = Symbol(
    name="ULN2803",
    package="DIP-18",
    w=120, h=200,
    name_at="inside",
    pins=[
        P(1, "I1", "L", 20), P(2, "I2", "L", 40), P(3, "I3", "L", 60),
        P(4, "I4", "L", 80), P(5, "I5", "L", 100), P(6, "I6", "L", 120),
        P(7, "I7", "L", 140), P(8, "I8", "L", 160),
        P(18, "O1", "R", 20), P(17, "O2", "R", 40), P(16, "O3", "R", 60),
        P(15, "O4", "R", 80), P(14, "O5", "R", 100), P(13, "O6", "R", 120),
        P(12, "O7", "R", 140), P(11, "O8", "R", 160),
        P(10, "COM", "B", 30, show_name=False),
        P(9, "GND", "B", 90, show_name=False),
    ],
)

# -------------------------------------------------------- 74LS393 -----
LS393 = Symbol(
    name="74LS393",
    package="DIP-14",
    w=110, h=130,
    name_at="inside",
    pins=[
        P(1, "CLK", "L", 30, inv=True, clk=True),
        P(2, "CLR", "L", 60),
        P(3, "QA", "R", 30), P(4, "QB", "R", 50),
        P(5, "QC", "R", 70), P(6, "QD", "R", 90),
    ],
)

# --------------------------------------------------- afisaj 7 segmente --
def _seg_graphics():
    """desenul cifrei '8' in interiorul simbolului"""
    x0, y0, sw, sh = 55, 25, 26, 56
    g = []
    g.append(("line", [(x0, y0), (x0 + sw, y0)]))                       # a
    g.append(("line", [(x0 + sw, y0 + 2), (x0 + sw, y0 + sh / 2 - 2)]))  # b
    g.append(("line", [(x0 + sw, y0 + sh / 2 + 2), (x0 + sw, y0 + sh - 2)]))  # c
    g.append(("line", [(x0, y0 + sh), (x0 + sw, y0 + sh)]))             # d
    g.append(("line", [(x0, y0 + sh / 2 + 2), (x0, y0 + sh - 2)]))      # e
    g.append(("line", [(x0, y0 + 2), (x0, y0 + sh / 2 - 2)]))           # f
    g.append(("line", [(x0, y0 + sh / 2), (x0 + sw, y0 + sh / 2)]))     # g
    g.append(("line", [(x0 + sw + 5, y0 + sh), (x0 + sw + 7, y0 + sh)]))  # dp
    return g


SEG7 = Symbol(
    name="7SEG-CC",
    prefix="DS",
    package="LED-7SEG-10P",
    w=90, h=125,
    name_at="inside-bottom",
    pins=[
        P(7, "A", "T", 5), P(6, "B", "T", 15), P(4, "C", "T", 25),
        P(2, "D", "T", 35), P(1, "E", "T", 45), P(9, "F", "T", 55),
        P(10, "G", "T", 65), P(5, "DP", "T", 75),
        P(3, "CC1", "B", 30, label="CC", show_name=False),
        P(8, "CC2", "B", 60, label="CC", show_name=False),
    ],
    graphics=[("line", [(20, 35), (60, 35)]),
              ("line", [(62, 37), (62, 57)]), ("line", [(62, 61), (62, 81)]),
              ("line", [(20, 83), (60, 83)]),
              ("line", [(18, 61), (18, 81)]), ("line", [(18, 37), (18, 57)]),
              ("line", [(20, 59), (60, 59)]),
              ("line", [(68, 81), (70, 83)])],
)



# ------------------------------------------------------- pasive --------
R_H = Symbol(name="R", prefix="R", package="AXIAL-0.4", w=40, h=14,
             pins=[P(1, "1", "L", 7, show_name=False, show_num=False),
                   P(2, "2", "R", 7, show_name=False, show_num=False)],
             name_at="top", name_dy=-2)

R_V = Symbol(name="R", prefix="R", package="AXIAL-0.4", w=14, h=40,
             pins=[P(1, "1", "T", 7, show_name=False, show_num=False),
                   P(2, "2", "B", 7, show_name=False, show_num=False)],
             name_at="none")

C_V = Symbol(name="C", prefix="C", package="CAP", w=30, h=20, body=False,
             pins=[P(1, "1", "T", 15, length=10, show_name=False, show_num=False),
                   P(2, "2", "B", 15, length=10, show_name=False, show_num=False)],
             graphics=[("line", [(2, 8), (28, 8)]), ("line", [(2, 13), (28, 13)])],
             name_at="none")

C_H = Symbol(name="C", prefix="C", package="CAP", w=20, h=30, body=False,
             pins=[P(1, "1", "L", 15, length=10, show_name=False, show_num=False),
                   P(2, "2", "R", 15, length=10, show_name=False, show_num=False)],
             graphics=[("line", [(8, 2), (8, 28)]), ("line", [(13, 2), (13, 28)])],
             name_at="none")

LED_H = Symbol(name="LED", prefix="LED", package="LED-3MM", w=30, h=24, body=False,
               pins=[P(1, "A", "L", 12, length=10, show_name=False, show_num=False),
                     P(2, "K", "R", 12, length=10, show_name=False, show_num=False)],
               graphics=[("poly", [(10, 4), (10, 20), (22, 12)]),
                         ("line", [(22, 4), (22, 20)]),
                         ("line", [(12, 2), (18, -4)]), ("line", [(18, -4), (15, -3)]),
                         ("line", [(17, 3), (23, -3)]), ("line", [(23, -3), (20, -2)])],
               name_at="none")

DIODE_V = Symbol(name="1N4148", prefix="D", package="DO-35", w=24, h=30, body=False,
                 pins=[P(1, "A", "T", 12, length=10, show_name=False, show_num=False),
                       P(2, "K", "B", 12, length=10, show_name=False, show_num=False)],
                 graphics=[("poly", [(4, 10), (20, 10), (12, 20)]),
                           ("line", [(4, 20), (20, 20)])],
                 name_at="none")

XTAL = Symbol(name="XTAL", prefix="Q", package="HC-49", w=34, h=30, body=False,
              pins=[P(1, "1", "L", 15, length=8, show_name=False, show_num=False),
                    P(2, "2", "R", 15, length=8, show_name=False, show_num=False)],
              graphics=[("line", [(8, 4), (8, 26)]), ("line", [(26, 4), (26, 26)]),
                        ("line", [(12, 2), (22, 2), (22, 28), (12, 28), (12, 2)])],
              name_at="none")

SW_PUSH = Symbol(name="SW-PUSH", prefix="SW", package="BUTTON", w=40, h=26, body=False,
                 pins=[P(1, "1", "L", 18, length=10, show_name=False, show_num=False),
                       P(2, "2", "R", 18, length=10, show_name=False, show_num=False)],
                 graphics=[("line", [(10, 18), (12, 18)]), ("line", [(28, 18), (30, 18)]),
                           ("line", [(10, 8), (30, 8)]), ("line", [(20, 8), (20, 2)]),
                           ("line", [(12, 18), (12, 12)]), ("line", [(28, 18), (28, 12)])],
                 name_at="top", name_dy=6)

SW_SPDT = Symbol(name="SW-SPDT", prefix="S", package="SW-SPDT", w=50, h=60, body=False,
                 pins=[P(1, "C", "L", 30, length=10),
                       P(2, "P2", "R", 10, length=10, label="2"),
                       P(3, "P3", "R", 50, length=10, label="3")],
                 graphics=[("line", [(10, 30), (40, 12)]),
                           ("line", [(38, 10), (42, 10)]),
                           ("line", [(38, 50), (42, 50)]),
                           ("text", 24, 44, "1", 7, "middle")],
                 name_at="top")

OSC = Symbol(name="OSC-1.8432MHz", prefix="G", package="OSC-DIP14", w=110, h=80,
             pins=[P(1, "EN", "L", 30),
                   P(8, "OUT", "R", 30),
                   P(14, "VCC", "B", 30), P(7, "GND", "B", 80)])

DB9 = Symbol(name="DB9-F", prefix="J", package="DB9-F", w=90, h=140,
             pins=[P(1, "DCD", "L", 20), P(2, "RXD", "L", 30), P(3, "TXD", "L", 40),
                   P(4, "DTR", "L", 50), P(5, "GND", "L", 60), P(6, "DSR", "L", 70),
                   P(7, "RTS", "L", 80), P(8, "CTS", "L", 90), P(9, "RI", "L", 100),
                   P(10, "SHLD", "L", 130, label="SHIELD")])

HDR3 = Symbol(name="HEADER-1x3", prefix="JP", package="HDR-1x3", w=50, h=60,
              pins=[P(1, "1", "R", 15), P(2, "2", "R", 30), P(3, "3", "R", 45)])

HDR4 = Symbol(name="HEADER-1x4", prefix="JP", package="HDR-1x4", w=50, h=70,
              pins=[P(1, "1", "R", 15), P(2, "2", "R", 30), P(3, "3", "R", 45),
                    P(4, "4", "R", 60)])


# microcomutator cu contactele spre stanga (comun spre dreapta)
SW_SPDT_L = Symbol(name="SW-SPDT", prefix="S", package="SW-SPDT", w=50, h=60,
                   body=False,
                   pins=[P(2, "P2", "L", 10, length=10, label="2"),
                         P(3, "P3", "L", 50, length=10, label="3"),
                         P(1, "C", "R", 30, length=10, label="1")],
                   graphics=[("line", [(40, 30), (10, 12)]),
                             ("line", [(8, 10), (12, 10)]),
                             ("line", [(8, 50), (12, 50)])],
                   name_at="top")


# 74LS244 folosit ca driver de segmente: pas de 20 pentru rezistente
LS244_20 = Symbol(
    name="74LS244",
    package="DIP-20",
    w=110, h=230,
    name_at="inside",
    pins=[
        P(1, "1OE#", "L", 20, inv=True),
        P(19, "2OE#", "L", 40, inv=True),
        P(2, "A1", "L", 70), P(4, "A2", "L", 90), P(6, "A3", "L", 110),
        P(8, "A4", "L", 130), P(11, "A5", "L", 150), P(13, "A6", "L", 170),
        P(15, "A7", "L", 190), P(17, "A8", "L", 210),
        P(18, "Y1", "R", 70), P(16, "Y2", "R", 90), P(14, "Y3", "R", 110),
        P(12, "Y4", "R", 130), P(9, "Y5", "R", 150), P(7, "Y6", "R", 170),
        P(5, "Y7", "R", 190), P(3, "Y8", "R", 210),
    ],
)

# LED orizontal cu catodul in stanga (comanda prin absorbtie de curent)
LED_HR = Symbol(name="LED", prefix="LED", package="LED-3MM", w=30, h=20,
                body=False,
                pins=[P(1, "K", "L", 10, length=10, show_name=False,
                        show_num=False),
                      P(2, "A", "R", 10, length=10, show_name=False,
                        show_num=False)],
                graphics=[("poly", [(20, 2), (20, 18), (8, 10)]),
                          ("line", [(8, 2), (8, 18)]),
                          ("line", [(14, 0), (20, -6)]),
                          ("line", [(18, 4), (24, -2)])],
                name_at="bottom")


HDR10 = Symbol(name="HEADER-1x10", prefix="J", package="HDR-1x10", w=70, h=120,
               name_at="inside",
               pins=[P(1, "1", "L", 15), P(2, "2", "L", 25), P(3, "3", "L", 35),
                     P(4, "4", "L", 45), P(5, "5", "L", 55), P(6, "6", "L", 65),
                     P(7, "7", "L", 75), P(8, "8", "L", 85), P(9, "9", "L", 95),
                     P(10, "10", "L", 105)])
