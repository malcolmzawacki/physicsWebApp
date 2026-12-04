"""Shared force-time figure for practice and print."""


def force_graph_figure(profile):
    from matplotlib.figure import Figure

    figure = Figure(figsize=(5.4, 2.8), layout="constrained")
    axis = figure.subplots()
    times, forces = zip(*profile)
    lower, upper = min(0, *forces), max(0, *forces)
    padding = max(0.8, (upper - lower) * 0.08)
    axis.set_ylim(lower - padding, upper + padding)
    axis.axhline(0, color="#172033", linewidth=2, zorder=2)
    axis.annotate(
        "Time axis (0 N)", xy=(0.99, 0), xycoords=("axes fraction", "data"),
        xytext=(0, 4), textcoords="offset points", ha="right", va="bottom",
        color="#172033", fontsize=9, fontweight="bold",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        zorder=4,
    )
    axis.plot(times, forces, color="#1d4ed8", linewidth=2, marker="o", markersize=4)
    axis.set(xlabel="Time (s)", ylabel="Net force (N)",
             xticks=sorted(set(times)), yticks=sorted({0, *forces}))
    axis.grid(alpha=0.25)
    return figure
