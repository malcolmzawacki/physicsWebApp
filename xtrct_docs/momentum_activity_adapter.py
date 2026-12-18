"""Adapt the reviewed Momentum practice boards for paper."""

from utils.momentum_bookkeeping import FORCE_AREA_LEVELS, random_force_area, random_impulse_table, random_sticking_ledger
from utils.momentum_graph import force_graph_figure
from utils.momentum_practice import HALF_SPEED, random_collision_board, random_momentum_board


def _short_values(givens, target):
    """Print only sampled givens. Keep signs and units with their values."""
    values = []
    for label, value in givens.items():
        name, unit = label.rstrip(")").rsplit(" (", 1)
        name = {"Initial p": "Initial momentum", "Final p": "Final momentum",
                "Δp": "Momentum change", "Δv": "Velocity change"}.get(name, name)
        values.append(f"{name} = {value} {unit}")
    name, unit = target.rstrip(")").rsplit(" (", 1)
    return ("  \n".join(values) + f"  \nFind the {name.lower()} ({unit}).").replace("Ns", "N·s")


class MomentumWorksheet:
    DIFFICULTIES = ("Standard",)

    def __init__(self):
        self.previous = None

    def get_problem_types(self):
        return [self.topic]

    def choose_problem_dict(self, problem_type, difficulty):
        if problem_type != self.topic or difficulty not in self.DIFFICULTIES:
            raise ValueError("Unsupported Momentum worksheet request")
        board = self.make_board(difficulty)
        self.previous = board
        lines = []
        table = None
        for label, facts in board.cards:
            if facts.startswith("| "):
                rows = facts.splitlines()
                table = [
                    [cell.strip().replace("?", "________") for cell in row.strip("|").split("|")]
                    for row in (rows[0], *rows[2:])
                ]
            elif not board.force_profile:
                facts = "   |   ".join(line.strip() for line in facts.splitlines())
                lines.append(f"**{label}**   {facts}")

        result = {
            "answers": [q.answer for q in board.questions],
            "units": [q.prompt for q in board.questions],
            "section_instructions": self.instructions,
            "board_givens": board.givens,
        }
        if table:
            result["worksheet_table"] = table
            if self.topic == "Sticking collisions":
                result["worksheet_table_followup"] = "Shared final velocity (m/s): __________"
        else:
            result["worksheet_parts"] = [
                {"prompt": q.prompt, "simple_prompt": short, "choices": list(q.choices)}
                for q, short in zip(board.questions, self.short_prompts(board), strict=True)
            ]
        if board.force_profile:
            result.update(diagram_data=board.force_profile, inset_diagram=True, inset_doc_width=3.25)
        result["question"] = "  \n".join(lines) or board.cards[0][0]
        if lines:
            # The printed card labels already carry the emphasis in both versions.
            result["auto_emphasis"] = False
        if not table and not board.force_profile:
            result["simple_question"] = self.short_cases(board)
        return result

    def generate_diagram(self, diagram_data, problem_type=None, difficulty=None):
        return force_graph_figure(diagram_data, for_print=True)


class WorksheetMomentumComparisons(MomentumWorksheet):
    topic = "Momentum magnitude and direction"
    instructions = ("Rank cart momentum magnitudes. Use 1 for greatest and give equal magnitudes the same rank. "
                    "Use the next rank for each distinct magnitude. Right is positive. Circle one answer per part.")

    def short_cases(self, board):
        return "  \n".join(f"**Cart {letter}**   {case['kg']} kg, {case['m/s']} m/s"
                          for letter, case in board.givens.items())

    def short_prompts(self, board):
        change = ("Half the speed, same mass and direction." if board.questions[-1] == HALF_SPEED
                  else "Double the mass, same velocity.")
        return ("Cart A rank", "Cart B rank", "Cart C rank", "Cart A momentum direction",
                f"Cart B: {change} How does its momentum magnitude change?")

    def make_board(self, difficulty):
        return random_momentum_board(self.previous)


class WorksheetCollisionComparisons(MomentumWorksheet):
    topic = "Impulse and average force"
    instructions = "Compare the two carts during separate collisions. Right is positive. Circle one answer per part."

    def short_cases(self, board):
        rows = []
        for letter, case in board.givens.items():
            duration = case["Duration (s)"]
            time = "unknown" if duration is None else f"{duration:g} s"
            rows.append(f"**Case {letter}**   {case['kg']} kg   |   Before {case['Before (m/s)']} m/s"
                        f"   |   After {case['After (m/s)']} m/s   |   Duration {time}")
        return "  \n".join(rows)

    def short_prompts(self, board):
        return ("Greater momentum change magnitude?", "Greater net impulse magnitude?",
                "Greater average net force magnitude?")

    def make_board(self, difficulty):
        return random_collision_board(self.previous)


class WorksheetImpulseTable(MomentumWorksheet):
    topic = "Missing values"
    instructions = "Fill in the missing values. Give durations in seconds. Right is positive."

    def make_board(self, difficulty):
        return random_impulse_table(self.previous)


class WorksheetStickingLedger(MomentumWorksheet):
    topic = "Sticking collisions"
    instructions = ("Cart A starts to the left of cart B. They collide and stick. External horizontal impulse "
                    "is negligible. Use right as positive and fill in the momentum ledger.")

    def make_board(self, difficulty):
        return random_sticking_ledger(self.previous)


class WorksheetForceTimeGraphs(MomentumWorksheet):
    topic = "Signed area and direction"
    DIFFICULTIES = FORCE_AREA_LEVELS
    instructions = "Use each graph to find the signed net impulse. Circle the direction of momentum change. Right is positive."

    def short_prompts(self, board):
        return ("Signed net impulse (N·s)", "Momentum change direction")

    def make_board(self, difficulty):
        return random_force_area(self.previous, difficulty=difficulty)


def impulse_inset(data):
    """Draw two states at print size using a common signed arrow scale."""
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle

    fig = Figure(figsize=(2.7, 0.92))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 2), ylim=(0, 1))
    ax.set_axis_off()
    values = data["before_value"], data["after_value"]
    scale = 0.78 / max(map(abs, values))
    unit = "N·s" if data["label_type"] == "momentum" else "m/s"
    for x, label, value in zip((0.5, 1.5), ("Before", "After"), values):
        ax.text(x, 0.89, f"{value} {unit}", ha="center", va="center", fontsize=10)
        length = value * scale
        ax.arrow(x - length / 2, 0.68, length, 0, width=.014, head_width=.09,
                 head_length=min(.08, abs(length) / 2), length_includes_head=True, color="black")
        ax.add_patch(Rectangle((x - .35, .29), .7, .28, fill=False))
        ax.text(x, .43, f"{data['mass']} kg", ha="center", va="center", fontsize=9)
        ax.text(x, .13, label, ha="center", va="center", fontsize=9)
    return fig


def prepare_impulse_question(problem):
    """Keep the sampled choices and givens together beside the paper diagram."""
    if not problem.get("diagram_data"):
        problem["question"] = " ".join(problem["question"].split())
        problem["simple_question"] = _short_values(problem["extras"]["givens"], problem["units"][0])
        return
    choices = problem.pop("button_options")[0]
    options = [f"{letter}) {choice}" for letter, choice in zip("ABCD", choices)]
    correct = choices.index(problem["answers"][0])
    problem.update(
        question="Force and time" if problem["difficulty"] == "Hard" else "Change in momentum",
        worksheet_parts=[{"prompt": "", "choices": options, "stacked": True}],
        answers=[options[correct]], units=["Choice"],
        diagram_renderer=impulse_inset, inset_diagram=True, inset_doc_width=2.7,
    )


def prepare_momentum_section(section, activity, kind, difficulty):
    """Separate the shared task from the data and choices for each question."""
    problems = section["problems"]
    if activity == "Impulse":
        for problem in problems:
            prepare_impulse_question(problem)
        from utils import impulse_support
        impulse_support.prepare_section(section, kind)
    elif activity == "Collisions":
        section["section_instructions"] = "Take right as positive. " + (
            "Each collision is elastic. Find the second object's final velocity."
            if kind == "Elastic Collision" else "The objects stick together. Find their shared final velocity."
        )
        for problem in problems:
            problem["question"] = problem.pop("worksheet_question")
        from utils import collisions_support
        collisions_support.prepare_section(section, kind)
    elif activity == "Momentum":
        from utils import momentum_support
        momentum_support.prepare_section(section, kind)
    else:
        from utils.momentum_board_support import BOARD_SUPPORT
        section["section_instructions"] = problems[0]["section_instructions"]
        for problem in problems:
            problem.pop("section_instructions")
        BOARD_SUPPORT[activity].prepare_section(section, kind)
