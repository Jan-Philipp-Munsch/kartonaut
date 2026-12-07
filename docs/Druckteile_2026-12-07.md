# Druckteile: was gedruckt ist, was fehlt (07.12.2026)

Bestandsaufnahme aller 3D-Druckteile aus `cad/`, `cad/export/`, `docs/BUILD.md`, der Bauanleitung und den READMEs,
mit Jan abgestimmt am 07.12.2026. Massen aus dem STL-Volumen (75 % × 1,27 g/cm³ PETG, Kardan v2 voll gerechnet).
Bild: `python cad/tools/druckteile_uebersicht.py`. Kaufteile: [Einkauf_2026-12-07.md](Einkauf_2026-12-07.md).

![Druckteile, Stand 07.12.2026](img/cad/druckteile_2026-12-07.png)

## Liste

| Teil | Datei | Material | ≈ g | Status |
|---|---|---|---|---|
| Schlitten mit Spant (Halterung der Platine) | `cad/export/modular/Schlitten_mit_Spant.stl` | PETG | 45–59 | **gedruckt 07.12.** (Export 04.12., Zapfen Ø 72,4, CO₂-Klammern); wiegen |
| Kardan v2: Außenrahmen, Innenrahmen, Motorrohr | `cad/export/kardan_v2/*.stl` auf Branch `claude/kardan-v2` ([PR #24](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/24)) | PETG | 28 | **gedruckt 07.12.** |
| Kardan v2 Probestücke A und B | ebenda | PETG | 8 | nicht nötig, die großen Teile sind gedruckt |
| Alter Kardan (Außen-, Innenrahmen, Motorrohr) | `cad/export/asbuilt/*.stl` | PLA | 39 | **ersetzt** durch Kardan v2 |
| 29→24-Motoradapter | `TVC.blend` | – | – | **ersetzt**: das Motorrohr v2 nimmt den 24-mm-Motor direkt |
| Zapfen-Proberinge 72,1 / 72,4 / 72,6 | `cad/export/proberinge/` | PETG | 4 | gedruckt, **Ø 72,4 passt** (04.12.) |
| **Kuppler-Proberinge K69.8 / K70.0 / K70.2** | `cad/export/proberinge/Probering_Kuppler_D69-8.stl`, `…D70-0.stl`, `…D70-2.stl` | PETG | 3 × 4 | **offen, zuerst drucken** |
| **Untere Scheibe** Ø 69,4 | `cad/export/modular/Untere_Scheibe.stl` | PETG | 6 | **offen**, vorab mit Kuppler 70,0 exportiert |
| **Schraubring J1** Ø 69,6 | `cad/export/modular/Schraubring_J1.stl` | PETG | 4 | **offen**, vorab mit Kuppler 70,0 exportiert |
| **Funkbrücke** Unterteil und Deckel | `cad/export/groundbridge/*.stl` | PETG | 31 | **offen**, druckbereit (Pico, drittes E22 und 1/4"-Mutter sind da, Jan 07.12.) |
| Schalterbrett | `cad/export/modular/Schalterbrett.stl` | PETG | 2 | wartet: Teile kaufen und messen, dann Rastrahmen neu (Bauanleitung §3.1) |
| CO₂-Modul (Anstecher, Kapselhalter), außen Ø 13 | Jans eigene Konstruktion, nicht im Repo | PETG | ? | offen, bei Jan |
| Prüfstand: Klemmkragen (2 Hälften), Lagerbock 608 (2), Prop-Adapter, Käfig-Klemmring (2 Hälften) | `cad/export/testrig/*.stl` | PETG | 280 | später; passt nicht mehr zu Kardan v2 (siehe unten) |
| Einstelllehre Ø 79 für die Startstützen | `cad/landingpad.py`, nicht exportiert | PETG | 20 | später |
| Drosselträger (zwei Konzepte), Landebeine | `cad/export/throttle*/`, `cad/legs.py` | – | – | später (Hüpfer), für den Erstflug nicht nötig |
| Ring-Stack, gedruckte Spitze, Piston-Bulkheads | Blender-Dateien | – | – | verworfen |

## Geprüft

**Kuppler-Proberinge.** Die alte Reihe 69,4 / 69,6 / 69,8 lag zu tief: beim Zapfen passte der Ring 0,1 mm unter dem
gemessenen Rohrmaß (72,4 bei 72,5), und der Kuppler hat innen 70,0 (Jans Schätzung) bis 70,2 (Klima). Neue Reihe
69,8 / 70,0 / 70,2 (Jan, 07.12.), die Dateien 69,4, 69,6 und 70,3 sind gelöscht. Passend ist der Ring, der sich mit
leichtem Druck in den halben Kuppler schieben lässt und nicht wackelt.

**Untere Scheibe und Schraubring J1.** Hängen am Kupplermaß: Schraubring = Maß − 0,4 (0,2 mm Klebespalt je Seite),
Scheibe = Maß − 0,6 (sitzt lose). Auf Jans Wunsch vorab mit `COUPLER_ID = 70.0` exportiert (`cad/params.py`): Scheibe
Ø 69,4, Ring Ø 69,6. **Nur drucken, wenn K70.0 passt.** Sonst den passenden Ring in `COUPLER_ID` eintragen und
`MS_CONFIG=erstflug python cad/modular.py` laufen lassen; der Schlitten ändert sich dabei nicht. Kollisionsprüfung
frei, Massenmodell unverändert (705 g, Schwerpunkt 260 mm, Hebelarm 218 mm).

**Schnittstelle zu Kardan v2.** Kardan v2 reicht bis etwa 41 mm über seinen Drehpunkt (Baugruppe aus PR #24
vermessen). Bei Variante (a), Kardan auf heutiger Höhe mit Drehpunkt bei z = 41,5, endet er bei z ≈ 83. Der Kuppler J1
beginnt bei 87,5, der Schraubring bei 105: 4–5 mm Luft. Bei (b) sitzt der Kardan 33,5 mm tiefer. Scheibe und
Schraubring ändern sich in keinem Fall. Die Löcher für J1 (4 × M3 bei 0/90/180/270°, 15 mm unter der Oberkante von
Rohr A) müssen in einem neuen Rohr A (Variante a) neu gebohrt werden.

**Funkbrücke.** `python cad/groundbridge.py` läuft ohne Befund, die STLs sind unverändert aktuell. Maße aus den
Datenblättern (Pico 51 × 21, Löcher 47 × 11,4; E22 16 × 26; Mutter 1/4"-20 SW 11,1).

**Prüfstand.** Passt nicht mehr zu Kardan v2: Der Prop-Adapter steckt im alten Motorrohr (Bohrung 28,6), das neue hat
24,5 mit Quetschrippen auf 23,9. Der Käfig-Klemmring sitzt an Rohr A bei z = 6 … 26, wo jetzt Kragen und x-Achse des
Kardans liegen (Variante b) oder kein Rohr mehr ist (Variante a). Anpassen, wenn Rohr A entschieden ist und der
Prüfstand gebraucht wird.

## Drucken

PETG, 0,4er Düse, 0,2 mm Schicht, 3 Wände, 25 % Gyroid, keine Stützen (`python cad/tools/druckbarkeit.py`).

| Reihenfolge | Teil | Lage |
|---|---|---|
| 1 | Kuppler-Proberinge | flach wie in der STL, Lasche mit Prägung unten |
| 2 | Funkbrücke | Unterteil mit der Rückwand aufs Bett, Deckel flach |
| 3 | Untere Scheibe, Schraubring J1 (nach dem Probering) | flach; die Bohrungen und Muttertaschen im Ring brückt der Drucker |

Jedes Teil nach dem Druck wiegen und in `docs/BUILD.md` eintragen.
