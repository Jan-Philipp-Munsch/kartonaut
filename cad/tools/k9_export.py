"""K-9-STEP: jedes Teil einzeln als STL in Baugruppenlage (y oben) für cad/tools/gimbal_stops.py.

    python cad/tools/k9_export.py <TVc_Gimbal_v8.step> <ausgabeordner>

Die Datei stammt aus "K-9 TVC Gimbal Gen 2" von CanineRocketTechnologies (Thingiverse 4593287, CC BY-NC) und liegt
nicht im Repo. Die Indizes der Körper gelten für TVc_Gimbal_v8.step (10 Körper)."""
import sys
import cadquery as cq

step, out = sys.argv[1], sys.argv[2]
S = cq.importers.importStep(step).solids().vals()
names = {9: "outer", 8: "base", 6: "inner", 7: "motortube", 0: "servo_inner", 1: "drive_inner", 2: "horn_inner",
         3: "servo_outer", 4: "drive_outer", 5: "horn_outer"}
for i, n in names.items():
    cq.exporters.export(cq.Workplane().add(S[i]), f"{out}/k9_{n}.stl", tolerance=0.05, angularTolerance=0.1)
    print("ok", n)
