# Modeling decisions and runtime reasoning: rough plan

Status: rough plan, nothing drafted. Target: the red note at \`conclusion/conclusion.tex:34\`
(Discussion section). Earlier, longer version of this plan: \`agents_dump/krr_modeling_discussion.md\`.

**Main message.** It does not pay to solve every runtime question with symbolic reasoning.
Use symbolic (declarative) reasoning for what it is good at and procedural code or a
dedicated solver for the rest. Separation of concerns can survive this split, as long as the
procedural parts are generic: written against the meta-models, never against one application.

---

## 1. Taxonomy of runtime reasoning problems (with some formalism)

### 1.1 Setting

- At time $t$ the knowledge base holds a set of facts $D_t$. Split it into a **static part**
  $D^{s}$ (the design-time model: functions, function designs, features, tactics, requirements)
  and a **dynamic part** $D^{d}_t$ (monitoring data: measurements, lifecycle states, component status).
- $H_t = \langle D^{d}_1, \dots, D^{d}_t \rangle$ is the monitoring **history**. A KB that
  stores every timestamped measurement holds $H_t$ rather than only $D^{d}_t$.
- $\Pi$ is the set of inference rules (SWRL, TypeDB rules, PDDL derived predicates).
- A **runtime reasoning problem** is a query $q$ that the managing system asks in each MAPE-K cycle.
  The question is what the answer $q(\cdot)$ depends on, and what kind of object it returns.
- $\mathrm{adom}(D)$ is the active domain: the constants that occur in $D$.
  Plain Datalog only returns tuples over $\mathrm{adom}(D)$, so it cannot invent new values.
- $\gamma(s, a)$ is a state-transition function. It gives the state that follows from applying
  adaptation or action $a$ in state $s$.

### 1.2 Characterizing properties

A reasoning problem can be described by the following properties:

| Property | Formal reading |
|---|---|
| P1 Monotone | $D \subseteq D' \Rightarrow q(D) \subseteq q(D')$ |
| P2 Volatile input | $q$ depends on $D^{d}_t$, which changes every cycle |
| P3 History-dependent | $q$ depends on $H_t$, not only on $D_t$ (aggregates over time) |
| P4 Value-inventing | $q$ returns values outside $\mathrm{adom}(D)$ (arithmetic results, degrees in $[0,1]$) |
| P5 Multi-state | $q$ is evaluated over states $\gamma(D_t, a)$ or $\gamma^*(D_t, \pi)$ that are not the current one |
| P6 Optimizing | $q$ returns $\arg\max_{x \in X} J(x)$ or a ranking, not an entailed fact |

### 1.3 Classes

**C1 Structural entailment.** $q(D^{s})$ is monotone and needs none of P2 to P6.
- Examples: which function designs solve a function; which actions need which functions;
  feature-model constraints; graph reachability (\`connected_nodes\`).
- Good fit: Datalog, DL rules, derived predicates. Data complexity is polynomial, and since
  $D^{s}$ rarely changes, results could even be materialized once.

**C2 Snapshot state derivation.** $q(D^{s} \cup D^{d}_t)$ (P2), often non-monotonic (NAF, closed world).
- Examples: constraint violated now; component unavailable; function grounding in error;
  "resolution feasible unless some reconfiguration is infeasible" (NAF by exception).
- Fit: stratified Datalog is fine *if* the snapshot stays small. Recomputing everything at query
  time every cycle is affordable when $|D^{d}_t|$ is bounded. Under OWL's open-world, monotone
  semantics it is awkward: facts cannot be retracted by inference.

**C3 Temporal selection and aggregation.** $q(H_t)$ (P3), typically an aggregate.
- Example: $\mathrm{latest}(m) = \arg\max_{\tau} \{ \tau \mid \mathrm{meas}(m, v, \tau) \in H_t \}$.
  In Datalog without aggregates it is written with negation:
  \`latest(M,V,T) :- meas(M,V,T), not newer(M,T).\`
  \`newer(M,T) :- meas(M,_,T), meas(M,_,T2), T2 > T.\`
  Evaluated naively, this joins every measurement with every other one: $O(n^2)$ in the
  history length $n$ per measure, again on every query. Procedurally it is $O(1)$: keep a
  pointer and update it on insert (incremental maintenance).
- Rolling windows (Con2 in Tactical Retreat) belong here too.
- Lesson: the cost grows with *time*, not with model size, so it only shows up in long runs.

**C4 Quantitative evaluation (value invention).** $f : D_t \to \mathbb{R}$ (P4), usually
compositional over an expression tree.
- Example: RELAX satisfaction degrees $u_t(\hat\phi)$ with $\min$, $\max$, $1 - u$ and
  fuzzy membership functions (triangular, shoulder).
- In a rule language, every operator and case needs its own rule, values have to be invented
  through arithmetic built-ins, and $\min/\max$ over the children of a node has to be encoded
  through negation (the same quadratic pattern as C3). A recursive function computes it in one pass.

**C5 Hypothetical reasoning (what-if, planning).** $q(\gamma(D_t, a))$ for candidates $a$,
or the search for $\pi$ such that $\gamma^*(D_t, \pi) \models G$ (P5, often together with P4).
- Example: the hypothetical satisfaction degree $\hat u_t(\phi \mid TR)$ under tactic rule $TR$,
  i.e., "what would the satisfaction be if this tactic were applied?"; task and configuration
  planning in PLANTA.
- A single-state KB has to **reify** the hypothetical states as data: copy the affected facts,
  tag them with a hypothesis id, and give every rule that hypothesis id as an extra parameter.
  The size grows as $|A| \cdot |D|$, and the rules no longer read as domain knowledge.
- A planner gets this for free: state progression, and derived predicates evaluated per state.
  With numeric effects (battery, velocity, degrees) it becomes **numeric planning**.
- This is what we were effectively doing in TypeDB: planning with numeric fluents inside a database.

**C6 Selection and optimization.** $\arg\max_{x \in X_{\text{feasible}}} J(x)$, or a ranking (P6).
- Examples: ROSA's highest-priority feasible configuration; Metacontrol's best function design;
  Tactical Retreat's CBR ranking (try tactics one by one); the planner's satisficing search.
- This is not an entailment problem. In every approach the KB supplies $X_{\text{feasible}}$
  and something outside the rules makes the choice.
- Links to the other red note (optimal vs satisficing).

> Note: the earlier version had 5 classes (C2/C3 together, C3 = "quantitative", C4 = hypothetical).
> Here "temporal aggregation" is split from "snapshot derivation", because the latest-measurement
> problem is the clearest example of the lesson.

### 1.4 Rule of thumb that follows

| Class | P1 mono | P2 volatile | P3 history | P4 values | P5 multi-state | P6 optimize | Suitable machinery |
|---|---|---|---|---|---|---|---|
| C1 | ✓ | | | | | | Rules / DL / Datalog (declarative) |
| C2 | ✗ (NAF) | ✓ | | | | | Stratified rules, if the snapshot stays small |
| C3 | ✗ | ✓ | ✓ | (✓) | | | Procedural, incremental, or stream reasoning |
| C4 | | ✓ | | ✓ | | | Procedural functions (generic interpreter) |
| C5 | | ✓ | | (✓) | ✓ | | Planner (PDDL, numeric if needed) or procedural search |
| C6 | | | | ✓ | (✓) | ✓ | Search / optimization / planner |

Formulated as a principle (draft): *declarative rule-based reasoning fits queries that are
entailment over the active domain of one slowly changing state (C1, small C2). Once a query
depends on history (P3), invents values (P4), ranges over hypothetical states (P5) or
optimizes (P6), a procedural or dedicated solver is more efficient and easier to write.
Separation of concerns is kept if that solver reads the models and is not specific to an application.*

Possible hybrid pipeline for hypothetical fulfillment (the user's idea): TypeDB stores the models
and answers C1/C2 → generic procedural code evaluates the fuzzy satisfaction (C4) → the model
is exported to PDDL (with numeric fluents) and a planner answers the what-if question (C5).
This is close to what PLANTA does for OWL (OWL to PDDL, derived predicates).

---

## 2. Paragraph plan

### P1 Framing: four formalisms, one question (DRAFT INCLUDED)

1. The thesis represented adaptation knowledge in four ways: OWL + SWRL (Metacontrol, SUAVE chapter),
   TypeQL/TypeDB (ROSA), PDDL with derived predicates (PLANTA), Xtext/EMF DSLs (Tactical Retreat).
2. Each choice decides two things: what is modelled, and where and how the runtime reasoning happens.
3. State the main lesson up front: not everything should be symbolic reasoning; reuse comes from
   separating application-specific models from generic reasoning, not from one formalism.
4. Announce the structure: models → reasoning → classes of problems → TypeDB experience → lesson.

Check / confirm:
- [X] Is Metacontrol "used in the thesis" or only a baseline/background (SUAVE chapter)? Phrase accordingly.
    - Metacontrol is used as the baseline for SUAVE. I did some work on it to make it work with it. I also have a demonstration paper about Metacontrol but it is not good enough to be a chapter. In addition, Im now the maintainer of Metacontrol and performed quite some investigation about it. So it is fair enough to include it in the discussion
- [X] Main claim must fit RQ1.1 wording and the thesis \`do-not-say.md\` (no general claims of solving reusability).
    - Not really, the introduction and the research questions are not final yet. The current state is an old draft. I will adjust the research questions later to make it fit with the conclusion chapter. I think that it is better to first write the conclusion then adjust the introduction

### P2 Comparing the models 

1. Table: formalism, world assumption, modelling primitives, modularity (one meta-model vs six), who
   writes the models, design-time validation, runtime update mechanism, tooling cost.
2. Contrast A: open world (OWL) vs closed world (TypeQL queries, PDDL, EMF). Adaptation needs
   "no failure", "not available" questions.
3. Contrast B: granularity. TOMASys/ROSA have one integrated meta-model, PLANTA one merged PDDL
   domain, Tactical Retreat six separate meta-models linked by reference.
4. Contrast C: usability for engineers. KR formalisms need KR expertise; DSLs give concrete syntax,
   editors and validation, at the cost of the Eclipse/Java toolchain.
5. Limitation: PLANTA has no numeric fluents, so quality attributes are discretised.

Check / confirm:
- [ ] What does each approach's runtime model actually store for measurements: last value only (ROSA?), history (Tactical Retreat)?
    - In ROSA, all measurements are stored if I remember correctly, but it only uses the latest. However, instead of having a rule for infering the latest measurement, that is done procedurally, i.e., when the procedural code inserts a new measurement it marks the previous latest as false and mark the new one with latest true. Something similar happens in Tactical Retreat
- [ ] Does ROSA's TypeDB schema validate models at design time beyond type checking? (Fair comparison with Xtext validation.)
    - Well, there are some plugins from typedb itself that can be used to provide syntax highlighting, which helps when designing models. Also, when desigining typedb models you can use their ide and "commit" the model to check whether it works. So, in a sense the support is not that bad. But anyway, I dont' want to talk about/discuss this type of stuff. It is irrelevant in the context of this thesis.
- [ ] Does Tactical Retreat (paper) present the DSLs as user-facing? Wording must match the chapter once updated.
    - (2026-12-14) The paper is final: read it instead of asking. `sections/background.tex:21` says users write the DSLs (Xtext, meta-models in EMF).
    - Yes, users write instances of the DSLs
- [ ] PLANTA: confirm "no numeric fluents" wording against \`chapters/planta/\` ledger.
    - Im not sure it makes sense to include this in this paragraph, but lets see. Include in the first draft then I will think about it

### P3 Comparing runtime reasoning

1. Metacontrol: SWRL Horn rules + DL reasoner (Pellet); open world, monotone.
2. ROSA: TypeDB rules, evaluated at query time; the reasoner *is* the analyze step.
3. PLANTA: OWL axioms rewritten into derived predicates (stratified Datalog, closed world),
   evaluated per search state by the planner; selective re-evaluation (\`SolveDerived\`).
4. Tactical Retreat: procedural Python over the EMF/Xtext runtime models (final implementation).
5. Two axes: declarative vs procedural; one current state vs many hypothetical states.

Check / confirm:
- [ ] MROS: how are function grounding statuses reset between cycles (procedurally in Python? new ontology?). Needed for the open-world/non-monotonic claim.
    - In MROS facts are reset in python
- [ ] MROS: does Pellet reclassify the whole ontology each cycle? Any timing data from SUAVE/ROSA comparisons?
    - Pellet is executed as follows every cycle:
    ```python
    def perform_reasoning(self):
        with self.ontology_lock:
            with self.tomasys:
                try:
                    start_reasoning = datetime.now()
                    sync_reasoner_pellet(
                        infer_property_values=True,
                        infer_data_property_values=True,
                        debug=0
                    )
                    return datetime.now() - start_reasoning
                except Exception as err:
                    self.logger.error(
                        "Error in perform_reasoning: {0}".format(err))
                    return False

    ```
- [ ] ROSA: confirm the TypeDB version (2.x) and that rules are backward-chained at query time, with no materialization across transactions (TypeDB docs).
    - ROSA uses typedb 2, although I have a vibe coded typedb 3 version that I never actually tested. So lets go for typedb 2
- [ ] PLANTA: confirm derived predicates are re-evaluated per state, and the name of the selective re-evaluation algorithm in the supplement.
    - Derived predicates are re-evaluated selectively as explained in the paper. Only when there is a change to a fact that could impact it. There is a derived predicate graph that maps the dependencies.

### P4 Taxonomy of reasoning problems

1. Introduce the setting ($D^{s}$, $D^{d}_t$, $H_t$, $\Pi$, $\gamma$) briefly, and the properties P1 to P6.
2. Define C1 to C6, each with one example from a chapter.
3. Possibly a compact table (class, defining property, example, suitable machinery).

Check / confirm:
- [ ] Decide on the granularity: 6 classes, or merge C3 into C2, or C4 into C5.
- [ ] Is the formalism worth it in a conclusion chapter, or keep it in prose with one or two definitions?
- [ ] Related taxonomies to cite or position against: stream reasoning (C-SPARQL, LARS), incremental view maintenance (DRed, RDFox), PDDL axioms (Thiébaux et al.), numeric planning complexity (Helmert 2002). Check each with \`bib-check\`.
- [ ] Complexity statements (Datalog data complexity, numeric planning undecidability) need citations.

### P5 Mapping formalisms to classes

1. Fit table (✓ / partial / ✗) for OWL+SWRL, TypeDB rules, PDDL derived predicates/planner, procedural code.
2. C1: all rule-based approaches do well.
3. C2: fine with closed world + NAF (TypeDB, PDDL); awkward in OWL.
4. C3/C4: poor fit for rules (quadratic negation patterns, value invention); natural for procedural code.
5. C5: needs states → planner; single-state KB must reify hypotheses.
6. C6: always outside the rules, in every approach.

Check / confirm:
- [ ] Which classes does each thesis approach actually face? Map ROSA's and Metacontrol's runtime queries to C1 to C6 (expected: mostly C1, C2, C6).
- [ ] Does ROSA do any C3/C4 (e.g., estimations, comparing measured vs constraint values) in rules?

### P6 Case study: TypeDB in Tactical Retreat

1. Initial design: everything as TypeDB rules (latest measurement, running state, fuzzy evaluation,
   applicable/valid tactics, hypothetical fulfillment).
2. Symptom: reasoning too slow; successive optimizations (make "latest" asserted instead of inferred,
   make "running" asserted, rewrite comparison rules).
3. C3 example: latest measurement. Easy procedurally, grows with history as rules.
4. C4 example: fuzzy satisfaction degrees as one rule per operator.
5. C5 example: hypothetical fulfillment. Effectively numeric planning inside a database;
   complicated to model and not in the paper.
6. Outcome: procedural KB over the Xtext/EMF models used for the paper.
7. What could have been done instead: hybrid (procedural fuzzy evaluation + export to a planner),
   keeping separation of concerns.

Check / confirm:
- [ ] Frame as engineering experience, not a paper result (thesis \`do-not-say.md\`: no Tactical Retreat results until the chapter contains them).
    - (2026-12-14, author) The paper is complete and is the source of truth. All results use the procedural Xtext/EMF KB. TypeDB was removed from the paper, so the TypeDB story is engineering experience only.
- [ ] Get rough numbers? \`scripts/benchmark.py\`, \`scripts/benchmark_queries.py\` in \`typedb_tactics\` (p50/p95, history length). Even one plot of query time vs number of measurements would support C3.
- [ ] Count the rules in \`discover_hypothetical_req_fulfillment.tql\` (grep gave ~100 rule/function matches) and \`logical_expression.tql\` if quoting sizes.
- [ ] Evidence commits (\`typedb_tactics\`): 33f6756 (rules for performance), 6f310e0 ("latest non-inferred helped a lot"), d5a8663 (comparison rule optimizations), 95ccd53 ("Running no longer inferred"), 86df638 (perf of potential fulfillment), 8e087fc / 9da227b (procedural/Xtext alternative KB), e9c2274 ("states without rules").
- [ ] Which TypeDB version was used? If 2.x, mention that 3.x replaced rules with functions (cite docs), and whether that would change the conclusion.
- [ ] Co-authorship: Elvin is first author of Tactical Retreat. Check he is fine with this being described in the thesis.

### P7 Why ROSA did not hit this, and the trade-off

1. ROSA's queries are mostly C1 and small C2 (threshold checks against current values);
   selection (C6) already sits outside the rules.
2. Trade-off: declarative rules are inspectable, extensible (add a rule, not code), and close to verification;
   procedural is faster and more expressive but hides logic in code.
3. Lesson / principle: symbolic for C1/C2, procedural or dedicated solvers for C3 to C6, with the
   procedural parts generic over the meta-models.
4. Transition: C6 → optimal vs satisficing note; also sharpen the KR&R future-work bullet.

Check / confirm:
- [ ] ROSA reaction time: allowed to say BT reacts ~10× faster than ROSA; do not claim reasoning cost *causes* mission-performance differences.
- [ ] Do not use Tactical Retreat's reaction-time ranking until the chapter contains it.
- [ ] Does the "procedural is generic" claim hold for the Xtext interface? Check \`xtext_tactical_retreat_interface.py\` for anything SUAVE- or testbed-specific.

---

## 3. Open questions

1. Placement: own subsection in Discussion, or split between Discussion (taxonomy, lesson) and Future work (hybrid pipeline)?
2. How much formalism fits a conclusion chapter? Full P1 to P6 property definitions, or prose plus one table?
3. Should the taxonomy be presented as a contribution of the thesis ("a classification of runtime reasoning problems in self-adaptive robotics") or as a reflection? A contribution needs more grounding (literature positioning).
4. Is "symbolic vs procedural" the right axis, or is it really "general-purpose reasoner vs dedicated solver"? A planner is symbolic too; the lesson might be "match the problem class to a specialised solver" rather than "less symbolic reasoning".
5. Does the lesson apply to Metacontrol and ROSA retroactively (e.g., would ROSA's configuration selection have been better as a planner/optimizer, which is what PLANTA does)? That would tie the chapters together nicely.
6. Hypothetical fulfillment with numeric fluents: is there a concrete planner in mind (ENHSP, Metric-FF, OPTIC)? Only needed if it goes into future work.
7. Should incremental reasoning (materialization with incremental maintenance, e.g., RDFox, stream reasoners) be mentioned as the "symbolic" answer to C3? It weakens "procedural is necessary" into "query-time backward chaining is the wrong evaluation strategy".
8. Should this connect to SUAVE's limitations paragraph (no root-cause diagnosis, no trade-offs)? Diagnosis would be yet another class (abductive reasoning), possibly worth naming as future work.
