# physicsWebApp

Interactive Streamlit workspace for generating and practicing physics (and chemistry) problem sets. The project bundles reusable question generators, a shared UI layer, and export tools so instructors can quickly spin up randomized practice or build printable worksheets.

## Where to look

For planning and classroom use, start with the first three documents below.
The rest are reference material to open when working on a particular feature.

| Question | Document | What it does not establish |
|---|---|---|
| Where is the site heading, and what should we work on next? | [Project roadmap](docs/project_roadmap.md) — educational direction, architectural direction, ordered queue, and future candidates | That a proposed feature is implemented |
| What works today, and what are the known limits? | [Current state](docs/current_state.md) — implemented scope and verification limits | Future priorities or a complete implementation reference |
| How do we update a family consistently? | [Site update process](docs/site_update_process.md) — work stages, review criteria, and documentation ownership | That a family has passed those stages |
| Which supports are available by activity? | [Practice and worksheet supports](docs/organizing_help_inventory.md#activity-supports) and organizing-help reviews | Readiness of every random branch |
| How is the app structured? | [Architecture](docs/architecture.md) — high-level code map; [payload contract](docs/problem_payload.md) and [organizing-help architecture](docs/organizing_help_architecture.md) for specific contracts | A replacement for current-state status or source verification |
| How do student worksheets work? | [Student worksheets](docs/student_worksheets.md) — controls, export setup, and verification | Automatic export support for every practice activity |

Other feature guides and family reviews are supporting references reached from
these documents. Earlier audits are available in Git history.

### Keeping documentation manageable

- Update the existing owner of a topic before creating another document. Product
  direction and future work belong in the roadmap; shipped behavior belongs in
  current state; rollout procedure belongs in the site update process.
- Keep detailed contracts in their feature guide and branch evidence in the
  family's review. Link to those details instead of copying them across summaries.
- Create a new guide only for a distinct, durable topic with no suitable home,
  and link it from the relevant entry point. Routine changes do not need a new
  dated report, strategy document, or parallel backlog.
- When a document is superseded, identify its replacement and retain useful
  evidence. Any later archive/consolidation pass should preserve incoming links.

## Quick Start

1. **Install dependencies**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Launch the Streamlit app**
   ```bash
   streamlit run Home.py
   ```
3. Open the provided localhost URL in your browser and choose any page from the sidebar to begin.

## Development

- Follow the [application flow](docs/architecture.md) and [generator conventions](docs/generator_conventions.md).
  In PowerShell, set `$env:APP_AUTHOR_MODE = "1"` before launch for local diagnostics.
  Leave `APP_AUTHOR_MODE` off in production. For private Word downloads and title editing,
  use [worksheet author access](docs/student_worksheets.md#worksheet-author-access).
- For generator changes run `python tools/validate_payloads.py` and
  `python tools/check_prompt_answer_consistency.py`. Use the
  [CI workflow](.github/workflows/correctness-guardrails.yml) to find interaction,
  frontend and export checks for the affected features.
- **Create a worksheet** is available under Kinematics, Dynamics and Momentum.
  [Student PDFs](docs/student_worksheets.md) require LibreOffice.
  For [instructor Word exports](docs/problem_payload.md#word-export), edit the
  preset and title in `xtrct_docs/doc_face.py`, then run `python -m xtrct_docs.doc_face`.
- [Browser progress](docs/current_state.md#site-scope-and-tracking) resets daily
  at 5 a.m. Eastern. Clearing progress keeps the code. Deleting the code
  replaces it and keeps the saved work.

## Contributing Notes

Solve-for controls and worksheet target requests share an explicit catalog. See
the [page-by-page evaluation and export examples](docs/solve_for_evaluation.md),
[available targets](docs/solve_for_targets.md), and
[deferred decisions](docs/solve_for_evaluation.md#deferred-decisions).

1. Extend or create generators in `utils/generators/` and follow the dict payload contract.
2. Update the existing documentation owner for changed behavior or contracts; use the documentation rules above before adding a file.
3. Keep README steps up to date when setup or testing expectations change.
