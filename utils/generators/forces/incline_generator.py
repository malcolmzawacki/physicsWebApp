import random
from random import randint as ri
import math
from utils.word_lists import random_noun
from utils.generators.base_generator import BaseGenerator


class InclineGenerator(BaseGenerator):
    def __init__(self):
        super().__init__(state_prefix="incline_")
    
    def choose_problem_dict(self, problem_type, difficulty):
        if problem_type == "Static Incline":
            return self.static_incline()
        elif problem_type == "Frictionless Incline":
            return self.frictionless_incline()
        elif problem_type == "Kinetic Friction Incline":
            return self.kinetic_friction_incline()
    
    
    def stored_metadata(self) -> dict[str, dict]:
        """Return metadata mapping for this generator."""
        return {
            "Static Incline": {
                "id": "incline.static-incline",
                "aliases": ["Static Incline"],
                "honors": r"""
                      \Sigma F \;=\; ma""",

                "conceptual": r"""\Large{
                      \Sigma F \;=\; ma 
                      \quad\quad | \quad\quad
                      m \;=\; \frac{\Sigma F}{a}
                      \quad\quad | \quad\quad
                      a \;=\; \frac{\Sigma F}{m}
                      }"""
            },
            "Frictionless Incline": {
                "id": "incline.frictionless-incline",
                "aliases": ["Frictionless Incline"],
                "honors": r"""
                      \Sigma F \;=\; ma""",

                "conceptual": r"""\Large{
                      \Sigma F \;=\; ma 
                      \quad\quad | \quad\quad
                      m \;=\; \frac{\Sigma F}{a}
                      \quad\quad | \quad\quad
                      a \;=\; \frac{\Sigma F}{m}
                      }"""
            },
            "Kinetic Friction Incline": {
                "id": "incline.kinetic-friction-incline",
                "aliases": ["Kinetic Friction Incline"],
                "honors": r"""
                      \Sigma F \;=\; ma""",

                "conceptual": r"""\Large{
                      \Sigma F \;=\; ma 
                      \quad\quad | \quad\quad
                      m \;=\; \frac{\Sigma F}{a}
                      \quad\quad | \quad\quad
                      a \;=\; \frac{\Sigma F}{m}
                      }"""
            }
        }
    
    def incline_nums(self):
        theta = ri(1,44)
        mu_max = math.tan(math.pi*theta/180)
        accel_no_mu = 10*math.sin(math.pi*theta/180)
        mu_k = ri(1, math.floor(100*mu_max))/100
        accel_mu_k = accel_no_mu - 10*mu_k*math.cos(math.pi*theta/180)
        return {
            "angle": theta,
            "static coeff": mu_max,
            "accel w/o frict": accel_no_mu,
            "kinetic coeff": mu_k,
            "accel w/ frict": accel_mu_k
        }

    def static_incline(self, solve_for = None):
        """solve for options are: angle, or static coeff"""
        if solve_for == None:
            solve_for = random.choice([
                "angle",
                "static coeff"
            ])
        q_nums = self.incline_nums()
        noun = random_noun()
        mass = ri(1,25)
        if solve_for == "angle":
            given = {"Coefficient of static friction": f'{q_nums["static coeff"]:.4f}'}
            target = "Find the steepest angle at which it stays at rest."
            question = f"""A {mass} kg {noun} sits at rest on an inclined plane.
            The coefficient of static friction between the {noun} and the plane is {q_nums["static coeff"]:.4f}.
            What is the maximum angle of the inclined plane that keeps the object at rest?"""
            answer = [q_nums["angle"]]
            unit = ["Angle (degrees)"]
        else:
            given = {"Incline angle": f'{q_nums["angle"]}°'}
            target = "Find the smallest coefficient of static friction that keeps it at rest."
            question = f"""A {mass} kg {noun} sits at rest on an inclined plane.
            The plane sits at an angle of {q_nums["angle"]} degrees.
            What is the minimum coefficient of static friction between the {noun} and the plane?"""
            answer = [q_nums["static coeff"]]
            unit = ["Coefficient of Static Friction"]
        return self._incline_problem(question, answer, unit, noun, mass, given, target)
    
    def frictionless_incline(self, solve_for = None):
        """solve for options are: angle, or accel"""
        if solve_for == None:
            solve_for = random.choice([
                "angle",
                "accel"
            ])
        q_nums = self.incline_nums()
        accel = q_nums["accel w/o frict"]
        noun = random_noun()
        mass = ri(1,25)
        if solve_for == "angle":
            given = {"Downhill acceleration": f"{accel:.4f} m/s²"}
            target = "Find the incline angle."
            question = f"""A {mass} kg {noun} accelerates down an inclined plane at {accel:.4f} m/s².
            What is the angle of the inclined plane?"""
            answer = [q_nums["angle"]]
            unit = ["Angle (degrees)"]
        else:
            given = {"Incline angle": f'{q_nums["angle"]}°'}
            target = "Find the downhill acceleration."
            question = f"""A {mass} kg {noun} accelerates down an inclined plane.
            The plane sits at an angle of {q_nums["angle"]} degrees.
            What is the acceleration of the {noun} down the plane?"""
            answer = [accel]
            unit = [f"{noun}'s acceleration (m/s²)"]
        return self._incline_problem(question, answer, unit, noun, mass, given, target)
    
        
    def kinetic_friction_incline(self, solve_for = None):
        """solve for options are: accel, coeff"""
        if solve_for == None:
            solve_for = random.choice([
                "accel",
                "coeff"
            ])
        q_nums = self.incline_nums()
        accel = q_nums["accel w/ frict"]
        coeff = q_nums["kinetic coeff"]
        noun = random_noun()
        mass = ri(1,25)

        if solve_for == "accel":
            given = {"Incline angle": f'{q_nums["angle"]}°', "Coefficient of kinetic friction": f"{coeff:.4f}"}
            target = "Find the downhill acceleration."
            question = f"""A {mass} kg {noun} slides downhill on an inclined plane.
            The plane sits at an angle of {q_nums["angle"]} degrees.
            The coefficient of kinetic friction between the {noun} and the plane is {coeff:.4f}.
            What is the acceleration of the {noun} down the plane?"""
            answer = [accel]
            unit = [f"{noun}'s acceleration (m/s²)"]
        else:
            given = {"Downhill acceleration": f"{accel:.4f} m/s²", "Incline angle": f'{q_nums["angle"]}°'}
            target = "Find the coefficient of kinetic friction."
            question = f"""A {mass} kg {noun} slides downhill on an inclined plane.
            Its downhill acceleration is {accel:.4f} m/s².
            The plane sits at an angle of {q_nums["angle"]} degrees.
            What is the coefficient of kinetic friction between the {noun} and the plane?"""
            answer = [coeff]
            unit = ["Coefficient of Kinetic Friction"]
        return self._incline_problem(question, answer, unit, noun, mass, given, target)

    @staticmethod
    def _incline_problem(question, answers, units, noun, mass, given, target):
        """Carry the displayed objects, givens and target into worksheet support."""
        return {"question": question, "answers": answers, "units": units, "extras": {
            "incline": {"object": noun, "given": {"Mass": f"{mass} kg", **given}, "target": target},
        }}
