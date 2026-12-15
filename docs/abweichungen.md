# Abweichungen von der Mathe-Doku

Der Code weicht an mehreren Stellen von [`ParticleLifeMath.tex`](ParticleLifeMath.tex) ab:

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
- **Nahabstoßung:** Kommen sich zwei Partikel näher als `min_distance`, stoßen sie sich
  immer ab, egal was in der Matrix steht. Im Code wird dafür in diesem Bereich `m` auf
  `-NAHABSTOSSUNG` (= -5) und `w` auf 1 gesetzt. Vorher sind Partikel bei anziehender
  Matrix einfach aufeinander gerutscht und lagen am Ende übereinander.
  Nur die Gewichtsfunktion `w` so anzupassen,
  dass sie bei kleinen Abständen abstößt, klappt aber nicht, weil die Kraft aus
  `m · w` entsteht. Ist `m` negativ, dreht sich das Vorzeichen um und aus der Abstoßung
  wird Anziehung. Über `w` allein bekommt man also keine Abstoßung, die für alle Typen
  gilt. Deshalb überschreiben wir im Nahbereich beide Werte direkt. `w` muss mit rein,
  weil `cos(d)` ab etwa 1,57 negativ wird. Bei einem großen `min_distance` würde sonst
  wieder das falsche Vorzeichen rauskommen.