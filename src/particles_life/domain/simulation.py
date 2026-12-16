import numpy as np

from particles_life.domain.model import Particles

# per Ausprobieren in der Demo gewählt
ABSTOSSRATE = 5.0
NAHABSTOSSUNG = 5.0


class Simulation:
    def __init__(self, params):
        self.update_parm(params)

    def update_parm(self, params):
        """
        TODO: This Function is relevant for changing Parameters in the UI while the Simulation runs
        """
        self.particles = Particles(params)
        self.types = self.particles.types
        self.matrix = self.particles.interaction_matrix
        self.max_infl_rnge = params.max_influence_range
        self.min_d = params.min_distance
        self.d_time = params.time_step
        self.decay = params.decay
        self.n_P = params.n_particles
        self.frict = params.friction
        self.s_world = params.world_size

    def step(self):
        """
        Zeitschritt berechnen
        """
        X, Y = self.particles.positions
        acc = np.zeros((2, self.n_P))

        # Für jedes Partikel i -> die Kräfte aller Partikel j addieren
        for i in range(self.n_P):
            # Abstand von i zu allen j
            dx = X[i] - X
            dy = Y[i] - Y
            d = np.sqrt(dx ** 2 + dy ** 2)

            # Gewichtung außerhalb der Reichweite 0
            w = np.cos(d) * np.exp(-d / self.decay)
            w[d > self.max_infl_rnge] = 0

            # matrixwertvergleich zwischen den typen
            m = self.matrix[self.types[i], self.types]
            # wenn Abstand unter min_distance, setzt man
            # Matrix m auf - 5 --> abstoßen
            m = np.where(d < self.min_d, -NAHABSTOSSUNG, m)
            # Nahabstoßung: unter min_distance immer abstoßen, egal was m und w
            w = np.where(d < self.min_d, 1.0, w)

            # Feld mit Mindestabstand, dann Summe über alle j
            # shortcut: min_distance begrenzt 1/r³ nach unten, Doku hat keine
            # Untergrenze; upgrade wenn Doku-Formel übernommen wird
            nenner = np.maximum(d, self.min_d) ** 3
            acc[0, i] = np.sum(m * w * -dx / nenner)
            acc[1, i] = np.sum(m * w * -dy / nenner)

        # weiche Wandkraft: näher als max_influence_range an einer Wand -> linear nach
        # innen drücken, damit Partikel nicht am Rand kleben (Reflexion bleibt als Absicherung)

        # Die Logik dahinter:
        #             ⎧ k·(r − x)          für x < r          (linke/untere Polsterzone)
        # a_Wand(x) = ⎨ 0                  für r ≤ x ≤ L − r  (Mitte)
        #             ⎩ −k·(x − (L − r))   für x > L − r      (rechte/obere Polsterzone)

        pos = self.particles.positions
        r = self.max_infl_rnge
        acc += ABSTOSSRATE * np.maximum(r - pos, 0)
        acc -= ABSTOSSRATE * np.maximum(pos - (self.s_world - r), 0)

        # Geschwindigkeit: V_neu = (1 - Reibung * dt) * V + A * dt
        v = self.particles.velocities
        # shortcut: Reibung ist nicht in ParticleLifeMath.tex, Doku hat V_neu = V + A·dt;
        # entfernen oder dokumentieren
        # TODO: Change d_time as a huge and a small d_time result in different Simulations and may cause bugs
        v = (1 - self.frict * self.d_time) * v + acc * self.d_time
        self.particles.velocities = v
        # Position mit der neuen Geschwindigkeit: P_neu = P + V_neu * dt
        self.particles.positions += v * self.d_time
        pos = self.particles.positions
        L = self.s_world

        for i in range(self.n_P):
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
                v[1, i] = -v[1, i]  # Geschw. in y-R. umdrehen
            # obere Wand (y = L)
            if pos[1, i] > L:
                pos[1, i] = L - (pos[1, i] - L)
                v[1, i] = -v[1, i]
