# Kardan: Anschläge, Drehpunkt und der Vergleich mit K-9 Gen 2 (04.12.2026)

Frage von Jan: Gibt es eine bessere Kardan-Geometrie mit mehr Bewegungsraum, die auch für zwei gestapelte Motoren
taugt, etwa wie der [K-9 TVC Gimbal Gen 2](https://www.thingiverse.com/thing:4593287) (CanineRocketTechnologies,
CC BY-NC)? Ergebnis: **Der gebaute Kardan bleibt.** Er hat schon denselben Aufbau wie der K-9 und kippt mindestens
so weit. Dabei kam heraus, dass das Massenmodell mit einem falschen Kardanpunkt gerechnet hat.

![Anschläge gebaut gegen K-9](img/cad/kardan_anschlaege.png)

## Wo der Drehpunkt wirklich liegt

Die Lagerbohrungen (Ø 4) von Außenrahmen (in x), Innenrahmen (x und y) und Motorrohr (y) liegen in den Netzen
`cad/export/asbuilt/` alle **3,5 mm über der Rahmen-Grundfläche**. Beide Achsen schneiden sich dort. Der Kardanpunkt
liegt also 38 + 3,5 = **41,5 mm über der Düse** (Motor bündig mit Rohr A), nicht bei 69,5 mm: Dieser Wert war die
Servomitte (31,5 mm) aus dem nie gedruckten Entwurf `cad/tvc.py`.

Neu in `cad/modular_params.py`: `GIMBAL_PIVOT_H = 3.5`, `GIMBAL_PIVOT_Z = 41.5`. `mass_stand2b.py`, `testrig.py`
und `landingpad.py` rechnen damit.

| | bis 04.12. | jetzt |
|---|---|---|
| Kardanpunkt über der Düse | 69,5 mm | **41,5 mm** |
| Hebelarm Kardan–Schwerpunkt, Start (704 g, Schwerpunkt 260 mm) | 190 mm | **218 mm** (+15 %) |
| Brennschluss / ohne Motor | 199 / 212 mm | 227 / 240 mm |
| Masse, Schwerpunkt, Trägheit | unverändert | unverändert |

Folgen: Je Grad Kardanwinkel hat der Regler etwa 15 % mehr Moment als gedacht. Die Simulation liest den Hebelarm aus
`cad/mass_stand2b.json` und rechnet ab jetzt mit 0,218 m (52 Tests grün). `Config.h` steht noch auf
`MOMENT_ARM_M = 0.242` und wird wie geplant erst nach dem Wiegen gesetzt (dann aus dem gemessenen Schwerpunkt minus
41,5 mm). Prüfstand und Landeplatz bleiben „alles frei“.

**Am Teil nachmessen:** Höhe der Lagerbolzen über der Unterkante von Rohr A, erwartet 41–42 mm.

## Wie weit die Kardane kippen

Geprüft mit `cad/tools/gimbal_stops.py` in Blender: Jede Achse wird in 0,25°-Schritten gedreht, bis zwei
Dreiecke der Netze sich neu berühren. Ausgenommen sind nur die Lagerstellen an den Wänden. Im Modell: die drei
gedruckten Teile, beide W5652H als Quader (Lage aus `modular_params.SERVOS`), Rohr A Ø 72,6 innen, der Adapter Ø 29
unter dem Motorrohr. Nicht im Modell: Servohebel, Drahtbügel, Schrauben, Druckabweichungen.

| Anschlag | gebaut | K-9 Gen 2 (STEP v8) |
|---|---|---|
| Innenrahmen um x, + | **+5,25°**, Innenrahmen gegen Außenrahmen | kein Anschlag bis 30° |
| Innenrahmen um x, − | −10,25°, Servo des Innenrahmens gegen Rohr A | **−6,25°**, Motorrohr gegen Außenrahmen |
| Motorrohr um y, + | **+8,25°**, gegen Innenrahmen | **+4,0°**, gegen Innenrahmen |
| Motorrohr um y, − | −11,5°, gegen Innenrahmen | −5,75°, gegen Innenrahmen |
| **symmetrisch nutzbar** | **±5,25° / ±8,25°** | **±6,25° / ±4,0°** |

Das passt zu Jans Eindruck von etwa ±5° am gebauten Kardan. Der K-9 sieht offener aus, schlägt aber auf seiner
Motorrohr-Achse schon bei 4° an. In Rohr A passt er auch nicht (Außen-Ø 76).

**Die einzige Engstelle des gebauten Kardans** ist +5,25° um x: Die Unterkante des Innenrahmens läuft gegen die Wand
der Servotasche am Außenrahmen (rote Stelle):

![Engstelle bei +5,25°](img/cad/kardan_anschlag_engstelle.png)

Wird dort ein paar Millimeter freigeschnitten oder angefast, kommt die x-Achse wahrscheinlich auf ±8 bis 10°, ohne
dass sich sonst etwas ändert. Vorher am echten Kardan prüfen, ob Hebel oder Drahtbügel früher anschlagen.

## Lage des Drehpunkts allgemein, auch für zwei Motoren

![Platz im Rohr je nach Drehpunkt](img/cad/kardan_drehpunkt_studie.png)

`cad/tools/pivot_study.py`: Wie weit das Motorrohr kippen kann, bis es die Rohrwand berührt. Diese Obergrenze gilt,
wenn die Rahmen nicht begrenzen.

- **Ein Motor:** Der gebaute Drehpunkt (41,5 mm) liegt nahe am Optimum, die Rohrwand erlaubt über 20°. Begrenzt
  wird nur von den Rahmen (siehe oben).
- **Zwei gestapelte E12** (195 mm): Ein Drehpunkt unten ist dafür am ungünstigsten, das obere Ende schwingt weit
  aus (41,5 mm: ~7°, K-9-Lage: ~5,7°). Am besten ist die Mitte des Stapels (~11°), dann sinkt aber der Hebelarm auf
  ~160 mm. Ein Doppelhalter wäre ein neuer Kardan, nicht diese Engstelle.
- Ein Motorrohr Ø 28 ohne den Adapter 29→24 bringt jeweils 1 bis 3° mehr.

## Nachtrag: falsche Zahlen vom selben Tag

Eine erste Abschätzung im Chat hatte den Drehpunkt bei 31,5 mm über der Grundfläche angenommen und kam auf 1,6° /
3,4° aus den Ringspielen. Das war falsch. Gültig sind die Werte oben.

## Nachrechnen

```
python cad/mass_stand2b.py
blender -b --factory-startup -P cad/tools/gimbal_stops.py -- asbuilt <out>
python cad/tools/k9_export.py TVc_Gimbal_v8.step <k9stl>      # K-9-Dateien von Thingiverse, nicht im Repo
blender -b --factory-startup -P cad/tools/gimbal_stops.py -- k9 <out> <k9stl>
python cad/tools/gimbal_stops_panel.py <out>
python cad/tools/pivot_study.py
```
