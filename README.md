# Microsistem cu microprocesorul 8086 — proiect complet

Proiect pentru disciplina **Proiectarea cu Microprocesoare** (CTI, 2025–2026),
conform cerinței din regulament: 8086, 128 KB EPROM cu 27C2048, 64 KB SRAM cu
62512, interfață serială 8251 (0AF0h–0AF2h / 0BF0h–0BF2h, comutator S1),
interfață paralelă 8255 (0D70h–0D76h / 0C70h–0C76h, comutator S2), minitastatură
cu 12 contacte, 6 led-uri și modul de afișare cu 7 segmente și 6 ranguri.

## Ce conține folderul

| Director | Conținut |
|---|---|
| `easyeda/` | schemele în format EasyEDA (câte un fișier pe planșă + un fișier cu toate cele 5 planșe) |
| `scheme-pdf/` | aceleași scheme, A3, gata de tipărit (și un PDF cu toate planșele) |
| `preview/` | previzualizări PNG/SVG ale planșelor |
| `doc/` | documentația proiectului: `.docx` (editabil) și sursa `.md` |
| `software/` | `microsistem.asm` — toate rutinele cerute |
| `tools/` | generatorul schemelor (Python) — permite regenerarea după orice modificare |

## Planșele

1. **Unitatea centrală** — 8086 în mod minim, 8284A (cuarț 15 MHz), reset,
   demultiplexarea adreselor cu 3 × 74LS373, buffere de date 2 × 74LS245.
2. **Conectarea memoriilor** — EPROM 27C2048 (E0000h–FFFFFh), 2 × SRAM 62512
   (00000h–0FFFFh, bancuri par/impar cu A0 și BHE#), decodificator 74LS138.
3. **Interfața serială și decodificarea I/O** — 8251A, MAX232, DB9, tact de baud
   (74LS393), decodificarea completă a adreselor cu 74LS30 + 74LS138 + 74LS32 și
   microcomutatoarele S1, S2.
4. **Interfața paralelă, tastatura și led-urile** — 8255A, matrice 3 × 4 cu 12
   contacte, 6 led-uri, conector paralel J2.
5. **Modulul de afișare cu 6 ranguri** — 74LS244 + rezistențe de 330 Ω,
   74HC238 + ULN2803 pentru selecția rangului, 6 afișaje cu catod comun.

Toate conexiunile dintre pinii de pe aceeași planșă sunt **fire trase**;
etichetele de rețea sunt folosite numai pentru semnalele care trec de pe o planșă
pe alta (A0–A19, D0–D15, RD#, WR#, M/IO#, RESET, PCLK, PA/PB) și pentru
alimentare (VCC, GND).

## Cum deschizi schemele în EasyEDA

1. Intră pe <https://easyeda.com/editor> (**EasyEDA Standard Edition**).
2. **File → Open → EasyEDA...** și alege un fișier din `easyeda/`:
   - `Microsistem-8086-EasyEDA.json` — toate cele 5 planșe într-un singur
     document;
   - `1-unitate-centrala.json` … `5-afisaj.json` — câte o planșă.
3. Dacă varianta de mai sus nu se deschide, încearcă fișierele `*-raw.json`
   (același conținut, dar fără „ambalajul” de proiect).

După deschidere poți edita orice: muta componente, adăuga fire, genera lista de
componente (**Design → BOM**) sau exporta PDF/PNG direct din EasyEDA.

## Ce mai trebuie completat

În `tools/build.py`, dicționarul `META` conține numele, grupa și data care apar
în indicatorul (title block-ul) fiecărei planșe:

```python
META = {
    "name": "Bolosin Emanuel",
    "group": "CTI RO III, 1.1 TI",
    "date": "15.12.2025",
}
```

După modificare, se regenerează totul cu:

```bash
cd tools
python3 build.py          # scheme: EasyEDA + PDF + PNG + SVG
python3 make_docx.py      # documentația .docx
```

## Verificări automate

La fiecare generare, scriptul extrage netlista din geometria desenului și
verifică:

- că nu există **scurtcircuite** (două rețele diferite unite accidental);
- că fiecare rețea este **continuă** (nu e ruptă în grupuri separate);
- că niciun fir nu trece **prin corpul** unui simbol;
- care pini au rămas **neconectați** (cei marcați `NC` sunt intenționați).

Toate cele 5 planșe trec aceste verificări fără erori.
