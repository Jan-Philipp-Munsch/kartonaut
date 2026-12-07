# Kardan v2: Bau- und Druckanleitung

Stand 06.12.2026. Maße aus `cad/kardan_v2.py`, Hintergrund und Prüfung in
[Kardan_v2_2026-12-06.md](Kardan_v2_2026-12-06.md).

Das Gestänge ist wie am alten Kardan: **gerader Stahldraht Ø 2 mit Z-Biegung an beiden Enden**, keine Kugelgelenke.
Damit das ohne Verkanten geht, sitzt Servo B jetzt auf dem Innenrahmen und schwenkt mit ihm. Jedes Gestänge liegt dann
in einer Ebene senkrecht zu seiner Kippachse, und die beiden Achsen sind voneinander unabhängig.

| Datei | Inhalt |
|---|---|
| `cad/export/kardan_v2/Kardan_v2_Probe_Halter_A.stl` | Probestück: Halter für Servo A mit einem Stück Außenrahmen (3,8 g) |
| `cad/export/kardan_v2/Kardan_v2_Probe_Tasche_B.stl` | Probestück: Tasche für Servo B mit einem Stück Innenrahmen (3,7 g) |
| `cad/export/kardan_v2/Kardan_v2_Aussenrahmen.stl` | Außenrahmen mit Halter für Servo A |
| `cad/export/kardan_v2/Kardan_v2_Innenrahmen.stl` | Innenrahmen mit Tasche für Servo B und Lasche für Draht A |
| `cad/export/kardan_v2/Kardan_v2_Motorrohr_E12_E20.stl` | Motorrohr für TSP E12 / E20 (Ø 24) mit Lasche für Draht B |
| `cad/export/kardan_v2/Kardan_v2_Baugruppe.glb` | ganzer Kardan zusammengebaut, zum Anschauen im 3D-Viewer (`.step` für CAD; `_+9_+9.glb` gekippt) |
| `docs/bauanleitung/Kardan_v2_Bohrschablone_1zu1.pdf` | Bohrschablone für Rohr A: K1 neues Rohr, K2 altes Rohr |
| `docs/img/cad/kardan_v2_messen.png` | was vor dem Druck nachzumessen ist |

Die STL-Dateien liegen schon in Drucklage (Unterseite auf z = 0).

```bash
python cad/kardan_v2.py                          # Druckteile, Prüfung, Einbauweg, Bilder
python cad/tools/kardan_v2_bohrschablone.py      # Bohrschablone, Prüfung gegen die Rampenführungen
python cad/tools/kardan_v2_messskizze.py         # Messskizze
python cad/tools/kardan_v2_montage_skizze.py     # Skizze der Einbaudrehungen
```

![Kardan v2 in Mittellage](img/cad/kardan_v2_iso.png)

![Die beiden Probestücke mit Servo und Laschenschrauben](img/cad/kardan_v2_probestuecke.png)

![Beide Gestänge: Hebel, Draht mit Z-Enden, Laschen](img/cad/kardan_v2_gestaenge_z.png)

## 1. Ist alles bereit?

| Teil | bereit? | vorher |
|---|---|---|
| Motorrohr | ja | Motor ist gemessen (24 mm, Jan); Bohrung 24,5 mit Quetschrippen auf 23,9 |
| Innenrahmen | ja, oder erst das Probestück B | geschätzte Servomaße (Welle, Laschendicke) zeigt das Probestück oder der Druck selbst |
| Außenrahmen | ja, oder erst das Probestück A | wie beim Innenrahmen |
| Rohr A | nach der Entscheidung (a) oder (b) | Außendurchmesser messen, Schablone drucken |
| Kaufteile | fast alles da | Stahldraht Ø 2, Schrauben (Abschnitt 3) |

Rohr A ist bekannt: innen 72,5 mm gemessen (27.10.2026), und der Probering mit 72,4 mm passt „perfekt“ (04.12.2026).
Der Außenrahmen hat deshalb 72,4 mm. Außen hat das Rohr laut Klima 75,0 mm. Davon hängen nur der Kragen unter der
Rohrkante (soll bündig sein) und der Umfang der Schablone ab (235,6 mm). Ein kurzer Blick mit dem Messschieber
genügt.

## 2. Vor dem Druck messen

![Messskizze](img/cad/kardan_v2_messen.png)

- **Servo (1–9)**: Aus der FrSky-Zeichnung des W5652 stammen: Gehäuse 23,5 × 18,8 × 8, Verzahnung bis 22,4 über
  der Unterseite, Laschen 29,5 über alles mit Lochabstand 26,5, Unterseite der Laschen 10,5 über der Unterseite.
  Geschätzt (rot) sind: wie weit die Welle vom Ende sitzt (7 mm), Dicke und Breite der Laschen, wo das Kabel
  herauskommt. Danach richten sich Fenster und Schraublöcher in Halter und Tasche. Die beiden Probestücke zeigen es,
  bevor die großen Teile gedruckt werden.
- **Schrauben der Laschen (5)**: Die Löcher liegen 1,5 mm neben dem Gehäuseende, ein M2-Kopf mit 3,8 mm stößt dort
  ans Gehäuse. Die beim Servo mitgelieferten Schrauben nehmen, sonst Köpfe bis Ø 3.
- **Hebel (8)**: Loch für den Draht bei **6,0 mm** (Servo A) und **5,4 mm** (Servo B) von der Wellenmitte, auf Ø 2,1
  aufbohren. Damit ist die Übersetzung an beiden Achsen 4 (Abstand Laschenloch zur Kippachse 24,0 bzw. 21,4 mm).
- **Motor (10)**: gemessen 24 mm (Jan), passt.

Wenn ein Maß abweicht: Wert in `cad/kardan_v2.py` (`SERVO`, `TAB`, `HUB_R`, `MOTOR_D`) eintragen und
`python cad/kardan_v2.py` laufen lassen. Die Prüfung sagt dann, ob noch alles frei ist.

## 3. Kaufteile

| Teil | Anzahl | wofür |
|---|---|---|
| M3 × 20 | 2 | x-Achse: von außen durch Rohr A in den Außenrahmen (Gewinde), Spitze läuft im Innenrahmen |
| M3 × 8 | 2 | y-Achse: durch den Innenrahmen (Gewinde), Spitze läuft im Motorrohr |
| M3 × 8 | 1 | obere Leiste des Halters A durch Rohr A; hält zusammen mit der x-Achse den Außenrahmen |
| M2 × 8 (beim Servo dabei) | 4 | Laschen der Servos, je zwei parallel zur Welle |
| Stahldraht Ø 2 (Federstahl oder Schweißdraht) | 2 × ca. 50 mm | Draht A 16 mm, Draht B 12 mm von Loch zu Loch, Z-Biegung an beiden Enden |
| Servohebel Alu 15T | 2 | Loch bei 6,0 (A) und 5,4 mm (B) von der Welle, Ø 2,1 |
| 2 × FrSky W5652H | vorhanden | aus dem alten Kardan |

Keine Kugelköpfe, Kugelpfannen oder Gabelköpfe. Die Köpfe der M3 von außen dürfen höchstens 1,5 mm aufbauen
(Rampenführung). Linsen- oder Zylinderköpfe liegen bei 1,7 bis 3 mm; sie sitzen deshalb alle außerhalb der Führungen
(Abschnitt 7).

## 4. So sitzen die Servos

Jedes Servo ist mit seinen beiden Laschen fest verschraubt, so wie es die FrSky-Zeichnung vorsieht: zwei M2 × 8,
parallel zur Welle, durch die Laschen in eine 3 mm dicke Halteplatte (Kernloch Ø 1,6). Die Platte hat ein Fenster, durch
das das Gehäuse gesteckt wird, bis die Laschen anliegen. Wände an beiden Seiten und unter dem Gehäuse halten es
zusätzlich quer.

- **Servo A** (Halter am Außenrahmen): von hinten durchs Fenster, Schrauben von hinten. Für die untere Schraube hat der
  Steg unter dem Gehäuse eine Bohrung Ø 4, durch die der Schraubendreher geht.
- **Servo B** (Tasche am Innenrahmen): von vorn durchs Fenster, Schrauben von vorn.

Die Schrauben schneiden sich ihr Gewinde im PETG selbst. Die Drahtkraft im Spitzenmoment verteilt sich mit etwa 12 N auf
jede Schraube.

![Servohalter mit den Laschenschrauben (gelb)](img/cad/kardan_v2_servohalter.png)

## 5. Drucken

PETG, Düse 0,4, Schicht 0,2 mm, 4 Wände, 5 Böden und Decken, 40 % Gyroid. Keine Stützen: Alle Überhänge haben
45°-Fasen oder steilere Kanten, gebrückt wird nur über die Servofenster (8,4 mm) und die Anschlagschlitze. In der
Vorschau des Slicers trotzdem den Boden der Tasche B und die Brücken über den Fenstern ansehen.

Der ganze Kardan sind zusammen 28 g PETG. Statt erst die Probestücke zu drucken, kann man auch gleich alle drei Teile
drucken und am echten Teil sehen, was nicht passt; die Probestücke lohnen sich, wenn nur Halter oder Tasche geändert
werden müssen.

![Drucklage der drei Teile](img/cad/kardan_v2_drucklage.png)

*So kommen die drei Teile aufs Bett. Die STLs liegen schon so, im Slicer also nichts drehen.*

Alle Schraubenlöcher sind schon im Modell (M3 als Kernloch Ø 2,5, M2 als Ø 1,6), im PETG wird nichts gebohrt.
Gebohrt werden nur die drei Löcher in Rohr A, nach der Bohrschablone (Abschnitt 7).

| Reihenfolge | Teil | Lage auf dem Bett | Hinweis |
|---|---|---|---|
| 1 | Probestück Halter A | wie in der STL (Kragen unten) | Servo von hinten durchs Fenster schieben, Laschen anschrauben: sitzt es, ohne zu wackeln? |
| 2 | Probestück Tasche B | wie in der STL (Unterseite unten) | Servo von vorn einschieben, Laschen anschrauben |
| 3 | Motorrohr | stehend, Düsenende unten | mit Brim, das Rohr ist hoch und schlank |
| 4 | Innenrahmen | Unterseite aufs Bett | Servo B wie beim Probestück anprobieren |
| 5 | Außenrahmen | Kragen aufs Bett | Servo A wie beim Probestück anprobieren |

Nach dem Druck wiegen und ins Massenmodell eintragen (Modell: Außenrahmen 11,1 g, Innenrahmen 7,5 g,
Motorrohr 9,2 g, voll gedruckt gerechnet).

## 6. Nacharbeit

1. **Gewinde M3** (Kernloch Ø 2,5–2,6): Außenrahmen ±x, Innenrahmen ±y, obere Leiste des Halters A.
   Jeweils einmal eine M3 ganz eindrehen und wieder heraus.
2. **Lager Ø 3,2**: Innenrahmen ±x und Motorrohr ±y mit einem 3,2er-Bohrer von Hand nachreiben. Eine M3 muss sich
   darin leicht drehen.
3. **Drahtlöcher Ø 2,2** in den Laschen (Innenrahmen +y, Motorrohr): mit einem 2,2er-Bohrer von Hand nachreiben.
   Der Draht soll sich leicht drehen, ohne zu klappern.
4. **Kernlöcher M2** (Ø 1,6) in Halter A und Tasche B: mit der Laschenschraube einmal vorschneiden.
5. **Motor einstecken**: Er soll mit leichtem Druck in die Quetschrippen gehen und am Kragen oben anliegen.

## 7. Rohr A

**Erst entscheiden** (offener Punkt 2 in der Notiz): Rohr A endet 8 mm unter dem Drehpunkt.

- **(a)** Der Kardan bleibt auf der heutigen Höhe, Rohr A wird 33,5 mm kürzer. Dafür ein **neues Rohr A** schneiden
  (Blatt K1). Im alten Rohr lägen die alten Kardanlöcher (h = 44) nach dem Kürzen 2,5 mm über den neuen der
  x-Achse.
- **(b)** Rohr A bleibt 125 mm lang, der Kardan sitzt an seiner Unterkante. Das alte Rohr geht (Blatt K2): kein
  neues Loch trifft ein altes.

Die Kippachsen liegen auf den Linien 90°/270° (x) und 0°/180° (y), wie die Achsen der Platine. Servo B zeigt zur
Linie 90°. Dadurch steht kein Schraubenkopf in den Rampenführungen bei 45°, 135° und 250°: Der knappste Kopf hat
0,9 mm Abstand zur Führung. Das prüft `kardan_v2_bohrschablone.py` bei jedem Lauf. Servo B schwenkt mit dem
Innenrahmen und hat deshalb keine Schraube ins Rohr.

| Loch | Winkel | Höhe über der Unterkante | Schraube |
|---|---|---|---|
| x-Achse | 90°, 270° | 8,0 | M3 × 20 |
| Halter A | 176,1° | 38,3 | M3 × 8 |

So geht es:

1. Blatt K1 oder K2 aus `Kardan_v2_Bohrschablone_1zu1.pdf` in **tatsächlicher Größe** drucken, den
   100-mm-Balken nachmessen.
2. Streifen um Rohr A legen, rote Kante bündig an die Unterkante, Klebelasche überlappen, festkleben.
3. Längslinie 0° auf das Rohr übertragen und über den Stoß nach oben verlängern (Platine und Rohr B richten sich
   danach).
4. Drei Löcher Ø 3,4 von außen bohren, mit scharfem Bohrer oder Locheisen und einem Holzklotz innen.

![Bohrschablone K1, neues Rohr A](img/bauanleitung/K1_schablone.png)

## 8. Zusammenbau

Die Anschlagfinger sitzen in Gabeln, die zu einer Seite offen sind. Motorrohr und Innenrahmen werden deshalb verdreht
eingesetzt und dann zurückgedreht. Das Modell prüft diesen Weg mit den echten Körpern: Das Motorrohr bleibt
mindestens 0,30 mm frei, der Innenrahmen mit Motorrohr und Servo B 0,50 mm (`montage_check()`).

![Einbau der Anschlagfinger](img/cad/kardan_v2_montage.png)

1. **Drähte biegen**: An einem Ende eine Z-Biegung (Schenkel durch das Loch so lang wie Hebel bzw. Lasche dick plus
   1 mm, Ende 3 mm). Draht A misst von Loch zu Loch 16 mm, Draht B 12 mm; das zweite Ende erst beim Einbau biegen
   (Schritt 8).
2. **Servo B in die Tasche** am Innenrahmen: von vorn (von +y) mit dem hinteren Ende voran durch das Fenster der
   Halteplatte schieben, bis die Laschen anliegen. Beide Laschen von vorn mit M2 × 8 anschrauben. Noch keinen Hebel
   aufstecken.
3. **Motorrohr in den Innenrahmen**: von oben gesehen 35° gegen den Uhrzeigersinn verdreht von oben in den
   Innenrahmen stecken, bis die Lageraugen auf Höhe der y-Löcher sind. Die Augen gehen mit 0,3 mm Luft durch die
   Bohrung, Lasche B schwenkt über Lasche A. Dann 35° im Uhrzeigersinn zurückdrehen, bis der Finger in der Gabel bei
   −x sitzt.
4. **y-Achse**: Die beiden M3 × 8 von außen in den Innenrahmen drehen, bis die Spitze im Lagerauge des Motorrohrs
   läuft. Nicht anknallen, das Motorrohr muss frei kippen. Von Hand bis zu den Anschlägen kippen (±10,5°).
5. **Innenrahmen in den Außenrahmen**: von oben gesehen 20° im Uhrzeigersinn verdreht von oben einsetzen, bis die
   Lageraugen auf Höhe der Lagerböcke sind. Dann 20° gegen den Uhrzeigersinn zurückdrehen, bis der Finger in der
   Gabel bei 225° sitzt und die Löcher ±x fluchten. Zum Halten zwei M3 × 20 provisorisch durch die Lagerböcke drehen.
6. **Servo A in den Halter**: von hinten (von −x) durch das Fenster schieben, bis die Laschen an der Halteplatte
   anliegen, von hinten mit M2 × 8 anschrauben (die untere durch die Bohrung im Steg).
7. **Hebel**: Servos auf Mitte (1500 µs) stellen. Alu-Hebel so auf die Verzahnung stecken, dass er waagrecht zur
   Rohrmitte zeigt.
8. **Drähte einhängen**: Z-Ende durch das Hebelloch, Draht senkrecht nach unten an der Lasche anlegen, die Stelle
   des Laschenlochs markieren, dort die zweite Z-Biegung machen und durch die Lasche fädeln. Draht und Z-Enden liegen
   auf der vom Servo abgewandten Seite von Hebel und Lasche. Steht der Kardan in Mittellage nicht gerade, den Hebel um
   einen Zahn versetzen oder die zweite Biegung neu setzen.
9. **Von Hand prüfen**: Beide Achsen bis zu den Anschlägen kippen. Nichts darf streifen, das Spiel in der Achse ist
   mit 0,4 mm gewollt. Die Achsen sind unabhängig: Kippen um x bewegt Servo B nicht.
10. Die provisorischen M3 × 20 wieder herausdrehen.
11. **In Rohr A**: Servokabel durch Rohr A nach oben ziehen, das Kabel von Servo B mit einer Schlaufe (es schwenkt
    ±10,5° mit). Den Kardan von unten einschieben, bis der Kragen an der Rohrkante anliegt. Servo B zur Linie 90°
    drehen, bis die Löcher fluchten.
12. **Schrauben durch Rohr A**: zuerst die beiden M3 × 20 der x-Achse (die Spitze läuft im Innenrahmen, nicht
    anknallen), dann die M3 × 8 in die obere Leiste des Halters A. Mehr Schrauben hat der Kardan im Rohr nicht.
13. **Motor** von unten ins Motorrohr stecken.

## 9. Nach dem Bau

1. **Fenster trimmen**: mit dem Stromwächter (`revb_test` oder Werkbank, PR #17/#22) die Servos langsam bis kurz vor
   den Anschlag fahren. Das Firmware-Fenster soll ±9° am Kardan sein, das sind 28° bis 42° am Servo, je nach Achse und Richtung. Die Werte
   kommen in `Config.h`.
2. **Kennlinie messen** (Servowinkel zu Kardanwinkel) wie in E02.
3. Kardan **wiegen**, ins Massenmodell eintragen (`cad/mass_stand2b.py`), Hebelarm und Schwerpunkt neu.
4. Fotos und Messwerte in `docs/BUILD.md` eintragen.

## 10. Wenn etwas nicht passt

| Befund | was tun |
|---|---|
| Servo geht nicht durchs Fenster oder wackelt | Maße (1)–(6) messen, in `SERVO` / `TAB` eintragen, neu rechnen, nur das Probestück neu drucken |
| Kabel stößt an | Lage messen (9); ich schneide einen Schlitz in Halter oder Tasche |
| Hebelnabe streift die Rohrwand | Nabe messen (8), `HUB_R` eintragen; das Servo rückt nach innen |
| Draht klappert im Loch | Loch im Hebel nicht weiter als 2,1 aufbohren; in der Lasche hilft ein Tropfen Öl, kein Kleber |
| Motor zu lose oder zu stramm | `MT_RIB_D` (Rippen) bzw. `MT_BORE` anpassen, nur das Motorrohr neu drucken |
| Finger klemmt in der Gabel | Schlitz mit einer Feile leicht nacharbeiten, danach den Anschlag von Hand prüfen (±10,5°) |
| Kragen steht über das Rohr | Rohr außen messen (11), `TUBE_WALL` anpassen |
