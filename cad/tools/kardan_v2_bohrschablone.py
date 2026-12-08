"""Kardan v2: 1:1-Bohrschablone für Rohr A (unteres Ende) und Prüfung gegen die Rampenführungen.

    python cad/tools/kardan_v2_bohrschablone.py

Schreibt
  docs/bauanleitung/Kardan_v2_Bohrschablone_1zu1.pdf   Blatt K1 (neues Rohr A) und K2 (altes Rohr A, Kardan an der Unterkante)
  docs/img/bauanleitung/K1_schablone.png, K2_schablone.png

Lochlagen kommen aus cad/kardan_v2.py (Modellwinkel, Höhen), Rohr, Rampenführungen und alte Löcher aus
cad/modular_params.py. Winkel wie in der Kartonaut-Bauanleitung: Längslinie 0° = Kardanschraube des alten Kardans,
von außen gesehen, Spitze oben, wächst der Winkel nach rechts. h zählt ab der Unterkante von Rohr A.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(ROOT / "docs" / "bauanleitung"))
import zeichnungen as Z      # noqa: E402  (setzt MS_CONFIG=erstflug, lädt modular_params als Z.M)
import kardan_v2 as K        # noqa: E402

M = Z.M
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

HEAD_D = 5.5                 # Kopf M3 (Linsen-/Zylinderkopf)


def rocket(phi_model):
    return (phi_model + K.PHI_ROCKET) % 360.0


def holes():
    """Neue Löcher in Rohr A: (Winkel in der Rakete, h über der Unterkante, Text)."""
    h = []
    for phi in (0.0, 180.0):
        h.append((rocket(phi), K.SHAFT_Y_Z - K.EDGE, "Achse x M3×20"))
    for phi in K.SCREW_PHI:
        h.append((rocket(phi), K.SCREW_Z - K.EDGE, "Rahmen M3×8"))
    p0 = K.tube_screw_a()                # Servo B sitzt auf dem Innenrahmen und schwenkt mit: keine Schraube ins Rohr
    h.append((rocket(math.degrees(math.atan2(p0.y, p0.x))), p0.z - K.EDGE, "Servo A M3×8"))
    return h


def ramp_check(hs):
    """Kein Schraubenkopf in einer Rampenführung (Führung ±Z.guide_half(), Kopf ±HEAD_D/2)."""
    head = math.degrees(math.atan(HEAD_D / 2 / (M.TUBE_OD / 2)))
    worst = 99.0
    for phi, _, txt in hs:
        for g in M.RAMP_GUIDE_PHI:
            d = abs((phi - g + 180.0) % 360.0 - 180.0) - Z.guide_half() - head
            worst = min(worst, d)
            assert d > 0.5, f"{txt} bei {phi:.1f}° liegt in der Rampenführung {g}°"
    return worst


def feats(old):
    f = [("hole", phi, h, None, M.SCREW_HOLE_PAPER, txt) for phi, h, txt in holes()]
    if old:
        z0 = M.TUBE_A[0]
        f += [("old", p, M.GIMBAL_SCREW_Z - z0, None, M.SCREW_HOLE_PAPER, "alter Kardan") for p in M.SCREW_PHI]
        f += [("oldwin", p, M.GIMBAL_WINDOW["z"][0] - z0, M.GIMBAL_WINDOW["z"][1] - z0, M.GIMBAL_WINDOW["w"], "altes Servofenster")
              for p in M.servo_window_phi()]
    return f


def main():
    hs = holes()
    margin = ramp_check(hs)
    for phi, h, txt in hs:
        print(f"  {txt:16s} {phi:6.1f}°  h = {h:5.1f} mm")
    print(f"Rampenführungen: kleinster Abstand Kopfrand–Führung {margin:.1f}° ({margin / 360 * M.CIRC_TUBE:.1f} mm)")
    out = ROOT / "docs" / "bauanleitung" / "Kardan_v2_Bohrschablone_1zu1.pdf"
    Z.IMG.mkdir(parents=True, exist_ok=True)
    C = M.CIRC_TUBE
    gh = Z.guide_h(M.TUBE_A)
    with PdfPages(out) as pdf:
        Z.template(pdf, "K1", "Kardan v2: Rohr A neu, Unterkante", C, feats(False), (0.0, 58.0), "unten",
                   "Für ein neu geschnittenes Rohr A. Streifen um das Rohr, rote Kante bündig an die Unterkante, Klebelasche "
                   "überlappen. Die Längslinie 0° ist die Bezugslinie der Rakete: auf das Rohr übertragen und über den Stoß "
                   "nach oben verlängern (Schablone S1 der Kartonaut-Bauanleitung für die Oberkante). Alle Löcher Ø 3,4 mit "
                   "einem scharfen Bohrer oder Locheisen, von außen. In den rosa Streifen liegen später die "
                   "Rampenführungen: dort steht kein Schraubenkopf.", gh)
        Z.template(pdf, "K2", "Kardan v2: altes Rohr A (125 mm), Kardan an die Unterkante", C, feats(True), (0.0, 84.0), "unten",
                   "Für das alte Rohr A, wenn es lang bleibt (Variante b): der neue Kardan sitzt an der Unterkante. Längslinie 0° "
                   "auf eine alte Kardanschraube (grau, h = 44) legen. Die alten Löcher und Fenster bleiben offen oder werden mit "
                   "Klebeband abgedeckt; kein neues Loch liegt auf einem alten. Wird das alte Rohr dagegen gekürzt (Variante a), "
                   "landen die alten Löcher 2,5 mm über den neuen der x-Achse: dafür ein neues Rohr A nehmen (Blatt K1).", gh)
    print(f"geschrieben: {out.relative_to(ROOT)}, {Z.IMG.relative_to(ROOT)}/K1_schablone.png, K2_schablone.png")


if __name__ == "__main__":
    main()
