import numpy as np

from particles_life.domain.model import Particles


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

            # Matrixwertvergleich zwischen den typen
            m = self.matrix[self.types[i], self.types]

            # Feld mit Mindestabstand, dann Summe über alle j
            # shortcut: min_distance begrenzt 1/r³ nach unten, Doku hat keine
            # Untergrenze; upgrade wenn Doku-Formel übernommen wird
            nenner = np.maximum(d, self.min_d) ** 3
            acc[0, i] = np.sum(m * w * -dx / nenner)
            acc[1, i] = np.sum(m * w * -dy / nenner)

        # Geschwindigkeit: V_neu = (1 - Reibung * dt) * V + A * dt
        v = self.particles.velocities
        # shortcut: Reibung ist nicht in ParticleLifeMath.tex, Doku hat V_neu = V + A·dt;
        # entfernen oder dokumentieren
        # TODO: Change d_time as a huge and a small d_time result in different Simulations and may cause bugs
        v = (1 - self.frict * self.d_time) * v + acc * self.d_time
        self.particles.velocities = v
        # Position mit der neuen Geschwindigkeit: P_neu = P + V_neu * dt
        self.particles.positions += v * self.d_time
