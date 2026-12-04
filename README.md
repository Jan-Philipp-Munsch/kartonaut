# Kartonaut

<img src="docs/brand/kartonaut_patch.svg" width="140" align="right" alt="Kartonaut mission patch">

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Firmware: PlatformIO / Teensy 4.1](https://img.shields.io/badge/firmware-PlatformIO%20%C2%B7%20Teensy%204.1-orange.svg)](firmware/)
[![Simulation: Python 6DOF](https://img.shields.io/badge/simulation-Python%206DOF-3776AB.svg)](simulation/)
[![CI](https://github.com/Jan-Philipp-Munsch/kartonaut/actions/workflows/ci.yml/badge.svg)](https://github.com/Jan-Philipp-Munsch/kartonaut/actions/workflows/ci.yml)

**A cardboard model rocket that steers its own motor.** *Karton* is German for cardboard: the airframe
is a 75 mm cardboard tube, the motor sits in a servo-driven gimbal, and a home-designed flight computer
holds the rocket upright during the burn. Everything from the circuit board to the control gains is
designed, simulated and documented in this repository.

*Deutsche Fassung: [README.de.md](README.de.md) · detailed documents are in German · last updated: 4 Dec 2026*

<table>
<tr>
<td width="50%"><img src="docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg" alt="Mainboard rev B1 on 30 Nov 2026, soldered except for the XT30; green marks what was added since 21 Nov, red what is missing"></td>
<td width="50%"><img src="hardware/mainboard/kicad/img/render_iso.png" alt="Mainboard rev B1, KiCad render with Teensy and modules"><br><br>
<b>Flight computer rev B1 is soldered.</b> Left: the board on 30 Nov 2026. JLCPCB placed 106 parts by
machine; 41 of the 42 hand-soldered parts are on; green marks what was added since 21 Nov (5 V converter
parts, logic, Teensy sockets, 2S path, LEDs, charger, power monitor, GPS socket). Only the XT30 connector
for the 2S battery is missing (red). Next is
<a href="hardware/mainboard/INBETRIEBNAHME_revB1.md">bring-up</a> (German). Above: the same board as rendered from the KiCad
project, which is generated entirely from a Python description of the circuit. Then comes the bench test
with the <a href="#werkbank-the-board-on-your-pc">Werkbank</a>. <a href="docs/img/foto/2026-11-30_mainboard_revB1_loetstand.jpg">Photo without markings</a></td>
</tr>
</table>

## From breakout stack to circuit board

<img src="docs/img/foto/flugcomputer_breakout.jpg" width="230" align="left" alt="Earlier flight computer: Teensy and breakout boards on a printed ring stack with jumper wires">

**Before:** the first flight computer was a Teensy 4.1 with breakout boards on a printed ring stack,
held together by threaded rods and jumper wires. On it the core functions were proven on the bench:
IMU and gyro offsets, barometer with Kalman altitude, power measurement, SD logging with CSV export,
radio telemetry to the ground, servo control and a pyro channel that fired a test ejection.

**Now:** the mainboard rev B1 carries the same functions on one 54 × 120 mm board, with newer chips:

- **No loose wires.** Plug-in jumper wires were the biggest failure risk in flight; now everything is
  soldered or on locking JST connectors.
- **IMU exactly on the roll axis**, all flight sensors on a fast SPI bus instead of a shared I²C bus.
- **Safe power:** mechanical main switch with FET load switches, a polyfuse per battery, power monitor
  with a Kelvin shunt, charging inside the rocket.
- **LoRa instead of HC-12** for range, plus magnetometer, GPS socket and microSD on board.
- **Room for later flights:** four pyro channels, a fourth servo, a high-g accelerometer footprint and
  a stacking connector.
- **Lighter and smaller:** a printed sled replaces the ring stack, which helped bring the rocket to 704 g.

<br clear="left">

## At a glance

| | *Kartonaut 1* (first flight) |
|---|---|
| Airframe | cardboard tube Ø 75 mm in three screwed modules, 731 mm long, 3D-printed internals |
| Mass | **704 g** lift-off (mass budget, [`cad/mass_stand2b.md`](cad/mass_stand2b.md)), thrust-to-weight 1.7 |
| Motor | TSP E12 (24 mm, 39 Ns, 3.5 s burn) in a two-axis gimbal with 2 × FrSky W5652H servos |
| Flight computer | Teensy 4.1 on a custom 4-layer board: IMU, barometer, magnetometer, power monitor, LoRa 433 MHz, SD, four pyro channels |
| Control | gyro quaternion, PID on pitch and yaw, gains from Bayesian optimisation in a 6DOF simulation |
| Recovery | a servo pierces the CO₂ cartridge at apogee, the gas pushes off the nose cone, 125 cm parachute |
| Predicted flight | about 74 m apogee, tilt below 2.5° during the burn (simulation, no drag) |

## Status

**Done**

- **Gimbal** with both servos built; tubes A and B of the airframe built. Rechecked on 4 Dec: it tilts
  **±5.25° and ±8.25°** symmetrically (collision check of the print files, no worse than the K-9 Gen 2),
  and its pivot sits 41.5 mm above the nozzle instead of the 69.5 mm assumed so far. The lever arm to the
  centre of gravity is therefore **218 mm, not 190 mm** ([note](docs/Kardan_Anschlaege_2026-12-04.md), German).
  The gimbal stays.
- **Mainboard rev B1** designed as code (Python → KiCad, four layers, DRC clean), reviewed, ordered
  from JLCPCB on 26 Oct and **delivered on 5 Nov 2026**. Soldered except for the XT30: as of 30 Nov, 41 of
  the 42 hand-soldered parts are on ([photo](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg),
  list in [docs/BUILD.md](docs/BUILD.md) §3a).
- **6DOF simulation** in Python: thrust curve, identified servo dynamics, sensor noise, Monte Carlo;
  it cut the rocket from 981 g to 704 g and found gains that keep the gimbal off its stop.
- **Flight firmware** (state machine, attitude, Kalman altitude, pyro, telemetry, watchdog) at 250 Hz
  with a PSRAM log and a flash flight recorder, tested in software-in-the-loop against the simulation.
  Since the 14 Nov code review the parachute servo opens at apogee (it used to stay closed), the pyro
  pulse runs its full length, and the log keeps only 10 s of pre-roll on the pad
  ([PROJECT.md](PROJECT.md) §5, findings 24–28); this has not been checked on the board yet.
- **Bench console** `revb_test` for the board, plus the **[Werkbank](#werkbank-the-board-on-your-pc)**:
  a browser front end with live plots, checks and guided calibration. In use on the real board since
  4 Dec 2026: gyro, accelerometer (six positions), barometer and servos 1 and 2 are calibrated and saved
  to EEPROM (values in [docs/BUILD.md](docs/BUILD.md) §3a, German).
- **Soldering and measurement guide** for rev B1 ([PDF](hardware/mainboard/LOETANLEITUNG_revB1.pdf),
  German) and a build guide for the [LoRa antenna](docs/Bauanleitung_LoRa_Antenne.md).
- **[Bring-up guide](hardware/mainboard/INBETRIEBNAHME_revB1.md)** (German) for the soldered board:
  power-up order, supply points, main switch, Werkbank. The test firmware treats INA239 and LoRa as
  fitted. Plus a drawing of the switch panel, new test rings for the spigot and an
  [exploded view](docs/img/bauanleitung/explosion.png) of the rocket ([PR #14](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/14)).
- **Build manual** with drawings and 1:1 drilling templates; launch stand, TVC test rig and the radio
  bridge of the ground station designed in parametric CAD.
- CI on GitHub Actions for firmware (58 native tests), simulation, Werkbank and pin check against the
  board.

**In review**

- [PR #19](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/19): gimbal rechecked, pivot at 41.5 mm,
  lever arm 218 mm, stops compared with the K-9 Gen 2 with pictures (this state).
- [PR #17](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/17): **trim the servos on the gimbal with a current guard.**
  In the Werkbank you step yaw and pitch by 1 to 50 µs. The INA239 stops the servo and backs it off by
  30 µs as soon as it pushes against an end stop. The trimmed window then applies to every servo command.
  Yaw and pitch never get a pulse outside 1000–2000 µs, and the frame rate is capped at 333 Hz (FrSky
  W5652H). The gimbal experiment [E02](docs/experiments/E02_TVC_Charakterisierung_revB1.md) (German) is
  updated to match (battery instead of a bench supply, trim first) and now also takes an MPU-6050 as the
  IMU on the motor tube. Also: the Werkbank recovers after the USB cable drops out; before, the Teensy
  kept sending its old data stream and clicks such as "Sechs Lagen starten" were left waiting.
  Yaw trimmed on the board (1359–1740 µs), pitch needs to be trimmed again (centre equals min).
  The magnetometer fit (Werkbank and `cal mag`) failed whenever the hard-iron offset was larger than the
  earth's field ("kein Ellipsoid" despite 100 % coverage); fixed, see
  [screenshot](docs/img/werkbank_mag_fit_versatz.jpg).
  Where the board has to be held in a given orientation (`cal acc`, `cal axes`, `cal mag`), the
  Werkbank now shows a sketch of the board in that orientation, and the texts name edges you can
  recognise (radio module, buzzer, Spitze with the Teensy USB). The old text put the Teensy USB on a
  long edge, but it sits on the short edge; see [the six orientations](docs/img/werkbank_lagen_cal_acc.jpg).
- [PR #8](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/8): on-board motor ignition through
  pyro 1, triggered by an authenticated radio command from a laptop.

**Next**

1. Bring up the board, following the
   [bring-up guide](hardware/mainboard/INBETRIEBNAHME_revB1.md) (German): wash off the flux, check the rails
   against GND without power, apply 1S with current limit and no Teensy, then the Teensy with `revb_test`
   and the Werkbank; solder the XT30 (J1) and check the 2S path, servos and pyro (bulb), then calibrate.
   Trim the yaw and pitch windows on the gimbal (Werkbank → Kalibrierung → Servos) before anything else
   moves the servos far; the values in `Config.h` are still SG90 numbers.
   Cables: no crimp tool at hand, so ready-made JST PH and XH leads (or a crimper), one JST GH lead for the
   GPS and two U.FL pigtails for the [LoRa antenna](docs/Bauanleitung_LoRa_Antenne.md).
2. Print the test rings Ø 72.4 / 72.6 / 72.8 (the first three were too small, `cad/proberinge.py`), enter
   the fitting size in the CAD, then print and weigh the four parts (sled with bulkhead, lower disc, switch
   panel, screw ring), assemble the rocket following the
   [exploded view](docs/img/bauanleitung/explosion.png), balance the centre of gravity.
3. Firmware: verify the fixes from the 14 Nov code review on the board (CO₂ release, pyro pulse, flight
   log, pins, state store; [PROJECT.md](PROJECT.md) §5, findings 24–28) and work through the smaller
   items in finding 29.
4. Ground tests: servo-to-gimbal ratio, CO₂ ejection, TVC test rig with a propeller motor, radio range.
   On the gimbal, measure the height of the pivot pins above the lower edge of tube A (expected 41–42 mm)
   and check the stops by hand (model: ±5.25° / ±8.25°); if more angle is needed, trim the one tight spot
   on the outer frame.
5. ***Kartonaut 1*: controlled ascent on one motor, parachute recovery.**

Details and changelog in [PROJECT.md](PROJECT.md), build log in [docs/BUILD.md](docs/BUILD.md).

## Gallery

<table>
<tr>
<td align="center" colspan="3"><img src="docs/img/bauanleitung/explosion.png" width="100%" alt="Explosionszeichnung Kartonaut 1"><br><sub>Exploded view: tubes below, internals above (sled with board and batteries, switch panel, CO₂ ejection, parachute)</sub></td>
</tr>
<tr>
<td align="center" width="33%"><img src="docs/img/cad/rocket_erstflug_section.png" height="320" alt="Section through Kartonaut 1"><br><sub>Section through <i>Kartonaut 1</i>: gimbal, avionics, CO₂ and parachute</sub></td>
<td align="center" width="33%"><img src="docs/img/bauanleitung/kardan_servos_seite.png" height="320" alt="Gimbal with two servos"><br><sub>Push-rod gimbal with two servos, built</sub></td>
<td align="center" width="33%"><img src="docs/img/bauanleitung/modular_avionik_rumpf.png" height="320" alt="Avionics sled in tube B"><br><sub>Avionics module: board on a printed sled</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/img/cad/testrig.png" height="300" alt="TVC test rig"><br><sub>TVC test rig: a propeller replaces the motor</sub></td>
<td align="center"><img src="docs/img/cad/landingpad.png" height="300" alt="Launch stand"><br><sub>Launch stand on three adjustable legs</sub></td>
<td align="center"><img src="docs/img/cad/groundbridge.png" height="300" alt="Ground radio bridge"><br><sub>Radio bridge with half-wave dipole</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/sim/compare_gains_preload.png" width="95%" alt="Controller comparison in the simulation"><br><sub>Simulation: old gains (gimbal saturated) against tuned gains</sub></td>
<td align="center"><img src="docs/img/bauanleitung/Z1_uebersicht.png" width="95%" alt="Overview drawing"><br><sub>Overview drawing from the build manual</sub></td>
</tr>
<tr>
<td align="center" colspan="3"><img src="docs/img/cad/kardan_anschlaege.png" width="100%" alt="Stops of the built gimbal and the K-9 Gen 2"><br><sub>Where the gimbals hit their stops: top the built one (±5.25° / ±8.25°), bottom the K-9 Gen 2 for comparison (±6.25° / ±4.0°); red marks first contact</sub></td>
</tr>
</table>

## Werkbank: the board on your PC

<img src="docs/img/werkbank_live.jpg" width="800" alt="Live view of the Werkbank with plots, attitude and readings">

The Werkbank (German for workbench) connects a PC to the flight computer through the Teensy's USB port.
A Python program reads the serial port of the `revb_test` bench console and sends commands and
calibration values back; the user interface runs in a browser on the same machine, no network needed.
Its labels are in German.

| Tab | What it does |
|---|---|
| **Live** | acceleration, angular rate, magnetic field and altitude as plots, attitude in 3D, batteries, ARM, pyro continuity; raw or calibrated, recording to CSV |
| **Prüfungen** (checks) | one button per check of the bench console, result table, report as Markdown and JSON |
| **Kalibrierung** (calibration) | guided per sensor: accelerometer from six or any number of rest positions, magnetometer by ellipsoid fit with a coverage plot, axis mapping, gyro, voltage and current measurement, servos |
| **Aktoren** (actuators) | servos (trimming with current guard), roll motor, pyro channels; firing needs ARM, continuity and the word `JA` typed by hand |
| **Konsole** (console) | every line of the bench console and a command line |

```bash
pip install pyserial numpy
```

```bash
python firmware/tools/werkbank.py --sim    # no hardware: simulated board with known sensor errors
```

```bash
python firmware/tools/werkbank.py          # looks for the Teensy running the revb_test console
```

<img src="docs/img/werkbank_servo_trimmen.jpg" width="560" alt="Trimming a servo in the Werkbank: the current guard stopped at the simulated end stop and backed off by 30 µs">

*Trimming a servo in the simulator: at 1792 µs the servo pushes against the end stop, the current guard
stops it and backs off to 1762 µs.*

<img src="docs/img/werkbank_lagen_cal_acc.jpg" width="560" alt="The six board orientations of the accelerometer calibration as sketches in the Werkbank">

*The six orientations of `cal acc` as the Werkbank shows them: flat, upside down, both long edges,
Spitze down, Spitze up.*

Tested against the simulated board (25 tests in CI) and in use on the real board since 4 Dec 2026
(calibration of gyro, accelerometer, barometer and servos). Methods, structure and limits are in
[`firmware/tools/bench_gui/`](firmware/tools/bench_gui/README.md) (German).

## What is inside

| Part | What it does | Where |
|---|---|---|
| Mainboard | KiCad project generated from `circuit.py`: schematic, layout, Gerber/BOM/CPL, datasheet | [hardware/mainboard/](hardware/mainboard/README.md) |
| Simulation | Python 6DOF model `tvcsim` with the firmware controller ported 1:1, gain tuning, landing studies | [simulation/](simulation/README.md) |
| Firmware | PlatformIO for Teensy 4.1: flight software, sensor drivers, bench-test console with a PC front end, native tests | [firmware/](firmware/README.md) |
| Mechanics | parametric CAD for printed parts, launch stand, test rig; mass and inertia models | [cad/](cad/README.md) |
| Build manual | modules, parts list, build steps, cable plan ([PDF](docs/bauanleitung/Bauanleitung_Kartonaut1.pdf)) | [docs/Bauanleitung_Kartonaut1.md](docs/Bauanleitung_Kartonaut1.md) |
| Ground system | launch protocol, radio bridge, ESP32 station as later option | [groundstation/](groundstation/README.md) |
| Experiments | ready-to-run ground tests | [docs/experiments/](docs/experiments/README.md) |

```bash
cd simulation && python -m pytest tests            # simulation tests
cd firmware && pio test -e native                  # firmware tests without hardware
cd firmware && pio run -e teensy41_revb            # flight firmware for rev B1
MS_CONFIG=erstflug python cad/modular.py           # printed parts, mass, renders
```

## Background

Inspired by the "Scout F" of [BPS.space](https://bps.space). Later flights may get landing legs, a
landing burn on a second motor and roll control; the board already has room for them. The old ground
station lives in [kartonaut-ground](https://github.com/Jan-Philipp-Munsch/kartonaut-ground).

## License

[MIT](LICENSE). The BPS.space Scout F files that served as reference are not part of this repository.
