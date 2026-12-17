"""Adapt the reviewed Momentum practice boards for paper."""

from utils.momentum_bookkeeping import FORCE_AREA_LEVELS, random_force_area, random_impulse_table, random_sticking_ledger
from utils.momentum_graph import force_graph_figure
from utils.momentum_practice import random_collision_board, random_momentum_board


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
        lines = [self.instructions]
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
        }
        if table:
            result["worksheet_table"] = table
            if self.topic == "Sticking collisions":
                result["worksheet_table_followup"] = "Shared final velocity (m/s): __________"
        else:
            lines.append("Circle one answer where choices are shown.")
            for q in board.questions:
                choices = " / ".join(q.choices)
                lines.append(f"{q.prompt} {choices or '__________'}")
        if board.force_profile:
            result.update(diagram_data=board.force_profile, inset_diagram=True, inset_doc_width=3.25)
        result["question"] = "  \n".join(lines)
        return result

    def generate_diagram(self, diagram_data, problem_type=None, difficulty=None):
        return force_graph_figure(diagram_data, for_print=True)


class WorksheetMomentumComparisons(MomentumWorksheet):
    topic = "Momentum magnitude and direction"
    instructions = ("Rank cart momentum magnitudes. Use 1 for greatest and give equal magnitudes the same rank. "
                    "Use the next rank for each distinct magnitude. Right is positive.")

    def make_board(self, difficulty):
        return random_momentum_board(self.previous)


class WorksheetCollisionComparisons(MomentumWorksheet):
    topic = "Impulse and average force"
    instructions = "Compare the two carts during separate collisions. Right is positive."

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
    instructions = "Use the net force graph to find the signed impulse and direction of momentum change. Right is positive."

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
        return
    choices = problem.pop("button_options")[0]
    target = "force-time pair" if problem["difficulty"] == "Hard" else "change in momentum"
    prompt = f"Circle the correct {target}. Right is positive."
    options = [f"{letter}) {choice}" for letter, choice in zip("ABCD", choices)]
    correct = choices.index(problem["answers"][0])
    problem.update(
        question="  \n".join([prompt, *options]),
        answers=[options[correct]], units=["Choice"],
        diagram_renderer=impulse_inset, inset_diagram=True, inset_doc_width=2.7,
    )
