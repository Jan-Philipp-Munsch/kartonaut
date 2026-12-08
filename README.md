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

*Deutsche Fassung: [README.de.md](README.de.md) · detailed documents are in German · last updated: 8 Dec 2026*

<table>
<tr>
<td width="50%"><img src="docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg" alt="Mainboard rev B1 on 8 Dec 2026, fully assembled with Teensy 4.1, microSD card and LoRa module"></td>
<td width="50%"><img src="hardware/mainboard/kicad/img/render_iso.png" alt="Mainboard rev B1, KiCad render with Teensy and modules"><br><br>
<b>Flight computer rev B1 is assembled and running.</b> Left: the board on 8 Dec 2026 with the Teensy 4.1
and microSD card plugged in, checked in a function test. JLCPCB placed 106 parts by machine, the rest are
hand-soldered; only the XT30 connector for the 2S battery (bottom right, next to "2S") is not on yet.
Above: the same board as rendered from the KiCad project, which is generated entirely from a Python
description of the circuit. Measuring and calibrating is done with the
<a href="#werkbank-the-board-on-your-pc">Werkbank</a>; the steps to get there are in the
<a href="hardware/mainboard/INBETRIEBNAHME_revB1.md">bring-up guide</a> (German).</td>
</tr>
</table>

<img src="docs/img/foto/mainboard_revB1_before_after.jpg" width="100%" alt="The same board in three stages: delivered with the machine-placed parts, hand-soldered on 30 Nov, assembled with the Teensy on 8 Dec">

*How the board came together. Left, as it arrived from JLCPCB (photo of a sister board from the same
delivery, no. 0004); middle, on 30 Nov after hand soldering, with flux residue; right, on 8 Dec, washed,
with Teensy and SD card. Middle and right are the same board, no. 0002. Intermediate states with parts
overlay: [21 Nov](docs/img/foto/2026-11-21_mainboard_revB1_loetstand.jpg),
[30 Nov](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg),
[servo connectors](docs/img/foto/2026-12-04_mainboard_revB1_servostecker.jpg).*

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
- **Lighter and smaller:** a printed sled replaces the ring stack, which helped bring the rocket to 705 g.

<br clear="left">

## At a glance

| | *Kartonaut 1* (first flight) |
|---|---|
| Airframe | cardboard tube Ø 75 mm in three screwed modules, 731 mm long, 3D-printed internals |
| Mass | **705 g** lift-off (mass budget, [`cad/mass_stand2b.md`](cad/mass_stand2b.md)), thrust-to-weight 1.7 |
| Motor | TSP E12 (24 mm, 39 Ns, 3.5 s burn) in a two-axis gimbal with 2 × FrSky W5652H servos |
| Flight computer | Teensy 4.1 on a custom 4-layer board: IMU, barometer, magnetometer, power monitor, LoRa 433 MHz, SD, four pyro channels |
| Control | gyro quaternion, PID on pitch and yaw, gains from Bayesian optimisation in a 6DOF simulation |
| Recovery | a servo pierces the CO₂ cartridge at apogee, the gas pushes off the nose cone, 125 cm parachute |
| Predicted flight | about 74 m apogee without drag, 63 m with; tilt of a few degrees during the burn, below 8° in up to 3 m/s wind (simulation) |

## Status

**Done**

- **Gimbal** with both servos built; tubes A and B of the airframe built. Rechecked on 4 Dec: it tilts
  **±5.25° and ±8.25°** symmetrically (collision check of the print files, no worse than the K-9 Gen 2),
  and its pivot sits 41.5 mm above the nozzle instead of the 69.5 mm assumed so far. The lever arm to the
  centre of gravity is therefore **218 mm, not 190 mm** ([note](docs/Kardan_Anschlaege_2026-12-04.md), German).
  Since then a stalled servo softened the PLA mount; gimbal v2 is designed (below, in review).
- **Mainboard rev B1** designed as code (Python → KiCad, four layers, DRC clean), reviewed, ordered
  from JLCPCB on 26 Oct and **delivered on 5 Nov 2026**. Soldered except for the XT30 (as of 30 Nov:
  41 of 42 hand-soldered parts, [photo](docs/img/foto/2026-11-30_mainboard_revB1_abgleich.jpg), list in
  [docs/BUILD.md](docs/BUILD.md) §3a). **Fully assembled on 8 Dec 2026** with the Teensy 4.1 and microSD card,
  and checked in a function test (Jan; [photo](docs/img/foto/2026-12-08_mainboard_revB1_bestueckt.jpg),
  [before/after](docs/img/foto/mainboard_revB1_before_after.jpg)).
- **6DOF simulation** in Python: thrust curve, identified servo dynamics, sensor noise, Monte Carlo;
  it cut the rocket from 981 g to 705 g and found gains that keep the gimbal off its stop.
- **Flight firmware** (state machine, attitude, Kalman altitude, pyro, telemetry, watchdog) at 250 Hz
  with a PSRAM log and a flash flight recorder, tested in software-in-the-loop against the simulation.
  Since the 14 Nov code review the parachute servo opens at apogee (it used to stay closed), the pyro
  pulse runs its full length, and the log keeps only 10 s of pre-roll on the pad
  ([PROJECT.md](PROJECT.md) §5, findings 24–28); this has not been checked on the board yet.
- **Bench console** `revb_test` for the board, plus the **[Werkbank](#werkbank-the-board-on-your-pc)**:
  a browser front end with live plots, checks and guided calibration. In use on the real board since
  4 Dec 2026; since 6 Dec the **calibration is complete** in EEPROM (gyro, accelerometer, magnetometer, axes,
  barometer, ADC, current sensing, servos 1 and 2; values in [docs/BUILD.md](docs/BUILD.md) §3a, German),
  and every check that needs no extra parts passes (IMU, barometer, magnetometer, SHT40, INA239, SD card,
  watchdog, PSRAM, flash, loop timing 490 µs at 250 Hz, LoRa configuration).
- **Soldering and measurement guide** for rev B1 ([PDF](hardware/mainboard/LOETANLEITUNG_revB1.pdf),
  German) and a build guide for the [LoRa antenna](docs/Bauanleitung_LoRa_Antenne.md).
- **[Bring-up guide](hardware/mainboard/INBETRIEBNAHME_revB1.md)** (German) for the soldered board:
  power-up order, supply points, main switch, Werkbank. The test firmware treats INA239 and LoRa as
  fitted. Plus a drawing of the switch panel, new test rings for the spigot and an
  [exploded view](docs/img/bauanleitung/explosion.png) of the rocket ([PR #14](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/14)).
- **Build manual** with drawings and 1:1 drilling templates; launch stand, TVC test rig and the radio
  bridge of the ground station designed in parametric CAD.
- CI on GitHub Actions for firmware (81 native tests), simulation, Werkbank and pin check against the
  board.
- [PR #16](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/16): **[navigation and pinpoint landing](#sensor-fusion-state-estimation-and-navigation)**
  (15 Nov): simulation of the whole flight with wind, aerodynamics, GPS, magnetometer, camera and navigation
  filter; requirements for throttle, control and sensors derived, simulation only. Plus
  **[motor swap, throttle and the hop](#motor-swap-throttle-and-the-hop)** with the slotted-plate throttle in
  CAD, and the redrawn board block diagram with complete 3D models in the render.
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
- [PR #18](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/18): test rings for spigot and coupler, clips for
  the CO₂ module on the bulkhead, print orientation of the sled (supports from the build plate), switch panel proposal.
- [PR #21](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/21): **spigot test ring Ø 72.4 fits the tube perfectly** (72.6 too tight, 72.1 too small;
  Jan, 4 Dec 2026). Entered as `SPIGOT_OD = 72.4`, sled re-exported (both spigots Ø 72.4 in the STL,
  collision check clear): [`Schlitten_mit_Spant.stl`](cad/export/modular/Schlitten_mit_Spant.stl) is ready to
  print. Lift-off mass 705 g, centre of gravity 260 mm, lever arm 218 mm. The coupler bore stays at
  70.2 for now; coupler test rings K69.4/69.6/69.8 decide it.
- [PR #22](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/22):
  **more room when trimming the servos.** The Werkbank now steps yaw and pitch by any amount (buttons up to
  ±250 µs) across the whole 500–2500 µs range instead of 1000–2000 µs. FrSky gives no pulse limits for the
  W5652H, only the selectable travel of 90°/120°/180°; the horn shows where the servo really ends. The
  current guard (INA239) stays in place, and the flight firmware keeps 1000–2000 µs until the measured window
  is in `Config.h`. Also new: a test mode **"Platine steuert Servos"** (`follow`): tilt the board and yaw
  and pitch follow within the trimmed window, to see which tilt axis moves which servo. Trimmed (Jan, 4 Dec):
  yaw centre 1760, 1480–2160 µs; pitch centre 1509, 1243–1659 µs.
  **Gimbal experiment [E02](docs/experiments/E02_TVC_Charakterisierung_revB1.md) (German), run 1 measured
  (4 Dec, no motor dummy, 50 Hz):** 3.1 (yaw) and 3.3 (pitch) servo degrees per gimbal degree instead of 23 in
  `Config.h`, dead time 34–36 ms, rise 14–20 ms, overshoot up to 10 %, up to 430 °/s at the gimbal, hysteresis
  below 0.7°. A servo pushing against the stop at one end reached about 70 °C and softened its PLA mount.
  Since then `tvc move` and `tvc run` have a current guard (aborts on a stall), the CSV carries the 2S current,
  and the windows are 3–4° narrower where the holding current rose. The external IMU now reads ±2000 °/s and
  ±16 g (±4 g saturated).
- **Sled with bulkhead printed** (the board mount, 7 Dec), as are the three PETG parts of gimbal v2
  ([PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24)).
- [PR #23](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/23): **test plan** with every open test on the
  board (V02–V12, E02 runs 2–6, CO₂ ejection, radio range, test rig, later E05) and the equipment each one
  needs, plus a shopping list and an order by effort. Also the Werkbank session of 6 Dec in
  [docs/BUILD.md](docs/BUILD.md) (§3a, §5, §6).
- [PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24): **gimbal v2 for the reprint** (6 Dec), after a stalled servo softened the PLA mount
  ([note](docs/Kardan_v2_2026-12-06.md), German). PETG, M3 screws as axles, pivot 80 mm above the nozzle, ready
  for the later two-motor magazine; tube A ends 8 mm below it. Linkage as on the old gimbal: **straight 2 mm steel
  wire with Z-bends**, no ball links. For that it is a gimbal within a gimbal: servo A sits in the outer frame and
  tilts the inner ring, servo B sits on the inner ring and tilts the motor tube. Each linkage stays in its plane
  and the axes are independent ([picture](docs/img/cad/kardan_v2_gestaenge_z.png)). Ratio 4.0 on both axes,
  stops at ±10.5°; the ±9° firmware window keeps at least 1.05 mm clearance everywhere. Each servo is screwed down
  with two M2 through its mounting tabs, parallel to the shaft as in FrSky's W5652 drawing
  ([picture](docs/img/cad/kardan_v2_servohalter.png)). 27.8 g printed, 55 g with servos and hardware. Checked in the model, including the assembly path
  ([check plot](docs/img/cad/kardan_v2_pruefung.png)); no screw head sits in the launch rail guides. Comes with a
  [build and print guide](docs/Bauanleitung_Kardan_v2.md) (German) with a measuring sketch, two servo test
  pieces and a [1:1 drilling template](docs/bauanleitung/Kardan_v2_Bohrschablone_1zu1.pdf) for tube A; the whole
  assembly for a 3D viewer as [GLB](cad/export/kardan_v2/Kardan_v2_Baugruppe.glb), STEP next to it. **Printed** (Jan, 7 Dec), not yet assembled.
- [PR #25](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/25): **list of all printed parts**
  ([picture](docs/img/cad/druckteile_2026-12-07.png), [list](docs/Druckteile_2026-12-07.md), German): still to
  print are the coupler test rings, now K69.8 / K70.0 / K70.2 (the series from 69.4 was too small), lower disc and
  screw ring (exported ahead with a 70.0 coupler) and the ground radio bridge. The switch panel waits for the
  bought parts, the test rig needs adapting to gimbal v2. Gimbal v2 stays 4–5 mm below coupler J1.
- [PR #26](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/26): plan for the new build guide
  (version 3, with gimbal v2): 12 chapters in build order, each with a check box. The guide replaces the old
  version 2. Decided (Jan, 7 Dec): tube A stays the old 125 mm tube, gimbal v2 sits at its lower edge, and
  the lever arm becomes ≈ 245 mm.
- [PR #8](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/8): **on-board motor start** (27 Oct, brought
  up to date with `main` on 8 Dec), implemented per [`Plan_Bordzuendung_2026-10-27.md`](docs/Plan_Bordzuendung_2026-10-27.md)
  (German): states ARMED, COUNTDOWN, IGNITION, MISFIRE; ARM and LAUNCH with HMAC-SHA256 over a TRNG random number
  that is valid only once; heartbeat, preconditions shown in plain words on the laptop, servo self-test; launch pulse
  on pyro 1 (ends on thrust, when the igniter burns through, or after 300 ms), continuity measured in a short gap,
  IGN frame with timestamps and voltage sag. Laptop tool [`tools/ground/`](tools/ground/README.md) with the radio
  bridge firmware (Pico + E22, [`bridge_pico/`](tools/ground/bridge_pico/README.md)), 23 Python tests sharing the
  firmware's test vectors. Plus part II of the build manual
  ([assembling and testing the board](docs/Platine_revB1_Bestueckung_Pruefung.md), German, as of 28 Oct). The merge
  kept `main`'s IMU driver and flight log (proven on the board); the pre-launch log now runs through the PSRAM
  buffer until the launch pulse starts. Builds and passes the native tests, **not yet run on hardware**.

**Next**

1. Finish bringing up the board, following the
   [bring-up guide](hardware/mainboard/INBETRIEBNAHME_revB1.md) (German; assembled and function-tested
   since 8 Dec): solder the XT30 (J1) and check the 2S path, servos and pyro (bulb), then calibrate.
   Yaw and pitch are trimmed on the gimbal (4 Dec, PR #22); the measured window and the E02 figures go into
   `Config.h`, which still holds SG90 numbers.
   Cables: no crimp tool at hand, so ready-made JST PH and XH leads (or a crimper), one JST GH lead for the
   GPS and two U.FL pigtails for the [LoRa antenna](docs/Bauanleitung_LoRa_Antenne.md).
2. Weigh the sled. Print the coupler test rings K69.8, K70.0, K70.2; if K70.0 fits, print lower disc and screw
   ring right away, otherwise enter the fitting size as `COUPLER_ID` and re-export. Print the ground radio bridge
   ([print list](docs/Druckteile_2026-12-07.md), German). Buy: 2 × 2S battery 450 mAh, XT30 connector for J1 and
   small parts for the switch panel ([shopping list](docs/Einkauf_2026-12-07.md), German; Reichelt cart ready). The switch panel becomes a
   piece of perfboard with upright parts in a snap-in frame once the parts are bought and measured. Then
   assemble the rocket following the
   [exploded view](docs/img/bauanleitung/explosion.png), balance the centre of gravity.
3. Firmware: verify the fixes from the 14 Nov code review on the board (CO₂ release, pyro pulse, flight
   log, pins, state store; [PROJECT.md](PROJECT.md) §5, findings 24–28) and work through the smaller
   items in finding 29. Bench-test the on-board ignition with a dummy load (bulb on pyro 1, key in
   `src/Secrets.h`, radio bridge on the laptop), plan §9.
4. Ground tests: next check the magnetometer (reads 0.75 instead of 0.48 gauss at the desk), pyro with a
   bulb, servo 3 with the CO₂ mechanism, GPS, LoRa with a second station; then CO₂ ejection, radio range,
   TVC test rig with a propeller motor. The equipment each test needs (2S batteries, bulbs, cable sets …) and
   the order by effort are in the [test plan](docs/experiments/Versuchsplan_2026-12-06.md) (German).
   **E02 is on hold until the gimbal has been replaced:** assemble gimbal v2 first (printed 7 Dec), following the
   [guide](docs/Bauanleitung_Kardan_v2.md) (German): weigh the parts, fit the servos, get steel wire and screws;
   tube A stays the old one (125 mm), gimbal v2 sits at its lower edge, moment arm ≈ 245 mm (decided 7 Dec,
   PR #26), then re-trim the window with the current guard. Then E02 run 2 with the 64 g motor dummy, runs 3/4
   with full and low battery, run 5 at 100 and 250 Hz, then the servo ratio in `Config.h` and `ServoParams`.
5. ***Kartonaut 1*: controlled ascent on one motor, parachute recovery**, in at most 3 m/s wind according
   to the simulation.
6. After that the landing, probably first as a hop on one motor (3 m high, no parachute): characterise
   servos and throttle (experiments E01, E05, plus the igniter delay), build the slotted-plate throttle
   ([`cad/throttle_plate.py`](cad/throttle_plate.py)), design the landing gear,
   navigation filter and guidance in the firmware.
7. In parallel the magazine for the motor swap (two motors in line) as a bench test, then the two-motor
   landing from 6 m
   ([docs/Motorwechsel_und_Huepfer_2026-11-15.md](docs/Motorwechsel_und_Huepfer_2026-11-15.md), German).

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
<td align="center" width="33%"><img src="docs/img/cad/kardan_v2_iso.png" height="300" alt="Gimbal v2"><br><sub>Gimbal v2 (draft): servo A in the outer frame, servo B on the inner ring</sub></td>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_pruefung.png" width="90%" alt="Gimbal v2 check"><br><sub>Gimbal v2: smallest gap per pose, stops at ±10.5°</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_gestaenge_z.png" width="95%" alt="Gimbal v2 linkage"><br><sub>Gimbal v2: straight steel wires with Z-bends, as on the old gimbal</sub></td>
<td align="center"><img src="docs/img/cad/kardan_v2_servohalter.png" width="95%" alt="Gimbal v2 servo mounts"><br><sub>Gimbal v2: each servo held by two M2 screws (yellow)</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/img/cad/kardan_v2_messen.png" width="95%" alt="Gimbal v2 measuring sketch"><br><sub>Gimbal v2: measure before printing (servo, motor, tube A)</sub></td>
<td align="center"><img src="docs/img/cad/kardan_v2_montage.png" width="95%" alt="Gimbal v2 assembly"><br><sub>Gimbal v2: insert motor tube and inner ring rotated, then turn back</sub></td>
</tr>
<tr>
<td align="center" colspan="3"><img src="docs/img/cad/kardan_v2_drucklage.png" width="80%" alt="Gimbal v2 print orientation"><br><sub>Gimbal v2: how the three parts go on the print bed (the STLs already lie this way), PETG, no supports</sub></td>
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
| **Aktoren** (actuators) | servos (trimming with current guard, test mode where tilting the board drives the servos), roll motor, pyro channels; firing needs ARM, continuity and the word `JA` typed by hand |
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
(calibration complete since 6 Dec 2026). Methods, structure and limits are in
[`firmware/tools/bench_gui/`](firmware/tools/bench_gui/README.md) (German).

## Sensor fusion, state estimation and navigation

Today the flight computer estimates **attitude** and **altitude**. Landing on a target adds **horizontal
position**, and holding attitude turns into guidance. The reasoning and a Monte Carlo study over flight
profile, wind, thrust throttling, control and sensors are in
[docs/Navigation_und_Landung_2026-11-15.md](docs/Navigation_und_Landung_2026-11-15.md) (German).

| Layer | In the flight code today | For a pinpoint landing (simulated, not yet in the firmware) |
|---|---|---|
| Attitude | gyro quaternion at 250 Hz from the averaged FIFO samples of the IMU. On the pad, gravity and the magnetometer aid the attitude and learn the gyro bias; from lift-off on, the gyro runs alone | unchanged; accurate to 0.7° after 7 s in the model |
| Altitude | Kalman filter from acceleration and barometer (altitude, vertical speed) with an outlier gate against pressure spikes | plus a laser rangefinder for the last metres |
| Position | missing | the same filter per axis with a third state for the acceleration error, aided by GPS relative to the surveyed launch point and optionally a camera tracking a target marker |
| Heading | magnetometer, on the pad only | ties the GPS coordinates to the body axes in which the gimbal acts; needed to within 10° |
| Guidance | keep the thrust vertical | the throttle guides vertically to zero altitude at burnout, the tilt angle guides sideways to the target |

The main ideas:

- **Fast rather than smooth.** Control and servos run at 250 Hz. Against vibration, the IMU samples of one
  cycle are averaged instead of low-pass filtered; otherwise a motor vibration aliases down to an apparent
  rotation that no servo smooths out.
- **Gyro only in flight.** Under thrust the accelerometer measures thrust, not gravity, and the magnetometer
  sits next to the servo currents. Both aid the attitude on the pad only.
- **Inertial navigation lasts seconds, not longer.** 0.3° of attitude error or 5 mg of accelerometer bias is
  a good 1 m after 7 s. The IMU is enough for a hop; anything longer needs GPS or a camera.
- **GPS relative, not absolute.** If the target is surveyed with the same receiver before launch, only the
  drift of its error during the flight counts. The camera gets more accurate as the rocket descends and
  needs no heading.

<img src="docs/img/sim/pinpoint_profiles.png" width="720" alt="Touchdown points of 500 simulated landings each for four flight profiles in 3 m/s wind">

What the simulation says (500 flights per case with scatter in thrust curve, actuators, mass, aerodynamics,
wind, sensor noise and calibration errors; success = soft and upright within 1 m of the target; plot labels
are in German):

| Flight profile | Calm | 3 m/s wind | Miss distance at 3 m/s (median / 95 %) |
|---|---|---|---|
| free ascent, unpowered over apogee, landing burn (as Scout F) | 7 % | 0 % | 37 m / 51 m |
| throttled ascent to 25 m, one second of free fall, landing burn | 88 % | 11 % | 2.4 m / 8.5 m |
| hover at 6 m, the second motor takes over without a thrust gap | 98 % | 90 % | 0.30 m / 0.76 m |
| hop to 3 m on a single motor | 93 % | 90 % | 0.19 m / 0.45 m |

- **Never without thrust.** The finless rocket tips over when unpowered; at landing ignition it is tilted
  26 to 34° in the median. Where thrust never stops, the gimbal holds the attitude.
- **Throttle:** the lowest thrust must be at most half the weight, i.e. a thrust factor of 0.35 at 0.8 to
  1.0 kg. With 0.5, only a good half of the landings at 0.8 kg are soft.
- **Stabilisation:** servo dead time at most 30 ms (59 % at 50 ms, 0 % at 80 ms), gimbal range ±5 to ±8°,
  gimbal zero within 1°.
- **Two motors:** side by side is ruled out (space in the tube, gimbal travel). In line in a magazine with a
  motor swap works in the model as long as the rocket is without thrust for at most 0.35 s; see the next
  section.
- **Sensors:** IMU and barometer alone 50 %, with the GPS already on hand 90 %, with a camera 0.11 m median
  miss. Without sensor calibration 39 %; a heading error of 30° costs a third of the landings when GPS guides.
- **Area and wind:** a circle of 1 m radius catches 95 % of the landings up to 3 m/s wind; at 5 m/s the
  rocket no longer holds its position.
- **For the first flight:** with the aerodynamic moment in the model, *Kartonaut 1* loses attitude in 6 % of
  the runs from 5 m/s wind. Recommendation: do not launch above 3 m/s.

These are model values. They rest on assumptions that only experiments can check: the aerodynamics of the
finless rocket, the servo dead time and the throttle characteristic (section 6 of the document).

```bash
cd simulation && python scripts/pinpoint_study.py     # 157 scenarios, 2 to 5 minutes
```

## Motor swap, throttle and the hop

For the two-motor landing the motors are to sit in line. The idea is a magazine with "ballpoint-pen logic":
the thrust of the first motor unlatches the mechanism, after burnout a spring ejects the spent case and pushes
the second motor into the firing position, where it ignites. Calculation, figures and open points in
[docs/Motorwechsel_und_Huepfer_2026-11-15.md](docs/Motorwechsel_und_Huepfer_2026-11-15.md) (German).

![Principle of the motor swap in the magazine](docs/img/sim/motorwechsel_konzept.png)

*Panels: 1 before launch, spring loaded, latch holds the stack; 2 motor 1 burns, thrust lifts the stack 3 mm
against the stop and the latch springs open; 3 burnout, the spring ejects the case and motor 2 slides down;
4 motor 2 seated, pawls lock, the contact closes and the igniter fires.*

- **Sliding down takes about 0.1 s** (5 N spring). With the igniter delay the rocket is without thrust for
  0.15 to 0.35 s.
- **Up to a 0.35 s gap it lands from 6 m as well as without a gap** (96 to 99 % inside the 1 m circle in
  1.5 m/s wind, 79 to 93 % in 3 m/s). Above 0.4 s there is not enough time to brake. The igniter delay has
  not been measured.
- **Every variant needs the throttle,** and mass helps: at 0.75 kg the thrust factor must be 0.35, at
  1.05 kg 0.5 is enough.
- **No parachute on these flights** (it does not open from 3 to 9 m). That frees 94 g; throttle and legs
  need about 119 g.
- **Recommendation:** the one-motor hop first (94 % in 1.5 m/s wind, no swap mechanism), the magazine as a
  bench test in parallel.

**Throttle: slotted plate with one servo** ([`cad/throttle_plate.py`](cad/throttle_plate.py), concept of
16 Nov): a single stainless sheet turns 15 mm below the nozzle about a shaft next to the motor. The sheet has a
slot that tapers from a Ø 27 hole down to 2 mm; turning it puts a different width under the nozzle.

- **Forgiving:** both edges are in the same part. Play in the linkage only changes how much is throttled, not the
  symmetry. At 15 mm the plate acts on the free jet and does not back up into the nozzle.
- **Works with the motor swap:** the spent case (Ø 24) drops through the Ø 27 hole. Opening the plate 0.3 s
  before burnout costs no landings (98 % in 1.5 m/s wind).
- **One servo, 29 g** (instead of 60 g with two servos). The shaft carries the jet force; the servo keeps a
  2.3-fold reserve at the thrust peak. Linkage and servo sit above the nozzle inside the tube, away from the exhaust.
- **Gimbal:** free up to ±5° in both axes (1.6 mm to the tube wall); at ±7° in both axes a servo corner touches.
- **A property of the tapered slot:** at deep throttling the jet that passes sits up to 3.5 mm off centre. That
  acts like 1° of deflection, is the same on every flight and costs at most 3 percentage points in the simulation,
  nothing with feed-forward in the controller.
- **Open:** the characteristic position → thrust and the side force (experiment E05), heat at plate and shaft,
  and the plate swinging 12 mm beyond the tube (landing gear).

![Slotted plate: positions, characteristic, section](docs/img/cad/throttle_plate_uebersicht.png)

*Top: plan view at 0° (hole under the nozzle, jet free, case drops through), 40° and 80° (narrowest end). Bottom:
blocked share of the jet against servo angle, section through nozzle and shaft, clearance to the tube wall.*

<table>
<tr>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_auswurf.png" height="260" alt="Slotted plate during ejection"><br><sub>hole under the nozzle: the spent case drops through</sub></td>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_gedrosselt.png" height="260" alt="Slotted plate throttling"><br><sub>throttling (60°), from below</sub></td>
<td align="center" width="33%"><img src="docs/img/cad/throttle_plate_in_tube.png" height="260" alt="Slotted plate inside the tube"><br><sub>inside the tube, gimbal at 5°/5°</sub></td>
</tr>
</table>

**Why not the pads with linkage of 15 Nov** ([`cad/throttle.py`](cad/throttle.py)): the landing tolerates only
about 1° of random side deflection from uneven blocking (at 3° only 60 to 74 % still succeed). Pads 1.5 mm below
the nozzle may exceed that with an edge error of 0.5 mm according to an estimate. An optical iris is ruled out
because its thin leaves would burn through in the jet.

![Throttle layouts and tolerance](docs/img/sim/drossel_toleranz.png)

*Top: A two pads with coupling bar, B slotted plate, C plate with round holes, D iris. Bottom left: landings
inside the 1 m circle against side deflection at full throttling. Bottom right: side deflection against the
difference of the two edges, estimated.*

![Allowed thrust gap during the motor swap](docs/img/sim/motorwechsel_luecke.png)

![Throttle depth against mass, and mass budget](docs/img/sim/motorwechsel_drossel_masse.png)

The magazine is a concept and has not been designed, the throttle is designed but not built; all numbers are
model values.

## What is inside

| Part | What it does | Where |
|---|---|---|
| Mainboard | KiCad project generated from `circuit.py`: schematic, layout, Gerber/BOM/CPL, datasheet | [hardware/mainboard/](hardware/mainboard/README.md) |
| Simulation | Python 6DOF model `tvcsim` with the firmware controller ported 1:1, gain tuning, landing studies, pinpoint landing with sensors and navigation | [simulation/](simulation/README.md) |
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
