# Organizing help: architecture and rollout readiness

For the exhaustive routed activity/problem-type checklist and explicit review
blanks, use the [organizing-help inventory](organizing_help_inventory.md).
For enabled activities, see [current state](current_state.md#organizing-help-implemented).
Use the [rollout process](site_update_process.md) and [roadmap](project_roadmap.md)
for review criteria and priorities.

## Implemented contract

Classroom layout principle (2026-10-22): aim to show the essential question,
givens and answer controls together in one frame on roughly 2:1 Chromebook
screens. Put secondary instructions, conventions and modeling explanations in
hover help beside the scenario title. Keep target objects, necessary values,
comparison modes and "check all that apply" visible. This is a practical design
goal, not a reason to shrink important text or omit information.

`utils/quantities.py` separates physical definitions (name, unit, dimension) from
profile-local roles (quantity reference, display name, LaTeX symbol, phase).
Distance and displacement, and speed and velocity, have distinct identities even
when dimensions match. Roles can share a physical definition without sharing a
symbol. Add object/component/axis context explicitly when those profiles migrate;
do not encode physical identity by guessing from a letter or a unit.

`extras.setup` is optional JSON-safe metadata with version 1, a registered profile,
a field for every role, and actual `target_roles` in profile order. Field statuses
are given, implied, requested, or absent. Only given/implied fields contain values;
implied fields also require a wording cue. Requested/absent fields cannot carry
hidden numeric answers. Values use the profile's declared units for this pilot.
Future variable-unit generation needs per-field unit IDs and a conversion policy
before being enabled; this version does not implement conversions.

The normal payload validator checks the contract. `make_setup` builds it from the
same values and target used to write the prompt. `expected_entries` translates
statuses to the student-facing ? and x markers. The compatibility `setup_expected`
map remains on accelerated-motion payloads, derived from the new source.

Constant Speed uses checked setup fields. The other Constant Motion branches,
Distance & Displacement, Relative Motion and both motion graph activities use
[`planning_workspace.py`](../utils/planning_workspace.py) for ungraded notes.
Question-specific keys clear notes on advancement. Each activity supplies
caption and field-label groups to practice and to the worksheet's
`worksheet_organizer`. Only labels go into print. See the
[Kinematics coverage table](student_worksheets.md#kinematics).

Migrated solve-for catalog entries declare `quantity_roles`.
The dispatcher checks that explicit selections agree with the generated target.
Mixed practice uses the family's declared sampling policy; generated setup reports the
actual target even when the request was mixed. Existing target IDs stay unchanged.

Equations use explicit ${role} templates resolved through the same profile symbols.
All Accelerated Motion equation displays and the Constant Speed equation displays
are migrated. These remain authored formulas, not an algebra engine. Other formula
strings and legacy answer labels remain migration work. No runtime LaTeX parsing.

Feedback rules accept role definitions instead of assuming vi/vf always mean
linear velocity. Quantity/role-aware rules can be added independently of rendering.
No persistence, email, event collection, or automatic live grading is introduced.

## Readiness by page / activity family

Use these design considerations when extending coverage to new branches.

| Page/activity | Design considerations |
|---|---|
| Accelerated Motion | Migrated; keep schema, prompt, equation, and target checks in regression coverage. |
| Constant Motion | Constant Speed checks setup. Average and combined trips have leg and total fields for planning. |
| Vectors and Displacement | Separate magnitudes, signed components, directions, and path legs; review which tasks need component tables rather than scalar fields. |
| Relative Motion | Define observer/reference-frame and object roles; distinguish signed component and magnitude conventions. |
| Projectiles | Add axis and event roles; identify shared time and implied components; document sign convention and gravity assumptions. |
| Rotational Motion | Add angular definitions/units and separate profiles; do not reuse linear identities for a/vi/vf. |
| Torque | Define force, lever arm, angle, and sign conventions; qualitative ranking needs its own assistance design. |
| Forces | Newton's Second Law uses checked fields and steps. The other eleven activities offer blank plans tailored to the bodies, axes, interactions or diagrams in the question. Keep those notes separate from grading. |
| Momentum and Impulse | Momentum retains checked fields. The other seven activities use ungraded plans for object and phase, signed changes, contact time or graph area. The worksheet uses the same blank fields. |
| Energy | Separate energy type and state, work, power, thermal loss, distance, and height; avoid assuming every internally computed intermediate is given. |
| Waves | Review harmonics and sound-level quantities separately from Wave Properties. |
| Static Electricity | Numeric Coulomb/field cases need charge and object roles; friction, conduction, and induction sequence/sign activities need a different organizing interaction. |
| Circuits | Distinguish source, component, branch and total quantities. Group fields by circuit topology. |
| Stoichiometry | Add species, amount kind, reaction role, and conversion basis; constants and molar masses need explicit availability rules. Custom page flow needs an adapter to the shared renderer. |
| Compound Names | Formula/name/charge reasoning requires a distinct scaffold, not numeric givens. |
| Math Skills | Arithmetic and rearrangement need expression/step assistance; do not force physical-quantity roles onto them. |
| Graph analysis and matching | Coordinate, slope, area, and representation-specific assistance need separate design. |
| Test Page / explorers | No automatic opt-in; assistance should follow each interactive activity's objective. |

## Migration gate for each family

1. Define quantities and local roles with units, symbols, and context.
2. Emit actual prompt information for every supported difficulty/target branch,
   including implied facts and multiple targets. Use absent for excluded roles.
3. Link applicable solve-for entries and equation templates explicitly.
4. Test prompt/metadata agreement, mixed generation, zeros, signs, coincident
   values, requested/hidden separation, and unsupported branches.
5. Review the layout with realistic field counts and narrow screens, then opt in
   the page. Keep unsupported branches free of organizing-help UI.

Worksheet builders remain a separate export decision rather than automatically
inheriting the practice page's organizing-help review status.


## Momentum rollout findings (2026-10-03)

The Momentum practice activity now uses the shared organizer for momentum, mass,
and velocity. All three solve-for branches provide two givens and one requested
quantity. The current generator uses positive values and exposes only Easy on its
page; this rollout does not generalize it to signed vectors or collisions.
The existing Ns unit is retained (equivalent to kg m/s); conversion support remains
out of scope. Ordinary velocity has no initial/final phase, so the shared feedback
correctly omits the start/end reminder. No new layout or feedback rule was needed.
All displayed equations use shared profile symbols. The regression test checks
prompt/given agreement, no feedback before Check setup, all targets, value mix-ups,
question resets, and independent final-answer grading.

For branch coverage, see the [Wave Properties review](wave_properties_review.md) and
[Single Resistor guide](current_electricity_ohms_law.md#single-resistor-organizing-help-scope).

## Layout and equation-reference preferences

Group directional information by axis in consistent rows or columns. Within an
axis, group quantities of the same type together where space allows: initial and
final vertical velocity can share a row. Equation references should similarly
group alternative ways of solving for the same quantity, as Accelerated Motion
does for distance, time, and velocity. Keep given facts separate from supporting
calculations even when the same quantity type appears in both sections. Optional
hints carry extra explanation; compactness should preserve readable labels.

Projectile base references contain the general relations. Type-specific derived
relations (including Type 2 zero net vertical displacement, total flight time,
and maximum height) belong only in More equations, rather than both reference
modes. Type 1/2/3 names remain teaching categories. Updated 2026-10-13.

Avoid duplicate organizer inputs for equivalent geometric information: projectile
cliff height and signed launch-to-landing displacement do not need separate
entries. Do not add a field solely to reinforce a sign convention when optional
help can carry that reminder. Type 2 needs no separate zero-displacement input.

## Setup feedback

Organizing help uses its own Streamlit form with Enter submission enabled and
entries retained after checking. Tab moves between inputs; Enter submits only
the setup form. Edits are buffered in the browser until submission, so existing
feedback is labeled as the last check and remains visible while revising. New
questions reset the workspace. The final-answer form remains independent.

Hidden computed answers are never candidates for matching a given.

`utils/setup_feedback.py` owns pure checking and ordered feedback rules. Each
result has a status, stable code, and student-facing message. Correct and blank
entries are handled first; then the first supported rule wins; otherwise the
`unclassified` fallback gives a neutral next step. `utils/setup_workspace.py`
only renders these results below their corresponding inputs and suppresses stale
feedback after edits. Setup checks do not count as final-answer attempts.

The first rule, `matches_other_given`, matches signed numbers against other
numeric givens. It prompts students to revisit units and wording without claiming
to know their reasoning or naming a unique source when multiple givens share a
number. Velocity fields also mention start/end wording. Sign-only discrepancies
are deliberately left to the fallback to avoid an accidental cross-match.

To extend: add a pure rule with a stable code, specify its precedence, and cover
positive matches plus counterexamples in `tools/test_setup_workspace.py`. Keep
quantity metadata with the generator and display definitions in the shared
quantity catalog. No AI service, persistence, email, or event collection
is involved. The codes are local result categories, not telemetry.
