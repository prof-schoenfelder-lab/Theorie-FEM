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
  #grid(columns: (1fr, 1.25fr), align: center + horizon,
    $ mK^e = mT^(e #T) KL^e mT^e $,
    $ mK^e = (E^e A^e) / L^e mat(c^2, -c^2, c s, -c s; -c^2, c^2, -c s, c s; c s, -c s, s^2, -s^2;
      -c s, c s, -s^2, s^2) $)
  #text(size: 9pt)[$c = cos alpha^e$, $s = sin alpha^e$; $alpha^e$ von der globalen $x$-Achse zur Stabachse,
    Anfangs- → Endknoten]
]

#schritt(1, [Vier globale Freiheitsgrade], verhaeltnis: (0.85fr, 1fr),
  bild("bilder/v5-element.svg", breite: 72%),
  [
    Ende: $p_1^e$ ($x$), $p_3^e$ ($y$); Anfang: $p_2^e$ ($x$), $p_4^e$ ($y$).
    $ vp^e = mat(p_1^e, p_2^e, p_3^e, p_4^e)^#T $
    Lokal (in Stabrichtung) nur zwei: $pL^e = mat(p_(1,upright(L))^e, p_(2,upright(L))^e)^#T$,
    $KL^e = (E^e A^e) / L^e mat(1, -1; -1, 1)$.
  ])

#schritt(2, [Kleine Verschiebungen: Projektion auf die Stabachse], verhaeltnis: (0.8fr, 1.1fr),
  bild("bilder/v5-projektion.svg", breite: 78%),
  [
    Quer zur Achse dreht sich der Stab nur (Tangente statt Kreisbahn), dehnen kann ihn nur der Anteil längs:
    $ p_(1,upright(L))^e &= p_1^e cos alpha^e + p_3^e sin alpha^e \
      p_(2,upright(L))^e &= p_2^e cos alpha^e + p_4^e sin alpha^e $
    $ pL^e = mT^e vp^e, quad mT^e = mat(cos alpha^e, 0, sin alpha^e, 0; 0, cos alpha^e, 0, sin alpha^e) $
  ])

#schritt(3, [Steifigkeitsmatrix über die Energie], verhaeltnis: (1fr, 1fr),
  [
    $ Pi_i^e = 1/2 pL^(e #T) KL^e pL^e = 1/2 vp^(e #T) underbrace(mT^(e #T) KL^e mT^e, mK^e) vp^e $
  ],
  [
    Probe $alpha^e = 0$: nur der $c^2$-Block, die Matrix aus Vorlesung 3; Zeilen von $p_3^e$, $p_4^e$ sind null
    (quer keine Steifigkeit). $alpha^e + 180°$ ändert nichts.
  ])

#schritt(4, [Beispiel Wandkonsole: zusammenbauen, lösen, auswerten], verhaeltnis: (0.8fr, 1.2fr),
  bild("bilder/v5-konsole.svg", breite: 66%),
  [
    $Lam^e$ ist $4 times n$: $vp^((1)) = (p_5, p_3, p_6, p_4)^#T$, $vp^((2)) = (p_5, p_1, p_6, p_2)^#T$.
    $ Ks = sum_e Lam^(e #T) mK^e Lam^e $
    Lager $p_1 dots p_4 = 0$, Lagerkräfte $q_1 dots q_4$ mitlösen (oder Lagerzeilen streichen):
    $ p_5 = (F L) / (E A), quad p_6 = -(1 + 2 sqrt(2)) (F L) / (E A) $
    $ sigma^e = E^e vN^(e prime) mT^e Lam^e ps, quad S^e = A^e sigma^e $
    $S^((1)) = F$ (Zug), $S^((2)) = -sqrt(2) F$ (Druck): wie aus dem Knotengleichgewicht der TM.
  ])

#v(1fr)
#merke[
  *Merke*
  - Je Knoten zwei Freiheitsgrade, je Element vier; $alpha^e$ vom Anfangs- zum Endknoten.
  - Nur die Projektion der Verschiebung auf die Stabachse dehnt den Stab (kleine Verschiebungen).
  - Ein Element je Stab ist exakt (Lasten nur an Knoten), für statisch bestimmte und unbestimmte Fachwerke.
  - Stabkraft $S^e > 0$ Zug, $S^e < 0$ Druck.
]
