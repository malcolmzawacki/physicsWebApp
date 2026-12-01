"""Shared movable calculator; calculations rerun only this fragment."""

from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from utils.calculator import calculate

PREFIX = "physics_calculator_"
PANEL_SCRIPT = Path(__file__).with_name("calculator_panel.js").read_text(encoding="utf-8")


def _save_mode():
    st.session_state[PREFIX + "saved_mode"] = st.session_state[PREFIX + "mode"]


def _edit(token):
    key = PREFIX + "expression"
    current = st.session_state.get(key, "")
    if token == "clear":
        st.session_state[key] = ""
        st.session_state.pop(PREFIX + "error", None)
    elif token == "backspace":
        st.session_state[key] = current[:-1]
    else:
        st.session_state[key] = (current + token)[:250]
    st.session_state[PREFIX + "draft"] = st.session_state[key]


def _evaluate():
    st.session_state[PREFIX + "draft"] = st.session_state.get(PREFIX + "expression", "")
    expression = st.session_state.get(PREFIX + "expression", "").strip()
    if not expression:
        return
    try:
        result = calculate(expression, st.session_state.get(PREFIX + "mode", "Degrees") == "Degrees",
                           st.session_state.get(PREFIX + "answer", 0))
    except ValueError as exc:
        st.session_state[PREFIX + "error"] = str(exc)
        return
    st.session_state.pop(PREFIX + "error", None)
    st.session_state[PREFIX + "answer"] = result
    history = st.session_state.setdefault(PREFIX + "history", [])
    history.insert(0, (expression, format(result, ".12g"), st.session_state.get(PREFIX + "mode", "Degrees")))
    del history[10:]
    st.session_state[PREFIX + "expression"] = ""
    st.session_state[PREFIX + "draft"] = ""


@st.fragment
def render_calculator():
    # Navigation may stop a run before these widgets mount. Keep a separate copy
    # because Streamlit cleans up widget-owned keys when that happens.
    st.session_state.setdefault(PREFIX + "expression", st.session_state.get(PREFIX + "draft", ""))
    st.session_state.setdefault(PREFIX + "mode", st.session_state.get(PREFIX + "saved_mode", "Degrees"))
    st.markdown("""<style>
    .st-key-physics_calculator_anchor {
        position: fixed; top: 4.5rem; right: 1.5rem;
        width: 350px; max-width: calc(100vw - 16px); z-index: 999;
    }
    /* Navigation streams a fresh container before its controller can restore
       browser state. Never paint the uninitialized panel (or its old position). */
    .st-key-physics_calculator_anchor:not([data-calculator-ready="true"]) {
        visibility: hidden; pointer-events: none;
    }
    .st-key-physics_calculator_body {
        background: var(--calculator-background, var(--background-color, white));
        color: var(--calculator-text, inherit);
        padding: .75rem; border: 2px solid color-mix(in srgb, currentColor 65%, transparent);
        border-radius: .75rem; box-shadow: 0 4px 24px #0003;
        max-height: calc(100dvh - 80px); overflow-y: auto; overflow-x: hidden;
    }
    .st-key-physics_calculator_anchor[data-calculator-open="false"] {width: 160px;}
    .st-key-physics_calculator_anchor[data-calculator-open="false"] .st-key-physics_calculator_body,
    .st-key-physics_calculator_anchor[data-calculator-open="true"] .calculator-launcher,
    .st-key-physics_calculator_controller {display: none;}
    .st-key-physics_calculator_anchor[data-calculator-open="false"] [data-testid="stLayoutWrapper"]:has(.st-key-physics_calculator_body),
    .st-key-physics_calculator_anchor[data-calculator-open="true"] [data-testid="stElementContainer"]:has(.calculator-launcher) {display: none;}
    .calculator-toolbar {display: flex; align-items: center; gap: .25rem; margin-bottom: .35rem;}
    .calculator-toolbar button, .calculator-launcher {
        font: inherit; color: inherit; background: transparent;
        border: 1px solid #8886; border-radius: .4rem; cursor: pointer;
        min-height: 32px; padding: .2rem .5rem;
    }
    .calculator-toolbar .calculator-drag {
        flex: 1; border: 0; text-align: left; font-weight: 600;
        cursor: grab; touch-action: none; user-select: none;
    }
    .calculator-drag:active {cursor: grabbing;}
    .calculator-toolbar button:focus-visible, .calculator-launcher:focus-visible {outline: 2px solid #4595ed;}
    .calculator-launcher {
        width: 100%; border-radius: 2rem; box-shadow: 0 3px 14px #0003;
        border: 2px solid color-mix(in srgb, currentColor 65%, transparent);
        font-weight: 600;
        cursor: grab; touch-action: none; user-select: none;
        background: var(--calculator-background, var(--background-color, white));
    }
    .calculator-launcher:active {cursor: grabbing;}
    .st-key-physics_calculator_body,
    .st-key-physics_calculator_body [data-testid="stVerticalBlock"] {gap: .25rem;}
    .st-key-physics_calculator_body button {min-height: 1.9rem; padding: .1rem .35rem;}
    .st-key-physics_calculator_body [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: .4rem;}
    .st-key-physics_calculator_body [data-testid="stColumn"] {min-width: 0 !important;}
    .st-key-physics_calculator_body h3 {font-size: 1.15rem; padding: 0 0 .3rem;}
    .st-key-physics_calculator_body [data-testid="stCaptionContainer"] p {font-size: .75rem;}
    .st-key-physics_calculator_result {
        background: color-mix(in srgb, currentColor 6%, transparent);
    }
    .st-key-physics_calculator_result [data-testid="stMetricValue"] {
        font-size: 1.65rem; font-weight: 650; line-height: 1.25;
        font-variant-numeric: tabular-nums; overflow-wrap: anywhere;
    }
    @media (max-width: 600px) {
        .st-key-physics_calculator_anchor {right: .75rem;}
    }
    </style>""", unsafe_allow_html=True)
    with st.container(key="physics_calculator_anchor"):
        st.markdown('<button type="button" class="calculator-launcher" aria-label="Open calculator" title="Drag to move; click to open. Arrow keys move; Shift moves faster.">▦ Calculator</button>', unsafe_allow_html=True)
        with st.container(key="physics_calculator_body", border=False):
            st.markdown('''<div class="calculator-toolbar">
                <button type="button" class="calculator-drag" aria-label="Move calculator"
                    title="Drag to move. Arrow keys move; Shift moves faster.">⠿ Calculator</button>
                <button type="button" class="calculator-reset" aria-label="Reset calculator position" title="Reset position">↺</button>
                <button type="button" class="calculator-minimize" aria-label="Minimize calculator" title="Minimize">−</button>
                </div>''', unsafe_allow_html=True)
            st.radio("Angle mode", ["Degrees", "Radians"], horizontal=True,
                     key=PREFIX + "mode", label_visibility="collapsed", on_change=_save_mode)
            st.text_input("Expression", key=PREFIX + "expression", max_chars=250,
                          placeholder="e.g. 12 * sin(30)", on_change=_evaluate)
            if PREFIX + "error" in st.session_state:
                st.error(st.session_state[PREFIX + "error"])
            elif PREFIX + "answer" in st.session_state:
                result = format(st.session_state[PREFIX + "answer"], ".12g")
                with st.container(border=True, key="physics_calculator_result"):
                    st.metric("Result", result)
            else:
                st.caption("Type an expression or use the keypad.")
            rows = [
                [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("√", "sqrt(" )],
                [("7", "7"), ("8", "8"), ("9", "9"), ("÷", "/")],
                [("4", "4"), ("5", "5"), ("6", "6"), ("×", "*")],
                [("1", "1"), ("2", "2"), ("3", "3"), ("−", "-")],
                [("0", "0"), (".", "."), ("^", "^"), ("＋", "+")],
                [("(", "("), (")", ")"), ("π", "pi"), ("Ans", "ans")],
            ]
            for index, row in enumerate(rows):
                for column, (label, token) in zip(st.columns(4), row):
                    column.button(label, key=f"{PREFIX}key_{index}_{label}",
                                  on_click=_edit, args=(token,), width="stretch")
            clear, back, equals = st.columns([1, 1, 2])
            clear.button("Clear", key=PREFIX + "clear", on_click=_edit, args=("clear",), width="stretch")
            back.button("⌫", help="Delete last character", key=PREFIX + "back", on_click=_edit,
                        args=("backspace",), width="stretch")
            equals.button("=", key=PREFIX + "equals", on_click=_evaluate, type="primary", width="stretch")
            st.caption("Enter to calculate · Ans recalls the last result")
            with st.expander("Functions & history"):
                st.caption("Use * to multiply. Scientific notation: 3e8. Functions: sqrt, sin, cos, tan, asin, acos, atan, log (base 10), ln, abs. Constants: pi, e.")
                for expression, result, mode in st.session_state.get(PREFIX + "history", []):
                    st.text(f"{expression} = {result} ({mode})")
                if not st.session_state.get(PREFIX + "history"):
                    st.caption("Your last 10 calculations will appear here.")
    with st.container(key="physics_calculator_controller"):
        components.html(f"<script>{PANEL_SCRIPT}</script>", height=0)
