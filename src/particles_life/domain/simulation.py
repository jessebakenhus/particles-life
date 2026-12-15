import numpy as np

from particles_life.domain.model import Particles

# per Ausprobieren in der Demo gewählt
ABSTOSSRATE = 5.0
NAHABSTOSSUNG = 5.0 


class Simulation:
    def __init__(self, params):
        self.params = params
        self.particles = Particles(params)

    def step(self):
        # zeitschritt durchrechnen
        p = self.params
        x, y = self.particles.positions
        types = self.particles.types
        matrix = self.particles.interaction_matrix
        a = np.zeros((2, p.n_particles))

        # jedes Partikel i + die Kraft aller j
        for i in range(p.n_particles):
            # Abstand von i zu allen j
            dx = x[i] - x
            dy = y[i] - y
            d = np.sqrt(dx**2 + dy**2)

            # gewichtung außerhalb der Reichweite 0
            w = np.cos(d) * np.exp(-d / p.decay)
            w[d > p.max_influence_range] = 0

            # matrixwertvergleich zwischen den typen
            m = matrix[types[i], types]
            # wenn Abstand unter min_distance, setzt man 
            # Matrix m auf - 5 --> abstoßen
            m = np.where(d < p.min_distance, -NAHABSTOSSUNG, m) 
            # Nahabstoßung: unter min_distance immer abstoßen, egal was m und w
            w = np.where(d < p.min_distance, 1.0, w)

            # Feld mit Mindestabstand, dann Summe über alle j
            # shortcut: min_distance begrenzt 1/r³ nach unten, Doku hat keine
            # Untergrenze; upgrade wenn Doku-Formel übernommen wird
            nenner = np.maximum(d, p.min_distance) ** 3
            a[0, i] = np.sum(m * w * -dx / nenner)
            a[1, i] = np.sum(m * w * -dy / nenner)

        # weiche Wandkraft: näher als max_influence_range an einer Wand -> linear nach
        # innen drücken, damit Partikel nicht am Rand kleben (Reflexion bleibt als Absicherung)

        # Die Logik dahinter:
        #             ⎧ k·(r − x)          für x < r          (linke/untere Polsterzone)
        # a_Wand(x) = ⎨ 0                  für r ≤ x ≤ L − r  (Mitte)
        #             ⎩ −k·(x − (L − r))   für x > L − r      (rechte/obere Polsterzone)

        pos = self.particles.positions
        r = p.max_influence_range
        a += ABSTOSSRATE * np.maximum(r - pos, 0)
        a -= ABSTOSSRATE * np.maximum(pos - (p.world_size - r), 0)

        # Geschwindigkeit: V_neu = (1 - Reibung * dt) * V + A * dt
        v = self.particles.velocities
        # shortcut: Reibung ist nicht in ParticleLifeMath.tex, Doku hat V_neu = V + A·dt;
        # entfernen oder dokumentieren
        v = (1 - p.friction * p.time_step) * v + a * p.time_step
        self.particles.velocities = v
        # Position mit der neuen Geschwindigkeit: P_neu = P + V_neu * dt
        self.particles.positions = self.particles.positions + v * p.time_step

        pos = self.particles.positions
        L = p.world_size
        for i in range(p.n_particles):
            # linke Wand (x = 0)
            if pos[0, i] < 0:
                # Position wird an y-Achse gespiegelt
                pos[0, i] = -pos[0, i]
                # Geschwindigkeit in x Richtung umgedreht (entgegengesetzt)
                v[0, i] = -v[0, i]
            # rechte Wand (x = L)
            if pos[0, i] > L:
                pos[0, i] = L - (pos[0, i] - L)
                v[0, i] = -v[0, i]
            # untere Wand (y = 0)
            if pos[1, i] < 0:
                pos[1, i] = -pos[1, i]  # wieder spiegeln aber diesmal an x-Achse
                v[1, i] = -v[1, i]  # Geschw. in y-R.  umdrehen
            # obere Wand (y = L)
            if pos[1, i] > L:
                pos[1, i] = L - (pos[1, i] - L)
                v[1, i] = -v[1, i]
