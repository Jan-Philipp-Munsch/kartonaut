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

*English version: [README.md](README.md) · Stand: 08.12.2026*

<table>
<tr>
<td width="50%"><img src="docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg" alt="Mainboard rev B1 am 08.12.2026, voll bestückt mit Teensy 4.1, microSD-Karte und LoRa-Modul"></td>
<td width="50%"><img src="hardware/mainboard/kicad/img/render_iso.png" alt="Mainboard rev B1, KiCad-Rendering mit Teensy und Modulen"><br><br>
<b>Der Flugcomputer rev B1 ist bestückt und läuft.</b> Links: die Platine am 08.12.2026 mit gestecktem
Teensy 4.1 und microSD-Karte, im Funktionstest geprüft. JLCPCB hat 106 Teile maschinell bestückt, die
übrigen sind von Hand gelötet; nur der XT30-Stecker für den 2S-Akku (unten rechts neben „2S“) ist noch
nicht drauf. Oben: dieselbe Platine als Rendering aus dem KiCad-Projekt, das vollständig aus einer
Python-Beschreibung der Schaltung erzeugt wird. Gemessen und kalibriert wird mit der
<a href="#werkbank-die-platine-am-pc">Werkbank</a>; der Weg dahin steht in der
<a href="hardware/mainboard/INBETRIEBNAHME_revB1.md">Inbetriebnahme-Anleitung</a>.</td>
</tr>
</table>

<img src="docs/img/foto/mainboard_revB1_vorher_nachher.jpg" width="100%" alt="Dieselbe Platine in drei Stufen: geliefert mit den Maschinenteilen, am 30.11. von Hand gelötet, am 08.12. mit Teensy bestückt">

*So ist die Platine entstanden. Links, wie sie von JLCPCB kam (Foto einer Schwesterplatine aus derselben
Lieferung, Nr. 0004), in der Mitte am 30.11. nach dem Handlöten mit Flussmittelresten, rechts am 08.12.
gewaschen, mit Teensy und SD-Karte. Mitte und rechts sind dieselbe Platine, Nr. 0002. Zwischenstände mit
Bauteilabgleich: [21.11.](docs/img/foto/2026-11-21_mainboard_revB1_loetstand.jpg),
[30.11.](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg),
[Servostecker](docs/img/foto/2026-12-04_mainboard_revB1_servostecker.jpg).*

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
  auf 705 g gebracht.

<br clear="left">

## Auf einen Blick

| | *Kartonaut 1* (Erstflug) |
|---|---|
| Rumpf | Kartonrohr Ø 75 mm in drei verschraubten Modulen, 731 mm lang, Innenteile aus dem 3D-Drucker |
| Masse | **705 g** Startmasse (Massenbudget, [`cad/mass_stand2b.md`](cad/mass_stand2b.md)), Schub-Gewicht 1,7 |
| Motor | TSP E12 (24 mm, 39 Ns, 3,5 s Brenndauer) im Zwei-Achsen-Kardan mit 2 × FrSky W5652H |
| Flugcomputer | Teensy 4.1 auf eigener 4-Lagen-Platine: IMU, Barometer, Magnetometer, Leistungsmessung, LoRa 433 MHz, SD, vier Pyrokanäle |
| Regelung | Lage als Quaternion aus dem Gyro, PID auf Nicken und Gieren, Verstärkungen per Bayes-Optimierung in einer 6DOF-Simulation |
| Bergung | ein Servo sticht im Gipfelpunkt die CO₂-Kartusche an, das Gas drückt die Spitze ab, Fallschirm 125 cm |
| Erwarteter Flug | etwa 74 m Gipfelhöhe ohne Luftwiderstand, 63 m mit; Neigung während des Brennens wenige Grad, bis 3 m/s Wind unter 8° (Simulation) |

## Projektstand

**Erledigt**

- **Kardan** mit beiden Servos gebaut; Rohr A und B des Rumpfs gebaut. Nachgerechnet am 04.12.: Er kippt
  symmetrisch **±5,25° bzw. ±8,25°** (Kollisionsprüfung der Druckdateien, nicht schlechter als der K-9 Gen 2),
  und sein Kardanpunkt liegt 41,5 mm über der Düse statt der bisher angenommenen 69,5 mm. Der Hebelarm zum
  Schwerpunkt ist damit **218 statt 190 mm** ([Notiz](docs/Kardan_Anschlaege_2026-12-04.md)). Danach hat ein
  blockierender Servo die PLA-Halterung aufgeweicht; Kardan v2 ist entworfen (unten, wartet auf Review).
- **Mainboard rev B1** als Code entworfen (Python → KiCad, vier Lagen, DRC fehlerfrei), begutachtet,
  am 26.10. bei JLCPCB bestellt und **am 5.11.2026 geliefert**. Bis auf den XT30 fertig gelötet (Stand 30.11.:
  41 von 42 Handlötteilen, [Foto](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg), Liste in
  [docs/BUILD.md](docs/BUILD.md) §3a). **Am 08.12.2026 voll bestückt** mit Teensy 4.1 und microSD-Karte und
  im Funktionstest geprüft (Jan; [Foto](docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg),
  [vorher/nachher](docs/img/foto/mainboard_revB1_vorher_nachher.jpg)).
- **6DOF-Simulation** in Python: Schubkurve, gemessene Servodynamik, Sensorrauschen, Monte Carlo; sie
  hat die Rakete von 981 g auf 705 g gebracht und Verstärkungen gefunden, bei denen der Kardan nicht am
  Anschlag hängt.
- **Flug-Firmware** (Zustandsautomat, Lage, Kalman-Höhe, Pyro, Telemetrie, Watchdog) mit 250 Hz, Log im
  PSRAM und Flugschreiber im Flash, per Software-in-the-Loop gegen die Simulation getestet. Seit der
  Code-Durchsicht vom 14.11. öffnet der Fallschirm-Servo im Gipfelpunkt (bisher blieb er zu), der
  Pyro-Puls läuft die volle Länge, und das Log behält an der Rampe nur 10 s Vorlauf
  ([PROJECT.md](PROJECT.md) §5, Befunde 24–28); an der Platine ist das noch nicht geprüft.
- **Testkonsole** `revb_test` für die Platine, dazu die **[Werkbank](#werkbank-die-platine-am-pc)**:
  eine Oberfläche im Browser mit Live-Verläufen, Prüfungen und geführter Kalibrierung. Seit 4.12.2026
  an der echten Platine; seit 6.12. ist die **Kalibrierung vollständig** im EEPROM (Gyro, Beschleunigung,
  Magnetometer, Achsen, Barometer, ADC, Strommessung, Servos 1 und 2; Werte in [docs/BUILD.md](docs/BUILD.md) §3a),
  und alle Prüfungen, die ohne Zusatzteile gehen, laufen fehlerfrei (IMU, Barometer, Magnetometer, SHT40,
  INA239, SD-Karte, Watchdog, PSRAM, Flash, Schleifentakt 490 µs bei 250 Hz, LoRa-Konfiguration).
- **Löt- und Messanleitung** für rev B1 ([PDF](hardware/mainboard/LOETANLEITUNG_revB1.pdf)) und
  Bauanleitung der [LoRa-Antenne](docs/Bauanleitung_LoRa_Antenne.md).
- **[Inbetriebnahme-Anleitung](hardware/mainboard/INBETRIEBNAHME_revB1.md)** für die fertig gelötete
  Platine: Einschaltreihenfolge, Einspeisepunkte, Hauptschalter, Werkbank. Die Testfirmware kennt INA239
  und LoRa als bestückt. Dazu eine Zeichnung des Schalterbretts, neue Proberinge für den Zapfen und eine
  [Explosionszeichnung](docs/img/bauanleitung/explosion.png) der Rakete ([PR #14](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/14)).
- **Bauanleitung** mit Zeichnungen und 1:1-Bohrschablonen; Startrampe, TVC-Prüfstand und die
  Funkbrücke der Bodenstation in parametrischem CAD.
- CI auf GitHub Actions für Firmware (81 native Tests), Simulation, Werkbank und Pin-Abgleich mit der
  Platine.
- [PR #16](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/16): **[Navigation und Punktlandung](#sensorfusion-zustandsschätzung-und-navigation)**
  (15.11.): Simulation des ganzen Flugs mit Wind, Aerodynamik, GPS, Magnetometer, Kamera und Navigationsfilter;
  Anforderungen an Drossel, Regelung und Sensorik abgeleitet, nur Simulation. Dazu
  **[Motorwechsel, Schubdrossel und Hüpfer](#motorwechsel-schubdrossel-und-der-hüpfer)** mit der Schlitzscheibe
  als CAD und das neu gesetzte Blockschaltbild der Platine mit vollständigen 3D-Modellen im Rendering.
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
- [PR #18](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/18): Proberinge für Zapfen und Kuppler,
  Klammern fürs CO₂-Modul am Spant, Drucklage des Schlittens (mit Stützen vom Bett), Vorschlag Schalterbrett.
- [PR #21](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/21): **Zapfen-Probering Ø 72,4 passt perfekt ins Rohr** (72,6 zu stramm, 72,1 zu klein;
  Jan, 04.12.2026). Als `SPIGOT_OD = 72.4` eingetragen, Schlitten neu exportiert (beide Zapfen im STL
  Ø 72,4, Kollisionsprüfung frei): [`Schlitten_mit_Spant.stl`](cad/export/modular/Schlitten_mit_Spant.stl) ist
  druckbar. Startmasse 705 g, Schwerpunkt 260 mm, Hebelarm 218 mm. Das Kuppler-Innenmaß bleibt vorerst
  70,2; entschieden wird mit den Kuppler-Proberingen K69.4/69.6/69.8.
- [PR #22](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/22):
  **mehr Spielraum beim Servo-Trimmen.** Die Werkbank fährt Yaw und Pitch jetzt in beliebig großen Schritten
  (Knöpfe bis ±250 µs) und im ganzen Bereich 500–2500 µs statt 1000–2000 µs. FrSky nennt für die W5652H keine
  Pulsgrenzen, nur den einstellbaren Weg 90°/120°/180°; das echte Ende zeigt der Hebel. Der Stromwächter (INA239)
  bleibt dabei, die Flug-Firmware bleibt bei 1000–2000 µs, bis das gemessene Fenster in `Config.h` steht.
  Neu dazu der Testmodus **„Platine steuert Servos“** (`follow`): Kippst du die Platine, folgen Yaw und Pitch
  im getrimmten Fenster, um zu sehen, welche Kippachse welchen Servo bewegt. Getrimmt (Jan, 04.12.):
  Yaw Mitte 1760, 1480–2160 µs; Pitch Mitte 1509, 1243–1659 µs.
  **Kardan-Versuch [E02](docs/experiments/E02_TVC_Charakterisierung_revB1.md), Lauf 1 gemessen (04.12.,
  ohne Motor-Dummy, 50 Hz):** 3,1 (Yaw) bzw. 3,3 (Pitch) Servo-Grad je Kardan-Grad statt 23 in `Config.h`,
  Totzeit 34–36 ms, Anstieg 14–20 ms, Überschwingen bis 10 %, bis 430 °/s am Kardan, Hysterese unter 0,7°.
  Ein Servo, das in einer Endlage gegen den Anschlag drückte, wurde dabei etwa 70 °C warm und weichte die
  PLA-Halterung auf. Seitdem haben `tvc move` und `tvc run` einen Stromwächter (bricht bei Blockieren ab),
  die CSV enthält den 2S-Strom, und die Fenster sind dort, wo der Haltestrom stieg, 3–4° enger. Die externe IMU
  misst jetzt ±2000 °/s und ±16 g (±4 g waren übersteuert).
- **Schlitten mit Spant gedruckt** (Halterung der Platine, 07.12.), ebenso die drei Teile von Kardan v2 aus PETG
  ([PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24)).
- [PR #23](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/23): **Versuchsplan** mit allen offenen Versuchen an
  der Platine (V02–V12, E02 Läufe 2–6, CO₂-Ausstoß, Funkreichweite, Prüfstand, später E05) und dem Material,
  das jeweils bereitliegen muss, dazu eine Beschaffungsliste und eine Reihenfolge nach Aufwand. Dazu die
  Werkbank-Sitzung vom 6.12. in [docs/BUILD.md](docs/BUILD.md) (§3a, §5, §6).
- [PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24): **Kardan v2 für den Nachdruck** (06.12.), nachdem ein blockierender Servo die
  PLA-Halterung aufgeweicht hatte ([Notiz](docs/Kardan_v2_2026-12-06.md)). PETG, M3-Schrauben als Achsen,
  Drehpunkt 80 mm über der Düse, passend für das spätere Magazin mit zwei Motoren; Rohr A endet 8 mm darunter.
  Gestänge wie am alten Kardan: **gerader Stahldraht Ø 2 mit Z-Biegung**, keine Kugelgelenke. Dafür ist es ein
  Kardan im Kardan: Servo A sitzt im Außenrahmen und kippt den Innenrahmen, Servo B sitzt auf dem Innenrahmen und
  kippt das Motorrohr. Jedes Gestänge bleibt in seiner Ebene, die Achsen sind unabhängig
  ([Bild](docs/img/cad/kardan_v2_gestaenge_z.png)). Übersetzung 4,0 an beiden Achsen, Anschläge bei ±10,5°,
  das Firmware-Fenster ±9° bleibt überall mindestens 1,05 mm frei. Die Servos sind mit je zwei M2 durch ihre Laschen
  verschraubt, parallel zur Welle wie in der FrSky-Zeichnung des W5652
  ([Bild](docs/img/cad/kardan_v2_servohalter.png)). Gedruckt 27,8 g, mit Servos und Kaufteilen 55 g. Am Modell geprüft, auch der Einbauweg ([Prüfbild](docs/img/cad/kardan_v2_pruefung.png)); kein
  Schraubenkopf liegt in den Rampenführungen. Dazu eine [Bau- und Druckanleitung](docs/Bauanleitung_Kardan_v2.md)
  mit Messskizze, zwei Probestücken für die Servos und
  [1:1-Bohrschablone](docs/bauanleitung/Kardan_v2_Bohrschablone_1zu1.pdf) für Rohr A; das ganze Modell zusammengebaut
  zum Drehen im 3D-Viewer: [GLB](cad/export/kardan_v2/Kardan_v2_Baugruppe.glb), STEP daneben. **Gedruckt** (Jan, 07.12.), noch nicht zusammengebaut.
- [PR #25](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/25): **Liste aller Druckteile**
  ([Bild](docs/img/cad/druckteile_2026-12-07.png), [Liste](docs/Druckteile_2026-12-07.md)): offen sind die
  Kuppler-Proberinge, jetzt K69.8 / K70.0 / K70.2 (die Reihe ab 69,4 lag zu tief), untere Scheibe und Schraubring
  (vorab mit Kuppler 70,0 exportiert) und die Funkbrücke. Das Schalterbrett wartet auf die Kaufteile, der
  Prüfstand muss an Kardan v2 angepasst werden. Kardan v2 bleibt 4–5 mm unter dem Kuppler J1.
- [PR #26](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/26): Plan für die neue Bauanleitung
  (Stand 3, mit Kardan v2): 12 Kapitel in Bauordnung, jedes mit Prüfkasten. Die Anleitung ersetzt die alte von
  Stand 2. Entschieden (Jan, 07.12.): Rohr A bleibt das alte mit 125 mm, Kardan v2 sitzt an der Unterkante,
  der Hebelarm wird ≈ 245 mm.
- [PR #8](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/8): **Motorstart an Bord** (27.10., am 08.12.
  nach `main` nachgezogen), umgesetzt nach [`Plan_Bordzuendung_2026-10-27.md`](docs/Plan_Bordzuendung_2026-10-27.md):
  Zustände ARMED, COUNTDOWN, IGNITION, MISFIRE; ARM und LAUNCH mit HMAC-SHA256 über eine TRNG-Zufallszahl, die nur
  einmal gilt; Heartbeat, Vorbedingungen mit Klartext am Laptop, Servo-Selbsttest; Startpuls auf Pyro 1 (endet bei
  Schub, wenn der Anzünder durchbrennt, oder nach 300 ms), Durchgangsmessung in einer Messlücke, IGN-Rahmen mit
  Zeitmarken und Spannungseinbruch. Laptop-Werkzeug [`tools/ground/`](tools/ground/README.md) mit Firmware der
  Funkbrücke (Pico + E22, [`bridge_pico/`](tools/ground/bridge_pico/README.md)), 23 Python-Tests mit denselben
  Testvektoren wie die Firmware. Dazu Teil II der Bauanleitung
  ([Platine bestücken und prüfen](docs/Platine_revB1_Bestueckung_Pruefung.md), Stand 28.10.). Beim Nachziehen
  blieben der IMU-Treiber und das Flug-Log von `main` (am Gerät erprobt); der Vorlauf vor dem Start läuft jetzt
  über den PSRAM-Puffer bis zum Beginn des Startpulses. Gebaut und in den nativen Tests geprüft, **am Gerät noch
  nicht gelaufen**.

**Als Nächstes**

1. Platine fertig in Betrieb nehmen, nach der
   [Inbetriebnahme-Anleitung](hardware/mainboard/INBETRIEBNAHME_revB1.md) (bestückt und im Funktionstest
   geprüft seit 08.12.): XT30 (J1) einlöten und den 2S-Zweig, Servos, Pyro (Lämpchen) prüfen, danach kalibrieren. Yaw und
   Pitch sind am Kardan getrimmt (04.12., PR #22); das gemessene Fenster kommt mit den E02-Kennwerten in
   `Config.h`, dort stehen noch SG90-Zahlen. Kabel:
   keine Crimpzange da, also fertige JST-PH- und XH-Kabelsätze (oder eine Zange), ein JST-GH-Kabel fürs GPS und
   zwei U.FL-Pigtails für die [LoRa-Antenne](docs/Bauanleitung_LoRa_Antenne.md).
2. Schlitten wiegen. Kuppler-Proberinge K69.8, K70.0, K70.2 drucken; passt K70.0, gleich untere Scheibe und
   Schraubring drucken, sonst das passende Maß als `COUPLER_ID` eintragen und neu exportieren. Funkbrücke
   drucken ([Druckliste](docs/Druckteile_2026-12-07.md)). Kaufen: 2 × 2S-Akku 450 mAh, XT30-Stecker für J1 und
   Kleinteile fürs Schalterbrett ([Einkaufsliste](docs/Einkauf_2026-12-07.md), Reichelt-Korb liegt bereit). Das Schalterbrett kommt als
   Lochraster mit stehenden Bauteilen in einen Rastrahmen, sobald die Teile gekauft und gemessen sind. Dann Rakete nach der
   [Explosionszeichnung](docs/img/bauanleitung/explosion.png) zusammenbauen, Schwerpunkt austarieren.
3. Firmware: die Korrekturen aus der Code-Durchsicht vom 14.11. (CO₂-Auslösung, Pyro-Puls, Flug-Log,
   Pins, Zustandsspeicher; [PROJECT.md](PROJECT.md) §5, Befunde 24–28) an der Platine prüfen und die
   kleineren Punkte aus Befund 29 abarbeiten. Bordzündung am Tisch mit Ersatzlast prüfen (Glühlampe an Pyro 1,
   Schlüssel in `src/Secrets.h`, Funkbrücke am Laptop), Plan §9.
4. Bodentests: als Nächstes Magnetometer prüfen (zeigt am Schreibtisch 0,75 statt 0,48 gauss), Pyro mit
   Glühlampe, Servo 3 mit der CO₂-Mechanik, GPS, LoRa mit Gegenstelle; dann CO₂-Ausstoß, Funkreichweite,
   TVC-Prüfstand mit Propellermotor. Was jeweils bereitliegen muss (2S-Akkus, Glühlampen, Kabelsätze …) und
   die Reihenfolge nach Aufwand stehen im [Versuchsplan](docs/experiments/Versuchsplan_2026-12-06.md).
   **E02 ist zurückgestellt, bis der Kardan getauscht ist:** Kardan v2 zusammenbauen (gedruckt 07.12.), nach der
   [Bauanleitung](docs/Bauanleitung_Kardan_v2.md): Teile wiegen, Servos einpassen, Stahldraht und Schrauben
   besorgen; Rohr A bleibt das alte (125 mm), Kardan v2 sitzt an der Unterkante, Hebelarm ≈ 245 mm (entschieden
   07.12., PR #26), dann das Fenster mit dem Stromwächter neu trimmen. Danach E02 Lauf 2 mit Motor-Dummy
   64 g, Lauf 3/4 voller und leerer Akku, Lauf 5 mit 100 und 250 Hz, dann die Servo-Umrechnung in `Config.h`
   und `ServoParams`.
5. ***Kartonaut 1*: geregelter Aufstieg mit einem Motor, Bergung am Fallschirm**, nach der Simulation bei
   höchstens 3 m/s Wind.
6. Danach die Landung, voraussichtlich zuerst als Hüpfer mit einem Motor (3 m hoch, ohne Fallschirm): Servos
   und Drossel vermessen (Versuche E01, E05, dazu Zündverzug des Anzünders), die Schlitzscheibe mit einem Servo bauen
   ([`cad/throttle_plate.py`](cad/throttle_plate.py)), Fahrwerk konstruieren,
   Navigationsfilter und Führung in die Firmware.
7. Parallel das Magazin für den Motorwechsel (zwei Motoren hintereinander) als Tischversuch, danach die
   Landung mit zwei Motoren aus 6 m
   ([docs/Motorwechsel_und_Huepfer_2026-11-15.md](docs/Motorwechsel_und_Huepfer_2026-11-15.md)).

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
<td align="center" width="33%"><img src="docs/img/cad/kardan_v2_iso.png" height="300" alt="Kardan v2"><br><sub>Kardan v2 (Entwurf): Servo A im Außenrahmen, Servo B auf dem Innenrahmen</sub></td>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_pruefung.png" width="90%" alt="Prüfung Kardan v2"><br><sub>Kardan v2: kleinster Spalt je Lage, Anschläge bei ±10,5°</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_gestaenge_z.png" width="95%" alt="Gestänge Kardan v2"><br><sub>Kardan v2: gerade Stahldrähte mit Z-Biegung, wie am alten Kardan</sub></td>
<td align="center"><img src="docs/img/cad/kardan_v2_servohalter.png" width="95%" alt="Servohalter Kardan v2"><br><sub>Kardan v2: Servos mit je zwei M2 verschraubt (gelb)</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_messen.png" width="95%" alt="Messskizze Kardan v2"><br><sub>Kardan v2: vor dem Druck nachmessen (Servo, Motor, Rohr A)</sub></td>
<td align="center"><img src="docs/img/cad/kardan_v2_montage.png" width="95%" alt="Einbau Kardan v2"><br><sub>Kardan v2: Motorrohr und Innenrahmen verdreht einsetzen, dann zurückdrehen</sub></td>
</tr>
<tr>
<td align="center" colspan="3"><img src="docs/img/cad/kardan_v2_drucklage.png" width="80%" alt="Drucklage Kardan v2"><br><sub>Kardan v2: so liegen die drei Teile auf dem Druckbett (die STLs liegen schon so), PETG, ohne Stützen</sub></td>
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
| **Aktoren** | Servos (Trimmen mit Stromwächter, Testmodus „Platine steuert Servos“), Rollmotor, Pyrokanäle; gezündet wird nur mit ARM, Durchgang und von Hand getipptem `JA` |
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
im Einsatz (Kalibrierung seit 6.12.2026 vollständig). Verfahren, Aufbau und Grenzen stehen in
[`firmware/tools/bench_gui/`](firmware/tools/bench_gui/README.md).

## Sensorfusion, Zustandsschätzung und Navigation

Der Flugcomputer schätzt heute **Lage** und **Höhe**. Für eine Landung am Zielpunkt kommt die **seitliche
Position** dazu, und aus dem Halten der Lage wird eine Führung. Die Überlegungen dazu und eine
Monte-Carlo-Studie über Flugprofil, Wind, Schubdrossel, Regelung und Sensorik stehen in
[docs/Navigation_und_Landung_2026-11-15.md](docs/Navigation_und_Landung_2026-11-15.md).

| Ebene | Heute im Flug-Code | Für die Punktlandung (simuliert, noch nicht in der Firmware) |
|---|---|---|
| Lage | Gyro-Quaternion mit 250 Hz aus den gemittelten FIFO-Werten der IMU. Auf der Rampe stützen Schwerkraft und Magnetometer die Lage und lernen den Gyro-Nullpunkt, ab dem Start läuft nur der Gyro | unverändert; im Modell nach 7 s auf 0,7° genau |
| Höhe | Kalman-Filter aus Beschleunigung und Barometer (Höhe, Steiggeschwindigkeit) mit Ausreißertor gegen Druckstöße | dazu ein Laser-Höhenmesser für die letzten Meter |
| Position | fehlt | derselbe Filter je Achse mit einem dritten Zustand für den Beschleunigungsfehler, gestützt durch GPS relativ zum eingemessenen Startpunkt und wahlweise eine Kamera mit Zielmarke |
| Kurs | Magnetometer, nur auf der Rampe | verbindet die GPS-Koordinaten mit den Körperachsen, in denen der Kardan stellt; auf 10° nötig |
| Führung | Schubrichtung senkrecht halten | die Drossel führt senkrecht auf Höhe null zum Brennschluss, der Kippwinkel seitlich auf den Zielpunkt |

Die Grundgedanken:

- **Schnell statt glatt.** Regelung und Servos laufen mit 250 Hz. Gegen Vibrationen wird über die IMU-Werte
  eines Takts gemittelt statt träge gefiltert; sonst faltet sich eine Schwingung des Motors zu einer
  scheinbaren Drehung herunter, die kein Servo mehr glättet.
- **Im Flug nur der Gyro.** Unter Schub misst der Beschleunigungssensor den Schub und nicht die Schwerkraft,
  und das Magnetometer sitzt neben den Servoströmen. Beide stützen deshalb nur auf der Rampe.
- **Trägheitsnavigation trägt Sekunden, nicht länger.** 0,3° Lagefehler oder 5 mg Nullpunktfehler sind nach
  7 s gut 1 m. Für einen Hüpfer reicht die IMU, für alles Längere braucht es GPS oder Kamera.
- **GPS relativ statt absolut.** Wird der Zielpunkt vor dem Start mit demselben Empfänger eingemessen, zählt
  nur, wie weit sein Fehler während des Flugs wandert. Die Kamera wird mit sinkender Höhe genauer und braucht
  keinen Kurs.

<img src="docs/img/sim/pinpoint_profiles.png" width="720" alt="Aufsetzpunkte von je 500 simulierten Landungen für vier Flugprofile bei 3 m/s Wind">

Was die Simulation dazu sagt (500 Flüge je Fall mit gestreuter Brennkurve, Stellgliedern, Masse,
Aerodynamik, Wind, Sensorrauschen und Kalibrierfehlern; Erfolg = weich und aufrecht im 1-m-Kreis um das Ziel):

| Flugprofil | Windstill | 3 m/s Wind | Ablage bei 3 m/s (Median / 95 %) |
|---|---|---|---|
| frei steigen, antriebslos über den Gipfel, Landebrennen (wie Scout F) | 7 % | 0 % | 37 m / 51 m |
| gedrosselt auf 25 m, eine Sekunde Fall, Landebrennen | 88 % | 11 % | 2,4 m / 8,5 m |
| Schweben in 6 m, der zweite Motor übernimmt ohne Schublücke | 98 % | 90 % | 0,30 m / 0,76 m |
| Hüpfer auf 3 m mit einem Motor | 93 % | 90 % | 0,19 m / 0,45 m |

- **Nie ohne Schub.** Die finnenlose Rakete kippt antriebslos weg; bei der Landezündung steht sie im Median
  26 bis 34° schief. Wo der Schub nie aussetzt, hält der Kardan die Lage.
- **Schubdrossel:** Der kleinste Schub darf höchstens das halbe Gewicht sein, das heißt Schubfaktor 0,35 bei
  0,8 bis 1,0 kg. Mit 0,5 landet bei 0,8 kg nur noch gut die Hälfte weich.
- **Stabilisierung:** Servo-Totzeit höchstens 30 ms (bei 50 ms 59 %, bei 80 ms 0 %), Kardan ±5 bis ±8°,
  Nullstellung auf 1°.
- **Zwei Motoren:** Nebeneinander ist verworfen (Platz im Rohr, Stellweg des Kardans). Hintereinander in
  einem Magazin mit Motorwechsel geht im Modell, solange die Rakete höchstens 0,35 s ohne Schub ist; siehe
  den nächsten Abschnitt.
- **Sensorik:** nur IMU und Barometer 50 %, mit dem vorhandenen GPS 90 %, mit Kamera 0,11 m Ablage im Median.
  Ohne Kalibrierung der Sensoren 39 %; ein Kursfehler von 30° kostet mit GPS ein Drittel der Landungen.
- **Fläche und Wind:** ein Kreis mit 1 m Radius fängt 95 % der Landungen bis 3 m/s Wind; bei 5 m/s hält die
  Rakete den Punkt nicht mehr.
- **Für den Erstflug:** mit dem aerodynamischen Moment im Modell verliert *Kartonaut 1* ab 5 m/s Wind in 6 %
  der Läufe die Lage. Empfehlung: nicht über 3 m/s starten.

Das sind Modellwerte. Sie hängen an Annahmen, die erst Versuche prüfen: der Aerodynamik der finnenlosen
Rakete, der Totzeit der Servos und der Kennlinie der Drossel (Abschnitt 6 des Dokuments).

```bash
cd simulation && python scripts/pinpoint_study.py     # 157 Szenarien, 2 bis 5 Minuten
```

## Motorwechsel, Schubdrossel und der Hüpfer

Für die Landung mit zwei Motoren sollen die Motoren hintereinander sitzen. Die Idee ist ein Magazin mit
„Kugelschreiber-Logik“: Der Schub des ersten Motors entriegelt die Mechanik, nach dem Brennschluss wirft eine
Feder die leere Hülse aus und schiebt den zweiten Motor in die Brennstellung, wo er zündet. Rechnung, Bilder
und offene Punkte in
[docs/Motorwechsel_und_Huepfer_2026-11-15.md](docs/Motorwechsel_und_Huepfer_2026-11-15.md).

![Prinzip des Motorwechsels im Magazin](docs/img/sim/motorwechsel_konzept.png)

- **Das Nachrutschen dauert etwa 0,1 s** (Feder 5 N). Mit dem Zündverzug des Anzünders ist die Rakete 0,15
  bis 0,35 s ohne Schub.
- **Bis 0,35 s Lücke landet sie aus 6 m so gut wie ohne Lücke** (96 bis 99 % im 1-m-Kreis bei 1,5 m/s Wind,
  79 bis 93 % bei 3 m/s). Über 0,4 s fehlt die Zeit zum Bremsen. Der Zündverzug ist nicht gemessen.
- **Die Drossel braucht jede Variante,** und die Masse hilft: Bei 0,75 kg muss der Schubfaktor 0,35 sein, bei
  1,05 kg reicht 0,5.
- **Der Fallschirm entfällt bei diesen Flügen** (aus 3 bis 9 m öffnet er nicht). Das macht 94 g frei; Drossel und
  Beine brauchen etwa 119 g.
- **Empfehlung:** zuerst der Hüpfer mit einem Motor (94 % bei 1,5 m/s Wind, keine Wechselmechanik), das
  Magazin parallel als Tischversuch.

**Schubdrossel: Schlitzscheibe mit einem Servo** ([`cad/throttle_plate.py`](cad/throttle_plate.py), Konzept vom
16.11.): Ein einzelnes Edelstahlblech dreht sich 15 mm unter der Düse um eine Welle neben dem Motor. Im Blech ist
ein Schlitz, der von einem Loch Ø 27 keilförmig auf 2 mm zuläuft; Drehen schiebt eine andere Breite unter die Düse.

- **Fehlerverzeihend:** Beide Kanten sind im selben Teil. Spiel im Gestänge ändert nur die Stärke der Drosselung,
  nicht die Symmetrie. Mit 15 mm Abstand wirkt die Scheibe auf den freien Strahl und staut nicht in die Düse zurück.
- **Passt zum Motorwechsel:** Durch das Loch Ø 27 fällt die leere Hülse (Ø 24). Fährt die Scheibe 0,3 s vor dem
  Brennschluss auf, kostet das keine Landung (98 % bei 1,5 m/s Wind).
- **Ein Servo, 29 g** (statt 60 g mit zwei Servos). Die Strahlkraft trägt die Welle, das Servo hat in der
  Schubspitze 2,3-fache Reserve. Gestänge und Servo liegen über der Düse im Rohr, weg vom Abgas.
- **Kardan:** frei bis ±5° in beiden Achsen (1,6 mm Luft zur Rohrwand); bei ±7° in beiden Achsen stößt eine
  Servoecke an.
- **Eigenheit des Keilschlitzes:** Der durchgelassene Strahl sitzt bei tiefer Drosselung bis 3,5 mm außermittig.
  Das wirkt wie 1° Ablenkung, ist bei jedem Flug gleich und kostet in der Simulation höchstens 3 Prozentpunkte,
  mit Vorsteuerung im Regler nichts.
- **Offen:** die Kennlinie Stellung → Schub und die Querkraft (Versuch E05), die Wärme an Scheibe und Welle, und
  dass die Scheibe 12 mm über das Rohr hinaus schwenkt (Fahrwerk).

![Schlitzscheibe: Stellungen, Kennlinie, Schnitt](docs/img/cad/throttle_plate_uebersicht.png)

<table>
<tr>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_auswurf.png" height="260" alt="Schlitzscheibe beim Auswurf"><br><sub>Loch unter der Düse: die leere Hülse fällt durch</sub></td>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_gedrosselt.png" height="260" alt="Schlitzscheibe gedrosselt"><br><sub>gedrosselt (60°), von unten</sub></td>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_in_tube.png" height="260" alt="Schlitzscheibe im Rohr"><br><sub>im Rohr, Kardan 5°/5°</sub></td>
</tr>
</table>

**Warum nicht die Pads mit Gestänge vom 15.11.** ([`cad/throttle.py`](cad/throttle.py)): Die Landung verträgt nur
etwa 1° zufällige Querablenkung durch ungleiches Abblocken (bei 3° gelingen noch 60 bis 74 %). Pads 1,5 mm unter
der Düse können das nach einer Abschätzung schon bei 0,5 mm Kantenfehler überschreiten. Eine Irisblende scheidet
aus, weil ihre dünnen Lamellen im Strahl durchglühen.

![Bauformen und Toleranz der Drossel](docs/img/sim/drossel_toleranz.png)

![Erlaubte Schublücke beim Motorwechsel](docs/img/sim/motorwechsel_luecke.png)

![Drosseltiefe gegen Masse und Massenbilanz](docs/img/sim/motorwechsel_drossel_masse.png)

Das Magazin ist ein Konzept und nicht konstruiert, die Drossel ist konstruiert und nicht gebaut; alle Zahlen
sind Modellwerte.

## Was drin ist

| Teil | Inhalt | Wo |
|---|---|---|
| Mainboard | KiCad-Projekt aus `circuit.py` erzeugt: Schaltplan, Layout, Gerber/BOM/CPL, Datenblatt | [hardware/mainboard/](hardware/mainboard/README.md) |
| Simulation | Python-6DOF-Modell `tvcsim` mit 1:1 portiertem Firmware-Regler, Reglerabstimmung, Landestudien, Punktlandung mit Sensoren und Navigation | [simulation/](simulation/README.md) |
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
