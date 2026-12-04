# Kartonaut

<img src="docs/brand/kartonaut_patch.svg" width="140" align="right" alt="Kartonaut-Missionspatch">

[![Lizenz: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Firmware: PlatformIO / Teensy 4.1](https://img.shields.io/badge/firmware-PlatformIO%20%C2%B7%20Teensy%204.1-orange.svg)](firmware/)
[![Simulation: Python 6DOF](https://img.shields.io/badge/simulation-Python%206DOF-3776AB.svg)](simulation/)
[![CI](https://github.com/Jan-Philipp-Munsch/kartonaut/actions/workflows/ci.yml/badge.svg)](https://github.com/Jan-Philipp-Munsch/kartonaut/actions/workflows/ci.yml)

**Eine Modellrakete aus Pappe, die ihren Motor selbst lenkt.** Der Rumpf ist ein Kartonrohr mit 75 mm
Durchmesser, der Motor sitzt in einer Kardanaufhängung mit zwei Servos, und ein selbst entworfener
Flugcomputer hält die Rakete während des Brennens aufrecht. Von der Platine bis zu den Reglerparametern
ist alles in diesem Repository entworfen, simuliert und dokumentiert.

*English version: [README.md](README.md) · Stand: 04.12.2026*

<table>
<tr>
<td width="50%"><img src="docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg" alt="Mainboard rev B1 am 30.11.2026, fertig gelötet bis auf den XT30; grün markiert, was seit dem 21.11. dazugekommen ist, rot, was fehlt"></td>
<td width="50%"><img src="hardware/mainboard/kicad/img/render_iso.png" alt="Mainboard rev B1, KiCad-Rendering mit Teensy und Modulen"><br><br>
<b>Der Flugcomputer rev B1 ist gelötet.</b> Links: die Platine am 30.11.2026. JLCPCB hat 106 Teile
maschinell bestückt, von den 42 Handlötteilen sind 41 drauf; grün ist, was seit dem 21.11. dazugekommen ist
(5-V-Wandler-Teile, Logik, Teensy-Sockel, 2S-Pfad, LEDs, Lader, Leistungsmessung, GPS-Buchse). Es fehlt
nur der XT30-Stecker für den 2S-Akku (rot). Jetzt folgt die
<a href="hardware/mainboard/INBETRIEBNAHME_revB1.md">Inbetriebnahme</a>. Oben: dieselbe Platine als Rendering aus dem KiCad-Projekt, das
vollständig aus einer Python-Beschreibung der Schaltung erzeugt wird. Danach kommt der Tischtest mit der
<a href="#werkbank-die-platine-am-pc">Werkbank</a>. <a href="docs/img/foto/2026-11-30_mainboard_revB1_loetstand.jpg">Foto ohne Markierungen</a></td>
</tr>
</table>

## Vom Breakout-Aufbau zur Platine

<img src="docs/img/foto/flugcomputer_breakout.jpg" width="230" align="left" alt="Früherer Flugcomputer: Teensy und Breakout-Boards auf einem gedruckten Ring-Stack mit Steckkabeln">

**Vorher:** Der erste Flugcomputer war ein Teensy 4.1 mit Breakout-Boards auf einem gedruckten
Ring-Stack, zusammengehalten von Gewindestangen und Steckkabeln. Damit wurden die Kernfunktionen am
Tisch erprobt: IMU und Gyro-Offsets, Barometer mit Kalman-Höhe, Strommessung, SD-Log mit CSV-Export,
Funktelemetrie zum Boden, Servoansteuerung und ein Pyrokanal, der einen Testausstoß gezündet hat.

**Jetzt:** Das Mainboard rev B1 trägt dieselben Funktionen auf einer Platine von 54 × 120 mm, mit
neueren Chips:

- **Keine losen Kabel.** Steckkabel waren das größte Ausfallrisiko im Flug; jetzt ist alles gelötet
  oder auf verriegelnden JST-Steckern.
- **IMU genau auf der Rollachse**, alle Flugsensoren auf einem schnellen SPI-Bus statt auf einem
  gemeinsamen I²C-Bus.
- **Sichere Versorgung:** mechanischer Hauptschalter mit FET-Lastschaltern, eine Polyfuse je Akku,
  Leistungsmessung mit Kelvin-Shunt, Laden in der Rakete.
- **LoRa statt HC-12** für mehr Reichweite, dazu Magnetometer, GPS-Buchse und microSD auf der Platine.
- **Platz für spätere Flüge:** vier Pyrokanäle, ein vierter Servo, Footprint für einen High-g-Sensor
  und ein Stapelstecker.
- **Leichter und kleiner:** Ein gedruckter Schlitten ersetzt den Ring-Stack, das hat die Rakete mit
  auf 704 g gebracht.

<br clear="left">

## Auf einen Blick

| | *Kartonaut 1* (Erstflug) |
|---|---|
| Rumpf | Kartonrohr Ø 75 mm in drei verschraubten Modulen, 731 mm lang, Innenteile aus dem 3D-Drucker |
| Masse | **704 g** Startmasse (Massenbudget, [`cad/mass_stand2b.md`](cad/mass_stand2b.md)), Schub-Gewicht 1,7 |
| Motor | TSP E12 (24 mm, 39 Ns, 3,5 s Brenndauer) im Zwei-Achsen-Kardan mit 2 × FrSky W5652H |
| Flugcomputer | Teensy 4.1 auf eigener 4-Lagen-Platine: IMU, Barometer, Magnetometer, Leistungsmessung, LoRa 433 MHz, SD, vier Pyrokanäle |
| Regelung | Lage als Quaternion aus dem Gyro, PID auf Nicken und Gieren, Verstärkungen per Bayes-Optimierung in einer 6DOF-Simulation |
| Bergung | ein Servo sticht im Gipfelpunkt die CO₂-Kartusche an, das Gas drückt die Spitze ab, Fallschirm 125 cm |
| Erwarteter Flug | etwa 74 m Gipfelhöhe, Neigung unter 2,5° während des Brennens (Simulation, ohne Luftwiderstand) |

## Projektstand

**Erledigt**

- **Kardan** mit beiden Servos gebaut; Rohr A und B des Rumpfs gebaut. Nachgerechnet am 04.12.: Er kippt
  symmetrisch **±5,25° bzw. ±8,25°** (Kollisionsprüfung der Druckdateien, nicht schlechter als der K-9 Gen 2),
  und sein Kardanpunkt liegt 41,5 mm über der Düse statt der bisher angenommenen 69,5 mm. Der Hebelarm zum
  Schwerpunkt ist damit **218 statt 190 mm** ([Notiz](docs/Kardan_Anschlaege_2026-12-04.md)). Der Kardan bleibt.
- **Mainboard rev B1** als Code entworfen (Python → KiCad, vier Lagen, DRC fehlerfrei), begutachtet,
  am 26.10. bei JLCPCB bestellt und **am 5.11.2026 geliefert**. Bis auf den XT30 fertig gelötet: Stand 30.11. sind
  41 von 42 Handlötteilen drauf ([Foto](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg),
  Liste in [docs/BUILD.md](docs/BUILD.md) §3a).
- **6DOF-Simulation** in Python: Schubkurve, gemessene Servodynamik, Sensorrauschen, Monte Carlo; sie
  hat die Rakete von 981 g auf 704 g gebracht und Verstärkungen gefunden, bei denen der Kardan nicht am
  Anschlag hängt.
- **Flug-Firmware** (Zustandsautomat, Lage, Kalman-Höhe, Pyro, Telemetrie, Watchdog) mit 250 Hz, Log im
  PSRAM und Flugschreiber im Flash, per Software-in-the-Loop gegen die Simulation getestet. Seit der
  Code-Durchsicht vom 14.11. öffnet der Fallschirm-Servo im Gipfelpunkt (bisher blieb er zu), der
  Pyro-Puls läuft die volle Länge, und das Log behält an der Rampe nur 10 s Vorlauf
  ([PROJECT.md](PROJECT.md) §5, Befunde 24–28); an der Platine ist das noch nicht geprüft.
- **Testkonsole** `revb_test` für die Platine, dazu die **[Werkbank](#werkbank-die-platine-am-pc)**:
  eine Oberfläche im Browser mit Live-Verläufen, Prüfungen und geführter Kalibrierung. Seit 4.12.2026
  an der echten Platine: Gyro, Beschleunigung (sechs Lagen), Barometer und die Servos 1 und 2 sind
  kalibriert und im EEPROM gespeichert (Werte in [docs/BUILD.md](docs/BUILD.md) §3a).
- **Löt- und Messanleitung** für rev B1 ([PDF](hardware/mainboard/LOETANLEITUNG_revB1.pdf)) und
  Bauanleitung der [LoRa-Antenne](docs/Bauanleitung_LoRa_Antenne.md).
- **[Inbetriebnahme-Anleitung](hardware/mainboard/INBETRIEBNAHME_revB1.md)** für die fertig gelötete
  Platine: Einschaltreihenfolge, Einspeisepunkte, Hauptschalter, Werkbank. Die Testfirmware kennt INA239
  und LoRa als bestückt. Dazu eine Zeichnung des Schalterbretts, neue Proberinge für den Zapfen und eine
  [Explosionszeichnung](docs/img/bauanleitung/explosion.png) der Rakete ([PR #14](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/14)).
- **Bauanleitung** mit Zeichnungen und 1:1-Bohrschablonen; Startrampe, TVC-Prüfstand und die
  Funkbrücke der Bodenstation in parametrischem CAD.
- CI auf GitHub Actions für Firmware (58 native Tests), Simulation, Werkbank und Pin-Abgleich mit der
  Platine.

**Wartet auf Review und Merge**

- [PR #19](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/19): Kardan nachgerechnet, Kardanpunkt 41,5 mm,
  Hebelarm 218 mm, Anschläge gegen K-9 Gen 2 mit Bildern (dieser Stand).
- [PR #17](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/17): **Servos am Kardan trimmen mit Stromwächter.**
  In der Werkbank fährst du Yaw und Pitch in Schritten von 1 bis 50 µs. Der INA239 hält den Servo an und
  fährt 30 µs zurück, sobald er gegen einen Anschlag drückt. Das getrimmte Fenster gilt danach für alle
  Servobefehle. Yaw und Pitch bekommen nirgends einen Puls außerhalb 1000–2000 µs, die Pulsrate ist auf
  333 Hz begrenzt (FrSky W5652H). Der Kardan-Versuch [E02](docs/experiments/E02_TVC_Charakterisierung_revB1.md)
  ist darauf angepasst (Akku statt Labornetzteil, zuerst trimmen) und nimmt als IMU am Motorrohr jetzt
  auch einen MPU-6050. Dazu: die Werkbank kommt nach einem abgerissenen USB-Kabel wieder in Gang; vorher
  lief auf dem Teensy der alte Datenstrom weiter, und Klicks wie „Sechs Lagen starten“ blieben liegen.
  Yaw an der Platine getrimmt (1359–1740 µs), Pitch muss neu getrimmt werden (Mitte gleich min).
  Der Magnetometer-Fit (Werkbank und `cal mag`) scheiterte, sobald der Hard-Iron-Versatz größer als das
  Erdfeld war („kein Ellipsoid“ trotz 100 % Abdeckung); behoben, siehe
  [Bild](docs/img/werkbank_mag_fit_versatz.jpg).
  Wo die Platine in eine bestimmte Lage muss (`cal acc`, `cal axes`, `cal mag`), zeigt die Werkbank
  jetzt eine Skizze der Platine in dieser Lage, und die Texte nennen Kanten, die man erkennt (Funkmodul,
  Summer, Spitze mit dem Teensy-USB). Der alte Text legte den Teensy-USB auf eine lange Kante; er sitzt
  aber an der kurzen. Siehe [die sechs Lagen](docs/img/werkbank_lagen_cal_acc.jpg).
- [PR #8](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/8): Motorzündung an Bord über Pyro 1,
  ausgelöst durch einen gesicherten Funkbefehl vom Laptop.

**Als Nächstes**

1. Platine in Betrieb nehmen, nach der
   [Inbetriebnahme-Anleitung](hardware/mainboard/INBETRIEBNAHME_revB1.md): Flussmittel abwaschen, Schienen
   ohne Spannung gegen GND messen, 1S mit Strombegrenzung ohne Teensy, dann Teensy mit `revb_test` und der
   Werkbank; XT30 (J1) einlöten und den 2S-Zweig, Servos, Pyro (Lämpchen) prüfen, danach kalibrieren. Die
   Servofenster von Yaw und Pitch am Kardan trimmen (Werkbank → Kalibrierung → Servos), bevor irgendetwas
   anderes die Servos weit bewegt; die Werte in `Config.h` sind noch SG90-Zahlen. Kabel:
   keine Crimpzange da, also fertige JST-PH- und XH-Kabelsätze (oder eine Zange), ein JST-GH-Kabel fürs GPS und
   zwei U.FL-Pigtails für die [LoRa-Antenne](docs/Bauanleitung_LoRa_Antenne.md).
2. Proberinge Ø 72,4 / 72,6 / 72,8 drucken (die ersten drei waren zu klein, `cad/proberinge.py`), passendes
   Maß ins CAD, dann die vier Druckteile (Schlitten mit Spant, untere Scheibe, Schalterbrett, Schraubring)
   drucken und wiegen, Rakete nach der [Explosionszeichnung](docs/img/bauanleitung/explosion.png)
   zusammenbauen, Schwerpunkt austarieren.
3. Firmware: die Korrekturen aus der Code-Durchsicht vom 14.11. (CO₂-Auslösung, Pyro-Puls, Flug-Log,
   Pins, Zustandsspeicher; [PROJECT.md](PROJECT.md) §5, Befunde 24–28) an der Platine prüfen und die
   kleineren Punkte aus Befund 29 abarbeiten.
4. Bodentests: Übersetzung Servo–Kardan, CO₂-Ausstoß, TVC-Prüfstand mit Propellermotor, Funkreichweite.
   Am Kardan dabei die Höhe der Lagerbolzen über der Unterkante von Rohr A messen (erwartet 41–42 mm) und die
   Anschläge von Hand prüfen (Modell: ±5,25° / ±8,25°); wenn mehr Winkel gebraucht wird, die eine Engstelle
   am Außenrahmen freischneiden.
5. ***Kartonaut 1*: geregelter Aufstieg mit einem Motor, Bergung am Fallschirm.**

Details und Änderungsprotokoll in [PROJECT.md](PROJECT.md), Baulog in [docs/BUILD.md](docs/BUILD.md).

## Bilder

<table>
<tr>
<td align="center" colspan="3"><img src="docs/img/bauanleitung/explosion.png" width="100%" alt="Explosionszeichnung Kartonaut 1"><br><sub>Explosionszeichnung: unten die Rohre, darüber die Einbauten (Schlitten mit Platine und Akkus, Schalterbrett, CO₂-Ausstoß, Fallschirm)</sub></td>
</tr>
<tr>
<td align="center" width="33%"><img src="docs/img/cad/rocket_erstflug_section.png" height="320" alt="Schnitt durch Kartonaut 1"><br><sub>Schnitt durch <i>Kartonaut 1</i>: Kardan, Avionik, CO₂ und Fallschirm</sub></td>
<td align="center" width="33%"><img src="docs/img/bauanleitung/kardan_servos_seite.png" height="320" alt="Kardan mit zwei Servos"><br><sub>Schubstangen-Kardan mit zwei Servos, gebaut</sub></td>
<td align="center" width="33%"><img src="docs/img/bauanleitung/modular_avionik_rumpf.png" height="320" alt="Avionikschlitten in Rohr B"><br><sub>Avionikmodul: Platine auf gedrucktem Schlitten</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/img/cad/testrig.png" height="300" alt="TVC-Prüfstand"><br><sub>TVC-Prüfstand: ein Propeller ersetzt den Motor</sub></td>
<td align="center"><img src="docs/img/cad/landingpad.png" height="300" alt="Startrampe"><br><sub>Startrampe auf drei verstellbaren Beinen</sub></td>
<td align="center"><img src="docs/img/cad/groundbridge.png" height="300" alt="Funkbrücke der Bodenstation"><br><sub>Funkbrücke mit Halbwellen-Dipol</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/sim/compare_gains_preload.png" width="95%" alt="Reglervergleich in der Simulation"><br><sub>Simulation: alte Verstärkungen (Kardan am Anschlag) gegen die abgestimmten</sub></td>
<td align="center"><img src="docs/img/bauanleitung/Z1_uebersicht.png" width="95%" alt="Übersichtszeichnung"><br><sub>Übersichtszeichnung aus der Bauanleitung</sub></td>
</tr>
<tr>
<td align="center" colspan="3"><img src="docs/img/cad/kardan_anschlaege.png" width="100%" alt="Anschläge des gebauten Kardans und des K-9 Gen 2"><br><sub>Wo die Kardane anschlagen: oben der gebaute (±5,25° / ±8,25°), unten K-9 Gen 2 zum Vergleich (±6,25° / ±4,0°); rot die erste Berührung</sub></td>
</tr>
</table>

## Werkbank: die Platine am PC

<img src="docs/img/werkbank_live.jpg" width="800" alt="Live-Ansicht der Werkbank mit Verläufen, Lage und Messwerten">

Die Werkbank verbindet den PC über den USB-Anschluss des Teensy mit dem Flugcomputer. Ein
Python-Programm liest die serielle Schnittstelle der Testkonsole `revb_test` und schickt Befehle und
Kalibrierwerte zurück; bedient wird im Browser auf dem eigenen Rechner, ohne Netz.

| Reiter | Was er kann |
|---|---|
| **Live** | Beschleunigung, Drehrate, Magnetfeld und Höhe als Verlauf, Lage in 3D, Akkus, ARM, Pyro-Durchgang; roh oder kalibriert, Aufzeichnung als CSV |
| **Prüfungen** | ein Knopf je Prüfung der Testkonsole, Ergebnistabelle, Bericht als Markdown und JSON |
| **Kalibrierung** | geführt je Sensor: Beschleunigung aus sechs oder beliebig vielen Ruhelagen, Magnetometer per Ellipsoid-Fit mit Bild der Abdeckung, Achszuordnung, Gyro, Spannungs- und Strommessung, Servos |
| **Aktoren** | Servos (Trimmen mit Stromwächter), Rollmotor, Pyrokanäle; gezündet wird nur mit ARM, Durchgang und von Hand getipptem `JA` |
| **Konsole** | alle Zeilen der Testkonsole und eine Befehlszeile |

```bash
pip install pyserial numpy
```

```bash
python firmware/tools/werkbank.py --sim    # ohne Hardware: simulierte Platine mit bekannten Sensorfehlern
```

```bash
python firmware/tools/werkbank.py          # sucht den Teensy mit der Testkonsole revb_test
```

<img src="docs/img/werkbank_servo_trimmen.jpg" width="560" alt="Servo trimmen in der Werkbank: der Stromwächter hat am simulierten Anschlag angehalten und ist 30 µs zurückgefahren">

*Servo trimmen im Simulator: bei 1792 µs drückt der Servo gegen den Anschlag, der Stromwächter hält an und
fährt auf 1762 µs zurück.*

<img src="docs/img/werkbank_lagen_cal_acc.jpg" width="560" alt="Die sechs Platinenlagen der Beschleunigungskalibrierung als Skizzen in der Werkbank">

*Die sechs Lagen von `cal acc`, wie die Werkbank sie zeigt: flach, über Kopf, beide langen Kanten,
Spitze unten, Spitze oben.*

Gegen die simulierte Platine getestet (25 Tests in der CI), seit 4.12.2026 auch an der echten Platine
im Einsatz (Kalibrierung von Gyro, Beschleunigung, Barometer und Servos). Verfahren, Aufbau und Grenzen stehen in
[`firmware/tools/bench_gui/`](firmware/tools/bench_gui/README.md).

## Was drin ist

| Teil | Inhalt | Wo |
|---|---|---|
| Mainboard | KiCad-Projekt aus `circuit.py` erzeugt: Schaltplan, Layout, Gerber/BOM/CPL, Datenblatt | [hardware/mainboard/](hardware/mainboard/README.md) |
| Simulation | Python-6DOF-Modell `tvcsim` mit 1:1 portiertem Firmware-Regler, Reglerabstimmung, Landestudien | [simulation/](simulation/README.md) |
| Firmware | PlatformIO für Teensy 4.1: Flugsoftware, Sensortreiber, Testkonsole mit Oberfläche am PC, native Tests | [firmware/](firmware/README.md) |
| Mechanik | parametrisches CAD für Druckteile, Startrampe, Prüfstand; Massen- und Trägheitsmodelle | [cad/](cad/README.md) |
| Bauanleitung | Module, Teileliste, Bauschritte, Kabelplan ([PDF](docs/bauanleitung/Bauanleitung_Kartonaut1.pdf)) | [docs/Bauanleitung_Kartonaut1.md](docs/Bauanleitung_Kartonaut1.md) |
| Bodensystem | Startprotokoll, Funkbrücke, ESP32-Station als spätere Option | [groundstation/](groundstation/README.md) |
| Versuche | fertige Abläufe für die Bodentests | [docs/experiments/](docs/experiments/README.md) |

```bash
cd simulation && python -m pytest tests            # Tests der Simulation
cd firmware && pio test -e native                  # Firmware-Tests ohne Hardware
cd firmware && pio run -e teensy41_revb            # Flug-Firmware für rev B1
MS_CONFIG=erstflug python cad/modular.py           # Druckteile, Masse, Renderings
```

## Hintergrund

Vorbild ist die „Scout F“ von [BPS.space](https://bps.space). Spätere Flüge bekommen vielleicht
Landebeine, eine Landezündung mit zweitem Motor und eine Rollregelung; die Platine hat dafür schon Platz.
Die alte Bodenstation liegt in [kartonaut-ground](https://github.com/Jan-Philipp-Munsch/kartonaut-ground).

## Lizenz

[MIT](LICENSE). Die Scout-F-Dateien von BPS.space, die als Vorlage dienten, sind nicht Teil dieses Repositorys.
