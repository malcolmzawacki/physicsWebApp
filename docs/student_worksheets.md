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

## Reading options

See [activity supports](organizing_help_inventory.md#activity-supports) for each
activity's practice support, worksheet organizer, wording, emphasis and shared directions.

Open **Worksheet settings** in the sidebar. Both choices start off and apply
to all units in the current session. **Use simpler wording** selects a shorter
version where an activity provides one. Other questions keep their original
wording. **Bold key information** highlights measurements, physics terms
and activity-specific clues, plus supplied values in worksheet tables.
Comparison rows keep their bold labels and regular-weight values.
It does not change the diagrams or the answer key. Select **Apply settings**,
then **Update layout** on an existing worksheet to keep the same questions.

## Worksheet conventions

When adapting an activity for paper, start with two different examples from
the same topic and difficulty. Compare what a student needs to read and
what they need to write, circle or draw.

1. **Write shared directions once.** Put the common task, sign convention,
   constants, units and response rules in `section_instructions` under the
   heading. For example, explain how to rank ties once, then give each cart's
   mass and velocity in its question. Keep any changing assumptions, targets
   or exceptions beside the affected data. Check mixed solve-for sections
   before moving a target into the directions. Keep directions separate from
   the editable heading so renaming a section preserves them.
2. **Keep the question self-contained on paper.** Reuse the activity's sampled
   case, correct answers, units and option order. Replace browser actions
   with a concrete paper response. Include essential diagrams even when
   optional sketches are off. Remove references to buttons and feedback.
3. **Separate prompts and options.** For multipart choices use
   `worksheet_parts`, an ordered list of `prompt` and `choices` pairs.
   Prompts are bold. Choices start on their own indented line. Use
   `stacked=True` for lettered or long choices and an empty list for a
   write-in blank. Keep the same order in the key. These visual cues apply
   even when optional emphasis is off.
4. **Simplify without solving.** Write `simple_question` or a part's
   `simple_prompt` from the same sampled facts. Preserve signs, units, object
   identities, constraints and the requested quantity. Never reveal an
   intermediate result or infer missing data from the answer. Use the
   original wording when no equivalent short form is available.
5. **Choose organizing help deliberately.** A dedicated plan or setup profile
   supplies activity-specific labels. The general grid offers blanks for
   known information, the target and a plan. Both remain available. Check
   `organizer_kind` against the normalized question metadata and verify
   that no solution values appear in either grid. When help is enabled,
   the builder reports customized and general counts by section.
6. **Check the actual exports.** Generate several questions per section,
   including a long case and a mixed worksheet. Check the first and last
   questions on each PDF page, heading placement, grayscale diagrams,
   response space, wrapping and the answer key. Repeat with reading options,
   organizers and spacing overrides. Changing layout must preserve the
   cases, choices and answers. Keep practice and scoring independent.

### Choosing what to bold

Use permanent bold for structural labels such as **Cart A**. Use the reading
option for clues a student may want help locating. Keep the sentence readable
with emphasis turned off.

- Add widely useful phrases to [PHYSICS_TERMS](../xtrct_docs/worksheet_emphasis.py).
  The renderer matches whole words in ordinary text, ignoring case and
  preferring longer phrases. “What was its **initial velocity**?” works
  independently of the wording around the quantity. Measurements include
  their sign and unit. In “Mass = **5 kg**” the value gets the emphasis.
- For a particular problem, supply `emphasis_terms` as a list of literal
  strings. For example, `problem["emphasis_terms"] = ["catches up to"]`
  marks the phrase wherever it occurs in the selected wording. For a
  unitless given, use the displayed precision, as in `[f"{mu:.2f}"]`.
  These hints stay outside the visible question. Do not pass answers,
  character names or every interpolated string by default.
- Set `problem["auto_emphasis"] = False` to use only explicit hints and
  permanent formatting in the stem. Momentum and Collision Comparisons
  use this to preserve the visual difference between labels and data.
  Shared directions and multipart prompts are formatted separately.

## Worksheet author access

Set `WORKSHEET_AUTHOR_PASSWORD` to a long, unique password as a top-level
string in Streamlit Secrets or locally in `.streamlit/secrets.toml`. The
environment variable of the same name takes precedence. Restart the app
after setup. Keep the password out of Git and URLs. Leave `APP_AUTHOR_MODE`
off on shared sites because it enables developer tools for every visitor.

Bookmark the app with `?author=1` appended to its address. This shows a
sidebar password form. Select **Unlock author mode** to enable Word downloads
and optional worksheet and section titles for this session. Blank titles
use the usual defaults. After renaming, select **Update layout** to keep
the questions and refresh both exports. Select **Turn off author mode**
before sharing your screen or computer. Access expires after one hour.

**Document writing space** sets the default blank space below each question.
Use the section spacing control to override it, including choosing **None**.
Sections using the document setting follow later changes to the default.
Use **Update layout** to compare the same questions at different spacings.

## Momentum worksheets

All eight activities have dedicated organizing help. Momentum keeps the checked
mass, velocity and momentum fields during practice. The other seven offer
ungraded notes that clear with a new question. Board activities share their
planning fields between practice and print through `utils/momentum_board_support.py`.
Choose fields from visible givens. Leave the calculations blank and keep answer
choices and their order unchanged across reading modes.

- Momentum, Impulse and Collisions reuse the practice levels and supported
  solve-for targets. Momentum and Collisions use Easy. Change in Momentum
  multiple choice includes compact monochrome before/after diagrams.
- Momentum Comparisons and Collision Comparisons keep cart and case labels
  distinct from the measurements. Use optional emphasis for shared directions
  such as the ranking and sign rules.
- Impulse and Momentum Change Table and Hit and Stick Momentum Ledger have
  writable cells. Simplify the directions and keep the original table headings,
  signed values and missing entries. Organizing help adds work space for
  intermediate calculations.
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
memory. Site-wide developer mode displays generation, wait, conversion and preview timings.

Run `python tools/test_student_worksheets.py` for content, routed controls,
layout updates, retry and cleanup. Real PDF conversion requires LibreOffice.
Check long prompts, spacing, diagrams, answer keys and page breaks visually.
Verify Chromebook printer access separately.

## Kinematics

Constant Motion, Accelerated Motion, Distance & Displacement and
[Projectiles](projectile_diagrams.md) are available alongside graph activities.
[Relative Motion](relative_motion.md) requires Advanced. Relative Motion and
Distance & Displacement include all givens in text and omit practice diagrams.

All seven Kinematics activities offer a dedicated organizer. The five activities
below share blank planning fields with practice. In practice these fields are
optional, ungraded notes that clear when the question changes. Existing checked
workspaces for Constant Speed, Accelerated Motion and Projectiles remain available.

| Activity | Planning fields | Simplified worksheet text |
|---|---|---|
| Distance & Displacement | Distance by direction and signed components for two axes | One movement per line |
| Constant Motion trips | Distance or displacement, speed or velocity, time for each leg and totals | Numbered legs |
| Relative Motion | Velocities by reference frame, other givens and target | Signed values and named frames |
| Types of Motion Graphs | Sign and changes in slope or speed | Shorter section directions |
| Matching Motion Graphs | Direction, slope and speed changes across graphs | Shorter section directions |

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
High School offers Newton's Second Law and the six conceptual activities
described below. Advanced adds Center of Mass, Tension, Atwood Machines,
Inclined Planes and Centripetal Force, matching practice navigation.
Atwood, Inclines and Centripetal Force use Medium only. Solve-for choices reuse
practice's registry. The shared 30-question total cap applies.

`render_unit_worksheet(unit)` shares generation, download and preview behavior.
`UNIT_ACTIVITIES` restricts visible choices; separate session prefixes preserve
each unit's recipe and PDF. No cross-unit selector is exposed.

Numerical Forces questions include all givens in text. Tension and Atwood
support optional insets as described below. Centripetal Force always includes
the geometry sketch beside the prompt for each of its four topics.

All twelve activities have dedicated organizers. Newton's Second Law retains
its checked practice fields and steps. The other activities offer ungraded
planning notes that clear on a new question. Printed plans leave room for
students to work without showing the answers. Shorter wording may apply to
directions alone when the original scenario is already concise. Check the
[activity inventory](organizing_help_inventory.md) for coverage by topic.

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
same setup profiles used in browser practice. Place the quantity grid directly
below **Organizing help**. Keep instructions for online checking, including
the `?` and `x` entry conventions, out of printed worksheets.
Projectile/energy and force plans
reuse their field and intermediate-step labels. Only blank fields are printed:
no givens, role statuses, solved values, or feedback are filled in. Activities
without dedicated metadata use a general Known information / Find /
Relationship-plan grid, identified in the checkbox help text.

Paper grids use up to three columns with shaded nine-point labels and a
separate blank row at least 0.29 inches high. All outer edges and internal
dividers are explicit so the grid stays visible in a borderless question block.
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

## Print density

Use Arial with a 17-point title, 12-point section headings, 11-point
questions and 9.5-point directions. Leave one empty paragraph between the title
and the Name and Date fields for taller handwriting. Keep it with the fields
when paginating. Name and Date use tab leaders on a single
line ending 6.45 inches from the left text margin. Keep the form fields
independent of the title length and check both rules in the exported PDF.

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
