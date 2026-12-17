## Problem Payload Schema

Every generator should return a dictionary payload with this structure. The UI normalizes it through `utils.problem_payload.payload_from_dict` which validates required fields.

Keys:

- `question` (str) — required. Render-ready prompt (Markdown/LaTeX allowed).
- `answers` (list[Any]) — required. One or more canonical answers (order aligned to units).
- `units` (list[str]) — required. Unit labels for each answer (use empty string if unitless).
- `problem_type` (str) — optional. Helpful for analytics; UI may override.
- `difficulty` (str) — optional. Helpful for analytics; UI may override.
- `diagram_data` (Any) — optional. Raw data for a diagram/figure helper.
- `button_options` (dict[int, list[str]]) — optional. Multiple-choice options indexed by answer part.
- `hints` (list[str]) — optional. Ordered hints to show in the UI.
- `extras` (dict[str, Any]) — optional. Freeform bag for future features.
- `extras.setup` — optional validated organizing-help schema; see [contract and migration gates](organizing_help_architecture.md). Unsupported activities omit it.

Required invariants:

- `len(answers) == len(units)`
- `question` is non-empty
- Numerical answers should match UI comparison/tolerance rules

Normalization rules:

- Unknown top-level keys are placed under `extras` by the normalizer.
- Missing required keys cause a validation error.
- Normalization copies `extras` rather than mutating the caller's dictionary. Numeric answers must be real and finite.
- Interface stores the normalized payload. Extension fields may be top-level or inside `extras`; canonical fields listed above remain top-level.
- `unique_choices` is an explicit ranking constraint; dropdown inputs alone do not require unique answers.
- `diagram_renderer` may supply a callable that converts raw `diagram_data` into a figure for both UI and export.

## Word export

Use `utils.problem_adapters.with_diagram_renderer` for raw generator diagrams
and `circuit_payload` or `matching_payload` for custom cases. For unattended
exports, pass `output_path` and `open_document=False` to
`xtrct_docs.document_creator.create_doc`. Set `include_graphs=False` to omit diagrams.

Questions and section instructions support Markdown blocks. Answers support
inline formatting. Supported LaTeX becomes editable Word math. Unsupported TeX
raises an error. Use diagram payloads for images. The exporter does not fetch
image URLs or interpret raw HTML.

Generate a fixture with
`python tools/test_progress_and_formatting.py --sample review_samples/worksheet_formatting.docx`.
In Word, check equation editing, nested lists, table widths and page breaks in
print preview. Check diagram placement and answer keys on a multi-version export.
