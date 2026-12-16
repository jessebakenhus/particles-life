from particles_life.application.simulation_service import SimulationService
from particles_life.domain.model import SimulationParameter
from particles_life.viz import ui
from particles_life.viz.viewmodel import SimulationViewModel

DEMO_MATRIX = [
    [0.5, 0.8, -0.3, -0.6],
    [-0.6, 0.2, 0.8, 0.0],
    [0.0, -0.6, -0.4, 0.8],
    [0.8, 0.0, -0.6, 0.3],
]


def main():
    params = SimulationParameter(
        n_particles=600,
        world_size=50.0,
        seed=42,
        interaction_matrix=DEMO_MATRIX,
        time_step=0.05,
    )
    viewmodel = SimulationViewModel(SimulationService(params))
    ui.run(viewmodel)
