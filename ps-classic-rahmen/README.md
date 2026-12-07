# Bilderrahmen für die PlayStation Classic

3D-druckbarer Schaukasten-Rahmen für die PlayStation Classic, zum Aufhängen oder Hinstellen.

| Datei | Größe | Druckausrichtung |
|---|---|---|
| `druckdateien/1_rahmen.stl` | 190 × 146 × 41,5 mm | Vorderseite aufs Bett |
| `druckdateien/2_rueckwand.stl` | 183,5 × 139,5 × 4 mm | Innenseite aufs Bett |
| `druckdateien/3_standfuss.stl` | 130 × 95 × 36 mm | wie modelliert |

- PLA, 0,2 mm Schicht, 15–20 % Infill, keine Stützen.
- 4× Senkkopfschraube 3 × 12 mm für die Rückwand.
- Wandschrauben: Kopf max. Ø 8 mm, Schaft max. 4 mm, ca. 6 mm aus der Wand.
- Konsolenmaße laut Hersteller 149 × 105 × 33 mm, 0,5 mm Spiel – vor dem Druck nachmessen.

Modell: `src/rahmen.py` (build123d, Parameter oben im Skript), Prüfung: `checks/schluesselloch.py`.
Neu bauen: `cad run src/rahmen.py`.
