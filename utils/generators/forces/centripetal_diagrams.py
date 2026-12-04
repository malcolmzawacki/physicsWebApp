"""Geometry sketches for circular-motion prompts."""

from math import cos, radians, sin

from matplotlib.figure import Figure
from matplotlib.patches import Arc, Circle, Ellipse, Rectangle
from matplotlib.transforms import Affine2D

from utils.generators.forces.centripetal_force_generator import CONICAL, FLAT_CURVE, VERTICAL_STRING


INK = "#263449"
GUIDE = "#586c82"
OBJECT = "#096e87"


def _vertical_circle(ax, position, *, on_string):
    x, y = {"top": (0, 1), "bottom": (0, -1), "side": (1, 0)}[position]
    ax.add_patch(Circle((0, 0), 1, fill=False, edgecolor=GUIDE,
                        linewidth=1.5 if on_string else 3,
                        linestyle="--" if on_string else "-"))
    ax.plot([0, x], [0, y], color=INK, linewidth=1.5, linestyle="-" if on_string else ":")
    ax.plot(0, 0, "o", color=INK, markersize=4)
    ax.text(-0.12, -0.12, "Pivot" if on_string else "Center", ha="right", va="top", color=INK)

    if on_string:
        ax.add_patch(Circle((x, y), 0.085, color=OBJECT, zorder=4))
    else:
        # In local coordinates, the wheel side of the cart sits against the track.
        angle = {"top": 180, "bottom": 0, "side": 90}[position]
        tangent = Affine2D().rotate_deg(angle).translate(0.88 * x, 0.88 * y) + ax.transData
        ax.add_patch(Rectangle((-0.15, -0.045), 0.30, 0.13, facecolor=OBJECT,
                               transform=tangent, zorder=4))
        for wheel in (-0.095, 0.095):
            ax.add_patch(Circle((wheel, -0.073), 0.037, color=INK, transform=tangent, zorder=5))

    ax.text(1.23 * x, 1.21 * y, position.capitalize(),
            ha="left" if x else "center", va="center", color=INK, weight="bold")
    ax.set(xlim=(-1.25, 1.67), ylim=(-1.43, 1.43))


def _conical_pendulum(ax, angle):
    sketch_angle = 40 if angle is None else angle
    angle_label = r"$\theta$" if angle is None else f"{angle}°"
    theta = radians(sketch_angle)
    x, y = 2 * sin(theta), -2 * cos(theta)
    ax.add_patch(Ellipse((0, y), 2 * x, 0.55 * x, fill=False, edgecolor=GUIDE, linestyle="--"))
    ax.plot([0, 0], [0, y], color=GUIDE, linestyle=":", linewidth=1.4)
    ax.plot([0, x], [y, y], color=GUIDE, linewidth=1.2)
    ax.plot([0, x], [0, y], color=INK, linewidth=1.7)
    ax.plot([-0.3, 0.3], [0, 0], color=INK, linewidth=2)
    ax.plot(0, 0, "o", color=INK, markersize=4)
    ax.add_patch(Circle((x, y), 0.08, color=OBJECT, zorder=4))
    ax.add_patch(Arc((0, 0), 1.2, 1.2, theta1=270, theta2=270 + sketch_angle, color=OBJECT))
    ax.text(0.92 * sin(theta / 2), -0.92 * cos(theta / 2), angle_label,
            ha="center", va="center", color=INK)
    ax.text(-0.07, y * 0.50, "Vertical", ha="right", va="center", color=INK)
    ax.text(x / 2, y - 0.06, "$r$", ha="center", va="top", color=INK)
    ax.text(0, y - 0.33 * x - 0.10, "Horizontal circular path", ha="center", va="top", color=INK)
    if angle is None:
        ax.text(0, -2.32, "Sketch not to scale", ha="center", va="top", color=GUIDE, fontsize=8)
    ax.set(xlim=(-1.95, 1.95), ylim=(-2.52, 0.30))


def _flat_curve(ax):
    for radius, color, style, width in (
        (1.55, INK, "-", 1.8), (1.85, GUIDE, "--", 1.4), (2.15, INK, "-", 1.8),
    ):
        ax.add_patch(Arc((0, 0), 2 * radius, 2 * radius, theta1=15, theta2=165,
                         color=color, linestyle=style, linewidth=width))
    ax.plot([0, 0], [0, 1.85], color=GUIDE, linestyle=":", linewidth=1.4)
    ax.plot(0, 0, "o", color=INK, markersize=4)
    ax.add_patch(Rectangle((-0.21, 1.74), 0.42, 0.22, facecolor=OBJECT, zorder=4))
    ax.text(0, 2.29, "Car", ha="center", color=INK, weight="bold")
    ax.text(0.10, 0.88, "$r$", va="center", color=INK)
    ax.text(0, -0.12, "Center of curve", ha="center", va="top", color=INK)
    ax.text(0, -0.44, "Overhead view", ha="center", va="top", color=INK)
    ax.set(xlim=(-2.25, 2.25), ylim=(-0.72, 2.58))


def geometry_sketch(problem_type, diagram_data):
    figure = Figure(figsize=(4.2, 2.45), layout="constrained")
    ax = figure.subplots()
    ax.set_aspect("equal")
    ax.axis("off")
    if problem_type == CONICAL:
        _conical_pendulum(ax, diagram_data["angle"])
    elif problem_type == FLAT_CURVE:
        _flat_curve(ax)
    else:
        _vertical_circle(ax, diagram_data["position"], on_string=problem_type == VERTICAL_STRING)
    return figure
