# Flug-Firmware

PlatformIO-Projekt für den Teensy 4.1. Die Firmware liest die Sensoren, schätzt Lage und
Höhe, führt den Flugzustandsautomaten, regelt den Schubvektor, zündet die Bergung, funkt
Telemetrie und loggt jeden Durchlauf auf die SD-Karte. Die Regler sind in `Config.h`
abgeschaltet, bis der Prüfstand (Experiment E02) sie freigibt. Nichts davon ist bisher am
Gerät gelaufen; die Logik ist in den nativen Tests geprüft (`pio test -e native`, 81 Tests).
**Motorstart an Bord** (seit 08.12.2026 in `main`, am Gerät noch nicht gelaufen): Die Rakete zündet
ihren Motor selbst über Pyro 1, gestartet per gesichertem Funkbefehl vom Laptop
(`tools/ground/launch.py`, Abschnitt *Motorstart an Bord* unten, `docs/Plan_Bordzuendung_2026-10-27.md`).
Für *Kartonaut 1* (Modulbauweise Stand 2b/2c) entfällt der Rollmotor; der Rollregler bleibt aus, die Lage
kommt als Quaternion aus dem Gyro (`Attitude.*`). Masse 0,704 kg und Hebelarm 0,218 m (Kardanpunkt 41,5 mm, korrigiert am 04.12.2026) aus
`cad/mass_stand2b.md` gehören nach dem Wiegen in `Config.h` (`MASS_KG`, `MOMENT_ARM_M`), und mit ihnen
kleinere Gewinne (Kp 2, Ki 1, Kd 0,45 statt 5, 0 und 1, `docs/Gewicht_und_Landung_2026-10-23.md` §4b;
I-Anteil erst ab der Starterkennung); der Fallschirm-Servo an `J_SERVO3` löst die CO₂-Kapsel aus.

```bash
pio run                        # Flug-Firmware für den Breakout-Aufbau bauen
pio run -e teensy41_revb       # dieselbe Firmware für das Mainboard rev B
pio run -t upload              # flashen (teensy-cli)
pio device monitor             # 115200 Bd, Teleplot-kompatibel; ? c r a s als Befehle (x, f nur in SAFE/LANDED)
pio test -e native             # 81 Tests ohne Hardware (oder: python tools/run_native_tests.py)
pio run -e i2c_scanner -t upload   # einen Test-Sketch flashen
```

## Module

| Datei | Aufgabe | ohne Hardware testbar |
|---|---|---|
| `src/main.cpp` | `setup()` und die 250-Hz-Schleife: Sensoren, Kalibrierung, Lage, Kalman, Zustandsautomat, Regler, Pyro, Telemetrie, Log, Zustandsspeicher, Watchdog | – |
| `src/Config.h` | Alle Pins (je Board), physikalischen Parameter, Reglergewinne, Schwellen des Automaten, Pyro, Telemetrie, Watchdog, Schalter | – |
| `src/Sensors.h` | Schnittstelle: `SensorSample` (spezifische Kraft, Drehrate im Körpersystem, Druck, Höhe, Akkus, ARM, Durchgang), Kalibrierung | – |
| `src/Sensors_breakout.cpp` | Rückende Breakouts: ICM-20948 roh ohne DMP (±4 g, ±2000 °/s, DLPF 50 Hz), BMP280, INA219. Kein ARM, kein Durchgang: Pyro gesperrt. | – |
| `src/Sensors_revb.cpp` | Rückende Mainboard rev B: IMU nach WHO_AM_I (LSM6DSV16X auf rev B1, sonst ICM-42688-P) als Mittel über den FIFO (~3,8 Sätze je Loop), BMP390/388 mit 50 Hz, INA239 mit 10 Hz an SPI1, Magnetometer LIS3MDL mit 62,5 Hz an I²C, Akkus/ARM/Durchgang über die Mux mit 20 Hz, versetzt verteilt; Achsen, Accel und Hard-/Soft-Iron aus der Kalibrierung (`g_cal`); Kerbfilter auf der Drehrate (`GYRO_NOTCH_HZ`) | – |
| `src/Attitude.*` | Lage als Gyro-Quaternion, Init aus der Beschleunigung auf dem Pad, Oben-Vektor, Kippwinkel in Servoachsen, Rollwinkel; `MahonyAid`: Stützung am Boden mit Beschleunigung und Magnetometer (Kurs), lernt den Gyro-Nullpunkt | ✅ |
| `src/Filters.h` | Biquad (Notch, Tiefpass), Tiefpass 1. Ordnung mit Zeitkonstante | ✅ |
| `src/KalmanZ.*` | 2-Zustands-Kalman (Höhe, Vertikalgeschwindigkeit): Vorhersage mit der Beschleunigung jeden Loop, Barometer nur bei neuem Wert, Ausreißertor (`KALMAN_GATE_SIGMA`) | – |
| `src/FlightState.*` | Flugzustandsautomat SAFE → PAD_READY → BOOST → COAST → APOGEE → DESCENT → LANDED, ABORT; Motorstart ARMED → COUNTDOWN → IGNITION, MISFIRE; Ereignisse mit Zeitstempel | ✅ |
| `src/ControlLaw.*` | Reglergleichungen Pitch/Yaw (PID, Moment → TVC-Winkel → Servo-Grad, Fenster) und Roll; identisch zu `tvcsim` | ✅ (SIL) |
| `src/Control.*` | Servos als 16-Bit-PWM mit `SERVO_FRAME_HZ`, H-Brücke, Fallschirm-Servo | – |
| `src/Pyro.*` | Zündlogik je Kanal: Zustand, Flugzeit, ARM, Durchgang; Puls in voller Länge (die Durchgangsmessung gilt während der Zündung nicht), Reservekanal (Fallschirm) oder Anzünder des Landemotors; Startpuls für den Motorstart (Durchgang in einer Messlücke) | ✅ |
| `src/ChuteRelease.h` | Fallschirm-Servo an J_SERVO3 (*Kartonaut 1*: sticht die CO₂-Kapsel an): öffnet in APOGEE/DESCENT, frühestens 2 s nach dem Start, bleibt offen bis SAFE | ✅ |
| `src/LaunchAuth.*`, `src/Sha256.*` | MAC für ARM und LAUNCH (HMAC-SHA256 über Typ, seq, nonce, Raketen-ID), nonce genau einmal | ✅ |
| `src/LaunchControl.*` | Startvorbedingungen, Servo-Selbsttest, Summer-/LED-Takt, IGN-Aufzeichnung, Freigaben der Pyro-Kanäle, Messlücke | ✅ |
| `src/E22Config.h` | E22-Registerwerte aus `Config.h` (Rakete und Laptop gleich) | ✅ |
| `src/Secrets.example.h` | Vorlage für den Startschlüssel `src/Secrets.h` (nicht im Repo) | – |
| `src/LandingBurn.*`, `src/ThrustCurveE12.h` | Zündentscheidung für das Landebrennen: Aufsetzkosten aus einer 1D-Simulation der E12-Kurve mit Bodenkontakt, Zündung im Minimum (Port von `tvcsim.landing`) | ✅ |
| `src/ThrottleLaw.*` | Schubdrossel (Scout-F-Pads): Zündung mit Reserve, Schubschätzung in der Spitze, zeitbasierte Führung auf Höhe 0 zum Brennschluss, Schubabbruch beim Aufsetzen (Port von `tvcsim.throttle`) | ✅ |
| `src/Telemetry.*`, `src/Crc16.h` | Funkprotokoll (Rahmen, TLM/EVT/ACK/IGN, Kommandos, Parser, CRC-16/CCITT) | ✅ |
| `src/StateMemory.*`, `src/StateStore.*` | Zustandsspeicher (Magic + CRC) und seine Ablage in DMAMEM für den Neustart im Flug | ✅ / – |
| `src/Watchdog.*` | RTWDOG mit `WDT_TIMEOUT_MS`, Reset-Ursache | – |
| `src/FlashLog.*`, `lib/qspiflash/` | Flugschreiber im QSPI-Flash unter dem Teensy (W25Q128, 16 MB): roher, nicht blockierender Treiber (eine Seite je Loop, wartet nie), Sitzung ab PAD_READY, Kopie zur SD beim nächsten Start | – |
| `src/SDLogger.*`, `src/LogRing.h` | Flug-Log: Ringpuffer im PSRAM (6 MB; ohne PSRAM 384 KB RAM2), SD-Karte nur in SAFE und ab DESCENT in der freien Zeit des Loops, Vorallokation 64 MB, TMP-Recovery, CSV-Export | ✅ (Ring) |
| `src/Timing.*` | Nicht blockierender Loop-Takt auf `micros()`, gemessenes dt, Slack bis zur Deadline, Overrun-Warnung | – |
| `src/Indicators.*` | WS2812B und Summer: Start, Zustandsfarbe, Warnung | – |
| `src/MathTypes.h` | `Vec3`, `Quaternion`, Vektorrotation (ohne Arduino) | ✅ |

## Ablauf im Flug

1. **Einschalten → SAFE.** Die Firmware misst 4 s den Gyro-Nullpunkt und den Bodendruck
   (Rakete ruhig halten; Bewegung über 2 °/s startet die Messung neu) und initialisiert die
   Lage aus der Schwerkraft. Danach stützt `MahonyAid` die Lage, solange die Rakete ruht
   (Beschleunigung ≈ 1 g, Drehrate < 5 °/s): die Schwerkraft hält die Kippwinkel, das
   kalibrierte Magnetometer den Kurs, der I-Anteil lernt den Rest-Nullpunkt. So driftet die
   Lage auch bei langer Wartezeit auf der Rampe nicht weg. Blau.
2. **Kommando PAD_READY** (Bodenstation oder `r` auf USB) → **PAD_READY**, nur wenn kalibriert
   und IMU und Barometer da sind. Log beginnt. Grün. `CALIBRATE` (`c`) wiederholt die
   Nullpunkte, `SAFE` (`s`) geht zurück.
3. **Start** erkannt bei |a| > 2 g für 50 ms → **BOOST**: Pitch/Yaw-Regler aktiv (wenn
   `PY_CONTROL_ACTIVE`). Ab hier nur noch Gyro (plus dem am Boden gelernten Nullpunkt): unter
   Schub misst der Beschleunigungssensor den Schub, nicht die Schwere. Weiß.
4. **Brennschluss**: axiale spezifische Kraft unter 3 m/s² für 100 ms, Rückfall 4,5 s →
   **COAST**: Servos auf Mitte, Rollregler weiter.
5. **Apogäum**: Kalman-vz < −0,5 m/s und Barometer 1 m unter seinem Maximum, beides 200 ms,
   frühestens 0,5 s nach Brennschluss, Rückfall 6 s → **APOGEE**: der Fallschirm-Servo öffnet und
   sticht die CO₂-Kapsel an (`CHUTE_SERVO_RELEASE`, frühestens 2 s nach dem Start, ohne ARM), und
   Pyro zündet, wenn ARM und Durchgang da sind und seit dem Start mindestens 2 s vergangen sind
   (80 ms Puls in voller Länge, zweiter Versuch nach 0,5 s, wenn danach wieder Durchgang da ist,
   Kanal 2 als Reserve 1,5 s später).
   Magenta.
6. **DESCENT** 1 s nach der Zündung; **LANDED** bei |vz| < 0,5 m/s und Höhe < 5 m für 2 s,
   Rückfall 2 min. Log wird geschlossen, Zustandsspeicher gelöscht.
7. **ABORT** vom Boden (`a`): auf dem Pad zurück nach SAFE (mit `s`); im Flug Regler aus,
   die Bergung läuft über die Zeitrückfälle weiter.

**Landebrennen** (`RECOVERY_MODE = LANDING_BURN`, Studie in `docs/Physik_Review_2026-10-23.md`):
APOGEE geht ohne Zündung in **DESCENT** (freier Fall, Servos Mitte). `LandingBurn.cpp` rechnet
jeden Takt die Aufsetzkosten für eine Zündung jetzt und einen Takt später und zündet im Minimum →
**LANDING_BURN**: Pyro-Kanal 2 (Anzünder des zweiten Motors, 1 s Puls bis zum Durchbrennen),
Pitch/Yaw-Regler aktiv, **LANDED** wenn die Rakete ruhig am Boden liegt oder spätestens nach
`LANDING_BURN_MAX_MS`. Hat der Anzünder keinen Durchgang, ist nicht scharf oder kommt ABORT,
fällt die Bergung auf den Fallschirm (Kanal 1 in APOGEE) zurück. Für den Erstflug steht
`RECOVERY_MODE = CHUTE`.

**Schubdrossel** (`THROTTLE_ENABLED`, Pads nach BPS Scout F am dritten Servokanal
`PIN_SERVO_THROTTLE`, rev B J_SERVO4): im Landemodus zündet `ThrottleLaw` früher (Reserve für
einen schwachen Motor), lässt in der Schubspitze die Pads draußen und schätzt dabei den wahren
Schub aus |a|, führt dann zeitbasiert auf Höhe 0 und −0,5 m/s zum Brennschluss und schwenkt die
Pads beim Aufsetzen ganz ein. Kennlinie und Mindestschub `THROTTLE_F_MIN` misst Experiment E05;
bis dahin bleibt die Drossel aus. Studie: `docs/Physik_Review_2026-10-23.md` §4.

Jeder Übergang geht als EVT-Rahmen über Funk, auf USB-Serial und ins Log. Alle Schwellen
stehen in `Config.h` (`FS_*`, `PYRO_*`, `LAUNCH_*`).

### Motorstart an Bord (27.10.2026)

Die Rakete zündet den Motor über **Pyro 1 (J9, `LAUNCH_CH = 0`)**. Pyro 2 bleibt dem Anzünder des
Landebrennens. Gestartet wird per Funk vom Laptop (`tools/ground/launch.py`), nachdem die Rakete am Pad
eingeschaltet, der Anzünder gesteckt und der Arming-Schalter von Hand eingeschaltet ist.

```
SAFE --PAD_READY--> PAD_READY --ARM (MAC ok, Vorbedingungen ok)--> ARMED (9)
ARMED --LAUNCH (MAC ok)--> COUNTDOWN (10) --5 s--> IGNITION (11) --Schub--> BOOST
IGNITION --kein Schub nach 2 s oder ABORT--> MISFIRE (12), bleibt bis SAFE; Spätzünder -> BOOST
ARMED/COUNTDOWN --ABORT | SAFE | Heartbeat > 1 s | Vorbedingung weg | 30 s ohne LAUNCH--> SAFE
```

- **Authentisierung:** ARM und LAUNCH tragen einen MAC (erste 8 Byte von HMAC-SHA256 über Typ, seq,
  nonce, Raketen-ID) mit dem 16-Byte-Schlüssel aus `src/Secrets.h` (Vorlage `Secrets.example.h`, erzeugen
  mit `python tools/ground/launch.py --new-key`). Die nonce kommt aus dem TRNG des Teensy, steht im ACK auf
  PING (in PAD_READY) bzw. auf ARM und gilt genau einmal. Ohne `Secrets.h` baut die Firmware mit
  `LAUNCH_ENABLED = false` und verweigert ARM. Über USB-Serial gibt es kein ARM und kein LAUNCH.
- **Vorbedingungen** (Bitmaske im ACK, `tlm::Precond`): VBAT_ARMED, Durchgang Pyro 1, 1S ≥ 3,5 V und
  2S ≥ 7,0 V, 2 s ruhig (< 5 °/s) und Kippung ≤ 25°, Sensoren/kalibriert/**Logging läuft** (`LOG_DATA`
  und SD-Karte), Servo-Selbsttest, Schlüssel. Sie gelten auch laufend in ARMED und COUNTDOWN.
- **Servo-Selbsttest:** beim Eintritt in PAD_READY fahren beide TVC-Servos ±8° und zurück (1,5 s).
  Bestanden, wenn der Ablauf durch ist; `SERVO_TEST_MIN_A` > 0 verlangt zusätzlich einen Mindest-Spitzenstrom
  am INA239 (vorerst 0, Wert am Tisch messen).
- **Startpuls:** endet beim ersten von Schub erkannt (|a| > 2 g), Durchgang weg, 300 ms
  (`LAUNCH_PULSE_MAX_MS`, schont F1 und VSERVO), Zustand verlassen, Arming-Spannung weg. Einmal je Ablauf.
- **Durchgang im Puls (Messlücke):** Bei leitendem Low-Side-FET liegt der Drain auf 0 V, die normale
  Messung sähe immer „kein Durchgang“. Deshalb schaltet die Firmware den FET alle 10 ms für 250 µs ab und
  liest den Drain. Der Teiler hat 100 nF (τ ≈ 2,5 ms): mit heilem Anzünder steigt der Messwert in 250 µs
  auf etwa 10 % von VBAT_ARMED, offen bleibt er bei 0 (`gapContinuity`, `PYRO_GAP_RATIO`).
- **Messung:** VBAT_ARMED wird während des Pulses mit 1 kHz gelesen (auch zwischen den Takten), wegen der
  100 nF ist der Einbruch mit etwa 64 Hz geglättet. Danach geht einmal der `IGN`-Rahmen raus.
- **Nach dem Start** bleibt Pyro 1 für die Bergung gesperrt (abgebrannter Anzünder, evtl. Kurzschluss).
- **Anzeige:** ARMED Summer im Sekundentakt, LED rot blinkend; COUNTDOWN Summer schnell, letzte Sekunde
  Dauerton; MISFIRE Summer im Dreiertakt bis SAFE.
- **Log:** ARMED und COUNTDOWN zählen wie PAD_READY zum Vorlauf (Ringpuffer im PSRAM im Überschreibmodus,
  250 Hz, höchstens `LOG_PREROLL_S`); ab IGNITION wird nichts mehr überschrieben. Im Log trägt `pyro` dazu
  Bit 11 Startpuls an, Bit 12 Durchgang in der Messlücke, Bit 13 Schub; `arm_V` ist im Puls die kleinste
  VBAT_ARMED des Takts.
- **Neustart:** ein Watchdog-Neustart in IGNITION führt nach MISFIRE (Spätzünder bleibt erkannt), in
  ARMED/COUNTDOWN frisch nach SAFE.
- **Funkmodul:** die Firmware (rev B) prüft beim Start die E22-Register und schreibt sie bei Abweichung
  (`E22_*` in `Config.h`: Kanal 0x17, 9,6 kbit/s, 10 dBm).

**Neustart im Flug:** der Watchdog (250 ms) startet einen hängenden Teensy neu. Der
Flugzustand liegt jeden Takt im Zustandsspeicher (DMAMEM, Magic + CRC). Meldet `SRC_SRSR`
einen Watchdog-Reset und ist der Block gültig und in einer Flugphase, nimmt die Firmware
Zustand, Zeiten, Nullpunkte, Lage und Kalman-Zustand wieder auf (Flag `RESTORED` in der
Telemetrie, Reset-Ursache im Log); sonst beginnt sie in SAFE.

## Telemetrie (Serial8, HC-12 heute, E22 auf rev B)

Protokoll in `src/Telemetry.h`, das ist die Definition für die Bodenstation: Rahmen
`A5 5A | Typ | Länge | Nutzlast | CRC-16/CCITT` (CRC über Typ, Länge, Nutzlast; `Crc16.h`,
Prüfwert `"123456789"` → `0x29B1`), alle Werte little-endian.

| Typ | Richtung | Takt | Nutzlast |
|---|---|---|---|
| `TLM 0x01` | Rakete → Boden | 10 Hz | 16 Byte: Zustand, Flags (ARM, Durchgang 1/2, Log, kalibriert, Sensoren ok, Pyro gezündet oder Fallschirm-Servo offen, wiederaufgenommen), Zeit seit Start in 0,1 s, Höhe in 0,1 m, vz in cm/s, Kippwinkel x/y in 0,5°, Roll in 2°, Kardan Yaw/Pitch in 0,1°, 1S in 0,02 V, 2S in 0,05 V, Folgenummer |
| `EVT 0x02` | Rakete → Boden | bei Übergang | Zeit (ms), von, nach, Grund |
| `ACK 0x10` | Rakete → Boden | auf Kommando | Kommandotyp, Folgenummer, Ergebnis (0 ok, 1 abgelehnt, 2 unbekannt, 3 MAC falsch), Zustand; auf PING, ARM und LAUNCH zusätzlich nonce (4), Vorbedingungen (1), Countdown in ms (2) |
| `IGN 0x04` | Rakete → Boden | einmal nach IGNITION | 17 Byte: Puls an, Durchgang weg, Schub, Puls aus (ms nach Countdown-Ende, 0xFFFF = nicht eingetreten), VBAT_ARMED vorher und min, 1S min (mV), Zahl der schnellen Messungen, Grund des Pulsendes |
| `CMD_PING 0x20`, `CMD_CALIBRATE 0x21`, `CMD_PAD_READY 0x22`, `CMD_ABORT 0x23`, `CMD_SAFE 0x24` | Boden → Rakete | | 1 Byte Folgenummer |
| `CMD_ARM 0x25`, `CMD_LAUNCH 0x26` | Boden → Rakete | | Folgenummer, MAC (8 Byte) |
| `CMD_HEARTBEAT 0x27` | Boden → Rakete | ≥ 2 Hz in ARMED/COUNTDOWN | Folgenummer; kein ACK |

Feste Bytefolgen für Firmware und Laptop: `test/data/radio_vectors.csv`.

22 Byte je TLM-Rahmen ergeben 2200 bit/s; die Luftrate ist seit dem 22.10. 9,6 kbit/s (PROJECT.md Befund 18).
Abweichung vom Vorschlag in `docs/Schnittstellen_Bodensystem_2026-10-22.md`: statt der
Quaternion gehen die Kippwinkel und der Rollwinkel über Funk (3 statt 8 Byte); GPS kommt als
eigener Rahmen, sobald es ein Modul gibt.

## Koordinaten und Vorzeichen

- Körpersystem: x und y quer, z entlang der Rollachse (+z zur Spitze). Die IMU-Chipachsen
  werden über `IMU_AXIS_MAP/SIGN` in `Config.h` darauf abgebildet (rev B: nach der
  Platzierung eintragen).
- Die Lage ist eine Quaternion Körper → Navigation (z nach oben), rein aus dem Gyro, auf dem
  Pad aus der Schwerkraft initialisiert. Der Regelfehler kommt aus dem Oben-Vektor im
  Körpersystem `u = R(q)ᵀ ẑ`: Kippwinkel um x (Yaw-Servo) = atan2(u_y, u_z), um y
  (Pitch-Servo) = atan2(−u_x, u_z). Für kleine Winkel ist das die alte Integration
  `rot_deg += ω·dt`, aber ohne den Fehler bei Rollen (Befund 3).
- Servo-Grad = TVC-Grad · `SERVO_*_GAIN` + `SERVO_*_OFFSET`, danach auf das mechanische
  Fenster des Kardans geklemmt (`SERVO_*_MIN/MAX_DEG`). Die Servos bekommen den Puls als
  16-Bit-PWM mit `SERVO_FRAME_HZ` (50 Hz SG90, 250 Hz W5652H auf rev B), ohne Rundung auf
  ganze Grad.

## Schalter in `Config.h`

| Schalter | Wirkung |
|---|---|
| `CHUTE_SERVO_RELEASE`, `CHUTE_SERVO_NEEDS_ARM`, `CHUTE_SERVO_OPEN/CLOSED_DEG` | Fallschirm-Servo in APOGEE öffnen (CO₂-Kapsel); mit `NEEDS_ARM` nur bei scharfem ARM-Schalter (Standard aus: die Bergung soll nicht an einer Spannungsmessung hängen). Winkel sind Platzhalter bis zum gebauten CO₂-Modul. |
| `LOG_PREROLL_S` | Vorlauf des Logs an der Rampe in Sekunden (10); der Rest des Ringpuffers bleibt frei für den Flug |
| `RECOVERY_MODE` | `CHUTE` (Ausstoßladung in APOGEE, Kanal 2 Reserve) oder `LANDING_BURN` (Kanal 2 = Anzünder des zweiten Motors, `LANDING_*`-Parameter) |
| `THROTTLE_ENABLED`, `THROTTLE_F_MIN`, `THROTTLE_*` | Schubdrossel im Landebrennen (dritter Servokanal, Kennlinie aus E05) |
| `PY_CONTROL_ACTIVE`, `ROLL_CONTROL_ACTIVE` | Regler freigeben. Ohne Freigabe bleiben die Servos auf Mitte und der Motor aus. |
| `LOG_DATA`, `LOG_DIV_GROUND/FLIGHT/DESCENT`, `LOG_STOP_AFTER_FRAMES` | Log an; Rate je Abschnitt (25 Hz am Boden, 250 Hz von PAD_READY bis APOGEE, 50 Hz ab DESCENT); nach N Sätzen stoppen und als CSV exportieren (0 = nie, sonst USB `x`). |
| `GYRO_NOTCH_HZ`, `GYRO_NOTCH_Q` | Kerbfilter auf der Drehrate, 0 = aus; einschalten, wenn das Log eine Vibrationslinie zeigt |
| `MAHONY_*` | Stützung der Lage am Boden (Gewinne, Ruhe-Schwellen, Magnetometer ja/nein) |
| `KALMAN_*` | Barometer-Rauschen (0,5 m), Prozessrauschen, Ausreißertor |
| `LAUNCH_*`, `ARM_TIMEOUT_S`, `HEARTBEAT_TIMEOUT_MS`, `SERVO_TEST_*`, `ROCKET_ID` | Motorstart an Bord (Kanal, Zeiten, Schwellen der Vorbedingungen, Messlücke, Servo-Selbsttest) |
| `E22_*` | Register des Funkmoduls; gleich an der Funkbrücke (`tools/ground/bridge_pico`, `launch.py --config`) |
| `WDT_ENABLED`, `WDT_TIMEOUT_MS` | Watchdog |
| `PLOT_KALMAN`, `PLOT_ROLL`, `PLOT_PY`, `PLOT_ELECTRICS`, `PLOT_STATE` | Teleplot-Zeilen (`>Name:Wert`) auf USB-Serial |
| `LOOP_WARNING`, `VERBOSE` | Overrun-Meldungen, Kalibrierausgaben |
| `SILENT`, `DARK` | Summer bzw. LEDs stumm |
| `BOARD_REVB` (Build-Flag der Umgebung `teensy41_revb`) | Pins, Sensor-Rückende, Servo-Pulsrate und LED-Kette des Mainboards rev B |

## Log-Format

Ein Datensatz je geloggtem Loop, 136 Byte, little-endian (Format 2 seit 05.11.2026; Format 1 mit
88 Byte und 40 Kanälen gilt für ältere Dateien):

```
uint32  ts_us     micros() beim Ablegen im Ringpuffer
uint16  format    2
uint16  nch       belegte Kanäle (56)
int16   v[64]     skalierte Kanäle, Namen und Faktoren in LOG_CH (SDLogger.cpp)
```

Kanäle (Wert = int16 / Faktor): Kalman-Höhe, -vz, Baro-Höhe, Kalman-Innovation (×100); Druck relativ
zum Boden in Pa (×1); Baro- und IMU-Temperatur (×100); spezifische Kraft im Körpersystem x/y/z,
a_nav x/y/z, \|a\| (×100); Drehrate für Lage und Regler x/y/z (×100) und vor dem Notch (×10, bis
±3270 °/s); Magnetfeld x/y/z in gauss (×5000); Quaternion w/x/y/z (×10000); Kippwinkel x/y, Roll
(×100); gelernter Gyro-Nullpunkt x/y/z (×1000); Servo Yaw/Pitch und Kardan Yaw/Pitch in Grad (×100);
Roll-PWM, Roll-Richtung, Drossel (×1000); 1S, 2S, ARM in V (×100), Strom in A (×1000); Zustand, Flags,
Pyro-Bits (Bit 10: Fallschirm-Servo offen), Reset-Ursache, Flugzeit in 0,1 s, Sensor-Bits (1 IMU neu, 2 Baro neu, 4 Mag neu, 8 Mag
kalibriert, 16 Kalman-Update, 32 Stützung aktiv, 64 mit Magnetometer); gemittelte IMU-Sätze, Dauer
des vorigen Loops in µs, dt in µs, verworfene Sätze, Pufferfüllung in %, FIFO-Überläufe.

Die Datei wird als `LOGxxxxx.TMP` mit 64 MB Vorallokation geschrieben und beim Stop auf die
genutzte Länge gekürzt und in `.BIN` umbenannt. Liegengebliebene `.TMP` (Stromausfall)
repariert `SDLogger_setup()` beim nächsten Start. `SDLogger_exportLatestCSVx(true)` (USB `x`)
schreibt die jüngste `.BIN` als `.CSV` mit Spaltennamen und physikalischen Einheiten daneben.

**Wann auf die Karte geschrieben wird:** SD-Karten brauchen gelegentlich 10–100 ms für einen
Schreibzugriff. Deshalb landet jeder Datensatz zuerst im Ringpuffer (PSRAM, Kopie < 1 µs). Von
PAD_READY bis APOGEE fasst der Loop die Karte nie an; am Pad behält der Puffer nur die
letzten `LOG_PREROLL_S` = 10 s als Vorlauf (ohne PSRAM etwa 2 s) und überschreibt ältere Sätze, ab dem
Start verwirft er höchstens neue, falls er je voll würde (die übrigen ~5,7 MB reichen bei 250 Hz für
knapp 3 min). Bis 14.11.2026 lief der Puffer an der Rampe ohne Grenze voll und verwarf danach den Flug. In SAFE und ab DESCENT schreibt `SDLogger_service()` den Rückstand in der freien
Zeit bis zur nächsten Loop-Deadline, in Häppchen von ~2 KB, und speichert alle 0,5 s endgültig.
Bei LANDED wird geschlossen, sobald der Puffer leer ist. Fällt beim Aufprall der Strom weg, fehlen
höchstens die letzten Zehntelsekunden. `?` auf USB zeigt Pufferstand, Verluste und die längsten
Schreibzeiten.

**Flugschreiber im Flash** (`FlashLog.h`): Dieselben Datensätze gehen ab PAD_READY zusätzlich in den
W25Q128 unter dem Teensy (am Pad 25 Hz, BOOST bis APOGEE 250 Hz, ab DESCENT 50 Hz; 16 MB reichen bei
250 Hz für ~8 min). Der Loop gibt höchstens einen Seiten-Programmierbefehl je Takt ab und wartet nie auf
den Chip; beim Aufprall fehlt höchstens die angefangene Seite, und die Daten überleben auch eine
herausgeflogene SD-Karte. Beim nächsten Einschalten kopiert die Firmware einen noch nicht kopierten Flug
als `LOGxxxxx.BIN` auf die Karte (Bruchstücke nach einem Neustart im Flug werden dabei übersprungen) und
löscht den benutzten Bereich im Hintergrund, nur am Boden; danach ist der ganze Chip frei. Endete die
letzte Sitzung ohne Abschluss (Strom weg in PAD_READY oder im Flug), wird der ganze Chip gelöscht, das
dauert typisch unter einer Minute. Ohne SD-Karte bleibt der alte Flug stehen und
der Flugschreiber bleibt aus, bis `f` auf USB ihn kopiert (nur in SAFE oder LANDED). `?` zeigt den Stand. Achtung: `LittleFS_QSPIFlash`
nicht auf diesem Teensy starten, sein `begin()` formatiert den Flash.

## Test-Sketches (`examples/`)

Jeder Ordner enthält ein eigenes `main.cpp` und ist eine PlatformIO-Umgebung
(`build_src_filter` in `platformio.ini`). `src/` liegt im Include-Pfad, die Sketches
nutzen also dieselben Pins aus `Config.h`.

| Umgebung | Zweck |
|---|---|
| `radio_beacon` | Sendet 1×/s eine `BEACON,<seq>,<millis>`-Zeile über den HC-12 an Serial8. Gegenstück: Empfänger im Repo `kartonaut-ground`. |
| `i2c_scanner` | Listet alle I²C-Adressen auf Wire. Erwartet 0x40, 0x68/0x69 und 0x76. |
| `pyro_mosfet_test` | Warnblinken, dann ein 1-s-Puls auf `PIN_PYRO1` (23). Nur mit Lämpchen oder Widerstand als Last. |
| `servo_ident` | **Experiment E01** (`docs/experiments/E01_servo_ident.md`): fährt je TVC-Achse Treppe, Sprünge, Wechselsprünge und zwei Chirps auf den Servo und loggt mit 500 Hz Kommando, Drehrate und Beschleunigung einer ICM-20948 auf dem Motorrohr als CSV über USB. Befehle `?`, `Y`, `P`, `B`, `S`, `A`, `C`, `W`, `F`, `M`, `Z`, `V`, `N`. Aufnahme: `tools/capture_serial.py`, Auswertung: `simulation/scripts/ident_servo.py`. |
| `revb_bringup` | Inbetriebnahme des Mainboards rev B1: sichere Ausgänge, dann Mux (Akkus, ARM, Pyro-Durchgang), IMU (LSM6DSV16X oder ICM-42688-P nach WHO_AM_I), BMP390/BMP388 (×2), INA239, LoRa-Parameter, GPS, LIS3MDL, SHT40, ADXL375; je Baustein `[ OK ]`/`[FEHL]`, laut Bestückungsliste (`FitRevB.h`) fehlende Teile `[ -- ]` ohne Fehler; danach Messwerte im Sekundentakt. Nutzt `lib/mainboard_revb/`, nicht `Config.h`. |
| `revb_test` | Testkonsole und Kalibrierung rev B1: Befehlsmenü über USB-Serial, je Funktion ein Befehl mit `TEST <name> OK/FEHL/SKIP/NICHT_ERKANNT` (`NICHT_ERKANNT` = laut Bestückungsliste nicht bestückt, umschaltbar mit `fit <teil> on/off`), geführte Kalibrierung mit `CAL`-Zeilen, Ablage im EEPROM-Emulat. Ablauf in `Tischtest_revB1.md`, PC-Seite `tools/bench_test.py` (Kommandozeile) und die Oberfläche `tools/werkbank.py`. `stream [hz]` gibt Live-Messwerte als `D`-Zeilen aus (`Stream.h`), `cal set <name> <werte>` setzt einen Kalibrierwert vom PC aus. `tvc ...` fährt Versuch E02 (Servo → Kardan, `docs/experiments/E02_TVC_Charakterisierung_revB1.md`, Aufnahme `tools/capture_tvc.py`). |

Die früheren Monolith-Sketches und kopierten Bibliotheksbeispiele (`sketches/` bis Commit
`3b152c9`) sind entfernt; sie stehen in der Git-Historie.

## Mainboard rev B1 (von JLCPCB bestückt, Stand 05.11.2026)

`lib/mainboard_revb/` enthält Pinbelegung und Treiber für die Platine (Stand `circuit.py` auf
`claude/rev-b1`, seit dem Merge auf `main`). Die Flug-Firmware nutzt sie in der Umgebung `teensy41_revb`
(`src/Sensors_revb.cpp`); PlatformIO baut die Bibliothek nur in Umgebungen, die sie benutzen
(`revb_bringup`, `revb_test`, `teensy41_revb`).

| Datei | Aufgabe |
|---|---|
| `BoardRevB.h` | Teensy-Pins, Chip-Selects (74HC138, `revb::Cs`), Analogkanäle (74HC4051, `revb::Mux`), I²C-Adressen, Teiler und Shunt |
| `BusRevB.*` | SPI1 auf 26/27/39, Chip-Select über den Decoder, Analogmessung über die Mux |
| `Imu.h` | Schmale IMU-Schnittstelle (`begin`, `whoAmI`, `dataReady`, `read`, `selfTest`) |
| `LSM6DSV16X.*` | IMU von rev B1 (U4, WHO_AM_I 0x70) über SPI Modus 3: ±2000 °/s, ±16 g, 960 Hz High-Performance, BDU, INT1 Gyro-Daten bereit, Temperatur, Selbsttest nach AN5763 mit festen Grenzen (kein Werkswert). Auf der Platine zu bestätigen: Kommentare `PRUEFEN` |
| `ICM42688.*` | IMU älterer Platinen über SPI, ±2000 °/s, ±16 g, 1 kHz, INT1 Daten bereit, Werksselbsttest |
| `ImuAuto.h` | wählt beim Start nach WHO_AM_I zwischen LSM6DSV16X und ICM-42688-P; die Programme halten nur `ImuDriver&` |
| `FitRevB.h` | Bestückungsliste: Standard INA239, LoRa, GPS, Baro 2, ADXL375 aus. Ändern mit `-DREVB_FIT_INA239=1` usw. oder in `revb_test` mit `fit`. Ruhezustand der LoRa-Pins ohne Modul (`loraPinsIdle`) |
| `BMP390.*` | Barometer über SPI, Bosch-Kompensation, erkennt auch den BMP388 |
| `INA239.*` | Strom und Spannung im 2S-Pfad über SPI |
| `I2cRevB.h`, `LIS3MDL.*`, `SHT40.*`, `ADXL375.*` | I²C an Wire (18/19): Magnetometer 0x1E mit Selbsttest, Feuchte/Temperatur 0x44, ±200 g 0x53 (DNP, nur erkennen) |

`lib/calstore/` hält die Kalibrierwerte: `CalData.h` (Block mit Version und CRC-32, reines C++),
`CalStore.*` (EEPROM-Emulat des Teensy), `EllipsoidFit.h` (Hard-/Soft-Iron), `AxisFit.h`
(Achszuordnung aus einer Drehung). `src/main.cpp` lädt den Block beim Start und warnt bei
falscher CRC. Tests ohne Hardware: `test/host/` (g++), `tools/test_bench_test.py` und `tools/test_bench_gui.py` (pytest).

Decoder und Mux teilen sich die Select-Leitungen. Deshalb: kein SPI aus einer ISR, und keine
Analogmessung zwischen `select()` und `deselect()` (Details in `BusRevB.h`). Die IMU-Werte kommen
in Chip-Achsen; die Drehung ins Körpersystem wird eingetragen, wenn die Platzierung feststeht.

Solange sich die Platine ändert, vor dem Flashen die Pins gegen die Schaltung prüfen:

```bash
python firmware/tools/check_board_pins.py            # circuit.py auf diesem Branch (main hat den Decoder)
python firmware/tools/check_board_pins.py <anderer/pfad/circuit.py>
```

Tischtest am PC (Versorgung, Flashen, Befehle, Bericht): `python tools/bench_test.py`, Ablauf und
Befehle in `Tischtest_revB1.md`, Versuchsanleitungen je Messung in `Versuche_revB1.md`.

## Werkzeuge (`tools/`)

| Skript | Zweck |
|---|---|
| `check_board_pins.py` | vergleicht `BoardRevB.h` mit `kicad/circuit.py` |
| `bench_test.py` | treibt die Testkonsole `revb_test`, wertet `TEST`/`CAL` aus, schreibt Markdown + JSON |
| `werkbank.py`, `bench_gui/` | **Werkbank**: Oberfläche im Browser für `revb_test` (Live-Verläufe, Prüfungen, geführte Kalibrierung mit Fits am PC, Aktoren, Konsole); `--sim` läuft ohne Hardware. Beschreibung: [`tools/bench_gui/README.md`](tools/bench_gui/README.md) |
| `capture_tvc.py` | Aufnahme für Versuch E02 (`tvc ...` in `revb_test`) |
| `capture_serial.py` | schickt dem Sketch `servo_ident` die Befehle und speichert die CSV (`pip install pyserial`) |

## Tests ohne Hardware (`test/test_native/`)

`pio test -e native` baut die reinen Module (`Attitude`, `FlightState`, `Pyro`, `Telemetry`,
`ControlLaw`, `StateMemory`, `LandingBurn`, `ThrottleLaw`, `Sha256`, `LaunchAuth`, `LaunchControl`) mit dem
System-Compiler und lässt 81 Tests laufen; ohne
PlatformIO tut `python tools/run_native_tests.py` dasselbe mit g++. Das Testgerüst ist
`minitest.h` (Ausgabe im Unity-Format, Runner `test/test_custom_runner.py`), damit keine
Bibliothek aus der Registry nötig ist.

| Datei | Prüft |
|---|---|
| `test_attitude.cpp` | Drehung um x/y gegen die Integration, Rollen verschiebt den Kippwinkel in die andere Servoachse, Init aus schiefer Beschleunigung, Normierung |
| `test_flightstate.cpp` | volle Zustandsfolge auf einem synthetischen Flug und auf dem Flug aus `tvcsim` (`test/data/flight_profile_tvcsim.csv`), kein Start ohne PAD_READY, kurzer Stoß, Zeitrückfälle, Abbruch auf dem Pad und im Flug, Wiederaufnahme |
| `test_pyro.cpp` | alle vier Bedingungen einzeln, volle Pulslänge auch wenn die Durchgangsmessung während der Zündung „offen“ liest (rev B1), Versuche und Reservekanal, Entschärfen während des Pulses; Fallschirm-Servo: Bedingungen, bleibt offen, schließt in SAFE |
| `test_logring.cpp` | Reihenfolge, voll im Flug (neueste verwerfen) und an der Rampe (älteste überschreiben), Vorlaufgrenze lässt Platz für den Flug |
| `test_telemetry.cpp` | CRC-Prüfwert, Rahmen hin und zurück, Resynchronisation nach Müll und Bitfehler, Längen, Skalierung |
| `test_statememory.cpp` | Magic und CRC, Zufallsinhalt wird abgelehnt |
| `test_throttle.cpp` | Drosselkennlinie, Stopphöhen und Kommandofolge gegen Python-Vektoren, Zündung mit Reserve, Phasen des Reglers |
| `test_landing.cpp` | Aufsetzkosten gegen 60 Python-Werte, Minimum entlang des freien Falls, Zündbedingungen, Zustandsautomat auf dem simulierten Landeflug (`test/data/landing_profile_tvcsim.csv`), Rückfall auf den Fallschirm |
| `test_launch.cpp` | SHA-256 (FIPS) und HMAC (RFC 4231); MAC mit richtiger nonce angenommen, falsche nonce, Wiederholung, falscher Schlüssel/Typ/seq/Raketen-ID abgelehnt; jeder Übergang des Startablaufs, ARM-Zeit, Heartbeat-Verlust, Vorbedingung weg im Countdown, ABORT in ARMED/COUNTDOWN/IGNITION, kein Schub → MISFIRE bis SAFE, Spätzünder; Startpuls endet bei Schub, Durchgangsverlust und nach 300 ms; Messlücke; **Negativtest: Pyro 1 zündet in keinem Zustand außer IGNITION**; Vorbedingungen, Servo-Selbsttest, Signalmuster, IGN-Rahmen, Ringpuffer |
| `test_radio_vectors.cpp` | Rahmen gegen `test/data/radio_vectors.csv` (dieselben Bytes prüft `tools/ground/test_kartonaut_radio.py`), E22-Register |
| `test_controllaw.cpp` | Mitte, Vorzeichen, Fenster, Integrator-Grenze, Roll-Totband; **Software-in-the-Loop**: dieselben Eingänge wie `tvcsim.controller.FirmwareController` liefern dieselben Momente und Servo-Grad (`test/data/sil_controller_ki*.csv` aus `simulation/scripts/export_firmware_vectors.py`) |

## Bibliotheken

Werden von PlatformIO über `lib_deps` geholt: Adafruit BMP280, SparkFun ICM-20948,
INA219_WE, BasicLinearAlgebra, SdFat (Adafruit-Fork), FastLED, Servo (nur noch für den
Fallschirm-Servo; die TVC-Servos laufen über `analogWrite`).
