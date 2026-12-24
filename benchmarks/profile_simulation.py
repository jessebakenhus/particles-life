import cProfile
from datetime import datetime

from particles_life.application.simulation_service import SimulationService
from particles_life.domain.model import SimulationParameter

STEPS = 2000
PARAMS = SimulationParameter(n_particles=500, seed=1)

with cProfile.Profile() as profiler:
    SimulationService(PARAMS).simulieren(STEPS)

datei = f"benchmarks/results/{datetime.now():%Y%m%d-%H%M%S}_n{PARAMS.n_particles}_steps{STEPS}.prof"
profiler.dump_stats(datei)
print(datei)
