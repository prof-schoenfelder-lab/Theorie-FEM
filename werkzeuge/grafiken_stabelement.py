"""Grafiken zu Vorlesung 4: Stabelement mit veränderlichem Querschnitt, quadratischer Ansatz, Eigengewicht.

Beispiele: konischer Zugstab aus V2/V3 (E = 70000 MPa, L = 1000 mm, F = 5000 N, A0 = 100 mm², A1 = 20 mm²) und
hängender Stab unter Eigengewicht aus V2 (EA konstant, q0; dimensionslos L = EA = q0 = 1).
Alle Zahlen rechnet stab_fem() mit exakter Integration (Gauß, 3 Punkte); Kontrolle im Mathematica-Kernel.
"""

import math
from pathlib import Path

from grafiken_ritz import _bruch, _loese
from grafiken_stab import (EX, FE, GR, GRAU, KO, LAST, A, A0, A1, E, F, L, _dof, _element_kasten, _fx, _klammer,
                           _kraft, _matrix, _x_achse, u_exakt)
from nlzeichnen import Diagramm, flaeche, notiz, wandgelenk
from tmzeichnen import (FARBE, Abbildung, bruch, einspannung, f, freiheitsgrad, kraft, kreis, laengslast, lastverlauf,
                        linie, loslager, mass, nummer, pfeil, polylinie, text)

ZIEL = Path(__file__).resolve().parent.parent / "grafiken" / "stabelement"
ROTF = FARBE["nichtlinear"]
HELL = "#f08080"                                  # zweite FEM-Variante (heller rot)

# ---------------------------------------------------------------- FEM für den Stab (linear / quadratisch)
GAUSS = [(-math.sqrt(0.6), 5 / 9), (0.0, 8 / 9), (math.sqrt(0.6), 5 / 9)]


def _N(typ, s):
    """Ansatzfunktionen und Ableitungen nach s = x^e/L^e in der Reihenfolge (p_1^e, p_2^e[, p_3^e])."""
    if typ == 1:
        return [s, 1 - s], [1.0, -1.0]
    return ([2 * s * s - s, 1 - 3 * s + 2 * s * s, 4 * s - 4 * s * s],
            [4 * s - 1, 4 * s - 3, 4 - 8 * s])


def stab_fem(n, typ, Afun, qfun, F_ende, Lg, Eg, amode="linear"):
    """n gleich lange Elemente vom Typ 1 (linear) oder 2 (quadratisch); Lager bei x = 0, Kraft F_ende bei x = Lg.
    amode: "linear" = A(x) im Element linear zwischen den Endwerten, "mitte" = konstant mit dem Wert in der Mitte.
    Gibt Knotenpositionen, Knotenverschiebungen, u(x), sigma(x) und die Lagerkraft zurück."""
    le = Lg / n
    nn = n * typ + 1
    K = [[0.0] * nn for _ in range(nn)]
    q = [0.0] * nn
    dofs = []
    for e in range(n):
        xa = e * le
        d = [e + 1, e] if typ == 1 else [2 * e + 2, 2 * e, 2 * e + 1]
        dofs.append(d)
        for g, w in GAUSS:
            s = (g + 1) / 2
            xg = xa + s * le
            a = (Afun(xa) + (Afun(xa + le) - Afun(xa)) * s) if amode == "linear" else Afun(xa + le / 2)
            qg = qfun(xa) + (qfun(xa + le) - qfun(xa)) * s
            Nv, dN = _N(typ, s)
            for i in range(len(d)):
                q[d[i]] += Nv[i] * qg * w / 2 * le
                for j in range(len(d)):
                    K[d[i]][d[j]] += Eg * a * dN[i] * dN[j] / le ** 2 * w / 2 * le
    q[-1] += F_ende
    p = [0.0] + _loese([r[1:] for r in K[1:]], q[1:])
    lager = sum(K[0][j] * p[j] for j in range(nn)) - q[0]

    def _elem(x):
        e = min(int(x / le), n - 1)
        return e, (x - e * le) / le

    def u(x):
        e, s = _elem(x)
        Nv, _ = _N(typ, s)
        return sum(Nv[i] * p[dofs[e][i]] for i in range(len(Nv)))

    def sig(x):
        e, s = _elem(x)
        _, dN = _N(typ, s)
        return Eg * sum(dN[i] * p[dofs[e][i]] for i in range(len(dN))) / le

    xk = [i * le / typ for i in range(nn)]
    return xk, p, u, sig, lager


def _stueckweise(fn, n, Lg, k=60):
    """Punkte einer stückweise definierten Funktion, je Element getrennt (Sprünge bleiben Sprünge)."""
    le = Lg / n
    out = []
    for e in range(n):
        out.append([(e * le + le * i / k, fn(min(e * le + le * i / k, (e + 1) * le - 1e-9) if i == k else e * le + le * i / k))
                    for i in range(k + 1)])
    return out


def _knoten(x, y, r=4.2):
    return kreis(x, y, r)


def _konus(x0, x1, y, s, a0, a1, fuell=True):
    """Konischer Stab (Trapez) mit Mittellinie; halbe Höhe s·A."""
    return (polylinie([(x0, y - s * a0), (x1, y - s * a1), (x1, y + s * a1), (x0, y + s * a0)], "#000000", 1.25,
                      FARBE["bauteil"] if fuell else "none", schliessen=True)
            + linie(x0, y, x1, y, GRAU, 0.8, "8 3 2 3"))


# ---------------------------------------------------------------- 0 Einstieg
def einstieg():
    abb = Abbildung(820, 560, "Geht das besser?")
    x0, lp, y, s = 140, 520, 95, 0.42
    x1 = x0 + lp

    e = abb.ebene("stab", "Konischer Stab mit drei Elementen")
    e.append(_konus(x0, x1, y, s, A0, A1))
    e.append(wandgelenk(x0, y, 60))
    e.append(loslager(x1, y, 12))
    e.append(_x_achse(x0, y))
    e.append(_kraft(x1 + 4, x1 + 84, y, "F", s * A1))
    le = lp / 3
    for i in range(3):
        xa = x0 + i * le
        h = s * A((i + 0.5) * L / 3)
        e.append(f'<rect x="{f(xa)}" y="{f(y - h)}" width="{f(le)}" height="{f(2 * h)}" fill="none" '
                 f'stroke="{FE}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    for i in range(4):
        e.append(_knoten(x0 + i * le, y))
    e.append(notiz(x0 + 1.5 * le, y + s * A0 + 26, ["A in Elementmitte – richtig?"], ROTF, 17, anker="middle"))

    D = Diagramm(140, 520, 560, 300, L, 1.6)
    e = abb.ebene("achsen", "Achsen")
    e.append(D.achsen("x", "u [in mm]", [(0, "0"), (500, "500"), (1000, "1000")],
                      [(0.4, "0,4"), (0.8, "0,8"), (1.2, "1,2"), (1.6, "1,6")], raster=True))
    e.append(notiz(140 + 560, 552, ["x in mm"], "#444444", 13, anker="end"))
    e.append(D.kurve(u_exakt, 0, L, farbe=EX))
    e.append(D.notiz(L, u_exakt(L), ["exakt"], EX, dx=-8, dy=-12, anker="end"))

    def _poly(ebene, n, farbe, lab, dy):
        xk, p, *_ = stab_fem(n, 1, A, lambda x: 0.0, F, L, E)
        ebene.append(D.kurve(punkte=list(zip(xk, p)), farbe=farbe))
        for xx, pp in zip(xk, p):
            ebene.append(D.punkt(xx, pp, farbe, 3.6))
        ebene.append(D.notiz(30, 1.52 - dy, [lab], farbe, anker="start"))

    e = abb.ebene("v3", "V3: drei lineare Elemente")
    _poly(e, 3, FE, "3 lineare Elemente: −3,6 %", 0.0)

    e = abb.ebene("mehr", "Weg 1: mehr Elemente")
    _poly(e, 6, HELL, "6 lineare Elemente: −1,0 %", 0.12)

    e = abb.ebene("quad", "Weg 2: quadratischer Ansatz")
    xk, p, u, *_ = stab_fem(2, 2, A, lambda x: 0.0, F, L, E)
    e.append(D.kurve(u, 0, L, farbe="#8b0000", strich="8 4"))
    for xx, pp in zip(xk, p):
        e.append(D.punkt(xx, pp, "#8b0000", 3.6))
    e.append(D.notiz(30, 1.28, ["2 quadratische Elemente: −0,49 %"], "#8b0000", anker="start"))
    return abb.speichern(ZIEL / "einstieg.svg")


# ---------------------------------------------------------------- 1 Lineares Element mit A(x)
def element_linear():
    abb = Abbildung(800, 600, "Lineares Element mit veränderlichem Querschnitt")
    xa, xb, y, s = 230, 560, 105, 0.5
    a2, a1 = 64, 28                                  # Querschnitte links/rechts (nur Zeichnung)

    e = abb.ebene("element", "Element mit A(x)")
    e.append(polylinie([(xa, y - s * a2), (xb, y - s * a1), (xb, y + s * a1), (xa, y + s * a2)], GRAU, 1.0,
                       FARBE["bauteil"], schliessen=True))
    e.append(linie(xa, y, xb, y, "#555555", 2.2))
    e.append(kreis(xa, y, 4.6))
    e.append(kreis(xb, y, 4.6))
    e.append(text(xa - 12, y + s * a2 - 6, "A_2^e", GR, anker="end"))
    e.append(text(xb + 12, y + s * a1 + 8, "A_1^e", GR, anker="start"))
    e.append(text((xa + xb) / 2 + 40, y - s * (a1 + a2) / 2 - 30, "E^e, A^e(x^e)", GR))
    e.append(mass(xa, y + s * a2, xb, y + s * a2, "L^e", abstand=-28))
    e.append(_x_achse(xa, y, "x^e", laenge=110))
    e.append(_dof(xa, y, "p_2^e", s * a2, laenge=50))
    e.append(_dof(xb, y, "p_1^e", s * a1, laenge=50))

    D = Diagramm(90, 520, 260, 220, 1.0, 1.0)
    e = abb.ebene("a_verlauf", "Verlauf A(x)")
    e.append(D.achsen("x^e", "A^e", [(0, "0"), (1, "L^e")], [], groesse=19))
    e.append(D.kurve(punkte=[(0, 0.85), (1, 0.35)], farbe=GR))
    e.append(D.text(0, 0.85, "A_2^e", GR, dx=-10, anker="end"))
    e.append(D.text(1, 0.35, "A_1^e", GR, dx=10, anker="start"))
    e.append(D.linie(1, 0, 1, 0.35, GRAU, 0.9, "4 3"))

    e = abb.ebene("mittel", "Mittlere Fläche")
    e.append(D.kurve(punkte=[(0, 0.6), (1, 0.6)], farbe=ROTF, strich="8 4"))
    e.append(D.punkt(0.5, 0.6, ROTF, 4.0))
    X, Y = D.px(0.5, 0.6)
    e.append(bruch(X + 16, Y - 50, "A_1^e + A_2^e", "2", ROTF, 17, anker="start"))
    e.append(D.linie(0.5, 0, 0.5, 0.6, GRAU, 0.9, "4 3"))
    X, Y = D.px(0.5, 0)
    e.append(bruch(X, Y + 28, "L^e", "2", "#000000", 15))

    Ds = Diagramm(470, 520, 250, 220, 1.0, 1.0)
    e = abb.ebene("spannung", "Spannung im Element")
    e.append(Ds.achsen("x^e", "σ^e", [(0, "0"), (1, "L^e")], [], groesse=19))
    a = lambda t: 0.85 - 0.5 * t                      # Querschnitt wie oben, σ = N/A mit N = konst.
    e.append(Ds.kurve(lambda t: 0.3 / a(t), 0, 1, farbe=EX))
    e.append(Ds.kurve(punkte=[(0, 0.5), (1, 0.5)], farbe=FE))
    e.append(Ds.notiz(1, 0.3 / a(1), ["exakt"], EX, dx=-6, dy=-14, anker="end", groesse=14))
    e.append(Ds.notiz(0.05, 0.5, ["FEM: konstant"], FE, dy=-20, anker="start", groesse=14))
    e.append(Ds.linie(1, 0, 1, 0.86, GRAU, 0.9, "4 3"))
    return abb.speichern(ZIEL / "element-linear.svg")


# ---------------------------------------------------------------- 2 Quadratisches Element
def quadratisch():
    abb = Abbildung(800, 600, "Quadratisches Stabelement")
    xa, xb, y = 230, 560, 95
    xm = (xa + xb) / 2

    e = abb.ebene("element", "Element mit drei Knoten")
    e.append(_element_kasten(xa, xb, y, 22))
    for xx in (xa, xm, xb):
        e.append(kreis(xx, y, 4.6))
    e.append(text(xm + 110, y - 52, "E^e, A^e", GR))
    e.append(linie(xm + 92, y - 40, xm + 78, y - 18, GR, 0.9))
    e.append(mass(xa, y + 22, xb, y + 22, "L^e", abstand=-30))
    e.append(_x_achse(xa, y, "x^e", laenge=110))

    # dasselbe Element mit linear veränderlichem Querschnitt (Schritt „Linearer Querschnitt“), mit eigenen Freiheitsgraden
    s, a2, a1 = 0.5, 64, 28
    e = abb.ebene("element_alin", "Element mit linearem Querschnitt")
    e.append(polylinie([(xa, y - s * a2), (xb, y - s * a1), (xb, y + s * a1), (xa, y + s * a2)], GRAU, 1.0,
                       FARBE["bauteil"], schliessen=True))
    e.append(linie(xa, y, xb, y, "#555555", 2.2))
    for xx in (xa, xm, xb):
        e.append(kreis(xx, y, 4.6))
    e.append(text(xa - 12, y + s * a2 - 6, "A_2^e", GR, anker="end"))
    e.append(text(xb + 12, y + s * a1 + 8, "A_1^e", GR, anker="start"))
    e.append(text(xm + 110, y - s * (a1 + a2) / 2 - 34, "E^e, A^e(x^e)", GR))
    e.append(mass(xa, y + s * a2, xb, y + s * a2, "L^e", abstand=-28))
    e.append(_x_achse(xa, y, "x^e", laenge=110))
    e.append(_dof(xa, y, "p_2^e", s * a2, laenge=50))
    e.append(_dof(xm, y, "p_3^e", s * (a1 + a2) / 2, laenge=50))
    e.append(_dof(xb, y, "p_1^e", s * a1, laenge=50))

    e = abb.ebene("dof", "Elementfreiheitsgrade")
    e.append(_dof(xa, y, "p_2^e", 22, laenge=50))
    e.append(_dof(xm, y, "p_3^e", 22, laenge=50))
    e.append(_dof(xb, y, "p_1^e", 22, laenge=50))

    # Ansatz: Parabel durch drei Knotenwerte
    D = Diagramm(90, 500, 260, 220, 1.0, 1.0)
    pl, pm, pr = 0.25, 0.42, 0.88
    uq = lambda s: (2 * s * s - s) * pr + (1 - 3 * s + 2 * s * s) * pl + (4 * s - 4 * s * s) * pm
    e = abb.ebene("ansatz", "Quadratischer Ansatz")
    e.append(D.achsen("x^e", "u^e", [(0, "0"), (0.5, ""), (1, "L^e")], [], groesse=19))
    X, Y = D.px(0.5, 0)
    e.append(bruch(X, Y + 28, "L^e", "2", "#000000", 15))
    e.append(D.kurve(uq, 0, 1, farbe=FE))
    for sx, v, lab in ((0, pl, "p_2^e"), (0.5, pm, "p_3^e"), (1, pr, "p_1^e")):
        e.append(D.punkt(sx, v, FE, 3.8))
        e.append(D.linie(sx, 0, sx, v, GRAU, 0.9, "4 3"))
    e.append(D.text(0, pl, "p_2^e", FE, dx=-10, anker="end"))
    e.append(D.text(0.5, pm, "p_3^e", FE, dx=-6, dy=-20, anker="end"))
    e.append(D.text(1, pr, "p_1^e", FE, dx=10, anker="start"))
    e.append(D.text(0.68, uq(0.68), "u^e(x^e)", FE, dx=14, dy=22, anker="start"))

    # Ansatzfunktionen
    D2 = Diagramm(470, 500, 250, 220, 1.0, 1.0, ymin=-0.2)
    e = abb.ebene("formfkt", "Ansatzfunktionen")
    e.append(D2.achsen("x^e", "N", [(0.5, ""), (1, "L^e")], [(1, "1")], groesse=19))
    X, Y = D2.px(0.5, 0)
    e.append(bruch(X + 12, Y + 28, "L^e", "2", "#000000", 15))
    e.append(D2.linie(0, 1, 1, 1, GRAU, 0.9, "4 3"))
    e.append(D2.linie(1, -0.2, 1, 1, GRAU, 0.9, "4 3"))
    e.append(D2.kurve(lambda s: 2 * s * s - s, 0, 1, farbe=FE))
    e.append(D2.kurve(lambda s: 1 - 3 * s + 2 * s * s, 0, 1, farbe=FE, strich="9 5"))
    e.append(D2.kurve(lambda s: 4 * s - 4 * s * s, 0, 1, farbe="#8b0000", breite=2.4))
    e.append(D2.text(0.93, 0.8, "N_1^e", FE, dx=-12, anker="end"))
    e.append(D2.text(0.12, 0.93, "N_2^e", FE, anker="start"))
    e.append(D2.text(0.5, 1.0, "N_3^e", "#8b0000", dy=-20))
    return abb.speichern(ZIEL / "quadratisch.svg")


# ---------------------------------------------------------------- 3 Konischer Stab mit zwei quadratischen Elementen
def konisch_quadratisch():
    abb = Abbildung(820, 600, "Konischer Stab mit zwei quadratischen Elementen")
    x0, lp, y, s = 120, 540, 110, 0.45
    x1 = x0 + lp
    X = lambda xm: x0 + xm / L * lp

    e = abb.ebene("stab", "Stab")
    e.append(_konus(x0, x1, y, s, A0, A1))
    e.append(wandgelenk(x0, y, 60))
    e.append(loslager(x1, y, 12))
    e.append(_x_achse(x0, y))
    e.append(_kraft(x1 + 56, x1 + 136, y, "F", s * A1))

    e = abb.ebene("elemente", "Zwei Elemente, fünf Knoten")
    e.append(linie(X(500), y - s * A(500) - 8, X(500), y + s * A(500) + 8, FE, 1.6))
    for i in range(5):
        e.append(_knoten(X(i * 250), y))
    for i in range(2):
        e.append(nummer(X(250 + 500 * i), y - s * A0 - 30, i + 1, r=11))
    e.append(text(x0 - 6, y - s * A0 - 22, "p_1 = [0]", GR, 19))
    for i in range(1, 5):
        e.append(_dof(X(i * 250), y, f"p_{i + 1}", s * A(i * 250 + 60) if i < 4 else s * A1 + 4, laenge=40))

    # einzelne Elemente
    ye, ba, luecke = 330, 22, 70
    le = lp / 2
    e = abb.ebene("einzeln", "Einzelne Elemente")
    for i in range(2):
        xa = x0 - 30 + i * (le + luecke)
        xb, xm = xa + le, xa + le / 2
        n = i + 1
        e.append(_element_kasten(xa, xb, ye, ba))
        for xx in (xa, xm, xb):
            e.append(kreis(xx, ye, 4.2))
        e.append(nummer(xm, ye - 64, n, r=11))
        e.append(_x_achse(xa, ye, f"x^{{({n})}}", laenge=66))
        e.append(_dof(xa, ye, f"p_2^{{({n})}}", ba, laenge=40))
        e.append(_dof(xm, ye, f"p_3^{{({n})}}", ba, laenge=40))
        e.append(_dof(xb, ye, f"p_1^{{({n})}}", ba, laenge=40))
        e.append(mass(xa, ye + ba, xb, ye + ba, f"L^{{({n})}}", abstand=-30))
        e.append(text(xa - 8, ye + ba + 52, f"A_2^{{({n})}}", GR, 18, anker="start"))
        e.append(text(xb + 8, ye + ba + 52, f"A_1^{{({n})}}", GR, 18, anker="end"))
    e = abb.ebene("verbindung", "Verbindung Element – System")
    for i in range(2):
        xa = x0 - 30 + i * (le + luecke)
        for k in range(3):
            xs = X(500 * i + 250 * k)
            e.append(linie(xa + k * le / 2, ye - 6, xs, y + s * A(500 * i + 250 * k) + 6, GRAU, 0.9, "4 3"))

    # Besetzungsschema 5 × 5 (an Stelle der einzelnen Elemente)
    w, h = 66, 46
    MX, MY = 200, 250
    cx = lambda c: MX + c * w + w / 2
    cy = lambda r: MY + r * h + h / 2
    e = abb.ebene("raster", "Raster K_sys")
    for i in range(6):
        e.append(linie(MX, MY + i * h, MX + 5 * w, MY + i * h, "#d5d9de", 0.8))
        e.append(linie(MX + i * w, MY, MX + i * w, MY + 5 * h, "#d5d9de", 0.8))
    e.append(_klammer(MX - 4, MY - 4, MY + 5 * h + 4))
    e.append(_klammer(MX + 5 * w + 4, MY - 4, MY + 5 * h + 4, links=False))
    e.append(_fx(MX - 16, MY + 2.5 * h, "*K*_{sys} =", "#000000", 22, anker="end"))
    for c in range(5):
        e.append(text(cx(c), MY - 20, f"p_{c + 1}", GR, 18))
    for k, farbe in ((0, ROTF), (1, "#0050b4")):
        e = abb.ebene(f"block{k + 1}", f"Beitrag Element {k + 1}")
        e.append(f'<rect x="{f(MX + 2 * k * w + 4)}" y="{f(MY + 2 * k * h + 4)}" width="{f(3 * w - 8)}" '
                 f'height="{f(3 * h - 8)}" rx="6" fill="{farbe}" fill-opacity="0.08" stroke="{farbe}" '
                 f'stroke-width="1.4"/>')
        for r in range(2 * k, 2 * k + 3):
            for c in range(2 * k, 2 * k + 3):
                dy = (-11 if k == 0 else 11) if r == c == 2 else 0      # Mitte: beide Elemente addiert
                e.append(_fx(cx(c), cy(r) + dy, f"K^{{({k + 1})}}", farbe, 16))
    e = abb.ebene("nullen", "Nullen")
    for r in range(5):
        for c in range(5):
            if (r <= 1 and c >= 3) or (c <= 1 and r >= 3):
                e.append(_fx(cx(c), cy(r), "[0]", "#7a7a7a", 18))
    VX, QX = MX + 5 * w + 50, MX + 5 * w + 140
    e = abb.ebene("vektoren", "p_sys und q_sys")
    for xv in (VX, QX):
        e.append(_klammer(xv - 24, MY - 4, MY + 5 * h + 4))
        e.append(_klammer(xv + 24, MY - 4, MY + 5 * h + 4, links=False))
    for r in range(5):
        e.append(_fx(VX, cy(r), f"p_{r + 1}", GR, 18))
    for r, (lab, farbe) in enumerate((("q_1", LAST), ("[0]", "#000000"), ("[0]", "#000000"), ("[0]", "#000000"),
                                      ("F", LAST))):
        e.append(_fx(QX, cy(r), lab, farbe, 18))
    e.append(_fx((VX + QX) / 2, MY + 2.5 * h, "=", "#000000", 22))
    return abb.speichern(ZIEL / "konisch-quadratisch.svg")


def ergebnis_quadratisch():
    abb = Abbildung(860, 420, "Konischer Stab: quadratische Elemente")
    Du = Diagramm(110, 340, 280, 260, L, 1.6)
    Ds = Diagramm(530, 340, 280, 260, L, 260)
    e = abb.ebene("achsen", "Achsen")
    e.append(Du.achsen("x", "u [in mm]", [(0, "0"), (500, "500"), (1000, "1000")],
                       [(0.4, "0,4"), (0.8, "0,8"), (1.2, "1,2"), (1.6, "1,6")], raster=True))
    e.append(Ds.achsen("x", "σ [in MPa]", [(0, "0"), (500, "500"), (1000, "1000")],
                       [(50, "50"), (100, "100"), (150, "150"), (200, "200"), (250, "250")], raster=True))
    e.append(notiz(390, 372, ["x in mm"], "#444444", 13, anker="end"))
    e.append(notiz(810, 372, ["x in mm"], "#444444", 13, anker="end"))
    e = abb.ebene("exakt", "Exakte Lösung")
    e.append(Du.kurve(u_exakt, 0, L, farbe=EX))
    e.append(Ds.kurve(lambda x: F / A(x), 0, L, farbe=EX))
    e.append(Du.notiz(L, u_exakt(L), ["exakt"], EX, dx=-8, dy=-12, anker="end"))
    e.append(Ds.notiz(L, 250, ["exakt"], EX, dx=-8, dy=-6, anker="end"))

    for name, titel, amode, farbe, strich in (("akonst", "A konstant je Element", "mitte", HELL, "8 4"),
                                              ("alin", "A linear im Element", "linear", FE, None)):
        xk, p, u, sig, _ = stab_fem(2, 2, A, lambda x: 0.0, F, L, E, amode)
        e = abb.ebene(name, titel)
        e.append(Du.kurve(u, 0, L, farbe=farbe, strich=strich))
        for xx, pp in zip(xk, p):
            e.append(Du.punkt(xx, pp, farbe, 3.6))
        for st in _stueckweise(sig, 2, L):
            e.append(Ds.kurve(punkte=st, farbe=farbe, strich=strich))
        if amode == "mitte":
            e.append(Du.notiz(30, 1.30, ["A konstant: −6,8 %"], farbe, anker="start"))
            e.append(Ds.notiz(30, 212, ["A konstant: Treppe wie linear"], farbe, anker="start"))
        else:
            e.append(Du.notiz(30, 1.45, ["A linear: −0,49 %"], farbe, anker="start"))
            e.append(Ds.notiz(30, 236, ["A linear: linear je Element"], farbe, anker="start"))
    return abb.speichern(ZIEL / "ergebnis-quadratisch.svg")


# ---------------------------------------------------------------- 4 Lasten im Element
def lasten():
    abb = Abbildung(800, 620, "Lasten im Element")
    # oben: System mit Lasten zwischen den Knoten (Tafel „Innere Lasten“)
    x0, dx, y = 70, 120, 80
    e = abb.ebene("system", "Lasten zwischen den Knoten")
    e.append(f'<rect x="{x0}" y="{y - 7}" width="{4 * dx}" height="14" fill="{FARBE["bauteil"]}" stroke="#000" '
             f'stroke-width="1.0"/>')
    for i in range(5):
        e.append(_knoten(x0 + i * dx, y))
        e.append(_dof(x0 + i * dx, y + 40, f"p_{i + 1}", 0, laenge=36))
    e.append(laengslast((x0 + 2 * dx, y), (x0 + 3 * dx + 0.6 * dx, y), n=5))
    e.append(lastverlauf((x0 + 2 * dx, y), (x0 + 3.6 * dx, y), 16, 16, (0, -1), abstand=12, label="q(x)"))
    e.append(_kraft(x0 + 0.35 * dx, x0 + 0.75 * dx, y, "F_1", 7))
    e.append(_kraft(x0 + 4 * dx + 4, x0 + 4 * dx + 74, y, "F_2", 7))
    e.append(notiz(x0 + 4 * dx + 90, y + 4, ["am Knoten:", "direkt in"], "#444444", 15))
    e.append(_fx(x0 + 4 * dx + 156, y + 24, "*q*_{sys}^{∗}", "#444444", 19, anker="start"))
    e.append(notiz(x0 + 0.55 * dx, y + 80, ["im Element: ?"], ROTF, 15, anker="middle"))

    xa, xb, ye = 230, 560, 260
    le = xb - xa
    # Einzelkraft im Element
    e = abb.ebene("einzel", "Einzelkraft im Element")
    e.append(_element_kasten(xa, xb, ye, 20))
    e.append(kreis(xa, ye, 4.6))
    e.append(kreis(xb, ye, 4.6))
    e.append(_x_achse(xa, ye, "x^e", laenge=66))
    e.append(_kraft(xa + 2 / 3 * le, xa + 2 / 3 * le + 76, ye, "F", 20))   # beginnt am Angriffspunkt x_F
    e.append(linie(xa + 2 / 3 * le, ye + 20, xa + 2 / 3 * le, ye + 48, GR, 0.8))
    e.append(mass(xa, ye + 40, xa + 2 / 3 * le, ye + 40, "x_F = [2/3] L^e", abstand=0, hilfslinien=False))
    e.append(mass(xa, ye + 20, xb, ye + 20, "L^e", abstand=-56))

    yk = 450
    e = abb.ebene("einzel_knoten", "Ersatzlasten der Einzelkraft")
    e.append(_element_kasten(xa, xb, yk, 20))
    e.append(kreis(xa, yk, 4.6))
    e.append(kreis(xb, yk, 4.6))
    e.append(pfeil(xa - 80, yk, xa - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xa - 42, yk - 44, "1", "3", LAST, 20, rechts="F"))
    e.append(pfeil(xb + 4, yk, xb + 80, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xb + 38, yk - 44, "2", "3", LAST, 20, rechts="F"))
    e.append(notiz((xa + xb) / 2, yk + 50, ["näher am rechten Knoten → größerer Anteil rechts"], "#444444", 15,
                   anker="middle"))

    # konstante Linienlast
    e = abb.ebene("linie", "Konstante Linienlast")
    e.append(_element_kasten(xa, xb, ye, 20))
    e.append(kreis(xa, ye, 4.6))
    e.append(kreis(xb, ye, 4.6))
    e.append(laengslast((xa, ye), (xb, ye), n=8))
    e.append(lastverlauf((xa, ye), (xb, ye), 34, 34, (0, -1), abstand=26, label=""))
    e.append(text(xb + 14, ye - 26 - 34, "q_0", LAST, anker="start"))
    e.append(_x_achse(xa, ye + 34, "x^e", laenge=90))
    e.append(linie(xa, ye + 20, xa, ye + 40, GR, 0.8))
    e.append(mass(xa, ye + 20, xb, ye + 20, "L^e", abstand=-56))

    e = abb.ebene("linie_knoten", "Ersatzlasten der Linienlast")
    e.append(_element_kasten(xa, xb, yk, 20))
    e.append(kreis(xa, yk, 4.6))
    e.append(kreis(xb, yk, 4.6))
    e.append(pfeil(xa - 80, yk, xa - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xa - 42, yk - 44, "q_0 L^e", "2", LAST, 20))
    e.append(pfeil(xb + 4, yk, xb + 80, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xb + 42, yk - 44, "q_0 L^e", "2", LAST, 20))
    e.append(notiz((xa + xb) / 2, yk + 50, ["je die Hälfte an jeden Knoten"], "#444444", 15, anker="middle"))

    # linear veränderliche Linienlast: allgemein und als Dreieck
    def _element(yy):
        return [_element_kasten(xa, xb, yy, 20), kreis(xa, yy, 4.6), kreis(xb, yy, 4.6)]

    e = abb.ebene("linie_lin", "Linear veränderliche Linienlast")
    e.extend(_element(ye))
    e.append(laengslast((xa, ye), (xb, ye), n=8))
    e.append(lastverlauf((xa, ye), (xb, ye), 16, 44, (0, -1), abstand=26, label=""))
    e.append(text(xa - 10, ye - 26 - 16, "q_{x2}^e", LAST, anker="end"))
    e.append(text(xb + 12, ye - 26 - 44, "q_{x1}^e", LAST, anker="start"))
    e.append(_x_achse(xa, ye + 34, "x^e", laenge=90))
    e.append(linie(xa, ye + 20, xa, ye + 40, GR, 0.8))
    e.append(mass(xa, ye + 20, xb, ye + 20, "L^e", abstand=-56))

    e = abb.ebene("linie_lin_knoten", "Ersatzlasten der linearen Linienlast")
    e.extend(_element(yk))
    e.append(pfeil(xa - 80, yk, xa - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xa - 6, yk - 44, "L^e", "6", LAST, 19, rechts="(q_{x1}^e + 2 q_{x2}^e)", anker="end"))
    e.append(pfeil(xb + 4, yk, xb + 80, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xb + 6, yk - 44, "L^e", "6", LAST, 19, rechts="(2 q_{x1}^e + q_{x2}^e)", anker="start"))
    e.append(notiz((xa + xb) / 2, yk + 50, ["die schwerere Seite bekommt mehr"], "#444444", 15, anker="middle"))

    e = abb.ebene("dreieck", "Dreieckslast")
    e.extend(_element(ye))
    e.append(laengslast((xa, ye), (xb, ye), n=8))
    e.append(lastverlauf((xa, ye), (xb, ye), 0, 50, (0, -1), abstand=26, label=""))
    e.append(text(xb + 12, ye - 26 - 50, "q_0", LAST, anker="start"))
    e.append(_x_achse(xa, ye + 34, "x^e", laenge=90))
    e.append(linie(xa, ye + 20, xa, ye + 40, GR, 0.8))
    e.append(mass(xa, ye + 20, xb, ye + 20, "L^e", abstand=-56))
    xr = xa + 2 / 3 * le
    e.append(linie(xr, ye - 120, xr, ye + 20, GRAU, 1.0, "5 3"))
    e.append(pfeil(xr - 2, ye - 120, xr + 74, ye - 120, LAST, 2.2, (14, 9)))
    e.append(bruch(xr + 84, ye - 120, "q_0 L^e", "2", LAST, 17, anker="start"))
    e.append(notiz(xr - 8, ye - 128, ["Resultierende bei 2/3 L^e"], "#444444", 14, anker="end"))

    e = abb.ebene("dreieck_knoten", "Ersatzlasten der Dreieckslast")
    e.extend(_element(yk))
    e.append(pfeil(xa - 80, yk, xa - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xa - 42, yk - 44, "q_0 L^e", "6", LAST, 20))
    e.append(pfeil(xb + 4, yk, xb + 80, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xb + 42, yk - 44, "q_0 L^e", "3", LAST, 20))
    e.append(notiz((xa + xb) / 2, yk + 50, ["wie die Einzelkraft q_0 L^e / 2 bei 2/3 L^e"], "#444444", 15,
                   anker="middle"))

    e = abb.ebene("quad", "Quadratisches Element unter Linienlast")
    e.append(_element_kasten(xa, xb, yk, 20))
    xm = (xa + xb) / 2
    for xx in (xa, xm, xb):
        e.append(kreis(xx, yk, 4.6))
    e.append(pfeil(xa - 70, yk, xa - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xa - 38, yk - 44, "q_0 L^e", "6", LAST, 20))
    e.append(pfeil(xm - 76, yk, xm - 4, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xm - 40, yk + 46, "2 q_0 L^e", "3", LAST, 20))
    e.append(pfeil(xb + 4, yk, xb + 70, yk, LAST, 3.0, (18, 11)))
    e.append(bruch(xb + 38, yk - 44, "q_0 L^e", "6", LAST, 20))
    e.append(notiz(xm, yk + 96, ["Summe = q_0 L^e, Verteilung nach den Ansatzfunktionen"], "#444444", 15,
                   anker="middle"))
    return abb.speichern(ZIEL / "lasten.svg")


# ---------------------------------------------------------------- 4b Elementlasten im System: Dreieckslast
def system_linienlast():
    """Kragstab mit Dreieckslast q(x) = q0 x/L, zwei lineare Elemente (EA konstant)."""
    abb = Abbildung(800, 640, "Elementlasten im System")
    x0, lp = 110, 500
    x1, xm = x0 + lp, x0 + lp / 2
    qh = 46                                         # q0 in px

    y = 90
    e = abb.ebene("system", "System")
    e.append(f'<rect x="{x0}" y="{y - 8}" width="{lp}" height="16" fill="{FARBE["bauteil"]}" stroke="#000" '
             f'stroke-width="1.25"/>')
    e.append(einspannung(x0, y, 56))
    e.append(laengslast((x0, y), (x1, y), n=9))
    e.append(lastverlauf((x0, y), (x1, y), 0, qh, (0, -1), abstand=16))
    e.append(text(x1 + 12, y - 16 - qh, "q_0", LAST, anker="start"))
    e.append(text(x0 + 0.42 * lp, y - 16 - 0.42 * qh - 18, "q(x) = q_0 x / L", LAST, 18, anker="end"))
    e.append(_x_achse(x0, y + 30, "x", laenge=56))
    e.append(mass(x0, y + 8, x1, y + 8, "L", abstand=-44))
    e.append(text(x1 + 16, y + 6, "EA = konst.", "#000000", 16, anker="start"))

    y2 = 215
    e = abb.ebene("modell", "Zwei lineare Elemente")
    e.append(f'<rect x="{x0}" y="{y2 - 8}" width="{lp}" height="16" fill="{FARBE["bauteil"]}" stroke="#000" '
             f'stroke-width="1.25"/>')
    e.append(einspannung(x0, y2, 56))
    e.append(linie(xm, y2 - 16, xm, y2 + 16, FE, 1.6))
    for xx in (x0, xm, x1):
        e.append(_knoten(xx, y2))
    e.append(nummer((x0 + xm) / 2, y2 - 34, 1, r=11))
    e.append(nummer((xm + x1) / 2, y2 - 34, 2, r=11))
    e.append(text(x0 + 8, y2 + 40, "p_1 = [0]", GR, 19, anker="start"))
    e.append(_dof(xm, y2, "p_2", 8, laenge=42))
    e.append(_dof(x1, y2, "p_3", 8, laenge=42))

    # getrennte Elemente mit ihren Lasten und Ersatzlasten
    ye, le, luecke = 395, 230, 170
    xs = [x0 - 40, x0 - 40 + le + luecke]
    werte = [((0, qh / 2), ("q_0 L", "24"), ("q_0 L", "12")), ((qh / 2, qh), ("q_0 L", "6"), ("5 q_0 L", "24"))]
    e = abb.ebene("verbindung", "Verbindung Element – System")
    for i, xa in enumerate(xs):
        for k in range(2):
            ziel = [x0, xm, x1][i + k]
            e.append(linie(xa + k * le, ye - 20, ziel, y2 + 20, GRAU, 0.9, "4 3"))
    e = abb.ebene("elemente", "Elemente mit Elementlasten")
    for i, (xa, ((w0, w1), links, rechts)) in enumerate(zip(xs, werte)):
        n, xb = i + 1, xa + le
        e.append(_element_kasten(xa, xb, ye, 16))
        e.append(kreis(xa, ye, 4.6))
        e.append(kreis(xb, ye, 4.6))
        e.append(lastverlauf((xa, ye), (xb, ye), w0, w1, (0, -1), abstand=22))
        e.append(nummer((xa + xb) / 2, ye - 22 - w1 - 26, n, r=11))
        e.append(_dof(xa, ye + 52, f"p_2^{{({n})}}", -36, laenge=40))
        e.append(_dof(xb, ye + 52, f"p_1^{{({n})}}", -36, laenge=40))
        e.append(pfeil(xa - 66, ye, xa - 4, ye, LAST, 3.0, (16, 10)))
        e.append(bruch(xa - 36, ye - 40, *links, LAST, 17))
        e.append(pfeil(xb + 4, ye, xb + 66, ye, LAST, 3.0, (16, 10)))
        e.append(bruch(xb + 36, ye - 40, *rechts, LAST, 17))


    # zusammengebaute Knotenlasten
    yk = 585
    e = abb.ebene("knotenlasten", "Systemlastvektor")
    e.append(f'<rect x="{x0}" y="{yk - 8}" width="{lp}" height="16" fill="{FARBE["bauteil"]}" stroke="#000" '
             f'stroke-width="1.25"/>')
    e.append(einspannung(x0, yk, 56))
    for xx in (x0, xm, x1):
        e.append(_knoten(xx, yk))
    for xx, z, nn in ((xm, "6 q_0 L", "24"), (x1, "5 q_0 L", "24")):
        e.append(pfeil(xx + 4, yk, xx + 70, yk, LAST, 3.0, (16, 10)))
        e.append(bruch(xx + 38, yk - 40, z, nn, LAST, 17))
    e.append(bruch(x0 + 14, yk - 40, "q_0 L", "24", LAST, 17, links="q_1 +", anker="start"))
    return abb.speichern(ZIEL / "system-linienlast.svg")


# ---------------------------------------------------------------- Skizzen für das Lernblatt (Tabelle Elementlasten)
def lasten_skizzen():
    """Drei kleine Elemente mit den Parametern der Tabelle: Einzelkraft, konstante und lineare Linienlast."""
    abb = Abbildung(300, 140, "Skizzen Elementlasten")
    xa, xb, y = 40, 250, 78
    le = xb - xa

    def element(e):
        e.append(_element_kasten(xa, xb, y, 12))
        e.append(kreis(xa, y, 4.6))
        e.append(kreis(xb, y, 4.6))

    e = abb.ebene("einzel", "Einzelkraft")
    element(e)
    xf = xa + 2 / 3 * le
    e.append(pfeil(xf, y, xf + 56, y, LAST, 3.2, (18, 11)))
    e.append(text(xf + 28, y - 28, "F", LAST, 32))
    e.append(linie(xa, y + 12, xa, y + 34, GR, 0.8))
    e.append(linie(xf, y + 12, xf, y + 34, GR, 0.8))
    e.append(pfeil(xa, y + 30, xf, y + 30, GR, 1.0, (9, 6)))
    e.append(text(xa + 2 / 6 * le, y + 54, "x_F", GR, 28))

    e = abb.ebene("konstant", "Konstante Linienlast")
    element(e)
    e.append(laengslast((xa, y), (xb, y), n=6))
    e.append(lastverlauf((xa, y), (xb, y), 28, 28, (0, -1), abstand=18))
    e.append(text(xb + 10, y - 34, "q_0", LAST, 30, anker="start"))

    e = abb.ebene("linear", "Linear veränderliche Linienlast")
    element(e)
    e.append(laengslast((xa, y), (xb, y), n=6))
    e.append(lastverlauf((xa, y), (xb, y), 12, 48, (0, -1), abstand=18))
    e.append(text(xa - 6, y - 26, "q_{x2}^e", LAST, 30, anker="end"))
    e.append(text(xb + 8, y - 52, "q_{x1}^e", LAST, 30, anker="start"))
    return abb.speichern(ZIEL / "lasten-skizzen.svg")


# ---------------------------------------------------------------- 5 Hängender Stab unter Eigengewicht
def eigengewicht():
    abb = Abbildung(800, 580, "Hängender Stab unter Eigengewicht mit FEM")
    y0, y1 = 70, 470
    ym = (y0 + y1) / 2

    def decke(xs, b=40):
        teile = [linie(xs - b, y0, xs + b, y0, "#000000", 2.0)]
        for i in range(7):
            xx = xs - b + 4 + i * (2 * b - 8) / 6
            teile.append(linie(xx, y0, xx + 8, y0 - 8, "#000000", 0.8))
        return "".join(teile)

    def stab(xs):
        return (f'<rect x="{xs - 9}" y="{y0}" width="18" height="{y1 - y0}" fill="{FARBE["bauteil"]}" '
                f'stroke="#000" stroke-width="1.25"/>')

    xs = 120
    e = abb.ebene("system", "System")
    e.append(stab(xs))
    e.append(decke(xs))
    e.append(laengslast((xs, y0), (xs, y1), n=9))
    e.append(lastverlauf((xs, y0), (xs, y1), 20, 20, (1, 0), abstand=18))
    e.append(text(xs + 46, y0 + 0.3 * (y1 - y0), "q_0", LAST, anker="start"))
    e.append(linie(xs - 72, y1, xs - 12, y1, GR, 0.9))
    e.append(pfeil(xs - 24, y0, xs - 24, y0 + 56, KO, 1.25, (9, 6)))
    e.append(text(xs - 30, y0 + 46, "x", KO, 21, anker="end"))
    e.append(mass(xs - 64, y0, xs - 64, y1, "L", abstand=0, hilfslinien=False))
    e.append(pfeil(40, y0 + 130, 40, y0 + 200, LAST, 3.0, (18, 11)))
    e.append(text(32, y0 + 172, "g", LAST, 22, anker="end"))
    e.append(text(xs, y1 + 24, "EA = konst.", "#000000", 16))

    # FE-Modell: zwei Elemente, Freiheitsgrade nach unten
    x2 = 270
    e = abb.ebene("modell", "Zwei lineare Elemente")
    e.append(stab(x2))
    e.append(decke(x2))
    e.append(linie(x2 - 14, ym, x2 + 14, ym, FE, 1.6))
    for yy in (y0, ym, y1):
        e.append(kreis(x2, yy, 4.4))
    e.append(nummer(x2 - 34, (y0 + ym) / 2, 1, r=11))
    e.append(nummer(x2 - 34, (ym + y1) / 2, 2, r=11))
    e.append(freiheitsgrad(x2, ym, "p_2", winkel=-90, laenge=44, label_seite=1, label_abstand=14))
    e.append(freiheitsgrad(x2, y1, "p_3", winkel=-90, laenge=44, label_seite=1, label_abstand=14))
    e.append(text(x2 - 16, y0 + 22, "p_1 = [0]", GR, 18, anker="end"))

    # Knotenlasten nach dem Zusammenbau
    x3 = 270
    e = abb.ebene("knotenlasten", "Knotenlasten")
    for yy, (z, n_) in ((ym, ("q_0 L", "2")), (y1, ("q_0 L", "4"))):
        e.append(pfeil(x3 + 34, yy + 4, x3 + 34, yy + 64, LAST, 3.0, (18, 11)))
        e.append(bruch(x3 + 48, yy + 36, z, n_, LAST, 18, anker="start"))
    e.append(pfeil(x3 + 34, y0 + 6, x3 + 34, y0 + 66, LAST, 3.0, (18, 11)))
    e.append(bruch(x3 + 48, y0 + 38, "q_0 L", "4", LAST, 18, anker="start", links="q_1 +"))

    # Diagramme rechts (dimensionslos wie in V2)
    Du = Diagramm(470, 240, 280, 150, 1.0, 0.55)
    Dn = Diagramm(470, 500, 280, 170, 1.0, 1.05)
    e = abb.ebene("achsen", "Achsen")
    e.append(Du.achsen("x", "", [(0.5, ""), (1, "L")], [(0.25, "0,25"), (0.5, "0,5")], raster=True, groesse=16))
    e.append(Dn.achsen("x", "", [(0.5, ""), (1, "L")], [(0.5, "0,5"), (1, "1")], raster=True, groesse=16))
    for D in (Du, Dn):
        X, Y = D.px(0.5, 0)
        e.append(bruch(X, Y + 26, "L", "2", "#000000", 15))
    X, Y = Du.px(0, 0.55)
    e.append(bruch(X - 12, Y - 30, "u EA", "q_0 L^2", "#000000", 16, anker="end"))
    X, Y = Dn.px(0, 1.05)
    e.append(bruch(X - 12, Y - 30, "N", "q_0 L", "#000000", 16, anker="end"))
    e.append(Du.kurve(lambda x: x * (2 - x) / 2, 0, 1, farbe=EX))
    e.append(Dn.kurve(lambda x: 1 - x, 0, 1, farbe=EX))
    e.append(Du.notiz(0.14, 0.42, ["exakt"], EX, groesse=13))
    e.append(Dn.notiz(0.06, 0.95, ["exakt"], EX, dx=14, groesse=13, anker="start"))

    xk, p, u, sig, _ = stab_fem(2, 1, lambda x: 1.0, lambda x: 1.0, 0.0, 1.0, 1.0)
    e = abb.ebene("fem", "FEM, zwei lineare Elemente")
    e.append(Du.kurve(punkte=list(zip(xk, p)), farbe=FE))
    for xx, pp in zip(xk, p):
        e.append(Du.punkt(xx, pp, FE, 3.8))
    e.append(Du.notiz(0.98, p[-1], ["Knoten exakt"], FE, dx=-6, dy=30, anker="end", groesse=13))
    stufen = [(0, sig(0.25)), (0.5, sig(0.25)), (0.5, sig(0.75)), (1, sig(0.75))]
    e.append(Dn.flaeche([(0, 0)] + stufen + [(1, 0)], FARBE["bereich_nl"], 0.9))
    e.append(Dn.kurve(punkte=stufen, farbe=FE))
    e.append(Dn.kurve(lambda x: 1 - x, 0, 1, farbe=EX))
    for xx in (0.25, 0.75):
        e.append(Dn.punkt(xx, sig(xx), FE, 3.6))
    e.append(Dn.notiz(0.78, 0.25, ["in Elementmitte", "exakt"], FE, dx=8, dy=-44, anker="start", groesse=13))

    e = abb.ebene("quad", "Ein quadratisches Element")
    xk, p, u, sig, _ = stab_fem(1, 2, lambda x: 1.0, lambda x: 1.0, 0.0, 1.0, 1.0)
    e.append(Du.kurve(u, 0, 1, farbe="#8b0000", strich="7 5", breite=2.4))
    e.append(Dn.kurve(sig, 0, 1 - 1e-9, farbe="#8b0000", strich="7 5", breite=2.4))
    e.append(Du.notiz(0.55, 0.22, ["1 quadratisches", "Element = exakt"], "#8b0000", groesse=13))
    return abb.speichern(ZIEL / "eigengewicht.svg")


# ---------------------------------------------------------------- 6 Zusammenfassung: Elementkatalog
def zusammenfassung():
    abb = Abbildung(1000, 760, "Zusammenfassung Vorlesung 4")
    sp = [(30, "Lineares Element", "linear"), (510, "Quadratisches Element", "quadratisch")]
    bw = 460
    zeilen = [100, 205, 320, 480, 650]               # Element, N^e, K^e (EA konst.), K^e (A linear), q^e
    trenn = [150, 262, 400, 572]
    for xk, titel, id_ in sp:
        e = abb.ebene(id_, titel)
        e.append(f'<rect x="{xk}" y="20" width="{bw}" height="720" rx="8" fill="#ffffff" stroke="#c9ced6" '
                 f'stroke-width="1.2"/>')
        e.append(text(xk + bw / 2, 44, titel, "#000000", 23))
        xa, xb, y = xk + 100, xk + bw - 100, zeilen[0]
        e.append(_element_kasten(xa, xb, y, 14))
        knoten = [xa, xb] if id_ == "linear" else [xa, (xa + xb) / 2, xb]
        for xx in knoten:
            e.append(kreis(xx, y, 4.2))
        e.append(_dof(xa, y, "p_2^e", 14, laenge=34))
        e.append(_dof(xb, y, "p_1^e", 14, laenge=34))
        if id_ != "linear":
            e.append(_dof((xa + xb) / 2, y, "p_3^e", 14, laenge=34))
        for yy in trenn:
            e.append(linie(xk + 16, yy, xk + bw - 16, yy, "#e3e6ea", 1.0))
        yk, yl = zeilen[2], zeilen[3]
        if id_ == "linear":
            e.append(_fx(xk + 20, zeilen[1], "*N*^e =", "#000000", 19, anker="start"))
            svg, _ = _matrix(xk + 110, zeilen[1] - 26, [[("", "x^e", "L^e"), ("[1] −", "x^e", "L^e")]], 90, 52, 18)
            e.append(svg)
            e.append(_fx(xk + 20, yk - 10, "*K*^e =", "#000000", 19, anker="start"))
            e.append(_bruch(xk + 130, yk - 10, "", "E^e A^e", "L^e", "", "#000000", 18))
            svg, _ = _matrix(xk + 180, yk - 10 - 30, [["[1]", "−[1]"], ["−[1]", "[1]"]], 44, 30, 18)
            e.append(svg)
            e.append(notiz(xk + 20, yk + 50, ["für E^e A^e = konst."], "#444444", 15))
            e.append(_fx(xk + 20, yl - 10, "*K*^e =", "#000000", 19, anker="start"))
            e.append(_bruch(xk + 160, yl - 10, "", "E^e (A_1^e + A_2^e)", "[2] L^e", "", "#000000", 18))
            svg, _ = _matrix(xk + 250, yl - 10 - 30, [["[1]", "−[1]"], ["−[1]", "[1]"]], 44, 30, 18)
            e.append(svg)
            e.append(notiz(xk + 20, yl + 58, ["für A^e(x^e) linear: mittlere Fläche"], "#444444", 15))
        else:
            e.append(_fx(xk + 20, zeilen[1] - 24, "*N*^e = (N_1^e  N_2^e  N_3^e)", "#000000", 19, anker="start"))
            e.append(notiz(xk + 20, zeilen[1] + 12, ["drei Parabeln, je 1 am eigenen Knoten"], "#444444", 15))
            e.append(_fx(xk + 20, yk - 10, "*K*^e =", "#000000", 19, anker="start"))
            e.append(_bruch(xk + 130, yk - 10, "", "E^e A^e", "3 L^e", "", "#000000", 18))
            svg, _ = _matrix(xk + 180, yk - 10 - 45, [["[7]", "[1]", "−[8]"], ["[1]", "[7]", "−[8]"],
                                                      ["−[8]", "−[8]", "[16]"]], 44, 30, 18)
            e.append(svg)
            e.append(notiz(xk + 20, yk + 50, ["für E^e A^e = konst."], "#444444", 15))
            e.append(_fx(xk + 20, yl - 10, "*K*^e =", "#000000", 19, anker="start"))
            e.append(_bruch(xk + 96, yl - 10, "", "E^e", "[6] L^e", "", "#000000", 18))
            svg, _ = _matrix(xk + 128, yl - 10 - 45, [
                ["[11] A_1^e + [3] A_2^e", "A_1^e + A_2^e", "−[4] ([3] A_1^e + A_2^e)"],
                ["A_1^e + A_2^e", "[3] A_1^e + [11] A_2^e", "−[4] (A_1^e + [3] A_2^e)"],
                ["−[4] ([3] A_1^e + A_2^e)", "−[4] (A_1^e + [3] A_2^e)", "[16] (A_1^e + A_2^e)"]], 100, 32, 14)
            e.append(svg)
            e.append(notiz(xk + 20, yl + 58, ["für A^e(x^e) linear: eigene Matrix, kein Mittelwert"], "#444444", 15))

    e = abb.ebene("lasten", "Elementlastvektor")
    for xk, _t, id_ in sp:
        e.append(_fx(xk + 20, zeilen[4], "*q*^e =", "#000000", 19, anker="start"))
        e.append(_bruch(xk + 118, zeilen[4], "", "L^e", "6", "", "#000000", 18))
        if id_ == "linear":
            svg, _ = _matrix(xk + 140, zeilen[4] - 30, [["[2] q_{x1}^e + q_{x2}^e"], ["q_{x1}^e + [2] q_{x2}^e"]],
                             150, 30, 18, farbe="#000000")
        else:
            svg, _ = _matrix(xk + 140, zeilen[4] - 45, [["q_{x1}^e"], ["q_{x2}^e"], ["[2] (q_{x1}^e + q_{x2}^e)"]],
                             150, 30, 18, farbe="#000000")
        e.append(svg)
        e.append(notiz(xk + 20, zeilen[4] + 54, ["Linienlast linear: q_{x2}^e links → q_{x1}^e rechts",
                                                  "konstant: q_{x1}^e = q_{x2}^e = q_0"], "#444444", 14))
    return abb.speichern(ZIEL / "zusammenfassung.svg")


# ---------------------------------------------------------------- Bilder für die Übungsnotebooks
def element_quadratisch_hinweis():
    """Hinweisbild: quadratisches Stabelement mit linearem Querschnitt, Freiheitsgraden und Linienlast."""
    abb = Abbildung(800, 260, "Quadratisches Stabelement")
    xa, xb, y, s = 230, 560, 120, 0.5
    a2, a1 = 64, 30
    xm = (xa + xb) / 2
    e = abb.ebene("element", "Element")
    e.append(polylinie([(xa, y - s * a2), (xb, y - s * a1), (xb, y + s * a1), (xa, y + s * a2)], GRAU, 1.0,
                       FARBE["bauteil"], schliessen=True))
    e.append(linie(xa, y, xb, y, "#555555", 2.2))
    for xx in (xa, xm, xb):
        e.append(kreis(xx, y, 4.6))
    e.append(text(xa - 12, y + s * a2 - 4, "A_2^e, q_{x2}^e", GR, anker="end"))
    e.append(text(xb + 12, y + s * a1 + 14, "A_1^e, q_{x1}^e", GR, anker="start"))
    e.append(text(xm + 90, y - s * (a1 + a2) / 2 - 30, "E^e", GR))
    e.append(mass(xa, y + s * a2, xb, y + s * a2, "L^e", abstand=-30))
    e.append(_x_achse(xa, y, "x^e", laenge=100))
    e.append(_dof(xa, y, "p_2^e", s * a2, laenge=46))
    e.append(_dof(xm, y, "p_3^e", s * (a1 + a2) / 2, laenge=46))
    e.append(_dof(xb, y, "p_1^e", s * a1, laenge=46))
    return abb.speichern(ZIEL / "element-quadratisch-hinweis.svg")


def aufgabe_konisch_quadratisch_fe():
    """FE-Modell zur Übung 04-stab-konisch-quadratisch: zwei quadratische Elemente, fünf Freiheitsgrade."""
    abb = Abbildung(820, 320, "Konischer Stab: quadratische Elemente und Freiheitsgrade")
    x0, lp, y, s = 120, 540, 130, 0.45
    x1 = x0 + lp
    X = lambda xm: x0 + xm / L * lp
    e = abb.ebene("modell", "Modell")
    e.append(_konus(x0, x1, y, s, A0, A1))
    e.append(wandgelenk(x0, y, 60))
    e.append(loslager(x1, y, 12))
    e.append(linie(X(500), y - s * A(500) - 8, X(500), y + s * A(500) + 8, FE, 1.6))   # Elementgrenze
    for i in range(2):
        e.append(nummer(X(250 + 500 * i), y + s * A0 + 20, i + 1, r=10))
        e.append(mass(X(500 * i), y + s * A0, X(500 * (i + 1)), y + s * A0, f"L^{{({i + 1})}}", abstand=-58))
    for i in range(5):
        e.append(kreis(X(i * 250), y, 4.6))
    e.append(text(x0, y - s * A0 - 20, "p_1 = [0]", GR, 20))
    for i in range(1, 5):
        e.append(_dof(X(i * 250), y, f"p_{i + 1}", s * A(i * 250 + 60) if i < 4 else s * A1 + 4, laenge=40))
    e.append(_kraft(x1 + 56, x1 + 136, y, "F", s * A1))
    return abb.speichern(ZIEL / "aufgabe-konisch-quadratisch-fe.svg")


def aufgabe_haengend_fe():
    """FE-Modelle zur Übung 04-konisch-haengend-fem: zwei lineare bzw. zwei quadratische Elemente,
    Knoten von oben nach unten."""
    abb = Abbildung(760, 600, "Hängender konischer Stab: Elemente und Freiheitsgrade")
    y0, y1, hs = 100, 500, 0.5
    Y = lambda xm: y0 + xm / L * (y1 - y0)

    def modell(e, xs, nk, titel, mass_links):
        e.append(text(xs, 30, titel, "#000000", 18))
        e.append(polylinie([(xs - hs * A0, y0), (xs + hs * A0, y0), (xs + hs * A1, y1), (xs - hs * A1, y1)],
                           "#000000", 1.25, FARBE["bauteil"], schliessen=True))
        e.append(linie(xs, y0, xs, y1, GRAU, 0.8, "8 3 2 3"))
        e.append(linie(xs - hs * A0 - 20, y0, xs + hs * A0 + 20, y0, "#000000", 2.0))      # Decke
        for i in range(9):
            xx = xs - hs * A0 - 16 + i * (2 * hs * A0 + 32) / 8
            e.append(linie(xx, y0, xx + 8, y0 - 8, "#000000", 0.8))
        ym = Y(L / 2)
        e.append(linie(xs - hs * A(L / 2) - 8, ym, xs + hs * A(L / 2) + 8, ym, FE, 1.6))   # Elementgrenze
        for i in range(2):
            e.append(nummer(xs + hs * A0 + 48, Y(L / 4 + i * L / 2), i + 1, r=10))
        if mass_links:
            xm = xs - hs * A0 - 40
            for i in range(2):
                e.append(mass(xm, Y(i * L / 2), xm, Y((i + 1) * L / 2), f"L^{{({i + 1})}}", abstand=0,
                              hilfslinien=False))
            for yy in (y0, ym, y1):
                e.append(linie(xm - 8, yy, xs - hs * A(L * (yy - y0) / (y1 - y0)) - 6, yy, GR, 0.9))
        e.append(text(xs + hs * A0 + 12, y0 + 24, "p_1 = [0]", GR, 18, anker="start"))
        for k in range(1, nk):
            yy = Y(k * L / (nk - 1))
            e.append(kreis(xs, yy, 4.4))
            e.append(freiheitsgrad(xs, yy, f"p_{k + 1}", winkel=-90, laenge=40, label_seite=-1,
                                   label_abstand=hs * A(k * L / (nk - 1)) + 10))
        e.append(kreis(xs, y0, 4.4))
        e.append(kraft(xs, y1 + 44, -90, "F", laenge=50, ziehend=True, label_seite=1))

    e = abb.ebene("modell", "Modelle")
    modell(e, 220, 3, "a) zwei lineare Elemente", True)
    modell(e, 560, 5, "b) zwei quadratische Elemente", False)
    xk = 560 - hs * A0 - 30                                # x nach unten, links vom Stab
    e.append(pfeil(xk, y0, xk, y0 + 56, KO, 1.25, (9, 6)))
    e.append(text(xk - 8, y0 + 46, "x", KO, 21, anker="end"))
    return abb.speichern(ZIEL / "aufgabe-haengend-fe.svg")


def aufgabe_eigenlast_fe():
    """System und FE-Modelle zur Übung 04-haengend-eigenlast-fem: hängender Stab, oben dünn (A0/10), unten dick
    (A0); a) zwei lineare, b) zwei quadratische Elemente gleicher Länge, c) zwei quadratische mit L/3 und 2L/3."""
    abb = Abbildung(1000, 600, "Hängender Stab unter Eigenlast: System und FE-Modelle")
    y0, y1, hs, Lg = 100, 500, 0.1, 10000.0
    Y = lambda xm: y0 + xm / Lg * (y1 - y0)
    Aq = lambda xm: 80 + 720 * xm / Lg

    def stab(e, xs):
        e.append(polylinie([(xs - hs * 80, y0), (xs + hs * 80, y0), (xs + hs * 800, y1), (xs - hs * 800, y1)],
                           "#000000", 1.25, FARBE["bauteil"], schliessen=True))
        e.append(linie(xs, y0, xs, y1, GRAU, 0.8, "8 3 2 3"))
        e.append(linie(xs - 40, y0, xs + 40, y0, "#000000", 2.0))                            # Decke
        for i in range(7):
            xx = xs - 36 + i * 72 / 6
            e.append(linie(xx, y0, xx + 8, y0 - 8, "#000000", 0.8))

    # System
    xs = 150
    e = abb.ebene("system", "System")
    e.append(text(xs + 10, 30, "System", "#000000", 18))
    stab(e, xs)
    e.append(laengslast((xs, y0 + 8), (xs, y1 - 4), n=8))
    e.append(lastverlauf((xs + hs * 800 + 14, y0), (xs + hs * 800 + 14, y1), 6, 60, (1, 0), abstand=0))
    e.append(text(xs + hs * 800 + 62, y0 + 0.45 * (y1 - y0), "q_x(x)", LAST, 18, anker="start"))
    e.append(pfeil(xs - 22, y0 + 4, xs - 22, y0 + 60, KO, 1.25, (9, 6)))
    e.append(text(xs - 28, y0 + 50, "x", KO, 21, anker="end"))
    e.append(mass(xs - 104, y0, xs - 104, y1, "L", abstand=0, hilfslinien=False))
    e.append(linie(xs - 112, y1, xs - hs * 800 - 4, y1, GR, 0.9))
    e.append(text(xs + 14, y0 + 30, "A_0/10", "#000000", 16, anker="start"))
    e.append(text(xs, y1 + 26, "A_0", "#000000", 16))
    e.append(pfeil(22, y0 + 230, 22, y0 + 300, LAST, 3.0, (18, 11)))
    e.append(text(16, y0 + 272, "g", LAST, 22, anker="end"))

    def modell(e, xs, typ, grenze, titel):
        e.append(text(xs, 30, titel, "#000000", 17))
        stab(e, xs)
        knoten = [0.0, grenze, Lg]
        e.append(linie(xs - hs * Aq(grenze) - 8, Y(grenze), xs + hs * Aq(grenze) + 8, Y(grenze), FE, 1.6))
        for i in range(2):
            e.append(nummer(xs + hs * Aq(Lg) + 26, Y((knoten[i] + knoten[i + 1]) / 2), i + 1, r=10))
        pos = knoten if typ == 1 else [0.0, grenze / 2, grenze, (grenze + Lg) / 2, Lg]
        e.append(text(xs + 16, y0 + 24, "p_1 = [0]", GR, 17, anker="start"))
        e.append(kreis(xs, y0, 4.4))
        for k, xm in enumerate(pos[1:], start=2):
            e.append(kreis(xs, Y(xm), 4.4))
            e.append(freiheitsgrad(xs, Y(xm), f"p_{k}", winkel=-90, laenge=34, label_seite=-1,
                                   label_abstand=hs * Aq(xm) + 10))

    e = abb.ebene("modell", "Modelle")
    modell(e, 410, 1, Lg / 2, "a) 2 lineare")
    modell(e, 640, 2, Lg / 2, "b) 2 quadratische")
    modell(e, 870, 2, Lg / 3, "c) L/3 und 2L/3")
    return abb.speichern(ZIEL / "aufgabe-eigenlast-fe.svg")


if __name__ == "__main__":
    for fn in (einstieg, element_linear, quadratisch, konisch_quadratisch, ergebnis_quadratisch, lasten,
               system_linienlast, lasten_skizzen,
               eigengewicht, zusammenfassung, element_quadratisch_hinweis, aufgabe_konisch_quadratisch_fe,
               aufgabe_haengend_fe, aufgabe_eigenlast_fe):
        print(fn())
