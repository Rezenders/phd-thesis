# Plan for the KR&R discussion (note at `conclusion/conclusion.tex:34`)

**What I checked first.** The Tactical Retreat paper (both the PDF and the paper repository) leaves out the TypeDB story. TypeDB only shows up in related work, and the TypeDB background and inference-rule material is commented out. The evidence is in the git history of `typedb_tactics`:

- **2025-08 to 2026-03, rule-based KB with tuning.** The commits include `⚡ changes to rules to improve performance`, `making latest non-inferred helped a lot, but it is still a bit slow`, `Runnning no longer inferred` and `optimizations to comparison rules` (+861 lines). There are also `benchmark.py` and `benchmark_queries.py` scripts.
- **2026-07 to 08, procedural replacement.** The commits are `halfway done procedural alternative kb`, `eval2.1 sufficient xtext interface as alternative to typedb` and `states without rules`. The new KB is `xtext_tactical_retreat_interface.py`, Python code that works on the Xtext/EMF models through JPype.

So the thesis is the only place this lesson will be written down. It isn't a result from the paper, though. Frame it as engineering experience, which also keeps you within the thesis rule "do not describe Tactical Retreat results until the chapter contains them".

## Proposed structure: about 7 paragraphs plus 2 tables

Put it in the Discussion section, under its own heading (for example "Knowledge representation and reasoning choices"). It would come before the optimal-vs-satisficing note, because the last paragraph leads into it.

**P1. Framing: one question, four answers.**
- The thesis used four formalisms to represent adaptation knowledge: OWL/SWRL (Metacontrol), TypeQL (ROSA), PDDL with derived predicates (PLANTA) and Xtext/EMF DSLs (Tactical Retreat).
- Each made a different choice about *what is modelled* and *where the reasoning runs*.
- Main claim (it answers RQ1.1): reuse came from **separating application-specific models from generic, application-independent reasoning**, not from any one formalism. Tactical Retreat shows this: its reasoning is procedural, yet it is still generic, because the interpreter is written against the meta-models.

**P2. Comparing the models.** Back this with a table: formalism, world assumption, modelling primitives, modularity, who writes the models, design-time validation, how runtime updates work, and tooling cost. The prose only needs three contrasts:
1. **Open-world vs closed-world.** Self-adaptation keeps asking "is there no failure?" and "is the component unavailable?". OWL's open-world assumption fits these questions badly. TypeQL queries, PDDL and EMF objects are closed-world.
2. **Granularity.** TOMASys and ROSA use one integrated meta-model. PLANTA merges everything into a single PDDL domain. Tactical Retreat has six separate meta-models linked by reference. The trade-off is separation of concerns against the cost of linking models.
3. **Who writes the model.** OWL, TypeQL and PDDL are KR formalisms, and engineers need KR expertise to use them. DSLs give a concrete syntax, editor support and design-time validation, but they need the Eclipse/Java toolchain. PDDL in PLANTA has no numeric fluents, so quality attributes have to be discretised. Keep that as a limitation: the PLANTA guardrail forbids claiming numeric support.

**P3. Comparing runtime reasoning: where it lives and when it runs.**

| Approach         | Where the reasoning runs                              | When it runs                                                                                        |
| ---------------- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Metacontrol      | SWRL Horn rules plus a DL reasoner (Pellet)           | Reclassifies the ontology on each update                                                            |
| ROSA             | TypeDB rules; the reasoner *is* the analyze step      | At query time                                                                                       |
| PLANTA           | Derived predicates (stratified Datalog, closed-world) | Once per search state inside the planner; the chapter adds selective re-evaluation (`SolveDerived`) |
| Tactical Retreat | Python interpreter over EMF objects                   | On demand, as procedural code                                                                       |

Two axes matter here: declarative vs procedural, and reasoning over the *current* state vs over *hypothetical* states.

**P4. A taxonomy of reasoning problems.** This is the strong point your note asks for. Define the classes and give each an example from the chapters:

| Class                                       | Character                                          | Examples in the thesis                                                                                                                    |
| ------------------------------------------- | -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| **C1 Structural / classificatory**          | Monotonic, over a mostly static model              | Which function design solves which function; which actions need which functions; reachability between connected nodes (`connected_nodes`) |
| **C2 Status from volatile monitoring data** | Non-monotonic, closed-world, frequent updates      | Constraint violated now; node running (derived from *absence* of `end_time`); latest measurement                                          |
| **C3 Quantitative / functional evaluation** | Arithmetic and aggregation over an expression tree | Fuzzy RELAX satisfaction degrees (min/max/1−x, shoulder functions); argmax over timestamps                                                |
| **C4 Hypothetical / what-if**               | Reasoning over states that are not the current one | Hypothetical satisfaction under tactic rule TR; planning over future states                                                               |
| **C5 Selection / optimisation / search**    | Ranking, choosing among alternatives               | ROSA's highest-priority configuration; CBR ranking that tries tactics one by one; the planner's satisficing search                        |

**P5. Matching formalisms to classes.** Use a fit table (✓ / partial / ✗). Expected pattern:
- **C1:** rule-based KBs do well (OWL, TypeDB, derived predicates).
- **C2:** works with CWA and negation-as-failure (TypeDB, PDDL). Hard with OWL, whose monotonic open world can't retract facts. ⚠️ Check how MROS resets function grounding statuses before you claim this.
- **C3:** a poor fit for rule languages. Each operator and case becomes its own rule, and min/max must be encoded through negation.
- **C4:** a single-state KB has to store hypothetical states as data. A planner gets this for free from state progression, which is arguably *why* PLANTA moved to PDDL.
- **C5:** handled outside the reasoner in every approach.

**P6. Case study: TypeDB in Tactical Retreat.** Give the symptom, then the mechanism for each class:
- **C2:** `measurement_latest` is an argmax written with negation (now commented out in `context_model.tql:63`), and `running` was derived from a missing `end_time`. Both are non-monotonic derivations over data that grows and changes constantly. TypeDB recomputes them at query time on every question, so the cost grows with the history. Fix: let the monitors assert these facts directly ("latest non-inferred", "Running no longer inferred").
- **C3:** fuzzy `and/or/not` and comparison rules grew into hundreds of lines.
- **C4:** `discover_hypothetical_req_fulfillment.tql` holds about 100 rule/function matches (my grep count; check the exact rule count before quoting it).
- **The general point:** you can write these problems in Datalog, but backward chaining over a volatile, single-state database is the wrong way to compute them. The end state was a procedural KB.

Optionally add a few numbers from your benchmark scripts (p50/p95 before and after), clearly labelled as engineering measurements.

**P7. Why ROSA didn't hit this, and the trade-off.**
- ROSA's questions are mostly C1, plus simple C2 threshold checks against a single current value. Its rule chains are short, and choosing a configuration (C5) already sits outside the rules.
- Trade-off: declarative rules are inspectable and extensible (you add a rule, not code), and the reasoner can *be* the analyze step. Procedural reasoning is faster and more expressive, but the logic now lives in the interpreter, so you lose declarativity and can't verify it as easily.
- Lesson: a hybrid design. Use the KB for storage and C1/C2, and dedicated solvers for C3–C5 (a planner, a fuzzy evaluator, search). This ties to your KR&R future-work bullet, which can then be sharpened.
- Close with C5 to lead into the optimal-vs-satisficing note.

## Guardrails
- **Reaction time vs reasoning cost.** You may state that BT reacts about 10× faster than ROSA (in the ROSA ledger). Don't say reasoning cost *causes* differences in mission performance. The PLANTA ledger forbids that inference.
- **Tactical Retreat's reaction-time ranking** (BT, TR, Metacontrol, ROSA) is still a paper-only result. Leave it out until the chapter is updated.
- **Don't claim TypeDB "can't" do C2–C4.** It can express them; the claim is about efficiency and fit for volatile, hypothetical workloads. TypeDB 3.x replaced rules with functions. If you mention that, cite it and say which version you used.

## Questions for you
1. **Which KB ran the Tactical Retreat evaluation runs?** The Xtext procedural one, or TypeDB for some of them? The paper says neither.
   - **Answered (author, 2026-12-14):** all of them used the procedural Xtext/EMF KB. TypeDB was removed from the paper.
2. **Do you want numbers in P6** (from `benchmark_queries.py`), or a qualitative account only?
3. **Is the five-class taxonomy at the right grain?** C2 and C3 could be merged into "non-monotonic and numeric reasoning over streams", and you could link it to the stream-reasoning literature (LARS, C-SPARQL).
4. **Is this a subsection with tables, or prose only?** A conclusion chapter can carry two compact tables. Without them, P2 and P5 get long.

Citations to consider (check each with `bib-check` before adding): the stratified-negation Datalog / DRed-style incremental view maintenance literature, Thiébaux et al. on PDDL axioms, stream reasoning, and the TypeDB 3 documentation on functions. Borgwardt et al. is already in the bib.

Once you've settled these, I can turn the plan into an approved passage contract and draft one paragraph at a time with `/write-to-intent`.
