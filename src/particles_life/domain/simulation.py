import numpy as np

from particles_life.domain.model import Particles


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

            # Feld mit Mindestabstand, dann Summe über alle j
            # shortcut: min_distance begrenzt 1/r³ nach unten, Doku hat keine
            # Untergrenze; upgrade wenn Doku-Formel übernommen wird
            nenner = np.maximum(d, p.min_distance) ** 3
            a[0, i] = np.sum(m * w * -dx / nenner)
            a[1, i] = np.sum(m * w * -dy / nenner)

        # Geschwindigkeit: V_neu = (1 - Reibung * dt) * V + A * dt
        v = self.particles.velocities
        # shortcut: Reibung ist nicht in ParticleLifeMath.tex, Doku hat V_neu = V + A·dt;
        # entfernen oder dokumentieren
        v = (1 - p.friction * p.time_step) * v + a * p.time_step
        self.particles.velocities = v
        # Position mit der neuen Geschwindigkeit: P_neu = P + V_neu * dt
        self.particles.positions = self.particles.positions + v * p.time_step
