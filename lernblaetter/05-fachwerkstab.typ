#import "lernblatt.typ": *

#show: lernblatt.with(
  titel: [Der Fachwerkstab],
  vorlesung: [Vorlesung 5 · Fachwerkstab],
)

#let pL = $bold(upright(p))_upright(L)$
#let mT = $bold(upright(T))$
#let KL = $bold(upright(K))_upright(L)$

*Worum geht es?* Im Fachwerk liegen die Stäbe schräg in der Ebene, jeder Knoten verschiebt sich waagerecht und
senkrecht. Das lineare Stabelement aus Vorlesung 3 wird um $alpha^e$ gedreht: vier globale Freiheitsgrade, eine
Transformationsmatrix, eine $4 times 4$-Steifigkeitsmatrix.

#kasten(farbe: blau)[
  #grid(columns: (0.8fr, 1.3fr), align: center + horizon, row-gutter: 2mm,
    $ KL^e = (E^e A^e) / L^e mat(1, -1; -1, 1) $,
    $ mK^e = mT^(e #T) KL^e mT^e = (E^e A^e) / L^e mat(c^2, -c^2, c s, -c s; -c^2, c^2, -c s, c s;
      c s, -c s, s^2, -s^2; -c s, c s, -s^2, s^2) $)
  #text(size: 9pt)[$KL^e$: lineares Stabelement mit zwei Knoten; $c = cos alpha^e$, $s = sin alpha^e$; $alpha^e$ von $x$ zur Stabachse, Anfang → Ende]
]

#v(1fr)
#schritt(1, [Vier globale Freiheitsgrade], verhaeltnis: (0.85fr, 1fr),
  bild("bilder/v5-element.svg", breite: 78%),
  [
    Ende: $p_1^e$ ($x$), $p_3^e$ ($y$); Anfang: $p_2^e$ ($x$), $p_4^e$ ($y$).
    $ vp^e = mat(p_1^e, p_2^e, p_3^e, p_4^e)^#T $
    Lokal, in Stabrichtung: das lineare Stabelement mit zwei Knoten,
    $ pL^e = mat(p_(1,upright(L))^e, p_(2,upright(L))^e)^#T, quad u^e (x^e) = vN^e pL^e, quad
      vN^e = mat(x^e / L^e, 1 - x^e / L^e) $
  ])

#v(1fr)
#schritt(2, [Kleine Verschiebungen: Projektion auf die Stabachse], verhaeltnis: (0.8fr, 1.1fr),
  bild("bilder/v5-projektion.svg", breite: 84%),
  [
    Quer zur Achse dreht sich der Stab nur (Tangente statt Kreisbahn), dehnen kann ihn nur der Anteil längs:
    $ p_(1,upright(L))^e &= p_1^e cos alpha^e + p_3^e sin alpha^e \
      p_(2,upright(L))^e &= p_2^e cos alpha^e + p_4^e sin alpha^e $
    $ pL^e = mT^e vp^e, quad mT^e = mat(cos alpha^e, 0, sin alpha^e, 0; 0, cos alpha^e, 0, sin alpha^e) $
  ])

#v(1fr)
#schritt(3, [Steifigkeitsmatrix über die Energie], verhaeltnis: (1fr, 1fr),
  [
    $ Pi_i^e = 1/2 pL^(e #T) KL^e pL^e = 1/2 vp^(e #T) underbrace(mT^(e #T) KL^e mT^e, mK^e) vp^e $
  ],
  [
    Probe $alpha^e = 0$: nur der $c^2$-Block, die Matrix aus Vorlesung 3; Zeilen von $p_3^e$, $p_4^e$ sind null
    (quer keine Steifigkeit). $alpha^e + 180°$ ändert nichts.
  ])

#v(1fr)
#schritt(4, [Beispiel Wandkonsole: zusammenbauen und lösen], verhaeltnis: (0.8fr, 1.2fr),
  bild("bilder/v5-konsole.svg", breite: 72%),
  [
    $Lam^e$ ist $4 times n$: $vp^((1)) = (p_5, p_3, p_6, p_4)^#T$, $vp^((2)) = (p_5, p_1, p_6, p_2)^#T$.
    $ Ks = sum_e Lam^(e #T) mK^e Lam^e, quad Ks ps = qs $
    Lager $p_1 dots p_4 = 0$, Lagerkräfte $q_1 dots q_4$ mitlösen. Nur freie Freiheitsgrade: deren Spalten in
    $Lam^e$ gleich weglassen.
    $ p_5 = (F L) / (E A), quad p_6 = -(1 + 2 sqrt(2)) (F L) / (E A) $
  ])

#v(1fr)
#schritt(5, [Auswerten: Stabkräfte und Spannungen], verhaeltnis: (1.05fr, 1fr),
  [
    Systemverschiebungen holen, auf die Stabachse projizieren:
    $ pL^e = mT^e Lam^e ps $
    Dehnung = Ableitung der Verschiebung längs des Stabes:
    $ epsilon^e = (dif u^e) / (dif x^e) = vN^(e prime) pL^e = (p_(1,upright(L))^e - p_(2,upright(L))^e) / L^e $
    $ sigma^e = E^e epsilon^e, quad S^e = A^e sigma^e $
  ],
  [
    Direkt aus den globalen Verschiebungen:
    $ S^e = (E^e A^e) / L^e ((p_1^e - p_2^e) cos alpha^e + (p_3^e - p_4^e) sin alpha^e) $
    Konsole, wie aus dem Knotengleichgewicht der TM:
    $ S^((1)) = (E A) / L p_5 = F, quad S^((2)) = (E A) / (2 L) (p_5 + p_6) = -sqrt(2) F $
  ])

#v(1.2fr)
#merke[
  *Merke*
  - Je Knoten zwei Freiheitsgrade, je Element vier; $alpha^e$ vom Anfangs- zum Endknoten.
  - Nur die Projektion der Verschiebung auf die Stabachse dehnt den Stab (kleine Verschiebungen).
  - Ein Element je Stab ist exakt (Lasten nur an Knoten), für statisch bestimmte und unbestimmte Fachwerke.
  - Stabkraft $S^e > 0$ Zug, $S^e < 0$ Druck.
]
