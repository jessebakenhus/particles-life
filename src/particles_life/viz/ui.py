import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


def run(viewmodel):
    fig, ax = plt.subplots(figsize=(7, 7), facecolor="black")
    ax.set_facecolor("black")
    ax.set_xlim(viewmodel.axis_limits())
    ax.set_ylim(viewmodel.axis_limits())
    ax.set_aspect("equal")
    ax.axis("off")

    dots = ax.scatter([], [], s=6)
    dots.set_color(viewmodel.colors())
    label = ax.text(0.02, 0.97, "", color="gray", transform=ax.transAxes)

    def update(frame):
        dots.set_offsets(viewmodel.next_frame())
        label.set_text(viewmodel.label())
        return dots, label

    _animation = FuncAnimation(
        fig, update, interval=30, blit=True, cache_frame_data=False
    )
    
    plt.show()
