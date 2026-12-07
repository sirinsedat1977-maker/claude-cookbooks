# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Gleitet ein Schraubenkopf (Durchmesser KOPF, 2 mm hoch) in der Kammer hinter dem Hals vom
Eingangsloch bis ans Schlitzende, ohne die Tafel zu beruehren? Und bleibt ueber der Kammer
genug Material bis zur Vorderseite? Exakte Geometrie."""

import sys
from pathlib import Path

import build123d as bd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import gameboy_rahmen as G  # noqa: E402

kopf = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
schraeg = len(sys.argv) > 2 and sys.argv[2] == "schraeg"
t = (G.tafel_schraeg() if schraeg else G.tafel()).shape
KEY_Y = G.layout(G.DREHUNG if schraeg else 0.0)[4]
fehler = 0
for sx in (-1, 1):
    x = sx * G.KEY_X
    bahn = bd.Pos(x, KEY_Y + G.KEY_WEG / 2, G.KEY_HALS_D) * bd.extrude(
        bd.SlotOverall(G.KEY_WEG + kopf, kopf, rotation=90), 2.0
    )
    schnitt = t & bahn
    v = schnitt.volume if schnitt is not None and schnitt.solids() else 0.0
    print(f"Schluesselloch x={x:+.0f}: Kopf {kopf} mm -> Ueberschneidung {v:.3f} mm3")
    fehler += v > 1e-6

# Materialstaerke ueber dem Dachfirst: Abstand zwischen Kammerdach und Vorderseite
for sx in (-1, 1):
    p = bd.Vector(sx * G.KEY_X, KEY_Y + G.KEY_WEG / 2, G.KEY_DACH)
    deckel = t & bd.Pos(p.X, p.Y, p.Z) * bd.Cylinder(0.05, 40, align=(G.C, G.C, G.MIN))
    dicke = deckel.bounding_box().size.Z if deckel is not None and deckel.solids() else 0.0
    print(f"Material ueber der Kammer bei x={p.X:+.0f}: {dicke:.2f} mm")
    fehler += dicke < 1.5
print("OK" if not fehler else "FEHLER")
sys.exit(1 if fehler else 0)
