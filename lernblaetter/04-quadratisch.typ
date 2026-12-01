#import "lernblatt.typ": *

#show: lernblatt.with(
  titel: [Das quadratische Stabelement],
  vorlesung: [Vorlesung 4 · Stabelement],
)

*Worum geht es?* Im linearen Element ist die Spannung konstant. Mit einem dritten Knoten in der Mitte wird der
Ansatz quadratisch und die Spannung linear. Die Herleitung läuft genau wie beim linearen Element.

#kasten(farbe: blau)[
  #grid(columns: (0.8fr, 1.6fr), align: center + horizon,
    $ u^e = vN^e vp^e, quad vp^e = mat(p_1^e, p_2^e, p_3^e)^#T $,
    [$ mK^e = integral_0^(L^e) vN^(e prime #T) E^e A^e vN^(e prime) dif x^e
      = (E^e A^e) / (3 L^e) mat(7, 1, -8; 1, 7, -8; -8, -8, 16) $
     #text(size: 9pt)[gilt nur für $E^e A^e$ konstant im Element; $A^e$ linear: Schritt 6]])
]

#schritt(1, [Element mit drei Knoten], verhaeltnis: (1.1fr, 1fr),
  bild("bilder/v4-element-q.svg", breite: 92%),
  [
    Knoten links ($p_2^e$), rechts ($p_1^e$) wie bisher, *neu* in der Mitte ($p_3^e$). Drei Freiheitsgrade
    brauchen einen Ansatz mit drei Koeffizienten:
    $ u^e (x^e) = a_1 + a_2 x^e + a_3 x^(e 2) $
  ])

#schritt(2, [Koeffizienten aus den Knotenverschiebungen], verhaeltnis: (1fr, 1fr),
  [
    Die Parabel geht durch alle drei Knoten:
    $ u^e (0) &= a_1 = p_2^e \
      u^e (L^e \/ 2) &= a_1 + a_2 L^e / 2 + a_3 L^(e 2) / 4 = p_3^e \
      u^e (L^e) &= a_1 + a_2 L^e + a_3 L^(e 2) = p_1^e $
  ],
  [
    Lineares Gleichungssystem für $a_1$, $a_2$, $a_3$:
    $ a_1 &= p_2^e \
      a_2 &= (4 p_3^e - 3 p_2^e - p_1^e) / L^e \
      a_3 &= (2 (p_1^e + p_2^e - 2 p_3^e)) / L^(e 2) $
  ])

#schritt(3, [Nach den Freiheitsgraden sortieren: die Ansatzfunktionen], verhaeltnis: (0.75fr, 1.4fr),
  bild("bilder/v4-formfkt.svg", breite: 80%),
  [
    Einsetzen, ausmultiplizieren, nach $p_1^e$, $p_2^e$, $p_3^e$ ordnen; Zeile mal Spalte:
    $ u^e = underbrace(mat(
      (2 x^(e 2)) / L^(e 2) - x^e / L^e,
      1 - (3 x^e) / L^e + (2 x^(e 2)) / L^(e 2),
      (4 x^e) / L^e - (4 x^(e 2)) / L^(e 2)), vN^e) mat(p_1^e; p_2^e; p_3^e) $
    Jede Ansatzfunktion ist an ihrem Knoten $1$, an den anderen $0$; die Summe ist überall $1$.
  ])

#schritt(4, [Ableiten: Dehnung und Spannung], verhaeltnis: (1.2fr, 1fr),
  [
    $ sigma^e = E^e vN^(e prime) vp^e, quad vN^(e prime) = mat(
      (4 x^e) / L^(e 2) - 1 / L^e,
      (4 x^e) / L^(e 2) - 3 / L^e,
      4 / L^e - (8 x^e) / L^(e 2)) $
  ],
  [
    $vN^(e prime)$ ist *linear* in $x^e$: Die Spannung ist im Element linear, nicht mehr konstant.
  ])

#schritt(5, [Elementsteifigkeitsmatrix: das Integral ausrechnen], verhaeltnis: (1.2fr, 1fr),
  [
    Gleiche Formel wie beim linearen Element, jetzt $3 times 3$. Zum Beispiel $k_(11)$ mit
    $xi = x^e \/ L^e$, $dif x^e = L^e dif xi$:
    $ k_(11) = E^e A^e integral_0^(L^e) ((4 x^e) / L^(e 2) - 1 / L^e)^2 dif x^e
      = (E^e A^e) / L^e integral_0^1 (4 xi - 1)^2 dif xi = 7 / 3 (E^e A^e) / L^e $
  ],
  [
    Alle Einträge so ergeben die Matrix oben im Kasten. Jede Zeilensumme ist $0$: Verschiebt sich das
    Element als Ganzes ($p_1^e = p_2^e = p_3^e$), entsteht keine Kraft.
  ])

#schritt(6, [Veränderlicher Querschnitt $A^e (x^e)$ im Integral], verhaeltnis: (0.8fr, 1.4fr),
  [
    $A^e$ linear von $A_2^e$ (links) nach $A_1^e$ (rechts) bleibt im Integral. *Lineares* Element: Es zählt
    die mittlere Fläche,
    $ mK^e = E^e / L^e dot (A_1^e + A_2^e) / 2 mat(1, -1; -1, 1) $
  ],
  [
    *Quadratisches* Element: kein einfacher Mittelwert mehr,
    $ mK^e = E^e / (6 L^e) mat(
      11 A_1^e + 3 A_2^e, A_1^e + A_2^e, -4 (3 A_1^e + A_2^e);
      A_1^e + A_2^e, 3 A_1^e + 11 A_2^e, -4 (A_1^e + 3 A_2^e);
      -4 (3 A_1^e + A_2^e), -4 (A_1^e + 3 A_2^e), 16 (A_1^e + A_2^e)) $
  ])

#v(1fr)
#merke[
  *Merke*
  - Drei Knoten, drei Koeffizienten: Die Koeffizienten werden durch die Knotenverschiebungen ersetzt.
  - Der Mittelknoten gehört nur zu einem Element; im System kommt je Element ein Freiheitsgrad dazu.
  - Spannung linear im Element. Konischer Stab mit 5 Freiheitsgraden: 2 quadratische Elemente $-"0,49" %$,
    4 lineare $-"2,2" %$ bei $u(L)$.
]
