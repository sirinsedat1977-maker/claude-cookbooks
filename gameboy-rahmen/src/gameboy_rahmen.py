# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Display-Rahmen fuer einen Game Boy (DMG-01) und zwei Spielmodule.

Eine Tafel mit erhabener Rahmenleiste. Game Boy und Module liegen in flachen Einbettungen und
bleiben von vorne voll sichtbar. Kleine Klemmrippen in den Taschen halten sie, Griffmulden helfen
beim Herausnehmen. Unten ein schlichter Schriftzug, hinten zwei Schluesselloecher, dazu ein
Standfuss und Passtest-Ringe. Game Boy und Module sind nur schlichte Platzhalter-Koerper.

Jedes Druckteil ist so modelliert, wie es auf dem Druckbett liegt (Tafel: Rueckseite unten).
Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""

import math
from pathlib import Path

import build123d as bd
from cad import model

# --- Game Boy (DMG-01): ca. 90 x 148 x 32 mm ---------------------------------------------
GB_B = model.param("gameboy_breite", 90.0, min=80, max=100, unit="mm")
GB_H = model.param("gameboy_hoehe", 148.0, min=130, max=160, unit="mm")
GB_T = model.param("gameboy_dicke", 32.0, min=25, max=40, unit="mm")
GB_ECKE = model.param("gameboy_ecke_unten_rechts", 18.0, min=5, max=30, unit="mm")
GB_R = 3.0  # die drei anderen Ecken

# --- Spielmodul: ca. 58 x 65 x 8 mm --------------------------------------------------------
MOD_B = model.param("modul_breite", 58.0, min=50, max=65, unit="mm")
MOD_H = model.param("modul_hoehe", 65.0, min=55, max=75, unit="mm")
MOD_T = model.param("modul_dicke", 8.0, min=5, max=12, unit="mm")
MOD_R = 2.0

# --- Passung -------------------------------------------------------------------------------
SPIEL = model.param("spiel", 0.4, min=0.1, max=1.5, unit="mm")  # Luft je Seite
KLEMM = model.param("klemm_uebermass", 0.2, min=0, max=0.6, unit="mm")  # Rippen greifen so weit
GB_TIEFE = model.param("gameboy_einbettung", 8.0, min=4, max=14, unit="mm")
MOD_TIEFE = model.param("modul_einbettung", 4.0, min=2, max=7, unit="mm")
DREHUNG = model.param("drehung_schraeg", 10.0, min=0, max=30, unit="deg")  # Variante
NEIGUNG = model.param("neigung", 15.0, min=0, max=25, unit="deg")

# --- Tafel ---------------------------------------------------------------------------------
BODEN = 3.0  # Material unter der Game-Boy-Tasche
RAND_HOCH = 4.0  # so weit steht die Rahmenleiste ueber den Hintergrund
LUECKE = 16.0  # zwischen Game Boy und Modulen
PAD = 10.0  # Hintergrund rund um den Inhalt
RAND = 12.0  # Rahmenleiste oben, links, rechts
RAND_U = 28.0  # Rahmenleiste unten (mit Schriftzug)
ECKE_AUSSEN = 8.0
FASE_LEISTE = 3.0  # Schraege an der Innenkante der Rahmenleiste
FASE_AUSSEN = 1.5
FASE_TASCHE = 0.8
# (Text, Groesse, Buchstabenabstand, Abstand davor, Hoehenversatz)
SCHRIFT_TEILE = [
    ("Nintendo", 9.5, 1.3, 0.0, 0.0),
    ("GAME BOY", 12.0, 1.4, 3.5, 0.0),
    ("TM", 6.0, 1.2, 1.4, 0.0),
]
SCHRIFT_HOCH = 1.0
SCHRIFT_FETT = 0.2  # Buchstaben je Seite so viel dicker
SCHRIFT_DATEI = Path("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")

# --- abgeleitete Masse ---------------------------------------------------------------------
Z_BG = BODEN + GB_TIEFE  # Hintergrund-Oberflaeche
Z_RAND = Z_BG + RAND_HOCH  # Oberkante Rahmenleiste
INHALT_B = GB_B + LUECKE + MOD_B
W = INHALT_B + 2 * PAD + 2 * RAND
H = GB_H + 2 * PAD + RAND + RAND_U
Y_MITTE = (RAND_U - RAND) / 2  # Mitte des Hintergrundfelds
GB_X = -INHALT_B / 2 + GB_B / 2
GB_Y = Y_MITTE
MOD_X = INHALT_B / 2 - MOD_B / 2
MOD_YS = (Y_MITTE + (GB_H - MOD_H) / 2, Y_MITTE - (GB_H - MOD_H) / 2)  # oben, unten
GRIFF_GB = 8.0  # Radius der Griffmulden
GRIFF_MOD = 7.0
SCHRIFT_Y = -H / 2 + RAND_U / 2

# Schluesselloecher (Rueckseite): Kopf Durchgang, Hals 2,5 mm, Kammer mit 45-Grad-Dach
KEY_X = 60.0
KEY_KOPF = 9.0
KEY_HALS_B = 4.5
KEY_HALS_D = 2.5
KEY_KAMMER = 2.0  # senkrechter Teil der Kammer ueber dem Hals
KEY_WEG = 6.0
KEY_DACH = KEY_HALS_D + KEY_KAMMER + KEY_KOPF / 2  # hoechster Punkt der Kammer

# Standfuss
FUSS_L = 150.0
FUSS_T = 85.0
FUSS_BODEN = 4.0
FUSS_LIPPE = 6.0
FUSS_STUETZE = 40.0
FUSS_VORN = 6.0
NUT_SPIEL = 0.3
NUT_B = Z_RAND + 2 * NUT_SPIEL

C, MIN = bd.Align.CENTER, bd.Align.MIN


def layout(drehung):
    """Masse der Tafel, wenn der Inhalt (Game Boy + Module) um 'drehung' Grad gedreht ist
    (positiv = oben nach links). Gibt Breite, Hoehe, Inhaltsgroesse und Schluesselloch-Hoehe."""
    a = math.radians(drehung)
    bw = INHALT_B * math.cos(a) + GB_H * math.sin(a)
    bh = GB_H * math.cos(a) + INHALT_B * math.sin(a)
    w = bw + 2 * PAD + 2 * RAND
    h = bh + 2 * PAD + RAND + RAND_U
    key_y = Y_MITTE + bh / 2 + SPIEL + 1.5 + KEY_KOPF / 2
    return w, h, bw, bh, key_y


def platz(drehung, x, y):
    """Lage eines Teils mit Mitte (x, y) im ungedrehten Inhalt, nach der Drehung."""
    return bd.Pos(0, Y_MITTE, 0) * bd.Rot(0, 0, drehung) * bd.Pos(x, y - Y_MITTE, 0)


KEY_Y = layout(0)[4]


def _pla():
    from bd_materials import plastics
    from bd_materials.processes import fdm

    return plastics.pla(process=fdm(layer_height_mm=0.2))


def _ecken_runden(koerper, radien):
    """Senkrechte Kanten runden: radien = {(sx, sy): r} fuer die vier Ecken."""
    bb = koerper.bounding_box()
    mx, my = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    for (sx, sy), r in radien.items():
        kante = [
            e
            for e in koerper.edges().filter_by(bd.Axis.Z)
            if (e.center().X - mx) * sx > 0 and (e.center().Y - my) * sy > 0
        ]
        koerper = koerper.fillet(r, kante)
    return koerper


def gb_form(b, h, z0, z1, extra=0.0):
    """Umriss des Game Boy (grosse Rundung unten rechts), um 'extra' aufgeweitet."""
    k = bd.Pos(0, 0, z0) * bd.Box(b + 2 * extra, h + 2 * extra, z1 - z0, align=(C, C, MIN))
    r = GB_R + extra
    return _ecken_runden(k, {(1, -1): GB_ECKE + extra, (-1, -1): r, (-1, 1): r, (1, 1): r})


def mod_form(b, h, z0, z1, extra=0.0):
    k = bd.Pos(0, 0, z0) * bd.Box(b + 2 * extra, h + 2 * extra, z1 - z0, align=(C, C, MIN))
    r = MOD_R + extra
    return _ecken_runden(k, {(1, -1): r, (-1, -1): r, (-1, 1): r, (1, 1): r})


def _rippe(x, y, z0, z1):
    """Klemmrippe: steht SPIEL + KLEMM aus der Taschenwand (Zylinder r=0,8)."""
    return bd.Pos(x, y, z0) * bd.Cylinder(0.8, z1 - z0, align=(C, C, MIN))


def gb_rippen(z0, z1):
    """Rippen der Game-Boy-Tasche, relativ zur Taschenmitte."""
    a = 0.8 - (SPIEL + KLEMM)  # Rippenmitte liegt so weit hinter der Taschenwand
    xr, yo = GB_B / 2 + SPIEL + a, GB_H / 2 + SPIEL + a
    punkte = [
        (-25, yo),
        (25, yo),  # oben
        (-25, -yo),
        (7, -yo),  # unten (nicht in der grossen Rundung)
        (-xr, 40),
        (-xr, -40),  # links
        (xr, 45),
        (xr, -40),  # rechts (Griffmulde in der Mitte)
    ]
    return [_rippe(x, y, z0, z1) for x, y in punkte]


def mod_rippen(z0, z1):
    a = 0.8 - (SPIEL + KLEMM)
    xr, yo = MOD_B / 2 + SPIEL + a, MOD_H / 2 + SPIEL + a
    punkte = [(0, yo), (0, -yo), (-xr, 22), (-xr, -22), (xr, 20), (xr, -20)]
    return [_rippe(x, y, z0, z1) for x, y in punkte]


def _schluesselloch(x, key_y=None):
    """Hohlraum eines Schluessellochs, von der Rueckseite (z=0) aus."""
    KEY_Y = layout(0)[4] if key_y is None else key_y  # noqa: N806
    teile = []
    for y, durch in ((KEY_Y, True), (KEY_Y + KEY_WEG, False)):
        z_unten = -0.5 if durch else KEY_HALS_D
        teile.append(
            bd.Pos(x, y, z_unten)
            * bd.Cylinder(KEY_KOPF / 2, KEY_HALS_D + KEY_KAMMER - z_unten, align=(C, C, MIN))
        )
        teile.append(
            bd.Pos(x, y, KEY_HALS_D + KEY_KAMMER)
            * bd.Cone(KEY_KOPF / 2, 0, KEY_KOPF / 2, align=(C, C, MIN))
        )
    # Kammer zwischen beiden Loechern mit Satteldach
    k = KEY_KOPF / 2
    z1 = KEY_HALS_D + KEY_KAMMER
    profil = bd.Plane.XZ * bd.Polygon(
        (-k, KEY_HALS_D), (k, KEY_HALS_D), (k, z1), (0, z1 + k), (-k, z1), align=None
    )
    kammer = bd.extrude(profil, KEY_WEG, dir=(0, 1, 0))
    teile.append(bd.Pos(x, KEY_Y, 0) * kammer)
    # Hals: schmaler Schlitz durch die Rueckwand
    teile.append(
        bd.Pos(x, KEY_Y + KEY_WEG / 2, -0.5)
        * bd.Box(KEY_HALS_B, KEY_WEG, KEY_HALS_D + 1, align=(C, C, MIN))
    )
    teile.append(
        bd.Pos(x, KEY_Y + KEY_WEG, -0.5)
        * bd.Cylinder(KEY_HALS_B / 2, KEY_HALS_D + 1, align=(C, C, MIN))
    )
    return teile


def _wort(text, groesse, sperrung, kw):
    """Buchstaben einzeln setzen (Unterkante auf y=0); gibt Glyphen und Breite zurueck."""
    zeichen, x = [], 0.0
    for ch in text:
        if ch == " ":
            x += groesse / 2
            continue
        g = bd.Text(ch, groesse, align=(bd.Align.MIN, bd.Align.MIN), **kw)
        g = bd.offset(g, SCHRIFT_FETT)  # Striche druckbar dick machen
        bb = g.bounding_box()
        zeichen.append(bd.Pos(x - bb.min.X, -bb.min.Y, 0) * g)
        x += bb.size.X + sperrung
    return zeichen, x - sperrung


def _schriftzug(schrift_y=SCHRIFT_Y):
    """Schriftzug in neutraler Schrift: kleines Wort, grosses Wort, hochgestelltes kleines TM.
    Jeder Buchstabe einzeln gesetzt, damit nichts zusammenlaeuft."""
    if SCHRIFT_DATEI.exists():
        kw = {"font_path": str(SCHRIFT_DATEI)}
    else:
        kw = {"font_style": bd.FontStyle.BOLD}
    teile, x = [], 0.0
    for text, groesse, sperrung, abstand, hoch in SCHRIFT_TEILE:
        x += abstand
        glyphen, breite = _wort(text, groesse, sperrung, kw)
        teile += [bd.Pos(x, hoch, 0) * g for g in glyphen]
        x += breite
    y0 = schrift_y - SCHRIFT_TEILE[1][1] * 0.36
    return [bd.Pos(-x / 2, y0, Z_RAND) * bd.extrude(g, SCHRIFT_HOCH) for g in teile]


def tafel_bauen(drehung, name):
    """Die Tafel; der Inhalt um 'drehung' Grad gedreht (0 = Original)."""
    from cad.build123d import paint

    W, H, _, bh, key_y = layout(drehung)  # noqa: N806

    t = bd.extrude(bd.RectangleRounded(W, H, ECKE_AUSSEN), Z_RAND)
    t = t.chamfer(FASE_AUSSEN, None, t.edges().group_by(bd.Axis.Z)[-1])
    t = t.chamfer(0.5, None, t.edges().group_by(bd.Axis.Z)[0])  # gegen Elefantenfuss

    # Hintergrundfeld absenken, Innenkante der Leiste abschraegen
    feld_b, feld_h = W - 2 * RAND, H - RAND - RAND_U
    feld = bd.Pos(0, Y_MITTE, Z_BG) * bd.extrude(
        bd.RectangleRounded(feld_b, feld_h, 3), RAND_HOCH + 1
    )
    t = t - feld
    innen = [
        e
        for e in t.edges()
        if abs(e.center().Z - Z_RAND) < 1e-6
        and abs(e.center().X) < feld_b / 2 + 0.01
        and abs(e.center().Y - Y_MITTE) < feld_h / 2 + 0.01
    ]
    t = t.chamfer(FASE_LEISTE, None, innen)

    # Einbettungen und Griffmulden
    z_gb, z_mod = Z_BG - GB_TIEFE, Z_BG - MOD_TIEFE
    schnitte = [platz(drehung, GB_X, GB_Y) * gb_form(GB_B, GB_H, z_gb, Z_BG + 1, SPIEL)]
    schnitte.append(
        platz(drehung, GB_X, GB_Y)
        * bd.Pos(GB_B / 2 + SPIEL, 0, z_gb)
        * bd.Cylinder(GRIFF_GB, GB_TIEFE + 1, align=(C, C, MIN))
    )
    for y in MOD_YS:
        schnitte.append(platz(drehung, MOD_X, y) * mod_form(MOD_B, MOD_H, z_mod, Z_BG + 1, SPIEL))
        schnitte.append(
            platz(drehung, MOD_X, y)
            * bd.Pos(-MOD_B / 2 - SPIEL, 0, z_mod)
            * bd.Cylinder(GRIFF_MOD, MOD_TIEFE + 1, align=(C, C, MIN))
        )
    for sx in (-1, 1):
        schnitte += _schluesselloch(sx * KEY_X, key_y)
    t = t - schnitte

    # feine Fase an allen Taschenkanten
    kanten = [
        e
        for e in t.edges()
        if abs(e.center().Z - Z_BG) < 1e-6
        and abs(e.center().X) < feld_b / 2 - 1
        and abs(e.center().Y - Y_MITTE) < feld_h / 2 - 1
    ]
    t = t.chamfer(FASE_TASCHE, None, kanten)

    # Klemmrippen (enden unter der Fase), Schriftzug
    for r in gb_rippen(z_gb, Z_BG - FASE_TASCHE - 0.2):
        t = t + platz(drehung, GB_X, GB_Y) * r
    for y in MOD_YS:
        for r in mod_rippen(z_mod, Z_BG - FASE_TASCHE - 0.2):
            t = t + platz(drehung, MOD_X, y) * r
    for z in _schriftzug(-H / 2 + RAND_U / 2):
        t = t + z

    bb = t.bounding_box()
    assert abs(bb.size.X - W) < 0.01 and abs(bb.size.Y - H) < 0.01
    assert Z_BG - KEY_DACH >= 1.5, "zu wenig Material ueber den Schluesselloechern"
    assert key_y - KEY_KOPF / 2 > Y_MITTE + bh / 2 + SPIEL, "Schluesselloch unter der Tasche"

    t.label = name
    t.material = _pla()
    t.color = "#232428"
    schrift = [f for f in t.faces() if f.center().Z > Z_RAND + 0.01]
    paint(t, schrift, "#2e3a8f")  # Blau
    return t


@model
def tafel():
    return tafel_bauen(0.0, "tafel")


@model
def tafel_schraeg():
    return tafel_bauen(DREHUNG, "tafel_schraeg")


def _fuss_punkte():
    """Seitenprofil des Standfusses in (y, z): y nach hinten, z nach oben."""
    a = math.radians(NEIGUNG)
    c, s = math.cos(a), math.sin(a)
    z_f = FUSS_BODEN + NUT_B * s
    f = (FUSS_VORN, z_f)
    b = (FUSS_VORN + NUT_B * c, FUSS_BODEN)
    lippe_z = z_f + FUSS_LIPPE
    fl = (f[0] + (FUSS_LIPPE / c) * s, lippe_z)
    t = (FUSS_STUETZE - FUSS_BODEN) / c
    bt = (b[0] + t * s, FUSS_STUETZE)
    pts = [(0.0, 0.0), (FUSS_T, 0.0), (FUSS_T, 5.0), (bt[0] + 10.0, FUSS_STUETZE), bt, b, f, fl]
    return pts + [(0.0, lippe_z)], f


@model
def standfuss():
    punkte, _ = _fuss_punkte()
    profil = bd.Plane.YZ * bd.Polygon(*punkte, align=None)
    fuss = bd.extrude(profil, FUSS_L / 2, both=True)
    ecken = [
        e
        for e in fuss.edges().filter_by(bd.Axis.Z)
        if e.center().Y < 0.01 or e.center().Y > FUSS_T - 0.01
    ]
    fuss = fuss.fillet(4.0, ecken)
    fuss.label = "standfuss"
    fuss.material = _pla()
    fuss.color = "#232428"
    return fuss


@model
def passtest():
    """Zwei duenne Ringe mit Taschenumriss und Rippen: vorher anprobieren, spart Filament."""
    h, wand = 6.0, 2.0
    gb = gb_form(GB_B, GB_H, 0, h, SPIEL + wand) - gb_form(GB_B, GB_H, -1, h + 1, SPIEL)
    for r in gb_rippen(0, h):
        gb = gb + r
    mod = mod_form(MOD_B, MOD_H, 0, h, SPIEL + wand) - mod_form(MOD_B, MOD_H, -1, h + 1, SPIEL)
    for r in mod_rippen(0, h):
        mod = mod + r
    gb = bd.Pos(-40, 0, 0) * gb
    mod = bd.Pos(50, 0, 0) * mod
    gb.label, mod.label = "passtest_gameboy", "passtest_modul"
    for p in (gb, mod):
        p.material = _pla()
        p.color = "#232428"
    return bd.Compound(children=[gb, mod], label="passtest")


@model
def gameboy_platzhalter():
    """Schlichter Koerper mit den Aussenmassen - nur zum Pruefen der Passung."""
    k = gb_form(GB_B, GB_H, 0, GB_T)
    k.label = "gameboy_platzhalter"
    k.color = "#c9c7bf"
    return k


@model
def modul_platzhalter():
    k = mod_form(MOD_B, MOD_H, 0, MOD_T)
    k.label = "modul_platzhalter"
    k.color = "#8c8c8a"
    return k


def _bestueckt(drehung=0.0):
    """Tafel mit Game Boy und zwei Modulen, in Tafel-Koordinaten."""
    t = (tafel_schraeg() if drehung else tafel()).shape
    g = platz(drehung, GB_X, GB_Y) * bd.Pos(0, 0, Z_BG - GB_TIEFE) * gameboy_platzhalter().shape
    m = modul_platzhalter().shape
    m1 = platz(drehung, MOD_X, MOD_YS[0]) * bd.Pos(0, 0, Z_BG - MOD_TIEFE) * m
    m2 = platz(drehung, MOD_X, MOD_YS[1]) * bd.Pos(0, 0, Z_BG - MOD_TIEFE) * m
    t.label, g.label, m1.label, m2.label = "tafel", "gameboy", "modul_oben", "modul_unten"
    return [t, g, m1, m2]


def _aufrecht(drehung=0.0):
    """Tafel aufrichten: Front nach -Y, oben = +Z, vordere Unterkante auf der X-Achse."""
    return bd.Pos(0, Z_RAND, layout(drehung)[1] / 2) * bd.Rot(90, 0, 0)


@model
def an_der_wand():
    teile = []
    for t in _bestueckt():
        p = _aufrecht() * t
        p.label = t.label
        teile.append(p)
    return bd.Compound(children=teile, label="an_der_wand")


def _im_standfuss(drehung, name):
    a = math.radians(NEIGUNG)
    _, f = _fuss_punkte()
    y0 = f[0] + NUT_SPIEL * math.cos(a)
    z0 = f[1] - NUT_SPIEL * math.sin(a)
    lage = bd.Pos(0, y0, z0) * bd.Rot(-NEIGUNG, 0, 0) * _aufrecht(drehung)
    teile = []
    for t in _bestueckt(drehung):
        p = lage * t
        p.label = t.label
        teile.append(p)
    fuss = standfuss().shape
    fuss.label = "standfuss"
    teile.append(fuss)
    return bd.Compound(children=teile, label=name)


@model
def im_standfuss():
    return _im_standfuss(0.0, "im_standfuss")


@model
def im_standfuss_schraeg():
    return _im_standfuss(DREHUNG, "im_standfuss_schraeg")


# --- Druckplatte Bambu Lab H2S (340 x 320 mm): alle Teile in einem Druck ------------------
BETT_X, BETT_Y = 340.0, 320.0
BETT_RAND = 3.0  # Abstand zum Bettrand
TEIL_ABSTAND = 4.0  # Abstand zwischen den Teilen


def _an(shape, x0, y0):
    """Teil so verschieben, dass seine Bounding-Box links unten bei (x0, y0) liegt."""
    bb = shape.bounding_box()
    return bd.Pos(x0 - bb.min.X, y0 - bb.min.Y, -bb.min.Z) * shape


def _druckplatte(drehung, name):
    """Tafel links unten; rechts daneben Standfuss und Game-Boy-Passring uebereinander;
    Modul-Passring ueber der Tafel. Koordinaten: Bett von (0, 0) bis (BETT_X, BETT_Y)."""
    r, d = BETT_RAND, TEIL_ABSTAND
    t = (tafel_schraeg() if drehung else tafel()).shape
    tb = t.bounding_box()
    teile = [("tafel", _an(t, r, r))]
    x_rechts = r + tb.size.X + d
    fuss = bd.Rot(0, 0, 90) * standfuss().shape
    teile.append(("standfuss", _an(fuss, x_rechts, r)))
    ringe = {c.label: c for c in passtest().shape.children}
    fb = fuss.bounding_box()
    teile.append(("passtest_gameboy", _an(ringe["passtest_gameboy"], x_rechts, r + fb.size.Y + d)))
    teile.append(("passtest_modul", _an(ringe["passtest_modul"], r, r + tb.size.Y + d)))
    kinder = []
    for label, teil in teile:
        teil.label = label
        kinder.append(teil)
        bb = teil.bounding_box()
        assert bb.min.X >= 0 and bb.min.Y >= 0, label
        assert bb.max.X <= BETT_X and bb.max.Y <= BETT_Y, f"{label} ragt ueber das Bett"
    return bd.Compound(children=kinder, label=name)


@model
def druckplatte_h2s_schraeg():
    return _druckplatte(DREHUNG, "druckplatte_h2s_schraeg")


@model
def druckplatte_h2s_gerade():
    return _druckplatte(0.0, "druckplatte_h2s_gerade")


if __name__ == "__main__":
    tafel()
    standfuss()
    passtest()
    gameboy_platzhalter()
    modul_platzhalter()
    an_der_wand()
    im_standfuss()
    tafel_schraeg()
    im_standfuss_schraeg()
    druckplatte_h2s_schraeg()
    druckplatte_h2s_gerade()
