import numpy as np


class SimulationParameter:
    def __init__(self, n_particles=1000, world_size=100.0, seed=None):
        if n_particles < 1:
            raise ValueError("n_particles muss mindestens 1 sein")
        if world_size <= 0:
            raise ValueError("world_size muss größer als 0 sein")

        self.n_particles = n_particles
        self.world_size = world_size
        self.seed = seed


class Particles:
    def __init__(self, params):
        # Zufallsgenerator mit Seed
        rng = np.random.default_rng(params.seed)

        anzahl = params.n_particles
        groesse = params.world_size

        x_werte = []
        y_werte = []
        # Position ziehen
        for i in range(anzahl):
            x = rng.uniform(0, groesse)
            y = rng.uniform(0, groesse)
            x_werte.append(x)
            y_werte.append(y)

        # listen mergen (2 x n)
        self.positions = np.array([x_werte, y_werte])
        # Anfangsgeschwindigkeit auf 0 
        self.velocities = np.zeros((2, anzahl))