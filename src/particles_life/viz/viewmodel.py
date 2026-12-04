import numpy as np

COLORS = np.array(["red", "green", "yellow", "deepskyblue"])


class SimulationViewModel:
    def __init__(self, service, steps_per_frame=3):
        self.service = service
        self.steps_per_frame = steps_per_frame
        self.step_count = 0

    def axis_limits(self):
        return 0, self.service.params.world_size

    def colors(self):
        _, types = self.service.snapshot()
        return COLORS[types]

    def next_frame(self):
        self.service.simulieren(self.steps_per_frame)
        self.step_count += self.steps_per_frame
        positions, _ = self.service.snapshot()
        return positions.T

    def label(self):
        return f"Schritt {self.step_count}"
