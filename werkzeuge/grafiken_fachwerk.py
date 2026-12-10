"""Grafiken zu Vorlesung 5: Fachwerkstab, das Stabelement in der Ebene.

Durchgehendes Beispiel: Wandkonsole aus zwei Stäben (E = 210 000 MPa, A = 100 mm², L = 1000 mm, F = 10 kN),
danach mit einem dritten Stab (statisch unbestimmt). Alle Zahlen rechnet fachwerk() (Python), Kontrolle im
Mathematica-Kernel. Dazu die Bilder für die Übungen 05-fachwerk-* (System und FE-Modell).

Notation wie in der Tafel 6-FEM-Fachwerkstab: Elementfreiheitsgrade global p_1^e, p_3^e am rechten Knoten (Elementende),
p_2^e, p_4^e am linken Knoten (Elementanfang), lokal p_{1,L}^e, p_{2,L}^e; Winkel α^e von der globalen x-Achse
zur Stabachse (Anfang → Ende).
"""

import math
from pathlib import Path

from grafiken_ritz import _bruch
from grafiken_stab import GR, GRAU, _fx, _matrix
from nlzeichnen import notiz
from tmzeichnen import (FARBE, Abbildung, festlager, freiheitsgrad, gruppe, kraft, kreis, linie, loslager, mass,
                        nummer, pfeil, polylinie, text, winkelbogen)

ZIEL = Path(__file__).resolve().parent.parent / "grafiken" / "fachwerk"
ROT, BLAU = "#d40000", "#0050b4"
LAST = FARBE["last"]
HELLROT, HELLBLAU = "#fbe3e3", "#dde7f5"


# ---------------------------------------------------------------- Rechnung (Fachwerk mit Stabelementen)
def fachwerk(knoten, staebe, lager, lasten):
    """knoten: {name: (x, y)}; staebe: [(anfang, ende, EA)]; lager: {(name, 0|1)} gesperrte Richtungen;
    lasten: {(name, 0|1): Kraft}. Gibt Verschiebungen {name: (ux, uy)}, Stabkräfte S und Lagerkräfte zurück."""
    namen = list(knoten)
    n = 2 * len(namen)
    idx = {(k, r): 2 * i + r for i, k in enumerate(namen) for r in (0, 1)}
    K = [[0.0] * n for _ in range(n)]
    for a, b, EA in staebe:
        (xa, ya), (xb, yb) = knoten[a], knoten[b]
        Le = math.hypot(xb - xa, yb - ya)
        c, s = (xb - xa) / Le, (yb - ya) / Le
        v = [(idx[(b, 0)], c), (idx[(b, 1)], s), (idx[(a, 0)], -c), (idx[(a, 1)], -s)]
        for i, ci in v:
            for j, cj in v:
                K[i][j] += EA / Le * ci * cj
    frei = [i for i in range(n) if not any(idx[g] == i for g in lager)]
    q = [0.0] * n
    for g, F in lasten.items():
        q[idx[g]] += F
    # reduziertes System lösen (Gauß)
    A = [[K[i][j] for j in frei] + [q[i]] for i in frei]
    m = len(frei)
    for k in range(m):
        piv = max(range(k, m), key=lambda r: abs(A[r][k]))
        A[k], A[piv] = A[piv], A[k]
        for r in range(m):
            if r != k:
                fak = A[r][k] / A[k][k]
                A[r] = [A[r][j] - fak * A[k][j] for j in range(m + 1)]
    p = [0.0] * n
    for k, i in enumerate(frei):
        p[i] = A[k][m] / A[k][k]
    u = {k: (p[idx[(k, 0)]], p[idx[(k, 1)]]) for k in namen}
    S = []
    for a, b, EA in staebe:
        (xa, ya), (xb, yb) = knoten[a], knoten[b]
        Le = math.hypot(xb - xa, yb - ya)
        c, s = (xb - xa) / Le, (yb - ya) / Le
        S.append(EA / Le * ((u[b][0] - u[a][0]) * c + (u[b][1] - u[a][1]) * s))
    R = {g: sum(K[idx[g]][j] * p[j] for j in range(n)) - q[idx[g]] for g in lager}
    return u, S, R


E, A, LM, F = 210000.0, 100.0, 1000.0, 10000.0
KONSOLE = {"A": (0.0, 0.0), "B": (0.0, -LM), "K": (LM, 0.0)}
U2, S2, R2 = fachwerk(KONSOLE, [("A", "K", E * A), ("B", "K", E * A)], {("A", 0), ("A", 1), ("B", 0), ("B", 1)},
                      {("K", 1): -F})
KONSOLE3 = dict(KONSOLE, C=(0.0, LM))
U3, S3, R3 = fachwerk(KONSOLE3, [("A", "K", E * A), ("B", "K", E * A), ("C", "K", E * A)],
                      {("A", 0), ("A", 1), ("B", 0), ("B", 1), ("C", 0), ("C", 1)}, {("K", 1): -F})


def zahl(v, n=3):
    return f"{v:.{n}f}".replace(".", ",").replace("-", "−")


# ---------------------------------------------------------------- Zeichenbausteine
def _stab(p, q, dicke=8, farbe=None, fuellung=None):
    """Fachwerkstab als schlankes Rechteck zwischen den Knoten p und q (SVG-Koordinaten)."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L * dicke / 2, (x1 - x0) / L * dicke / 2
    return polylinie([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)],
                     farbe or "#000000", 1.25, fuellung or FARBE["bauteil"], schliessen=True)


def _kasten(p, q, h=20):
    """Element als gestrichelter Kasten mit Mittellinie (wie das Stabelement in V3), gedreht."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L * h, (x1 - x0) / L * h
    return (polylinie([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)],
                      GRAU, 1.0, FARBE["bauteil"], strich="5 3", schliessen=True)
            + linie(x0, y0, x1, y1, "#555555", 2.2))


def _dof(x, y, label, winkel, laenge=50, seite=1, pos=0.6, abst=12):
    return freiheitsgrad(x, y, label, winkel, laenge, label_seite=seite, label_pos=pos, label_abstand=abst)


def _kraft(x, y, winkel, label, laenge=70, versatz=0, seite=1):
    """Kräftige Kraft, ziehend am Knoten; versatz schiebt sie längs der Wirkungslinie nach außen."""
    ux, uy = math.cos(math.radians(winkel)), -math.sin(math.radians(winkel))
    return kraft(x + ux * versatz, y + uy * versatz, winkel, label, laenge=laenge, ziehend=True, kraeftig=True,
                 label_seite=seite)


def _achsen(x, y, laenge=60, xl="x", yl="y"):
    """Globales Koordinatensystem x (rechts), y (oben), dünn in Koordinatenfarbe."""
    return (pfeil(x, y, x + laenge, y, GR, 1.25, (9, 6)) + text(x + laenge + 7, y, xl, GR, 21, anker="start")
            + pfeil(x, y, x, y - laenge, GR, 1.25, (9, 6)) + text(x, y - laenge - 14, yl, GR, 21))


def _wand(x, y0, y1, links=True):
    """Senkrechte Wand mit Schraffur (Lager der Konsole)."""
    s = -1 if links else 1
    teile = [linie(x, y0, x, y1, "#000000", 1.9)]
    yy = y0 + 2
    while yy <= y1:
        teile.append(linie(x, yy, x + s * 9, yy + 9, "#000000", 0.8))
        yy += 7
    return "".join(teile)


def _wandlager(x, y):
    """Festlager an einer Wand links vom Knoten (gedreht)."""
    return festlager(x, y, 12, drehung=90)


def _xe(p, q, label="x^e", laenge=90, abst=16):
    """Elementkoordinate x^e längs der Stabachse ab dem Anfangsknoten, seitlich versetzt (dünn)."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = uy, -ux                                  # links der Richtung (im Bild oben)
    a = (x0 + nx * abst + ux * 10, y0 + ny * abst + uy * 10)
    b = (a[0] + ux * laenge, a[1] + uy * laenge)
    return (pfeil(*a, *b, GR, 1.25, (9, 6))
            + text(b[0] + ux * 8 + nx * 10, b[1] + uy * 8 + ny * 10, label, GR, 19, anker="middle"))


def _winkel(p, q, r=60, label="α^e", ref=90, labelr=None):
    """Winkel α von der Waagerechten am Anfangsknoten p zur Stabachse; waagerechte Hilfslinie."""
    (x0, y0), (x1, y1) = p, q
    a = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    teile = [linie(x0, y0, x0 + ref, y0, GR, 0.9)]
    pts = [(x0 + r * math.cos(math.radians(a * i / 20)), y0 - r * math.sin(math.radians(a * i / 20)))
           for i in range(21)]
    teile.append(polylinie(pts, GR, 1.1))
    m = math.radians(a / 2)
    rr = labelr or r + 16
    teile.append(text(x0 + rr * math.cos(m) + 6, y0 - rr * math.sin(m), label, GR, 20))
    return "".join(teile)


def _el_nummer(p, q, n, abst=22, seite=1):
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L * seite, -(x1 - x0) / L * seite
    return nummer((x0 + x1) / 2 + nx * abst, (y0 + y1) / 2 + ny * abst, n, r=11)


# ---------------------------------------------------------------- 1 Einstieg: vom Stab zum Fachwerk
def einstieg():
    abb = Abbildung(900, 560, "Vom Normalkraftstab zum Fachwerk")
    x0, y0, b, h, n = 120, 250, 160, 140, 4
    unten = [(x0 + i * b, y0) for i in range(n + 1)]
    oben = [(x0 + (i + 0.5) * b, y0 - h) for i in range(n)]
    staebe = [(unten[i], unten[i + 1]) for i in range(n)] + [(oben[i], oben[i + 1]) for i in range(n - 1)]
    staebe += [(unten[i], oben[i]) for i in range(n)] + [(oben[i], unten[i + 1]) for i in range(n)]

    e = abb.ebene("fachwerk", "Fachwerk")
    for p, q in staebe:
        e.append(_stab(p, q, 7))
    for p in unten + oben:
        e.append(kreis(*p, 4.4))
    e.append(festlager(*unten[0], 13))
    e.append(loslager(*unten[-1], 13))
    for p in oben:
        e.append(kraft(p[0], p[1], -90, "F", laenge=60, kraeftig=True))

    e = abb.ebene("ein_stab", "Ein Stab herausgegriffen")
    p, q = unten[1], oben[1]
    e.append(_stab(p, q, 12, ROT, HELLROT))
    e.append(_winkel(p, q, 46, "α^e", 90))
    e.append(notiz(p[0] + 100, p[1] + 50, ["ein Normalkraftstab,", "gedreht um α^e"], ROT, 17))

    e = abb.ebene("stab_v3", "Element aus Vorlesung 3")
    ya = 430
    xa, xb = 130, 400
    e.append(_kasten((xa, ya), (xb, ya), 18))
    e.append(kreis(xa, ya, 4.6))
    e.append(kreis(xb, ya, 4.6))
    e.append(_dof(xa, ya, "p_2^e", 0, 50, -1, 0.5, 26))
    e.append(_dof(xb, ya, "p_1^e", 0, 50, -1, 0.5, 26))
    e.append(notiz((xa + xb) / 2, ya + 62, ["Vorlesung 3: zwei Freiheitsgrade"], "#444444", 16, anker="middle"))

    e = abb.ebene("gedreht", "Gedrehtes Element")
    a = math.radians(32)
    P2 = (540, 500)
    P1 = (P2[0] + 270 * math.cos(a), P2[1] - 270 * math.sin(a))
    e.append(_kasten(P2, P1, 18))
    e.append(_winkel(P2, P1, 70, "α^e", 110))
    e.append(kreis(*P2, 4.6))
    e.append(kreis(*P1, 4.6))
    e.append(_dof(*P2, "p_2^e", 0, 50, 1, 0.75, 18))
    e.append(_dof(*P2, "p_4^e", 90, 50, -1, 0.75, 12))
    e.append(_dof(*P1, "p_1^e", 0, 50, 1, 0.75, 18))
    e.append(_dof(*P1, "p_3^e", 90, 50, -1, 0.75, 12))
    e.append(notiz(P2[0] + 150, P2[1] + 46, ["in der Ebene: vier Freiheitsgrade"], "#444444", 16, anker="middle"))
    e.append(pfeil(420, 440, 505, 470, GRAU, 1.4, (10, 7)))
    return abb.speichern(ZIEL / "einstieg.svg")


# ---------------------------------------------------------------- 2 Das Fachwerkstab-Element
EL_A = math.radians(30)


def _element_bild(e, P2, Lpx, a=EL_A, kraefte=True, lokal=False, mass_=True, xe=True, dof=True):
    """Das Fachwerkstab-Element: Kasten, Knoten, E^e A^e, L^e, x^e, α^e, globale Freiheitsgrade, Knotenkräfte."""
    P1 = (P2[0] + Lpx * math.cos(a), P2[1] - Lpx * math.sin(a))
    e.append(_kasten(P2, P1, 18))
    e.append(_winkel(P2, P1, 72, "α^e", 120))
    if mass_:
        e.append(mass(*P2, *P1, "L^e", abstand=-48))
    xm, ym = (P2[0] + P1[0]) / 2, (P2[1] + P1[1]) / 2
    e.append(text(xm - 40, ym - 52, "E^e, A^e", GR))
    e.append(linie(xm - 30, ym - 40, xm - 12, ym - 14, GR, 0.9))
    if xe:
        e.append(_xe(P2, P1, "x^e", 100, 0))
    e.append(kreis(*P2, 4.6))
    e.append(kreis(*P1, 4.6))
    if dof:
        e.append(_dof(*P2, "p_2^e", 0, 55, 1, 0.8, 16))
        e.append(_dof(*P2, "p_4^e", 90, 55, -1, 0.8, 12))
        e.append(_dof(*P1, "p_1^e", 0, 55, 1, 0.8, 18))
        e.append(_dof(*P1, "p_3^e", 90, 55, -1, 0.8, 12))
    if kraefte:
        e.append(kraft(P2[0] - 10, P2[1], 0, "q_2^e", laenge=55, ziehend=False, kraeftig=True, label_seite=-1, label_pos=0.85))
        e.append(kraft(P2[0], P2[1] + 10, 90, "q_4^e", laenge=55, ziehend=False, kraeftig=True, label_seite=-1, label_pos=0.85))
        e.append(_kraft(*P1, 0, "q_1^e", 55, 64, 1))
        e.append(_kraft(*P1, 90, "q_3^e", 55, 64, -1))
    return P1


def _vektor(x, y, titel, eintraege, farbe="#000000", w=56, h=34, g=22):
    svg, _ = _matrix(x + 74, y - len(eintraege) * h / 2, [[t] for t in eintraege], w, h, 19, farbe)
    return _fx(x, y, titel, "#000000", g, anker="start") + svg


def _T_matrix(x, y, g=22, w=64):
    svg, b = _matrix(x + 86, y - 34, [["[cos] α^e", "[0]", "[sin] α^e", "[0]"], ["[0]", "[cos] α^e", "[0]", "[sin] α^e"]],
                     w + 16, 34, 18)
    return _fx(x, y, "*T*^e =", "#000000", g, anker="start") + svg


def _K_matrix(x, y, g=22, w=62, h=36, farbig=True):
    c2, cs, s2 = "c^2", "c s", "s^2"
    zeilen = [[c2, "−" + c2, cs, "−" + cs], ["−" + c2, c2, "−" + cs, cs],
              [cs, "−" + cs, s2, "−" + s2], ["−" + cs, cs, "−" + s2, s2]]
    fuell = {}
    if farbig:
        for r in range(4):
            for c in range(4):
                fuell[(r, c)] = ("#e8f0e6" if r < 2 and c < 2 else "#f6ecd9" if r >= 2 and c >= 2 else "#eef0f3")
    svg, b = _matrix(x + 168, y - 2 * h, zeilen, w, h, 20, fuellung=fuell)
    return (_fx(x, y, "*K*^e =", "#000000", g, anker="start") + _bruch(x + 128, y, "", "E^e A^e", "L^e", "", "#000000", g)
            + svg + notiz(x + 168, y + 2 * h + 26, ["c = cos α^e,  s = sin α^e"], "#444444", 16))


def element():
    abb = Abbildung(1100, 660, "Das Fachwerkstab-Element")
    # lokales Element (Vorlesung 3) oben links
    e = abb.ebene("lokal", "Normalkraftstab lokal")
    ya, xa, xb = 80, 120, 420
    e.append(_kasten((xa, ya), (xb, ya), 18))
    e.append(kreis(xa, ya, 4.6))
    e.append(kreis(xb, ya, 4.6))
    e.append(_dof(xa, ya, "p_{2,L}^e", 0, 55, -1, 0.5, 30))
    e.append(_dof(xb, ya, "p_{1,L}^e", 0, 55, -1, 0.5, 30))
    e.append(mass(xa, ya + 18, xb, ya + 18, "L^e", abstand=-34))
    e.append(notiz(xa, ya - 62, ["lineares Stabelement mit zwei Knoten: lokal, zwei Freiheitsgrade"], "#444444", 16))

    e = abb.ebene("drehen", "Drehen")
    e.append(pfeil(270, 160, 300, 245, GRAU, 1.4, (10, 7)))
    e.append(notiz(312, 200, ["in die Ebene drehen"], "#444444", 16))

    e = abb.ebene("global", "Element in der Ebene")
    P2, Lpx = (150, 560), 400
    _element_bild(e, P2, Lpx, kraefte=False, dof=False)
    e.append(_achsen(40, 640, 50))

    e = abb.ebene("dof", "Globale Freiheitsgrade")
    P1 = (P2[0] + Lpx * math.cos(EL_A), P2[1] - Lpx * math.sin(EL_A))
    e.append(_dof(*P2, "p_2^e", 0, 55, 1, 0.8, 16))
    e.append(_dof(*P2, "p_4^e", 90, 55, -1, 0.8, 12))
    e.append(_dof(*P1, "p_1^e", 0, 55, 1, 0.8, 18))
    e.append(_dof(*P1, "p_3^e", 90, 55, -1, 0.8, 12))

    e = abb.ebene("plokal", "Lokale Freiheitsgrade in Stabrichtung")
    wa = math.degrees(EL_A)
    e.append(freiheitsgrad(*P2, "p_{2,L}^e", wa, 60, label_seite=-1, label_pos=1.4, label_abstand=20,
                           farbe="#689f38"))
    e.append(freiheitsgrad(*P1, "p_{1,L}^e", wa, 60, label_seite=0, label_pos=0.9, label_abstand=16,
                           farbe="#689f38"))

    e = abb.ebene("kraefte", "Knotenkräfte")
    e.append(kraft(P2[0] - 10, P2[1], 0, "q_2^e", laenge=55, ziehend=False, kraeftig=True, label_seite=-1, label_pos=0.85))
    e.append(kraft(P2[0], P2[1] + 10, 90, "q_4^e", laenge=55, ziehend=False, kraeftig=True, label_seite=-1, label_pos=0.85))
    e.append(_kraft(*P1, 0, "q_1^e", 55, 64, 1))
    e.append(_kraft(*P1, 90, "q_3^e", 55, 64, -1))

    X = 690
    e = abb.ebene("vektoren", "Vektoren p und q")
    e.append(_vektor(X, 150, "*p*^e =", ["p_1^e", "p_2^e", "p_3^e", "p_4^e"], GR))
    e.append(_vektor(X + 230, 150, "*q*^e =", ["q_1^e", "q_2^e", "q_3^e", "q_4^e"], LAST))
    e = abb.ebene("trafo", "Transformationsmatrix")
    e.append(_T_matrix(X - 40, 345))
    e = abb.ebene("steifigkeit", "Elementsteifigkeitsmatrix")
    e.append(_K_matrix(X - 40, 510))
    return abb.speichern(ZIEL / "element.svg")


# ---------------------------------------------------------------- 3 Transformation: Tangente statt Kreisbahn
def transformation():
    abb = Abbildung(920, 560, "Transformation der Knotenverschiebung auf die Stabachse")
    a = EL_A
    ux, uy = math.cos(a), -math.sin(a)                 # Stabachse (SVG)
    nx, ny = math.sin(a), math.cos(a)                  # quer zur Achse, nach rechts unten
    tx, ty = -nx, -ny                                  # Tangente, nach links oben
    P2 = (130, 470)
    Lp = 430
    P1 = (P2[0] + Lp * ux, P2[1] + Lp * uy)
    d1, d3 = 50, 150                                   # p_1^e, p_3^e in px (stark überhöht)
    P1n = (P1[0] + d1, P1[1] - d3)
    pl = d1 * math.cos(a) + d3 * math.sin(a)
    Fp = (P1[0] + pl * ux, P1[1] + pl * uy)            # Fußpunkt auf der verlängerten Achse

    e = abb.ebene("stab", "Unverformter Stab")
    e.append(_stab(P2, P1, 9))
    e.append(festlager(*P2, 13))
    e.append(kreis(*P1, 4.6))
    e.append(_winkel(P2, P1, 80, "α^e", 130))
    e.append(_achsen(40, 540, 46))
    e.append(notiz(P2[0] + 30, P2[1] + 34, ["linker Knoten festgehalten"], "#444444", 16))

    e = abb.ebene("verformt", "Neue Lage, verformter Stab")
    e.append('<g opacity="0.5">' + _stab(P2, P1n, 9) + '</g>')   # verformt: der normale Stab, leicht transparent
    e.append(kreis(*P1n, 4.6))
    e.append(notiz(P1n[0] + 16, P1n[1] - 4, ["neue Lage"], "#444444", 16))

    e = abb.ebene("kreis", "Kreisbahn und Tangente")
    a0 = math.degrees(a)
    pts = [(P2[0] + Lp * math.cos(math.radians(a0 + t)), P2[1] - Lp * math.sin(math.radians(a0 + t)))
           for t in [i * 0.5 - 5 for i in range(56)]]
    e.append(polylinie(pts, GRAU, 1.2, strich="6 4"))
    e.append(linie(P1[0] - tx * 70, P1[1] - ty * 70, P1[0] + tx * 200, P1[1] + ty * 200, GRAU, 1.2))
    e.append(notiz(P1[0] + tx * 200 + 8, P1[1] + ty * 200 - 6, ["Tangente"], GRAU, 15))
    e.append(notiz(pts[-1][0] - 8, pts[-1][1] - 4, ["Kreisbahn"], GRAU, 15, anker="end"))

    e = abb.ebene("projektion", "Verlängerung: Projektion auf die Stabachse")
    e.append(linie(*P1, P1[0] + (pl + 90) * ux, P1[1] + (pl + 90) * uy, "#555555", 1.0, "8 3 2 3"))
    e.append(linie(*P1n, *Fp, GRAU, 1.0, "4 3"))
    e.append(pfeil(*P1, *Fp, GR, 3.0, (16, 10)))
    e.append(text(Fp[0] + 16, Fp[1] + 14, "p_{1,L}^e", GR, 22, anker="start"))
    e.append(notiz(Fp[0] + 16, Fp[1] + 46, ["Verlängerung"], GR, 15))

    e = abb.ebene("verschiebung", "Verschiebungen p_1 und p_3")
    e.append(_dof(*P1, "", 0, d1, 1, 0.3, 16))
    e.append(text(P1[0] - 14, P1[1] + 34, "p_1^e", GR, 22, anker="end"))
    e.append(_dof(P1[0] + d1, P1[1], "p_3^e", 90, d3, -1, 0.75, 14))

    e = abb.ebene("anteile", "Anteile von p_1 und p_3")
    a1 = d1 * math.cos(a)
    T1 = (P1[0] + d1, P1[1])                            # Spitze von p_1
    F1 = (P1[0] + a1 * ux, P1[1] + a1 * uy)
    e.append(linie(*T1, *F1, GRAU, 1.0, "4 3"))
    off = 70
    for (s0, s1, lab, fb, dl) in ((0, a1, "p_1^e [cos] α^e", "#2e7d32", -1), (a1, pl, "p_3^e [sin] α^e", "#689f38", 1)):
        A0 = (P1[0] + s0 * ux + nx * off, P1[1] + s0 * uy + ny * off)
        A1 = (P1[0] + s1 * ux + nx * off, P1[1] + s1 * uy + ny * off)
        e.append(pfeil(*A0, *A1, fb, 3.0, (12, 8)))
        e.append(linie(P1[0] + s0 * ux + nx * 8, P1[1] + s0 * uy + ny * 8, A0[0], A0[1], GRAU, 0.7, "3 3"))
        e.append(linie(P1[0] + s1 * ux + nx * 8, P1[1] + s1 * uy + ny * 8, A1[0], A1[1], GRAU, 0.7, "3 3"))
        e.append(text((A0[0] + A1[0]) / 2 + nx * 30 + dl * 40, (A0[1] + A1[1]) / 2 + ny * 30, lab, fb, 19))
    # α^e zwischen p_3 und der Projektionslinie (parallel zur Tangente) an der neuen Lage
    e.append(winkelbogen(*P1n, 58, -90, a0 - 90, "", GR))
    e.append(text(P1n[0] + 26, P1n[1] + 82, "α^e", GR, 19))
    return abb.speichern(ZIEL / "transformation.svg")


# ---------------------------------------------------------------- 4 Beispiel Wandkonsole
SK = 0.26                                              # px je mm
KA = (170, 320)                                        # Knoten A (oben an der Wand)
KB = (KA[0], KA[1] + LM * SK)                          # Knoten B (unten an der Wand)
KK = (KA[0] + LM * SK, KA[1])                          # freier Knoten K
KC = (KA[0], KA[1] - LM * SK)                          # Knoten C für den dritten Stab
UEB = 200                                              # Überhöhung der Verschiebungen


def _konsole_grund(e, mit3=False, mass_=True):
    for P in ((KA, KB, KC) if mit3 else (KA, KB)):
        e.append(_wandlager(*P))
    e.append(_stab(KA, KK, 8))
    e.append(_stab(KB, KK, 8))
    if mit3:
        e.append(_stab(KC, KK, 8))
    for P in ((KA, KB, KK, KC) if mit3 else (KA, KB, KK)):
        e.append(kreis(*P, 4.4))


def konsole():
    abb = Abbildung(990, 680, "Beispiel Wandkonsole")
    e = abb.ebene("system", "System")
    _konsole_grund(e)
    e.append(text(KA[0] - 44, KA[1] - 30, "A", GR, 20, anker="end"))
    e.append(text(KB[0] - 44, KB[1] - 30, "B", GR, 20, anker="end"))
    e.append(text(KK[0] + 18, KK[1] - 18, "K", GR, 20, anker="start"))
    e.append(mass(*KA, *KK, "L", abstand=46))
    e.append(linie(KK[0] + 4, KK[1], KK[0] + 142, KK[1], GR, 0.8))
    e.append(linie(KB[0] + 8, KB[1], KK[0] + 142, KB[1], GR, 0.8))
    e.append(pfeil(KK[0] + 134, KK[1], KK[0] + 134, KB[1], GR, 0.8, (8, 5), beidseitig=True))
    e.append(text(KK[0] + 148, (KA[1] + KB[1]) / 2, "L", GR, anker="start"))
    e.append(text(KK[0] - 30, KB[1] - 40, "E, A", GR))
    e.append(_achsen(KA[0] - 140, KB[1] + 70, 40))

    e = abb.ebene("last", "Last F")
    e.append(_kraft(*KK, -90, "F", 70, 8, 1))

    e = abb.ebene("modell", "Knoten, Elemente, Freiheitsgrade")
    e.append(_el_nummer(KA, KK, 1, 24))
    e.append(_el_nummer(KB, KK, 2, 26, -1))
    e.append(_winkel(KB, KK, 64, "α^{(2)}", 100, 92))
    for (P, n, lab) in ((KB, 1, "B"), (KA, 3, "A"), (KK, 5, "K")):
        e.append(_dof(*P, f"p_{n}", 0, 46, 1, 0.75, 18))
        e.append(_dof(*P, f"p_{n + 1}", 90, 46, 1 if lab != "K" else -1, 0.75, 12))

    # Besetzungsschema 6x6 rechts
    X0, Y0, w = 620, 120, 44
    e = abb.ebene("raster", "Raster K_sys")
    for i in range(7):
        e.append(linie(X0, Y0 + i * w, X0 + 6 * w, Y0 + i * w, "#c9ced6", 1))
        e.append(linie(X0 + i * w, Y0, X0 + i * w, Y0 + 6 * w, "#c9ced6", 1))
    for i in range(6):
        e.append(text(X0 + i * w + w / 2, Y0 - 16, f"p_{i + 1}", GR, 17))
        e.append(text(X0 - 20, Y0 + i * w + w / 2, f"p_{i + 1}", GR, 17))
    e.append(_fx(X0 + 3 * w, Y0 + 6 * w + 30, "*K*_{sys}", "#000000", 21))

    def zellen(idx, fb):
        return "".join(f'<rect x="{X0 + c * w + 3}" y="{Y0 + r * w + 3}" width="{w - 6}" height="{w - 6}" rx="4" '
                       f'fill="{fb}" fill-opacity="0.75"/>' for r in idx for c in idx)
    e = abb.ebene("block1", "Element 1")
    e.append(zellen([2, 3, 4, 5], "#f4a582"))
    e = abb.ebene("block2", "Element 2")
    e.append(zellen([0, 1, 4, 5], "#92c5de"))
    e = abb.ebene("nullzeile", "Zeile 4 leer")
    e.append(f'<rect x="{X0}" y="{Y0 + 3 * w}" width="{6 * w}" height="{w}" fill="none" stroke="{ROT}" '
             f'stroke-width="2" stroke-dasharray="6 4"/>')
    e.append(f'<rect x="{X0 + 3 * w}" y="{Y0}" width="{w}" height="{6 * w}" fill="none" stroke="{ROT}" '
             f'stroke-width="2" stroke-dasharray="6 4"/>')
    e.append(notiz(X0 + 6 * w + 10, Y0 + 3.5 * w - 9, ["nur", "Nullen"], ROT, 15))

    e = abb.ebene("streichen", "Lagerzeilen streichen")
    for i in range(4):
        e.append(f'<rect x="{X0}" y="{Y0 + i * w}" width="{6 * w}" height="{w}" fill="#ffffff" fill-opacity="0.7"/>')
        e.append(f'<rect x="{X0 + i * w}" y="{Y0}" width="{w}" height="{6 * w}" fill="#ffffff" fill-opacity="0.7"/>')
    e.append(f'<rect x="{X0 + 4 * w}" y="{Y0 + 4 * w}" width="{2 * w}" height="{2 * w}" fill="none" stroke="#000" '
             f'stroke-width="2"/>')

    e = abb.ebene("lager", "Lagerkräfte")
    e.append(kraft(KA[0] - 40, KA[1], 180, "q_3 = −F", laenge=60, ziehend=True, kraeftig=True, label_seite=-1))
    e.append(kraft(KB[0] - 40, KB[1], 0, "q_1 = F", laenge=60, kraeftig=True, label_seite=1))
    e.append(kraft(KB[0], KB[1] + 14, 90, "q_2 = F", laenge=60, kraeftig=True, label_seite=1))

    # verformte Struktur (überhöht)
    def verschoben(P, u):
        return (P[0] + u[0] * SK * UEB, P[1] - u[1] * SK * UEB)
    e = abb.ebene("stabkraefte", "Stabkräfte")
    e.append(_stab(KA, KK, 12, ROT, HELLROT))
    e.append(_stab(KB, KK, 12, BLAU, HELLBLAU))
    e.append(text((KA[0] + KK[0]) / 2, KA[1] - 32, "S^{(1)} = F", ROT, 21))
    e.append(text((KB[0] + KK[0]) / 2 - 50, (KB[1] + KK[1]) / 2 + 24, "S^{(2)} = −[1,41] F", BLAU, 21,
                  anker="end"))
    e.append(notiz(KA[0] + 40, KB[1] + 70, ["Zug rot, Druck blau"], "#444444", 15))

    e = abb.ebene("verformt", "Verformte Struktur")
    Kn = verschoben(KK, U2["K"])
    e.append(polylinie([KA, Kn, KB], ROT, 2.6))
    e.append(kreis(*Kn, 4.4, ROT))
    e.append(pfeil(KK[0], KK[1] + 6, KK[0], Kn[1], GR, 2.4, (9, 6)))
    e.append(text(KK[0] - 10, (KK[1] + Kn[1]) / 2 + 8, "p_6", GR, 19, anker="end"))
    e.append(pfeil(KK[0], Kn[1], Kn[0] - 5, Kn[1], GR, 2.4, (9, 6)))
    e.append(text((KK[0] + Kn[0]) / 2, Kn[1] + 28, "p_5", GR, 19))
    e.append(kraft(KK[0], KK[1] - 8, -90, "F", laenge=60, ziehend=False, kraeftig=True, label_seite=1))  # am unverformten Knoten
    e.append(notiz(KK[0] - 60, KB[1] + 50, ["Verschiebungen", f"{UEB}-fach überhöht"], ROT, 15))

    # Knotengleichgewicht am freien Knoten (TM)
    e = abb.ebene("knoten", "Freigeschnittener Knoten")
    N = (780, 560)
    e.append(kreis(*N, 6))
    e.append(kraft(*N, 180, "S^{(1)}", laenge=90, ziehend=True, kraeftig=True, label_seite=1))
    e.append(kraft(*N, 225, "S^{(2)}", laenge=90, ziehend=True, kraeftig=True, label_seite=-1, label_pos=0.95))
    e.append(kraft(*N, -90, "F", laenge=70, ziehend=True, kraeftig=True, label_seite=-1))
    e.append(winkelbogen(*N, 46, 180, 225, "45°", GR))
    e.append(notiz(N[0] - 150, N[1] - 100, ["Knoten K freigeschnitten,", "Stabkräfte als Zug angetragen"],
                   "#444444", 15))

    # dritter Stab
    e = abb.ebene("stab3", "Dritter Stab")
    e.append(_wandlager(*KC))
    e.append(_stab(KC, KK, 8))
    e.append(kreis(*KC, 4.4))
    e.append(kreis(*KK, 4.4))
    e.append(_el_nummer(KC, KK, 3, 24))
    e.append(text(KC[0] - 44, KC[1] - 30, "C", GR, 20, anker="end"))
    e.append(_winkel(KC, KK, 64, "α^{(3)}", 100, 92))

    e = abb.ebene("stabkraefte3", "Stabkräfte, drei Stäbe")
    e.append(_stab(KA, KK, 12, "#7a7a7a", "#ffffff"))
    e.append(_stab(KB, KK, 12, BLAU, HELLBLAU))
    e.append(_stab(KC, KK, 12, ROT, HELLROT))
    e.append(text((KA[0] + KK[0]) / 2 + 20, KA[1] - 24, "S^{(1)} = [0]", "#555555", 20))
    e.append(text((KB[0] + KK[0]) / 2 - 50, (KB[1] + KK[1]) / 2 + 24, "S^{(2)} = −[0,71] F", BLAU, 20, anker="end"))
    e.append(text((KC[0] + KK[0]) / 2 + 30, (KC[1] + KK[1]) / 2 - 28, "S^{(3)} = [0,71] F", ROT, 20, anker="start"))
    e = abb.ebene("verformt3", "Verformte Struktur, drei Stäbe")
    Kn3 = (KK[0] + U3["K"][0] * SK * 2 * UEB, KK[1] - U3["K"][1] * SK * 2 * UEB)
    e.append(notiz(KK[0] - 60, KB[1] + 50, ["Verschiebungen", f"{2 * UEB}-fach überhöht"], ROT, 15))
    e.append(polylinie([KA, Kn3], ROT, 2.6))
    e.append(polylinie([KB, Kn3, KC], ROT, 2.6))
    e.append(kreis(*Kn3, 4.4, ROT))
    e.append(kraft(KK[0], KK[1] - 16, -90, "F", laenge=60, ziehend=False, kraeftig=True, label_seite=-1, label_pos=0.75))  # am unverformten Knoten
    e.append(pfeil(KK[0] + 44, KK[1], KK[0] + 44, Kn3[1], GR, 2.4, (9, 6)))
    e.append(linie(Kn3[0] + 6, Kn3[1], KK[0] + 50, Kn3[1], GR, 0.8))
    e.append(text(KK[0] + 54, (KK[1] + Kn3[1]) / 2 + 12, "p_6", GR, 19, anker="start"))

    return abb.speichern(ZIEL / "konsole.svg")


# ---------------------------------------------------------------- 5 Zusammenfassung
def zusammenfassung():
    abb = Abbildung(1120, 820, "Zusammenfassung Vorlesung 5")
    e = abb.ebene("element", "Das Element")
    e.append('<rect x="20" y="20" width="600" height="780" rx="8" fill="#ffffff" stroke="#c9ced6" stroke-width="1.2"/>')
    e.append(text(320, 46, "Das Fachwerkstab-Element", "#000000", 23))
    _element_bild(e, (110, 290), 260, mass_=True, xe=False, kraefte=False)
    e.append(linie(36, 350, 604, 350, "#e3e6ea", 1.0))
    e.append(_vektor(40, 405, "*p*_L^e =", ["p_{1,L}^e", "p_{2,L}^e"], GR, w=70))
    e.append(_fx(260, 405, "= *T*^e *p*^e", "#000000", 22, anker="start"))
    e.append(_T_matrix(40, 500, w=50))
    e.append(linie(36, 560, 604, 560, "#e3e6ea", 1.0))
    e.append(_K_matrix(40, 640, w=56, h=34))
    e.append(linie(36, 748, 604, 748, "#e3e6ea", 1.0))
    e.append(_fx(40, 770, "σ^e = E^e *N*^{e}′ *T*^e *Λ*^e *p*_{sys},   S^e = A^e σ^e", "#000000", 20, anker="start"))

    e = abb.ebene("ablauf", "Ablauf")
    X = 640
    e.append(f'<rect x="{X}" y="20" width="460" height="780" rx="8" fill="#ffffff" stroke="#c9ced6" stroke-width="1.2"/>')
    e.append(text(X + 230, 46, "Ablauf für ein Fachwerk", "#000000", 23))
    schritte = [("1", "Knoten, Stäbe, Freiheitsgrade", "je Knoten waagerecht und senkrecht"),
                ("2", "L^e, α^e, E^e, A^e  [je Stab]", "Winkel vom Anfangs- zum Endknoten"),
                ("3", "*K*^e = *T*^{e}^T *K*_L^e *T*^e", "4 × 4, global"),
                ("4", "*Λ*^e   (4 × n)", "Elementfreiheitsgrade aus dem System"),
                ("5", "*K*_{sys} = Σ *Λ*^{e}^T *K*^e *Λ*^e", "zusammenbauen"),
                ("6", "Lager einsetzen, lösen", "Verschiebungen und Lagerkräfte"),
                ("7", "*p*_L^e = *T*^e *Λ*^e *p*_{sys}", "→ Dehnung, Spannung, Stabkraft")]
    for i, (n, t, z) in enumerate(schritte):
        y = 100 + i * 88
        e.append(nummer(X + 34, y, n, r=13))
        e.append(_fx(X + 62, y - 6, t, "#000000", 21, anker="start") if ("*" in t or "^" in t) else
                 notiz(X + 62, y - 14, [t], "#000000", 19))
        e.append(notiz(X + 62, y + 22, [z], "#555555", 15))
    e = abb.ebene("exakt", "Exakt")
    e.append(f'<rect x="{X + 20}" y="730" width="420" height="50" rx="6" fill="#e8f0e6"/>')
    e.append(notiz(X + 230, 755, ["Nur Knotenlasten: ein Element je Stab ist exakt"], "#1b5e20", 17, anker="middle"))
    return abb.speichern(ZIEL / "zusammenfassung.svg")


# ---------------------------------------------------------------- Bilder für die Übungen
def element_hinweis():
    """Hinweisbild für die Übungen: Fachwerkstab-Element mit allen Elementgrößen, T^e und K^e."""
    abb = Abbildung(1000, 430, "Fachwerkstab-Element")
    e = abb.ebene("element", "Element")
    _element_bild(e, (110, 330), 340)
    e.append(_vektor(560, 110, "*p*^e =", ["p_1^e", "p_2^e", "p_3^e", "p_4^e"], GR, h=30))
    e.append(_vektor(780, 110, "*q*^e =", ["q_1^e", "q_2^e", "q_3^e", "q_4^e"], LAST, h=30))
    e.append(_T_matrix(560, 290, w=48))
    e.append(_fx(560, 380, "*N*^e = (x^e/L^e   [1] − x^e/L^e)", "#000000", 21, anker="start"))
    return abb.speichern(ZIEL / "element-hinweis.svg")


def _system_bild(abb, knoten, staebe, s, ursprung, lager, lasten, dofs, nummern=True, labels=None, extra=None,
                 fe=False):
    """Allgemeines Fachwerkbild. knoten in mm (y nach oben), s px/mm; lager: [(name, art, drehung)];
    lasten: [(name, winkel, label)]; dofs: [(name, winkel, label)] nur im FE-Bild."""
    ox, oy = ursprung
    P = {k: (ox + x * s, oy - y * s) for k, (x, y) in knoten.items()}
    e = abb.ebene("system", "System")
    for i, (a, b, *rest) in enumerate(staebe, 1):
        d = rest[0] if rest else 8
        e.append(_stab(P[a], P[b], d))
    for k, art, dreh in lager:
        e.append((festlager if art == "fest" else loslager)(*P[k], 12, drehung=dreh))
    for k in P:
        e.append(kreis(*P[k], 4.4))
    if fe:
        for i, (a, b, *rest) in enumerate(staebe, 1):
            e.append(_el_nummer(P[a], P[b], i, 22 + (rest[0] if rest else 8) / 2))
            e.append(_xe(P[a], P[b], f"x^{{({i})}}", 56, -20 - (rest[0] if rest else 8) / 2))
        for k, w, lab, *rest in dofs:
            e.append(_dof(*P[k], lab, w, 46, rest[0] if rest else -1, 0.8, 12 if w == 90 else 16))
    for k, w, lab, laenge, *rest in lasten:
        zieh = rest[0] if rest else True
        x_, y_ = P[k]
        if fe and not zieh and any(kd == k and (wd - w) % 360 == 180 for kd, wd, *_ in dofs):
            # Freiheitsgrad zeigt der drückenden Kraft entgegen: Kraft auf ihrer Wirkungslinie nach außen schieben
            x_, y_ = x_ - 56 * math.cos(math.radians(w)), y_ + 56 * math.sin(math.radians(w))
        e.append(kraft(x_, y_, w, lab, laenge=laenge, ziehend=zieh, kraeftig=True, label_seite=-1 if zieh else 1))
    if labels:
        for k, lab, dx, dy in labels:
            e.append(text(P[k][0] + dx, P[k][1] + dy, lab, GR, 20))
    if extra:
        extra(e, P)
    return P


def u1(fe):
    a = 1.0
    kn = {"A": (0, 0), "C": (0, 3), "K": (4, 0)}
    abb = Abbildung(620, 470, "Übung Fachwerk Dreieck" + (" FE-Modell" if fe else ""))

    def extra(e, P):
        if not fe:
            e.append(mass(*P["A"], *P["K"], "4a", abstand=-56))
            e.append(mass(*P["A"], *P["C"], "3a", abstand=70))
            e.append(mass(*P["C"], *P["K"], "5a", abstand=50))
            e.append(text(330, 220, "E, A", GR))
            e.append(_achsen(40, 440, 40))
    _system_bild(abb, kn, [("A", "C"), ("A", "K"), ("C", "K")], 90, (150, 380),
                 [("A", "fest", 90), ("C", "los", 90)], [("K", -90, "2F", 70)],
                 [("K", 0, "p_1"), ("K", 90, "p_2"), ("C", 90, "p_3")], fe=fe, extra=extra)
    return abb.speichern(ZIEL / ("aufgabe-dreieck-fe.svg" if fe else "aufgabe-dreieck.svg"))


def u2(fe):
    kn = {"N1": (0, 0), "N2": (1, 0), "N3": (0, 1), "N4": (2, 2)}
    abb = Abbildung(620, 560, "Übung Fachwerk fünf Stäbe" + (" FE-Modell" if fe else ""))

    def extra(e, P):
        if not fe:
            e.append(mass(*P["N1"], *P["N2"], "a", abstand=-56))
            e.append(mass(*P["N2"], P["N4"][0], P["N2"][1], "a", abstand=-56))
            e.append(mass(*P["N1"], *P["N3"], "a", abstand=70))
            e.append(mass(*P["N3"], P["N3"][0], P["N4"][1], "a", abstand=70))
            e.append(linie(P["N3"][0] - 74, P["N4"][1], P["N4"][0] - 10, P["N4"][1], GR, 0.8))
            e.append(linie(*P["N4"], P["N4"][0], P["N4"][1] + 70, GR, 0.8))
            e.append(winkelbogen(*P["N4"], 50, -90, -45, "β", GR))
            e.append(text(320, 330, "E, A", GR))
            e.append(_achsen(40, 530, 40))
    w = -45
    _system_bild(abb, kn, [("N1", "N2"), ("N1", "N3"), ("N3", "N2"), ("N3", "N4"), ("N2", "N4")], 180, (140, 450),
                 [("N1", "fest", 0), ("N2", "los", 0)], [("N4", w, "F", 70)],
                 [("N4", 0, "p_1"), ("N4", 90, "p_2"), ("N3", 0, "p_3"), ("N3", 90, "p_4"), ("N2", 0, "p_5")],
                 fe=fe, extra=extra)
    return abb.speichern(ZIEL / ("aufgabe-fuenf-staebe-fe.svg" if fe else "aufgabe-fuenf-staebe.svg"))


def u3(fe):
    al = math.radians(30)
    h = 0.5 * math.tan(al)
    kn = {"A": (0, 0), "D": (1 / 3, 0), "E": (2 / 3, 0), "B": (1, 0), "T": (0.5, h)}
    abb = Abbildung(760, 400, "Übung Dachbinder" + (" FE-Modell" if fe else ""))

    def extra(e, P):
        if not fe:
            for a_, b_ in (("A", "D"), ("D", "E"), ("E", "B")):
                e.append(mass(*P[a_], *P[b_], "L/3", abstand=-50))
            e.append(winkelbogen(*P["A"], 70, 0, 30, "α", GR))
            e.append(winkelbogen(*P["B"], 70, 150, 180, "α", GR))
            e.append(text((P["A"][0] + P["D"][0]) / 2, P["A"][1] + 26, "2A_0", GR, 19))
            e.append(text((P["D"][0] + P["E"][0]) / 2, P["A"][1] + 26, "A_0", GR, 19))
            e.append(text((P["E"][0] + P["B"][0]) / 2, P["A"][1] + 26, "2A_0", GR, 19))
            e.append(text((P["A"][0] + P["T"][0]) / 2 - 30, (P["A"][1] + P["T"][1]) / 2 - 10, "A_0", GR, 19))
            e.append(text((P["B"][0] + P["T"][0]) / 2 + 30, (P["B"][1] + P["T"][1]) / 2 - 10, "A_0", GR, 19))
            e.append(_achsen(30, 380, 36))
    _system_bild(abb, kn, [("T", "B"), ("A", "T"), ("A", "D", 13), ("D", "E"), ("E", "B", 13)], 600, (90, 300),
                 [("A", "fest", 0), ("B", "los", 0)], [("T", -90, "F", 70, False)],
                 [("B", 0, "p_1"), ("T", 0, "p_2"), ("T", 90, "p_3"), ("E", 0, "p_4"), ("D", 0, "p_5")],
                 labels=[("A", "A", -22, -18), ("B", "B", 22, 22)], fe=fe, extra=extra)
    return abb.speichern(ZIEL / ("aufgabe-dachbinder-fe.svg" if fe else "aufgabe-dachbinder.svg"))


def u4(fe):
    g, b = math.radians(30), math.radians(20)
    kn = {"C": (-math.tan(g), 1), "M": (0, 0), "B": (0.5, 0), "A": (-math.tan(b), -1)}
    abb = Abbildung(640, 680, "Übung drei Stäbe an einem Knoten" + (" FE-Modell" if fe else ""))

    def extra(e, P):
        if not fe:
            e.append(mass(P["C"][0], P["C"][1], P["C"][0], P["M"][1], "a", abstand=-70))
            e.append(mass(P["C"][0], P["M"][1], P["C"][0], P["A"][1], "a", abstand=-70))
            e.append(linie(P["C"][0] - 66, P["M"][1], P["M"][0] - 6, P["M"][1], GR, 0.8))
            e.append(linie(P["C"][0] - 66, P["A"][1], P["A"][0] - 6, P["A"][1], GR, 0.8))
            e.append(mass(*P["M"], *P["B"], "a/2", abstand=60))
            e.append(linie(*P["C"], P["C"][0], P["C"][1] + 110, GR, 0.8))
            e.append(winkelbogen(*P["C"], 80, -90, -60, "γ", GR))
            e.append(linie(*P["A"], P["A"][0], P["A"][1] - 120, GR, 0.8))
            e.append(winkelbogen(*P["A"], 90, 70, 90, "β", GR))
            e.append(text(300, 200, "E, A", GR))
            e.append(_achsen(40, 610, 40))
    _system_bild(abb, kn, [("C", "M"), ("B", "M"), ("A", "M")], 240, (350, 370),
                 [("C", "los", 90), ("B", "fest", -90), ("A", "fest", 0)], [("C", -90, "F", 70, False)],
                 [("M", 0, "p_1", 1), ("M", 90, "p_2"), ("C", 90, "p_3", 1)],
                 labels=[("C", "C", -40, 24), ("B", "B", 40, -18), ("A", "A", 26, 14)], fe=fe, extra=extra)
    return abb.speichern(ZIEL / ("aufgabe-drei-staebe-fe.svg" if fe else "aufgabe-drei-staebe.svg"))


if __name__ == "__main__":
    for fn in (einstieg, element, transformation, konsole, zusammenfassung, element_hinweis):
        print(fn())
    for fn in (u1, u2, u3, u4):
        print(fn(False), fn(True))
    print("Konsole: u_K =", U2["K"], "S =", S2, "R =", R2)
    print("drei Stäbe: u_K =", U3["K"], "S =", S3)
