"""Impulse tables, sticking collisions, and their supporting practice cases."""

import random
from fractions import Fraction
from math import gcd

from utils.momentum_practice import Board, Question, duration_text, velocity_text


def numeric(prompt, answer, feedback):
    if answer != int(answer):
        raise ValueError(f"Expected a whole-number answer for {prompt}")
    return Question(prompt, (), int(answer), feedback)


def impulse_table(mass, before, after, duration, missing):
    change = mass * (after - before)
    force = Fraction(change) / duration
    seconds = duration_text(duration)
    values = {
        "Mass (kg)": mass,
        "Initial velocity (m/s)": before,
        "Final velocity (m/s)": after,
        "Momentum change (kg·m/s)": change,
        "Impulse (N·s)": change,
        "Duration (s)": seconds,
        "Average net force (N)": force,
    }
    explanations = {
        "Final velocity (m/s)": f"Add the signed change in velocity to the initial velocity. {before} + ({change}/{mass}) = {after} m/s.",
        "Momentum change (kg·m/s)": f"Multiply mass by final minus initial velocity. {mass} × ({after} − ({before})) = {change} kg·m/s.",
        "Impulse (N·s)": f"Net impulse equals the signed momentum change, giving {change} N·s.",
        "Duration (s)": f"Divide impulse by average net force. {change} ÷ ({force}) = {seconds} s.",
        "Average net force (N)": f"Divide signed impulse by duration. {change} ÷ {seconds} = {force} N.",
    }
    rows = ["| Quantity | Value |", "| --- | ---: |"]
    rows.extend(f"| {label} | {'?' if label in missing else value} |" for label, value in values.items())
    questions = tuple(
        Question(label, (), float(duration), explanations[label]) if label == "Duration (s)"
        else numeric(label, values[label], explanations[label])
        for label in missing
    )
    return Board((("Impulse table", "\n".join(rows)),), questions)


IMPULSE_TABLE_TARGETS = (
    ("Momentum change (kg·m/s)", "Impulse (N·s)", "Average net force (N)"),
    ("Momentum change (kg·m/s)", "Average net force (N)"),
    ("Final velocity (m/s)", "Impulse (N·s)"),
    ("Duration (s)", "Impulse (N·s)"),
)


def random_impulse_table(previous=None, rng=random):
    while True:
        mass = rng.randint(1, 10)
        before, after = (rng.randint(-10, 10) for _ in range(2))
        impulse = mass * (after - before)
        # Use tenths of a second that give a whole-number average force.
        tenths = rng.choice([n for n in range(1, 11) if (10 * impulse) % n == 0])
        targets = IMPULSE_TABLE_TARGETS if impulse else IMPULSE_TABLE_TARGETS[:-1]
        board = impulse_table(mass, before, after, Fraction(tenths, 10), rng.choice(targets))
        if previous is None or board.cards != previous.cards:
            return board


def sticking_ledger(m_a, v_a, m_b, v_b):
    p_a, p_b = m_a * v_a, m_b * v_b
    total = p_a + p_b
    final = Fraction(total, m_a + m_b)
    rows = [
        "| Object | Before (kg·m/s) | After (kg·m/s) |",
        "| --- | ---: | ---: |",
        "| Cart A | ? | ? |",
        "| Cart B | ? | ? |",
        "| Both carts | ? | ? |",
    ]
    questions = (
        numeric("Cart A before (kg·m/s)", p_a, f"Multiply cart A’s mass by its signed initial velocity. {m_a} × ({v_a}) = {p_a}."),
        numeric("Cart B before (kg·m/s)", p_b, f"Multiply cart B’s mass by its signed initial velocity. {m_b} × ({v_b}) = {p_b}."),
        numeric("Both carts before (kg·m/s)", total, f"Add the signed momenta. {p_a} + ({p_b}) = {total}."),
        numeric("Both carts after (kg·m/s)", total, f"With negligible external horizontal impulse, the total stays {total} kg·m/s."),
        numeric("Shared final velocity (m/s)", final, f"Divide the system momentum by the combined mass. {total} ÷ {m_a + m_b} = {final} m/s."),
        numeric("Cart A after (kg·m/s)", m_a * final, f"Cart A keeps its mass and moves at the shared final velocity. {m_a} × ({final}) = {m_a * final}."),
        numeric("Cart B after (kg·m/s)", m_b * final, f"Cart B keeps its mass and moves at the shared final velocity. {m_b} × ({final}) = {m_b * final}."),
    )
    givens = (f"**Cart A:** {m_a} kg, {velocity_text(v_a)}  \n"
              f"**Cart B:** {m_b} kg, {velocity_text(v_b)}")
    return Board((("Before contact", givens), ("Momentum ledger", "\n".join(rows))), questions)


def random_sticking_ledger(previous=None, rng=random):
    while True:
        m_a, m_b = (rng.randint(1, 10) for _ in range(2))
        # A starts to the left of B. A positive closing speed that is a multiple
        # of this step keeps the shared final velocity a whole number.
        step = (m_a + m_b) // gcd(m_a, m_b)
        closing_speed = rng.choice(range(step, 21, step))
        v_b = rng.randint(-10, 10 - closing_speed)
        board = sticking_ledger(m_a, v_b + closing_speed, m_b, v_b)
        if previous is None or board.cards != previous.cards:
            return board


def system_board(system, scenario, interaction, kind, result, classification, reason):
    return Board((("Situation", f"**System:** {system}  \n{scenario}"),), (
        Question(interaction, ("Internal", "External"), kind, classification),
        Question("Is this system’s momentum component conserved along the stated axis?",
                 ("Yes", "No", "Cannot tell"), result, reason),
    ))


SYSTEM_BOARDS = (
    system_board("Cart A only", "On a level track, cart B pushes cart A to the right during contact. Other horizontal forces are negligible. Consider horizontal momentum over that contact.",
                 "The force from cart B on cart A", "External", "No",
                 "Cart B is outside the chosen system.", "The push supplies a nonzero net external horizontal impulse. Assume other horizontal forces are negligible."),
    system_board("Carts A and B", "The carts collide on a level track. External horizontal forces are negligible during contact. Consider horizontal momentum.",
                 "The forces the carts exert on each other", "Internal", "Yes",
                 "Both carts are inside the system.", "The two carts exchange momentum. With negligible external horizontal impulse, their total horizontal momentum stays the same."),
    system_board("A dropped ball and Earth", "The ball falls before it touches the ground. Neglect air resistance and other external impulses. Consider vertical momentum.",
                 "The gravitational forces between ball and Earth", "Internal", "Yes",
                 "Both the ball and Earth are inside the system.", "Gravity transfers momentum between the ball and Earth. Their combined vertical momentum is conserved over this interval."),
    system_board("Two loaded carts", "The carts collide while a person lightly pulls one cart horizontally. The pull supplies a 2 N·s rightward impulse. Other external horizontal impulses are negligible. Consider horizontal momentum.",
                 "The pull from the person", "External", "No",
                 "The person is outside the chosen system.", "Even a small external impulse changes the total. Here the change is 2 N·s to the right."),
    system_board("Two carts", "The carts collide on a track. The track may exert friction, but its horizontal impulse over the collision is unspecified. Consider horizontal momentum.",
                 "The friction force from the track on either cart", "External", "Cannot tell",
                 "The track is outside the system.", "The contact between carts is internal. To decide whether the total horizontal momentum is conserved, determine the net external horizontal impulse."),
)


def force_area(profile, description):
    impulse = sum(Fraction((f0 + f1) * (t1 - t0), 2)
                  for (t0, f0), (t1, f1) in zip(profile, profile[1:]))
    direction = "Right" if impulse > 0 else "Left" if impulse < 0 else "No change"
    return Board((("Net force versus time", description),), (
        numeric("Signed net impulse (N·s)", impulse,
                f"Add the signed areas between the graph and the time axis. Their sum is {impulse} N·s."),
        Question("Which way does the momentum change point?", ("Right", "Left", "No change"), direction,
                 "Momentum change equals net impulse and therefore has the same sign. Zero impulse gives zero change."),
    ), profile)


FORCE_AREA_BOARDS = (
    force_area(((0, 4), (2, 4)), "Force stays at +4 N from 0 to 2 s."),
    force_area(((0, 0), (1, 8), (2, 0)), "Force rises linearly from 0 N at 0 s to +8 N at 1 s, then falls linearly to 0 N at 2 s."),
    force_area(((0, 4), (1, 4), (1, -2), (3, -2)), "Force is +4 N from 0 to 1 s, then −2 N from 1 to 3 s."),
    force_area(((0, 0), (1, -6), (2, 0), (3, 2), (4, 2)), "Force changes linearly through (0 s, 0 N), (1 s, −6 N), (2 s, 0 N), and (3 s, +2 N), then holds at +2 N until 4 s."),
)
