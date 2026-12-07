# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Kann ein Schraubenkopf (Ø KOPF) hinter der Rueckwand vom grossen Loch bis ans Schlitzende gleiten,
ohne Rahmen-Waende zu beruehren? Pruefung mit exakter Geometrie (Schnittvolumen)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import build123d as bd  # noqa: E402
import rahmen as R  # noqa: E402

kopf = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
r = R.rahmen().shape
fehler = 0
for sx in (-1, 1):
    x = sx * R.KEY_X
    # Weg des Kopfes: Langloch von grossem Loch bis Schlitzende, 3 mm hoch direkt hinter der Rueckwand
    bahn = bd.Pos(x, R.KEY_Y + R.KEY_WEG / 2, R.Z_AUF - 3) * bd.extrude(
        bd.SlotOverall(R.KEY_WEG + kopf, kopf, rotation=90), 3
    )
    schnitt = r & bahn
    v = schnitt.volume if schnitt is not None and schnitt.solids() else 0.0
    print(f"Schluesselloch x={x:+.0f}: Kopf Ø{kopf} -> Ueberschneidung {v:.3f} mm3")
    fehler += v > 1e-6
print("OK" if not fehler else "KOLLISION")
sys.exit(1 if fehler else 0)
