# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Bilderrahmen (Schaukasten) fuer die PlayStation Classic.

Drei Druckteile, jedes so modelliert, wie es auf dem Druckbett liegt:
  rahmen     - Vorderseite nach unten; Konsole wird von hinten eingelegt
  rueckwand  - Innenseite nach unten; 2 Schluesselloecher zum Aufhaengen, 4 Schrauben
  standfuss  - zum Hinstellen, Rahmen steht leicht nach hinten geneigt darin

Die Konsole selbst ist nur als schlichter Platzhalter-Quader (Aussenmasse) dargestellt.

Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""

import math

import build123d as bd
from cad import model

# --- Konsole (Aussenmasse lt. Hersteller: 149 x 105 x 33 mm) -----------------------------
KONSOLE_B = model.param("konsole_breite", 149.0, min=120, max=180, unit="mm")
KONSOLE_T = model.param("konsole_tiefe", 105.0, min=80, max=140, unit="mm")
KONSOLE_H = model.param("konsole_hoehe", 33.0, min=20, max=50, unit="mm")

# --- Rahmen ------------------------------------------------------------------------------
SPIEL = model.param("spiel", 0.5, min=0.1, max=2, unit="mm")  # Luft um die Konsole
RAND = model.param("rand", 20.0, min=18, max=40, unit="mm")  # Rahmenbreite neben der Konsole
LIPPE = model.param("lippe", 3.0, min=1.5, max=8, unit="mm")  # so weit greift der Rahmen ueber
NEIGUNG = model.param("neigung", 10.0, min=0, max=20, unit="deg")  # Neigung im Standfuss

FRONT = 4.0  # Dicke der Frontblende
WAND_A = 3.0  # Aussenwand
WAND_I = 2.0  # Innenwand um das Konsolenfach
RUECK = 4.0  # Dicke der Rueckwand
PASS_RW = 0.25  # Luft der Rueckwand im Rahmen, je Seite
ECKE_R = 5.0  # Radius der Aussenecken
FASE_AUSSEN = 1.5
FASE_FENSTER = 2.0
SCHRAUBE_VORBOHR = 2.5  # fuer M3- oder 3-mm-Blechschrauben
SCHRAUBE_DURCH = 3.4
SENKUNG_D = 6.5

# --- abgeleitete Masse --------------------------------------------------------------------
PW = KONSOLE_B + 2 * SPIEL  # Konsolenfach
PH = KONSOLE_T + 2 * SPIEL
W = PW + 2 * RAND  # Rahmen aussen
H = PH + 2 * RAND
Z_AUF = FRONT + KONSOLE_H + SPIEL  # hier liegt die Rueckwand auf
D = Z_AUF + RUECK  # Rahmentiefe gesamt
FW = KONSOLE_B - 2 * LIPPE  # Sichtfenster
FH = KONSOLE_T - 2 * LIPPE
HOHL = RAND - WAND_I - WAND_A  # Hohlraum zwischen Innen- und Aussenwand
XC = PW / 2 + WAND_I + HOHL / 2  # Mitte des Hohlraums (Schrauben, Rippen)
YC = PH / 2 + WAND_I + HOHL / 2
RW_B = W - 2 * WAND_A - 2 * PASS_RW
RW_H = H - 2 * WAND_A - 2 * PASS_RW

# Schluesselloecher: grosses Loch fuer den Schraubenkopf, Schlitz darueber
KEY_X = 55.0
KEY_KOPF = 9.0
KEY_SCHLITZ = 4.5
KEY_WEG = 5.0
KEY_Y = PH / 2 + WAND_I + 0.5 + KEY_KOPF / 2  # unteres (grosses) Loch

# Standfuss
FUSS_L = 130.0  # Breite des Standfusses
FUSS_T = 95.0  # Tiefe nach hinten
FUSS_BODEN = 4.0  # Material unter der hinteren Nutkante
FUSS_LIPPE = 6.0  # wie hoch die vordere Lippe ueber die Rahmenunterkante reicht
FUSS_STUETZE = 36.0  # Hoehe der hinteren Stuetze
FUSS_VORN = 6.0  # Dicke der vorderen Lippe am Nutgrund
NUT_SPIEL = 0.3  # Luft in der Nut, je Seite
NUT_B = D + 2 * NUT_SPIEL


def _pla():
    from bd_materials import plastics
    from bd_materials.processes import fdm

    return plastics.pla(process=fdm(layer_height_mm=0.2))


def _rechteck(b, h, r=0.0):
    return bd.RectangleRounded(b, h, r) if r > 0 else bd.Rectangle(b, h)


def _platte(b, h, z0, z1, r=0.0):
    """Ein Rechteck (optional mit runden Ecken) von z0 bis z1."""
    return bd.Pos(0, 0, z0) * bd.extrude(_rechteck(b, h, r), z1 - z0)


@model
def rahmen():
    # Grundkoerper mit Fase an der Vorderkante (liegt auf dem Druckbett)
    koerper = bd.extrude(bd.RectangleRounded(W, H, ECKE_R), D)
    vorne = koerper.edges().group_by(bd.Axis.Z)[0]
    koerper = koerper.chamfer(FASE_AUSSEN, None, vorne)

    # Alles innerhalb der Aussenwand oberhalb der Frontblende ausraeumen, Fenster schneiden
    innen = _platte(W - 2 * WAND_A, H - 2 * WAND_A, FRONT, D + 1, ECKE_R - WAND_A)
    fenster = _platte(FW, FH, -1, FRONT + 1, 2.0)
    koerper = koerper - [innen, fenster]

    # Innenwand ums Konsolenfach, Eckbloecke fuer die Schrauben, Rippen
    z0, z1 = FRONT - 0.5, Z_AUF
    innenwand = _platte(PW + 2 * WAND_I, PH + 2 * WAND_I, z0, z1) - _platte(
        PW, PH, z0 - 1, z1 + 1, 1.5
    )
    teile = [innenwand]
    for sx in (-1, 1):
        for sy in (-1, 1):
            teile.append(bd.Pos(sx * XC, sy * YC, 0) * _platte(HOHL + 1, HOHL + 1, z0, z1))
    for s in (-1, 1):
        teile.append(bd.Pos(0, s * YC, 0) * _platte(WAND_I, HOHL + 1, z0, z1))
        teile.append(bd.Pos(s * XC, 0, 0) * _platte(HOHL + 1, WAND_I, z0, z1))
    for t in teile:
        koerper = koerper + t

    # Vorbohrungen fuer die Rueckwand-Schrauben
    bohr = [
        bd.Pos(sx * XC, sy * YC, Z_AUF - 14)
        * bd.Cylinder(
            SCHRAUBE_VORBOHR / 2, 15, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    koerper = koerper - bohr

    # 45-Grad-Fase an der Fensterkante (druckt ohne Stuetzen)
    fenster_kanten = [
        e
        for e in koerper.edges()
        if abs(e.center().Z) < 1e-6
        and abs(e.center().X) <= FW / 2 + 0.01
        and abs(e.center().Y) <= FH / 2 + 0.01
    ]
    koerper = koerper.chamfer(FASE_FENSTER, None, fenster_kanten)

    bb = koerper.bounding_box()
    assert abs(bb.size.X - W) < 0.01 and abs(bb.size.Y - H) < 0.01 and abs(bb.size.Z - D) < 0.01
    assert HOHL >= 13, "Rand zu schmal fuer die Schluesselloecher"

    koerper.label = "rahmen"
    koerper.material = _pla()
    koerper.color = "#26272b"
    return koerper


@model
def rueckwand():
    platte = bd.extrude(bd.RectangleRounded(RW_B, RW_H, ECKE_R - WAND_A - PASS_RW), RUECK)

    schnitte = []
    # Senkkopf-Schraubenloecher ueber den Eckbloecken (Senkung oben = Aussenseite)
    senk_h = (SENKUNG_D - SCHRAUBE_DURCH) / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = bd.Pos(sx * XC, sy * YC, 0)
            schnitte.append(
                p
                * bd.Pos(0, 0, -1)
                * bd.Cylinder(
                    SCHRAUBE_DURCH / 2,
                    RUECK + 2,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            schnitte.append(
                p
                * bd.Pos(0, 0, RUECK - senk_h)
                * bd.Cone(
                    SCHRAUBE_DURCH / 2,
                    SENKUNG_D / 2,
                    senk_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            schnitte.append(
                p
                * bd.Pos(0, 0, RUECK)
                * bd.Cylinder(
                    SENKUNG_D / 2, 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
            )

    # Schluesselloecher: Kopf ins grosse Loch, Rahmen absenken -> Schraube sitzt im Schlitz
    for sx in (-1, 1):
        x = sx * KEY_X
        schnitte.append(
            bd.Pos(x, KEY_Y, -1)
            * bd.Cylinder(
                KEY_KOPF / 2, RUECK + 2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
        )
        schnitte.append(
            bd.Pos(x, KEY_Y + KEY_WEG / 2, RUECK / 2) * bd.Box(KEY_SCHLITZ, KEY_WEG, RUECK + 2)
        )
        schnitte.append(
            bd.Pos(x, KEY_Y + KEY_WEG, -1)
            * bd.Cylinder(
                KEY_SCHLITZ / 2, RUECK + 2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
        )

    # Pfeil "oben" als flache Gravur auf der Aussenseite
    pfeil = bd.Polygon((0, 8), (-6, 0), (-2, 0), (-2, -6), (2, -6), (2, 0), (6, 0), align=None)
    schnitte.append(bd.Pos(0, YC - 8, RUECK - 0.6) * bd.extrude(pfeil, 1))

    platte = platte - schnitte
    platte.label = "rueckwand"
    platte.material = _pla()
    platte.color = "#33343a"
    return platte


def _fuss_punkte():
    """Seitenprofil des Standfusses in (y, z): y = nach hinten, z = nach oben."""
    a = math.radians(NEIGUNG)
    c, s = math.cos(a), math.sin(a)
    z_f = FUSS_BODEN + NUT_B * s  # vordere Unterkante der Nut
    f = (FUSS_VORN, z_f)
    b = (FUSS_VORN + NUT_B * c, FUSS_BODEN)  # hintere Unterkante der Nut
    lippe_z = z_f + FUSS_LIPPE
    fl = (f[0] + (FUSS_LIPPE / c) * s, lippe_z)
    t = (FUSS_STUETZE - FUSS_BODEN) / c
    bt = (b[0] + t * s, FUSS_STUETZE)
    return [
        (0.0, 0.0),
        (FUSS_T, 0.0),
        (FUSS_T, 5.0),
        (bt[0] + 10.0, FUSS_STUETZE),
        bt,
        b,
        f,
        fl,
        (0.0, lippe_z),
    ], f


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
    fuss.color = "#26272b"
    return fuss


@model
def konsole_platzhalter():
    """Schlichter Quader mit den Aussenmassen der Konsole - nur zum Pruefen der Passung."""
    k = bd.Box(
        KONSOLE_B, KONSOLE_T, KONSOLE_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    k = k.fillet(3.0, k.edges().filter_by(bd.Axis.Z))
    k.label = "konsole_platzhalter"
    k.color = "#c8c8c4"
    return k


def _rahmen_gruppe():
    """Rahmen, Konsole und Rueckwand in Rahmen-Koordinaten (Front auf z=0)."""
    r = rahmen().shape
    k = bd.Pos(0, 0, FRONT) * konsole_platzhalter().shape
    w = bd.Pos(0, 0, Z_AUF) * rueckwand().shape
    r.label, k.label, w.label = "rahmen", "konsole_platzhalter", "rueckwand"
    return [r, k, w]


@model
def an_der_wand():
    """Zusammenbau, wie er an der Wand haengt: Front nach -Y, oben = +Z."""
    stehend = bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0)
    teile = []
    for t in _rahmen_gruppe():
        p = bd.Pos(0, 0, H / 2) * stehend * t
        p.label = t.label
        teile.append(p)
    return bd.Compound(children=teile, label="an_der_wand")


@model
def im_standfuss():
    """Zusammenbau zum Hinstellen: Rahmen um NEIGUNG nach hinten gekippt im Standfuss."""
    a = math.radians(NEIGUNG)
    _, f = _fuss_punkte()
    # vordere Unterkante des Rahmens = vordere Unterkante der Nut + Spiel
    y0 = f[0] + NUT_SPIEL * math.cos(a)
    z0 = f[1] - NUT_SPIEL * math.sin(a)
    platz = bd.Pos(0, y0, z0) * bd.Rot(-NEIGUNG, 0, 0) * bd.Pos(0, 0, H / 2)
    platz = platz * bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0)
    teile = []
    for t in _rahmen_gruppe():
        p = platz * t
        p.label = t.label
        teile.append(p)
    fuss = standfuss().shape
    fuss.label = "standfuss"
    teile.append(fuss)
    return bd.Compound(children=teile, label="im_standfuss")


if __name__ == "__main__":
    rahmen()
    rueckwand()
    standfuss()
    konsole_platzhalter()
    an_der_wand()
    im_standfuss()
