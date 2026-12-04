# E02: Charakterisierung Servos und TVC-Kardan auf dem Mainboard rev B1

Stand 2026-12-04 (Akku statt Labornetzteil, Servofenster vorher trimmen, MPU-6050 als externe IMU,
Lauf mit 250 Hz). Durchführung von Anfang bis Ende: was auf dem Tisch liegt, wo die externe IMU
sitzt und wie sie an die Platine kommt, welche Folge gefahren und aufgezeichnet wird, wie die
Datei aussieht und wie sie ausgewertet wird. Der Versuch ist die Fortsetzung von E01
(Branch `experiments/servo-ident`, Breakout-Aufbau) auf der Platine: gleiche Anregungsfolge,
gleiches Dateiformat, dazu die Platinen-IMU als zweite Messung am Rumpf.

**Ziel**: Übertragungsfunktion Servo-Soll → Kardanwinkel je Achse: statische Kennlinie (Kardan-Grad je
Servo-Grad, Nullpunktfehler, Hysterese), Sprungantwort (Totzeit, Anstiegszeit, Überschwingen,
Maximalrate), Frequenzgang (Bandbreite, Phasenverlust) und daraus `ServoParams` für die Simulation
und `SERVO_*_GAIN/OFFSET` für `Config.h`.

## 1. Material

| Teil | Hinweis |
|---|---|
| Mainboard rev B1 mit Teensy, `revb_test` geflasht (Stand PR #17 oder neuer), Kalibrierung gespeichert | `cal show` muss für Servo 1 und 2 ein getrimmtes Fenster zeigen (nicht 1000/2000), siehe §3 |
| 1S-Versorgung (Akku oder Netzteil 4,0 V, 500 mA) an J_BAT1 + JP1 | Teensy läuft nur so |
| 2S-Akku an J_BAT2 (XT30) + JP2; **zum Trimmen** über einen Vorwiderstand ≈ 10 Ω / 5 W, **für die Läufe ohne** | Kein Labornetzteil: der Widerstand begrenzt beim Trimmen das Drehmoment, verfälscht aber Sprungantwort und Maximalrate, darum bei den Läufen raus. VSERVO liegt direkt am 2S, die W5652H vertragen bis 8,4 V |
| Kardan mit beiden TVC-Servos, montiert im Rohrstück oder im Raketenrumpf, Düse nach unten | Servos an **J_SERVO1** (Yaw) und **J_SERVO2** (Pitch), XH: Pin 1 Signal, 2 VSERVO, 3 GND_PWR |
| Externe IMU: **ICM-20948-Breakout** (aus dem Breakout-Flugcomputer) **oder ein MPU-6050** (auch als „MPU-9250“ verkaufte Clones) | `tvc imu` erkennt beide auf 0x68 oder 0x69 und meldet, was es gefunden hat. **Immer nur eine IMU an J_QWIIC**, beide belegen dieselben Adressen |
| **Kabel JST-SH 4-polig, 20–30 cm** vom Breakout zu **J_QWIIC** auf der Platine | Belegung J_QWIIC: 1 GND, 2 3V3, 3 SDA, 4 SCL. SparkFun-Breakout: Qwiic-Kabel direkt. MPU-Breakout (GY-521, GY-9250): Kabel mit offenem Ende an VCC, GND, SDA, SCL löten oder crimpen; der Regler auf dem Breakout läuft auch an 3,3 V |
| Motor-Dummy mit der Masse des Flugmotors (E12: 64 g) im Motoradapter | sonst ist die Trägheit kleiner als im Flug |
| Halterung: Rohr senkrecht in Schraubstock mit Holzbacken oder Stativklemme, Tisch stabil | was wackelt, zählt der Kardan-Gyro als Kardanbewegung |
| Klebeband/Kabelbinder, Libelle, Multimeter (Servospannung), Maßband (Hebelarm Gimbal–IMU) | |
| PC mit `pio`, `pyserial`, Repo mit dem Branch `experiments/servo-ident` für die Auswertung | |

## 2. Aufbau

1. **Rohr senkrecht einspannen**, Düse nach unten, Kardan frei beweglich über den ganzen Weg. Mit
   der Libelle senkrecht stellen: die Auswertung verankert den Kardanwinkel an der Schwerkraft, dafür
   muss die Schwerkraft quer zur Kardanachse stehen. Nichts darf gegen Servohörner oder Gestänge laufen.
2. **Externe IMU auf das Motorrohr** kleben oder mit Kabelbinder binden: auf das Teil, das mit der
   Düse kippt, **nicht** auf den Außenrahmen. Lage und Ausrichtung sind egal, der Chip muss nur
   fest sitzen (doppelseitiges Klebeband plus Kabelbinder). Welche IMU-Achse die Kardanachse ist,
   findet die Auswertung aus den Daten.
3. **Qwiic-Kabel** vom Breakout zu J_QWIIC. Schlaufe lassen, das Kabel darf den Kardan nicht bremsen
   und nicht straff werden, wenn der Kardan an der Fenstergrenze steht. Das Breakout bekommt 3V3
   von der Platine (Qwiic Pin 2), kein eigenes Netzteil.
4. **Servos** an J_SERVO1 (Yaw) und J_SERVO2 (Pitch). Beim ersten Mal nur 1S einschalten, dann 2S
   über den Vorwiderstand: ein falsch gepoltes Servo zieht sofort Strom, der Widerstand begrenzt ihn
   auf unter 1 A. Stecker vorher prüfen: Pin 1 Signal, 2 VSERVO, 3 GND_PWR.
   Lage der Pins auf der Platine: [Foto](../img/foto/2026-12-04_mainboard_revB1_servostecker.jpg)
   (so wie das Foto liegt: rechts Signal, Mitte Plus, links Minus).
5. **Platine** am Rumpf befestigen, wenn der Rumpf vorhanden ist (so misst die Platinen-IMU die
   Rumpfbewegung während der Servoläufe); sonst neben dem Aufbau auf dem Tisch, nicht lose.
6. USB zum PC. `pio device monitor` oder gleich das Aufnahmeskript.

Hebelarm notieren: Abstand Kardan-Drehpunkt bis Mitte des IMU-Chips (für die Plausibilität der
Querbeschleunigung in der Auswertung, nicht zwingend).

## 3. Vorbereitung an der Konsole (einmal je Aufbau)

**Zuerst die Servofenster am Kardan trimmen**, mit Vorwiderstand im 2S-Zweig. Die Zahlen in `Config.h`
sind SG90-Werte und für die W5652H am neuen Kardan nicht gemessen. Am einfachsten in der Werkbank
(Aktoren → Servo 1 „Trimmen …“, dann Servo 2), oder an der Konsole:

```
cal servo 1 300        Yaw trimmen, Stromwächter 300 mA über dem Ruhestrom
                       Mitte anfahren und mit c setzen; in Schritten (+50, +10, +1 ...) zum Anschlag,
                       bis der Kardan anliegt oder der Stromwächter auslöst; 30–40 us zurück, b = max;
                       dasselbe auf der anderen Seite, a = min; ok
cal servo 2 300        dasselbe für Pitch (Yaw hält dabei seine Mitte)
cal save
```

Beim Trimmen fährt `revb_test` Yaw und Pitch höchstens 500–2500 µs (FrSky nennt für die W5652H keine
Pulsgrenzen; wo der Hebel trotz größerem Puls nicht weiterfährt, ist das Ende des Servos). Die Flug-Firmware
bleibt bei 1000–2000 µs, bis das gemessene Fenster in `Config.h` steht. Danach den Vorwiderstand herausnehmen
und den Akku direkt anschließen.

```
status                 1S/2S/ARM, Bausteine; 2S muss da sein
cal show               servo_us 1 und 2 getrimmt (nicht 1500 1000 2000)?
tvc imu                externe IMU gefunden? TEST tvc_ext_imu OK, mit Typ (ICM-20948 oder MPU WHO_AM_I 0x..)
tvc status             Mitten und Fenster aus der Kalibrierung, Vorgabe-Amplitude, Dauer
tvc move Y <min>       Kardan an die Fenstergrenzen stellen (3 s je), hinschauen: 2–3° Luft zum Anschlag?
tvc move Y <max>       (Werte in Servo-Grad, wie sie tvc status zeigt)
tvc move P <min> / <max>
```

Schlägt der Kardan doch an: Fenster enger setzen, `tvc window Y <min> <max>`, oder noch einmal
trimmen. `tvc window` gilt nur bis zum Neustart; was in `Config.h` kommt, entscheiden wir nach der
Auswertung. Die Vorgabe-Amplitude A ist der kleinere Abstand der Mitte zu
den Fenstergrenzen (Yaw 92,5 im Fenster 70–115 → 22°); `tvc amp 18` setzt sie kleiner.

Dann `tvc zero`: 2 s Gyro-Nullpunkt beider IMUs, Aufbau nicht berühren. Das macht `tvc run` auch
selbst, aber so sieht man vorher, ob die Werte klein sind (< 1 °/s).

## 4. Die Folge, die gefahren wird

Je Achse etwa 77 s, Kommando in Servo-Grad relativ zur Mitte, A = Amplitude:

| Segment (`seg`) | Inhalt | Liefert |
|---|---|---|
| 1 `hold_start` | 2 s Mitte | Nullpunkt, Drift |
| 2 `staircase` | 5 Stufen bis +A, hinunter bis −A, zurück auf 0, je 0,8 s | statische Kennlinie, Nullpunktfehler, Hysterese |
| 3 `steps` | Sprünge A/4, A/2, A in beide Richtungen, dazwischen Mitte, je 1 s | Totzeit, Anstiegszeit, Überschwingen |
| 4 `alternate` | +A, −A, +A, −A, 0, je 0,8 s | Maximalrate |
| 5 `chirp_small` | Sinus 0,3 → 12 Hz logarithmisch in 20 s, Amplitude A/4 | Frequenzgang, Bandbreite |
| 1 `hold_start` | 1 s Mitte | |
| 6 `chirp_large` | dasselbe mit A/2 | Nichtlinearität, Ratenbegrenzung |
| 7 `hold_end` | 2 s Mitte | Drift |

Die andere Achse steht währenddessen auf ihrer Mitte. Aufgezeichnet wird mit 500 Hz je Zeile:
Zeit, Segment, Achse, Servo-Soll absolut und relativ, Pulsbreite, drei Drehraten und drei
Beschleunigungen der externen IMU (±2000 °/s, ±16 g, Tiefpass 152 Hz beim ICM-20948, 188 Hz beim MPU;
bis 2026-12-04 ±500 °/s und ±4 g, beides hat der W5652H übersteuert); dazu je Zeile eine
`#body,`-Zeile mit Drehrate und Beschleunigung der Platinen-IMU (Rumpf). Die Servos werden als
16-Bit-PWM mit der Grad-zu-Puls-Abbildung aus `Config.h` angesteuert (feiner als die
Servo-Bibliothek). Die Pulsrate ist 50 Hz, einstellbar mit `tvc frame` bis 333 Hz (Grenze der
W5652H); die Flug-Firmware auf rev B fährt 250 Hz.

`S` oder `q` während des Laufs bricht ab und stellt beide Servos auf Mitte.

## 5. Läufe und Aufnahme

Ein Befehl je Lauf, die Datei bekommt alles von `# kartonaut servo_ident v1` bis `# END`:

```bash
cd firmware
python tools/capture_tvc.py --out ../E02_w5652h_ps_7V4_yaw.csv --run Y --volt 7.4 \
    --note "W5652H, Kardan v2, 2S-Akku 7,8 V, Motor-Dummy 64 g, IMU MPU-6050, 2026-12-xx"
python tools/capture_tvc.py --out ../E02_w5652h_ps_7V4_pitch.csv --run P --volt 7.4 --note "..."
```

(`--run B` fährt beide Achsen in eine Datei, `--amplitude 18`, `--frame-hz 100`, `--cmd "tvc window Y 75 110"`
für Fenster; unter Linux heißt der Port `/dev/ttyACM0`, sonst `--port COM7`.)

Vor jedem Lauf die Servospannung am Multimeter an J_SERVO1 Pin 2 gegen Pin 3 messen und mit
`--volt` angeben; die Konsole schreibt zusätzlich den INA239-Wert (`# vservo_ina_v`) in den Kopf.

| Lauf | Servo / Kardan | Versorgung | Pulsrate | Zweck |
|---|---|---|---|---|
| 1 | W5652H, Kardan v2, ohne Motor-Dummy | 2S-Akku, Spannung notieren | 50 Hz | Messkette prüfen, Vergleich zu E01 (gleiche Servos am Breakout) |
| 2 | wie 1, mit Motor-Dummy 64 g | 2S-Akku | 50 Hz | Einfluss der Last |
| 3 | wie 2 | 2S-Akku voll (8,2 V) | 50 Hz | Flugkonfiguration, Start |
| 4 | wie 2 | 2S-Akku bei 7,0 V | 50 Hz | Flugkonfiguration, Ende des Flugs |
| 5 | wie 3 | 2S-Akku | 100 Hz, dann 250 Hz (`--frame-hz`; 250 Hz fliegt die Flug-Firmware) | lohnt eine höhere Pulsrate, und wie verhält sich der Servo bei der Flugpulsrate? |
| 6 | wie 3, Amplitude 10° | 2S-Akku | 50 Hz | Kleinsignal, Linearität |

Jeder Lauf auf beiden Achsen. Zwischen den Läufen die Servos ruhen lassen, bis sie wieder handwarm
sind (etwa 10 min, mit Lüfter weniger; siehe Wärmebudget unten), nach Lauf 3 die Befestigung der IMU
prüfen (nachgeben = Hysterese im Ergebnis).

**Stromwächter** (seit 2026-12-04): `tvc move` und `tvc run` lesen alle 20 ms den INA239 (2S-Zweig, beide
Servos). Liegt der Strom in einem Halte-Stück nach 250 ms Einschwingen 300 ms lang über 0,6 A, oder der
gleitende Mittelwert (2 s) über 1,5 A, fahren beide Servos auf Mitte, der Puls geht aus und der Lauf endet
mit `# END ... reason=current` und `TEST tvc_run_Y FEHL Stromwächter: ...`. Ohne INA239 sind beide Befehle
gesperrt. Grenzen ändern: `tvc guard 0.6 1.5` bzw. `capture_tvc.py --guard 0.6 1.5`. `tvc move` meldet
jetzt den Haltestrom und fährt danach auf Mitte; an jeder Fenstergrenze soll er deutlich unter der Grenze
liegen (freier Servo: einige 10 mA). Die CSV bekommt alle 20 ms eine Zeile `#pwr,t_us,i_a,vservo_v,i_avg_a`,
die Auswertung überliest sie.

Anlass: Beim ersten Lauf (2026-12-04) lag ein Servo in einer Endlage am Anschlag. Beide Servos wurden etwa
70 °C warm, die PLA-Halterung wurde weich und ein Servo hat sich gelockert. Lauf abgebrochen nach 50 s,
Daten nur zur Diagnose (`E02_daten/E02_L1_w5652h_ohneDummy_50Hz_yaw.csv`). Halterung wird in PETG neu gedruckt.

**Wiederholung von Lauf 1 (2026-12-04, `E02_L1b_*`)**, Fenster nach Haltestrom enger (Y 88,9..163,6, P 56,5..102,6;
an Y 84,9 und P 104,6 hielten die Servos mit 189 bzw. 111 mA gegen einen Widerstand, frei sind es ~50 mA):

| | Yaw | Pitch |
|---|---|---|
| Strom Mittel / Max | 84 / 345 mA | 72 / 273 mA |
| Energie, mittlere Leistung (2S-Zweig) | 48 J, 0,62 W | 42 J, 0,54 W |
| Haltestrom Mitte am Anfang / am Ende | 49 / 152 mA | 50 / 110 mA |
| Zeilen | 36 326 von 38 500 (Aufnahme zu langsam, behoben) | 38 500, 8 mit `nan` (I²C) |

Ein Lauf ohne Anschlag erwärmt die Servos kaum (wenige K); die 70 °C des ersten Laufs kamen vom Drücken in
der Endlage. Die Kennwerte sind **nicht verwertbar**: Der Kardanwinkel aus dem Gyro driftet bis ±40°, weil
die externe IMU in beiden Läufen bei ±4 g und bei Pitch auch bei ±500 °/s übersteuerte (seitdem ±16 g und
±2000 °/s). Das scheinbare Spiel an Yaw (Treppe K+ 0,05 gegen K− 0,32, Hysterese bis 7,4°) war eine Folge
davon: Von Hand hat Yaw kaum Spiel, und Lauf 1c zeigt es nicht mehr.

**Lauf 1c (2026-12-04, `E02_L1c_*`)**: gleicher Aufbau, externe IMU jetzt ±2000 °/s und ±16 g; Haltestrom an
allen vier Endlagen der engeren Fenster 55–74 mA (frei). Beide Läufe vollständig: 38 500 Zeilen, keine `nan`,
Gyro bis 430 °/s, Beschleunigung bis 10,9 g (die ±4 g von vorher waren also weit übersteuert).

| Kennwert | Yaw (A = 27 Servo-Grad) | Pitch (A = 15 Servo-Grad) |
|---|---|---|
| K statisch, Kardan-Grad je Servo-Grad | **0,323** (1/3,09), K+ 0,329 / K− 0,308 | **0,306** (1/3,27), K+ 0,274 / K− 0,314 |
| Nullpunktfehler | 0,00° | −0,21° |
| Linearität RMS / Hysterese Mittel (max) | 0,17° / 0,17° (0,28°) | 0,34° / 0,57° (0,69°) |
| Kardanweg bei ±A | etwa ±8,7° | etwa ±4,6° |
| Totzeit / Anstieg 10–90 % (Median) | 36 ms / 20 ms | 34 ms / 14 ms |
| Überschwingen max / Maximalrate am Kardan | 10 % / 429 °/s | 7 % / 420 °/s |
| PT2 + Totzeit (Fit an Sprünge) | K 0,313, ωn 76 rad/s (12,1 Hz), ζ 0,82, τ 31 ms, RMS 0,35° | K 0,290, ωn 119 rad/s (19,0 Hz), ζ 0,74, τ 29 ms, RMS 0,45° |
| Frequenzgang | Betrag bis 12 Hz ohne −3 dB, Phase −45° bei 3,3–3,5 Hz, −90° bei 7,0–7,3 Hz | −45° bei 2,3–3,0 Hz, −90° bei 6,3–7,0 Hz |
| Strom, Energie | 84 mA Mittel, 47 J | 72 mA Mittel, 42 J |

Befunde:
- **Umrechnung**: etwa 3,1–3,3 Servo-Grad je Kardan-Grad, nicht 23 wie in `Config.h` und nicht 6 wie beim SG90
  2025. Was nach `Config.h` kommt, nach Lauf 2 (mit Motor-Dummy) entscheiden.
- **Bandbreite** ist durch die Totzeit (≈ 30 ms, davon bis zu 20 ms aus der 50-Hz-Pulsrate) begrenzt, nicht
  durch den Betrag: Lauf 5 (100/250 Hz) sollte die Phase deutlich verbessern.
- **Pitch-Weg**: mit dem engeren Fenster nur etwa ±4,6° am Kardan; prüfen, ob das für den Regler reicht.
- Nach dem großen Chirp halten beide Servos die Mitte mit mehr Strom als am Anfang (Yaw 154 statt 49 mA,
  Pitch 110 statt 50 mA), reproduzierbar in 1b und 1c. Ursache offen (Mitte nach schneller Bewegung leicht
  versetzt und verspannt?); unkritisch für die Wärme, aber im Flug ein Dauerstrom.

Auswertung: `python simulation/scripts/ident_servo.py docs/experiments/E02_daten/E02_L1c_..._yaw.csv`,
Diagramme in `simulation/out/`.

Die Auswertung (`simulation/tvcsim/ident.py`) interpoliert seitdem über Zeilen mit `nan`; `capture_tvc.py`
liest blockweise (Serial.readline() holte Byte für Byte, der Teensy verwarf, was der PC nicht abholte).

Während des Laufs: Aufbau nicht berühren, Tisch nicht anstoßen, nicht am Kabel ziehen. Hört sich
ein Servo an der Fenstergrenze an wie blockiert: `S`, Fenster enger, Lauf wiederholen.

## 6. Auswertung

Das Auswerteskript liegt auf `main` (`simulation/tvcsim/ident.py`, `simulation/scripts/ident_servo.py`):

```bash
cd simulation
python scripts/ident_servo.py ../E02_w5652h_ps_7V4_yaw.csv
python scripts/ident_servo.py --synthetic        # Probelauf ohne Hardware
```

Ausgabe: Bericht auf der Konsole, `out/ident_<name>_<achse>.png` (Zeitverlauf, Kennlinie,
normierte Sprungantworten, Frequenzgang), `out/ident_<name>_<achse>.json` mit allen Zahlen und ein
fertiger `ServoParams(...)`-Block. Die `#body,`-Zeilen überliest das Skript; sie sind für den
nächsten Schritt (Rumpfbewegung herausrechnen) da.

Was wir aus den Läufen eintragen wollen:

- **K** Kardan-Grad je Servo-Grad und sein Kehrwert → `SERVO_*_GAIN` (heute 23 in `Config.h`, E01-Befund: 6?).
- **Nullpunktfehler** → `SERVO_*_OFFSET` bzw. die Servo-Mitte in der Kalibrierung (`cal servo`).
- **Totzeit, Anstiegszeit, Überschwingen, Maximalrate** → `ServoParams` in `simulation/tvcsim/params.py`.
- **Bandbreite** und Unterschied kleiner/großer Chirp → Reglerauslegung, Entscheidung zur Pulsrate.
- **Spannungsabhängigkeit** (Lauf 3 gegen 4) → ob die Reglergewinne über den Flug angepasst werden müssen.

Zum Weitergeben reichen die CSV-Dateien und die Notizen aus Abschnitt 7.

## 7. Protokoll

Je Lauf: Dateiname, Servo-Typ und Kardan, Versorgung mit gemessener Spannung, Motor-Dummy ja/nein,
Pulsrate, Amplitude, Fenster, Hebelarm Drehpunkt–IMU, Raumtemperatur, Auffälligkeiten (Anschlag,
Summen, Zittern, Kabel), `TEST tvc_run_Y/P OK` mit Zeilenzahl (Soll ca. 38 500 je Achse bei 500 Hz),
Gyro-Nullpunkte beider IMUs aus den `CAL tvc_*_gyro_bias_dps`-Zeilen.

## 8. Grenzen

- Die externe IMU misst die Bewegung des Motorrohrs gegen die Welt. Rumpfbewegung steckt mit drin;
  mit der Platinen-IMU am Rumpf lässt sie sich später abziehen (noch nicht im Skript).
- Die 16-Bit-PWM bei 50 Hz löst 0,3 µs auf, die Servo-Elektronik selbst typisch 1–2 µs; die Chirps
  sind damit glatt, die Rundung auf ganze Grad der Flug-Firmware (`PWMServo`) kommt im Flug dazu.
- 50 Hz Pulsrate bringen bis zu 20 ms Latenz; sie steckt in der gemessenen Totzeit wie im Flug.
- MPU-6050 statt ICM-20948: Gyro-Rauschen etwa gleich (Datenblatt 0,005 gegen 0,015 °/s/√Hz),
  Tiefpass 188 statt 152 Hz, Skalenfehler des Gyros bis etwa ±3 %. Die statische Kennlinie verankert
  die Auswertung an der Schwerkraft, der Skalenfehler geht dort nicht ein. Welche IMU lief, steht im
  Dateikopf (`# imu:`).
- Das I²C-Lesen der externen IMU (12 bzw. 14 Byte bei 400 kHz) und das SPI-Lesen der Platinen-IMU brauchen
  zusammen unter 1 ms je 2-ms-Takt; bei 500 Hz bleibt die Zeitbasis sauber, die Zeitspalte ist die
  Messzeit des Kommandos.
