# UNIVERSITATEA POLITEHNICA
## Facultatea de Automatică și Calculatoare

**Disciplina:** Proiectarea cu Microprocesoare

**Proiect:** Microsistem cu microprocesorul 8086

**Autor:** Bolosin Emanuel

**Grupa:** 1.1 TI (AC CTI RO III)

**Anul universitar:** 2025 – 2026

---

# 1. Tema proiectului

Să se proiecteze un microsistem cu următoarea structură:

- unitate centrală cu microprocesorul 8086;
- 128 KB memorie EPROM, utilizând circuite 27C2048;
- 64 KB memorie SRAM, utilizând circuite 62512;
- interfață serială, cu circuitul 8251, plasată în zona 0AF0H – 0AF2H sau
  0BF0H – 0BF2H, în funcție de poziția microcomutatorului S1;
- interfață paralelă, cu circuitul 8255, plasată în zona 0D70H – 0D76H sau
  0C70H – 0C76H, în funcție de poziția microcomutatorului S2;
- o minitastatură cu 12 contacte;
- 6 led-uri;
- un modul de afișare cu 7 segmente, cu 6 ranguri.

Toate programele în limbaj de asamblare sunt concepute sub formă de subrutine:
rutinele de programare ale circuitelor 8251 și 8255, rutinele de emisie/recepție
caracter pe interfața serială, rutina de emisie caracter pe interfața paralelă,
rutina de scanare a minitastaturii, rutina de aprindere/stingere a unui led și
rutina de afișare a unui caracter hexa pe un rang cu segmente.

---

# 2. Descrierea hardware-ului

## 2.1 Structura generală

Microsistemul este organizat pe cinci blocuri funcționale, fiecare desenat pe
câte o planșă A3 (anexele 1 – 5):

| Planșa | Conținut | Circuite |
|---|---|---|
| 1 | Unitatea centrală | 8086, 8284A, 3 × 74LS373, 2 × 74LS245 |
| 2 | Memoriile | 27C2048, 2 × 62512, 74LS138, 74LS32 |
| 3 | Interfața serială și decodificarea I/O | 8251A, MAX232, 74LS138, 74LS30, 74LS04, 74LS32, 74LS393 |
| 4 | Interfața paralelă, tastatura, led-urile | 8255A, 12 contacte, 6 led-uri |
| 5 | Modulul de afișare cu 6 ranguri | 74LS244, 74HC238, ULN2803, 6 afișaje |

Magistralele care leagă planșele sunt:

- magistrala de adrese **A0 – A19** și semnalul **BHE#** (demultiplexate pe planșa 1);
- magistrala de date **D0 – D15**, separată de magistrala locală a procesorului;
- comenzile **RD#**, **WR#**, **M/IO#**, semnalul **RESET** și tactul **PCLK**.

Convenția folosită în scheme: sufixul **#** marchează un semnal activ pe nivel 0
(pe pinii respectivi este desenată bula de negare).

## 2.2 Unitatea centrală (planșa 1)

**Microprocesorul.** 8086 lucrează în **modul minim** (MN/MX# legat la +5 V),
deoarece sistemul nu are coprocesor și nici alt master pe magistrală. În acest
mod procesorul generează el însuși comenzile RD#, WR#, M/IO#, ALE, DT/R# și DEN#.
Intrările nefolosite sunt fixate: NMI, INTR, HOLD și TEST# la masă.

**Generatorul de tact.** Circuitul 8284A, cu un cuarț de **15 MHz**, furnizează:

- CLK = 15 MHz / 3 = **5 MHz** (tactul procesorului, factor de umplere 33%);
- PCLK = CLK / 2 = **2,5 MHz** (folosit ca tact pentru 8251A și, divizat, pentru
  generarea vitezei de transmisie);
- RESET sincronizat cu CLK.

Intrările de pregătire sunt fixate pentru funcționare fără stări de așteptare:
RDY1 = 1, AEN1# = 0, RDY2 = 0, AEN2# = 1, ASYNC# = 1, F/C# = 0 (oscilator cu
cuarț), CSYNC = 0.

**Circuitul de inițializare (RESET).** Grupul R1 (10 kΩ) – C3 (10 µF) menține
intrarea RES# în 0 timp de câteva zeci de milisecunde după conectarea
alimentării, adică mult peste cele 4 perioade de CLK cerute de 8086. Butonul SW1
permite resetarea manuală (descarcă C3 la masă).

**Demultiplexarea magistralei.** 8086 are magistrala AD0 – AD15 multiplexată
(adrese în T1, date în T2 – T4) și liniile A16 – A19 multiplexate cu starea.
Cele trei circuite 74LS373 (U3, U4, U5) memorează, pe frontul căzător al lui
**ALE**, adresa A0 – A19 și semnalul BHE#. Ieșirile de validare OC# sunt legate
permanent la masă, deci latch-urile sunt transparente în T1 și memorează în rest.

**Separarea magistralei de date.** Cele două circuite 74LS245 (U6, U7) separă
magistrala locală AD0 – AD15 de magistrala de sistem D0 – D15 și asigură curentul
necesar pentru toate circuitele conectate. Sensul este dat de **DT/R#**
(1 = emisie dinspre procesor), iar validarea de **DEN#** (activ pe 0 numai în
ciclurile de transfer).

## 2.3 Memoriile (planșa 2)

### 2.3.1 Memoria EPROM – 128 KB cu 27C2048

Circuitul **27C2048** are 2 Mbit organizați ca **128 K × 16 biți**, deci are 17
intrări de adresă (A0 – A16) și 16 ieșiri de date (Q0 – Q15). Pentru capacitatea
cerută de 128 KB sunt necesare:

```
128 KB = 131 072 octeți = 65 536 cuvinte × 16 biți = 2^16 cuvinte
```

Se folosește deci un **singur circuit**, din care se adresează jumătatea
inferioară: intrarea A16 a capsulei este legată la masă, iar intrările A0 – A15
primesc liniile **A1 – A16** ale sistemului (adresarea se face pe cuvânt, linia
A0 nu ajunge la memorie). Zona ocupată este **E0000h – FFFFFh**, adică exact
128 KB, plasată la capătul superior al spațiului de 1 MB, pentru ca vectorul de
reset al lui 8086 (FFFF0h) să cadă în EPROM.

Deoarece memoria EPROM este numai de citire, nu este nevoie de selecție pe
octet: la fiecare acces se citește cuvântul complet, iar procesorul preia din el
octetul cerut (pe baza lui A0 și BHE#). Validarea ieșirilor se face cu G# = RD#,
iar selecția capsulei cu E# = Y7# (de la decodificator). Pinul Vpp este legat la
+5 V (regim de citire).

### 2.3.2 Memoria SRAM – 64 KB cu 62512

Circuitul **62512** are 512 Kbit organizați ca **64 K × 8 biți**. Magistrala de
date a lui 8086 are 16 biți, deci memoria se organizează pe **două bancuri**:

- U9 – bancul par (octetul inferior, D0 – D7), selectat când **A0 = 0**;
- U10 – bancul impar (octetul superior, D8 – D15), selectat când **BHE# = 0**.

Pentru capacitatea cerută de 64 KB, din fiecare capsulă se folosește jumătatea
inferioară (2 × 32 KB): intrarea A15 a fiecărei capsule este legată la masă, iar
A0 – A14 primesc liniile **A1 – A15** ale sistemului. Zona ocupată este
**00000h – 0FFFFh** (începutul spațiului de memorie, unde se află și tabela
vectorilor de întrerupere). Comenzile sunt OE# = RD# și WE# = WR#.

Împărțirea pe bancuri permite procesorului să scrie fie un singur octet (numai
unul dintre CS# este activ), fie un cuvânt de 16 biți (ambele CS# active).

### 2.3.3 Decodificarea adreselor de memorie

Decodificatorul **74LS138** (U11) primește pe intrările de selecție liniile
A17, A18, A19 și este validat de **M/IO# = 1** (ciclu de memorie):

```
SELEPROM#  = Y7#  = 0   pentru   A19 A18 A17 = 1 1 1   ->  E0000h - FFFFFh
SELSRAM#   = Y0# + A16        (poarta U12A)            ->  00000h - 0FFFFh
CSL#       = SELSRAM# + A0    (poarta U12B)   - bancul par
CSH#       = SELSRAM# + BHE#  (poarta U12C)   - bancul impar
```

Adăugarea lui A16 în ecuația memoriei SRAM limitează zona la primii 64 KB
(fără ea, memoria s-ar repeta de două ori în blocul de 128 KB selectat de Y0#).

**Harta de memorie:**

| Zonă | Adrese | Capacitate | Organizare | Selecție |
|---|---|---|---|---|
| SRAM | 00000h – 0FFFFh | 64 KB | 2 × (32 K × 8) | Y0# = 0 și A16 = 0 |
| liber | 10000h – DFFFFh | 832 KB | – | – |
| EPROM | E0000h – FFFFFh | 128 KB | 1 × (64 K × 16) | Y7# = 0 |

| | A19 | A18 | A17 | A16 | A15 … A1 | A0 | Adresă |
|---|---|---|---|---|---|---|---|
| SRAM început | 0 | 0 | 0 | 0 | 0 … 0 | 0 | 00000h |
| SRAM sfârșit | 0 | 0 | 0 | 0 | 1 … 1 | 1 | 0FFFFh |
| EPROM început | 1 | 1 | 1 | 0 | 0 … 0 | 0 | E0000h |
| EPROM sfârșit | 1 | 1 | 1 | 1 | 1 … 1 | 1 | FFFFFh |

## 2.4 Decodificarea adreselor de intrare/ieșire (planșa 3)

Cele două interfețe ocupă adrese pare din primii 4 KB ai spațiului de I/O:

```
0AF0h = 0000 1010 1111 0000b        0D70h = 0000 1101 0111 0000b
0BF0h = 0000 1011 1111 0000b        0C70h = 0000 1100 0111 0000b
```

Condițiile comune celor patru adrese sunt: A15 = A14 = A13 = A12 = 0, A11 = 1,
A6 = A5 = A4 = 1, A3 = 0, A0 = 0 (porturi la adrese pare) și M/IO# = 0 (ciclu de
intrare/ieșire). Ele se verifică astfel:

- **U17 (74LS30)** – poartă ȘI-NU cu 8 intrări: A15#, A14#, A13#, A12# (prin
  inversoarele U18A – U18D), A11, A6, A5, A4. Ieșirea ei trece în 0 numai când
  toate condițiile sunt îndeplinite și validează intrarea G2A# a
  decodificatorului.
- **U19A (74LS32)** – A3 + A0, pe intrarea G2B#.
- **U18E** – inversorul lui M/IO#, pe intrarea G1 (validare activă pe 1).

Decodificatorul **74LS138 (U16)** primește pe intrări liniile A8, A9, A10 și
împarte zona în blocuri de 256 de octeți:

| Ieșire | A10 A9 A8 | Zonă | Utilizare |
|---|---|---|---|
| Y2# | 0 1 0 | 0A00h – 0AFFh | 8251A (poziția 1-2 a lui S1) |
| Y3# | 0 1 1 | 0B00h – 0BFFh | 8251A (poziția 1-3 a lui S1) |
| Y4# | 1 0 0 | 0C00h – 0CFFh | 8255A (poziția 1-3 a lui S2) |
| Y5# | 1 0 1 | 0D00h – 0DFFh | 8255A (poziția 1-2 a lui S2) |

Microcomutatoarele **S1** și **S2** aleg care dintre cele două ieșiri ajunge la
poarta finală de selecție; rezistențele R2 și R3 (10 kΩ) mențin nodul comun în 1
în timpul comutării. Selecțiile finale sunt:

```
CS8251# = SEL51# + A7# + A2        (porțile U19B, U19C și inversorul U18F)
CS8255# = SEL55# + A7             (poarta U19D)
```

Linia A7 separă cele două grupuri (A7 = 1 pentru 8251, A7 = 0 pentru 8255), iar
condiția A2 = 0 restrânge interfața serială la cele două registre ale sale.
Decodificarea este completă: niciun port nu se repetă (nu există imagini) în
spațiul de I/O.

| Circuit | S în poziția 1-2 | S în poziția 1-3 | Registre |
|---|---|---|---|
| 8251A | 0AF0h – 0AF2h | 0BF0h – 0BF2h | A1 → C/D# (0AF0h date, 0AF2h comandă/stare) |
| 8255A | 0D70h – 0D76h | 0C70h – 0C76h | A2, A1 → A1, A0 (PA, PB, PC, comandă) |

## 2.5 Interfața serială (planșa 3)

Circuitul **8251A** (U13) este conectat cu D0 – D7 la octetul inferior al
magistralei de date, cu C/D# la linia A1, cu RD#, WR# la comenzile procesorului
și cu CS# la ieșirea porții U19C. Tactul intern CLK primește PCLK (2,5 MHz),
cerința de catalog fiind ca acest tact să fie de cel puțin 30 de ori mai mare
decât frecvența tacturilor de emisie/recepție.

**Generarea vitezei de transmisie.** Numărătorul **74LS393** (U21) divizează
PCLK cu 16:

```
f(TxC) = f(RxC) = 2,5 MHz / 16 = 156,25 kHz
viteza = 156,25 kHz / 16 = 9766 bauzi      (factor x16 programat în 8251A)
viteza = 156,25 kHz / 64 = 2441 bauzi      (factor x64)
```

Eroarea față de 9600 de bauzi este de 1,7%, sub limita de 2 – 3% admisă pentru
formatul 8N1, deci comunicația cu un terminal standard funcționează corect. Dacă
se dorește o viteză exactă, intrarea numărătorului se poate comuta pe un
oscilator de 1,8432 MHz (1,8432 MHz / 2 / 16 = 57600 bauzi etc.).

**Adaptarea de nivel.** Circuitul **MAX232** (U15), cu cele patru condensatoare
de 1 µF ale pompei de sarcină, transformă nivelurile TTL în niveluri RS-232
(±9 V) pentru conectorul **DB9 (J1)**: TxD → pinul 3, RxD ← pinul 2,
RTS# → pinul 7, CTS# ← pinul 8, masa pe pinul 5. Intrarea DSR# este legată la
masă (modem permanent pregătit).

## 2.6 Interfața paralelă (planșa 4)

Circuitul **8255A** (U14) este conectat cu D0 – D7 la magistrala de date, cu A0
și A1 la liniile A1 și A2 ale sistemului, cu RD#, WR#, RESET la semnalele
procesorului și cu CS# la ieșirea porții U19D. Cuvântul de comandă este
**88h = 1000 1000b**: mod 0 pentru ambele grupuri, portul A ieșire, portul B
ieșire, portul C inferior ieșire, portul C superior intrare.

**Repartizarea celor 24 de linii:**

| Linii | Funcție |
|---|---|
| PA0 – PA7 | codul celor 8 segmente (a, b, c, d, e, f, g, dp) și datele pe conectorul paralel J2 |
| PB0 – PB2 | codul rangului de afișare (0 – 5), către decodificatorul 74HC238 |
| PB3 – PB5 | coloanele minitastaturii (ieșiri) |
| PB6 | LED5 |
| PB7 | LED6 și semnalul STROBE# al conectorului paralel J2 |
| PC0 – PC3 | LED1 – LED4 |
| PC4 – PC7 | liniile minitastaturii (intrări) |

Conectorul **J2** pune la dispoziție cei 8 biți de date și strobul, pentru
emisia unui caracter către un periferic paralel (de exemplu o imprimantă).
Impulsul de strob generat prin program durează sub 10 µs, deci nu este vizibil
pe LED6.

## 2.7 Minitastatura cu 12 contacte (planșa 4)

Cele 12 contacte sunt dispuse matricial, **3 coloane × 4 linii**, soluție care
economisește linii de port (3 + 4 = 7 linii în loc de 12). Coloanele sunt
comandate de PB3 – PB5, iar liniile sunt citite pe PC4 – PC7 și sunt menținute
în 1 de rezistențele R30 – R33 (10 kΩ). Scanarea se face punând pe rând o
singură coloană în 0: dacă o tastă de pe coloana respectivă este apăsată, linia
ei trece în 0. Codul tastei se calculează cu relația:

```
cod = 3 × numărul liniei + numărul coloanei        (0 … 11)
```

Eliminarea vibrațiilor contactelor (debouncing) se face prin program: tasta se
consideră validă dacă este citită de două ori la un interval de 10 – 20 ms.

## 2.8 Led-urile (planșa 4)

Cele 6 led-uri sunt comandate **prin absorbție de curent**: anodul este legat la
+5 V printr-o rezistență de 1,5 kΩ, iar catodul la pinul de port. Un nivel 0 pe
pin aprinde led-ul, curentul fiind:

```
I = (5 V - 2 V) / 1,5 kΩ = 2 mA
```

valoare acceptată de 8255A (care absoarbe minimum 1,7 mA la 0,45 V) și
suficientă pentru led-uri de randament ridicat. Led-urile LED1 – LED4, fiind pe
portul C, pot fi comandate individual cu funcția **BSR** a lui 8255A, fără
citirea prealabilă a portului.

## 2.9 Modulul de afișare cu 6 ranguri (planșa 5)

Afișajul este format din 6 celule cu 7 segmente și punct zecimal, cu **catod
comun**, comandate **multiplexat**:

- **segmentele** celor 6 afișaje sunt legate în paralel și primesc codul de pe
  PA0 – PA7 prin bufferul **74LS244** (U22) și rezistențele R10 – R17 (330 Ω);
  curentul pe segment este de circa 10 mA, iar bufferul garantează 15 mA pe
  ieșire;
- **rangul activ** este ales de decodificatorul **74HC238** (U24), cu ieșiri
  active pe 1, comandat de PB0 – PB2; o singură ieșire este activă la un moment
  dat, iar codul 6 sau 7 stinge tot afișajul;
- **catodul comun** al rangului selectat este coborât la masă de tranzistoarele
  Darlington din **ULN2803** (U25), care absorb până la 500 mA, adică mult peste
  cei 8 × 10 mA = 80 mA ai unui rang.

Factorul de umplere fiind 1/6, curentul mediu pe segment este de circa 1,7 mA,
ceea ce asigură o luminozitate bună pentru afișaje de 0,56". Reîmprospătarea se
face de 300 – 600 de ori pe secundă (50 – 100 Hz pe rang), prin apelarea ciclică
a subrutinei `DISP_REFRESH`.

## 2.10 Lista de componente

| Poziție | Componentă | Rol |
|---|---|---|
| U1 | 8086 | microprocesor |
| U2 | 8284A | generator de tact și reset |
| U3 – U5 | 74LS373 | demultiplexarea adreselor A0 – A19, BHE# |
| U6, U7 | 74LS245 | buffere bidirecționale pentru D0 – D15 |
| U8 | 27C2048 | EPROM 128 K × 16 (se folosește 64 K × 16 = 128 KB) |
| U9, U10 | 62512 | SRAM 64 K × 8 (se folosesc 32 K × 8 din fiecare) |
| U11, U16 | 74LS138 | decodificator de memorie / de I/O |
| U12, U19 | 74LS32 | porți SAU pentru selecții |
| U13 | 8251A | interfață serială (USART) |
| U14 | 8255A | interfață paralelă (PPI) |
| U15 | MAX232 | adaptor de nivel RS-232 |
| U17 | 74LS30 | poartă ȘI-NU cu 8 intrări (validarea zonei de I/O) |
| U18 | 74LS04 | 6 inversoare |
| U21 | 74LS393 | divizor pentru tactul de baud |
| U22 | 74LS244 | buffer pentru segmente |
| U24 | 74HC238 | decodificator de rang (ieșiri active pe 1) |
| U25 | ULN2803 | driver de catozi (8 tranzistoare Darlington) |
| DS1 – DS6 | afișaj 7 segmente, catod comun | modulul de afișare |
| LED1 – LED6 | led 3 mm | semnalizare |
| K1 – K12 | microcontact | minitastatura |
| S1, S2 | microcomutator SPDT | selecția adreselor interfețelor |
| SW1 | buton | reset manual |
| Q1 | cuarț 15 MHz | oscilatorul lui 8284A |
| R1, R2, R3, R30 – R33 | 10 kΩ | reset, ridicare la +5 V |
| R10 – R17 | 330 Ω | limitarea curentului prin segmente |
| R20 – R25 | 1,5 kΩ | limitarea curentului prin led-uri |
| C1, C2 | 20 pF | oscilatorul cu cuarț |
| C3 | 10 µF | temporizarea de reset |
| C4 – C7 | 1 µF | pompa de sarcină a lui MAX232 |
| – | 100 nF / capsulă | decuplarea alimentării |
| J1 | DB9 mamă | conectorul interfeței seriale |
| J2 | conector 1 × 10 | conectorul interfeței paralele |

---

# 3. Programele

Toate programele sunt scrise sub formă de subrutine, în fișierul
`software/microsistem.asm`. Fiecare subrutină are antetul care precizează
intrările, ieșirile și registrele modificate.

## 3.1 Constante și zona de date

```asm
P51_DAT   EQU   0AF0h         ; 8251A - registrul de date
P51_CMD   EQU   0AF2h         ; 8251A - comanda (scriere) / stare (citire)
P55_A     EQU   0D70h         ; 8255A - portul A (segmente / date paralele)
P55_B     EQU   0D72h         ; 8255A - portul B (rang, coloane, LED5-6)
P55_C     EQU   0D74h         ; 8255A - portul C (LED1-4, linii tastatura)
P55_CMD   EQU   0D76h         ; 8255A - registrul de comanda

MOD_8251  EQU   4Eh           ; x16, 8 biti, fara paritate, 1 bit de stop
CMD_8251  EQU   37h           ; TxEN, DTR, RxEN, ER, RTS
CMD_8255  EQU   88h           ; mod 0: PA, PB, PC inferior iesiri; PC superior intrare

IMG_B     DB    ?             ; imaginea portului B (port numai de iesire)
IMG_C     DB    ?             ; imaginea portului C inferior
BUF_AF    DB    6 DUP(?)      ; codurile celor 6 ranguri
TAB7SEG   DB    3Fh,06h,5Bh,4Fh,66h,6Dh,7Dh,07h   ; 0 1 2 3 4 5 6 7
          DB    7Fh,6Fh,77h,7Ch,39h,5Eh,79h,71h   ; 8 9 A b C d E F
```

Porturile B și C fiind numai de ieșire, conținutul lor nu poate fi citit înapoi;
de aceea programul păstrează în memorie câte o „imagine” a lor (IMG_B, IMG_C),
pe care o modifică și o rescrie la fiecare operație.

## 3.2 Programarea interfeței seriale

Secvența de inițializare respectă cerința de catalog a lui 8251A: trei octeți
nuli aduc circuitul într-o stare cunoscută (indiferent în ce fază a fost găsit),
comanda 40h produce resetul intern, după care se încarcă cuvântul de mod și
cuvântul de comandă.

```asm
INIT_8251 PROC  NEAR
          MOV   DX, P51_CMD
          XOR   AL, AL                ; 3 octeti nuli
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, 40h               ; reset intern
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, MOD_8251          ; cuvantul de mod
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, CMD_8251          ; cuvantul de comanda
          OUT   DX, AL
          RET
INIT_8251 ENDP
```

## 3.3 Emisia și recepția unui caracter pe interfața serială

```asm
; SER_TX - intrare: AL = caracterul;  iesire: -
SER_TX    PROC  NEAR
          PUSH  AX
          PUSH  BX
          PUSH  DX
          MOV   BL, AL
          MOV   DX, P51_CMD
TX_AST:   IN    AL, DX                ; citeste starea
          TEST  AL, 01h               ; TxRDY = 1 ?
          JZ    TX_AST
          MOV   AL, BL
          MOV   DX, P51_DAT
          OUT   DX, AL
          POP   DX
          POP   BX
          POP   AX
          RET
SER_TX    ENDP

; SER_RX - iesire: AL = caracterul, CF = 0; CF = 1 daca a aparut eroare
SER_RX    PROC  NEAR
          PUSH  DX
          MOV   DX, P51_CMD
RX_AST:   IN    AL, DX
          TEST  AL, 02h               ; RxRDY = 1 ?
          JZ    RX_AST
          TEST  AL, 38h               ; eroare de paritate / depasire / cadru
          JNZ   RX_EROARE
          MOV   DX, P51_DAT
          IN    AL, DX
          CLC
          POP   DX
          RET
RX_EROARE:
          MOV   AL, CMD_8251          ; ER = 1 -> sterge erorile
          OUT   DX, AL
          MOV   DX, P51_DAT
          IN    AL, DX
          STC
          POP   DX
          RET
SER_RX    ENDP
```

## 3.4 Programarea interfeței paralele

```asm
INIT_8255 PROC  NEAR
          MOV   DX, P55_CMD
          MOV   AL, CMD_8255          ; 88h
          OUT   DX, AL
          MOV   DX, P55_A             ; segmentele stinse
          XOR   AL, AL
          OUT   DX, AL
          MOV   AL, 0FFh              ; rang 7 (inactiv), coloane in 1,
          MOV   IMG_B, AL             ; LED5 si LED6 stinse
          MOV   DX, P55_B
          OUT   DX, AL
          MOV   AL, 0Fh               ; LED1 - LED4 stinse
          MOV   IMG_C, AL
          MOV   DX, P55_C
          OUT   DX, AL
          RET
INIT_8255 ENDP
```

## 3.5 Emisia unui caracter pe interfața paralelă

```asm
; PAR_TX - intrare: AL = caracterul;  iesire: caracterul pe PA + strob pe PB7
PAR_TX    PROC  NEAR
          PUSH  AX
          PUSH  DX
          MOV   DX, P55_A
          OUT   DX, AL                ; datele pe PA0-PA7
          MOV   AL, IMG_B
          AND   AL, 7Fh               ; STROBE# = 0
          MOV   DX, P55_B
          OUT   DX, AL
          NOP
          NOP
          NOP
          MOV   AL, IMG_B
          OR    AL, 80h               ; STROBE# = 1
          MOV   IMG_B, AL
          OUT   DX, AL
          POP   DX
          POP   AX
          RET
PAR_TX    ENDP
```

## 3.6 Scanarea minitastaturii

```asm
; KBD_SCAN - iesire: AL = codul tastei (0...11), CF = 0
;                    AL = 0FFh, CF = 1 daca nu este apasata nicio tasta
KBD_SCAN  PROC  NEAR
          PUSH  BX
          PUSH  CX
          PUSH  DX
          XOR   BH, BH                ; BH = numarul coloanei
KS_COL:   MOV   AL, IMG_B
          OR    AL, 38h               ; toate coloanele in 1
          MOV   CL, BH
          MOV   BL, 08h
          SHL   BL, CL                ; bitul coloanei curente
          NOT   BL
          AND   AL, BL                ; numai coloana curenta in 0
          MOV   DX, P55_B
          OUT   DX, AL
          MOV   CX, 20                ; stabilizarea liniilor
KS_PAUZA: LOOP  KS_PAUZA
          MOV   DX, P55_C
          IN    AL, DX                ; citeste liniile PC4-PC7
          AND   AL, 0F0h
          CMP   AL, 0F0h
          JNE   KS_GASIT
          INC   BH
          CMP   BH, 3
          JB    KS_COL
          MOV   AL, 0FFh              ; nicio tasta apasata
          STC
          JMP   KS_IESIRE
KS_GASIT: MOV   CL, 4
          SHR   AL, CL                ; liniile in bitii 0...3
          XOR   BL, BL
KS_LINIE: TEST  AL, 01h
          JZ    KS_COD
          SHR   AL, 1
          INC   BL
          CMP   BL, 4
          JB    KS_LINIE
KS_COD:   MOV   AL, BL
          MOV   BL, 3
          MUL   BL                    ; linia * 3
          ADD   AL, BH                ; + coloana
          CLC
KS_IESIRE:
          PUSHF                       ; indicatorul CF trebuie pastrat
          PUSH  AX
          MOV   AL, IMG_B             ; coloanele revin in 1
          OR    AL, 38h
          MOV   IMG_B, AL
          MOV   DX, P55_B
          OUT   DX, AL
          POP   AX
          POPF
          POP   DX
          POP   CX
          POP   BX
          RET
KBD_SCAN  ENDP
```

## 3.7 Aprinderea / stingerea unui led

Led-urile LED1 – LED4 sunt pe portul C și se comandă cu funcția BSR (Bit
Set/Reset) a lui 8255A: cuvântul de comandă are bitul 7 în 0, biții 3 – 1 dau
numărul bitului, iar bitul 0 valoarea scrisă. Led-urile LED5 și LED6 sunt pe
portul B, deci se comandă prin imaginea IMG_B.

```asm
; LED_SET - intrare: AL = numarul led-ului (1...6), AH = 1 aprins / 0 stins
LED_SET   PROC  NEAR
          PUSH  AX
          PUSH  BX
          PUSH  CX
          PUSH  DX
          CMP   AL, 5
          JAE   LS_PORTB
          DEC   AL                    ; 0...3 = numarul bitului din portul C
          SHL   AL, 1                 ; bitii 3-1 ai cuvantului BSR
          OR    AH, AH
          JNZ   LS_SCRIE              ; aprins -> S/R = 0
          OR    AL, 01h               ; stins  -> S/R = 1
LS_SCRIE: MOV   DX, P55_CMD
          OUT   DX, AL                ; bitul 7 = 0 -> mod BSR
          JMP   LS_GATA
LS_PORTB: ADD   AL, 1                 ; LED5 -> bitul 6, LED6 -> bitul 7
          MOV   CL, AL
          MOV   BL, 01h
          SHL   BL, CL
          MOV   AL, IMG_B
          OR    AH, AH
          JZ    LS_STINGE
          NOT   BL
          AND   AL, BL                ; bit = 0 -> aprins
          JMP   LS_IMAGINE
LS_STINGE:
          OR    AL, BL                ; bit = 1 -> stins
LS_IMAGINE:
          MOV   IMG_B, AL
          MOV   DX, P55_B
          OUT   DX, AL
LS_GATA:  POP   DX
          POP   CX
          POP   BX
          POP   AX
          RET
LED_SET   ENDP
```

## 3.8 Afișarea unui caracter hexa pe un rang

```asm
; DISP_HEX - intrare: AL = valoarea (0...0Fh), AH = rangul (0...5)
DISP_HEX  PROC  NEAR
          PUSH  AX
          PUSH  BX
          PUSH  DX
          PUSH  SI
          MOV   BL, AH                ; BL = rangul
          AND   AL, 0Fh
          XOR   AH, AH
          MOV   SI, OFFSET TAB7SEG
          ADD   SI, AX
          MOV   BH, [SI]              ; BH = codul segmentelor
          MOV   DX, P55_A             ; stinge segmentele pe durata comutarii
          XOR   AL, AL
          OUT   DX, AL
          MOV   AL, IMG_B             ; selecteaza rangul (PB0-PB2)
          AND   AL, 0F8h
          AND   BL, 07h
          OR    AL, BL
          MOV   IMG_B, AL
          MOV   DX, P55_B
          OUT   DX, AL
          MOV   AL, BH                ; aprinde segmentele cerute
          MOV   DX, P55_A
          OUT   DX, AL
          POP   SI
          POP   DX
          POP   BX
          POP   AX
          RET
DISP_HEX  ENDP
```

Stingerea segmentelor înainte de schimbarea rangului este necesară pentru a
evita „umbrele” (aprinderea scurtă a segmentelor vechi pe rangul nou).

## 3.9 Reîmprospătarea afișajului

```asm
; DISP_REFRESH - afiseaza, pe rand, cate un rang din BUF_AF
DISP_REFRESH PROC NEAR
          PUSH  AX
          PUSH  BX
          PUSH  SI
          MOV   AL, RANG
          INC   AL
          CMP   AL, 6
          JB    DR_OK
          XOR   AL, AL
DR_OK:    MOV   RANG, AL
          MOV   AH, AL
          XOR   BH, BH
          MOV   BL, AL
          MOV   SI, OFFSET BUF_AF
          ADD   SI, BX
          MOV   AL, [SI]
          CALL  DISP_HEX
          POP   SI
          POP   BX
          POP   AX
          RET
DISP_REFRESH ENDP
```

## 3.10 Programul principal (exemplu de utilizare)

```asm
START:    MOV   AX, DATE
          MOV   DS, AX
          MOV   AX, STIVA
          MOV   SS, AX
          MOV   SP, OFFSET VARF
          CALL  INIT_8255
          CALL  INIT_8251
BUCLA:    CALL  KBD_SCAN              ; citeste tastatura
          JC    FARA_TASTA
          MOV   TASTA, AL
          MOV   AH, 0
          CALL  DISP_HEX              ; afiseaza codul pe rangul 0
          MOV   AL, TASTA
          ADD   AL, '0'
          CALL  SER_TX                ; il transmite pe interfata seriala
          MOV   AL, TASTA
          CALL  PAR_TX                ; si pe interfata paralela
          MOV   AX, 0101h
          CALL  LED_SET               ; aprinde LED1
          JMP   BUCLA
FARA_TASTA:
          MOV   AX, 0001h
          CALL  LED_SET               ; stinge LED1
          JMP   BUCLA
```

---

# 4. Bibliografie

1. Intel Corporation – *iAPX 86/88, 186/188 User's Manual. Hardware Reference*,
   Santa Clara, 1985.
2. Intel Corporation – *8086 16-Bit HMOS Microprocessor* (fișă de catalog),
   1990.
3. Intel Corporation – *8284A Clock Generator and Driver for iAPX 86, 88
   Processors* (fișă de catalog), 1987.
4. Intel Corporation – *8251A Programmable Communication Interface* (fișă de
   catalog), 1986.
5. Intel Corporation – *8255A Programmable Peripheral Interface* (fișă de
   catalog), 1986.
6. STMicroelectronics – *M27C2048, 2 Mbit (128 Kb × 16) UV EPROM* (fișă de
   catalog).
7. Texas Instruments – *SN74LS138, SN74LS244, SN74LS245, SN74LS373, SN74LS393,
   ULN2803A* (fișe de catalog).
8. Maxim Integrated – *MAX232 Dual EIA-232 Drivers/Receivers* (fișă de catalog).
9. Gh. Toacșe, D. Nicula – *Electronică digitală*, Editura Tehnică, București.
10. M. Mureșan – *Microprocesoare și microcontrolere*, note de curs.
11. Documentația EasyEDA: <https://docs.easyeda.com> (formatul de fișier și
    editorul de scheme folosit pentru anexele 1 – 5).

---

# 5. Anexe – schemele electrice

| Anexa | Planșa | Fișier EasyEDA | Fișier PDF (A3) |
|---|---|---|---|
| 1 | Unitatea centrală | `easyeda/1-unitate-centrala.json` | `scheme-pdf/1-unitate-centrala.pdf` |
| 2 | Conectarea memoriilor | `easyeda/2-memorie.json` | `scheme-pdf/2-memorie.pdf` |
| 3 | Interfața serială și decodificarea I/O | `easyeda/3-interfata-seriala.json` | `scheme-pdf/3-interfata-seriala.pdf` |
| 4 | Interfața paralelă, tastatura, led-urile | `easyeda/4-interfata-paralela.json` | `scheme-pdf/4-interfata-paralela.pdf` |
| 5 | Modulul de afișare cu 6 ranguri | `easyeda/5-afisaj.json` | `scheme-pdf/5-afisaj.pdf` |

Toate schemele sunt desenate cu **fire trase** între pini (nu numai cu etichete
de rețea); etichetele sunt folosite exclusiv pentru semnalele care trec de pe o
planșă pe alta și pentru alimentare (VCC, GND). Formatul planșelor este A3.
