# Momentum and collisions activity aspirations

_Catalog review: 2026-11-19. Phases 1 and 2 are available locally for review._

## Purpose and recommended starting point

Build a momentum unit that offers conceptual decisions, diagrams, comparisons,
numerical practice, and experiments. Students should be able to practice the
physics without algebra being their only entry point, then reconnect those
decisions to complete problems.

Follow the approach in [Newton's Laws aspirations](newtons_laws_aspirations.md):
catalog The Physics Classroom's learning goals, propose original activities,
identify reusable foundations, and release bounded activities in useful stages.
Use original prompts, diagrams, explanations, and code.

The first pilots are **M-C1 Momentum comparisons**, **M-C2 Impulse choices**,
and **M-C3 Collision comparisons**. Together they establish
direction, proportional reasoning, momentum change, and average force before a
larger collision explorer is needed. The phases below are future candidates and
do not reorder the active [project roadmap](project_roadmap.md).

## Catalog scope and evidence

The retrieved [Momentum and Collisions Concept Builder catalog](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions)
lists **eight Concept Builders**. The [Interactive catalog](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions)
lists **eight Interactives**. Every entry has a place below, including deferred
two-dimensional and rotational extensions. IDs use the M prefix to distinguish
them from the forces catalog.

Catalog descriptions establish membership and broad learning goals. Some activity
URLs returned access errors, and live simulations were not operated. Controls,
checking rules, effort, and release phases below describe our proposed equivalents;
they do not claim feature parity. Recheck the relevant activity before implementing
it, especially Collision Mania's individual scenarios.

The initial implementation scope is one-dimensional momentum, impulse, collisions,
and explosions. Two-dimensional collisions and rotation remain later extensions.
Minds On Physics, Calculator Pad, video, and review banks are outside this catalog.
Two additional skills below fill instructional gaps without being presented as
additional TPC catalog entries.

## Existing foundations and gaps

The [momentum activity page](../app_pages/1_4.1_Momentum_and_Impulse.py) already
exposes three numerical practice paths:

- [MomentumGenerator](../utils/generators/momentum_generators/momentum.py)
  calculates momentum, mass, or velocity from positive one-object values. It has
  organizing-help metadata and [page-flow checks](../tools/test_momentum_setup.py).
  Signed momentum and comparative ranking would extend this scope.
- [ImpulseGenerator](../utils/generators/momentum_generators/impulse_generator.py)
  provides impulse and momentum-change problems across three difficulty levels,
  including diagram-based multiple choice and force-time options. Inspect these
  branches for reusable cases before creating a parallel question family.
- [CollisionGenerator](../utils/generators/momentum_generators/collision_generator.py)
  supplies numerical problems labeled elastic and inelastic. It is a question
  generator, rather than a general collision simulator. A new explorer needs a
  reviewed model that explicitly enforces the selected collision assumptions.

The forces pilots supply patterns for ranking with ties, selecting answer sets,
targeted feedback, and deliberate submission. Reuse their interaction behavior
where it fits; momentum arrows and before/after bookkeeping need their own
definitions. See [current state](current_state.md),
[page conventions](page_conventions.md), and
[organizing-help inventory](organizing_help_inventory.md).

Initial records can remain session-local. Durable mastery tracking, assignments,
and cross-visit personalization are separate work.

## Concept Builder equivalents

The source titles and short skill descriptions identify the reference targets.
All student experiences and variations are proposals. **Small** means mostly
bounded content and standard controls; **Medium** adds substantial diagrams,
checking, or a new interaction; **Large** adds simulation or multiple linked
models. These are relative work sizes, not time estimates.

| ID and reference | Skill target | Proposed first activity and variations | Effort and phase |
|---|---|---|---|
| **M-C1 [Momentum](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Momentum)** | Momentum direction, proportional changes, and ranking. | Compare three original object cards with masses and velocity arrows. Rank momentum magnitudes, identify directions separately, then predict changes when mass or velocity changes. Allow ties, rest, and opposite directions. Later offer signed-component ranking with an explicit axis. | Small to Medium; **1**. Reuse ranking behavior. |
| **M-C2 [Being Impulsive About Momentum Change](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Impulse-Momentum-Change)** | Choose an impulse connecting initial and final momentum. | Show before/after arrows and select every valid force-duration pair. Begin with stopping or speeding up; add reversal and nonzero final momentum. Make impulse direction explicit. Existing force-time options may supply a foundation after review. | Small to Medium; **1**. Needs checking of complete answer sets. |
| **M-C3 [Case Studies: Impulse and Force](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Impulse-and-Force)** | Compare momentum change, impulse, and force. | Compare stopping, catching, or rebounding cases. Ask separately about magnitude of momentum change, impulse, and average net force. Vary one factor first, then mass, velocities, and duration together. Include equal impulses with unequal forces and cases where duration is unknown. | Medium; **1**. Requires carefully constrained comparisons. |
| **M-C4 [Impulse-Momentum Change Table](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Momentum-Change-Table)** | Relate collision quantities numerically. | Fill selected cells in a table containing mass, initial/final velocity, momentum change, duration, and average net force. Choose missing quantities and support level. Check each submitted cell and explain its dependency; retain correct work during revision. | Medium; **2**. Extend existing impulse practice with table checking. |
| **M-C5 [Explosions - Law Enforcement](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Explosion-Law-Enforcement)** | Detect momentum-conservation violations. | Select valid or invalid before/after cart outcomes, then identify which momentum balance fails. Start from rest; later allow a moving system. Vary mass ratios and direction. State negligible external impulse. | Small to Medium; **3**. Shares a conservation model with M-C6. |
| **M-C6 [Hit and Stick Collisions - Law Enforcement](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Hit-and-Stick-Collisions)** | Detect conservation violations in sticking collisions. | Judge proposed common final velocities from diagrams. Use original distractors for averaging speeds, adding speeds, and ignoring mass or direction. Add an optional corrected prediction after identifying the invalid result. | Small to Medium; **3**. Include stationary targets, head-on motion, and zero total momentum. |
| **M-C7 [Keeping Track of Momentum - Hit and Stick Collisions](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Momentum-Conservation-1)** | Track object and system momentum. | Complete a before/after ledger for two objects and the system, then determine their common final velocity. Offer arrows, a table, and optional arithmetic support from the same scenario. Distinguish individual momentum changes from the unchanged system total. | Medium; **2**. Establishes the ledger used by later activities. |
| **M-C8 [Keeping Track of Momentum - Hit and Bounce Collisions](https://direct.physicsclassroom.com/Concept-Builders/Momentum-and-Collisions/Momentum-Conservation-2)** | Track momentum when objects separate. | Extend the ledger to two distinct final velocities, including reversal. Supply enough final-state information to solve the chosen unknown. Compare the two momentum changes and system total. Add kinetic-energy comparison only as a separate extension. | Medium; **3**. Reuses M-C7; bouncing alone does not establish elasticity. |

## Interactive equivalents

The catalog includes egg-impact reasoning, cart and brick data analysis, mass-ratio
investigations, cart collisions and explosions, and advanced collision simulations.
The proposed first versions favor predictions and measured comparisons before
continuous animation.

| ID and reference | Proposed investigation | Personalization and principal work | Effort and phase |
|---|---|---|---|
| **M-I1 [Egg Drop](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Egg-Drop)** | Predict how landing conditions affect momentum change and average force; compare recorded trials. | Choose mass, impact speed or drop height, and stopping duration. Separate a prescribed stopping-time model from a later cushion model. If using height, declare gravity and neglect drag. Any breakage threshold must be a declared fictional model, not a validated prediction about real eggs. | Medium; **4**. Add animation only after the model and comparisons work. |
| **M-I2 [The Cart and The Brick](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/The-Cart-and-the-Brick)** | Infer horizontal speeds from position-time data, then analyze capture by a moving cart. | Choose cart/brick masses, cart speed, sampling, and graph/table display. State the brick's initial horizontal velocity. Conserve horizontal momentum when external horizontal impulse is negligible; vertical momentum has a different external-force situation. | Medium; **4**. Generate all data and diagrams from one event. |
| **M-I3 [Fish Catch](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Fish-Catch)** | Discover a mass-ratio rule for a moving object capturing a stationary object. | Use original artwork or a neutral cart context. Predict a fraction of the initial speed, test, and explain. Begin with simple integer ratios; later allow both objects to move. Record comparisons with constant total mass or constant initial momentum. | Medium; **4**. Reuses the sticking model and M-C6 reasoning. |
| **M-I4 [Exploding Carts](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Exploding-Carts)** | Investigate opposite momenta and unequal recoil speeds. | Vary masses and compare outcomes from rest. Specify equal/opposite impulse or released energy to determine speeds; conservation alone cannot set both speeds. Add a moving-system extension later. | Medium; **4**. Share the model with M-C5. |
| **M-I5 [Collision Carts](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Collision-Carts)** | Predict, run, and compare one-dimensional sticking and bouncing collisions. | Choose positive masses and signed velocities; reveal momentum and kinetic-energy ledgers. Begin with before/after states, then playback. Offer sticking and perfectly elastic modes first, followed by a stated coefficient-of-restitution model if useful. | Medium to Large; **5**. Needs collision timing, separation checks, and synchronized representations. |
| **M-I6 [Two-Dimensional Collision Simulation](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Two-D-Collisions-Simulator)** | Analyze conservation independently along two axes. | Begin with right-angle hit-and-stick diagrams and component tables. Later add glancing collisions with sufficient constraints and a declared contact model. | Large; **6, deferred**. Requires vector foundations and new diagram/checking work. |
| **M-I7 [Collision Mania](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Collision-Mania)** | Explore and explain patterns across a collection of collision situations. | Build a later synthesis collection from reviewed original scenarios using existing models. Preserve distinct prediction tasks rather than only changing artwork. Confirm the reference's eight scenarios before deciding which merit separate equivalents. | Large as a collection; **6, deferred**. Exact scenario mapping remains open. |
| **M-I8 [Collisions and Rotation](https://direct.physicsclassroom.com/Physics-Interactives/Momentum-and-Collisions/Collisions-and-Rotation)** | Connect collisions with translation, rotation, and inertia. | Eventually compare mass, radius, spin, and collision response under explicit geometry and friction assumptions. Start only after the angular-momentum and rotational-energy foundations exist. | Large; **7, deferred**. A separate rotational collision model is required. |

## Additional original skill activities

These additions address decisions students need across the catalog. They are our
proposals, rather than claims of additional TPC Concept Builders.

| ID and activity | Student decision and proposed format | Placement |
|---|---|---|
| **M-S1 System and external impulse sort** | Name a system, classify interactions as internal or external, and decide whether its momentum can be treated as conserved over the stated interval. Compare a single cart, two carts, and a cart plus Earth; allow insufficient information. Follow with a small nonzero external-impulse case. | Phase **2**, before conservation judgments. |
| **M-S2 Force-time area matching** | Match rectangular, triangular, and piecewise force-time graphs to signed impulses and before/after momentum arrows. Include different peaks with equal area and positive/negative areas that cancel. Ask about final velocity only when mass and initial velocity are given. | Phase **2**; supports M-C2 through M-C4. |

These system-boundary and impulse ideas align with TPC's
[Isolated Systems](https://www.physicsclassroom.com/class/momentum/Lesson-2/Isolated-Systems)
and [Momentum Change and Impulse Connection](https://www.physicsclassroom.com/class/momentum/Lesson-1/Momentum-and-Impulse-Connection)
tutorial topics. Their proposed interactions and release placement are local design choices.

## Physics and checking requirements

Use one explicit scenario definition for wording, diagrams, tables, correct
answers, and feedback. Record the named objects, system boundary, positive axis,
masses, initial/final states, relevant interval, and assumptions.

- **Keep direction visible.** Distinguish signed momentum from its magnitude.
  Calculate change as final minus initial; reversal is not the same as stopping.
  Display kg m/s for momentum and N s for impulse, while accepting their equivalent
  dimensions when appropriate.
- **Use the correct force.** Impulse equals the area under net force versus time.
  Use average net force for a finite-duration comparison. If discussing contact
  force, account for other impulses or explicitly justify neglecting them.
- **Conserve the named system appropriately.** Use
  `P_final = P_initial + J_external`. Equal and opposite internal impulses can
  change each object's momentum without changing the system total. Zero total
  momentum does not require every object to be at rest.
- **Separate momentum from kinetic energy.** Negligible external impulse supports
  momentum conservation for sticking, bouncing, and explosion cases. Kinetic
  energy is conserved only under the relevant elastic assumptions; an explosion
  may convert stored energy to kinetic energy. Momentum conservation alone leaves
  some final states underdetermined.
- **Generate physically valid events.** Require positive masses, a collision that
  can actually occur, and consistent final separation. Validate momentum and,
  for elastic modes, kinetic energy before rendering. Round displayed values
  consistently and grade numerical work with tolerances appropriate to that
  precision. Rank ties by the model rather than by rounded labels.

## Student experience and implementation sequence

Keep challenge, support, and presentation separate. Useful teacher choices include
sign complexity, number of cases, mass ratios, representation, missing quantities,
and optional hints. A conceptual prediction should not require opening a numerical
organizer. Preserve deliberate checking, visible attempts, equations where useful,
stars, and performance inspection in line with the existing page conventions.

Allow revision without discarding correct entries. Distinguish first-attempt
success, correction with support, and completion. Explorers should ask students
to predict before revealing outcomes and let them compare recorded trials.
Paper versions can share scenario definitions when an activity is ready for that
format; they need layouts suited to paper.

| Phase | Deliverables | Evidence needed before expansion |
|---|---|---|
| **1 Conceptual entry points** | M-C1 first, then M-C2 and M-C3. | Original cases with direction, ties, reversal, distinct impulse/force feedback, and reliable retry behavior. Teacher can review each activity independently. |
| **2 Representations and bookkeeping** | M-C4 and M-C7, supported by M-S1 and M-S2. | Consistent diagrams, graphs, and ledgers; useful cell feedback; explicit system boundaries and average-force assumptions. |
| **3 Conservation decisions** | M-C5, M-C6, and M-C8. | Valid and deliberately invalid outcomes, stationary and moving systems, and enough information for every requested prediction. |
| **4 Guided experiments** | M-I3, M-I4, M-I2, and M-I1, released individually. | Predict/test/compare flow, reproducible trial records, declared models, and correct data interpretation. Static or step-based versions are sufficient initially. |
| **5 General cart explorer** | M-I5 with sticking and elastic modes. | Reviewed collision model, limiting cases, conservation checks, and playback consistent with the calculated outcomes. |
| **6 Advanced vectors and synthesis** | M-I6 and a scoped M-I7 collection. | Vector prerequisites, explicit collision constraints, and a confirmed scenario map. Deferred beyond the initial unit. |
| **7 Rotational extension** | M-I8. | Separate rotational foundations and a validated model of contact and angular momentum. |

## Phase 1 pilot

Momentum Comparisons and Collision Comparisons generate new boards using masses
from 1 to 10 kg and velocities from −10 to +10 m/s. Collision durations are shown
in seconds. The existing Impulse practice covers force and duration choices.

## Phase 2 pilot

Three more activities are available in the Momentum menu. The system-boundary
pilot is hidden from the menu while its classroom use is under review.

| Activity | Cases in the local pilot |
|---|---|
| Impulse and Momentum Change Table (M-C4) | Generated tables with varying missing values, including reversals, zero momentum change, and duration in seconds. |
| Hit and Stick Momentum Ledger (M-C7) | Generated collisions with signed momentum entries for each cart and the pair, plus their shared final velocity. |
| Systems and External Impulse (M-S1, hidden) | Five cases covering a single cart, two carts, a ball and Earth, a known external impulse, and an unknown friction impulse. |
| Impulse from Force-Time Graphs (M-S2) | Generated graphs with text descriptions. Easy uses one rectangle. Medium uses one triangle or two rectangles on opposite sides of the time axis. Hard uses a trapezoid or two regions formed from triangles and trapezoids. Students find signed impulse and the direction of momentum change. |

The table and ledger generate masses from 1 to 10 kg and velocities from −10 to
+10 m/s. The table accepts decimal durations and uses whole-number average
forces. The ledger uses whole-number final velocities. Both use the same review
and revision flow as the phase 1 activities.
