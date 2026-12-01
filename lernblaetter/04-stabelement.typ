#import "lernblatt.typ": *

#show: lernblatt.with(
  titel: [Quadratisches Stabelement, Lasten im Element],
  vorlesung: [Vorlesung 4 · Stabelement],
)

*Worum geht es?* Das Stabelement wird erweitert: ein im Element veränderlicher Querschnitt, ein dritter Knoten für
einen quadratischen Ansatz und Lasten, die *im* Element angreifen (Eigengewicht). Der Ablauf der FEM bleibt gleich,
neu ist der Elementlastvektor $vq^e$.

#kasten(farbe: blau)[
  #grid(columns: (0.7fr, 1.25fr, 1.45fr), align: center + horizon,
    $ u^e = vN^e vp^e $,
    $ mK^e = integral_(L^e) vN^(e prime #T) E^e A^e (x^e) vN^(e prime) dif x^e $,
    $ vq^e = integral_(L^e) vN^(e #T) q_x (x^e) dif x^e + vN^(e #T) (x_F) F $)
]

#schritt(1, [Lineares Element mit veränderlichem Querschnitt], verhaeltnis: (1fr, 1.4fr),
  bild("bilder/v4-a-verlauf.svg", breite: 56%),
  [
    $A^e (x^e)$ linear von $A_2^e$ (links) nach $A_1^e$ (rechts) im Integral von $mK^e$:
    $ mK^e = E^e / L^e dot (A_1^e + A_2^e) / 2 mat(1, -1; -1, 1) $
    Es zählt die *mittlere Fläche*, die Fläche in der Elementmitte. Die Spannung
    $sigma^e = E^e vN^(e prime) vp^e$ bleibt im Element konstant.
  ])

#schritt(2, [Quadratischer Ansatz: dritter Knoten in der Mitte], verhaeltnis: (1fr, 1.4fr),
  bild("bilder/v4-formfkt.svg", breite: 56%),
  [
    Knoten links ($p_2^e$), Mitte ($p_3^e$), rechts ($p_1^e$). $u^e (x^e) = a_1 + a_2 x^e + a_3 x^(e 2)$ \
    mit $u^e (0) = p_2^e$, #h(2pt) $u^e (L^e \/ 2) = p_3^e$, #h(2pt) $u^e (L^e) = p_1^e$:
    $ vN^e = mat(
      (2 x^(e 2)) / L^(e 2) - x^e / L^e,
      1 - (3 x^e) / L^e + (2 x^(e 2)) / L^(e 2),
      (4 x^e) / L^e - (4 x^(e 2)) / L^(e 2)) $
    mit $vp^e = display(mat(p_1^e, p_2^e, p_3^e))^#T$. Jede Ansatzfunktion ist an ihrem Knoten $1$, an den anderen $0$; die Summe ist überall $1$.
  ])

#schritt(3, [Elementsteifigkeitsmatrix des quadratischen Elements], verhaeltnis: (1fr, 1.25fr),
  [
    $A^e$ konstant:
    $ mK^e = (E^e A^e) / (3 L^e) mat(7, 1, -8; 1, 7, -8; -8, -8, 16) $
    Die Spannung ist im Element *linear*.
  ],
  [
    $A^e$ linear: kein einfacher Mittelwert mehr,
    $ mK^e = E^e / (6 L^e) mat(
      11 A_1^e + 3 A_2^e, A_1^e + A_2^e, -4 (3 A_1^e + A_2^e);
      A_1^e + A_2^e, 3 A_1^e + 11 A_2^e, -4 (A_1^e + 3 A_2^e);
      -4 (3 A_1^e + A_2^e), -4 (A_1^e + 3 A_2^e), 16 (A_1^e + A_2^e)) $
  ])

#schritt(4, [Lasten im Element: verteilt nach den Ansatzfunktionen], verhaeltnis: (0.8fr, 1.4fr),
  bild("bilder/v4-linienlast.svg", breite: 92%),
  [
    Die Arbeit der Last im Element $integral vN^e vp^e q_x dif x^e$ bzw. $vN^e (x_F) vp^e F$ wird zur Arbeit von
    Knotenkräften $vp^(e #T) vq^e$:
    #table(columns: (auto, auto, auto), align: (left, center, center),
      [*Last*], [*linear* $vq^e$], [*quadratisch* $vq^e$],
      [$F$ bei $x_F = 2/3 L^e$], [$display(mat(2/3, 1/3))^#T F$], [$display(mat(2/9, -1/9, 8/9))^#T F$],
      [$q_0$ konstant], [$display((q_0 L^e) / 2) mat(1, 1)^#T$], [$display((q_0 L^e) / 6) mat(1, 1, 4)^#T$],
      [$q_x$ linear: $q_(x 2)^e arrow q_(x 1)^e$], [$display(L^e / 6) mat(2 q_(x 1)^e + q_(x 2)^e; q_(x 1)^e + 2 q_(x 2)^e)$],
        [$display(L^e / 6) mat(q_(x 1)^e; q_(x 2)^e; 2 (q_(x 1)^e + q_(x 2)^e))$])
    Die Summe der Knotenkräfte ist immer die Gesamtlast.
  ])

#schritt(5, [Zusammenbau: Systemlastvektor],
  [
    Knotenlasten $vq^*_sys$ (Lager, Einzelkräfte an Knoten) plus Elementlasten über dieselben Inzidenzmatrizen:
    #kasten[$ qs = vq^*_sys + sum_e Lam^(e #T) vq^e $]
  ],
  [
    Hängender Stab unter Eigengewicht $q_0$, $E A$ konstant, zwei lineare Elemente der Länge $L \/ 2$, Knoten von oben:
    $ qs = mat(q_1 + (q_0 L) / 4, (q_0 L) / 2, (q_0 L) / 4)^#T $
    Die Knotenverschiebungen sind exakt, die Normalkraft ist in der Elementmitte exakt. Ein quadratisches
    Element liefert hier die exakte Lösung.
  ])

#v(1fr)
#merke[
  *Merke*
  - Der Querschnitt $A^e (x^e)$ gehört ins Integral von $mK^e$; beim linearen Element zählt die mittlere Fläche.
  - Quadratisches Element: Spannung linear im Element. Konischer Stab mit 5 Freiheitsgraden: 2 quadratische
    Elemente $-"0,49" %$, 4 lineare $-"2,2" %$ bei $u(L)$.
  - Ohne Last im Element und mit konstantem $E A$ ist $u$ im Element linear: Der quadratische Ansatz bringt dann nichts.
]
