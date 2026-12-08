# Baudokumentation (as-built)

Was physisch existiert, wie es verdrahtet ist, was darauf läuft und was damit schon getestet
wurde. Diese Datei beschreibt den **Ist-Zustand am Basteltisch**; die Planung steht in
`PROJECT.md`, die Platinen-Spezifikation in `hardware/mainboard/README.md`.
Angelegt am 21.10.2026 aus Bestelllisten, Code, CAD und Git. Alles, was ich nicht belegen
konnte, steht als `[?]` und wartet auf einen Abend mit Messschieber und Handy.

Fotos liegen unter `docs/img/build/` und heißen `JJJJ-MM-TT_<thema>.jpg`.

## 1. Inventar

### 1.1 Rumpf und Bergung (gekauft)

| Teil | Stück | Maße / Daten | Quelle, Datum | Verbaut? |
|---|---|---|---|---|
| Körperrohr 75 mm / 500 mm (Klima 207550000) | 3 | außen 75,0 mm, **innen 72,6 mm**, 120 g | SRT 28.04.2025 (1), Klima 09.06.2025 (1), Klima 23.10.2025 (1, als Ersatz/Verlängerung?) `[?]` | `[?]` |
| Kuppler 75 mm / 150 mm (Klima 207315000) | 3 | außen 72,4 mm, innen 70,2 mm | Klima 09.06.2025 (1), Klima 23.10.2025 (2) | `[?]` |
| Körperrohr 50 mm / 500 mm (Klima 205050000) | 1 | vermutlich als Motorhalterung gedacht (Jan, 21.10.2026) | Klima 23.10.2025 | `[?]` |
| Spitze komplett 75 mm weiß (Klima 8539) | 1 | Kunststoff. **Ersetzt die gedruckte Spitze.** Der Fallschirm liegt in der Spitze, die lose sitzt und per Pyro-Kolben (Kuppler) abgestoßen wird | Klima 23.10.2025 | `[?]` |
| Fallschirm 125 cm (Klima 8594) | 1 | | Klima 09.06.2025 | `[?]` |
| Kevlarschnur geflochten 2,0 mm | 1 m | Schockschnur | Klima 23.10.2025 | `[?]` |
| Elastische Schnur 1,5 mm / 1,8 m | 1 | | Klima 23.10.2025 | `[?]` |
| CO₂-Kapseln 8 g | 5 | für den Fallschirmausstoß (Entscheidung 22.10.2026, statt Schwarzpulver) | `[?]` | nein |

**Zuschnitt (Jan, 22.10.2026, Modulbauweise):** Rohr A 125 mm mit dem Kardan (Kardanschrauben bei 44 mm, zwei
Servofenster ca. 20 × 20 ab 60 mm), Rohr B 176 mm (vier alte Löcher bei 44 mm vom Ring-Stack, werden Druckausgleich),
ein Kuppler in zwei Hälften à 75 mm (eine als Kuppler J1 in Rohr B, eine als Spitzen-Kuppler), Reststück für Rohr C
(195 mm ablängen). Die Klima-Spitze hat 25 mm über der Unterkante eine Holzplatte mit Haken; der Schirm (gepackt
100 × Ø 70) passt nicht hinein und liegt in Rohr C.

### 1.2 Antrieb (gekauft)

| Teil | Stück | Daten | Quelle, Datum |
|---|---|---|---|
| TSP E12-0 (Piotr Tendera Rocket Motors), 24 mm, 2er-Pack | 2 Packs = 4 Motoren | 39 Ns, 12 N mittel, Brenndauer 3,2 s, 28 g Treibstoff, 64 g gesamt, 95 mm lang, **ohne Verzögerung und ohne Ausstoßladung** (−0) | SRT 28.04.2025 |

Hinweis: Die Schubkurve `E12_thrustcurve.csv` im MATLAB-Projekt ist punktgleich mit der
RASP-Datei des **TSP** E12 auf thrustcurve.org (Maximum 28,3 N bei 0,535 s, Ende 3,545 s), die
Simulation rechnet also schon mit dem richtigen Motor. Die Estes-E12-Kurve (27 Ns, 2,4 s,
Maximum 33 N) ist ein anderer Motor und kommt nur zum Vergleich in die Python-Simulation.

### 1.3 Elektronik (vorhanden laut Code und Projektdatei)

| Teil | Stück | Stand | Quelle |
|---|---|---|---|
| Teensy 4.1 | 1 | mit Stiftleisten; **zwei SOIC-8-Chips auf der Rückseite gelötet** (Jan, 05.11.2026). Gekauft bei Berrybase (Bestellung 883226, 26.05.2025): 2 × PSRAM `TEN-PSRAM` (8 MB je Chip) und 1 × Flash `TEN-FL8MB` (128 Mbit = 16 MB). Aufdruck (Jan, 05.11.2026): einer „Winbond“ (= Flash W25Q128, 16 MB), einer „…Memory“ (= PSRAM, vermutlich AP Memory APS6404L, 8 MB). Aufgelötet ist also **PSRAM + Flash**; ein PSRAM-Chip übrig. Bestätigung mit `revb_test` → `mem` (§3a). Nutzung: PSRAM als Log-Puffer, Flash als Flugschreiber (`firmware/src/FlashLog.h`). Plan war ein W25Q128 (`hardware/mainboard/README.md`) | `platformio.ini`, Jan |
| ICM-20948 Breakout (SparkFun oder Clone) `[?]` | 1 | an Wire, 0x68/0x69 | `Sensors.cpp` |
| BMP280 Breakout | 1 | 0x76 | `Sensors.cpp` |
| INA219 Breakout | 1 | 0x40, 0,1-Ω-Shunt | `Sensors.cpp` |
| HC-12 (433 MHz) | 2 (Rakete + Boden) `[?]` | Serial8, 9600 Bd | `Config.h`, `eLab` 14.10.2025 |
| Arduino Nano (Bodenstation) | 1 | | Repo `kartonaut-ground` |
| microSD-Karte | 1 | Größe `[?]` | `SDLogger.cpp` |
| 2× WS2812B, aktiver Summer | | Pins 5, 6, 13 | `Indicators.cpp` |
| Servo SG90 | 3 `[?]` | 2× TVC, 1× Fallschirm; Pulsbreite 760–2300 µs gemessen | `Config.h` |
| **Servo FrSky Xact W5652H** | 2, im Kardan verbaut | 10 g, 19 × 8 × 23 mm, 3,7–8,4 V, 2,4 kg·cm / 0,10 s bei 4,2 V, 4,8 kg·cm / 0,05 s bei 8,4 V, Hall-Sensor, 15-Zahn-Abtrieb 4 mm | geliefert, im Schubstangen-Kardan verbaut (Jan, 22.10.2026) |
| Rollmotor + H-Brücke | 1 | Motor-Typ `[?]`, Brücke `[?]` (Code: zwei PWM-Pins 2/3, 20 kHz). **Entfällt für *Kartonaut 1*** (22.10.2026) | `Control.cpp` |
| Schwungrad | `[?]` | `flywheelV2.blend` | CAD |
| MOSFET-Modul für Pyro-Test | 1 `[?]` | Pin 23 | `examples/pyro_mosfet_test` |
| Akku 2S LiPo 7,4 V (Servos, Rollmotor, Pyro) | `[?]` | Kapazität, Stecker `[?]`; CAD rechnet mit 56 × 25,5 × 8 mm | `flight_computer.blend` |
| Akku 1S LiPo 3,7 V (Elektronik) | 1 | 600 mAh, JST-PH; Maße gegen das Fach 50 × 30 × 7 prüfen, Schutzschaltung `[?]` | Bauanleitung §3.5 |
| Akku 2S LemonRC 450 mAh 35C, XT30 (55 × 30 × 10, 29 g) | 0 | zu bestellen (2 Stück, Reichelt `LRC 2S 450`); der vorhandene 2S 1200 mAh ist zu groß und zu schwer | Bauanleitung §3.1 |
| Servo SG90 für die CO₂-Auslösung | 1 (aus Bestand) | an `J_SERVO3` | Bauanleitung §3.5 |
| GPS-Modul | 1 | u-blox **NEO-6M** auf Breakout GY-GPS6MV2 (Berrybase, Kennung 24221903263): Platine 36 × 26 × 5 mm mit 4 Löchern Ø 3, Keramik-Patch 25 × 25 × 9 mm am Kabel, 3–5 V (eigener Regler, an 3V3_RF reicht es), UART ab Werk 9600 Bd NMEA 1 Hz (bis 5 Hz einstellbar). An J11: VCC → Pin 1 (3V3_RF), GND → 2, TX → 3 (GPS_TX), RX → 4 (GPS_RX). Halter unter dem Spant ab Stand 2d dafür ausgelegt (Bauanleitung §3.6) | Jan, 27.10.2026 |
| Stiftleisten für den Teensy, Schalter, einige Elkos | vorhanden | Teensy-Stiftleisten müssen nicht gekauft werden | Jan, 27.10.2026 |
| Epoxid | `[?]` | Jan sieht nach; gebraucht für Kuppler J1, Schraubring und die Kabeldurchführung im Band | Jan, 27.10.2026 |
| 1S-Lader (JST-PH), microSD, Arming-Schalter, Zünder, 4 Motoren (Space Rocket Technologies), Fallschirm | je vorhanden | | Jan, 26.10.2026 |

### 1.4 Gedruckte Teile

| Teil | CAD | Gedruckt? | Material / Parameter |
|---|---|---|---|
| TVC-Kardan: Schubstangen-Kardan, Außen-/Innenrahmen, Motorrohr | `inner/outer_gimbal_dual_TVC.blend` (12.06.2025), STL in `cad/export/asbuilt/` | **ja, gebaut und in Rohr A eingepasst** (Jan, 22.10.2026): 2 × W5652H flach über dem Außenrahmen, Hebel 15 mm, Stangen 2 mm | `[?]` |
| Flugcomputer-Ring-Stack (Ø 69 mm, 8× M2-Stangen) | `flight_computer.blend` | verworfen (22.10.2026: Schlitten mit Spant) | – |
| Schlitten mit Spant (Stand 2e: mit CO₂-Klammern), untere Scheibe, Schalterbrett, Schraubring J1 | `cad/modular.py` → `cad/export/modular/*.stl` | **Schlitten mit Spant gedruckt** (Jan, 07.12.2026, Export 04.12.), Masse `[?]`; untere Scheibe und Schraubring vorab mit Kuppler 70,0 exportiert (Ø 69,4 / 69,6), drucken, wenn K70.0 passt; Schalterbrett wartet auf die Teile | PETG, 3 Wände, 25 % Gyroid; Schlitten mit Zapfen C auf dem Bett und Stützen vom Bett (Bauanleitung §4), Zapfen Ø 72,4 (Export 04.12.2026, druckbar); nach dem Druck wiegen (Slicer-Modell: 59 / 7 / 3 / 6 g) |
| Proberinge Zapfen: 72,1 zu klein, 72,6 zu stramm, **Ø 72,4 passt perfekt** (Jan 04.12.2026), als `SPIGOT_OD` eingetragen, Schlitten neu exportiert | `cad/proberinge.py` → `cad/export/proberinge/*.stl` | ja | PETG, 8 mm hoch |
| Proberinge Kuppler **K69.8, K70.0, K70.2** (07.12.2026; die Reihe 69,4/69,6/69,8 lag zu tief; Kuppler-Innenmaß nie gemessen, `COUPLER_ID` vorläufig 70,0) | `cad/proberinge.py kuppler 69.8 70.0 70.2` → `cad/export/proberinge/Probering_Kuppler_D*.stl` | nein | PETG, 8 mm hoch; passendes Maß als Kupplermaß eintragen (Schraubring = Maß − 0,4, Scheibe = Maß − 0,6) |
| Prüfstand: Klemmkragen (2 Hälften), Lagerbock 608 (2), Prop-Adapter, Käfig-Klemmring (2 Hälften) | `cad/testrig.py` → `cad/export/testrig/*.stl` (27.10.2026, gebaute Rakete) | nein; passt nicht zu Kardan v2 (Prop-Adapter, Käfigring an Rohr A), später anpassen | PETG, 3 Wände, 25 %; Adapter erst nach dem Nachmessen der Motorrohr-Bohrung (Modell 28,6) |
| Funkbrücke der Bodenstation (Unterteil, Deckel) | `cad/groundbridge.py` → `cad/export/groundbridge/*.stl` | nein, druckbereit (Pico, drittes E22, 1/4"-Mutter da, Jan 07.12.2026) | PETG, 3 Wände, 25 %, Rückwand bzw. Deckel aufs Bett, keine Stützen |
| Einstelllehre Ø 79 für die Startstützen | `cad/landingpad.py` (Ring, nicht exportiert) | nein | PETG |
| CO₂-Modul (Anstecher, Kapselhalter), außen Ø 13 | eigene Konstruktion (Bauanleitung O6); sitzt in zwei Klammern am Spant (Stand 2e) | nein | PETG (PLA wird am kalten CO₂ spröde) |
| Spitze (federgelagert, M2,5-Gewindestange) | `rocket nose.blend` | verworfen (Klima-Spitze 8539) | – |
| Landebeine und Beinanbindung | `LegConnectors.blend`, `model_rocket.blend` | `[?]` | `[?]` |
| Piston-Ejection-Bulkheads (Joe Barnard, 74 mm) | `Space Mission/files/*.stl` | `[?]` | `[?]` |
| Akkuhalter | `battery7.stl` | `[?]` | `[?]` |
| 29→24-mm-Motoradapter | `TVC.blend` | ersetzt: das Motorrohr von Kardan v2 nimmt den 24-mm-Motor direkt | – |

Der gedruckte PLA-Kardan oben wird durch Kardan v2 aus PETG ersetzt (gedruckt 07.12.2026, [PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24)). Liste aller Druckteile mit Status: [`docs/Druckteile_2026-12-07.md`](Druckteile_2026-12-07.md).

### 1.5 Landebeine und Prüfstand (gekauft)

| Teil | Stück | Daten | Zweck | Quelle, Datum |
|---|---|---|---|---|
| Carbonrundstab 5,0 × 1000 mm (Conrad 275230) | 2 | | Landebeine, Hauptstreben | Conrad 10.06.2025 |
| Carbonrundstab 3,0 × 1000 mm (Conrad 275228) | 4 | | Landebeine, obere Streben | Conrad 10.06.2025 (2), 24.06.2025 (2) |
| Reely V-Charge Eco NiMH 1000 | 1 | NiMH-Ladegerät | `[?]` (Bodenstation, Startbox?) | Conrad 24.06.2025 |
| Racerstar BR2814 1000KV, 3–4S | 1 | Brushless-Außenläufer, Ø 28 mm | **Prüfstand:** ersetzt den Raketenmotor im Kardan, liefert den Schub elektrisch und regelbar | Banggood 23.06.2025 |
| keyiuav Brushless-ESC 60 A, Two-Way, T-Stecker | 1 | | Prüfstand, Drehzahlsteller | Banggood 23.06.2025 |
| GEMFAN 11 × 7 APC-Form CCW | 2 | | Prüfstand, Propeller | Banggood 23.06.2025 |
| GEMFAN PFGN 12 × 6 Glasfaser, CW + CCW | 1 Paar | | Prüfstand, Propeller (gegenläufiges Paar) | Banggood 23.06.2025 |
| ZOP Power 4S 1500 mAh 100 C, XT60 | 1 | 14,8 V | Prüfstand, Antriebsakku | Banggood 23.06.2025 |
| HTRC H4AC 20 W / 2 A Balancer-Lader 2–4S | 1 | LiPo/LiFe/LiHV | Prüfstand- und Flugakkus laden | Banggood 23.06.2025 |
| Amass XT60/T-Adapter | – | erstattet, nicht geliefert | | Banggood 23.06.2025 |

**Prüfstand, Idee (Jan, 21.10.2026):** Die Rakete hängt dreh- und schwenkbar in einem Gestell,
der Propellermotor sitzt an Stelle des Raketenmotors im Kardan und liefert den Schub. So lässt
sich die Lageregelung mit TVC am Boden testen, ohne Treibsatz. Siehe `PROJECT.md` §4, Paket 15.

## 2. Mechanik

**Stand 22.10.2026, Modulbauweise (`docs/Bauanleitung_Kartonaut1.md`):** vier Module, Rohr A 125 (Kardan, gebaut),
Rohr B 176 (Avionik: Kuppler J1 mit Schraubring, Schlitten mit Spant, Platine, Akkus, GPS, LoRa-Wendel, Schalterbrett),
Rohr C 195 (CO₂-Modul, Schirm, Schnur), Klima-Spitze über dem zweiten halben Kuppler; Gesamtlänge 731 mm; Trennstellen
T1–T3 mit je vier M3 in Muttern-Taschen bei 0°/90°/180°/270° (Rohr C 45° versetzt). Massenbudget 704 g (Druckteile Stand 2d), Schwerpunkt
260 mm, Hebelarm Kardan–Schwerpunkt 218 mm (`cad/mass_stand2b.md`; Kardanpunkt 41,5 mm über der Düse aus den Lagerbohrungen, bis 04.12.2026 falsch mit 69,5 mm gerechnet), alles ungewogen. Die folgenden Absätze beschreiben
den Stand vom 21.10. (Ring-Stack im Kuppler, Pyro-Kolben), der damit überholt ist.

- **Rohr:** Klima 75 mm, innen 72,6 mm. **Der Flugcomputer sitzt im Kuppler** (innen 70,2 mm,
  150 mm lang), daher der Ring-Stack mit Ø 69 mm und 0,6 mm Luft je Seite. Der Platinenschlitten
  (54 × 120 mm) bleibt bei diesem Maß. Vorteil: Der Kuppler mit dem Flugcomputer lässt sich als
  Modul herausziehen, das passt zu Jans Ziel einer leicht wartbaren Rakete.
- **Bergung:** Fallschirm in der Klima-Spitze, Spitze lose aufgesteckt, Ausstoß durch einen
  Kolben aus einem Kuppler mit Schwarzpulver-Ladung (BPS-Prinzip). Pyro-Tests mit etwa 1 g
  Schwarzpulver haben funktioniert (Datum `[?]`).
- **Gesamtlänge:** 2 × 500 mm Rohr + Spitze (99 mm gedruckt oder Klima-Spitze `[?]`) `[?]`
- **Sektionen von unten:** TVC-Kardan mit Motor `[?]` mm, Flugcomputer `[?]` mm, Fallschirmraum `[?]` mm, Spitze.
- **Schwerpunkt:** gemessen `[?]`; Massenmodell (`cad/mass_properties.md`): 448 mm ab Düse mit vollem Motor, 477 mm ohne. Hebelarm Kardan–Schwerpunkt 0,37 m (bisher 0,30 m angenommen).
- **Masse:** Massenmodell 981 g mit einem Motor (`cad/mass_properties.md`; Budget Juni 2025: 902 g), gewogen `[?]`. Laut Simulation zu schwer für einen E12 (PROJECT.md Befund 12).
- **Luke** für USB und SD-Karte: `[?]`
- **Druckausgleichsbohrungen** für das Barometer: `[?]`

## 3. Elektronik as-built (Breakout-Aufbau)

Foto des Breakout-Aufbaus auf dem Ring-Stack (vor der Umstellung auf rev B1, Jan, 10.11.2026):
[`docs/img/foto/flugcomputer_breakout.jpg`](img/foto/flugcomputer_breakout.jpg). Das Foto der
gelieferten Platine rev B1 (5.11.2026): [`docs/img/foto/mainboard_revB1_geliefert.jpg`](img/foto/mainboard_revB1_geliefert.jpg).

Verdrahtung nach `Config.h` (Stand Commit `5a24e78`). Bitte am Gerät gegenprüfen und
Abweichungen hier eintragen.

| Teensy-Pin | Signal | Modul / Pin | Kabel |
|---|---|---|---|
| 18 / 19 | SDA0 / SCL0 | BMP280, INA219, ICM-20948 (Wire) | Dupont `[?]` |
| 34 / 35 | RX8 / TX8 | HC-12 TXD / RXD | |
| 28 | SERVO_YAW | TVC-Servo 1 Signal | |
| 29 | SERVO_PITCH | TVC-Servo 2 Signal | |
| 9 | SERVO_CHUTE | Fallschirm-Servo Signal | |
| 2 / 3 | MOT_IN1 / MOT_IN2 | H-Brücke IN1 / IN2 | |
| 5 / 6 | LED1 / LED2 | WS2812B DIN | |
| 13 | BUZZER | Summer (über Transistor? `[?]`) | |
| 23 | PYRO1 | MOSFET-Modul Gate | nur im Testsketch |
| VIN / GND | 5 V | Quelle `[?]` (UBEC? Buck-Modul? USB?) | |

Servo- und Motorversorgung: `[?]` (direkt aus dem LiPo, UBEC, Buck-Modul?). Hauptschalter: `[?]`.

## 3a. Mainboard rev B1 as-built

Platine von JLCPCB bestückt geliefert (Auftrag W2026102623077325, 106 Teile, Liste in
`hardware/mainboard/Bestellung_JLCPCB_2026-10-26.md` §2.1). Handlöten ab 06.11.2026 nach
`hardware/mainboard/LOETANLEITUNG_revB1.pdf`. Hier eintragen, was tatsächlich drauf ist.

| Punkt | Stand | Datum, Quelle |
|---|---|---|
| **Bestückt 08.12.2026** (Foto) | **Teensy 4.1 gesteckt, microSD-Karte (SanDisk Ultra 32 GB) drin, Platine gewaschen** (keine Flussmittelreste mehr sichtbar). J1 (XT30) weiterhin nicht bestückt (Pads leer). Funktionstest bestanden (Jan). Vorher/nachher-Bild: geliefert (Schwesterplatine Nr. 0004), 30.11. und 08.12. (beide Nr. 0002) | Jan, Foto 08.12.2026 (`docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg`, `mainboard_revB1_vorher_nachher.jpg`) |
| **Lötstand 30.11.2026** (Foto, Bauteillagen aus `mainboard.kicad_pcb` aufs Bild gelegt) | **Alle Handlötteile drauf bis auf J1 (XT30)**: die 22 am 21.11. fehlenden Teile L2, R14, R15, R17, FB1, U8, U12, U13, A1, F1, D2, D3, C4, C5, LED1, LED2, J13, J14, J17, U11, U6, J11 sind sichtbar bestückt (0603-Widerstände auf dem Foto nur knapp erkennbar, Wert im Schaltkreis messen). J19/J20 leer wie geplant. Viele Flussmittelreste um U12/U13, FB1, R14/L2 und zwischen den Teensy-Leisten: vor dem Einschalten waschen. Nächster Schritt: `hardware/mainboard/INBETRIEBNAHME_revB1.md` | Jan, Foto 30.11.2026 (`docs/img/foto/2026-11-30_mainboard_revB1_loetstand.jpg`, Abgleich `..._abgleich.jpg`) |
| **Lötstand 21.11.2026** (aus dem Foto, Bauteillagen aus `mainboard.kicad_pcb` aufs Bild projiziert) | **Gelötet (19):** Stufe 1: F2, J2 (1S), J3 (Schalter); Stufe 2: U3, U14, C20; Stufe 3: J15 (Stapelleiste); Stufe 4: J4 (ARM), J18 (CHG2S); Stufe 5: J5 (Yaw), J6 (Pitch), J7 (Chute), J8 (Mot), J16 (Legs), J9/J10 (Pyro 1/2), J12 (Qwiic), BZ1; Stufe 6: U10 (E22). **Fehlt (23):** Stufe 1: L2, R14, R15, R17 (ohne sie liefert U2 keine 5 V); Stufe 3: FB1, U8, U12, U13, A1 (Teensy-Sockel); Stufe 4: F1, D2, D3, C4, C5, J1 (XT30); Stufe 5: LED1, LED2 (Pads verzinnt), J13, J14, J17 (CHG1), U11; Stufe 6: U6, J11. J19/J20 (Pyro 3/4) bleiben wie geplant leer. **Prüfen:** an der rechten E22-Padreihe neben der linken Teensy-Leiste dunkle Flussmittelreste und eine gefüllte Leistenbohrung; vor dem Sockel mit dem Multimeter auf Brücken zwischen E22-Pads und Teensy-Lötringen messen, dann mit Isopropanol reinigen | Jan, Foto 21.11.2026 (`docs/img/foto/2026-11-21_mainboard_revB1_loetstand.jpg`) |
| Speicher unter dem Teensy | PSRAM 8 MB („Memory“) + Flash W25Q128 16 MB („Winbond“), Berrybase 883226; `mem` soll zeigen: PSRAM 8 MB, QSPI-Flash erkannt. Ergebnis `[?]` | Jan, 05.11.2026 (Aufdruck) |
| R15 (130 k, FB-Teiler 5-V-Wandler) | DigiKey-Teil erst mit 2. Sendung (ab 9.11.); Ersatz aus Bestand? `[?]` Wert gemessen `[?]` | Beschaffung §6b |
| U6 INA239, J11 GH-4 | am 30.11. eingelötet (Foto); im Test `fit ina on` setzen | 05.11.2026, Foto 21.11. |
| U10 LoRa E22 | **eingelötet** (vor den Teensy-Leisten, Foto 21.11.). **Achtung:** rechte Padreihe (Pins 1–8, 11–13: NRST und GND) liegt 0,2 mm vor dem Lötring der linken Teensy-Leiste, Modulkante 0,7 mm vor dem Leistenkörper; vor dem Einlöten der Leisten vorverzinnen, später Heißluft (Lötanleitung Stufe 3/6). Antenne an die IPEX-Buchse über Pigtail, ANT-Pad bleibt offen (`docs/Bauanleitung_LoRa_Antenne.md`) | Layout, 05.11.2026 |
| Teensy-Buchsenleisten A1 | gelötet (Foto 30.11.); vor dem Stecken Brücken E22-Pads ↔ Leisten-Lötringe messen | Jan, 30.11.2026 |
| Teensy: Brücke VIN–VUSB | **getrennt** (abweichend von Hinweis B11 im Platinen-README, dort „bleibt geschlossen“). Folge: USB versorgt den Teensy nicht, er läuft nur über den 1S-Zweig (5V_SYS → D1 → VIN); USB liefert nur Daten. Für jeden Test 1S anschließen, auch fürs Servo-Trimmen. **Widerspruch 06.12.2026:** Der Teensy lief an diesem Tag nur am USB (nichts an der Platine, 1S-Messung 0,00 V, erst nach dem Stecken des Akkus 3,81 V), alle Prüfungen liefen. Ist die Brücke doch geschlossen? `[?]` | Jan, 04.12.2026; Werkbank 06.12.2026 |
| Stufen 1–6 der Lötanleitung | `[?]` je Stufe mit Messwerten (5V_SYS, 3V3_RF, 3V3_EXP, VBAT_PROT, VSERVO, Ströme) | |
| Kalibrierung (`cal ...`, `cal save`) | **Stand 06.12.2026 im EEPROM, vollständig** (`cal show`, gültig 0xFF, 12. Speicherung). Von Jan am 04.12. (nach dem Stand oben neu gemacht, Speicherung 4–10): Gyro-Nullpunkt −0,2965 / −0,1410 / +0,1336 °/s, Rauschen 0,064 / 0,066 / 0,044 °/s bei 28,4 °C; Beschleunigung Offset −0,0028 / +0,0963 / +0,0308 m/s², Skalierung 1,00032 / 0,99925 / 1,00101; Magnetometer Hard-Iron −0,368 / +0,351 / −0,443 gauss, Soft-Iron nahe Einheitsmatrix (Diagonale 0,964 / 1,028 / 1,011), Feld 0,357 gauss; Achsen IMU 2 0 1 (+ + +), Magnetometer 2 1 0 (+ + −); Barometer 102 849,7 Pa, Rauschen 0,84 Pa bei 27,2 °C; Servo 1 (Yaw) Mitte 1760, 1480–2160 µs; Servo 2 (Pitch) Mitte 1509, 1243–1659 µs; Servo 3/4 Standard 1500, 1000–2000 µs. Am 06.12. auf Jans Angabe als kalibriert gesetzt (`cal set`, Faktor 1,000): ADC alle 8 Kanäle (Spannungen passten auf die letzte Stelle zum Labornetzteil) und INA239 (Offset 0 A, Faktor 1,000; Strom passte zum Netzteil). Die 1S-Anzeige 0,00 V vom 04.12. trat am 06.12. nur ohne gesteckten Akku auf; mit Akku 3,81 V | Jan, Werkbank 04.12. und 06.12.2026 (Konsolenprotokoll) |

## 4. Software-Stand auf dem Gerät

| Datum | Commit auf dem Teensy | Umgebung | Config-Schalter |
|---|---|---|---|
| `[?]` | `[?]` (zuletzt am Gerät getestet war ein Stand vor `5a24e78`; die Aufräumrunde vom 20.10.2026 ist **nicht** geflasht) | `teensy41` | `[?]` |

## 5. Durchgeführte Tests

| Datum | Test | Ergebnis | Nachweis |
|---|---|---|---|
| 2025-10 | Servo-Pulsbreiten SG90 gemessen | 760–2300 µs | `Config.h` |
| 2025-10 | Gyro-Offsets am Tisch | +12,1 / −7,96 / +2,44 LSB | `Config.h` |
| 2025-10 | I²C-Scan | 0x40, 0x68/0x69, 0x76 `[?]` | `examples/i2c_scanner` |
| 2025-10 | HC-12-Beacon Teensy → Nano | funktioniert, Reichweite `[?]` | Commit „Gyro integration and radio test“ |
| 2025-10 | Kalman-Höhe am Tisch, SD-Log mit CSV-Export | funktioniert | Commits „kalman filter optimization“, „Logger Implementation“ |
| `[?]` | Pyro-MOSFET mit Lämpchen | `[?]` | `examples/pyro_mosfet_test` |
| `[?]` | Pyro-Ausstoß mit ca. 1 g Schwarzpulver | hat gut funktioniert (Jan, 21.10.2026); Aufbau, Zünder und Ladungsmenge `[?]` | – |
| `[?]` | Kardan-Fenster Yaw 70–115°, Pitch 60–105° | aus CAD oder gemessen? `[?]` | `Config.h` |
| 2026-12-04 | Kalibrierung rev B1 mit der Werkbank: `cal acc` (geführt, 6 Lagen) | OK: Lagen 9,77–9,91 m/s² je Achse, Offset < 0,1 m/s², Skalierung auf 0,1 % bei 1 (Werte §3a) | Konsolenprotokoll der Werkbank |
| 2026-12-06 | `all` (mux, imu, baro, mag, sht, ina, timing, mem), 1S-Akku, Platine ruhig | OK: 1S 3,80 V; IMU 934 Hz, Selbsttest Gyro 371/393/381 °/s, Accel 0,300/0,351/0,205 g, Ruhe 9,83 m/s² / 0,37 °/s; BMP388 102 985 Pa; LIS3MDL Selbsttest 1,98/1,98/0,41 gauss; SHT40 22,9 °C 35,8 %; INA239 erkannt; Schleife 490 µs Mittel, 538 µs max bei 250 Hz, keine Überläufe; PSRAM 8 MB, Flash 16 MB. 2S/ARM/Pyro SKIP (kein 2S). Auffällig: Magnetfeld kalibriert 0,75 gauss (erwartet ≈ 0,48), LIS3MDL-Temperatur −397 °C (Anzeigefehler) | Konsolenprotokoll der Werkbank |
| 2026-12-06 | SD (`sd`), Watchdog (`watchdog`, `watchdog fire`) | OK: schreiben 4,4 MB/s, lesen 20,2 MB/s, längster 4-KiB-Block 24,5 ms (beim ersten Lauf 7 ms); Watchdog bedient ohne Neustart, `fire` startet neu, Kalibrierung danach da. Die Werkbank verbindet nach dem Neustart nicht von selbst neu | Konsolenprotokoll |
| 2026-12-06 | Gyro-Temperaturgang (`cal gyro 20` bei 26,0 °C gegen Kalibrierung bei 28,4 °C, nicht gespeichert) | Nullpunkt −0,326 / −0,104 / +0,148 °/s, Änderung höchstens 0,015 °/s je K (Grenze 0,05), Rauschen wie am 04.12. | Konsolenprotokoll |
| 2026-12-06 | Barometer-Rauschen (`cal baro 30`, nicht gespeichert) | 1,0 Pa = 0,08 m bei 24,9 °C | Konsolenprotokoll |
| 2026-12-06 | LoRa (`lora`) mit Antenne, ohne Gegenstelle | AUX bereit, Konfiguration gelesen: Kanal 23 = 433,125 MHz, 9600 Bd, Luftrate 2, Leistung 0 (höchste), RSSI-Byte aus; Ping gesendet, keine Antwort (keine Gegenstelle) | Konsolenprotokoll |
| 2026-12-06 | LEDs, Summer | funktionieren (Jan); Kameraausgang J_CAM offen, Kamera fehlt | Jan |
| – | Schubstand, Flug | nicht durchgeführt | |

## 6. Bautagebuch

Ein Eintrag je Arbeitssitzung am Gerät. Rekonstruiert, soweit möglich; ab jetzt direkt.

| Datum | Was | Fotos | Offen danach |
|---|---|---|---|
| 2025-03 | Projektstart, PlatformIO-Projekt, erste TVC- und Schwungrad-Modelle, Strombudget | – | |
| 2025-04-28 | Bestellung SRT: 1× Rohr 75/500, 2× 2er-Pack TSP E12-0 | – | |
| 2025-04 bis 06 | MATLAB-6DOF, PID-Tuning, Servo-Systemidentifikation (18.05.), TVC V2 und dual TVC, Landebeine, Gesamtmodell | `Images/Monte-Carlo*.png` (lokal) | |
| 2025-06-09 | Bestellung Klima: Rohr 75/500, Kuppler, Fallschirm 125 cm | – | |
| 2025-06-10 | Bestellung Conrad: 2× Carbonstab 5 mm, 2× Carbonstab 3 mm (Landebeine) | – | |
| 2025-06-23/24 | Bestellung Banggood (Prüfstand: BR2814, ESC 60 A, Propeller 11×7 und 12×6, 4S-LiPo, Lader) und Conrad (2× Carbonstab 3 mm, NiMH-Lader) | – | Prüfstand-Gestell konstruieren |
| 2025-10-12 bis 31 | Git-Repo, Firmware modularisiert, Kalman, SD-Logger, HC-12-Test, Regler; `flight_computer.blend` überarbeitet | – | |
| 2025-10-23 | Bestellung Klima: 2× Kuppler, Rohr 50/500, Spitze 75 mm, Kevlar- und Gummischnur | – | Zweck des 50-mm-Rohrs `[?]` |
| 2026-10-15 | Mainboard rev A spezifiziert (am Rechner) | – | |
| 2026-10-20 | Firmware-Aufräumrunde, Veröffentlichung (am Rechner, nicht geflasht) | – | flashen und am Gerät prüfen |
| 2026-10-21 | Planungsrunde, diese Datei angelegt; Servos FrSky W5652H bestellt. Rev B spezifiziert, Design Guide und Bestellplan, Simulation nach Python, Blender-Inventur und parametrisches CAD mit Massenmodell (alles am Rechner) | `docs/img/cad/` (Renders) | Inventar am Gerät prüfen, Fotos; Teile wiegen (Spitze, Kuppler, Rohr, Motor, Kardan-Drucke); Rohr-Innen- und Kuppler-Außenmaß messen |
| 2026-10-22 | **Kardan gebaut:** Schubstangen-Kardan mit 2 × W5652H in Rohr A 125 mm, Kardanschrauben 4 × M3 bei 44 mm, Servofenster ca. 20 × 20 ab 60 mm, Hebel 15 mm, Stangen Ø 2 mm; Rohr B 176 mm mit vier Löchern bei 44 mm; Kuppler halbiert (75 mm), gesteckt. Entscheidungen: kein Rollmotor, CO₂-Ausstoß, Schraubschalter, Schirm in Rohr C. Am Rechner: Bauanleitung Stand 2b, Bodenstation, Startrampe, Firmware rev B, Massenbudget 723 g | Fotos vom Kardan (Jan, 22.10.) `[?]` | Druckteile drucken und wiegen, Bestellliste §3.1 der Bauanleitung, Servofenster-Winkel am Rohr nachsehen (O1), Servo-Umrechnung messen (Befund 13), CO₂-Modul konstruieren |
| 2026-11-05 | Platine rev B1 geliefert; zwei Chips (PSRAM/Flash) auf die Teensy-Rückseite gelötet. DigiKey: 1. Sendung da, INA239, GH-4, 130 k in der 2. Sendung. Am Rechner: Lötanleitung (PDF), Testfirmware für LSM6DSV16X und Bestückungsliste, Flug-Firmware auf 250 Hz mit FIFO-Mittelung, Mahony am Boden, Kalman neu abgestimmt, Log über PSRAM-Ringpuffer | – | `mem` ausführen und §3a eintragen; Löten ab 06.11. |
| bis 2026-11-21 | Handlöten begonnen: 19 von 42 Handlötteilen drauf (E22, Summer, Stapelleiste, 13 Stecker, U3/U14/C20, F2); Liste in §3a | `docs/img/foto/2026-11-21_mainboard_revB1_loetstand.jpg`, `…_teilweise_geloetet.jpg` | Stufe 1 fertig (L2, R14, R15, R17), Stufen 3–5, E22-Umgebung auf Brücken messen, Messwerte je Stufe eintragen |
| 2026-11-30 | Drei Proberinge für den Zapfen gedruckt, alle zu klein; neue Reihe Ø 72,4–72,8 erzeugt. **Keine Crimpzange vorhanden** (Beschaffung ging von einer aus): Gehäuse PHR-2/3/4, XHP-2/3 und je 100 SPH-/SXH-Kontakte aus DigiKey 102484398 liegen ungenutzt, solange keine Zange da ist; Alternative fertige Kabelsätze. Antennen-Pigtails U.FL→SMA, RG178, 10 cm (2 Stück, Amazon) ausgesucht. Am Rechner: Inbetriebnahme-Anleitung, Werksliste der Testfirmware auf INA239 und LoRa gesetzt, Zeichnung Schalterbrett, Explosionszeichnung | `docs/img/bauanleitung/explosion.png`, `docs/img/cad/schalterbrett_luke_b.png` | Proberinge drucken, Maß eintragen, Schlitten drucken |
| bis 2026-11-30 | Handlöten fertig bis auf J1 (XT30): 41 von 42 Handlötteilen drauf, auch U6 und J11 aus der 2. DigiKey-Sendung; Pyro 3/4 leer wie geplant | `docs/img/foto/2026-11-30_mainboard_revB1_loetstand.jpg`, `…_abgleich.jpg` | waschen, dann Inbetriebnahme nach `hardware/mainboard/INBETRIEBNAHME_revB1.md`; XT30 einlöten; Messwerte in §3a |
| 2026-12-04 | Am Rechner: **Kardan-Anschläge** aus den gedruckten Netzen per Kollisionsprüfung in Blender: symmetrisch ±5,25° (Innenrahmen um x, Innenrahmen läuft gegen die Servotasche des Außenrahmens) und ±8,25° (Motorrohr um y); zum Vergleich K-9 Gen 2 ±6,25° / ±4,0°. **Kardanpunkt** liegt an den Lagerbohrungen 3,5 mm über der Rahmen-Grundfläche, also 41,5 mm über der Düse (bisher 69,5 angenommen): Hebelarm 218 statt 190 mm. Entscheidung Jan: der gebaute Kardan bleibt | `docs/img/cad/kardan_anschlaege.png`, `docs/Kardan_Anschlaege_2026-12-04.md` | Bolzenhöhe über der Unterkante von Rohr A messen (erwartet 41–42 mm); Kardan von Hand bis zum Anschlag kippen und mit ±5,25° / ±8,25° vergleichen; Engstelle am Außenrahmen ggf. freischneiden |
| 2026-12-04 | Am Rechner: Druckteile auf Druckbarkeit geprüft (`cad/tools/druckbarkeit.py`). Schlitten mit Spant geht nicht ohne Stützen (die Anleitung sagte „Band auf dem Bett, keine Stützen“, aber Zapfen C ragt 15 mm über das Band): jetzt Zapfen C auf dem Bett, Stützen nur vom Bett. Proberinge als bester Tipp: Zapfen Ø 72,6 und Kuppler Ø 70,3 (Kuppler-Innenmaß nie gemessen). CO₂-Modul (Ø 13, Jan) rastet in zwei mitgedruckten Klammern auf dem Spant (Stand 2e, +1 g). Schalterbrett: Teile werden doch gekauft; Vorschlag Lochraster mit stehenden Bauteilen in einem Rastrahmen, Rahmen erst nach dem Messen der Teile | `docs/img/cad/schlitten_drucklage.png`, `docs/img/cad/co2_klammern.png` | Proberinge drucken, Maße melden; dann Schlitten exportieren und drucken; Schalterbrett-Teile kaufen und messen |
| 2026-12-04 | Am Rechner, nicht geflasht: Servo-Trimmen mit Stromwächter in `revb_test` und der Werkbank (Schritte 1–50 µs, Rampe 100 µs/s, INA239 hält bei +300 mA über Ruhe an und fährt 30 µs zurück); harte Grenze Yaw/Pitch 1000–2000 µs in allen Schreibwegen, Pulsrate höchstens 333 Hz. Befund: `SERVO_PULSE_MIN/MAX_US` (760/2300) und die Fenster in `Config.h` sind SG90-Werte, für die W5652H am neuen Kardan nicht gemessen. Befund: beide Akkueingänge haben Verpolschutz (Q1, Q2), aber keinen Überspannungsschutz; ein 2S-Akku in J2 (1S, JST-PH wie J18) würde vermutlich den Lader MCP73831 zerstören | `docs/img/werkbank_servo_trimmen.jpg` (Simulator) | Kein Labornetzteil mehr: 2S über ≈ 10 Ω / 5 W einspeisen; J2- und J18-Kabel markieren; Servofenster am Kardan trimmen, dann Werte in `Config.h` |
| 2026-12-04 | Werkbank erstmals an der Platine: Gyro, Beschleunigung (6 Lagen), Barometer und Servo 1/2 kalibriert und gespeichert (§3a). Danach riss USB mehrmals ab (Teensy meldete beim Neustart `reset_cause Einschalten`, also Versorgung weg), und die Werkbank kam nicht wieder in Gang: sie schickte beim Verbinden nur eine leere Zeile, ein noch laufender `stream` oder eine offene Rückfrage endete nie, READY kam nicht, Klicks blieben in der Warteschlange („Kalibrierung macht nichts“). Behoben: beim Verbinden `q`, Kopfzeile zeigt „Warte auf die Konsole“, `revb_test` nimmt ein einzelnes `q` still an. Danach scheiterte der Magnetometer-Fit am PC mit „kein Ellipsoid“ trotz 100 % Abdeckung: der Fit (auch `EllipsoidFit.h` in der Firmware) ging nur, solange der Hard-Iron-Versatz kleiner als das Erdfeld ist. Behoben durch Verschieben auf den Schwerpunkt und Normieren vor dem Fit; am PC zusätzlich Ausreißer verwerfen | `docs/img/werkbank_mag_fit_versatz.jpg` (Simulator, 1,2 gauss Versatz) | `revb_test` neu flashen; Pitch-Fenster neu trimmen (Mitte = min); 1S-Anzeige 0,00 V klären; mag, axes |
| 2026-12-04 | **Proberinge Zapfen:** Ø 72,4 passt perfekt ins Rohr, 72,6 zu stramm, 72,1 zu klein (Jan). Eingetragen als `SPIGOT_OD = 72.4` (konstruiertes Maß, das der Drucker passend ausgibt), `Schlitten_mit_Spant.stl` neu exportiert: Zapfen B und C im STL nachgemessen Ø 72,4, Kollisionsprüfung frei, Slicer-Modell 59 g; Start 705 g, Schwerpunkt 260 mm, Hebelarm 218 mm (`cad/mass_stand2b.md`). Kupplermaß für den Schlitten nicht nötig: `COUPLER_ID` bleibt vorerst 70,2 (Jan hält 70,0 für richtig), Kuppler-Proberinge K69.4/69.6/69.8 erzeugt | `docs/img/bauanleitung/modular_section.png` | Schlitten drucken (Zapfen C auf dem Bett, Stützen vom Bett) und wiegen; Kuppler-Proberinge drucken, Maß eintragen, dann Schraubring und Scheibe |
| 2026-12-06 | Werkbank an der Platine (USB, dann 1S-Akku, Antenne): Kalibrierung vom 04.12. geprüft und unverändert gelassen, ADC und INA239 auf Jans Angabe mit Faktor 1,000 als kalibriert gespeichert (gültig 0xFF); Prüfungen ohne Zusatzteile alle OK (§5). Kardan wird getauscht, E02 deshalb zurückgestellt | – | Magnetometer prüfen (0,75 gauss), VIN–VUSB-Brücke klären, Pyro mit Lämpchen, Servo 3 mit CO₂-Mechanik, GPS, LoRa mit Gegenstelle |
| 2026-12-07 | **Kardan v2 gedruckt** (Jan): Außenrahmen, Innenrahmen, Motorrohr nach `cad/export/kardan_v2/` (Branch `claude/kardan-v2`, PR #24). Servos mit je 2 × M2 × 8 durch die Laschen, Achsen M3; nur Rohr A wird gebohrt (3 Löcher nach Schablone) | `[?]` | Teile wiegen (Modell 11,1 / 7,5 / 9,2 g), Servos einpassen, Stahldraht Ø 2 und Schrauben besorgen, Rohr A bohren, zusammenbauen |
| 2026-12-07 | **Schlitten mit Spant gedruckt** (Halterung der Platine; Jan). Am Rechner: Liste aller Druckteile mit Jan abgestimmt ([`Druckteile_2026-12-07.md`](Druckteile_2026-12-07.md)). Kuppler-Proberinge neu als K69.8 / K70.0 / K70.2 (die Reihe ab 69,4 lag zu tief). `COUPLER_ID` vorläufig 70,0, damit untere Scheibe (Ø 69,4) und Schraubring (Ø 69,6) schon exportiert sind; Kollisionsprüfung frei, Massenmodell unverändert 705 g / 260 mm / 218 mm. Kardan v2 endet bei Variante (a) 4–5 mm unter dem Kuppler J1. Funkbrücke geprüft, druckbereit. Prüfstand passt nicht mehr zu Kardan v2 | `docs/img/cad/druckteile_2026-12-07.png` | Schlitten wiegen; Kuppler-Proberinge drucken, passendes Maß melden (bei K70.0 Scheibe und Schraubring direkt drucken); Funkbrücke drucken |
| 2026-12-08 | **Mainboard rev B1 voll bestückt:** Teensy 4.1 gesteckt, microSD-Karte drin, gewaschen; Funktionstest bestanden (Jan). XT30 (J1) noch nicht drauf | `docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg`, `mainboard_revB1_vorher_nachher.jpg` | XT30 einlöten, 2S-Zweig und Pyro prüfen; Testumfang des Funktionstests hier nachtragen |

## 7. Regeln

1. Jede Sitzung am Gerät bekommt einen Eintrag in §6, auch ein Dreizeiler, mit Fotos.
2. Jede Änderung an Verdrahtung oder Pins am selben Tag in `Config.h` **und** in §3.
3. Was auf dem Teensy läuft, ist ein Commit; §4 nennt den Hash und die Config-Schalter.
4. Messwerte (Pulsbreiten, Offsets, Massen, Schwerpunkt) stehen mit Datum und Methode in §5,
   `Config.h` verweist darauf.
5. Bestellungen kommen mit Datum, Händler und Stückzahl in §1.
