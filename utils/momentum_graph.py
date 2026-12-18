"""Shared force-time figure for practice and print."""


def force_graph_figure(profile, *, for_print=False):
    from matplotlib.figure import Figure

    figure = Figure(figsize=(3.25, 1.65) if for_print else (5.4, 2.8), layout="constrained")
    axis = figure.subplots()
    times, forces = zip(*profile)
    lower, upper = min(0, *forces), max(0, *forces)
    padding = max(0.8, (upper - lower) * 0.08)
    axis.set_ylim(lower - padding, upper + padding)
    axis.axhline(0, color="#172033", linewidth=2, zorder=2)
    if not for_print:
        axis.annotate(
            "Time axis (0 N)", xy=(0.99, 0), xycoords=("axes fraction", "data"),
            xytext=(0, 4), textcoords="offset points", ha="right", va="bottom",
            color="#172033", fontsize=9, fontweight="bold",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
            zorder=4,
        )
    axis.plot(times, forces, color="black" if for_print else "#1d4ed8", linewidth=2, marker="o", markersize=4)
    axis.set(xlabel="Time (s)", ylabel="Net force (N)",
             xticks=sorted(set(times)), yticks=sorted({0, *forces}))
    if for_print:
        axis.tick_params(axis="y", labelsize=8)
        for value, label in zip(axis.get_yticks(), axis.get_yticklabels()):
            # Leave space around zero on asymmetric graphs without moving the ticks.
            if 0 < abs(value) < 0.15 * (upper - lower):
                label.set_verticalalignment("top" if value < 0 else "bottom")
            else:
                label.set_verticalalignment("center")
    axis.grid(alpha=0.25)
    return figure
