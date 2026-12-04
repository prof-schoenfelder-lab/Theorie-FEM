#import "lernblatt.typ": *

#show: lernblatt.with(
  titel: [Lasten im Element und Systemlastvektor],
  vorlesung: [Vorlesung 4 · Stabelement],
)

*Worum geht es?* Bisher griffen Kräfte nur an Knoten an. Eigengewicht und Linienlasten wirken *im* Element. Sie
werden über die Arbeit auf die Knoten des Elements verteilt und dann wie die Steifigkeiten ins System gebracht.

#kasten(farbe: blau)[
  #grid(columns: (1fr, 1fr), row-gutter: 3mm, align: center + horizon,
    grid.cell(colspan: 2, $ Pi_a^e = - integral_0^(L^e) u^e (x^e) q_x (x^e) dif x^e - u^e (x_F) F
      = - vp^(e #T) vq^e $),
    $ vq^e = integral_0^(L^e) vN^(e #T) q_x (x^e) dif x^e + vN^(e #T) (x_F) F $,
    $ qs = vq^*_sys + sum_e Lam^(e #T) vq^e $)
]

#schritt(1, [Lasten am Knoten und im Element], verhaeltnis: (1.3fr, 1fr),
  bild("bilder/v4-lasten-system.svg", breite: 86%),
  [
    Kräfte an Knoten gehen direkt in $vq^*_sys$. Lasten *im* Element haben keinen Freiheitsgrad.
    Gesucht: Knotenkräfte $vq^e$ mit *derselben Arbeit*.
  ])

#schritt(2, [Arbeit der Last im Element], verhaeltnis: (0.75fr, 1.4fr),
  bild("bilder/v4-linie-lin.svg", breite: 88%),
  [
    Linienlast $q_x$ auf dem Weg $u^e = vN^e vp^e$; $vp^e$ hängt nicht von $x^e$ ab:
    $ Pi_a^e = - integral_0^(L^e) u^e q_x dif x^e
      = - vp^(e #T) underbrace(integral_0^(L^e) vN^(e #T) q_x dif x^e, vq^e) $
  ])

#schritt(3, [Elementlastvektoren], verhaeltnis: (1.75fr, 0.55fr),
  [
    #table(columns: (2.9cm, auto, auto, auto), align: (center + horizon, left + horizon, center, center),
      [], [*Last*], [*linear* $vq^e$], [*quadratisch* $vq^e$],
      image("bilder/v4-skizze-einzel.svg", width: 100%), [$F$ bei $x_F = 2/3 L^e$],
        [$display(mat(2/3, 1/3))^#T F$], [$display(mat(2/9, -1/9, 8/9))^#T F$],
      image("bilder/v4-skizze-konstant.svg", width: 100%), [$q_0$ konstant],
        [$display((q_0 L^e) / 2) mat(1, 1)^#T$], [$display((q_0 L^e) / 6) mat(1, 1, 4)^#T$],
      image("bilder/v4-skizze-linear.svg", width: 100%), [$q_x$ linear: \ $q_(x 2)^e arrow q_(x 1)^e$],
        [$display(L^e / 6) mat(2 q_(x 1)^e + q_(x 2)^e; q_(x 1)^e + 2 q_(x 2)^e)$],
        [$display(L^e / 6) mat(q_(x 1)^e; q_(x 2)^e; 2 (q_(x 1)^e + q_(x 2)^e))$])
  ],
  [
    Die Summe der Einträge ist immer die Gesamtlast des Elements. Eine Einzelkraft näher am rechten Knoten
    gibt dort den größeren Anteil (Hebelgesetz). Beim quadratischen Element bekommt der Mittelknoten am meisten.
  ])

#schritt(4, [Übergang ins System: dieselbe Inzidenzmatrix], verhaeltnis: (1.3fr, 1fr),
  [
    Zur Arbeit der Knotenlasten kommt die Arbeit jedes Elements; mit $vp^(e #T) = ps^#T Lam^(e #T)$
    (aus $vp^e = Lam^e ps$):
    $ Pi_a &= - ps^#T vq^*_sys + sum_e Pi_a^e = - ps^#T vq^*_sys - sum_e vp^(e #T) vq^e \
      &= - ps^#T vq^*_sys - sum_e ps^#T Lam^(e #T) vq^e \
      &= - ps^#T underbrace((vq^*_sys + sum_e Lam^(e #T) vq^e), qs) $
  ],
  [
    $ps^#T$ steht in jedem Summanden vorn und wird ausgeklammert. $Lam^(e #T) vq^e$ schreibt die Einträge von
    $vq^e$ an die Stellen der Systemknoten des Elements, wie $Lam^(e #T) mK^e Lam^e$ bei der Steifigkeit. An
    gemeinsamen Knoten werden die Anteile *addiert*. Mit $Pi_i = 1\/2 dot ps^#T Ks ps$ folgt wie bisher
    #kasten[$ Ks ps = qs $]
  ])

#schritt(5, [Beispiel: Dreieckslast, zwei lineare Elemente], verhaeltnis: (0.75fr, 1.4fr),
  bild("bilder/v4-dreieck-system.svg", breite: 100%),
  [
    $q = q_0 x \/ L$, $E A$ konst., $L^e = L \/ 2$; Element 1: $0 arrow q_0 \/ 2$, 2: $q_0 \/ 2 arrow q_0$:
    $ vq^((1)) = (q_0 L) / 24 mat(2; 1), quad vq^((2)) = (q_0 L) / 24 mat(5; 4), quad
      Lam^((1)) = mat(0, 1, 0; 1, 0, 0), quad Lam^((2)) = mat(0, 0, 1; 0, 1, 0) $
    $ qs = underbrace(mat(q_1; 0; 0), vq^*_sys)
      + underbrace((q_0 L) / 24 mat(1; 2; 0), Lam^((1) #T) vq^((1)))
      + underbrace((q_0 L) / 24 mat(0; 4; 5), Lam^((2) #T) vq^((2)))
      = mat(q_1 + (q_0 L) / 24; (q_0 L) / 4; (5 q_0 L) / 24) $
    $p_2 = (11 q_0 L^2) / (48 E A)$, $p_3 = (q_0 L^2) / (3 E A)$, $q_1 = - (q_0 L) / 2$: Knoten exakt.
  ])

#v(1fr)
#merke[
  *Merke*
  - Elementlasten verteilt man arbeitsgleich über die Ansatzfunktionen:
    $vq^e = integral vN^(e #T) q_x dif x^e + vN^(e #T) (x_F) F$.
  - Steifigkeit und Lasten laufen über dieselbe Inzidenzmatrix ins System; am Knoten wird addiert.
  - Die Lagerkraft folgt aus der Zeile des gesperrten Freiheitsgrads, nach dem Lösen.
]
