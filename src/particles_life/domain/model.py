import numpy as np


class SimulationParameter:
    def __init__(
            self,
            n_particles=1000,
            n_types=4,
            world_size=100.0,
            seed=None,
            interaction_matrix=None,
            max_influence_range=7.85,
            decay=3.0,
            min_distance=0.5,
            friction=1.0,
            time_step=0.01,
    ):
        if n_particles < 1:
            raise ValueError("n_particles muss mindestens 1 sein")
        if n_types < 1:
            raise ValueError("n_types muss mindestens 1 sein")
        if world_size <= 0:
            raise ValueError("world_size muss größer als 0 sein")
        if time_step <= 0:
            raise ValueError("time_step muss größer als 0 sein")
        if min_distance <= 0:
            raise ValueError("min_distance muss größer als 0 sein")
        if friction < 0 or friction * time_step >= 1:
            raise ValueError("friction * time_step muss zwischen 0 und 1 liegen")

        self.n_particles = n_particles
        self.world_size = world_size
        self.seed = seed
        self.n_types = n_types
        self.interaction_matrix = interaction_matrix
        self.max_influence_range = max_influence_range
        self.decay = decay
        self.min_distance = min_distance
        self.friction = friction
        self.time_step = time_step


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

        self.types = rng.integers(0, params.n_types, size=anzahl)
        # Interaktionsmatrix
        # zwischen -1 und 1
        k = params.n_types
        if params.interaction_matrix is None:
            self.interaction_matrix = rng.uniform(-1, 1, size=(k, k))
        # selbst definiert
        else:
            self.interaction_matrix = np.array(params.interaction_matrix)
