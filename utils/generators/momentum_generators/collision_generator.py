import random
from math import gcd

from utils.generators.base_generator import BaseGenerator
from utils.word_lists import objects


class CollisionGenerator(BaseGenerator):
    SCENARIO_WEIGHTS = {
        "overtaking": 1,
        "head-on": 1,
        "stationary": 1,
        "balanced": 1,
    }

    def __init__(self):
        super().__init__(state_prefix="collision_")

    def numbers(self, difficulty):
        """Reverse the two center-of-mass velocities, then shift to the lab frame."""
        if difficulty < 3:
            raise ValueError("Difficulty must be at least 3.")

        # Sampling with integer counts keeps the entire construction discrete.
        scenario, = random.sample(
            list(self.SCENARIO_WEIGHTS), k=1, counts=list(self.SCENARIO_WEIGHTS.values())
        )
        if scenario == "overtaking":
            c = random.randint(2, difficulty - 1)
            b = random.randint(1, min(c - 1, difficulty - c))
        elif scenario == "head-on":
            c = random.randint(1, (difficulty - 1) // 2)
            b = random.randint(c + 1, difficulty - c)
        elif scenario == "stationary":
            c = random.randint(1, difficulty // 2)
            b = c
        else:  # Balanced momentum
            c = 0
            b = random.randint(1, difficulty)
        a = random.randint(1, difficulty - c)

        # m1*a == m2*b. Scale the reduced mass ratio within the same bound.
        divisor = gcd(a, b)
        scale = random.randint(1, difficulty // (max(a, b) // divisor))
        m1 = (b // divisor) * scale
        m2 = (a // divisor) * scale

        sign = random.choice((-1, 1))
        v1, v2 = sign * (c + a), sign * (c - b)
        v1_p, v2_p = sign * (c - a), sign * (c + b)
        v3 = sign * c
        if random.getrandbits(1):
            m1, m2 = m2, m1
            v1, v2 = v2, v1
            v1_p, v2_p = v2_p, v1_p
        return m1, v1, m2, v2, v1_p, v2_p, v3

    def choose_problem_dict(self, collision_type: str, difficulty: str):
        m1, v1, m2, v2, v1_p, v2_p, v3 = self.numbers(self.get_difficulty_range(difficulty))
        object1, object2 = random.sample(objects, 2)
        if v1 == 0 or v2 == 0:
            moving, resting = (object1, object2) if v1 else (object2, object1)
            event = f"The {moving} hits the stationary {resting}."
        elif v1 * v2 < 0:
            event = "They collide head-on."
        else:
            faster, slower = (object1, object2) if abs(v1) > abs(v2) else (object2, object1)
            event = f"The {faster} catches up to and hits the {slower}."

        worksheet_question = (
            f"A {m1} kg {object1} has a velocity of {v1} m/s "
            f"and a {m2} kg {object2} has a velocity of {v2} m/s. {event} "
        )
        question = "Take right as positive. " + worksheet_question
        simple_lines = [
            f"The {m1} kg {object1} starts at {v1} m/s.",
            f"The {m2} kg {object2} starts at {v2} m/s.",
            event,
        ]
        if collision_type == "Elastic Collision":
            worksheet_question += f"Afterward, the {object1} has a velocity of {v1_p} m/s."
            simple_lines.append(f"The first object has a final velocity of {v1_p} m/s.")
            question += (
                f"After the elastic collision, the {object1} has a velocity of {v1_p} m/s. "
                f"What is the final velocity of the {object2}?"
            )
            answer = v2_p
            unit = f"{object2} final velocity (m/s)"
        else:
            question += "They stick together. What is their combined final velocity?"
            answer = v3
            unit = f"{object1} and {object2} combined final velocity (m/s)"
        givens = {"m1 (kg)": m1, "v1 initial (m/s)": v1, "m2 (kg)": m2, "v2 initial (m/s)": v2}
        target = "Shared final velocity (m/s)"
        if collision_type == "Elastic Collision":
            givens["v1 final (m/s)"] = v1_p
            target = "v2 final (m/s)"
        return {"question": question, "answers": [answer], "units": [unit],
                "worksheet_question": worksheet_question.strip(), "simple_question": "  \n".join(simple_lines),
                "extras": {"givens": givens, "requested": target}}

    def stored_metadata(self) -> dict[str, dict]:
        """Return metadata mapping for this generator."""
        return {
            "Inelastic Collision": {
                "id": "collision.inelastic-collision",
                "aliases": ["Inelastic Collision"],
                "honors": r"p_1 + p_2 = p'",
                "conceptual": r""" \frac{m_1v_1 + m_2v_2}{m_1+m_2}=v'
                """
                },
            "Elastic Collision": {
                "id": "collision.elastic-collision",
                "aliases": ["Elastic Collision"],
                "honors": r"p_1 + p_2 = p_1' + p_2'",
                "conceptual": r"""m_1v_1+m_2v_2 = m_1v_1' + m_2v_2'"""
                },
        }

