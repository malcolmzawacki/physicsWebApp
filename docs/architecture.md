# Application architecture

## Routing and state

`Home.py` selects the course, unit and activity. Lazy handlers in `app_pages/`
keep expensive imports out of startup. Standard pages instantiate
`utils.ui.Interface` with a unique prefix, title, generator and difficulty list.
Declare problem types explicitly or expose them through `get_problem_types()`.
Use `unified_smart_layout` for the standard flow.

Custom activities can own their layout and grading. Use `utils.ui_state.State`
with a unique prefix to isolate question IDs, selections, feedback and counters
across reruns. Follow the [page conventions](page_conventions.md) for controls,
equations, scoring and automatic advancement. [Browser progress](current_state.md#site-scope-and-tracking)
has a separate lifecycle from the active question and preferences.

## Standard question flow

1. `Interface.generate_question_once` calls `choose_problem_dict` and normalizes
   the result with `utils.problem_payload.payload_from_dict`. See the
   [generator conventions](generator_conventions.md) and [payload contract](problem_payload.md).
2. The interface stores the question, answers, units and metadata under the page
   prefix and increments the question ID. Streamlit reruns to display the new case.
3. `utils/ui_components.py` supplies shared inputs, headers, equations, hints,
   performance tables and author diagnostics. Payloads can supply diagram data,
   button options and [setup metadata](organizing_help_architecture.md).
4. The interface checks submissions, records performance and awards stars.
   Custom pages must keep scoring separate from redisplaying saved results.

## Exports

`xtrct_docs/` builds [Word documents](problem_payload.md#word-export) from
generator outputs. The [student worksheet builder](student_worksheets.md) in
`utils/worksheet_ui.py` uses its own session state and converts documents to PDF.
Browser and export requests share the [solve-for catalog](solve_for_evaluation.md).
