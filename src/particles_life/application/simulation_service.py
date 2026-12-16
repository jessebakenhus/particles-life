from particles_life.domain.simulation import Simulation


class SimulationService:
    def __init__(self, params):
        self.params = params
        self.simulation = Simulation(params)

    def simulieren(self, steps=1):
        for _ in range(steps):
            self.simulation.step()

    def snapshot(self):
        p = self.simulation.particles
        return p.positions, p.types

    def update_params(self, params):
        self.simulation.update_parm(params)