# Solve-for evaluation and implementation

The table tracks routed activities, including custom layouts and shared
builders. Target controls expose existing identifiable unknowns.

**Implemented** means browser controls and `DocumentGenerator.question()` use the
same declared target catalog. **Implemented partly** means only the clear subtypes
were changed. Fixed-task pages keep their current controls. Deferred decisions are
[listed below](#deferred-decisions).

The shared interface is `utils/solve_for.py`. The explicit, checked-in
`utils/solve_for_catalog.json` lists labels, stable target IDs, supported levels,
and the exact existing method/arguments for every target. Listing choices never
builds a random case. Relative Motion uses named subject/reference pairs instead
of public numeric link indices. See [the readable target list](solve_for_targets.md).

## Page-by-page findings

| Activity | Status | Current code and scope | Route source |
|---|---|---|---|
| Net Force and Acceleration Ranking | Fixed ranking task | Rank four cases by net force or acceleration, magnitude or signed horizontal value, with equal/varied masses and ties. Rank selectors grade ordering and ties rather than numerical unknowns. | [render_force_ranking](../utils/force_ranking_ui.py) |
| Change of State | Fixed conceptual task | Select all one-interaction force changes that produce a requested change in motion; same cart/mass, numeric force labels and horizontal acceleration. No numerical solve-for target. | [render_force_change](../utils/force_change_ui.py) |
| Force and Motion Matching | Fixed conceptual task | Select every compatible constant-acceleration motion from a fixed qualitative force diagram; initial velocity is not prescribed. Exact-set checking; no numerical solve-for target. | [render_force_motion_match](../utils/force_motion_match_ui.py) |
| Free-Body Diagram Builder | Fixed conceptual task | Construct forces, cardinal directions, and qualitative arrow lengths for ten original cases. Multiple equivalent diagrams are accepted; no numerical inverse target. | [render_force_diagram_builder](../utils/force_diagram_builder_ui.py) |
| Recognizing Forces | Fixed conceptual task | Select all force types acting on a named object. Context filters select original scenarios; no numerical unknown or inverse target applies. | [render_recognizing_forces](../utils/recognizing_forces_ui.py) |
| Match the Free-Body Diagram | Fixed conceptual task | Select one diagram by force identity, direction, and relative size on each axis. Ten original cases; context selection is not a numerical solve-for target. | [render_force_diagram_match](../utils/force_diagram_match_ui.py) |
| Create a worksheet | Shared builder | Kinematics, Dynamics and Momentum use the same available targets as practice. | [render_unit_worksheet](../utils/worksheet_ui.py) |
| Algebra | Deferred | A randomly named symbol is isolated step by step. Choosing a symbol would mostly rename the exercise; inverse target semantics and worksheet representation need a decision. | [algebra.main](../app_pages/1_0.1.1_Math_Skills.py) |
| Scientific Notation | Fixed task | Evaluate the generated expression in scientific notation. Operation choices are not unknown-quantity choices; inverse operands would be new questions. | [sci_notate.main](../app_pages/1_0.1.1_Math_Skills.py) |
| Arithmetic | Fixed task | Sum, difference, product or quotient is already selected by Problem Type. Missing-operand questions are not implemented. | [arithmetic.main](../app_pages/1_0.1.1_Math_Skills.py) |
| Vector Practice | Fixed task | Components, resultant, or sum already selected by Problem Type; paired magnitude/direction answers stay together. Inverting individual inputs would require new prompts and diagrams. | [vectors.vector_practice](../app_pages/1_1.1.0_Vectors_and_Displacement.py) |
| Relative Motion | Implemented | Explicit result and each identifiable velocity link, named by subject and reference frame. Scenario/result restrictions remain level-specific; shared current in Combined is excluded because it cancels. | [relative_motion](../app_pages/1_1.1.4_Relative_Motion.py) |
| Distance & Displacement | Fixed task | Existing questions ask for distance, displacement and direction together. Selecting a subset or recovering a journey leg would create new variants. | [dist_disp.distance_displacement](../app_pages/1_1.1.0_Vectors_and_Displacement.py) |
| Constant Motion | Implemented partly | Constant Speed: distance, speed, time. Average speed/velocity and combined journeys retain their existing fixed answer sets. | [constant_motion](../app_pages/1_1.1.1_Motion.py) |
| Accelerated Motion | Implemented partly | All existing targets in the four omitted-variable equation types. Mixed retains its existing equation selection; a cross-equation target filter needs a policy. | [accelerated_motion](../app_pages/1_1.1.1_Motion.py) |
| Types of Motion Graphs | Fixed task | Existing answers are direction and motion state together. Choosing graph family is a content option, not solve-for. | [motion_graph_types](../app_pages/1_1.1.1_Motion.py) |
| Matching Motion Graphs | Fixed task | Choose the matching graph; the existing position-first/velocity-first control already selects direction. No numerical inverse target is defined. | [motion_graph_matching](../app_pages/1_1.1.1_Motion.py) |
| Projectiles | Implemented | Type 1 and Type 2 existing single/multipart targets; Type 3 explicit off-cliff/onto-cliff target pairs. Type 2 Easy remains its fixed range-and-height pair. | [projectiles](../app_pages/1_1.1.1_Motion.py) |
| Rotational Kinematics | Implemented partly | All existing targets for the four omitted-variable equation types, retaining level-specific unit conversions. Mixed stays unchanged. | [rotational_kinematics](../app_pages/1_1.1.2_Rotational_Motion.py) |
| Torque | Fixed task | Perpendicular/angled/net problems currently solve torque only; comparison/ranking have fixed qualitative answers. Force, lever arm and angle inverses need new prompts and masked diagrams. | [torque_activity](../app_pages/1_1.1.3_Torque.py) |
| Newton's Second Law | Implemented | Easy: acceleration, net force, mass. Medium/Hard: existing pairs of net force with coefficient, acceleration, or applied force. | [newtons_2nd](../app_pages/1_2.1_Forces.py) |
| Center of Mass | Fixed task | Compute center coordinates from supplied masses/positions. Recovering a mass or position is not an existing prompt branch. | [center_of_mass](../app_pages/1_2.1_Forces.py) |
| Tension | Fixed task | Solve both wire tensions from geometry/load. Inverting mass or angle would require new feasibility rules and diagrams. | [tension](../app_pages/1_2.1_Forces.py) |
| Atwood Machines | Implemented | Existing static/frictionless single targets and all ten kinetic target pairs. Calls preserve existing prompt/given variants and diagram context. | [atwood](../app_pages/1_2.1_Forces.py) |
| Inclined Planes | Implemented | Maximum static angle/minimum static coefficient, frictionless angle/acceleration, kinetic acceleration/coefficient. No extra inverse angle branch introduced. | [inclines](../app_pages/1_2.1_Forces.py) |
| Centripetal Force | Implemented | Three explicit targets and Mixed practice for each of four circular-motion types. One browser-practice bank. | [centripetal_force](../app_pages/1_2.1_Forces.py) |
| Momentum Comparisons | Fixed ranking task | Rank carts by momentum magnitude and compare directions. | [render_momentum_comparisons](../utils/momentum_practice_ui.py) |
| Collision Comparisons | Fixed comparison task | Compare momentum change, impulse, and average force across two collisions. | [render_collision_comparisons](../utils/momentum_practice_ui.py) |
| Impulse and Momentum Change Table | Fixed task | Complete missing table entries across rows. | [render_impulse_table](../utils/momentum_practice_ui.py) |
| Hit and Stick Momentum Ledger | Fixed task | Complete the ledger for two carts that stick together. | [render_sticking_ledger](../utils/momentum_practice_ui.py) |
| Impulse from Force-Time Graphs | Fixed task | Find signed impulse and direction from a force-time graph. | [render_force_area](../utils/momentum_practice_ui.py) |
| Momentum | Implemented | Momentum, mass, velocity; existing leaf method exposed through shared request. | [momentum](../app_pages/1_4.1_Momentum_and_Impulse.py) |
| Impulse | Implemented partly | Every existing numeric Impulse and Change in Momentum target at its supported level. Multiple-choice activity retains its fixed answer task. | [impulse](../app_pages/1_4.1_Momentum_and_Impulse.py) |
| Collisions | Fixed task | Current elastic problem asks for the second final velocity; inelastic asks for combined final velocity. Other inverses require explicit givens/solvability choices. | [collisions](../app_pages/1_4.1_Momentum_and_Impulse.py) |
| Types of Energy | Implemented | Existing energy/work, distance/height/compression/speed, mass/force/spring-strength branches. Easy retains its forward-only restriction. | [energy_basics_page](../app_pages/1_6.1_Energy.py) |
| Conservation of Energy | Implemented | Existing velocity/height/mass/compression/spring-strength targets. Alternative existing scenarios with the same target remain mixed within that target. | [energy_conserv_page](../app_pages/1_6.1_Energy.py) |
| Thermal Energy | Implemented | Existing loss and inverse quantity branches, with conversion direction named in the choice. Easy still asks for thermal loss. | [thermal_energy_page](../app_pages/1_6.1_Energy.py) |
| Friction and Distance | Implemented | Existing target pairs on Easy and single targets on higher levels; conversion direction is explicit. No split of required multipart answers. | [friction_distance_page](../app_pages/1_6.1_Energy.py) |
| Charging by Friction | Deferred | Evaluated all modes: Explorer changes materials; Comparison predicts charge signs; Ranking orders materials from clues. Selecting which inference to ask needs a pedagogical choice. | [charging_by_friction_page](../app_pages/1_3.1_Static_Electricity.py) |
| Charging by Conduction | Fixed task | Final charge signs, mechanism, and level-dependent amounts form the existing task. No inverse initial-charge branches exist. | [charging_by_conduction_page](../app_pages/1_3.2_Static_Electricity_Conduction.py) |
| Charging by Induction | Deferred | Signs/mechanism/amounts depend on the classroom charge-chunk model and event sequence. Inverse starting states may be nonunique; do not expose invented inverses. | [charging_by_induction_page](../app_pages/1_3.3_Static_Electricity_Induction.py) |
| Circuit Fundamentals | Implemented partly | Single Resistor: voltage, current, resistance; same masked schematic for browser/export. Series Current and Voltage and Parallel Current and Voltage are fixed paired tasks: two component answers using a given shared current/voltage. Full Series Voltage Drop is on Series and Parallel Circuits. | [current_electricity_circuits_page](../app_pages/1_3.4_Current_Electricity_Circuits.py) |
| Series and Parallel Circuits | Fixed task | Problem Type already selects equivalent resistance, total current, or branch current. Inverse component/source values are not implemented. | [current_electricity_series_parallel_page](../app_pages/1_3.5_Current_Electricity_Series_Parallel.py) |
| Wave Properties | Implemented | Wave speed, wavelength, frequency, and period across eight forms; [coverage and precision policy](wave_properties_review.md). | [wave_properties](../app_pages/1_7.1_Waves.py) |
| Harmonics | Implemented | Existing fundamental wavelength/frequency/length, higher-level harmonic sets and paired inverse answers for strings/open/closed columns. Required answer sets are retained. | [Harmonics](../app_pages/1_7.1_Waves.py) |
| deciBel Scale | Deferred | Reachable questions solve sound level. A distance-ratio else branch is unreachable and has unclear/incorrect answer semantics; it is not exposed. | [deciBel_practice](../app_pages/1_7.1_Waves.py) |
| Compound Names Practice | Fixed task | Formula-to-name only; compound-family selection differs from target selection. Name-to-formula needs a formula-aware grading contract. | [practice_quiz_page](../app_pages/1_Chem-_Compound_Names.py) |
| Compound Formula Explorer | Not a question generator | Interactive construction from selected elements/charges. Already configurable, with no hidden random unknown to expose. | [create_exploration_page](../app_pages/1_Chem-_Compound_Names.py) |
| Stoichiometry Practice | Implemented partly | Medium: product moles from reactant mass or product mass from reactant moles. Easy/Hard keep fixed output modes. Specific species and inverse reactant targets remain deferred. | [stoichiometry_practice_page](../app_pages/1_Chem-_Stoichiometry.py) |
| Stoichiometry Explorer | Not a question generator | Manual balancing/conversion/limiting-reagent tools already take user inputs. No common random-question target API to expose. | [stoichiometry_explorer_page](../app_pages/1_Chem-_Stoichiometry.py) |
| Roulette | Not a question generator | Simulation inputs and statistics; no physics solve-for task. | [roulette](../app_pages/1_0.0_Test_Page.py) |
| Reverse Engineering | Not a question generator | Planner already targets a probability/profit constraint. Turning planner outputs into worksheet unknowns is separate design work. | [planner_tab](../app_pages/1_0.0_Test_Page.py) |

## Website lifecycle and compatibility

Targets refresh after changing type or difficulty. An unavailable selection resets
to Mixed practice; a single available target needs no dropdown. Target changes
produce a fresh question and clear its submission state. New Question and automatic
advancement preserve the selected target. Existing progress IDs and difficulty-based
star awards remain unchanged; target-level performance analytics are not added.

Mixed practice retains the old generator sampling behavior. Existing direct leaf
calls and old worksheet presets remain supported. Internal numeric `variant` inputs
are adapter details; callers should use validated target IDs through the shared API.
Unsupported type/level/target combinations fail before question generation.

## Worksheet usage

Run from the repository root. This uses the real exporter, not a separate renderer:

```python
from utils.generators.kinematics.relative_motion_generator import RelativeMotionGenerator
from xtrct_docs.payload_adapter import DocumentGenerator
from xtrct_docs.document_creator import create_doc

doc_generator = DocumentGenerator(RelativeMotionGenerator())
for option in doc_generator.targets("Nested reference frames", "Hard"):
    print(option["id"], option["label"])

# An explicit target, independent of the random numbers in the generated case.
recipe = doc_generator.section(
    "Walkway velocity practice", "Nested reference frames", "Hard",
    solve_for="selected-question.moving-walkway-velocity-relative-to-boat",
    count=8,
)
create_doc("Relative motion", recipe, 2,
           output_path="relative_motion_targets.docx", open_document=False)
```

Alternatively use `Org.solve_for_practice(generator, problem_type, difficulty,
solve_for, count)` as `question_generator` in `xtrct_docs/doc_face.py`. Each version
calls the factory again, producing fresh questions. Diagrams retain problem type,
difficulty, and masked unknowns. Existing presets are not silently retargeted.

For circuit worksheets, pass `OhmsLawTargets()` from `utils.solve_for_custom`.
For stoichiometry, pass `StoichiometryTargets(generate_stoichiometry_problem,
reaction_type)` using the existing page's factory; it converts the legacy tuple
into the shared document payload. A supported target does not imply every custom
activity has been converted into a worksheet generator.

## Verification

`python tools/test_solve_for.py` sweeps every declared generator target at every
supported difficulty over five seeds, validates payloads, compares direct and
export requests, serializes target worksheets, verifies withheld Relative Motion
and Ohm's-law givens, and exercises selector state. The inventory coverage test
requires a row for every routed activity. The Relative Motion interaction suite
now visits each declared target, not just the three old broad categories.

Automated serialization is not a visual certification of Word pagination. Existing
human layout review remains useful, particularly for longer target labels.

## Deferred decisions

| Area | Why it is not a straightforward target exposure | Decision needed |
|---|---|---|
| Algebra | The generator chooses symbol names and then builds an equation around the target. Choosing a letter mostly changes notation; it does not select a different physical unknown. The UI grades a sequence of transformations. | Whether control should select equation structure, variable role, or just notation; how a worksheet represents the task. |
| Accelerated/rotational Mixed | An individual equation has explicit targets, but Mixed chooses among equations and has additional difficulty handling. | Whether choosing a target filters equations, chooses them uniformly, or preserves existing weights. Specific equation types are implemented now. |
| Charging by Friction | Explorer, sign comparison, and material ranking are distinct tasks, not reversible numeric formulas. | Which inference or answer subset should be selectable, if any. |
| Charging by Induction | Signs, mechanisms, and amounts depend on the event sequence and the declared charge-chunk classroom model. Multiple initial states can yield the same final state. | Define physically/model-identifiable inverses and their givens before exposing them. |
| deciBel Scale | Current random selection only reaches sound-level questions. An unreachable distance branch returns an exponent-like value rather than a clearly specified distance factor. | Specify and validate a distance-ratio problem, its logarithmic conventions, units, and wording. Do not expose this dead branch as working functionality. |
| Stoichiometry species selection | Medium conversion direction is explicit and implemented. Reactant/product identities depend on a generated reaction; not every species pair can be treated as interchangeable. | Decide whether reaction generation precedes species selection, which reaction families are valid, and which inverse/limiting-reagent targets are intended. |
| Compound naming inversion | Existing quiz expects a name for a formula. Formula construction exists in the explorer, but formula-answer grading is not the quiz's string-name grading contract. | Define accepted formula notation, equivalent forms, and charge/subscript handling before a name-to-formula quiz. |

### Fixed answer sets that should not acquire invented inverses

- Scientific notation and arithmetic evaluate expressions. Operation controls and
  missing-operand tasks are different designs.
- Vector, distance/displacement, average/combined motion, center-of-mass, tension,
  and collision activities have explicit current outputs but no alternate inverse
  prompt branches to expose. Splitting multipart answers also changes the task.
- Torque computes torque or compares/ranks it. Force/radius/angle inverses require
  new solvability constraints and diagrams that hide those values.
- Graph analysis and matching have fixed qualitative answers. Graph-family and
  distractor controls belong to content/complexity settings.
- Conduction asks for final signs/mechanism/amounts; inverse initial charges are not
  already implemented.
- Series/parallel circuit targets are already represented by problem types. New
  unknown component/source values require additional prompt/diagram variants.
- Impulse multiple choice retains its current task. Changing which quantity the
  student chooses requires new distractors, not just a target label.

### Explorers and labs

Compound Formula Explorer, Stoichiometry Explorer, Roulette, and Reverse Engineering
already have domain-specific inputs and outputs. Converting these tools into random
worksheet questions is separate work; no solve-for mechanism was imposed on them.

Difficulty definitions, star calibration, target-level progress analytics, and
cross-equation selection policies are deliberately outside this implementation.
