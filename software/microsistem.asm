;==================================================================
;  MICROSISTEM CU MICROPROCESORUL 8086
;  Rutine de deservire: 8251A (serial), 8255A (paralel),
;  minitastatura cu 12 contacte, 6 LED-uri, afisaj 7 segmente / 6 ranguri
;
;  Harta de memorie : SRAM  00000h - 0FFFFh  (64 KB, 2 x 62512)
;                     EPROM E0000h - FFFFFh  (128 KB, 1 x 27C2048)
;  Adrese de I/O    : 8251A 0AF0h / 0AF2h    (S1 in pozitia 1-2)
;                     8255A 0D70h - 0D76h    (S2 in pozitia 1-2)
;  Toate programele sunt scrise sub forma de subrutine (PROC NEAR).
;==================================================================

;------------------------------------------------------------------
; 1. CONSTANTE (adresele porturilor)
;------------------------------------------------------------------
P51_DAT   EQU   0AF0h         ; 8251A - registrul de date
P51_CMD   EQU   0AF2h         ; 8251A - comanda (scriere) / stare (citire)

P55_A     EQU   0D70h         ; 8255A - portul A (segmente / date paralele)
P55_B     EQU   0D72h         ; 8255A - portul B (rang, coloane, LED5-6)
P55_C     EQU   0D74h         ; 8255A - portul C (LED1-4, linii tastatura)
P55_CMD   EQU   0D76h         ; 8255A - registrul de comanda

MOD_8251  EQU   4Eh           ; 01001110b: x16, 8 biti, fara paritate, 1 stop
CMD_8251  EQU   37h           ; 00110111b: TxEN, DTR, RxEN, ER, RTS
CMD_8255  EQU   88h           ; 10001000b: mod 0, PA ies., PB ies.,
                              ;            PC inferior ies., PC superior intr.

;------------------------------------------------------------------
; 2. ZONA DE DATE (in SRAM)
;------------------------------------------------------------------
DATE      SEGMENT PARA PUBLIC 'DATA'
IMG_B     DB    ?             ; imaginea portului B (scris numai la iesire)
IMG_C     DB    ?             ; imaginea portului C inferior
BUF_AF    DB    6 DUP(?)      ; codurile de segmente pentru cele 6 ranguri
RANG      DB    ?             ; rangul afisat la ultima reimprospatare
TASTA     DB    ?             ; ultima tasta citita

; codurile celor 16 caractere hexazecimale (a = bit 0 ... g = bit 6, dp = bit 7)
TAB7SEG   DB    3Fh, 06h, 5Bh, 4Fh, 66h, 6Dh, 7Dh, 07h
          DB    7Fh, 6Fh, 77h, 7Ch, 39h, 5Eh, 79h, 71h
DATE      ENDS

STIVA     SEGMENT PARA STACK 'STACK'
          DW    128 DUP(?)
VARF      LABEL WORD
STIVA     ENDS

;------------------------------------------------------------------
; 3. PROGRAMUL PRINCIPAL SI SUBRUTINELE
;------------------------------------------------------------------
COD       SEGMENT PARA PUBLIC 'CODE'
          ASSUME CS:COD, DS:DATE, SS:STIVA

;==================================================================
; START - initializarea microsistemului
;==================================================================
START     PROC  FAR
          MOV   AX, DATE
          MOV   DS, AX
          MOV   AX, STIVA
          MOV   SS, AX
          MOV   SP, OFFSET VARF

          CALL  INIT_8255             ; programarea interfetei paralele
          CALL  INIT_8251             ; programarea interfetei seriale

;--- bucla principala (exemplu de utilizare a subrutinelor) --------
BUCLA:
          CALL  KBD_SCAN              ; AL = codul tastei, CF = 1 daca nu e apasata
          JC    FARA_TASTA
          MOV   TASTA, AL
          MOV   AH, 0                 ; rangul 0
          CALL  DISP_HEX              ; afiseaza codul tastei pe primul rang
          MOV   AL, TASTA
          ADD   AL, '0'               ; converteste in caracter ASCII
          CALL  SER_TX                ; il transmite pe interfata seriala
          MOV   AL, TASTA
          CALL  PAR_TX                ; si pe interfata paralela
          MOV   AL, 1
          MOV   AH, 1
          CALL  LED_SET               ; aprinde LED1 cat timp tasta e apasata
          JMP   BUCLA
FARA_TASTA:
          MOV   AL, 1
          MOV   AH, 0
          CALL  LED_SET               ; stinge LED1
          JMP   BUCLA
START     ENDP

;==================================================================
; INIT_8251 - programarea interfetei seriale
; Intrare : -
; Iesire  : 8251A programat 9600 bauzi (factor 16), 8 biti, 1 stop,
;           fara paritate, emisie si receptie validate
; Modifica: AL, DX, flags
;==================================================================
INIT_8251 PROC  NEAR
          MOV   DX, P51_CMD
          XOR   AL, AL                ; 3 octeti nuli: aduce circuitul
          OUT   DX, AL                ; intr-o stare cunoscuta, indiferent
          CALL  PAUZA_SCURTA          ; de faza in care a fost gasit
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, 40h               ; 01000000b = reset intern
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, MOD_8251          ; cuvantul de mod (asincron)
          OUT   DX, AL
          CALL  PAUZA_SCURTA
          MOV   AL, CMD_8251          ; cuvantul de comanda
          OUT   DX, AL
          RET
INIT_8251 ENDP

;==================================================================
; SER_TX - emisia unui caracter pe interfata seriala
; Intrare : AL = caracterul de transmis
; Iesire  : -   (se asteapta pana cand emitatorul este liber)
; Modifica: flags
;==================================================================
SER_TX    PROC  NEAR
          PUSH  AX
          PUSH  BX
          PUSH  DX
          MOV   BL, AL                ; salveaza caracterul
          MOV   DX, P51_CMD
TX_AST:   IN    AL, DX                ; citeste registrul de stare
          TEST  AL, 01h               ; TxRDY = 1 ?
          JZ    TX_AST
          MOV   AL, BL
          MOV   DX, P51_DAT
          OUT   DX, AL                ; depune caracterul in registrul de date
          POP   DX
          POP   BX
          POP   AX
          RET
SER_TX    ENDP

;==================================================================
; SER_RX - receptia unui caracter de pe interfata seriala
; Intrare : -
; Iesire  : AL = caracterul receptionat, CF = 0
;           CF = 1 daca s-a semnalat eroare (paritate / depasire / cadru)
; Modifica: AL, flags
;==================================================================
SER_RX    PROC  NEAR
          PUSH  DX
          MOV   DX, P51_CMD
RX_AST:   IN    AL, DX                ; asteapta un caracter complet
          TEST  AL, 02h               ; RxRDY = 1 ?
          JZ    RX_AST
          TEST  AL, 38h               ; PE + OE + FE
          JNZ   RX_EROARE
          MOV   DX, P51_DAT
          IN    AL, DX                ; preia caracterul
          CLC
          POP   DX
          RET
RX_EROARE:
          MOV   AL, CMD_8251          ; ER = 1 -> sterge indicatorii de eroare
          OUT   DX, AL
          MOV   DX, P51_DAT
          IN    AL, DX                ; goleste registrul de receptie
          STC
          POP   DX
          RET
SER_RX    ENDP

;==================================================================
; INIT_8255 - programarea interfetei paralele
; Intrare : -
; Iesire  : 8255A in mod 0; PA, PB si PC inferior iesiri, PC superior intrare;
;           segmentele stinse, LED-urile stinse, coloanele tastaturii in 1
; Modifica: AL, DX, flags
;==================================================================
INIT_8255 PROC  NEAR
          MOV   DX, P55_CMD
          MOV   AL, CMD_8255
          OUT   DX, AL                ; cuvantul de comanda 88h

          MOV   DX, P55_A             ; toate segmentele stinse
          XOR   AL, AL
          OUT   DX, AL

          MOV   AL, 0FFh              ; PB0-PB2 = 7 (niciun rang selectat),
          MOV   IMG_B, AL             ; PB3-PB5 = 1 (coloane inactive),
          MOV   DX, P55_B             ; PB6, PB7 = 1 (LED5, LED6 stinse)
          OUT   DX, AL

          MOV   AL, 0Fh               ; PC0-PC3 = 1 -> LED1...LED4 stinse
          MOV   IMG_C, AL
          MOV   DX, P55_C
          OUT   DX, AL
          RET
INIT_8255 ENDP

;==================================================================
; PAR_TX - emisia unui caracter pe interfata paralela (conectorul J2)
; Intrare : AL = caracterul de transmis
; Iesire  : caracterul pe PA0-PA7, urmat de un impuls de strob pe PB7
; Modifica: flags
;==================================================================
PAR_TX    PROC  NEAR
          PUSH  AX
          PUSH  DX
          MOV   DX, P55_A
          OUT   DX, AL                ; datele pe PA0-PA7
          MOV   AL, IMG_B
          AND   AL, 7Fh               ; STROBE# = 0
          MOV   DX, P55_B
          OUT   DX, AL
          NOP                         ; latimea impulsului > 1 us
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

;==================================================================
; KBD_SCAN - scanarea minitastaturii (3 coloane x 4 linii = 12 contacte)
; Intrare : -
; Iesire  : AL = codul tastei apasate (0...11), CF = 0
;           AL = 0FFh si CF = 1 daca nu este apasata nicio tasta
;           codul = 3 * numarul liniei + numarul coloanei
; Modifica: AL, flags
;==================================================================
KBD_SCAN  PROC  NEAR
          PUSH  BX
          PUSH  CX
          PUSH  DX
          XOR   BH, BH                ; BH = numarul coloanei (0...2)
KS_COL:
          MOV   AL, IMG_B
          OR    AL, 38h               ; toate coloanele in 1
          MOV   CL, BH
          MOV   BL, 08h
          SHL   BL, CL                ; bitul coloanei curente (PB3...PB5)
          NOT   BL
          AND   AL, BL                ; numai coloana curenta in 0
          MOV   DX, P55_B
          OUT   DX, AL
          MOV   CX, 20                ; asteapta stabilizarea liniilor
KS_PAUZA: LOOP  KS_PAUZA
          MOV   DX, P55_C
          IN    AL, DX                ; citeste PC4-PC7 (liniile)
          AND   AL, 0F0h
          CMP   AL, 0F0h
          JNE   KS_GASIT              ; o linie este in 0 -> tasta apasata
          INC   BH
          CMP   BH, 3
          JB    KS_COL
          MOV   AL, 0FFh              ; nicio tasta apasata
          STC
          JMP   KS_IESIRE
KS_GASIT:
          MOV   CL, 4
          SHR   AL, CL                ; liniile ajung in bitii 0...3
          XOR   BL, BL                ; BL = numarul liniei
KS_LINIE: TEST  AL, 01h
          JZ    KS_COD
          SHR   AL, 1
          INC   BL
          CMP   BL, 4
          JB    KS_LINIE
KS_COD:
          MOV   AL, BL
          MOV   BL, 3
          MUL   BL                    ; AX = linia * 3
          ADD   AL, BH                ; + coloana
          CLC
KS_IESIRE:
          PUSHF                       ; CF trebuie pastrat
          PUSH  AX
          MOV   AL, IMG_B             ; coloanele revin in 1 (repaus)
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

;==================================================================
; LED_SET - aprinderea / stingerea unui LED
; Intrare : AL = numarul LED-ului (1...6)
;           AH = 1 -> aprins, AH = 0 -> stins
; Iesire  : -    (LED1...LED4 = PC0...PC3, LED5 = PB6, LED6 = PB7;
;                 nivelul 0 pe pin inseamna LED aprins)
; Modifica: flags
;==================================================================
LED_SET   PROC  NEAR
          PUSH  AX
          PUSH  BX
          PUSH  CX
          PUSH  DX
          CMP   AL, 5
          JAE   LS_PORTB
;--- LED1...LED4: bitii PC0...PC3, prin comanda BSR a lui 8255 ----
          DEC   AL                    ; 0...3 = numarul bitului din portul C
          SHL   AL, 1                 ; bitii 3-1 ai cuvantului BSR
          OR    AH, AH
          JNZ   LS_SCRIE              ; aprins -> S/R = 0
          OR    AL, 01h               ; stins  -> S/R = 1
LS_SCRIE: MOV   DX, P55_CMD
          OUT   DX, AL                ; bitul 7 = 0 -> mod BSR
          JMP   LS_GATA
;--- LED5, LED6: bitii PB6, PB7, prin imaginea portului B ---------
LS_PORTB: ADD   AL, 1                 ; LED5 -> bitul 6, LED6 -> bitul 7
          MOV   CL, AL
          MOV   BL, 01h
          SHL   BL, CL                ; masca bitului
          MOV   AL, IMG_B
          OR    AH, AH
          JZ    LS_STINGE
          NOT   BL
          AND   AL, BL                ; bit = 0 -> LED aprins
          JMP   LS_IMAGINE
LS_STINGE:
          OR    AL, BL                ; bit = 1 -> LED stins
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

;==================================================================
; DISP_HEX - afisarea unui caracter hexazecimal pe un rang al afisajului
; Intrare : AL = valoarea de afisat (0...0Fh)
;           AH = rangul (0...5)
; Iesire  : rangul ramane aprins pana la urmatorul apel
; Modifica: flags
;==================================================================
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
          XOR   AL, AL                ; (altfel apar "umbre" pe rangul vecin)
          OUT   DX, AL

          MOV   AL, IMG_B             ; selecteaza rangul pe PB0-PB2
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

;==================================================================
; DISP_REFRESH - reimprospatarea celor 6 ranguri (multiplexare)
; Se apeleaza ciclic (din bucla principala sau dintr-o rutina de
; intrerupere de ceas), de 300...600 ori pe secunda.
; Intrare : BUF_AF = codurile hexa ale celor 6 ranguri
; Iesire  : -
; Modifica: flags
;==================================================================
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
          MOV   AH, AL                ; AH = rangul curent
          XOR   BH, BH
          MOV   BL, AL
          MOV   SI, OFFSET BUF_AF
          ADD   SI, BX
          MOV   AL, [SI]              ; valoarea hexa a rangului
          CALL  DISP_HEX
          POP   SI
          POP   BX
          POP   AX
          RET
DISP_REFRESH ENDP

;==================================================================
; PAUZA_SCURTA - intarziere de cateva microsecunde (recuperarea 8251A)
;==================================================================
PAUZA_SCURTA PROC NEAR
          PUSH  CX
          MOV   CX, 8
PS_BUCLA: LOOP  PS_BUCLA
          POP   CX
          RET
PAUZA_SCURTA ENDP

COD       ENDS
          END   START
