# Abweichungen von der Mathe-Doku

Der Code weicht an vier Stellen von [`ParticleLifeMath.tex`](ParticleLifeMath.tex) ab:

- **Mindestabstand:** Im Nenner steht `max(d, min_distance)³` statt `d³`. So explodieren die Kräfte nicht, wenn sich zwei Partikel fast berühren. Ist besser so in der Praxis, sollte man so lassen
- **Reibung:** Die Geschwindigkeit wird mit `friction` gedämpft. Sollte man in der Mathe Doku ergänzen (Marvin). Mit `friction = 0` stimmt der Code wieder mit der Doku überein.
- **Weltgrenzen:** Partikel prallen an den Wänden von `[0, world_size]` ab
  (Position gespiegelt, Geschwindigkeit in Wandrichtung umgedreht).
  Alternativen wie periodische Ränder oder Klemmen wurden nicht gewählt.
- **Wandkraft:** Zusätzlich zur Reflexion wirkt eine weiche Abstoßung von den Wänden.
  Ist ein Partikel näher als `r = max_influence_range` an einer Wand, bekommt es pro Achse
  die Beschleunigung `k·(r − x)` (linke/untere Wand) bzw. `−k·(x − (L − r))` (rechte/obere Wand),
  mit `k = ABSTOSSRATE = 5.0` und `L = world_size`; in der Mitte ist sie 0.
  So kleben Partikel nicht am Rand, die Reflexion bleibt nur als Absicherung.
  Mit `max_influence_range = 0` ist die Wandkraft aus.
