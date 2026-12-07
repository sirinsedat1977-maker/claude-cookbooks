# Display-Rahmen für Game Boy (DMG-01) und zwei Spielmodule

Tafel mit erhabener Rahmenleiste; Game Boy und Module liegen in flachen Einbettungen
(Game Boy 8 mm, Module 4 mm tief) und bleiben von vorne voll sichtbar. Kleine Klemmrippen
halten sie, Griffmulden helfen beim Herausnehmen. Unten der Schriftzug „Nintendo GAME BOY™“
in blau, schlichte Schrift, hinten zwei Schlüssellöcher, dazu ein Standfuß (15° geneigt).

| Datei | Größe | Hinweis |
|---|---|---|
| `druckdateien/0_passtest.stl` | 2 Ringe, 6 mm hoch | zuerst drucken und anprobieren |
| `druckdateien/1_tafel.stl` | 208 × 208 × 16 mm | Rückseite aufs Bett |
| `druckdateien/1_tafel_schraeg_10grad.stl` | 231 × 234 × 16 mm | Variante: Inhalt 10° gedreht, braucht Bett ≥ 240 mm |
| `druckdateien/H2S_druckplatte_schraeg.3mf` / `_gerade.3mf` | 340 × 320 mm Bett | alle Teile in einem Druck (Bambu Lab H2S) |
| `druckdateien/2_standfuss.stl` | 150 × 85 × 40 mm | wie modelliert |

- PLA, 0,2 mm Schicht, 15–20 % Infill, keine Stützen.
- Zweifarbig: Filamentwechsel bei 15,0 mm Höhe → blauer Schriftzug.
- Wandschrauben: Kopf max. Ø 8 mm, max. 2 mm hoch, Schaft max. 4 mm, ca. 4 mm aus der Wand.
- Maße (Game Boy 90 × 148 × 32 mm, Modul 58 × 65 × 8 mm) vor dem Druck nachmessen.

Modell: `src/gameboy_rahmen.py` (build123d, Parameter oben im Skript). Prüfung:
`checks/schluesselloch.py`. Neu bauen: `cad run src/gameboy_rahmen.py`.
