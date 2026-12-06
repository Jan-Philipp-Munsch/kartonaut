# Versuchsplan: offene Versuche mit der Platine und was dafür auf dem Tisch liegen muss

Stand 06.12.2026, nach der Werkbank-Sitzung ergänzt. Zusammengestellt aus [`firmware/Versuche_revB1.md`](../../firmware/Versuche_revB1.md)
(V01–V12), den Experimenten in diesem Ordner ([README](README.md)), [`PROJECT.md`](../../PROJECT.md) §4
Zeile 15 (Bodentests) und dem Baulog [`docs/BUILD.md`](../BUILD.md). Die Einzelheiten (Aufbau, Befehle,
Sollwerte) stehen in den verlinkten Anleitungen; hier steht nur, **was noch zu tun ist und was man dafür
braucht**.

**Schon gemacht** (Werte in `docs/BUILD.md` §3a und §5):

- 04.12.2026: Inbetriebnahme, Gyro-Nullpunkt und sechs Lagen (V03), Magnetometer-Fit und Achszuordnung
  (V04), Barometer (V05), Servofenster Yaw und Pitch am Kardan getrimmt (Teil von V07), E02 Lauf 1 (1b, 1c).
- 06.12.2026 (Werkbank, 1S-Akku, Antenne): alle Prüfungen ohne Zusatzteile OK (`all`, `sd`, `watchdog`,
  `watchdog fire`), 1S-Messung 3,80 V (V02, Teil), Gyro-Temperaturgang ≤ 0,015 °/s je K, Barometer-Rauschen
  1,0 Pa, LoRa-Konfiguration gelesen und Ping gesendet (V10, Teil), LEDs und Summer (V12, Jan).
  ADC und INA239 auf Jans Angabe (passten zum Labornetzteil) mit Faktor 1,000 als kalibriert gespeichert:
  **Kalibrierung vollständig, gültig 0xFF.**

**Entfällt:** V08 Rollmotor (kein Rollmotor in *Kartonaut 1*). **Zurückgestellt:** E02, bis der neue
Kardan eingebaut ist; die Läufe 2–6 unten gelten dann für den neuen Kardan.

## Vorschlag für die Reihenfolge (nach Aufwand)

1. **V04 Magnetometer prüfen**: nur Platine mit 1S-Akku und langem USB-Kabel, etwa 5 min.
2. **V09 Pyro und Rest von V02**: 2S-Akku, Schlüsselschalter, Glühlampe.
3. **V07 Servo 3 mit CO₂-Mechanik**: Winkel „zu“ und „offen“ trimmen (in `Config.h` noch Platzhalter),
   Vorstufe zu E04.
4. **V11 GPS**: sobald ein JST-GH-4-Kabel da ist, draußen.
5. **V10 LoRa mit Gegenstelle**, danach E03 Reichweite.
6. **E02** mit dem neuen Kardan.

## A. Tischversuche an der Platine (V-Reihe)

| Versuch | Was noch fehlt | Hilfsmittel |
|---|---|---|
| **V02** Analogmux | nur noch 2S, ARM und Pyro-Durchgang (1S und Faktoren erledigt) | 2S-Akku, Schlüsselschalter oder Brücke an J_ARM (XH-2), **2 Glühlampen 12 V / 5 W mit XH-2-Stecker**; zusammen mit V09 |
| **V04** Magnetometer, prüfen | kalibriert zeigt es am Schreibtisch 0,75 gauss statt ≈ 0,48: Platine 1 m vom Tisch langsam drehen; bleibt der Betrag konstant, stört nur der Platz, sonst `cal mag` neu | 1S-**Akku** (kein Netzteilkabel), mit Klebeband auf der Platine; langes USB-Kabel; Holztisch, 1 m Abstand zu Metall und Netzteil; Kompass oder Handy. Vorher festlegen, welche Seite Körper +x ist |
| **V07** Servos 3 und 4 | Fallschirm-/CO₂-Servo (J_SERVO3), Bein-Servo (J_SERVO4) | 2S, Servos für 2S-Betrieb, CO₂-Mechanik oder freie Hörner |
| **V09** Pyro | Zündkreise 1 und 2, Sense-Pegel, Sicherheitslogik | 2S, Schlüsselschalter an J_ARM, **Glühlampe 12 V / 5 W** (ersatzweise 2 Ω / 10 W). **Kein Zünder, keine Ladung im Raum** |
| **V10** LoRa | Ping mit Antwort und RSSI (RSSI-Byte einschalten), Sendestrom | **Antenne mit U.FL-Pigtail** (vor dem ersten Befehl stecken), **zweiter E22** (Funkbrücke oder E22 am USB-UART-Adapter), Multimeter in der 1S-Leitung |
| **V11** GPS | NMEA, Fix, Satelliten | NEO-6M (vorhanden), **JST-GH-4-Kabel** an J11, draußen mit Himmelssicht, Laptop mit Akku, Handykarte zum Vergleich |
| **V12** Kameraausgang | nur noch J_CAM (alles andere erledigt) | Kamera oder Multimeter an J_CAM Pin 2 |

Dazu ohne zusätzliches Material: die Korrekturen aus der Code-Durchsicht vom 14.11. an der Platine prüfen
(`PROJECT.md` §5, Befunde 24–28: CO₂-Servo öffnet im Gipfelpunkt, Pyro-Puls, Flug-Log).

## B. E02 Kardan (zurückgestellt bis zum neuen Kardan)

Anleitung: [E02_TVC_Charakterisierung_revB1.md](E02_TVC_Charakterisierung_revB1.md).

| Lauf | Inhalt |
|---|---|
| 2 | wie Lauf 1, mit Motor-Dummy 64 g |
| 3 | 2S-Akku voll (8,2 V) |
| 4 | 2S-Akku bei 7,0 V |
| 5 | Pulsrate 100 Hz, dann 250 Hz (Flug-Firmware) |
| 6 | Amplitude 10° (Kleinsignal) |

Jeder Lauf auf beiden Achsen, dazwischen etwa 10 min Pause für die Servos.

**Material**

- neuer Kardan im Rohr A, Servohalterung in PETG (die PLA-Halterung wurde am 04.12. weich); Servofenster am neuen Kardan neu trimmen
- **2 × 2S-Akku**: einer voll geladen, einer auf etwa 7,0 V entladen (Lauf 4)
- 1S-Akku für den Teensy
- Vorwiderstand ≈ 10 Ω / 5 W, nur zum Neu-Trimmen
- Externe IMU (MPU-6050 oder ICM-20948) mit **JST-SH-4-Kabel** (20–30 cm) an J_QWIIC
- **Motor-Dummy 64 g**, passend für den Motoradapter
- Schraubstock mit Holzbacken oder Stativklemme, Libelle, Kabelbinder, doppelseitiges Klebeband
- Multimeter, Maßband
- **Messschieber**: Höhe der Lagerbolzen über der Unterkante von Rohr A (erwartet 41–42 mm), Anschläge
  von Hand prüfen (Modell ±5,25° / ±8,25°)
- optional Lüfter gegen die Servowärme

## C. Bodentests vor dem Erstflug

| Versuch | Hilfsmittel |
|---|---|
| **E03** Funkreichweite, dabei GPS-Fix bei sendendem LoRa | Platine mit Antenne, Bodenstation oder zweiter E22 mit Antenne, Laptop, langes freies Gelände, Helfer, Karte oder Maßband für die Strecke |
| **E04** CO₂-Ausstoß (Bauanleitung §5.6, dreimal, einmal kalt) | gebautes CO₂-Modul am Spant, **mindestens 3–4 CO₂-Kartuschen**, Servo an J_SERVO3, Rohr C mit Spitze und Fallschirm 125 cm, Schutzbrille, Kühlschrank für den Kalttest |
| **TVC-Prüfstand** (geschlossener Regelkreis, [`cad/testrig.py`](../../cad/testrig.py)) | 5 Druckteile aus `cad/export/testrig/`, 608-Lager, Gestell (Drehpunkt etwa 600 mm über dem Boden), Gurt-Anschläge, **BR2814 + ESC + Propeller 12 × 6** mit Propellerschutz, Akku für den ESC (Typ offen). Gas-Ausgang in der Firmware fehlt noch |
| **Startsperre Ende zu Ende** (Meilenstein M5) | Bodenstation, Handy, Schlüsselschalter, Glühlampe an Pyro 1 statt Zünder |

## D. Später (Hüpfer, Landung)

- **E05** Drosselkennlinie und Zündverzug ([Anleitung](E05_drossel_kennlinie.md)):
  - Prüfstand
  - **Wägezelle 5 kg mit HX711** (oder Waage mit Datenlogger), Gewichte zum Abgleichen
  - **mindestens 6 E12**
  - Schlitzscheibe mit Servo
  - Kamera mit 240 fps
  - Zünder an Pyro 2
  - draußen
- **E01** lief auf dem Breakout-Aufbau und ist durch E02 im Wesentlichen ersetzt.

## Was noch zu besorgen oder zu bauen ist

- **Fertige JST-Kabelsätze**: PH-2, XH-2, XH-3, GH-4, SH-4 (keine Crimpzange vorhanden)
- 2 Glühlampen 12 V / 5 W
- 2 U.FL-Pigtails (ausgesucht, Bestellung offen)
- zweiter E22
- Motor-Dummy 64 g
- PETG-Halterung für die Servos
- CO₂-Kartuschen
- ESC, Propeller und Akku für den Prüfstand
- später Wägezelle mit HX711

**Achtung**: Beide Akkueingänge haben Verpolschutz, aber keinen Überspannungsschutz. Die Kabel für J2
(1S) und J18 markieren, damit kein 2S-Akku an J2 kommt.
