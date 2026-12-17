"""Original one-dimensional cases for the three momentum practice pilots."""

import random
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Question:
    prompt: str
    choices: tuple[str, ...]
    answer: str | int | float
    feedback: str


@dataclass(frozen=True)
class Board:
    cards: tuple[tuple[str, str], ...]
    questions: tuple[Question, ...]
    force_profile: tuple[tuple[int, int], ...] = ()
    givens: dict | None = None
    targets: tuple[str, ...] = ()


RANKS = ("1", "2", "3")
DIRECTIONS = ("Left", "Right", "No direction")
COMPARISONS = ("Case A", "Case B", "Equal", "Cannot determine")


def velocity_text(velocity):
    if velocity == 0:
        return "At rest (0 m/s)"
    direction = "right →" if velocity > 0 else "← left"
    return f"{abs(velocity)} m/s {direction}"


def momentum_board(objects, change):
    momenta = [mass * velocity for mass, velocity in objects]
    magnitudes = sorted({abs(p) for p in momenta}, reverse=True)
    direction = "No direction"
    if momenta[0]:
        direction = "Right" if momenta[0] > 0 else "Left"
    cards = tuple(
        (f"Cart {letter}", f"**Mass:** {mass} kg  \n**Velocity:** {velocity_text(velocity)}")
        for letter, (mass, velocity) in zip("ABC", objects)
    )
    ranking = tuple(
        Question(f"Rank for cart {letter}", RANKS, str(magnitudes.index(abs(p)) + 1),
                 f"Cart {letter} has momentum magnitude {abs(p)} kg·m/s. Compare this with the other carts.")
        for letter, p in zip("ABC", momenta)
    )
    direction_feedback = (
        "Cart A is at rest, so its momentum is zero and has no direction."
        if not momenta[0]
        else f"Cart A moves {direction.lower()}, so its momentum points {direction.lower()}."
    )
    return Board(cards, (*ranking, Question(
        "What is the direction of cart A’s momentum?", DIRECTIONS, direction,
        direction_feedback
    ), change), givens={letter: {"kg": m, "m/s": v} for letter, (m, v) in zip("ABC", objects)},
        targets=("Rank A", "Rank B", "Rank C", "A momentum direction",
                 "B |p| at half speed" if change == HALF_SPEED else "B |p| at double mass"))


DOUBLE_MASS = Question(
    "Cart B keeps its velocity and doubles its mass. What happens to its momentum magnitude?",
    ("Halves", "Stays the same", "Doubles"), "Doubles",
    "With the same nonzero velocity, twice the mass gives twice the momentum magnitude."
)
HALF_SPEED = Question(
    "Cart B keeps its mass and direction and halves its speed. What happens to its momentum magnitude?",
    ("Halves", "Stays the same", "Doubles"), "Halves",
    "With the same mass, half the speed gives half the momentum magnitude."
)
DOUBLE_MASS_AT_REST = Question(
    DOUBLE_MASS.prompt, DOUBLE_MASS.choices, "Stays the same",
    "Cart B is at rest. Its momentum stays zero when its mass doubles."
)


def random_momentum_board(previous=None, rng=random):
    """Draw three distinct cart configurations and avoid repeating the last board."""
    configurations = [(mass, velocity) for mass in range(1, 11) for velocity in range(-10, 11)]
    while True:
        carts = rng.sample(configurations, 3)
        change = rng.choice((DOUBLE_MASS, HALF_SPEED)) if carts[1][1] else DOUBLE_MASS_AT_REST
        board = momentum_board(carts, change)
        if previous is None or board.cards != previous.cards:
            return board


def duration_text(seconds):
    """Format the tenths-of-a-second values used in these activities."""
    return f"{float(seconds):g}"


def random_collision_board(previous=None, rng=random):
    while True:
        mass_a, mass_b = (rng.randint(1, 10) for _ in range(2))
        before_a, after_a = rng.sample(range(-10, 11), 2)
        before_b, after_b = rng.sample(range(-10, 11), 2)
        time_a, time_b = (Fraction(tenths, 10) for tenths in rng.sample(range(1, 11), 2))
        comparison = rng.randrange(5)
        if comparison in (0, 1):
            # Mirror the motion to give the same impulse magnitude in both cases.
            mass_b, before_b, after_b = mass_a, -before_a, -after_a
            if comparison == 0:
                time_b = time_a
        elif comparison == 2:
            if rng.choice((True, False)):
                time_a = None
            else:
                time_b = None
        board = collision_board((mass_a, before_a, after_a, time_a),
                                (mass_b, before_b, after_b, time_b))
        if previous is None or board.cards != previous.cards:
            return board


def collision_board(a, b):
    cards = []
    impulses = []
    forces = []
    for letter, (mass, before, after, seconds) in zip("AB", (a, b)):
        duration = "Unknown" if seconds is None else f"{duration_text(seconds)} s"
        cards.append((f"Case {letter}", f"**Mass:** {mass} kg  \n**Before:** {velocity_text(before)}  \n"
                                       f"**After:** {velocity_text(after)}  \n**Duration:** {duration}"))
        change = abs(mass * (after - before))
        impulses.append(change)
        forces.append(None if seconds is None else change / seconds)

    def compare(values):
        first, second = values
        if first is None or second is None:
            return "Cannot determine"
        if first == second:
            return "Equal"
        return "Case A" if first > second else "Case B"

    def force_text(value):
        if value is None:
            return "unknown"
        return f"{int(value)} N" if value == int(value) else f"≈ {float(value):.4g} N"

    changes = f"Case A: {impulses[0]} kg·m/s. Case B: {impulses[1]} kg·m/s."
    return Board(tuple(cards), (
        Question("Which has the greater momentum change magnitude?", COMPARISONS, compare(impulses),
                 f"Find final minus initial velocity before multiplying by mass. {changes}"),
        Question("Which has the greater net impulse magnitude?", COMPARISONS, compare(impulses),
                 "Net impulse equals momentum change, so their magnitudes have the same ordering."),
        Question("Which has the greater average net force magnitude?", COMPARISONS, compare(forces),
                 "Divide impulse magnitude by duration in seconds. "
                 f"Case A: {force_text(forces[0])}. Case B: {force_text(forces[1])}."),
    ), givens={letter: {"kg": m, "Before (m/s)": vi, "After (m/s)": vf,
                        "Duration (s)": float(t) if t is not None else None}
               for letter, (m, vi, vf, t) in zip("AB", (a, b))},
        targets=("Greater |Δp|", "Greater |impulse|", "Greater |average force|"))
