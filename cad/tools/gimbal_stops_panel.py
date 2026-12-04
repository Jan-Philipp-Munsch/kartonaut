"""Renders der Anschläge (cad/tools/gimbal_stops.py) zu einer Tafel: Zeile je Kardan, Spalte je Achse und Richtung.

    python cad/tools/gimbal_stops_panel.py <outdir>     # schreibt <outdir>/anschlaege_gebaut_vs_k9.png"""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

D = sys.argv[1]
rows = [("asbuilt", "Gebauter Kardan (Blender-Netze 2025)"), ("k9", "K-9 Gen 2 (STEP v8)")]
cols = [("x", "p", 1), ("x", "m", -1), ("y", "p", 1), ("y", "m", -1)]
fig, axs = plt.subplots(2, 4, figsize=(16, 9.2))
for r, (m, title) in enumerate(rows):
    res = {(d["case"], d["sign"]): d for d in json.load(open(f"{D}/{m}_stops.json", encoding="utf-8"))}
    for c, (ax_, sg, sign) in enumerate(cols):
        a = axs[r, c]
        a.imshow(mpimg.imread(f"{D}/{m}_{ax_}_{sg}.png")[60:740, 60:740])
        a.set_xticks([]); a.set_yticks([])
        for s in a.spines.values():
            s.set_color("#cccccc")
        case = "Innenrahmen um x" if ax_ == "x" else "Motorrohr um y"
        d = res[(case, sign)]
        deg = f"{d['deg']:+.2f}°".replace(".", ",") if d["deg"] is not None else f"> {30 * sign:+d}° (kein Anschlag)"
        who = "\n".join(d["pairs"]) if d["pairs"] else "—"
        a.set_title(f"{case}, {'+' if sign > 0 else '−'}:  {deg}\n{who}", fontsize=9.5, loc="left", color="#191919")
    axs[r, 0].set_ylabel(title, fontsize=11, color="#191919")
fig.suptitle("Wo die Kardane anschlagen (rote Kugeln = erste Berührung, schwarz = Drehpunkt, Blick entlang der Drehachse, Röntgenansicht)",
             fontsize=11.5, x=0.01, ha="left", color="#191919")
fig.text(0.01, 0.01, "Dreieck-gegen-Dreieck-Prüfung in Blender (BVH), 0,25°-Schritte; Lagerstellen an den Wänden zählen nicht. "
         "Nicht modelliert: Servohebel, Drähte/Stangen, Schrauben.\nGebaut: W5652H als Quader aus cad/modular_params.py, Rohr A Ø 72,6 innen, "
         "Adapter Ø 29 unter dem Motorrohr. K-9: ohne Rumpfrohr (Außen-Ø 76 passt nicht in 72,6).", fontsize=8, color="#666666")
fig.tight_layout(rect=(0, 0.05, 1, 0.96))
fig.savefig(f"{D}/anschlaege_gebaut_vs_k9.png", dpi=110)
