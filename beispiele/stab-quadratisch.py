import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Konischer Stab: lineare und quadratische Elemente")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt

    ROT, DUNKELROT, BLAU, GRUEN, GRAU = "#d40000", "#8b0000", "#0050b4", "#006414", "#9a9a9a"
    plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "stix", "font.size": 14})

    from matplotlib.ticker import FuncFormatter
    # Achsenbeschriftung mit deutschem Komma
    KOMMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    return BLAU, DUNKELROT, FuncFormatter, GRAU, GRUEN, KOMMA, ROT, mo, np, plt


@app.cell
def _(mo):
    # Größere Schrift für Hörsaal und Beamer (Text, Tabellen, Regler)
    mo.Html("""<style>
      .markdown.prose { font-size: 1.25rem; }
      .markdown.prose table { font-size: 1.15rem; }
      marimo-slider, marimo-radio { zoom: 1.3; }
      .marimo-cell img { max-width: 100%; height: auto; }
    </style>""")
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Konischer Stab: lineare und quadratische Elemente

    Beispiel aus Vorlesung 4: Stab mit $A(x) = A_0 - (A_0 - A_1)\,x/L$, links gelagert, rechts Zugkraft $F$.
    $E = 70\,000\,\text{MPa}$, $L = 1000\,\text{mm}$, $F = 5000\,\text{N}$, $A_0 = 100\,\text{mm}^2$.

    Jedes Element ist **linear** (2 Knoten) oder **quadratisch** (3 Knoten, einer in der Mitte). Der Querschnitt
    im Element ist entweder **linear** veränderlich (wie der Stab) oder **konstant** mit dem Wert in der
    Elementmitte.

    > Wie viele lineare Elemente brauchen Sie, um mit zwei quadratischen gleichzuziehen?
    > Was bringt der quadratische Ansatz, wenn der Querschnitt im Element konstant ist?
    """)
    return


@app.cell
def _(mo):
    n = mo.ui.slider(1, 20, step=1, value=2, label="Anzahl Elemente $n$", show_value=True)
    typ = mo.ui.radio(options=["linear", "quadratisch"], value="quadratisch", label="Elementtyp", inline=True)
    qs = mo.ui.radio(options=["linear", "konstant"], value="linear", label="Querschnitt im Element", inline=True)
    verh = mo.ui.slider(0.1, 1.0, step=0.05, value=0.2, label="Verjüngung $A_1/A_0$", show_value=True)
    mo.vstack([mo.hstack([n, verh], justify="start", gap=3), mo.hstack([typ, qs], justify="start", gap=3)])
    return n, qs, typ, verh


@app.cell
def _(np, verh):
    E, L, F, A0 = 70000.0, 1000.0, 5000.0, 100.0
    A1 = verh.value * A0

    def A(x):
        return A0 - (A0 - A1) / L * x

    def u_exakt(x):
        if abs(A0 - A1) < 1e-12:
            return F * x / (E * A0)
        return F * L / (E * (A0 - A1)) * np.log(A0 / A(x))

    # Gauß-Integration mit 3 Punkten: exakt für alle Integranden dieser Vorlesung
    _G = [(-np.sqrt(0.6), 5 / 9), (0.0, 8 / 9), (np.sqrt(0.6), 5 / 9)]

    def N(k, s):
        """Ansatzfunktionen und Ableitungen nach s = x^e/L^e, Reihenfolge (p1^e rechts, p2^e links[, p3^e Mitte])."""
        if k == 1:
            return np.array([s, 1 - s]), np.array([1.0, -1.0])
        return (np.array([2 * s * s - s, 1 - 3 * s + 2 * s * s, 4 * s - 4 * s * s]),
                np.array([4 * s - 1, 4 * s - 3, 4 - 8 * s]))

    def fem(n, k, quer):
        """FEM wie in der Vorlesung: Elementmatrizen, Inzidenzmatrizen, Zusammenbau, Lösung."""
        Le = L / n
        nn = n * k + 1
        Ksys = np.zeros((nn, nn))
        Lam = []
        for e in range(n):
            # Elementfreiheitsgrade -> Systemfreiheitsgrade (von links nach rechts nummeriert)
            d = [e + 1, e] if k == 1 else [2 * e + 2, 2 * e, 2 * e + 1]
            La = np.zeros((len(d), nn))
            for i, j in enumerate(d):
                La[i, j] = 1.0
            Lam.append(La)
            xa = e * Le
            Ke = np.zeros((len(d), len(d)))
            for g, w in _G:
                s = (g + 1) / 2
                a = A(xa + s * Le) if quer == "linear" else A(xa + Le / 2)
                _, dN = N(k, s)
                Ke += E * a * np.outer(dN, dN) / Le ** 2 * w / 2 * Le
            Ksys += La.T @ Ke @ La
        qsys = np.zeros(nn)
        qsys[-1] = F
        p = np.zeros(nn)                       # Randbedingung p_1 = 0: erste Zeile/Spalte streichen
        p[1:] = np.linalg.solve(Ksys[1:, 1:], qsys[1:])

        def verlauf(m=40):
            xs, us, ss = [], [], []
            for e in range(n):
                sv = np.linspace(0, 1, m)
                pe = Lam[e] @ p
                xs.append(e * Le + sv * Le)
                us.append(np.array([N(k, t)[0] @ pe for t in sv]))
                ss.append(np.array([E * (N(k, t)[1] @ pe) / Le for t in sv]))
            return xs, us, ss

        return Le, Ksys, p, verlauf

    return A, A1, E, F, L, fem, u_exakt


@app.cell
def _(A, A1, GRAU, GRUEN, ROT, n, np, plt, qs, typ):
    # Systemskizze: Lager links, Zugkraft F rechts, Elemente mit Knoten
    from matplotlib.patches import Polygon as _Polygon
    _A0 = 100.0
    _k = 1 if typ.value == "linear" else 2
    _h0, _h1 = 0.13, 0.13 * A1 / _A0
    _figs, _axs = plt.subplots(figsize=(7.2, 2.6))
    _axs.add_patch(_Polygon([(0, _h0), (1, _h1), (1, -_h1), (0, -_h0)], closed=True,
                            facecolor="#e6e6e6", edgecolor="k", lw=1.2))
    _axs.plot([0, 1], [0, 0], color=GRAU, lw=0.8, ls=(0, (8, 3, 2, 3)))
    _le = 1 / n.value
    for _e in range(n.value):
        _xa, _xb = _e * _le, (_e + 1) * _le
        if qs.value == "konstant":
            _hm = 0.13 * A((_e + 0.5) * _le * 1000) / _A0
            _axs.plot([_xa, _xa, _xb, _xb, _xa], [-_hm, _hm, _hm, -_hm, -_hm], color=ROT, lw=1.0, ls="--")
        else:
            _ha, _hb = 0.13 * A(_xa * 1000) / _A0, 0.13 * A(_xb * 1000) / _A0
            _axs.plot([_xa, _xa, _xb, _xb, _xa], [-_ha, _ha, _hb, -_hb, -_ha], color=ROT, lw=1.0, ls="--")
    _xk = np.linspace(0, 1, n.value * _k + 1)
    _axs.plot(_xk, 0 * _xk, "o", ms=5, mfc="white", mec="k", zorder=5)
    _axs.plot([0, 0], [-0.2, 0.2], color="k", lw=1.6)  # Wand mit Schraffur
    for _y in np.linspace(-0.17, 0.2, 8):
        _axs.plot([-0.025, 0], [_y - 0.025, _y], color="k", lw=0.8)
    _axs.add_patch(_Polygon([(1, 0), (0.983, -0.04), (1.017, -0.04)], closed=True,
                            facecolor="#d9d9d9", edgecolor="k", lw=1.0))   # Loslager
    _axs.plot([0.975, 1.025], [-0.05, -0.05], color="k", lw=1.0)
    _axs.annotate("", xy=(0.09, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=GRUEN, lw=1.2))
    _axs.text(0.1, -0.005, "$x$", color=GRUEN, va="center", fontsize=16)
    _axs.annotate("", xy=(1.17, 0), xytext=(1.01, 0),
                  arrowprops=dict(arrowstyle="-|>", color="#d40000", lw=3, mutation_scale=22))
    _axs.text(1.09, 0.035, "$F$", color="#d40000", ha="center", fontsize=18)
    _axs.set_xlim(-0.05, 1.2); _axs.set_ylim(-0.24, 0.24)
    _axs.set_aspect("equal"); _axs.axis("off")
    _figs.subplots_adjust(0, 0, 1, 1)
    _figs
    return


@app.cell
def _(A, BLAU, F, KOMMA, L, ROT, fem, n, np, plt, qs, typ, u_exakt):
    k = 1 if typ.value == "linear" else 2
    Le, Ksys, p, verlauf = fem(n.value, k, qs.value)
    xs, us, ss = verlauf()
    x = np.linspace(0, L, 400)
    xk = np.arange(n.value * k + 1) * Le / k

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.plot(x, u_exakt(x), color=BLAU, lw=2, label="exakt")
    for _i, (_x, _u) in enumerate(zip(xs, us)):
        ax1.plot(_x, _u, color=ROT, lw=1.6, label="FEM" if _i == 0 else None)
    ax1.plot(xk, p, "o", color=ROT, ms=4)
    ax1.set_xlabel("$x$ in mm"); ax1.set_ylabel("$u$ in mm"); ax1.grid(alpha=0.3); ax1.legend(loc="upper left")

    ax2.plot(x, F / A(x), color=BLAU, lw=2, label="exakt")
    for _i, (_x, _s) in enumerate(zip(xs, ss)):
        ax2.plot(_x, _s, color=ROT, lw=1.6, label="FEM" if _i == 0 else None)
    ax2.set_xlabel("$x$ in mm"); ax2.set_ylabel(r"$\sigma$ in MPa"); ax2.set_ylim(0, None)
    ax2.grid(alpha=0.3); ax2.legend(loc="upper left")
    for _ax in (ax1, ax2):
        _ax.xaxis.set_major_formatter(KOMMA); _ax.yaxis.set_major_formatter(KOMMA)
    fig.tight_layout()
    fig
    return Ksys, k, p, ss


@app.cell
def _(A, F, L, k, mo, n, p, ss, u_exakt):
    fu = (p[-1] - u_exakt(L)) / u_exakt(L) * 100
    smax = max(s_.max() for s_ in ss)
    fs = (smax - F / A(L)) / (F / A(L)) * 100

    def kz(v, fmt):
        """Zahl mit deutschem Komma (Tabelle außerhalb von Formeln)."""
        return format(v, fmt).replace(".", ",")

    mo.md(
        f"**{n.value} Elemente, {n.value * k + 1} Systemfreiheitsgrade**\n\n"
        f"| | FEM | exakt | Fehler |\n|:--|:-:|:-:|:-:|\n"
        f"| Verschiebung am Stabende $u(L)$ in mm | {kz(p[-1], '.4f')} | {kz(u_exakt(L), '.4f')} | {kz(fu, '+.2f')} % |\n"
        f"| maximale Spannung in MPa | {kz(smax, '.1f')} | {kz(F / A(L), '.1f')} | {kz(fs, '+.2f')} % |\n"
    )
    return


@app.cell
def _(A, BLAU, DUNKELROT, F, FuncFormatter, KOMMA, L, ROT, fem, k, n, np, plt, qs, u_exakt):
    # Konvergenz über der Zahl der Freiheitsgrade, beide Elementtypen mit dem gewählten Querschnitt
    figk, axk = plt.subplots(figsize=(8, 4.2))
    for _kk, _farbe, _name in ((1, ROT, "linear"), (2, DUNKELROT, "quadratisch")):
        _dof, _eu, _es = [], [], []
        for _m in range(1, 41 if _kk == 1 else 21):
            _Le, _K, _p, _v = fem(_m, _kk, qs.value)
            _dof.append(_m * _kk + 1)
            _eu.append(abs(_p[-1] - u_exakt(L)) / u_exakt(L) * 100)
            _es.append(abs(max(s_.max() for s_ in _v(8)[2]) - F / A(L)) / (F / A(L)) * 100)
        axk.loglog(_dof, _eu, color=_farbe, lw=1.8, label=f"{_name}: $u(L)$")
        axk.loglog(_dof, _es, color=_farbe, lw=1.4, ls="--", label=f"{_name}: max. $\\sigma$")
        if _kk == k:
            _i = n.value - 1
            axk.plot([_dof[_i]], [_eu[_i]], "o", color="k", ms=5)
    axk.axhline(1, color="#9a9a9a", ls=":", lw=1)
    axk.set_xlabel("Systemfreiheitsgrade"); axk.set_ylabel("Fehler")
    axk.set_title(f"Konvergenz (Querschnitt im Element {qs.value})", fontsize=14)
    axk.grid(alpha=0.3, which="both"); axk.legend(fontsize=11, ncol=2)
    axk.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g} %".replace(".", ",")))
    axk.xaxis.set_major_formatter(KOMMA)
    figk.tight_layout()
    figk
    return


@app.cell
def _(Ksys, mo, np):
    if Ksys.shape[0] <= 7:
        zeilen = r" \\ ".join(" & ".join("0" if abs(v) < 1e-9 else f"{v:.0f}" for v in z) for z in Ksys)
        _aus = mo.md(
            "**Systemsteifigkeitsmatrix** $\\mathbf{K}_{sys} = \\sum_e \\boldsymbol{\\Lambda}^{e\\mathsf{T}}"
            "\\mathbf{K}^e\\boldsymbol{\\Lambda}^e$ in N/mm (vor dem Einarbeiten der Randbedingung):\n\n"
            f"$$\\begin{{pmatrix}} {zeilen} \\end{{pmatrix}}$$\n\n"
            "Beim quadratischen Element sind die drei Knoten eines Elements alle gekoppelt: Das Band wird breiter."
        )
    else:
        _belegt = np.count_nonzero(np.abs(Ksys) > 1e-9)
        _aus = mo.md(
            f"**Systemsteifigkeitsmatrix:** {Ksys.shape[0]} × {Ksys.shape[1]}, davon nur {_belegt} von "
            f"{Ksys.size} Einträgen besetzt. (Bis 7 Freiheitsgrade wird die Matrix angezeigt.)"
        )
    _aus
    return


if __name__ == "__main__":
    app.run()
