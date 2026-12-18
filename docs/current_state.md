# Current State

See the [roadmap](project_roadmap.md) for priorities and
[site update process](site_update_process.md) for review criteria.

## Site scope and tracking

Advanced → Dynamics → Centripetal Force offers randomized browser practice for
vertical circles on a string, carts inside vertical loops, conical pendulums,
and flat curves with static friction. Each type has three Solve for targets and
Mixed practice. The activity uses Medium internally for scoring and progress,
with no difficulty control. Prompts use g = 10 m/s² and show an expanded geometry
sketch beside the numerical answer form.

Newton's Second Law navigation (2026-11-12): New Question is back in the main
activity below the answer area so students can skip a question or continue after
an incorrect answer without changing difficulty. It retains difficulty and solve-for
selection, resets answer feedback, and does not award stars or record a skipped
question as an answer check. Regression checks cover skipping before submission
and after incorrect answers on Easy, Medium, and Hard.

Newton's Second Law classroom layout (2026-10-27): Medium/Hard organizing-help
feedback now appears directly under its own input in each given/calculation
column, including correct, incorrect and changed-entry messages. The final Submit
button is primary/red. The primary
Submit option is enabled only on Newton's Second Law;
other standard pages retain their existing controls. Organizer checking remains
independent of final scoring. The force-setup regression checks cover feedback
placement, form isolation, reset, scoring and progression across difficulties.

### Calculator

Drag the Calculator button or panel title, or focus either and use the arrow
keys (Shift for larger moves). Minimize keeps calculations available. The
default and Reset position are below the header at the top right. Position
and open state persist in the tab. Draft, result, angle mode, Ans and ten
history entries survive activity navigation until refresh. Successful
calculations clear the input and invalid expressions remain editable.

The calculator runs in a fragment. Recheck its same-origin HTML bridge when
upgrading Streamlit. Run `python tools/test_calculator.py` and
`node tools/test_calculator_panel.js` for expression, navigation, drag,
keyboard, viewport, remount and storage checks.

### Practice progress

The shared sidebar preference controls automatic advancement after correct
answers. Resetting one activity keeps the earned history.

**My Current Session Progress** opens on today's date. Select another date
when retained checks span midnight. The summary groups attempts, correct
and incorrect answers and stars by unit, activity and problem type. Each
row shows its latest submission in New York time with the UTC offset.
Legacy entries retain known dates and show **Unspecified** for missing
categories. The star total spans all retained dates.

**Copy table** exports one tab-separated row per valid check on the selected
submission date. The on-screen summary stays grouped. The export includes
unit, activity, problem type, difficulty, givens, requested values, student
answer, correct answer, result and session code. Full prompts, diagrams and
solutions stay in Review answers. Structured answers and givens use JSON.
Multipart answer lists follow the order of the requested values. Older
records can have blank fields. For generators without labeled facts, the
export includes recognized measurements in display order where available.

**Started at** records the first server render of a question. **Submitted at**
records the check. Both use New York time with an ISO 8601 offset. **Elapsed
seconds** includes idle time and time spent elsewhere. Retries share the
original start and **Question ID**. Each submission has a stable **Check ID**
for deduplicating overlapping exports. Missing historical times stay blank.
Skipped questions and invalid inputs produce no rows. If clipboard access
is blocked, select and copy the fallback text.
**Review answers** shows one check at a time, including difficulty, submitted
answer, explanation and saved diagrams. The code identifies a browser profile.
Copied progress is unsigned and does not authenticate a student.

This browser profile stores answer history and diagrams in localStorage.
Progress expires **daily at 5 a.m. Eastern** (America/New_York, including
daylight saving time). Midnight changes the selected calendar date. The
5 a.m. cutoff clears all retained dates, regardless of when practice began.
Closed browsers apply expiry on the next visit. Current questions and
preferences stay in the Streamlit session.

- **Clear progress** removes saved answers, diagrams and stars after confirmation.
  The random 16-digit code stays in place.
- **Delete code** replaces the code after confirmation and keeps the history.
  The code lives in a separate non-expiring key. Clearing browser site data can
  remove both keys. Neither transfers across profiles or devices.

A generation marker prevents stale tabs from restoring cleared history. Record
IDs deduplicate merges and Web Locks serialize Chromium writes. Initial
restoration transfers the full history. Routine acknowledgements return IDs
and missing answers, avoiding repeated diagram uploads. A storage warning
means practice can continue in the current session but persistence may fail.
The server has no durable history store. Test summaries, storage and clipboard
with the `test_session_progress`, `test_progress_storage` and
`test_progress_clipboard` suites and the corresponding frontend checks.

### Conceptual Dynamics

The six activities use compact layouts aimed at Chromebook screens. Keep
essential givens, target objects, modes and multi-select instructions visible
and secondary modeling notes in hover help. Comparison choices appear in one
row of four, wrapping on narrow screens. Cards reconcile selections before
drawing the board to avoid running the activity twice per edit. Long prompts
and extra forces can still require scrolling.

| Activity and implementation record | Current interaction |
|---|---|
| [Recognizing Forces](newtons_laws_aspirations.md#c4-pilot-implementation-record) | Select every acting force. Corrected choices stay visible during advancement. |
| [Match the Free-Body Diagram](newtons_laws_aspirations.md#c5-pilot-implementation-record) | Choose one diagram by force identity, direction and relative size. |
| [Free-Body Diagram Builder](newtons_laws_aspirations.md#i2-builder-implementation-record) | Place forces around the diagram and choose Short, Medium or Long. Moving a force preserves its length. |
| [Force and Motion Matching](newtons_laws_aspirations.md#c2-force-and-motion-implementation-record) | Select every compatible motion. Switch between descriptions, dots, position-time, velocity-time and mixed graphs without losing selections. Feedback flags missing or extra choices. |
| [Change of State](newtons_laws_aspirations.md#c3-change-of-state-implementation-record) | Select all single interaction changes yielding the requested motion from the displayed initial push and pull. |
| [Net Force and Acceleration Ranking](newtons_laws_aspirations.md#c10-ranking-implementation-record) | Rank four carts by magnitude or signed value. Shared ranks indicate ties. Related questions reuse the carts while changing the quantity. |

Force and Motion Matching uses nine motion histories across all views.
Graphs use signed position from the starting point and consistent schematic
scales within each type. Mixed shows two of each graph type. The paired view
was retired after teacher review. Classroom evaluation of the graphs and
accessibility checks across the six activities remain open.

### Coverage

The [inventory](organizing_help_inventory.md) combines route metadata,
custom adapters and [review decisions](organizing_help_reviews.json).
Blank cells mean unevaluated. Review each family's difficulty, target and
random branches separately.

### Momentum practice

Momentum and Impulse include numerical questions alongside five conceptual,
table and graph activities. Collisions uses bounded integer masses and signed
velocities. Overtaking, head-on, stationary-target and zero-total-momentum
cases have equal sampling weights. Either object may be listed first. The
elastic task asks for the second final velocity and the perfectly inelastic
task asks for the shared velocity. Zero is a valid answer.

## Organizing help: implemented

Enabled for Accelerated Motion (four omitted-variable types plus Mixed), Constant
Motion's Constant Speed subtype, Momentum, Wave Properties, and Circuit
Fundamentals' Single Resistor subtype, Newton's Second Law on Easy, all four Energy Basics families,
all three Conservation of Energy families, and all three Thermal Energy families. Medium/Hard Forces and the other
current-electricity activities use the grouped given/calculated organizers described below.
Other Constant Motion subtypes have ungraded planning fields, as do Relative
Motion, Distance & Displacement and both graph activities. See the
[Kinematics organizer list](student_worksheets.md#kinematics). Impulse,
Collisions and additional network tasks do not inherit checked setup.

Students enter numbers, `?` for the requested quantity, and case-insensitive `x`
for neither provided nor requested. Each panel has an independent form: Tab moves
between inputs, Enter or Check setup submits all entries, and entries remain after
checking. Results appear beneath the matching fields with text, icons, and color.
Previous results describe the last check while revisions are buffered; feedback is
not issued on every keystroke. New questions reset the workspace. Setup submission
does not score or advance the final-answer task.

Shared quantity definitions and role-specific symbols live in `utils/quantities.py`.
Generators emit validated `extras.setup` through `utils/setup_schema.py`, describing
given, implied, requested, and absent information. Only given/implied fields expose
values. The renderer reads roles dynamically. Migrated equation templates and
explicit solve-for role mappings share those definitions. This is incremental:
other generators, answer labels, and custom layouts are not universally migrated.

Feedback is intentionally limited: correctness checks, a possible wrong-quantity
match against another given, and a neutral fallback. A number match does not prove
a student's reasoning. Ordinary velocity does not receive initial/final hints.
Sign-only discrepancies avoid accidental cross-quantity diagnoses. See
[setup feedback](organizing_help_architecture.md#setup-feedback).

No attempt database, email digest, persistent learner history, or external
reporting is implemented. All organizing-help entries remain session-local.

## Wave Properties: eight forms implemented, organizer enabled

All eight reviewed given/target combinations are implemented, including period in
wave-speed and reciprocal problems. Mixed samples forms equally; four explicit
targets each sample two forms. Shared definitions provide the four-role organizer,
equations, and unit labels. Period givens use at most three decimal places and
answers use those displayed values; unstated reciprocal values remain absent.
The page exposes Easy; difficulty does not change the generator. Harmonics and
decibels remain outside this rollout. See the [coverage matrix and verification
limits](wave_properties_review.md). The teacher confirmed the period problems and
Tab/Enter behavior on 2026-10-12; narrow-screen and assistive-technology review
remain broader verification limits.

## Single Resistor: three targets across all difficulties

[Circuit Fundamentals](current_electricity_ohms_law.md#single-resistor-organizing-help-scope)
uses battery voltage, current and resistance for Single Resistor across Easy,
Medium and Hard. Students read values directly from the schematic. The paired
tasks request both voltages from a shared series current or both currents from
a shared parallel voltage. Both answers must be correct to advance. The
[network tasks](current_electricity_series_parallel.md) include Series
Voltage Drop, where the student must first calculate the shared current.
See the circuit component preview below for the grouped organizers.

## Newton's Second Law: Easy review

Organizing help is enabled under Dynamics > Newton's Second Law > Easy for net
force, mass, acceleration, and Mixed practice. The three columns are Net force
(ΣF, N), Mass (m, kg), and Acceleration (a, m/s²), defined by the shared
`newtons_second_law` profile. Net force is the resultant force; no individual
applied force, friction, weight, or normal-force value is inferred from it.
Easy prompts name net force explicitly. The main equation uses the same shared
symbol definitions. Existing target IDs and the activity's progress ID are stable.

| Branch | Given roles | Requested role | Scope / evidence |
|---|---|---|---|
| Easy acceleration | Net force, mass | Acceleration | All 100 mass/acceleration combinations checked |
| Easy net force | Mass, acceleration | Net force | All 100 combinations checked |
| Easy mass | Net force, acceleration | Mass | All 100 combinations checked |
| Easy Mixed | Same three branches, randomly selected | Actual generated target | All three branches checked; no fixed target assumed |
| Medium/Hard, variant 1 | Applied force, mass, acceleration | Net force, friction coefficient | Separate multi-step organizer |
| Medium/Hard, variant 2 | Applied force, mass, friction coefficient | Net force, acceleration | Separate multi-step organizer |
| Medium/Hard, variant 3 | Mass, acceleration, friction coefficient | Net force, applied force | Separate multi-step organizer |

Easy uses positive integer mass and acceleration from 1 through 10; net force is
their product. Prompts display two decimals, so no hidden rounding affects the
answer. There are no conversions, implied constants, negative/zero acceleration,
axis choices, or multiple objects. Requested fields never contain hidden answers.
The profile has no absent roles in these three branches. Feedback handles missing
entries, requested markers, possible given-value mix-ups, and coincident numbers;
it does not diagnose a physical misconception from a number alone.

`tools/test_force_setup.py` covers all 300 Easy cases against parsed prompt
values, target and Mixed metadata, coincident numbers, export payloads, form
isolation, reset, one-time scoring and advancement. The teacher confirmed
Easy behavior on 2026-10-12. Medium and Hard cover the same friction variants
with different number ranges (20 and 50).

## Newton's Second Law multi-step prototype

Medium and Hard now offer a first-pass organizer for all three friction variants.
Version 2 separates **Given information** and **Possible in-between calculations**,
with side-by-side fields and optional heading/field help instead of instructional
paragraphs. Final answers remain in the existing answer form.
Students copy supplied numbers, then calculate normal force and friction; variants
that supply acceleration also include net force as a calculated value, explicitly
identified as a final answer only in optional help. Short relationship hints support each step through help controls.
Check organized work is independent of final submission and scoring. Question and
difficulty changes clear checks; Easy retains its original three-field organizer.

Prompts state level ground and horizontal applied force along the motion.
The g = 10 m/s² convention is available in organizer help; the prompt does not
repeat it or explain the direction of kinetic friction. This is a teacher-preview prototype,
not the final shared intermediate-information schema. Its separate force-plan
metadata avoids labeling calculated quantities as absent or asking students to
search the prompt for them. Classroom feedback should guide the shared design.

## Energy Basics review

Energy / Types of Energy has organizing help for all four existing families.
Easy requests energy or work; Medium and Hard also support the two existing
inverse targets and Mixed. All other profile roles are explicitly supplied.

| Family | Organizer roles | Medium/Hard targets |
|---|---|---|
| Elastic Potential Energy | Elastic potential energy, spring constant, deformation | Energy, deformation, spring constant |
| Kinetic Energy | Kinetic energy, mass, speed | Energy, speed, mass |
| Gravitational Potential Energy | Gravitational potential energy, mass, gravitational acceleration, height above reference | Energy, height, mass |
| Work | Work, applied force, distance along force | Work, distance, force |

Prompts specify an ideal spring and deformation from its relaxed length, use speed
for kinetic energy, state g = 10 m/s² and zero gravitational energy at ground
level, and describe a constant force moving an object across flat ground for work.
Work currently samples positive force and distance only, using W = Fd; signed
force/displacement cases remain a later content extension. Gravitational acceleration is an explicit fourth organizer field.
Existing positive integer sampling and difficulty ranges remain; all displayed
two-decimal givens are exact. No conversion, absent role, or intermediate-value
planning is involved. Existing target IDs remain stable despite clearer labels.

`tools/test_energy_setup.py` checks all 11,820 finite sampled-value combinations,
28 target/level branches, Mixed coverage, displayed facts and independent physics
calculations, feedback with coincident numbers, separate Enter-enabled forms,
resets, one-time scoring, cancellable progression, and export payloads. Baseline
payload validation (4,200 cases), prompt consistency, and solve-for/export checks
also pass. Teacher layout and keyboard review is pending.

## Circuit component organizer preview

The circuit component organizer enables the two paired Fundamentals activities
and all five Series and Parallel activities at all three difficulties. Givens are
grouped by Whole circuit/R1/R2 where supplied; equivalent-resistance tasks show
only the two resistor groups. Series Voltage Drop adds equivalent resistance and
circuit current; Series Total Current adds equivalent resistance only.
All 1,680 sampled cases and 21 routed branches pass fact, calculation, independent
checking, feedback, and reset tests. See the two current-electricity documents for
scope and pending teacher review. Single Resistor retains its existing organizer;
all eight current-electricity activities are covered. Broader difficulty variety,
additional components, and printed organizers remain separate future work.

## Conservation of Energy organizer review

A Mixed problem type samples all three conversion families equally, then uses
each family's existing direction/target sampling. The activity remains labeled
Mixed; its optional reference shows general conservation and energy definitions.
No Solve for selector is shown for this mode. This differs from Mixed practice
under Solve for, which varies the requested quantity within a chosen family.
The shared selector row now gives Solve for a smaller share (1.6 versus Problem
Type's 3 and Difficulty's 1.2); optional help explains its purpose.

All three families (Gravitational ↔ Kinetic, Elastic ↔ Kinetic, and Gravitational
↔ Elastic) now support organizing help at Easy, Medium, and Hard, with all existing
targets and Mixed. Givens are grouped by shared properties and starting/ending
states. A possible in-between energy calculation has optional relationship help;
the requested final quantity is excluded from these fields. Setup checks remain
independent of final submission and scoring. g = 10 m/s² and the ideal/no-loss
model are explained in optional heading help.

Answers now use displayed two-decimal givens, resolving earlier hidden precision
in spring/motion speeds and spring/gravity masses. Supplied spring/gravity masses
have a minimum of 0.01 kg so the displayed problem cannot have zero mass. Total
vertical change in spring/gravity questions includes compression/expansion;
upward kinetic/gravity questions specify launch from ground level. Horizontal
spring/motion questions state frictionless motion. Target IDs and scenario counts
remain stable; speed and spring-constant wording is clarified.

`tools/test_conservation_setup.py` checks 3,600 sampled cases covering all 60
scenario/difficulty branches, displayed facts, independent conservation equations,
intermediate values, explicit/Mixed target and export payloads, page checks,
stale feedback, reset, and final-submission isolation. Baseline validation and
solve-for/export checks pass. Teacher layout/keyboard review remains pending;
printed organizers are not included.
An additional 360 seeded Mixed cases cover all three families in both directions
at every difficulty, plus Mixed exports, selector reset, and final-answer flow.

## Thermal Energy organizer review

All three conversion families, both directions, and every existing target at
Easy/Medium/Hard have optional organizing help. Easy retains thermal-energy
targets only; Medium/Hard retain existing inverse targets. Shared facts (including
supplied thermal energy) and start/end quantities are grouped separately. Two
side-by-side possible calculations cover starting and ending mechanical energy,
with optional formulas or energy-balance hints. Actual requested quantities stay
out of those fields. Checks do not submit final answers, score, or advance.

The page consistently requests positive Thermal energy rather than calling a
positive energy loss signed work by friction. Optional equations state
E_thermal = E_i − E_f and W_f = −E_thermal. Legacy target IDs remain stable;
visible thermal, speed, and spring-constant labels are clarified. Answers and
intermediates use displayed two-decimal facts. Candidates whose rounded givens
imply zero mass, nonpositive thermal loss, or nonpositive residual are resampled
within the same chosen variant.

Optional heading help gives g = 10 m/s², vertical ramp height, horizontal ideal
springs, and the rest/relaxed endpoint conventions. Ramp-ascent wording now
distinguishes vertical height from distance along a ramp and specifies the stop
where needed. The shared energy renderer supports side-by-side calculations and
page-specific assumptions rather than reusing Conservation's no-loss assumption.

`tools/test_thermal_setup.py` covers 3,480 sampled cases across all 58 reachable
direction/target/level branches, displayed facts, independent energy balance,
intermediates, explicit/Mixed selection, export payloads, independent forms,
stale feedback, reset, and one-time final scoring. Teacher review is pending;
printed organizers remain outside this package. Thermal now also has a Mixed
problem type: equal sampling across three conversion families, followed by each
family's existing direction/target sampling. Easy still asks only for thermal
energy. The general optional equation reference does not identify the conversion;
Solve for is hidden in Mixed mode. Another 360 seeded cases cover all six
directions at every difficulty, with Mixed exports and page checks.

## Friction and Distance organizer review

All three families, six directions, and 90 existing direction/target/level branches
now have optional organizing help. Easy keeps its two requested answers (thermal
energy, then another quantity); Medium/Hard keep their single requested target.
Givens are grouped by shared properties, starting/ending states, and Along the
path. Vertical height and distance along the rough path have separate roles.
Possible in-between calculations include positive thermal energy and starting/
ending mechanical energy, arranged side by side with optional hints. On Easy,
thermal energy also serves as the first final answer; the last requested answer
is excluded from the intermediate fields.

Thermal energy is calculated from displayed friction magnitude × displayed
distance, retaining the product's precision during subsequent calculations.
Force/distance targets instead use the displayed mechanical-energy difference.
Nonpositive rounded facts/residuals and impossible ramp height/path combinations
resample within the same direction/variant. Optional assumptions specify constant
friction magnitude over the stated path, vertical ramp height, horizontal ideal
springs, and smooth horizontal spring sections for ramp cases. Reference equations
distinguish positive thermal energy from negative friction work. Existing target
IDs, branch counts, and scoring/progression behavior remain stable.

`tools/test_friction_setup.py` checks 3,600 displayed-fact cases across all 90
branches, target identities, independent energy balance and Fd calculations,
positive domains and ramp geometry, explicit/Mixed target selection and exports,
isolated checks, stale feedback, resets, and final scoring. Teacher review is
complete for the current scope (teacher accepted 2026-10-13). All four current Energy pages now offer organizing help; cross-family
Mixed is available on Conservation and Thermal. Printed organizers and broader
content/difficulty expansion remain separate work.

## Solve-for and exports

Browser controls and worksheet requests share `utils/solve_for_catalog.json` and
`utils/solve_for.py` for supported existing targets. Coverage is deliberately
partial: see [evaluation](solve_for_evaluation.md), [targets](solve_for_targets.md),
and [deferred decisions](solve_for_evaluation.md#deferred-decisions). Uniform inverse generation is not a prerequisite for
organizing help: the generated payload must identify its actual targets even when
the selection was Mixed or the task has fixed outputs.

Kinematics, Dynamics and Momentum offer [student PDF worksheets](student_worksheets.md)
through `utils/worksheet_ui.py`. Dynamics includes all twelve practice activities,
with dedicated organizers, shorter wording and optional emphasis. Momentum
includes all eight practice activities with dedicated organizers and reading
options. The [activity inventory](organizing_help_inventory.md) distinguishes
checked practice fields, ungraded planning space and worksheet support.
Instructor Word export remains available separately.

## Validation and evidence limits

The [CI workflow](../.github/workflows/correctness-guardrails.yml) lists the
current checks and dependencies. Payload validation checks schema compliance.
Interaction coverage, accessibility and printed layout need separate checks.

For physics/generator changes run both baseline guardrails, plus targeted family,
interaction, solve-for, and export checks appropriate to the changed surface:

```text
python tools/validate_payloads.py
python tools/check_prompt_answer_consistency.py
python tools/build_organizing_inventory.py --check
```

## Established foundations and remaining limits

Earlier work established dict payloads, shared State helpers, stable progress IDs
with history migration, equation rendering, diagram matching, and correctness/export
repairs. Custom pages have separate lifecycles. Consult [page conventions](page_conventions.md) and
[activity flow](page_conventions.md#feedback-and-advancement) before sharing UI features.

Open topics include content-combination review,
quantity/notation migration, grouped object/axis/component layouts, unit/precision
policies, and narrow-screen and assistive-technology review. Realistic number/unit
generation is a later initiative.

## Projectile organizer first pass

Projectiles retains Type 1/2/3 terminology at the teacher's request. All existing
families, difficulties, directions and solve-for targets now offer optional
organizing help. Speed/angle facts sit above horizontal/vertical columns; time
has a separate row. Given cliff height remains a positive distance, while the
launch-to-ground or launch-to-landing vertical displacement uses up-positive signs.
Maximum height and total vertical change are distinct. Hints carry assumptions,
component relationships, signs, and flight versus peak/crossing time distinctions.
The last requested answer is excluded from the possible intermediate calculations.
Check organized work is independent of final submission and scoring.

Answers and intermediate values use printed givens, including rounded angles.
The elevated-landing sampler previously used vyi = 5(2t1+t2), inconsistent with
its two crossing times and h = 5t1t2. It now uses vyi = 5(t1+t2), with a matching
horizontal velocity and landing vertical velocity. Type 2 explicitly returns to
launch height; elevated landings specify descent; setback launches specify level
ground behind the edge. Equation references use ay = -g and signed displacement.
Existing difficulty/target scope and stable IDs are preserved.

`tools/test_projectile_setup.py` checks 1,860 sampled target cases, displayed facts,
kinematic identities, ascending/descending crossing times, exports, separate forms,
feedback commitment, stale feedback, resets and scoring. Shared solve-for and
payload/prompt checks pass. Teacher layout review is pending: vertical size on
small laptops is an explicit concern, and this first pass remains easy to compact.
[Projectile diagrams](projectile_diagrams.md) open independently of organizing help.

Projectile preview iteration: initial and landing vertical velocity now share a
row within the Vertical calculation column. The landing-velocity label uses a
plain f rather than the accidental mathematical script character. Base and More
equations references are distinct again; type-specific derived relations appear
only with More equations. General layout preferences are recorded in
organizing_help_architecture.md. Teacher preview remains pending.

Projectile space refinement: vertical displacement is no longer a separate
organizer input. Supplied cliff height already contains the needed geometric
information; translating its sign does not warrant a second field. Type 2 also
omits a zero-displacement entry. Signed displacement remains part of the solver
and equation reference. Updated 2026-10-13.
