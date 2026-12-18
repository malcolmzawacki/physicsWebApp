"""Momentum practice pages and their shared question flow."""

from functools import partial
from io import BytesIO
from math import isclose

import streamlit as st

from utils.activity_flow import next_question_countdown
from utils.momentum_bookkeeping import (
    FORCE_AREA_LEVELS, SYSTEM_BOARDS, random_force_area, random_impulse_table, random_sticking_ledger,
)
from utils.momentum_practice import random_collision_board, random_momentum_board
from utils.momentum_graph import force_graph_figure
from utils.session_progress import HISTORY_KEY, question_loaded, record_answer
from utils.ui_components import render_header
from utils.ui_state import State


COMPARISON_ROW_CSS = """
<style>
.st-key-momentum_comparison_cards [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 0.5rem;
}
.st-key-momentum_comparison_cards [data-testid="stColumn"] {
    flex: 1 1 0 !important;
    width: 0 !important;
    min-width: 0 !important;
}
</style>
"""


def render_momentum_comparisons():
    render_practice(
        "Momentum Comparisons",
        "Rank the carts by momentum magnitude. Give 1 to the greatest magnitude, 2 to the "
        "next distinct magnitude, and 3 if there is a third. Equal magnitudes share a rank. "
        "Take right as positive.",
        random_momentum_board,
        r"p_x=mv_x",
        r"|p_x|=m|v_x|",
        "Multiply each mass by its speed to compare magnitudes. Use the arrows to compare directions.",
        layout="cart_ranks",
    )


def render_collision_comparisons():
    render_practice(
        "Collision Comparisons",
        "Compare the two carts during their separate collisions. Take right as positive.",
        random_collision_board,
        r"J_x=\Delta p_x=F_{\mathrm{net,avg},x}\Delta t",
        r"|\Delta p_x|=m|v_{f,x}-v_{i,x}|,\qquad |F_{\mathrm{net,avg},x}|=\frac{|J_x|}{\Delta t}",
        "Compare how much each cart’s momentum changes first. To compare average net force, "
        "also consider the time over which that change happens.",
        layout="collision_cases",
    )


def render_impulse_table():
    render_practice(
        "Impulse and Momentum Change Table",
        "Fill in the missing values. Give durations in seconds and take right as positive.",
        random_impulse_table,
        r"J_x=\Delta p_x=F_{\mathrm{net,avg},x}\Delta t",
        r"\Delta p_x=m(v_{f,x}-v_{i,x}),\qquad F_{\mathrm{net,avg},x}=\frac{J_x}{\Delta t}",
        "Begin with whichever side of the impulse equation has enough information. "
        "Use final minus initial velocity and carry the sign through the calculation.",
        layout="table_inputs",
    )


def render_sticking_ledger():
    render_practice(
        "Hit and Stick Momentum Ledger",
        "Cart A starts to the left of cart B. They collide and stick. "
        "External horizontal impulse is negligible. Take right as positive "
        "and enter the missing ledger values below.",
        random_sticking_ledger,
        r"P_{f,x}=P_{i,x}",
        r"m_Av_{A,i,x}+m_Bv_{B,i,x}=(m_A+m_B)v_{f,x}",
        "Find each cart’s initial momentum, then add them. Both carts have the same final velocity. "
        "Divide the total momentum by the combined mass to find it.",
        layout="ledger",
    )


def render_system_boundaries():
    render_practice(
        "Systems and External Impulse",
        "Classify the interaction for the named system. Decide whether its momentum "
        "is conserved along the stated axis over the interval.",
        SYSTEM_BOARDS,
        r"\Delta P_{\mathrm{axis}}=J_{\mathrm{ext,axis}}",
        r"P_{f,\mathrm{axis}}=P_{i,\mathrm{axis}}+J_{\mathrm{ext,axis}}",
        "Check which objects are inside the boundary. Then consider the combined impulse from "
        "outside the system along the stated axis.",
    )


def render_force_area():
    render_practice(
        "Impulse from Force-Time Graphs",
        "Use the net force graph to find the signed impulse and the direction of momentum change. "
        "Right is positive.",
        random_force_area,
        r"J_x=\Delta p_x",
        r"J_x=\int_{t_i}^{t_f}F_{\mathrm{net},x}(t)\,dt",
        "Break the graph into rectangles and triangles as needed. Count area above zero "
        "as positive and area below zero as negative.",
        layout="graph",
        difficulties=FORCE_AREA_LEVELS,
    )


@st.cache_data(show_spinner=False)
def force_graph(profile):
    figure = force_graph_figure(profile)
    output = BytesIO()
    figure.savefig(output, format="png", dpi=120)
    return output.getvalue()


def render_card(card):
    label, facts = card
    container = st.container(border=True)
    container.markdown(f"**{label}**")
    container.markdown(facts)
    return container


def render_practice(title, instructions, boards, equation, expanded_equation, hint, *, layout=None, difficulties=()):
    state = State(title.lower().replace(" ", "_"))
    history = [row for row in st.session_state.get(HISTORY_KEY, []) if row["Activity"] == title]
    stars = sum(row["Result"] == "Correct" for row in history)
    render_header(title, stars)
    from utils.worksheet_ui import MOMENTUM_ACTIVITIES, worksheet_shortcut
    if title in MOMENTUM_ACTIVITIES:
        worksheet_shortcut(title)
    if layout == "graph":
        st.write(instructions)
        graph, inputs = st.columns([3, 2], vertical_alignment="center")
        controls = inputs.container(border=True)
    else:
        controls = st

    difficulty = "Introductory"
    if difficulties:
        saved_level = state.get("difficulty", difficulties[0])
        difficulty = controls.selectbox("Difficulty", difficulties, index=difficulties.index(saved_level),
                                        key=state.key("difficulty_input"))
        boards = partial(boards, difficulty=difficulty)

    def advance():
        state.inc("question_id")
        if callable(boards):
            state.set("board", boards(state.get("board")))
        for name in ("draft", "checks", "last_answers", "used_hint"):
            state.pop(name)

    if difficulties and state.has("board") and difficulty != state.get("difficulty"):
        advance()
    if difficulties:
        state.set("difficulty", difficulty)

    state.ensure("question_id", 0)
    question_id = state.get("question_id")
    if callable(boards) and not state.has("board"):
        if state.has(f"answer_{question_id}_0") or state.has("draft"):
            # A running session may still have answers from the old fixed board.
            advance()
            question_id = state.get("question_id")
        else:
            state.set("board", boards())
    board = state.get("board") if callable(boards) else boards[question_id % len(boards)]
    question_loaded(state, question_id)
    checks = state.get("checks", [])
    draft = state.get("draft", [None] * len(board.questions))
    used_hint = state.get("used_hint", False)
    complete = bool(checks and all(checks[-1]))

    if layout == "graph":
        with graph:
            st.image(force_graph(board.force_profile), width="stretch")
            with st.expander("Graph description"):
                st.write(board.cards[0][1])
    else:
        st.write(instructions)

    comparison_layout = layout in ("cart_ranks", "collision_cases")
    if comparison_layout:
        st.html(COMPARISON_ROW_CSS)
    elif layout != "graph":
        columns = st.columns(len(board.cards)) if len(board.cards) > 1 else [st.container()]
        for column, card in zip(columns, board.cards):
            with column:
                render_card(card)

    if title in MOMENTUM_ACTIVITIES:
        from utils.momentum_board_support import BOARD_SUPPORT
        from utils.planning_workspace import render_planning_workspace
        render_planning_workspace(state, BOARD_SUPPORT[title].organizer_groups(board.givens))
    if used_hint:
        controls.info(hint)
    with controls.form(state.key(f"form_{question_id}")):
        answers = [None] * len(board.questions)

        def render_answer(index):
            question = board.questions[index]
            key = f"answer_{question_id}_{index}"
            state.ensure(key, draft[index])
            if layout == "graph" and question.choices:
                answer = st.segmented_control(question.prompt, question.choices,
                                              key=state.key(key), disabled=complete)
            elif question.choices:
                answer = st.selectbox(question.prompt, question.choices, index=None,
                                      key=state.key(key), disabled=complete)
            else:
                step = 0.1 if isinstance(question.answer, float) else 1
                answer = st.number_input(question.prompt, value=None, step=step,
                                         key=state.key(key), disabled=complete)
            answers[index] = answer

        if comparison_layout:
            with st.container(key="momentum_comparison_cards"):
                columns = st.columns(len(board.cards), gap="small")
                for index, (column, card) in enumerate(zip(columns, board.cards)):
                    with column:
                        container = render_card(card)
                        if layout == "cart_ranks":
                            with container:
                                render_answer(index)
            first_followup = len(board.cards) if layout == "cart_ranks" else 0
            for index in range(first_followup, len(answers)):
                render_answer(index)
        elif layout == "table_inputs":
            for index, column in enumerate(st.columns(len(answers))):
                with column:
                    render_answer(index)
        elif layout == "ledger":
            before, after = st.columns(2)
            with before:
                st.markdown("**Before**")
                for index in (0, 1, 2):
                    render_answer(index)
            with after:
                st.markdown("**After**")
                for index in (5, 6, 3):
                    render_answer(index)
            st.divider()
            render_answer(4)
        else:
            for index in range(len(answers)):
                render_answer(index)
        check_col, hint_col = st.columns(2)
        checked = check_col.form_submit_button("Check answers", type="primary", disabled=complete)
        hinted = hint_col.form_submit_button("Show hint", disabled=complete)

    if hinted:
        state.set("draft", answers)
        state.set("used_hint", True)
        st.rerun()
    if checked:
        state.set("draft", answers)
        if None in answers:
            st.warning("Answer every question before checking.")
        elif state.get("last_answers") != answers:
            state.set("last_answers", answers)
            expected = {q.prompt: q.answer for q in board.questions}
            results = [
                isclose(answer, q.answer, rel_tol=0, abs_tol=1e-9)
                if isinstance(q.answer, float) else answer == q.answer
                for q, answer in zip(board.questions, answers)
            ]
            state.set("checks", [*checks, results])
            facts = "\n\n".join(f"{label}\n{body}" for label, body in board.cards)
            record_answer(
                title, f"{instructions}\n\n{facts}", dict(zip(expected, answers)), expected,
                all(results), state=state, problem_type=title, difficulty=difficulty,
                givens=board.givens, requested=list(board.targets),
                answer_values=[answers, list(expected.values())],
                explanation="\n\n".join(q.feedback for q in board.questions), equations=[equation],
            )
            st.rerun()

    if checks:
        if complete:
            outcome = "First try" if len(checks) == 1 and not used_hint else "Completed with revision or help"
            st.success(f"All answers correct. ⭐ {outcome}.")
            with st.expander("Review the reasoning"):
                for question in board.questions:
                    st.write(f"**{question.prompt}** {question.feedback}")
        else:
            st.warning("Review the last check below, then revise and check again.")
            for question, correct in zip(board.questions, checks[-1]):
                if correct:
                    st.write(f"✓ {question.prompt}")
                else:
                    st.write(f"**{question.prompt}** {question.feedback}")

    with st.expander("Equation reference"):
        st.latex(equation)
        if st.checkbox("More Equations", key=state.key("more_equations")):
            st.latex(expanded_equation)
    with st.expander("Your Performance"):
        st.write(f"{len(history)} checks · {stars} correct")

    st.button("Next question" if complete else "Skip question",
              key=state.key(f"next_{question_id}"), on_click=advance)
    if complete:
        def advance_after_countdown():
            advance()
            st.rerun()

        next_question_countdown(state, question_id, advance_after_countdown, seconds=5)
