# Inbetriebnahme Mainboard rev B1 (fertig gelötet)

Stand 30.11.2026. Die Platine ist laut Foto vom 30.11. bis auf den XT30 (J1) vollständig bestückt; Pyro 3/4
(J19/J20) bleiben wie geplant leer.

![Abgleich Foto gegen Layout](../../docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg)

Die [Lötanleitung](LOETANLEITUNG_revB1.pdf) misst nach jeder Stufe. Weil jetzt alles auf einmal drauf ist,
holt diese Anleitung die Messungen in einer festen **Einschaltreihenfolge** nach: erst ohne Spannung, dann
1S ohne Teensy, dann Teensy, zuletzt 2S. Bei jedem Schritt gilt: **stimmt ein Wert nicht, nicht weitergehen.**
Sollwerte und Fehlerbilder stehen ausführlich in der Lötanleitung (Kapitel 1–7) und in
[`firmware/Tischtest_revB1.md`](../../firmware/Tischtest_revB1.md).

Messergebnisse bitte in [`docs/BUILD.md`](../../docs/BUILD.md) §3a eintragen (oder mir die Zahlen schicken).

## Anschlüsse und Hauptschalter

![Einspeisung, Schalter und Ladeanschlüsse](../../docs/img/foto/2026-11-30_mainboard_revB1_anschluesse.jpg)

| Stecker | Wofür | Spannung | Pin 1 |
|---|---|---|---|
| **J2** J_BAT1 (JST-PH 2) | 1S-Akku: Teensy, 5-V-Wandler, LoRa, GPS, LEDs | 3,0–4,2 V (Tisch 4,0 V) | Plus |
| **J1** J_BAT2 (XT30, noch nicht gelötet) | 2S-Akku: Servos, Rollmotor, Pyro | 6,0–8,4 V (Tisch 7,4 V) | Plus |
| **J18** J_CHG2 (JST-PH 2) | 2S-Ladeanschluss, liegt **parallel zu J1** (gleiches Netz VBAT2_RAW, vor Verpolschutz und F1) | wie J1, höchstens ≈ 1–2 A | Plus |
| **J3** J_SW (JST-PH 4) | Hauptschalter | führt nur Gate-Strom (µA) | – |
| **J17** J_CHG1 (JST-PH 3) | USB-C-Ladebuchse am Schalterbrett: 1 VBUS, 2 GND, 3 Lade-LED (Kathode) | 5 V | VBUS |
| **J4** J_ARM (JST-XH 2) | Schlüsselschalter Pyro | führt Pyro-Strom (≥ 5 A) | VBAT_PROT |

**So funktioniert der Hauptschalter.** Der Akkustrom bleibt auf der Platine; zwei P-FET-Lastschalter (Q7 für
1S, Q6 für 2S) sind aus, solange ihr Gate offen ist. J3 führt die Gates heraus:

```
J3 Pin 1 (SW1_G) ──┐ Pol a      J3 Pin 3 (SW2_G) ──┐ Pol b
J3 Pin 2 (GND)  ───┘ zu = 1S an  J3 Pin 4 (GND_PWR) ┘ zu = 2S an
```

Eingebaut wird ein **zweipoliger Schiebeschalter (DPDT, „2 × UM“, Einkaufsliste 3.4)** am Schalterbrett in
Luke B, verbunden über ein vierpoliges JST-PH-Kabel: Pol a schließt Pin 1 mit Pin 2, Pol b Pin 3 mit Pin 4.
Dünne Litze reicht (nur Mikroampere). Pol a und b nicht vertauschen oder verbinden: GND und GND_PWR laufen
erst am Sternpunkt zusammen. **Ohne gestecktes Kabel ist die Rakete aus.** Laden geht auch ausgeschaltet,
weil J17 und J18 vor den Lastschaltern sitzen.

Wo das in der Rakete sitzt (Schalterbrett hinter Luke B in Rohr B, 270°; gedruckt aus
`cad/export/modular/Schalterbrett.stl`):

![Schalterbrett an Luke B](../../docs/img/cad/schalterbrett_luke_b.png)

Auf dem Tisch ersetzen die Lötbrücken **JP1** (1S) und **JP2** (2S) den Schalter. Besser gleich das
Schalterkabel bauen und damit testen: Eine zugelötete Brücke schaltet dauerhaft ein und muss vor dem Flug
wieder offen sein, sonst ist der Schalter wirkungslos.

- **Ohne Löten (empfohlen):** einen JST-PH-4-Stecker mit zwei kurzen Drahtschlaufen (Pin 1–2 und Pin 3–4)
  als „Tisch-Schalter“ oder gleich den Schiebeschalter am Kabel. Stecker raus = aus.
- **Falls JP1/JP2 schon zu sind:** vor dem Umstieg auf Akku und Schalter mit Entlötlitze und Flussmittel
  wieder öffnen, bis zwischen den beiden Pads kein Durchgang mehr piept. Gegenprobe mit Akku, Schalter
  aus: TP VSYS_IN ≈ 0 V (1S) und TP VBAT_PROT ≈ 0 V (2S). Erst dann ist der Schalter wirksam.

**Netzteil-Polarität:** fertige JST-PH-Akkukabel gibt es mit beiden Belegungen. Vor dem ersten Stecken am
Kabel mit dem Multimeter prüfen, dass Plus auf Pin 1 kommt (Q1/Q2 schützen gegen Verpolung, aber dann bleibt
die Platine einfach tot). Die Minus-Pole beider Akkus sind auf der Platine verbunden; zwei getrennte
Netzteilkanäle sind in Ordnung. Der USB des Teensy versorgt nur Teensy und Sensoren, nicht 5V_SYS.

## 0. Reinigen und Sichtprüfung (ohne Spannung)

1. **Flussmittel abwaschen.** Auf dem Foto glänzen viele Rückstände, vor allem um U12/U13, FB1, R14/L2 und
   zwischen den Teensy-Leisten. Isopropanol und Pinsel, trocken föhnen. Den Aufkleber auf dem Summer
   („Remove seal after washing“) erst **nach** dem Waschen abziehen.
2. Unter der Lupe auf Brücken sehen: U12 und U13 (TSSOP-16), U6 (VSSOP-10), U8, U11, LED1/LED2, die
   GH-Stecker J11/J13/J14, die **rechte E22-Padreihe gegen die Lötringe der linken Teensy-Leiste**.
3. Polung: C4/C5 (Balken = Plus = Pad 1), BZ1 („+“ an Pad 1), LED1/LED2 (Pin-1-Ecke am roten Ring der
   Lötanleitung).

## 1. Widerstand gegen GND (Ohmmeter, Teensy nicht gesteckt)

Minus an **TP GND**. Kein Wert darf piepen; bei Kondensatoren steigt die Anzeige langsam, das ist normal.

| Messung | Soll | Wenn nicht |
|---|---|---|
| TP VSYS_IN, TP 5V_SYS, TP 3V3_RF, TP 3V3_EXP | kein Piepen | Brücke suchen, nicht einschalten |
| TP VBAT_PROT, TP VSERVO | kein Piepen | C4/C5 verpolt? F1, D2/D3 |
| Plus von C16 (TEENSY_VIN) | kein Piepen | D1, Sockel A1 |
| U12 Pin 16 (3V3) gegen GND | kein Piepen | Brücke an U12/U13 |
| R15 im Schaltkreis | ≈ 110–130 kΩ | < 50 kΩ: Brücke an U2-FB; offen: Lötstelle |
| R14 im Schaltkreis | ≈ 400–680 kΩ | Lötstelle; Wert vertauscht? |
| FB1 (beide Pads) | < 1 Ω | Lötstelle |
| Nachbarpins von U6 | Pin 6 (3V3) nicht an Pin 7 (GND) | Brücke |

## 2. 1S einschalten, ohne Teensy

Labornetzteil **4,0 V, Strombegrenzung 100 mA** an J2 (J_BAT1): Pin 1 Plus, Pin 2 Minus (Bild oben).
1S-Lastschalter schließen: Schalter Pol a (J3 Pin 1–2) oder Lötbrücke **JP1**. Gegenprobe: mit offenem
Schalter muss TP VSYS_IN ≈ 0 V zeigen. Das E22 bekommt jetzt Strom, sendet aber nichts, solange ihm niemand
Daten schickt (ohne Teensy ohnehin nicht). Die Antenne muss erst vor dem ersten Senden dran sein (Schritt 4).

| Messung | Wo | Soll | Wenn nicht |
|---|---|---|---|
| Strom | Netzteil | unter ≈ 40 mA (Wandler, LDOs, LEDs aus, E22 im Ruhezustand) | über 80 mA **sofort aus**: Kurzschluss oder verdrehtes Teil |
| VSYS_IN | TP VSYS_IN | Netzteil minus < 0,1 V | F2, Q2, Q7, JP1 |
| 5V_SYS | TP 5V_SYS | 4,85–5,15 V | ≈ 0,8 V: R15 offen; > 5,2 V: R14/R15 vertauscht |
| TEENSY_VIN | Plus von C16 | 4,5–4,9 V | D1 |
| 3V3_RF | TP 3V3_RF | 3,20–3,40 V | U3 verdreht, E22 Brücke |
| 3V3_EXP | TP 3V3_EXP | 3,20–3,40 V | U14 |
| Spannungsfenster | Netzteil auf 3,0 V und 4,2 V | 5V_SYS bleibt 4,85–5,15 V | U2/L2 |
| Abschaltschwelle | langsam auf 2,6 V, dann auf 3,3 V | aus unter 2,7 V, an ab 3,1 V | R16/R17 |

Optional der Lader U11: 5 V an J17 Pin 1, GND an Pin 2, leerer 1S-Akku an J_BAT1 statt Netzteil →
Ladestrom ≤ 500 mA, Ende bei 4,2 V.

`python tools/bench_test.py` (im Ordner `firmware`) fragt diese Schienen ab und prüft die Bereiche.

## 3. Teensy stecken, Testfirmware

1. Netzteil aus. Teensy einsetzen, **USB-Buchse zur Spitze** (zu den Pyro-Steckern J9/J10; auf dem Foto
   unten). VIN-VUSB-Brücke auf dem Teensy **nicht** trennen.
2. 1S wieder an, Strombegrenzung jetzt **300 mA** (Teensy ≈ 100 mA). USB anstecken.
3. Im Ordner `firmware`:

   ```powershell
   python tools/check_board_pins.py
   ```

   ```powershell
   pio run -e revb_test -t upload
   ```

4. **Werkbank starten** (Oberfläche im Browser, Live-Daten, Prüfungen als Knöpfe):

   ```powershell
   python tools/werkbank.py
   ```

   Sie sucht den Teensy selbst (sonst `--port COM7`). Reiter **Live**: Beschleunigung, Drehrate, Magnetfeld,
   Höhe, Akkus, Strom, Temperatur als Verlauf und die Lage in 3D; „Aufzeichnen“ schreibt CSV. Reiter
   **Prüfungen**: alles ohne Bewegung, Bestückungsliste, Bericht. Seit 30.11. steht die Bestückungsliste ab
   Werk auf der fertigen Platine (INA239 und LoRa an, GPS aus); erst `fit gps on`, wenn das NEO-6M an J11
   steckt. Ohne Oberfläche dasselbe mit:

   ```powershell
   python tools/bench_test.py --no-2s
   ```

   oder in `pio device monitor`: `all`, dann `mem`.

Erwartet: `imu_whoami OK 0x70`, `imu_rate OK ≈ 960 Hz`, beide IMU-Selbsttests OK, `baro1 OK` (≈ 100 000 Pa),
`mag OK`, `sht OK`, `ina_id OK`, `mem` mit PSRAM 8 MB und erkanntem QSPI-Flash; baro2 und
ADXL `NICHT_ERKANNT` (DNP). 2S-Kanäle melden `SKIP`. Fehlerbilder: Lötanleitung Kapitel 7, Schritt A.

**Erstes Mal an echter Hardware:** Werkbank, `stream` und der LSM6DSV16X-Treiber sind bisher nur gegen die
simulierte Platine gelaufen. Hakt die Oberfläche, im Reiter **Konsole** oder in `pio device monitor` weiter;
die Befehle sind dieselben. Was komisch aussieht, bitte als Ausgabe oder Screenshot festhalten.

## 4. 2S-Zweig

**J1 (XT30) fehlt noch.** Für die Messungen ohne Last geht der 2S-Zweig auch über **J18** (JST-PH 2,
parallel zu J1, gleicher Verpolschutz und F1). Für Servos und Rollmotor (Ströme über 1 A) den XT30 einlöten
(Pin 1 = Plus). Ohne 2S laufen Servos, Rollmotor, Pyro und die INA239-Busspannung nicht, die Tests melden
dann `SKIP`.

Netzteil Kanal 2: **7,4 V, 100 mA** an J18 oder J1, 1S bleibt an. Schalter Pol b schließen (J3 Pin 3–4)
oder **JP2**.
ARM (J4) offen.

| Messung | Wo | Soll | Wenn nicht |
|---|---|---|---|
| Strom 2S | Netzteil Kanal 2 | unter 10 mA | über 30 mA aus: C4/C5 verpolt |
| VBAT_PROT | TP VBAT_PROT | Netzteil minus < 0,1 V | F1, Q1, Q6, JP2 |
| VSERVO | TP VSERVO | VBAT_PROT minus < 0,05 V | Shunt R_SH1 |
| ARM aus / ein | D2 (VBAT_ARMED) gegen GND, J4 kurz brücken | ≈ 0 V / ≈ VBAT_PROT | J4, ARM-Pfad |

Danach Strombegrenzung für Servos auf ≈ 2 A, Servos und Motor anstecken:

```powershell
python tools/bench_test.py --full
```

Fragt nach LEDs rot/grün/blau/weiß, Summer, Kamera-Trigger, Servos 1–4, Rollmotor, LoRa (Register lesen, dann **sendet** es `KARTONAUT PING`: Antenne vorher **an die IPEX-Buchse**,
Bodenstation an), GPS, SD-Karte. `ina` zeigt dann Busspannung ≈ 2S und Strom ≈ 0 ohne Last.

## 5. Pyro, nur mit Glühlämpchen

An J_PYRO1 ein Glühlämpchen oder 2 Ω, **nie einen Anzünder**. J_ARM brücken, dann `pyro 1 500` und `JA`
eintippen. Danach J_ARM öffnen, dasselbe für Pyro 2.

## 6. Watchdog und Kalibrierung

`watchdog`, `watchdog fire`; dann `cal gyro`, `cal acc`, `cal mag`, `cal axes`, `cal baro`, `cal adc`,
`cal ina`, `cal servo 1..4`, zum Schluss `cal save` (oder `bench_test.py --cal`, oder geführt in der
Werkbank). Bericht landet in `firmware/test_reports/`.

## Kurzfassung zum Abhaken

| | Schritt | Erledigt |
|---|---|---|
| 0 | gewaschen, Sichtprüfung, Polung | ☐ |
| 1 | Schienen gegen GND, R14/R15, FB1 | ☐ |
| 2 | 1S ohne Teensy: Strom < 40 mA, 5V_SYS, 3V3_RF, 3V3_EXP, Fenster, Abschaltschwelle | ☐ |
| 3 | Teensy, `check_board_pins`, `revb_test` geflasht, `all` und `mem` grün | ☐ |
| 4 | XT30, 2S: VBAT_PROT, VSERVO, ARM; `--full` mit LEDs, Summer, Servos, Motor, LoRa, GPS, SD | ☐ |
| 5 | Pyro 1 und 2 mit Lämpchen | ☐ |
| 6 | Watchdog, Kalibrierung, `cal save` | ☐ |
