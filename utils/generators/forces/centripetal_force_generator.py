"""Algebra-based circular motion practice using the displayed givens."""

from math import atan, ceil, cos, degrees, radians, sin, sqrt, tan
import random

from utils.generators.base_generator import BaseGenerator
from utils.solve_for import generate_selected, target_options


GRAVITY = 10
VERTICAL_STRING = "Vertical Circle on a String"
VERTICAL_LOOP = "Cart on a Vertical Loop"
CONICAL = "Conical Pendulum"
FLAT_CURVE = "Flat Curve with Friction"
# Inward component of weight in units of mg at each position.
VERTICAL_POSITIONS = {"top": 1, "bottom": -1, "side": 0}


def _problem(prompt, answer, unit, explanation, equation, *, givens, target, **diagram):
    return {
        "question": rf"{prompt} Use $g = {GRAVITY}\ \mathrm{{m/s^2}}$.",
        "answers": [round(answer, 6)],
        "units": [unit],
        "explanation": explanation,
        "solution_equations": [equation],
        "diagram_data": diagram,
        "extras": {"circular_motion": {"givens": givens, "target": target}},
    }


class CentripetalForceGenerator(BaseGenerator):
    FIXED_DIFFICULTY = "Medium"

    def __init__(self):
        super().__init__(state_prefix="centripetal_force_")

    def stored_metadata(self):
        radial = r"\sum F_{\mathrm{inward}} = \frac{mv^2}{r}"
        conical = [r"T\cos\theta=mg", r"T\sin\theta=\frac{mv^2}{r}"]
        flat = r"f_s=\frac{mv^2}{r}"
        return {
            VERTICAL_STRING: {
                "id": "centripetal-force.vertical-string",
                "aliases": [VERTICAL_STRING],
                "honors": radial,
                "conceptual": [r"T+mg=\frac{mv_{\mathrm{top}}^2}{r}",
                               r"T-mg=\frac{mv_{\mathrm{bottom}}^2}{r}",
                               r"T=\frac{mv_{\mathrm{side}}^2}{r}"],
            },
            VERTICAL_LOOP: {
                "id": "centripetal-force.vertical-loop",
                "aliases": [VERTICAL_LOOP],
                "honors": radial,
                "conceptual": [r"N+mg=\frac{mv_{\mathrm{top}}^2}{r}",
                               r"N-mg=\frac{mv_{\mathrm{bottom}}^2}{r}",
                               r"N=\frac{mv_{\mathrm{side}}^2}{r}"],
            },
            CONICAL: {
                "id": "centripetal-force.conical-pendulum",
                "aliases": [CONICAL],
                "honors": conical,
                "conceptual": [*conical, r"r=L\sin\theta", r"\tan\theta=\frac{v^2}{rg}"],
            },
            FLAT_CURVE: {
                "id": "centripetal-force.flat-curve",
                "aliases": [FLAT_CURVE],
                "honors": flat,
                "conceptual": [flat, r"N=mg", r"f_s\leq\mu_s N",
                               r"f_{s,\mathrm{max}}=\mu_s N"],
            },
        }

    def choose_problem_dict(self, problem_type, difficulty):
        options = target_options(self, problem_type, self.FIXED_DIFFICULTY)
        if not options:
            raise ValueError(f"Unsupported centripetal-force problem type {problem_type!r}")
        problem = generate_selected(self, problem_type, self.FIXED_DIFFICULTY,
                                    random.choice(options)["id"])
        # The shared selector records a Mixed request separately from its sampled target.
        problem["extras"]["actual_target_id"] = problem["extras"].pop("requested_target_id")
        return problem

    def vertical_circle(self, *, problem_type, solve_for):
        is_string = problem_type == VERTICAL_STRING
        subject = "A ball on a light string" if is_string else "A cart on the inside of a track"
        force_name, symbol = ("tension", "T") if is_string else ("normal force", "N")
        radius = random.randint(1, 6) if is_string else random.randint(4, 18)
        position = "top" if solve_for == "minimum_speed" else random.choice(list(VERTICAL_POSITIONS))
        diagram = {"position": position}
        if solve_for == "minimum_speed":
            condition = "keep the string taut" if is_string else "maintain contact with the track"
            return _problem(
                f"{subject} moves in a vertical circle of radius {radius} m. "
                f"What is its minimum speed at the top to {condition}?",
                sqrt(GRAVITY * radius), "m/s",
                f"At the threshold, the {force_name} is zero. Weight alone supplies the inward force.",
                r"mg=\frac{mv_{\min}^2}{r}\quad\Longrightarrow\quad v_{\min}=\sqrt{gr}",
                givens={"Path radius": f"{radius} m"},
                target=f"minimum speed at the top to {condition}",
                **diagram,
            )

        mass = random.randint(1, 8) if is_string else 10 * random.randint(15, 45)
        inward_weight = VERTICAL_POSITIONS[position]
        # Choose speeds above the local value for a full ideal loop with marginal contact at the top.
        min_radial_accel = GRAVITY * (3 - 2 * inward_weight)
        location = "at the side (level with the center)" if position == "side" else f"at the {position}"
        prompt = f"{subject} has mass {mass} kg and moves in a vertical circle of radius {radius} m."
        explanation = {
            "top": "At the top, weight and the " + force_name + " both point inward.",
            "bottom": "At the bottom, weight points outward and the " + force_name + " points inward.",
            "side": "At the side, weight has no radial component. The " + force_name + " points inward.",
        }[position]
        weight_term = {1: "+mg", 0: "", -1: "-mg"}[inward_weight]
        balance = rf"{symbol}{weight_term}=\frac{{mv^2}}{{r}}"
        if solve_for == "force":
            speed = random.randint(ceil(sqrt(radius * min_radial_accel)) + 1,
                                   ceil(sqrt(radius * min_radial_accel)) + 8)
            return _problem(
                f"{prompt} Its speed {location} is {speed} m/s. Find the {force_name} there.",
                mass * (speed**2 / radius - inward_weight * GRAVITY), "N", explanation,
                balance + rf"\quad\Longrightarrow\quad {symbol}=\frac{{mv^2}}{{r}}"
                + {1: "-mg", 0: "", -1: "+mg"}[inward_weight],
                givens={"Mass": f"{mass} kg", "Path radius": f"{radius} m", "Speed": f"{speed} m/s"},
                target=force_name,
                **diagram,
            )

        radial_accel = min_radial_accel + random.randint(2, 25)
        force = mass * (radial_accel - inward_weight * GRAVITY)
        return _problem(
            f"{prompt} The {force_name} {location} is {force} N. Find its speed there.",
            sqrt(radius * (force / mass + inward_weight * GRAVITY)), "m/s", explanation,
            balance + rf"\quad\Longrightarrow\quad v=\sqrt{{\frac{{({symbol}{weight_term})r}}{{m}}}}",
            givens={"Mass": f"{mass} kg", "Path radius": f"{radius} m",
                    force_name.capitalize(): f"{force} N"},
            target="speed",
            **diagram,
        )

    def conical_pendulum(self, *, solve_for):
        prompt = "A bob on a string moves at constant speed in a horizontal circle."
        if solve_for == "angle":
            radius = random.randint(4, 10) / 4
            speed = random.randint(30, 50) / 10
            return _problem(
                f"{prompt} The circle has radius {radius:g} m and the bob's speed is {speed:g} m/s. "
                "Find the angle the string makes with the vertical. Give your answer in degrees.",
                degrees(atan(speed**2 / (radius * GRAVITY))), "°",
                "Dividing the inward force equation by the vertical balance eliminates tension. "
                "Use inverse tangent in degree mode to find the angle.",
                r"\tan\theta=\frac{v^2}{rg}\quad\Longrightarrow\quad"
                r"\theta=\tan^{-1}\!\left(\frac{v^2}{rg}\right)",
                givens={"Path radius": f"{radius:g} m", "Speed": f"{speed:g} m/s"},
                target="string angle from the vertical",
                angle=None,
            )

        angle = random.randrange(20, 56, 5)
        theta = radians(angle)
        prompt += f" Its string makes a steady angle of {angle}° with the vertical."
        if solve_for == "tension":
            mass = random.randint(1, 8) / 2
            return _problem(
                f"{prompt} The bob has mass {mass:g} kg. Find the string tension.",
                mass * GRAVITY / cos(theta), "N",
                "The vertical component of tension balances the bob's weight.",
                r"T\cos\theta=mg\quad\Longrightarrow\quad T=\frac{mg}{\cos\theta}",
                givens={"Angle from the vertical": f"{angle}°", "Mass": f"{mass:g} kg"},
                target="string tension",
                angle=angle,
            )

        length = random.randint(2, 12) / 2
        radius = length * sin(theta)
        speed = sqrt(radius * GRAVITY * tan(theta))
        distance_prompt = f"{prompt} The string is {length:g} m long."
        explanation = ("The path radius is the horizontal projection of the string. "
                       "Dividing the inward force equation by the vertical balance eliminates tension.")
        relation = r"r=L\sin\theta,\quad v=\sqrt{rg\tan\theta}"
        return _problem(
            f"{distance_prompt} Find the bob's speed.", speed, "m/s", explanation, relation,
            givens={"Angle from the vertical": f"{angle}°", "String length": f"{length:g} m"},
            target="speed", angle=angle,
        )

    def flat_curve(self, *, solve_for):
        radius = 5 * random.randint(5, 20)
        prompt = f"A car travels around a flat, unbanked curve of radius {radius} m."
        if solve_for == "max_speed":
            coefficient = random.randint(3, 9) / 10
            return _problem(
                f"{prompt} The coefficient of static friction is {coefficient:g}. "
                "Find the maximum speed before sliding.",
                sqrt(coefficient * GRAVITY * radius), "m/s",
                "At the speed limit before sliding, static friction reaches its maximum. "
                "The normal force on the flat road equals the car's weight.",
                r"\frac{mv_{\max}^2}{r}=\mu_s mg\quad\Longrightarrow\quad v_{\max}=\sqrt{\mu_s gr}",
                givens={"Path radius": f"{radius} m", "Coefficient of static friction": f"{coefficient:g}"},
                target="maximum speed before sliding",
            )

        speed = random.randint(8, int(sqrt(0.8 * GRAVITY * radius)))
        prompt += f" The car's speed is {speed} m/s."
        if solve_for == "friction":
            mass = 100 * random.randint(10, 20)
            return _problem(
                f"{prompt} The car has mass {mass} kg and does not slide. "
                "Find the magnitude of the actual static friction force on the car.",
                mass * speed**2 / radius, "N",
                "Static friction points inward and supplies the net radial force.",
                r"f_s=\frac{mv^2}{r}",
                givens={"Path radius": f"{radius} m", "Speed": f"{speed} m/s", "Mass": f"{mass} kg"},
                target="magnitude of the actual static friction force",
            )
        return _problem(
            f"{prompt} Find the minimum coefficient of static friction required to avoid sliding.",
            speed**2 / (GRAVITY * radius), "unitless",
            "At the minimum coefficient, the maximum available static friction just supplies "
            "the required inward force. The normal force equals the car's weight.",
            r"\frac{mv^2}{r}=\mu_{s,\min}mg\quad\Longrightarrow\quad\mu_{s,\min}=\frac{v^2}{gr}",
            givens={"Path radius": f"{radius} m", "Speed": f"{speed} m/s"},
            target="minimum coefficient of static friction required to avoid sliding",
        )

    def generate_diagram(self, diagram_data, problem_type, difficulty):
        from utils.generators.forces.centripetal_diagrams import geometry_sketch

        return geometry_sketch(problem_type, diagram_data)
