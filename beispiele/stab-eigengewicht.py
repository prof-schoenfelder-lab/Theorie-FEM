import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Hängender Stab unter Eigengewicht")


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
    # Hängender Stab unter Eigengewicht

    Beispiel aus Vorlesung 4 (Übung `04-konisch-haengend-fem`): Ein Stahlstab hängt an der Decke und trägt sein
    Eigengewicht $q(x) = \rho\,g\,A(x)$ und eine Kraft $F$ am unteren Ende. $E = 210\,000\,\text{MPa}$,
    $L = 10\,000\,\text{mm}$, $A_0 = 100\,\text{mm}^2$ oben, $\rho = 7850\,\text{kg/m}^3$, $g = 9{,}81\,\text{m/s}^2$.
    Querschnitt und Last sind in jedem Element linear, die Last kommt über $\mathbf{q}^e = \int \mathbf{N}^{e\mathsf{T}} q\,\mathrm{d}x^e$
    in die Knoten.

    > Mit $A_1/A_0 = 1$ und $F = 0$: Wann sind die Knotenverschiebungen exakt?
    > Wie sehen Normalkraft und Spannung mit linearen und mit quadratischen Elementen aus?
    > Warum ist die Spannung am unteren Ende so schwer zu treffen?
    """)
    return


@app.cell
def _(mo):
    n = mo.ui.slider(1, 10, step=1, value=2, label="Anzahl Elemente $n$", show_value=True)
    typ = mo.ui.radio(options=["linear", "quadratisch"], value="linear", label="Elementtyp", inline=True)
    verh = mo.ui.slider(0.1, 1.0, step=0.05, value=0.2, label="Verjüngung $A_1/A_0$", show_value=True)
    kraft = mo.ui.slider(0, 100, step=5, value=50, label="Kraft $F$ in N", show_value=True)
    mo.vstack([mo.hstack([n, typ], justify="start", gap=3), mo.hstack([verh, kraft], justify="start", gap=3)])
    return kraft, n, typ, verh


@app.cell
def _(kraft, np, verh):
    E, L, A0 = 210000.0, 10000.0, 100.0
    RG = 7.85e-6 * 9.81                      # rho g in N/mm³
    A1 = verh.value * A0
    F = float(kraft.value)

    def A(x):
        return A0 - (A0 - A1) / L * x

    def q(x):
        return RG * A(x)

    # exakte Lösung: N(x) aus dem Gleichgewicht, u(x) = ∫ N/(E A) dx numerisch (sehr feines Raster)
    xf = np.linspace(0, L, 4001)
    Nex = F + RG * (A0 * (L - xf) - (A0 - A1) / (2 * L) * (L ** 2 - xf ** 2))
    _f = Nex / (E * A(xf))
    uex = np.concatenate([[0.0], np.cumsum((_f[1:] + _f[:-1]) / 2 * np.diff(xf))])

    _G = [(-np.sqrt(0.6), 5 / 9), (0.0, 8 / 9), (np.sqrt(0.6), 5 / 9)]

    def N(k, s):
        """Ansatzfunktionen und Ableitungen nach s = x^e/L^e, Reihenfolge (p1^e unten, p2^e oben[, p3^e Mitte])."""
        if k == 1:
            return np.array([s, 1 - s]), np.array([1.0, -1.0])
        return (np.array([2 * s * s - s, 1 - 3 * s + 2 * s * s, 4 * s - 4 * s * s]),
                np.array([4 * s - 1, 4 * s - 3, 4 - 8 * s]))

    def fem(n, k):
        """Elementmatrizen und Elementlastvektoren, Zusammenbau über die Inzidenzmatrizen, Lösung."""
        Le = L / n
        nn = n * k + 1
        Ksys = np.zeros((nn, nn))
        qsys = np.zeros(nn)
        Lam = []
        for e in range(n):
            d = [e + 1, e] if k == 1 else [2 * e + 2, 2 * e, 2 * e + 1]
            La = np.zeros((len(d), nn))
            for i, j in enumerate(d):
                La[i, j] = 1.0
            Lam.append(La)
            xa = e * Le
            Ke = np.zeros((len(d), len(d)))
            qe = np.zeros(len(d))
            for g, w in _G:
                s = (g + 1) / 2
                Nv, dN = N(k, s)
                Ke += E * A(xa + s * Le) * np.outer(dN, dN) / Le ** 2 * w / 2 * Le
                qe += Nv * q(xa + s * Le) * w / 2 * Le
            Ksys += La.T @ Ke @ La
            qsys += La.T @ qe
        qsys[-1] += F                            # Knotenkraft q*_sys am unteren Ende
        p = np.zeros(nn)
        p[1:] = np.linalg.solve(Ksys[1:, 1:], qsys[1:])
        lager = Ksys[0] @ p - qsys[0]            # Lagerkraft q_1 aus der ersten Zeile

        def verlauf(m=40):
            """Verläufe je Element: Verschiebung u, Spannung sigma = E N' p^e und Normalkraft N = A sigma."""
            xs, us, Ns, Ss = [], [], [], []
            for e in range(n):
                sv = np.linspace(0, 1, m)
                pe = Lam[e] @ p
                xx = e * Le + sv * Le
                xs.append(xx)
                us.append(np.array([N(k, t)[0] @ pe for t in sv]))
                sig = np.array([E * (N(k, t)[1] @ pe) / Le for t in sv])
                Ss.append(sig)
                Ns.append(A(xx) * sig)
            return xs, us, Ns, Ss

        return Le, qsys, p, lager, verlauf

    return A, A1, F, L, Nex, fem, uex, xf


@app.cell
def _(A1, GRUEN, kraft, n, np, plt, typ):
    # Systemskizze: hängender Stab, Decke oben, Eigengewicht und F nach unten
    from matplotlib.patches import Polygon as _Polygon
    _k = 1 if typ.value == "linear" else 2
    _b0, _b1 = 0.09, 0.09 * A1 / 100.0
    _figs, _axs = plt.subplots(figsize=(3.2, 4.2))
    _axs.add_patch(_Polygon([(-_b0, 0), (_b0, 0), (_b1, -1), (-_b1, -1)], closed=True,
                            facecolor="#e6e6e6", edgecolor="k", lw=1.2))
    _axs.plot([-0.2, 0.2], [0, 0], color="k", lw=1.6)
    for _x in np.linspace(-0.18, 0.18, 8):
        _axs.plot([_x, _x + 0.03], [0, 0.03], color="k", lw=0.8)
    for _yk in np.linspace(0, -1, n.value * _k + 1):
        _axs.plot([0], [_yk], "o", ms=5, mfc="white", mec="k", zorder=5)
    for _yy in np.linspace(-0.05, -0.85, 6):
        _axs.annotate("", xy=(0, _yy - 0.1), xytext=(0, _yy), arrowprops=dict(arrowstyle="-|>", color="#d40000", lw=1))
    if kraft.value > 0:
        _axs.annotate("", xy=(0, -1.25), xytext=(0, -1.02),
                      arrowprops=dict(arrowstyle="-|>", color="#d40000", lw=3, mutation_scale=20))
        _axs.text(0.05, -1.17, "$F$", color="#d40000", fontsize=17)
    _axs.annotate("", xy=(-0.3, -0.62), xytext=(-0.3, -0.38),
                  arrowprops=dict(arrowstyle="-|>", color="#d40000", lw=3, mutation_scale=20))
    _axs.text(-0.36, -0.52, "$g$", color="#d40000", fontsize=17, ha="right")
    _axs.annotate("", xy=(0.25, -0.15), xytext=(0.25, 0), arrowprops=dict(arrowstyle="-|>", color=GRUEN, lw=1.2))
    _axs.text(0.27, -0.12, "$x$", color=GRUEN, fontsize=16)
    _axs.set_xlim(-0.45, 0.4); _axs.set_ylim(-1.3, 0.08)
    _axs.set_aspect("equal"); _axs.axis("off")
    _figs.subplots_adjust(0, 0, 1, 1)
    _figs
    return


@app.cell
def _(A, BLAU, KOMMA, Nex, ROT, fem, n, plt, typ, uex, xf):
    k = 1 if typ.value == "linear" else 2
    Le, qsys, p, lager, verlauf = fem(n.value, k)
    xs, us, Ns, Ss = verlauf()
    # Spannung sigma = N/A: exakt stetig, FEM je Element konstant (linear) bzw. linear (quadratisch), mit Sprüngen
    sigex = Nex / A(xf)

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12, 3.8))
    ax1.plot(xf, uex, color=BLAU, lw=2, label="exakt")
    for _i, (_x, _u) in enumerate(zip(xs, us)):
        ax1.plot(_x, _u, color=ROT, lw=1.6, label="FEM" if _i == 0 else None)
    ax1.plot([i * Le / k for i in range(len(p))], p, "o", color=ROT, ms=4)
    ax1.set_ylabel("$u$ in mm"); ax1.set_title("Verschiebung", fontsize=13); ax1.legend(loc="upper left")

    ax2.plot(xf, Nex, color=BLAU, lw=2, label="exakt")
    for _i, (_x, _N) in enumerate(zip(xs, Ns)):
        ax2.plot(_x, _N, color=ROT, lw=1.6, label="FEM" if _i == 0 else None)
    ax2.set_ylabel("$N$ in N"); ax2.set_ylim(0, None); ax2.set_title("Normalkraft", fontsize=13)
    ax2.legend(loc="lower left")

    ax3.plot(xf, sigex, color=BLAU, lw=2, label="exakt")
    for _i, (_x, _s) in enumerate(zip(xs, Ss)):
        ax3.plot(_x, _s, color=ROT, lw=1.6, label="FEM" if _i == 0 else None)
    for _i in range(len(xs) - 1):                       # Sprung am Elementrand gepunktet
        ax3.plot([xs[_i][-1]] * 2, [Ss[_i][-1], Ss[_i + 1][0]], color=ROT, lw=0.8, ls=":")
    ax3.set_ylabel(r"$\sigma$ in MPa"); ax3.set_ylim(0, None); ax3.set_title("Spannung", fontsize=13)
    ax3.legend(loc="upper left")
    for _ax in (ax1, ax2, ax3):
        _ax.set_xlabel("$x$ in mm"); _ax.grid(alpha=0.3)
        _ax.xaxis.set_major_formatter(KOMMA); _ax.yaxis.set_major_formatter(KOMMA)
    fig.tight_layout()
    fig
    return Ss, k, lager, p, qsys, sigex


@app.cell
def _(mo):
    mo.vstack([
        mo.md(r"""
    > **Zum Ausprobieren:** Stellen Sie quadratische Elemente ein. Warum sieht die Normalkraft $N(x)$ so „komisch“
    > aus? Und was ändert sich, wenn Sie $F = 0$ einstellen und dann $F$ langsam erhöhen?
    """),
        mo.accordion({
            "Warum sieht N(x) mit quadratischen Elementen komisch aus?": mo.md(r"""
    Die FEM rechnet $N^h = E\,A(x)\,u^{h\prime}$ aus der Näherung. $u^{h\prime}$ ist im quadratischen Element linear,
    $A(x)$ auch: $N^h$ ist das Produkt zweier Geraden, also eine Parabel, und springt an den Elementgrenzen. Das
    Gleichgewicht $N' = -q$ erfüllt die FEM nicht an jeder Stelle, sondern nur im Mittel über das Element (über die
    Energie). Die Verschiebung ist deshalb viel genauer als $N$ und $\sigma$, die aus ihrer Ableitung kommen.
    """),
            "Was macht die Kraft F?": mo.md(r"""
    Mit $F = 0$ trägt der Stab nur sein Gewicht: $N$ fällt nach unten auf null, die Spannung bleibt klein. Mit
    großem $F$ überwiegt die Einzelkraft, $N$ ändert sich wenig, und weil der Querschnitt nach unten kleiner wird, wächst die
    Spannung nach unten stark an. Dazwischen kann die Spannung durch ein **Minimum** laufen. Je nach $F$ ändert sich
    also nicht nur die Größe, sondern der **Charakter** der Lösung, und damit, wo die Elemente gut oder schlecht
    passen.
    """),
        }),
    ])
    return


@app.cell
def _(Nex, Ss, k, lager, mo, n, p, qsys, sigex, uex):
    fu = (p[-1] - uex[-1]) / uex[-1] * 100
    fs = (Ss[-1][-1] - sigex[-1]) / sigex[-1] * 100

    def kz(v, fmt):
        """Zahl mit deutschem Komma (Tabelle außerhalb von Formeln)."""
        return format(v, fmt).replace(".", ",")

    _txt = (
        f"**{n.value} Elemente, {n.value * k + 1} Systemfreiheitsgrade**\n\n"
        f"| | FEM | exakt | Fehler |\n|:--|:-:|:-:|:-:|\n"
        f"| Verschiebung am unteren Ende $u(L)$ in mm | {kz(p[-1], '.5f')} | {kz(uex[-1], '.5f')} | {kz(fu, '+.2f')} % |\n"
        f"| Spannung am unteren Ende $\\sigma(L)$ in MPa | {kz(Ss[-1][-1], '.3f')} | {kz(sigex[-1], '.3f')} | {kz(fs, '+.1f')} % |\n"
        f"| Lagerkraft $q_1$ in N | {kz(lager, '.2f')} | {kz(-Nex[0], '.2f')} | |\n"
    )
    if len(qsys) <= 7:
        _txt += ("\n**Systemlastvektor** $\\mathbf{q}_{sys} = \\mathbf{q}^*_{sys} + \\sum_e \\boldsymbol{\\Lambda}^{e\\mathsf{T}}"
                 "\\mathbf{q}^e$ ohne Lagerkraft, in N: " + ", ".join(kz(v, '.2f') for v in qsys)
                 + ". Die Summe ist das Gesamtgewicht plus $F$.")
    mo.md(_txt)
    return


@app.cell
def _(DUNKELROT, FuncFormatter, KOMMA, ROT, fem, k, n, plt, uex):
    figk, axk = plt.subplots(figsize=(8, 4))
    for _kk, _farbe, _name in ((1, ROT, "linear"), (2, DUNKELROT, "quadratisch")):
        _dof, _eu = [], []
        for _m in range(1, 31 if _kk == 1 else 16):
            _p = fem(_m, _kk)[2]
            _dof.append(_m * _kk + 1)
            _eu.append(max(abs(_p[-1] - uex[-1]) / uex[-1] * 100, 1e-6))
        axk.loglog(_dof, _eu, color=_farbe, lw=1.8, label=f"{_name}: $u(L)$")
        if _kk == k:
            axk.plot([_dof[n.value - 1]], [_eu[n.value - 1]], "o", color="k", ms=5)
    axk.set_xlabel("Systemfreiheitsgrade"); axk.set_ylabel("Fehler")
    axk.set_title("Konvergenz der Verschiebung am unteren Ende", fontsize=14)
    axk.grid(alpha=0.3, which="both"); axk.legend()
    axk.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g} %".replace(".", ",")))
    axk.xaxis.set_major_formatter(KOMMA)
    figk.tight_layout()
    figk
    return


if __name__ == "__main__":
    app.run()
