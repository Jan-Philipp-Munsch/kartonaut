# Werkbank: Oberfläche für das Mainboard rev B1

Die Werkbank verbindet den PC über den USB-Anschluss des Teensy mit der Platine, zeigt die Messwerte
live, stößt die Prüfungen an und führt durch die Kalibrierung. Das Programm ist Python: es liest die
serielle Schnittstelle, wertet die Zeilen der Testkonsole aus und schickt Befehle und Kalibrierwerte
an den Teensy. Die Bedienung läuft im Browser auf dem eigenen Rechner (kein Netz nötig).

![Live-Ansicht der Werkbank](../../../docs/img/werkbank_live.jpg)

Stand 04.12.2026: erste Version, dazu Servo-Trimmen mit Stromwächter. Gegen die simulierte Platine
getestet (25 Tests, im Browser bedient), die Firmware baut. **Seit 04.12.2026 an der echten Platine:**
Gyro, Beschleunigung (sechs Lagen), Barometer und Servos kalibriert und gespeichert (`docs/BUILD.md` §3a).

Beim Verbinden schickt die Werkbank `q` und wartet auf `READY`. So endet ein Befehl, der auf dem Teensy
aus einer abgerissenen Verbindung noch läuft (`stream`, offene Rückfrage). Solange die Konsole nicht
antwortet, steht oben „Warte auf die Konsole (READY)“, und Befehle warten in der Schlange. Hängt es dort,
Teensy kurz stromlos machen oder `revb_test` neu flashen.

## Starten

```bash
pip install pyserial numpy
```

```bash
cd firmware && pio run -e revb_test -t upload
```

```bash
python firmware/tools/werkbank.py
```

Auf dem Teensy muss die Testkonsole `revb_test` laufen, und zwar der Stand mit den Befehlen `stream`
und `cal set` (ab 14.11.2026). Ohne Hardware:

```bash
python firmware/tools/werkbank.py --sim
```

| Schalter | Wirkung |
|---|---|
| `--port COM7` | diesen Port nehmen; ohne Angabe wird ein Teensy gesucht |
| `--sim` | simulierte Platine mit bekannten Sensorfehlern (`sim.py`) |
| `--http-port 8765` | Port der Oberfläche auf 127.0.0.1 |
| `--no-browser` | Browser nicht selbst öffnen |
| `--out <ordner>` | Ziel für Berichte und Aufzeichnungen (Standard `firmware/test_reports/`) |

Die Platine braucht den 1S-Zweig (siehe `Tischtest_revB1.md` §2); Servos, Motor und Pyro zusätzlich 2S.

## Die fünf Reiter

| Reiter | Inhalt |
|---|---|
| **Live** | Beschleunigung, Drehrate, Magnetfeld und Höhe als Verlauf über 20 s (25, 50 oder 100 Hz), Akkus, ARM, Pyro-Durchgang, Strom, Druck, Temperatur, Feuchte, Lage als 3D-Ansicht. Umschaltbar zwischen „kalibriert, Körperachsen“ und „roh, Chip-Achsen“. „Aufzeichnen“ schreibt die Rohdaten als CSV. |
| **Prüfungen** | Ein Knopf je Prüfung der Testkonsole, Ergebnistabelle (in Ordnung, Fehler, übersprungen, nicht bestückt), Bestückungsliste zum Umschalten, Bericht als Markdown und JSON wie `bench_test.py`. |
| **Kalibrierung** | Je Sensor ein Schritt mit Erklärung, Start und aktuellen Werten; unten Speichern, Laden, Standardwerte, Löschen. |
| **Aktoren** | Servos (Mitte, Grenzen, Durchlauf, µs, Trimmen), Testmodus „Platine steuert Servos“ (`follow`), Rollmotor, Pyrokanäle. |
| **Konsole** | Alle Zeilen der Testkonsole und eine Befehlszeile. |

Rückfragen der Firmware (`WAIT`, `ASK`, `CONFIRM`) erscheinen als Dialog. Pyro zündet nur, wenn die
Firmware ARM und Durchgang sieht und das Wort `JA` von Hand eingetippt wurde; die Oberfläche tippt es
nie selbst.

## Kalibrierung: was es gibt und wofür

| Schritt | Verfahren | Wer rechnet | Nutzt die Flug-Firmware den Wert? |
|---|---|---|---|
| Gyro-Nullpunkt | Mittel in Ruhe, mit Rauschen und Temperatur | Teensy (`cal gyro`) | nein, sie misst vor jedem Start neu; hier Bauteilprüfung |
| Beschleunigung | geführt: 6 Lagen, Offset = (max + min)/2, Skalierung = 2 g/(max − min) | Teensy (`cal acc`) | ja |
| Beschleunigung, frei | beliebig viele ruhende Lagen, Offset und Skalierung so, dass der Betrag überall 1 g ist | PC, dann `cal set` | ja |
| Magnetometer | Ellipsoid-Fit: Hard-Iron (Mittelpunkt) und Soft-Iron (3×3) | Teensy (`cal mag`) oder PC mit Bild der Abdeckung | ja, am Boden für den Kurs, zusammen mit den Achsen |
| Achszuordnung | Spitze nach oben, +x nach oben, dann drehen | Teensy (`cal axes`) | ja |
| Barometer | Bodendruck und Rauschen | Teensy (`cal baro`) | nein, Bodendruck wird vor dem Start gemessen |
| Spannungsmessung | Teensy-Wert gegen Multimeter, Faktor je Kanal | Teensy (`cal adc`) | noch nicht |
| Strommessung | Offset ohne Last, Verstärkung gegen bekannte Last | Teensy (`cal ina`) | noch nicht |
| Servos | Mitte und Grenzen in µs, von Hand angefahren, Stromwächter (siehe unten) | Teensy (`cal servo n [mA]`) | noch nicht (`Config.h`); die Testkonsole und `tvc` klemmen danach auf das getrimmte Fenster |
| Gyro-Skala prüfen | Platine um 90°, 180° oder 360° drehen, integrierte Drehrate vergleichen | PC | nur Prüfung, nichts gespeichert |

Hintergrund der Verfahren:

- **Lagen als Bild**: Wo die Platine ausgerichtet werden muss (`cal acc`, `cal axes`, `cal mag`),
  zeigt die Rückfrage eine Skizze der Platine in der verlangten Lage, mit Teensy, USB-Stecker,
  Funkmodul, Summer und Servosteckern zum Wiedererkennen (`static/poses.js`, Maße aus dem KiCad-Layout).
  Die Texte der Firmware haben bis 04.12.2026 von der „langen Kante mit dem Teensy-USB“ gesprochen;
  der USB-Stecker sitzt aber an der kurzen Kante zur Spitze. Jetzt: beide flach, beide langen Kanten
  (Funkmodul, Summer/J_STACK), Spitze unten, Spitze oben. Für das Ergebnis ist die Reihenfolge egal,
  jede Achse muss nur einmal nach oben und einmal nach unten zeigen.

  ![Die sechs Lagen von cal acc in der Werkbank](../../../docs/img/werkbank_lagen_cal_acc.jpg)
- **Beschleunigungssensor**: das 6-Lagen-Verfahren (ST Design Tip DT0053) bestimmt Offset und
  Verstärkung je Achse aus den Lagen ±1 g. Die freie Variante braucht keine genau ausgerichteten
  Lagen: sie löst Σ (s·(a − b))² = g² für alle Lagen gleichzeitig. Querempfindlichkeit wird nicht
  bestimmt; der Kalibrierblock hat dafür kein Feld.
- **Magnetometer**: Hard-Iron verschiebt die Kugel der Messpunkte, Soft-Iron verformt sie zum
  Ellipsoid. Der Fit ist derselbe wie in `lib/calstore/EllipsoidFit.h`; die Annahmegrenzen (alle
  acht Oktanten, Residuum unter 10 %, Feld 0,15 bis 1,2 gauss) ebenfalls. Die Werte gelten nur für
  die Umgebung der Messung, also in der fertig montierten Avionik wiederholen. Vor dem Fit werden die
  Punkte auf ihren Schwerpunkt geschoben und normiert: die Form „… = 1“ des Fits gilt nur, wenn der
  Nullpunkt im Ellipsoid liegt. Bis 04.12.2026 fehlte das, und bei einem Hard-Iron-Versatz über dem
  Erdfeld (≈ 0,5 gauss; Summer-Magnet, Teensy, Akku nah am Sensor) kam trotz voller Abdeckung „kein
  Ellipsoid“. Am PC werden danach bis zu 20 % grobe Ausreißer verworfen und neu gefittet; die Zahl steht
  im Ergebnis. Der Simulator hat jetzt einen Versatz von 1,2 gauss, damit das auffällt.

  ![Magnetometer-Fit mit 1,2 gauss Versatz im Simulator](../../../docs/img/werkbank_mag_fit_versatz.jpg)
- **Gyro-Skala**: der Kalibrierblock speichert keinen Skalenfaktor. Die Prüfung zeigt, ob einer
  nötig wäre.
- **Platine steuert Servos** (`follow [us_pro_grad] [swap]`, `Follow.cpp`): Testmodus, kein Regler.
  Die Lage beim Start ist Null; Kippen um Körper-x stellt Yaw, um Körper-y Pitch (mit `cal axes`, sonst
  Chip-Achsen), Standard 10 µs pro Grad, negativ kehrt um, `swap` tauscht x und y. Kippwinkel aus dem
  Gyro, mit 0,5 s auf die Beschleunigung gezogen. Die Servos bleiben im getrimmten Fenster; einen
  Stromwächter gibt es hier nicht. Stoppen mit q (Knopf „Stoppen“ oder „Abbrechen“).
- **Servos trimmen** (`cal servo n [mA]`, `Calib.cpp`): du fährst den Servo in beliebig großen
  Schritten (Knöpfe ±1 bis ±250 µs, Pfeiltasten) oder auf einen Wert; jede Bewegung läuft als Rampe mit
  100 µs/s, darum ist ein großer Schritt für den Stromwächter nicht gefährlicher als viele kleine. Mitte, min und max setzt du
  selbst, min und max etwa 30–40 µs vor dem Anschlag. Der INA239 misst dabei den Strom des 2S-Zweigs.
  Liegt er länger als 80 ms mehr als die Grenze (Standard 300 mA) über dem Ruhestrom, hält der Servo an
  und fährt 30 µs zurück; drückt er danach im Stand noch einmal, wird er losgelassen. Fällt 2S unter
  6 V (etwa an einem Vorwiderstand), lässt die Firmware beide Servos los und bricht ab. Bei Yaw und
  Pitch hält die andere Achse ihre Mitte, weil die Anschläge des Schubstangen-Kardans von ihr abhängen.
  Harte Grenze der Testkonsole für Yaw und Pitch: 500–2500 µs (`Config.h`, `SERVO_TVC_BENCH_*`), damit
  sich der ganze Weg der W5652H abfahren lässt. FrSky nennt im Handbuch der Xact W5600 keine
  Pulsgrenzen, nur den einstellbaren Weg (90°/120°/180°) und die Mitte (1500 µs oder 760 µs); wo der
  Hebel trotz größerem Puls nicht mehr weiterfährt, ist das Ende des Servos. Die Flug-Firmware bleibt
  bei 1000–2000 µs (`SERVO_TVC_HARD_*`), bis das gemessene Fenster in `Config.h` steht.
  Der INA239 mittelt über 50 ms; der Servo fährt nach dem ersten Kontakt noch etwa 15 µs weiter.
  Ohne Labornetzteil begrenzt ein Widerstand von etwa 10 Ω / 5 W vor dem 2S-Akku zusätzlich das
  Drehmoment, falls etwas schiefgeht.

  ![Servo trimmen im Simulator](../../../docs/img/werkbank_servo_trimmen.jpg)

## Aufbau

| Datei | Aufgabe |
|---|---|
| `__main__.py`, `../werkbank.py` | Start, Portwahl |
| `link.py` | Lesefaden an der seriellen Schnittstelle, Befehlswarteschlange, Rückfragen, Live-Daten, Aufnahme für die Fits; nutzt Parser und Bericht aus `../bench_test.py` |
| `calmath.py` | Kalibrierung anwenden, Ellipsoid-Fit, Lagen-Fit, Ruheerkennung, Skalenprüfung, Lage (nur numpy) |
| `sim.py` | simulierte Platine mit dem Zeilenprotokoll der Testkonsole |
| `server.py` | Webserver aus der Standardbibliothek, nur auf 127.0.0.1, mit Sitzungs-Token |
| `static/` | Seite, Stil, Skript (ohne fremde Bibliotheken); `poses.js` zeichnet die Platinenlagen der Kalibrierung |
| `../test_bench_gui.py` | Tests ohne Hardware: `python -m pytest firmware/tools/test_bench_gui.py` |

Die Firmware-Seite steht in `examples/revb_test/`: `Stream.h` (Format der Live-Zeilen) und
`calSet()` in `Calib.cpp` (Namen und Grenzen von `cal set`).

Ablauf einer Verbindung: Befehle laufen einzeln. Solange keiner ansteht, läuft `stream`; vor jedem
Befehl beendet die Werkbank den Strom mit `q` und startet ihn danach neu. Die Live-Werte kommen roh
vom Teensy, die Kalibrierung rechnet der PC aus den Werten von `cal show`; so lassen sich roh und
kalibriert vergleichen und aus den Rohwerten neue Kalibrierwerte bestimmen.

## Grenzen dieser Version

- Nur die Testkonsole `revb_test`, nicht die Flug-Firmware (die spricht ein anderes Protokoll).
- Versuch E02 (`tvc ...`) läuft weiter über `capture_tvc.py`; in der Konsole der Werkbank gehen die
  Befehle, die CSV wird dort aber nicht gespeichert.
- `watchdog fire` startet den Teensy neu; die Werkbank meldet die getrennte Verbindung, danach neu
  verbinden.
- Die Lage in der 3D-Ansicht schätzt der PC aus Drehrate und Beschleunigung. Sie dient der
  Anschauung und ist nicht die Lage, die die Flug-Firmware rechnet.
