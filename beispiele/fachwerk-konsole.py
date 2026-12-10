import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Wandkonsole: Fachwerk mit Stabelementen")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt

    ROT, DUNKELROT, BLAU, GRUEN, GRAU = "#d40000", "#8b0000", "#0050b4", "#006414", "#9a9a9a"
    plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "stix", "font.size": 14})
    return BLAU, GRAU, GRUEN, ROT, mo, np, plt


@app.cell
def _(mo):
    # Größere Schrift für Hörsaal und Beamer (Text, Tabellen, Regler)
    mo.Html("""<style>
      .markdown.prose { font-size: 1.25rem; }
      .markdown.prose table { font-size: 1.15rem; }
      marimo-slider, marimo-radio, marimo-switch { zoom: 1.3; }
      .marimo-cell img { max-width: 100%; height: auto; }
    </style>""")
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Wandkonsole: Fachwerk mit Stabelementen

    Beispiel aus Vorlesung 5: Zwei Stäbe sind an der Wand in den Knoten $A$ und $B$ gelenkig gelagert und
    tragen am freien Knoten $K$ die Kraft $F$. Stab (1) liegt waagerecht, Stab (2) schräg. Alle Stäbe:
    $E = 210\,000\,\text{MPa}$, $A = 100\,\text{mm}^2$; $L = 1000\,\text{mm}$, $F = 10\,\text{kN}$.
    Auf Wunsch kommt ein dritter Stab (3) von oben dazu.

    > Welcher Stab zieht, welcher drückt? Wie ändern sich die Stabkräfte, wenn der Schrägstab flacher wird?
    > Was passiert mit Stab (1), wenn der dritte Stab symmetrisch dazukommt?
    """)
    return


@app.cell
def _(mo):
    hb = mo.ui.slider(0.3, 2.0, step=0.1, value=1.0, label="Lage von $B$: $h/L$", show_value=True)
    phi = mo.ui.slider(-180, 180, step=15, value=0, label="Richtung $\\varphi$ der Kraft in °", show_value=True)
    kraft = mo.ui.slider(0, 20, step=1, value=10, label="Betrag $F$ in kN", show_value=True)
    dritter = mo.ui.switch(value=False, label="dritter Stab")
    hc = mo.ui.slider(0.3, 2.0, step=0.1, value=1.0, label="Lage von $C$: $h_3/L$", show_value=True)
    ueber = mo.ui.slider(0, 200, step=10, value=50, label="Überhöhung", show_value=True)
    mo.vstack([
        mo.hstack([hb, ueber], justify="start", gap=3),
        mo.hstack([kraft, phi], justify="start", gap=3),
        mo.hstack([dritter, hc], justify="start", gap=3),
        mo.md(r"$\varphi = 0°$: senkrecht nach unten, $\varphi > 0$: von der Wand weg gedreht."),
    ])
    return dritter, hb, hc, kraft, phi, ueber


@app.cell
def _(np):
    E, A, L = 210000.0, 100.0, 1000.0

    def fachwerk(knoten, staebe, lager, lasten):
        """FEM wie in der Vorlesung. knoten: {Name: (x, y)} in der Reihenfolge der Systemfreiheitsgrade;
        staebe: [(linker Knoten, rechter Knoten, E, A)]; lager: Menge gesperrter (Knoten, 0 = waagerecht | 1 = senkrecht);
        lasten: {(Knoten, Richtung): Kraft}. Je Knoten zwei Systemfreiheitsgrade (erst waagerecht, dann senkrecht)."""
        namen = list(knoten)
        n = 2 * len(namen)
        idx = {(k, r): 2 * i + r for i, k in enumerate(namen) for r in (0, 1)}
        Ksys = np.zeros((n, n))
        elemente = []
        for li, re, Ee, Ae in staebe:
            (xa, ya), (xb, yb) = knoten[li], knoten[re]
            Le = np.hypot(xb - xa, yb - ya)
            c, s = (xb - xa) / Le, (yb - ya) / Le
            # Elementfreiheitsgrade p^e = (p1^e, p2^e, p3^e, p4^e): rechts waagerecht, links waagerecht,
            # rechts senkrecht, links senkrecht
            Te = np.array([[c, 0, s, 0], [0, c, 0, s]])              # p_L^e = T^e p^e
            KLe = Ee * Ae / Le * np.array([[1.0, -1.0], [-1.0, 1.0]])  # Normalkraftstab (V3)
            Ke = Te.T @ KLe @ Te
            Lam = np.zeros((4, n))                                   # p^e = Λ^e p_sys
            for i, g in enumerate([(re, 0), (li, 0), (re, 1), (li, 1)]):
                Lam[i, idx[g]] = 1.0
            Ksys += Lam.T @ Ke @ Lam
            elemente.append(dict(Le=Le, alpha=np.degrees(np.arctan2(s, c)), Te=Te, Lam=Lam, E=Ee, A=Ae))
        q = np.zeros(n)
        for g, Fg in lasten.items():
            q[idx[g]] += Fg
        gesperrt = sorted(idx[g] for g in lager)
        frei = [i for i in range(n) if i not in gesperrt]
        p = np.zeros(n)
        p[frei] = np.linalg.solve(Ksys[np.ix_(frei, frei)], q[frei])
        lagerkraft = {g: Ksys[idx[g]] @ p - q[idx[g]] for g in lager}
        for el in elemente:
            pL = el["Te"] @ el["Lam"] @ p                          # lokale Verschiebungen (rechts, links)
            el["eps"] = (pL[0] - pL[1]) / el["Le"]                 # ε^e = N^e' p_L^e
            el["sigma"] = el["E"] * el["eps"]
            el["S"] = el["A"] * el["sigma"]
        return idx, Ksys, p, elemente, lagerkraft

    return A, E, L, fachwerk


@app.cell
def _(A, E, L, dritter, fachwerk, hb, hc, kraft, np, phi):
    # Knoten in der Reihenfolge der Systemfreiheitsgrade: B (p1, p2), A (p3, p4), K (p5, p6), C (p7, p8)
    knoten = {"B": (0.0, -hb.value * L), "A": (0.0, 0.0), "K": (L, 0.0)}
    staebe = [("A", "K", E, A), ("B", "K", E, A)]
    if dritter.value:
        knoten["C"] = (0.0, hc.value * L)
        staebe.append(("C", "K", E, A))
    wand = [k for k in knoten if k != "K"]
    lager = {(k, r) for k in wand for r in (0, 1)}
    F = kraft.value * 1000.0
    _ph = np.radians(phi.value)
    Fx, Fy = F * np.sin(_ph), -F * np.cos(_ph)
    idx, Ksys, p, elemente, lagerkraft = fachwerk(knoten, staebe, lager, {("K", 0): Fx, ("K", 1): Fy})
    return F, Fx, Fy, elemente, idx, knoten, lagerkraft, p, staebe, wand


@app.cell
def _(F, GRAU, GRUEN, L, ROT, BLAU, elemente, idx, knoten, mo, np, p, plt, staebe, ueber, wand, Fx, Fy):
    # Systemskizze: Wand mit Festlagern, unverformte Lage grau, verformte Lage farbig nach Stabkraft
    from matplotlib.patches import Polygon as _Polygon, Circle as _Circle
    _ys = [xy[1] for xy in knoten.values()]
    _ymin, _ymax = min(_ys) - 0.3 * L, max(max(_ys), 0) + 0.3 * L
    _xmin, _xmax = -0.32 * L, 1.55 * L
    _breite = 7.2
    _hoehe = float(np.clip(_breite * (_ymax - _ymin) / (_xmax - _xmin), 3.0, 9.0))
    _figs, _axs = plt.subplots(figsize=(_breite, _hoehe))

    # Wand: senkrechte Linie mit Schraffur, Festlager als Dreiecke zwischen Wand und Knoten
    _xw = -0.12 * L
    _axs.plot([_xw, _xw], [_ymin + 0.08 * L, _ymax - 0.08 * L], color="k", lw=1.8)
    for _y in np.arange(_ymin + 0.1 * L, _ymax - 0.08 * L, 0.06 * L):
        _axs.plot([_xw - 0.05 * L, _xw], [_y - 0.05 * L, _y], color="k", lw=0.8)
    for _k in wand:
        _x, _y = knoten[_k]
        _axs.add_patch(_Polygon([(_x, _y), (_xw, _y + 0.07 * L), (_xw, _y - 0.07 * L)], closed=True,
                                facecolor="#d9d9d9", edgecolor="k", lw=1.0, zorder=3))

    # Koordinatensystem unten rechts, abseits der Freiheitsgrade
    _o = np.array([_xmax - 0.34 * L, _ymin + 0.06 * L])
    _axs.annotate("", xy=tuple(_o + [0, 0.2 * L]), xytext=tuple(_o),
                  arrowprops=dict(arrowstyle="-|>", color=GRUEN, lw=1.2), zorder=6)
    _axs.text(*(_o + [0.04 * L, 0.18 * L]), "$y$", color=GRUEN, fontsize=16)
    _axs.annotate("", xy=tuple(_o + [0.2 * L, 0]), xytext=tuple(_o),
                  arrowprops=dict(arrowstyle="-|>", color=GRUEN, lw=1.2), zorder=6)
    _axs.text(*(_o + [0.25 * L, 0]), "$x$", color=GRUEN, fontsize=16, ha="center", va="center")

    # unverformt (grau gestrichelt) und verformt (farbig, Strichstärke ~ |S|)
    _fak = ueber.value
    def _neu(k):
        return np.array(knoten[k]) + _fak * np.array([p[idx[(k, 0)]], p[idx[(k, 1)]]])
    _Smax = max(max(abs(el["S"]) for el in elemente), 1e-9)
    for (_li, _re, _, _), _el in zip(staebe, elemente):
        _a, _b = np.array(knoten[_li]), np.array(knoten[_re])
        _axs.plot(*zip(_a, _b), color=GRAU, lw=1.0, ls="--", zorder=1)
    for _i, ((_li, _re, _, _), _el) in enumerate(zip(staebe, elemente)):
        _a, _b = _neu(_li), _neu(_re)
        _S = _el["S"]
        if abs(_S) < 1e-6 * max(F, 1.0) or F == 0:
            _farbe, _lw = GRAU, 2.0
        else:
            _farbe, _lw = (ROT if _S > 0 else BLAU), 1.5 + 7.0 * abs(_S) / _Smax
        _axs.plot(*zip(_a, _b), color=_farbe, lw=_lw, solid_capstyle="round", zorder=2)
        # Stabnummer seitlich der Stabmitte
        _m = (_a + _b) / 2
        _d = (_b - _a) / np.linalg.norm(_b - _a)
        _nrm = np.array([-_d[1], _d[0]])
        if (_nrm[1] < 0) != (knoten[_li][1] < 0):     # Stäbe unterhalb von A: Nummer unten, sonst oben
            _nrm = -_nrm
        _pos = _m + 0.09 * L * _nrm
        _axs.text(*_pos, f"({_i + 1})", ha="center", va="center", fontsize=15, zorder=6)
    for _k in knoten:
        _axs.add_patch(_Circle(tuple(_neu(_k)), 0.018 * L, facecolor="white", edgecolor="k", lw=1.2, zorder=5))
    # Knotennamen (Lager grün links neben der Wand-Schraffur, K oben)
    for _k in wand:
        _axs.text(-0.27 * L, knoten[_k][1], f"${_k}$", color=GRUEN, fontsize=17, ha="center", va="center")
    _pk = np.array(knoten["K"])

    # Freiheitsgrade an der unverformten Lage: waagerecht nach rechts, senkrecht nach oben
    _ld = 0.17 * L
    for _k in knoten:
        _x, _y = knoten[_k]
        for _r, (_dx, _dy) in ((0, (1, 0)), (1, (0, 1))):
            _axs.annotate("", xy=(_x + _ld * _dx, _y + _ld * _dy), xytext=(_x, _y),
                          arrowprops=dict(arrowstyle="-|>", color=GRUEN, lw=2.2, mutation_scale=16), zorder=6)
            _nr = idx[(_k, _r)] + 1
            if _r == 0:
                _axs.text(_x + 0.8 * _ld, _y - 0.07 * L, f"$p_{{{_nr}}}$", color=GRUEN, fontsize=15,
                          ha="center", va="center", zorder=8)
            else:
                _axs.text(_x - 0.06 * L, _y + 0.8 * _ld, f"$p_{{{_nr}}}$", color=GRUEN, fontsize=15,
                          ha="center", va="center", zorder=8)

    # Kraft F am unverformten Knoten K (lineare Rechnung), rot und kräftig
    if F > 0:
        _e = np.array([Fx, Fy]) / F
        _end = _pk + 0.38 * L * _e
        _axs.annotate("", xy=tuple(_end), xytext=tuple(_pk + 0.03 * L * _e),
                      arrowprops=dict(arrowstyle="-|>", color=ROT, lw=3, mutation_scale=22), zorder=7)
        _nf = np.array([-_e[1], _e[0]])
        if _nf[0] < 0:
            _nf = -_nf
        _axs.text(*(_pk + 0.24 * L * _e + 0.08 * L * _nf), "$F$", color=ROT, fontsize=18, ha="center", va="center")
    # Name K in die Richtung, die am weitesten von Kraft und Stäben entfernt ist
    _richt = [np.array(knoten[_li]) - np.array(knoten["K"]) for (_li, _, _, _) in staebe]
    _richt += [np.array([1.0, 0.0]), np.array([0.0, 1.0]),          # Freiheitsgrade und ihre Namen
               np.array([0.8 * _ld, -0.07 * L]), np.array([-0.06 * L, 0.8 * _ld])]
    if np.linalg.norm(_neu("K") - _pk) > 1e-9:
        _richt.append(_neu("K") - _pk)                                    # verschobener Knoten
    if F > 0:
        _richt.append(np.array([Fx, Fy]))
    _wk = [np.arctan2(_r[1], _r[0]) for _r in _richt]
    _best = max(np.radians(np.arange(-180, 180, 10)),
                key=lambda t: min(abs((t - w + np.pi) % (2 * np.pi) - np.pi) for w in _wk))
    _lk = np.array([np.cos(_best), np.sin(_best)])
    _axs.text(*(_pk + 0.12 * L * _lk), "$K$", fontsize=17, ha="center", va="center")

    _axs.set_xlim(_xmin, _xmax); _axs.set_ylim(_ymin, _ymax)
    _axs.set_aspect("equal"); _axs.axis("off")
    _figs.subplots_adjust(0, 0, 1, 1)
    mo.vstack([
        _figs,
        mo.md(f"Grau gestrichelt: unverformt, mit Freiheitsgraden (grün) und Last $F$ am unverformten Knoten; "
              f"farbig: verformt, {ueber.value}-fach überhöht. "
              "Zug rot, Druck blau, Nullstab grau; die Strichstärke wächst mit $|S^e|$."),
    ])
    return


@app.cell
def _(F, Fx, Fy, elemente, idx, knoten, lagerkraft, mo, np, p, wand):
    def kz(v, fmt):
        """Zahl mit deutschem Komma und echtem Minus (Tabelle außerhalb von Formeln)."""
        s = format(0.0 if abs(v) < 5e-12 else v, fmt)
        return s.replace(".", ",").replace("-", "−")

    def art(S):
        if abs(S) < 1e-6 * max(F, 1.0):
            return "Nullstab"
        return "Zug" if S > 0 else "Druck"

    _zeilen = "".join(
        f"| ({e + 1}) | {kz(el['alpha'], '.1f')}° | {kz(el['Le'], '.1f')} | {kz(el['S'] / 1000, '.3f')} | "
        f"{art(el['S'])} | {kz(el['sigma'], '.1f')} | {kz(el['eps'] * 1000, '.4f')} |\n"
        for e, el in enumerate(elemente))
    _stab = ("**Stäbe**\n\n"
             "| Stab | $\\alpha^e$ | $L^e$ in mm | $S^e$ in kN | | $\\sigma^e$ in MPa | $\\varepsilon^e$ in ‰ |\n"
             "|:-:|:-:|:-:|:-:|:-:|:-:|:-:|\n" + _zeilen)

    _i, _j = idx[("K", 0)] + 1, idx[("K", 1)] + 1
    _vers = ("**Verschiebung des Knotens $K$**\n\n"
             "| | waagerecht | senkrecht |\n|:--|:-:|:-:|\n"
             f"| Freiheitsgrad | $p_{_i}$ | $p_{_j}$ |\n"
             f"| in mm | {kz(p[_i - 1], '.3f')} | {kz(p[_j - 1], '.3f')} |\n")

    _lz = "".join(
        f"| ${k}$ | $q_{{{idx[(k, 0)] + 1}}}$ = {kz(lagerkraft[(k, 0)] / 1000, '.3f')} | "
        f"$q_{{{idx[(k, 1)] + 1}}}$ = {kz(lagerkraft[(k, 1)] / 1000, '.3f')} |\n" for k in wand)
    _summe = np.array([sum(lagerkraft[(k, r)] for k in wand) for r in (0, 1)])
    _lager = ("**Lagerkräfte** in kN (aus den gestrichenen Zeilen: $q_i = \\sum_j K_{sys,ij}\\,p_j$)\n\n"
              "| Lager | waagerecht | senkrecht |\n|:-:|:-:|:-:|\n" + _lz +
              f"| Summe | {kz(_summe[0] / 1000, '.3f')} | {kz(_summe[1] / 1000, '.3f')} |\n"
              f"| Kraft $F$ | {kz(Fx / 1000, '.3f')} | {kz(Fy / 1000, '.3f')} |\n")
    mo.vstack([mo.md(_stab), mo.hstack([mo.md(_vers), mo.md(_lager)], justify="start", gap=3)])
    return art, kz


@app.cell
def _(Fx, Fy, art, elemente, kz, mo, np):
    if len(elemente) == 2:
        # Knotengleichgewicht am Knoten K: S1 e1 + S2 e2 = F (e^e Einheitsvektor von links nach rechts)
        _e = np.array([[np.cos(np.radians(el["alpha"])), np.sin(np.radians(el["alpha"]))] for el in elemente]).T
        _S = np.linalg.solve(_e, np.array([Fx, Fy]))
        _a2 = kz(elemente[1]["alpha"], ".1f")
        _z = "".join(
            f"| ({e + 1}) | {kz(elemente[e]['S'] / 1000, '.3f')} | {kz(_S[e] / 1000, '.3f')} | {art(_S[e])} |\n"
            for e in range(2))
        _aus = mo.md(
            "**Vergleich mit der TM (Knotenpunktverfahren).** Gleichgewicht am Knoten $K$, Stabkräfte als Zug angesetzt:\n\n"
            "$$\\sum F_x = 0:\\ -S^{(1)} - S^{(2)}\\cos\\alpha^{(2)} + F_x = 0, \\qquad "
            "\\sum F_y = 0:\\ -S^{(2)}\\sin\\alpha^{(2)} + F_y = 0$$\n\n"
            f"mit $\\alpha^{{(2)}} = {_a2.replace(',', '{,}')}°$.\n\n"
            "| Stab | FEM $S^e$ in kN | TM in kN | |\n|:-:|:-:|:-:|:-:|\n" + _z +
            "\nDie Werte sind **gleich**: Ohne Linienlast ist die Verschiebung im Stab linear, der lineare Ansatz "
            "ist exakt. Mit Knotenlasten genügt ein Element je Stab. Das System ist statisch bestimmt, die TM braucht "
            "für die Kräfte keine Steifigkeiten."
        )
    else:
        _aus = mo.md(
            "**Vergleich mit der TM.** Mit drei Stäben gibt es am Knoten $K$ drei unbekannte Stabkräfte, aber nur "
            "zwei Gleichgewichtsbedingungen: Das System ist **einfach statisch unbestimmt**. Die TM braucht "
            "zusätzlich die Verformungen (Verträglichkeit, z. B. über die Formänderungsarbeit). "
            "Die FEM rechnet genau wie vorher, nur mit einer Elementsteifigkeitsmatrix mehr im Zusammenbau."
        )
    _aus
    return


@app.cell
def _(mo):
    mo.vstack([
        mo.md(r"""
    ## Was die FEM hier rechnet

    1. **Element:** Jeder Stab ist ein Fachwerkstab mit vier Elementfreiheitsgraden
       $\mathbf{p}^e = (p_1^e, p_2^e, p_3^e, p_4^e)^\mathsf{T}$ (rechter Knoten waagerecht, linker waagerecht,
       rechter senkrecht, linker senkrecht). Die Transformation projiziert sie auf die Stabachse:
       $\mathbf{p}_L^e = \mathbf{T}^e\mathbf{p}^e$ mit
       $\mathbf{T}^e = \begin{pmatrix} \cos\alpha^e & 0 & \sin\alpha^e & 0 \\ 0 & \cos\alpha^e & 0 & \sin\alpha^e \end{pmatrix}$.
       Aus dem Normalkraftstab $\mathbf{K}_L^e = \frac{E^eA^e}{L^e}\begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix}$ wird
       $\mathbf{K}^e = \mathbf{T}^{e\mathsf{T}}\mathbf{K}_L^e\mathbf{T}^e$.
    2. **Zusammenbau:** $\mathbf{p}^e = \boldsymbol{\Lambda}^e\mathbf{p}_{sys}$,
       $\mathbf{K}_{sys} = \sum_e \boldsymbol{\Lambda}^{e\mathsf{T}}\mathbf{K}^e\boldsymbol{\Lambda}^e$. Die Knoten sind
       $B$ ($p_1, p_2$), $A$ ($p_3, p_4$), $K$ ($p_5, p_6$); der dritte Stab bringt $C$ ($p_7, p_8$) dazu, damit $K$
       seine Nummern behält.
    3. **Lager:** Die Wandknoten sind Festlager, ihre Freiheitsgrade sind null. Es bleiben nur $p_5$, $p_6$: ein
       2×2-System. Die gestrichenen Zeilen liefern danach die Lagerkräfte.
    4. **Auswertung:** $\varepsilon^e = \mathbf{N}^{e\prime}\mathbf{T}^e\boldsymbol{\Lambda}^e\mathbf{p}_{sys}$,
       $\sigma^e = E^e\varepsilon^e$, Stabkraft $S^e = A^e\sigma^e$ (Zug positiv).
    """),
        mo.accordion({
            "Warum wird Stab (1) mit drei symmetrischen Stäben zum Nullstab?": mo.md(r"""
    Mit $C$ bei $h_3 = h$ ist das System symmetrisch zur Waagerechten durch $A$ und $K$, die senkrechte Last
    antimetrisch. Der Knoten $K$ verschiebt sich deshalb nur senkrecht ($p_5 = 0$). Stab (1) liegt waagerecht: Eine
    senkrechte Verschiebung dreht ihn nur (Tangente statt Kreisbahn), sie verlängert ihn nicht. Also $S^{(1)} = 0$.
    Drehen Sie die Kraft oder verschieben Sie $C$: Dann trägt Stab (1) wieder mit.
    """),
            "Warum wird die Verschiebung bei flachem Schrägstab so groß?": mo.md(r"""
    Die senkrechte Last muss vom Schrägstab allein getragen werden: $S^{(2)} = F_y/\sin\alpha^{(2)}$. Bei kleinem
    Winkel wird die Stabkraft groß, und eine senkrechte Verschiebung $p_6$ verlängert den Stab nur um
    $p_6\sin\alpha^{(2)}$: Das System ist in dieser Richtung weich.
    """),
        }),
    ])
    return


if __name__ == "__main__":
    app.run()
