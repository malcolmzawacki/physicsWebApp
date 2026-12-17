# procedural physics problem generation — development brief

## 1. motivation

the existing practice website generates parameterized instances of predefined physics problem types. while effective for developing procedural fluency, this approach is limited in its ability to develop versatile problem solvers who can independently select, combine, and apply physical models.

the goal is to supplement, rather than replace, existing problem generators with a deterministic, compositional problem generation system.

## 2. long-term objective

develop a system capable of procedurally generating novel, physically consistent scenarios that combine multiple physical concepts without requiring each combination to be explicitly authored.

the system should eventually be capable of:

- composing physical configurations, interactions, and events into coherent scenarios.
- generating mathematically consistent quantities describing those scenarios.
- selectively disclosing information to create uniquely solvable problems.
- restricting required conceptual knowledge according to curricular progress.
- evaluating conceptual breadth, reasoning depth, and alternative solution strategies.
- generating coherent problem descriptions and diagrams.
- providing graduated scaffolding based on valid solution pathways.

the central architectural principle is to **separate the generation of physical situations from the generation of questions about those situations.**

no llm should be required for runtime generation or validation.

## 3. proposed architecture

the eventual system should distinguish between six layers:

| layer             | responsibility                                                    |
| ----------------- | ----------------------------------------------------------------- |
| physical world    | entities, geometry, states, interactions, and events              |
| constraint graph  | mathematical relationships between physical quantities            |
| problem generator | selection of targets and disclosed information                    |
| validator         | solvability, uniqueness, curricular compatibility, and difficulty |
| presentation      | verbal descriptions, diagrams, graphs, and numerical information  |
| scaffolding       | hints, intermediate objectives, and solution pathways             |

these layers should remain sufficiently independent that improvements to one do not require rewriting the others.

initially, physical configurations may be explicitly authored and connected through standardized interfaces. arbitrary composition of individual physical entities and interactions is a longer-term objective.

## 4. minimum viable product

the mvp should focus exclusively on developing and testing the constraint graph and its associated reasoning engine, preferably using existing problem generators as test cases.

procedural world generation, automated narrative generation, and diagrams are explicitly outside the initial scope.

### 4.1 physical quantities

develop a standardized representation of physical quantities that supports:

- unique identifiers, including object and event specificity.
- numerical values and units.
- physical domains and admissibility constraints.
- known, unknown, and target status.

### 4.2 mathematical relationships

represent equations as reusable relationships rather than exclusively as functions with predetermined inputs and outputs.

each relationship should support:

- symbolic representation.
- identification of participating quantities.
- prerequisite conceptual knowledge tags.
- applicable physical assumptions.
- solving for supported unknowns.
- rejection of physically inadmissible solutions.

the underlying data structure should preferably be a bipartite constraint graph, with quantities and mathematical relationships represented as distinct node types.

### 4.3 reasoning engine

given a constraint graph, a set of known quantities, a target quantity, and a set of permitted concepts, the engine should:

1. identify applicable relationships.
2. iteratively derive unknown quantities.
3. determine whether the target is uniquely recoverable.
4. record the derivation pathway.
5. report when the solver cannot establish a unique target value.

the first milestone deliberately uses iterative single-unknown equation solving to test whether this limited solver can support automatic given selection and pruning. each deduction solves one equation with one unknown and can unlock later deductions. one valid derivation of a unique, physically admissible target value is sufficient for the milestone.

defer simultaneous solving of coupled equations. both solving methods should use the same quantity and relationship nodes so they can pass derived values to one another in a future iteration. if the first solver stalls, report the case as computationally unresolved. defer detailed diagnosis and recovery, such as backtracking or regeneration, to a later iteration.

distinguish between the following outcomes when the reasoning methods can establish them:

- uniquely solvable.
- underconstrained.
- ambiguous.
- inconsistent.
- computationally unresolved.

failure to find a solution must not automatically be interpreted as proof that no solution exists.

### 4.4 curricular filtering

each relationship should be associated with prerequisite conceptual knowledge.

the reasoning engine should support enabling and disabling relationships according to the student's curricular progress.

in a later iteration, it should also be possible to test whether a particular concept is necessary by disabling its associated relationships and reevaluating solvability.

any determination of conceptual necessity is relative to the relationships and reasoning methods implemented in the system.

### 4.5 automatic information selection

given a fully instantiated, physically consistent scenario:

1. select a target quantity.
2. begin with a minimal set of disclosed information.
3. evaluate whether the target is uniquely recoverable using permitted relationships.
4. progressively disclose useful quantities until a valid solution exists.
5. remove unnecessarily disclosed quantities.
6. reject problems that fail desired pedagogical criteria.

the system must distinguish between uniqueness of the target quantity and uniqueness of the entire physical state. nuisance variables may remain underdetermined.

avoid directly disclosing the target or bypassing intended conceptual objectives through excessive information.

### 4.6 derivation tracking

record successful deductions in a machine-readable format, including:

- one or more relationships used.
- input quantities.
- one or more derived quantities.
- conceptual prerequisites.
- dependency on previous deductions.

the first solver records one relationship and one derived quantity per deduction. the same record format can represent a future simultaneous deduction within a longer derivation. this should establish the foundation for future automated scaffolding, worked solutions, and difficulty analysis.

## 5. proposed test cases

| test case                                             | capability being tested                                  |
| ----------------------------------------------------- | -------------------------------------------------------- |
| single constant-acceleration interval                 | basic equation solving and variable selection            |
| multistage kinematics                                 | shared quantities and chained deductions                 |
| block on an incline                                   | geometry, force relationships, and curricular filtering  |
| spring compression following a descent                | alternative solution strategies and conceptual necessity |
| conical pendulum transitioning into projectile motion | cross-domain composition and multistep reasoning         |

### flagship test: conical pendulum

a ball suspended by a string undergoes steady horizontal circular motion before detaching and undergoing projectile motion.

the target is the horizontal distance between its landing point and the original axis of rotation.

the problem requires synthesis of:

- trigonometric determination of orbital radius.
- geometric determination of release height.
- circular dynamics to determine release velocity.
- vertical kinematics to determine airborne time.
- horizontal kinematics to determine tangential displacement.
- pythagorean geometry to determine final radial displacement.

the system should eventually be capable of reproducing this reasoning structure without hardcoding the sequence of calculations.

disabling circular dynamics should allow the generator to compensate by disclosing release speed, for example. disabling projectile motion could similarly be compensated for by disclosing tangential displacement.

this scenario is a benchmark for the reasoning engine, not a requirement to implement procedural physical world generation in the mvp.

## 6. subsequent development phases

| phase | objective                                                              |
| ----- | ---------------------------------------------------------------------- |
| 1     | constraint graph, reasoning engine, and information selection          |
| 2     | automated derivation analysis and progressive scaffolding              |
| 3     | standardized physical state and configuration interfaces               |
| 4     | procedural composition of configurations and transition events         |
| 5     | compositional narrative generation using structured language templates |
| 6     | procedural diagrams generated from shared physical geometry            |
| 7     | sophisticated pedagogical filtering and student-facing integration     |

each phase should provide independent instructional value.

## 7. design principles

- prioritize mathematical and physical correctness over generative breadth.
- prioritize conceptual synthesis over sheer calculation length.
- preserve compatibility with existing isolated practice generators.
- maintain separation between physical truth, student-disclosed information, and permitted reasoning.
- use reproducible random seeds for generated problems.
- reject invalid or unresolved problems rather than presenting them to students.
- favor incremental, testable development over premature generalization.

## 8. initial development request

before implementation:

1. inspect the existing repository and problem generation architecture.
2. identify reusable components and opportunities for integration.
3. propose a minimal constraint graph representation.
4. identify an existing kinematics generator suitable for the first proof of concept.
5. establish automated tests for solvability, ambiguity, underconstraint, physical admissibility, and curricular filtering.

develop the initial reasoning engine as an isolated, testable module before modifying the student-facing interface.

the immediate objective is to establish whether a reusable constraint-based reasoning engine can reliably generate and validate pedagogically meaningful problems. the broader procedural generation system should be built upon that foundation only after its viability has been demonstrated.
