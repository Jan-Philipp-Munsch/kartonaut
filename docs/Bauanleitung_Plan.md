# Plan: neue Bauanleitung Kartonaut 1 (Stand 3)

**Mit Jan abgestimmt am 07.12.2026.** Hier steht nur die Gliederung. Die Anleitung selbst ist ein eigener Schritt
danach.

Mit Jan am 07.12.2026 festgelegt:

- **Umfang:** die ganze Kartonaut 1 mit Kardan v2 und den aktuellen Druckteilen. Sie ersetzt
  [Bauanleitung_Kartonaut1.md](Bauanleitung_Kartonaut1.md) (Stand 2 vom 22.10.2026). Löten und Inbetriebnahme der
  Platine rev B1 werden nur verlinkt.
- **Rohr A: Variante (b).** Das alte Rohr A (125 mm) bleibt. Kardan v2 sitzt an seiner Unterkante, also 33,5 mm
  tiefer als der alte Kardan. Gebohrt wird nach der Bohrschablone K2. Der Hebelarm beträgt ≈ 245 mm (Schätzung, wird
  nach dem Bau neu gerechnet). Der Motor schaut unten ≈ 72 mm heraus.

![Kapitel in Bauordnung](img/bauanleitung/plan_ablauf.png)

*Bild: `python docs/bauanleitung/plan_ablauf.py`*

## 1. Gliederung

Die Kapitel folgen der Reihenfolge am Basteltisch. Jedes Kapitel endet mit einem Kasten **Prüfen**, der Messwert und
Grenze nennt und sagt, wo das Ergebnis eingetragen wird (meist `docs/BUILD.md`).

| Nr. | Kapitel | Inhalt | Prüfen | Quelle (übernehmen oder verlinken) |
|---|---|---|---|---|
| 0 | Überblick | Module M1–M4, Trennstellen T1–T4, Winkel, Stapel, Dateien und Befehle; was neu ist gegenüber Stand 2 | – | alt §2.1–2.4 (neu rechnen), Entscheidungen alt §1 kurz |
| 1 | Teile und Werkzeug | Abhaktabellen Kaufen / Drucken / Vorhanden, Werkzeug (Bohrer 2,2 / 3,2 / 3,4, Messschieber, Waage, Gewindeschneiden mit Schraube) | – | [Druckteile-Liste](https://github.com/Jan-Philipp-Munsch/kartonaut/pull/25), alt §3, Kardan v2 §3 |
| 2 | Drucken | Einstellungen je Teil (Kardan v2: 4 Wände, 40 %; Rest: 3 Wände, 25 %), Drucklagen, Reihenfolge: **Kuppler-Proberinge zuerst** | Drucklage im Slicer, Brücken | alt §4, Kardan v2 §5, Druckteile „Drucken“ |
| 3 | Messen und wiegen | Kuppler-Probering, danach `COUPLER_ID` → Scheibe und Schraubring; Servomaße (Messskizze); Rohr A außen; jedes Druckteil wiegen (Tabelle zum Ausfüllen) | passender Ring; Massen gegen das Modell | Kardan v2 §2, Druckteile „Geprüft“ |
| 4 | Rumpf vorbereiten | Längslinie 0°; **Rohr A nach K2** (3 Löcher), alte Kardanlöcher und Servofenster zukleben; Rohr B (S2, S3), Rohr C (S4), Spitze | Löcher fluchten, Linie über den Stoß | alt §5.1, §5.3, §5.4; Kardan v2 §7 |
| 5 | Kardan v2 bauen | Nacharbeit (Gewinde, Lager, Drahtlöcher), Drähte mit Z-Biegung, Servos in Halter und Tasche, Einbaudrehungen | von Hand bis zum Anschlag kippen (±10,5°), nichts streift, Achsen unabhängig | Kardan v2 §6, §8 |
| 6 | Stoß J1 und Kardan in Rohr A | Kuppler J1 in Rohr B, Schraubring, Löcher T1 (bleiben bei h = 110); Kardan von unten einsetzen, Kabelschlaufe Servo B, Schrauben | Kragen liegt an, T1 in allen vier Lagen, Kabel streift nicht | alt §5.2, Kardan v2 §8.11–13 |
| 7 | Avionik-Schlitten | Muttern, Ringschraube, GPS, Akkus, Schalterbrett, Platine, untere Scheibe, LoRa-Wendel, Einbau in Rohr B | Stecker zugänglich durch die Luken, Kabelplan | alt §5.5, Kabelplan alt §7; Platine: [Inbetriebnahme rev B1](../hardware/mainboard/INBETRIEBNAHME_revB1.md), [LoRa-Antenne](Bauanleitung_LoRa_Antenne.md) |
| 8 | Bergung | CO₂-Modul in die Klammern, Schnurkette, Schirm packen, Rohr C, Spitze | Spitze geht leicht, aber nicht von allein | alt §5.6.1–3 |
| 9 | Am Tisch in Betrieb | Servofenster mit dem Stromwächter trimmen (±9° am Kardan), Kennlinie Servo zu Kardan wie in E02, Kalibrierung prüfen | Strom bleibt unter der Grenze, Fenster und Kennlinie in `Config.h` | Kardan v2 §9, [E02](experiments/E02_TVC_Charakterisierung_revB1.md), Werkbank |
| 10 | Wiegen und Schwerpunkt | ganze Rakete wiegen, Schwerpunkt auswiegen, `cad/mass_stand2b.py` neu, `MASS_KG` und `MOMENT_ARM_M` in `Config.h` | gegen das Massenmodell | alt §5.6.4 |
| 11 | Bodentests | CO₂-Ausstoß (dreimal, auch kalt), LoRa-Reichweite bei geschlossener Rakete, GPS während LoRa sendet, Barometer | jeder Test mit Datum in `BUILD.md` §5 | alt §5.6.6–8 |
| 12 | Wartung und Flugvorbereitung | Handgriffe je Ziel, Checkliste am Startplatz | – | alt §6, §6.1 |
| A | Anhang | Kabelplan, Zeichnungen Z1–Z6, Schablonen, offene Punkte | – | alt §7–9 |

## 2. Bilder

| Bild | Stand | Arbeit |
|---|---|---|
| Übersicht Z1, Längsschnitt, Explosion mit Kardan v2 an der Unterkante von Rohr A | **neu** | Kardan v2 in `cad/modular.py` einsetzen (Variante b), `zeichnungen.py` und Blender-Render neu |
| Abwicklung Rohr A (Z2) und Schablone (K2 statt S1-Teil für den Kardan) | **neu** | aus `cad/tools/kardan_v2_bohrschablone.py`, alte Löcher als „zukleben“ markieren |
| Kardan v2: Gesamtbild, Probestücke, Gestänge, Servohalter, Drucklage, Montage, Messskizze | vorhanden (PR #24) | übernehmen |
| Schlitten, Luke B, Avionik, Drucklage Schlitten, CO₂-Klammern, Schablonen S2–S4, Z3–Z6 | vorhanden | übernehmen, Z3–Z6 nur prüfen |
| Druckteile-Übersicht | vorhanden (PR #25) | übernehmen |
| Fotos von Jan je Bauschritt | fehlen | Platzhalter `docs/img/build/JJJJ-MM-TT_<thema>.jpg`, beim Bauen füllen |
| Werkbank beim Servotrimmen | vorhanden | übernehmen |

## 3. Was veraltet ist oder sich widerspricht

| Nr. | Stelle in der alten Anleitung | Problem | Neu |
|---|---|---|---|
| W1 | Kopf, §1.1, §2.1, §3.5, O4 | alter PLA-Kardan mit Schubstangen, „bleibt wie gebaut“ | Kardan v2 aus PETG, gedruckt am 07.12.2026 |
| W2 | §2.2 Winkel | Servofenster bei 207°/336° | Achsen auf 90°/270° (x) und 0°/180° (y), Halter A bei 176,1°, Servo B zur Linie 90° |
| W3 | §2.4 Stapel | Kardanschrauben bei 44, Motor bündig, Gesamtlänge 731 | Drehpunkt bei 8 mm über der Rohrkante, Motor ≈ 72 mm unten heraus, Längen neu |
| W4 | §2.5, §5.6.4 | 705 g, Schwerpunkt 260 mm, Hebelarm 218 mm (alter Kardan) | neu rechnen; Hebelarm ≈ 245 mm |
| W5 | §3.3, §3.5 | Schlitten „druckbar“, Kuppler-Ringe K69.4–69.8, HC-12 als Funk | Schlitten gedruckt; Ringe K69.8/70.0/70.2; LoRa E22 auf der Platine (HC-12 nur noch Tischtests) |
| W6 | §3.4 | Motorrohr und 29→24-Adapter prüfen | Adapter entfällt, Motorrohr v2 mit Quetschrippen |
| W7 | §5.6.5 | Servo-Umrechnung mit einem 10°-Schritt | Stromwächter-Trimmen und Kennlinie wie E02 |
| W8 | Befund 4, Befund 13, O4 | beziehen sich auf den alten Kardan | streichen oder ins Archiv |
| W9 | Prüfstand (`cad/testrig.py`) | Prop-Adapter und Käfigring passen nicht zu Kardan v2 | nicht Teil dieser Anleitung, als offener Punkt |
| W10 | Startrampe, Beine | Motor schaut ≈ 72 mm heraus | Bodenfreiheit prüfen, als offener Punkt |

## 4. Was vor dem Schreiben da sein muss

1. **PR #24 (Kardan v2) und PR #25 (Druckliste) gemergt.** Die neue Anleitung verlinkt deren Dateien und Bilder; sie
   darf nur auf Dateien im selben Branch zeigen.
2. **Kardan v2 im Gesamtmodell** an der Unterkante von Rohr A (`cad/modular.py`, Massenmodell, Kollisionsprüfung).
   Das kann im selben Branch wie die Anleitung geschehen.
3. **Kupplermaß:** Fehlt es noch, beschreibt Kapitel 3 den Probering-Schritt mit allen drei Fällen.
4. **Schalterbrett und CO₂-Modul:** Solange die Teile fehlen, stehen dort Platzhalter mit Verweis auf die offenen
   Punkte.

## 5. Ablage

- Die neue Anleitung **ersetzt `docs/Bauanleitung_Kartonaut1.md`** (Datei und Name bleiben, Stand 3). Stand 2 bleibt
  in der Git-Geschichte.
- PDF wie bisher mit `python docs/bauanleitung/build_pdf.py` → `docs/bauanleitung/Bauanleitung_Kartonaut1.pdf`.
- `docs/Bauanleitung_Kardan_v2.md` (PR #24) geht in Kapitel 2, 3 und 5 auf. Übrig bleibt ein kurzer Verweis; die
  Hintergrundnotiz `docs/Kardan_v2_2026-12-06.md` bleibt.
- Die alten Befunde und Entscheidungen (alt §1) kommen kurz in Kapitel 0, ausführlich in den Anhang.
