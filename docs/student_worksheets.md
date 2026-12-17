# Student worksheets

Open **Create a worksheet** under Kinematics, Dynamics or Momentum. A practice
shortcut starts a fresh recipe for that activity. Navigating directly restores
the unit's session recipe. Each worksheet supports up to 30 questions across
up to 30 nonempty sections. Practice state and scoring are independent.

Use **Generate worksheet** after changing content. Adjust spacing, answer
boxes, optional diagrams, organizing help or the answer key with **Update
layout** to keep the same questions. Stale downloads stay hidden. The preview
shows actual page counts and renders the selected page from the downloadable
PDF with `pypdfium2`. The optional key starts on the next page. Students
download PDFs. Author mode also offers the original editable Word document.

## Momentum worksheets

- Momentum, Impulse and Collisions reuse the practice levels and supported
  solve-for targets. Momentum and Collisions use Easy. Change in Momentum
  multiple choice includes compact monochrome before/after diagrams.
- Momentum Comparisons and Collision Comparisons use the conceptual cases.
- Impulse and Momentum Change Table and Hit and Stick Momentum Ledger have
  writable cells.
- Impulse from Force-Time Graphs always includes the graph and offers all
  three practice difficulty levels.

## Deployment and verification

Streamlit Community Cloud installs LibreOffice Writer and fonts through
`packages.txt`. Install those packages on other Linux hosts. On Windows,
standard installations are detected automatically. For a custom installation,
set `LIBREOFFICE_PATH` to the full path of `soffice.com` or add its program
directory to PATH. Without LibreOffice, only author-mode Word export works.

Each conversion uses a temporary directory and isolated LibreOffice profile.
One conversion runs per server process, with a 30-second queue wait and
60-second conversion timeout. A timeout stops the Linux process group or
Windows process tree. Retry uses the same DOCX. Downloads stay in session
memory. Author mode displays generation, wait, conversion and preview timings.

Run `python tools/test_student_worksheets.py` for content, routed controls,
layout updates, retry and cleanup. Real PDF conversion requires LibreOffice.
Check long prompts, spacing, diagrams, answer keys and page breaks visually.
Verify Chromebook printer access separately.

## Kinematics

Constant Motion, Accelerated Motion, Distance & Displacement and
[Projectiles](projectile_diagrams.md) are available alongside graph activities.
[Relative Motion](relative_motion.md) requires Advanced. Relative Motion and
Distance & Displacement include all givens in text and omit practice diagrams.

### Motion graph interpretation

Choose position-time or velocity-time. Students circle direction and motion
state beside each monochrome plot. All six shapes cycle without replacement
before repeats, including across equivalent sections. The generator uses
Hard internally for practice scoring and normalizes legacy worksheet requests.
Layout updates redraw stored graph specifications.

### Matching motion graphs

Choose position-time first or velocity-time first. Each Standard question has
a reference and three shuffled choices in a two-by-two grid. Velocity scales
match the derivatives of the position curves. The primary shapes cycle through
all six before repeating. A single letter identifies the match. See the
[browser interaction](motion_matching_ui.md) for the practice layouts.

## Forces unit

Open **Dynamics > Create a worksheet**, or use a Forces activity shortcut.
High School offers Newton's Second Law. Advanced also offers Center of Mass,
Tension, Atwood Machines, and Inclined Planes, matching practice navigation.
Atwood and Inclines retain their Medium-only setting. Solve-for choices reuse
practice's registry. The shared 30-question total cap applies.

`render_unit_worksheet(unit)` shares generation, download and preview behavior.
`UNIT_ACTIVITIES` restricts visible choices; separate session prefixes preserve
each unit's recipe and PDF. No cross-unit selector is exposed.

Numerical Forces questions include all givens in text. Tension and Atwood
support optional insets as described below.

## Answer-key precision

The shared exporter displays numeric answers to at most three decimal places,
removing trailing zeros. Nonzero magnitudes below 0.01 use scientific notation
with three decimal places to avoid losing relative accuracy. Text answers are
unchanged, and stored numeric answers retain full precision for grading.

## Optional Tension insets

**Include compact diagrams** adds a monochrome sketch beside the prompt,
showing wire numbers and given angles while withholding solved tensions.

Tension prompts omit the repeated gravity and horizontal-angle reminders.
This applies to newly generated worksheets, with or without insets.

Tension worksheet prompts use `worksheet_question`, authored alongside the
practice prompt from the same sampled scenario. This avoids repeated random
object names and story text without changing the givens, answers, or practice
narrative.

Tension insets use a fixed 2 by 1.05 inch canvas. Scale the wire geometry
to the available height and keep label sizes fixed. Avoid tight image cropping.

## Atwood insets

**Include compact diagrams** now applies to both Tension and Atwood Machines.
Atwood uses the same fixed print canvas and layout-only update behavior.
The generator supplies `worksheet_diagram_data` separately from practice
`diagram_data`: only values explicitly present in the chosen prompt may be
numeric in the worksheet diagram. Undisclosed masses and friction coefficients
use symbols. Frictionless prompts can omit a non-target mass; the selected
authored template determines which masses are disclosed. Do not substitute the
full practice diagram data, since that would reveal additional givens/answers.
The inset shows a horizontal table, pulley, string and hanging mass. All three
current half-Atwood problem types are supported.

## Compact section controls (2026-10-13)

Each section uses two three-column rows: Activity / Problem type / Difficulty,
then Solve for / Question count / Writing space. A short options row contains
answer boxes, optional diagrams where supported, and Remove section. Required
motion graphs remain included. A worksheet outline above the sections shows
activities, types, counts and the total against the shared 30-question cap.
Answer key remains document-wide.

Layout settings are stored separately from question requests and paired with
sections only at render time. Changing any section's spacing, diagrams or answer
boxes uses Update layout with the existing questions. Section IDs preserve each
remaining section's controls when another is removed. `render_document` retains
its legacy document-wide defaults for direct callers and accepts an optional
`section_layouts` sequence; the exporter uses section `answer_boxes` overrides.

**Show labeled boxes for final answers** defaults off. It adds multipart
answer rows without changing writing space or diagram choices.

## Printable organizing help

Each section offers **Include organizing help**, off by default. This is a
layout-only option; it reuses generated questions. Quantity organizers read the
same setup profiles used in browser practice. Projectile/energy and force plans
reuse their field and intermediate-step labels. Only blank fields are printed:
no givens, role statuses, solved values, or feedback are filled in. Activities
without dedicated metadata use a general Known information / Find /
Relationship-plan grid, identified in the checkbox help text.

Paper grids use three compact columns, nine-point labels and single-line blanks.
Student final-answer rows shrink from 0.5 to 0.32 inches with paragraph spacing
removed. These remain independent options from the answer key and writing space.
The instructor exporter keeps its legacy default table spacing.

## Conceptual Dynamics activities (2026-10-27)

The Forces builder now includes Recognizing Forces, Match the Free-Body Diagram,
Free-Body Diagram Builder, Force and Motion Matching, Change of State, and Net
Force and Acceleration Ranking at High School level. Each practice page has a
worksheet shortcut. Context selectors are preserved as worksheet problem types;
Motion Matching also exposes its written, dot, position-time, velocity-time and
mixed graph formats. Ranking exposes quantity, signed/magnitude mode, mass
pattern and tie setting in its problem types. These activities use Standard
internally with no difficulty selector or numerical solve-for targets.

`xtrct_docs/dynamics_activity_adapter.py` reuses the original cases, option
factories and answer predicates. Selected cases/options are stored with each
question; repeated exports/layout changes do not resample. Case pools are drawn
without replacement before cycling. Ranking boards use the original guaranteed
tie/mass generator. Practice state and progress are not read or modified.

Paper adaptations: force recognition has lettered check-all choices (none is
allowed), diagram matching has four labeled panels, diagram construction has a
blank point workspace and a descriptive example in the key, motion matching
retains all compatible answers, changes have a before diagram and four written
changes, ranking has four panels with numerical givens and a ranking with ties.
Required diagrams survive the optional-sketch setting. Print panels use white
backgrounds/grayscale; single-reference artwork is smaller than choice boards.
The organizer, writing-space and answer-key options still apply. Final-answer
boxes remain for multipart numeric answers; conceptual prompts use their own
selection/drawing/ranking response format. Dense graph boards can use a full page.

Validation: `tools/test_dynamics_worksheets.py` covers every available problem-type
setting, exact-set/ranking answer semantics, diagram export, case variety, layout
persistence, and builder/shortcut integration. The shared worksheet suite retains
numerical Forces coverage. Actual PDF samples are visually checked separately.

Recognizing Forces prints its seven options in two columns (A–D and E–G).
Free-body diagram matching uses one compact four-across row, with labels drawn
at print size rather than shrinking the browser artwork.

## Print density (2026-11-12)

Generated documents use half-inch margins on every side, single line spacing,
and no inherited body-paragraph gaps. Each question retains a six-point separator
and stays together on one page. Required trailing paragraphs after nested tables
are reduced to one point without reducing answer boxes or drawing workspaces.

Writing space now defaults to **None**. Each section independently offers None,
Small (quarter inch), Medium (half inch), or Large (one inch). Existing Compact,
Standard, and Extra writing space settings retain their numeric meanings.
Changing these options reuses the sampled questions and answers.

Single reference diagrams in conceptual Dynamics appear beside their prompts;
drawing workspaces remain below. Free-body matching uses a shorter, wider print
canvas with larger force labels and separated parallel arrows/labels. Nested
layout and answer-table widths use the available page/cell width.

Check pagination with identical sampled cases when comparing layout changes.

Recognizing Forces leaves a blank line before and after its choices.
Ranking panels share an arrow scale and print in one row. Change of State
and Free-Body Diagram Builder omit their redundant image captions; the question prompt provides the
instructions. Stored diagrams with the former captions also render without them.
