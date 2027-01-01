# KRR discussion in `conclusion/conclusion.tex`

## Author-approved intent

Compare the approaches by asking what needs to be reasoned about, what that reasoning requires, and how well different knowledge representation and reasoning (KRR) approaches support those requirements. Explain when a particular capability is needed and when a mechanism is suitable. Do not infer necessity from the mechanism a chapter happens to employ.

Use three considerations when assessing suitability:

1. **Nature of the reasoning problem.** What must the managing subsystem determine? Examples include inferring the status of a model element, computing a satisfaction degree, comparing alternatives, and finding a plan.
2. **Required reasoning capabilities.** Which properties of the problem give rise to which requirements? Consider negation as failure, revising conclusions as inputs change, evaluating complex expressions, and reasoning over hypothetical states. Distinguish what the system must support from what an individual reasoner must provide.
3. **Available knowledge.** Which dependencies, preferences, action effects, or previous experiences are known and explicitly represented? Explain how this affects what can be inferred or predicted and which mechanisms are suitable.

## Revision of inferred facts

The author confirmed that Metacontrol explicitly resets **all inferred facts** before invoking its ontological reasoner again, not just statuses that no longer hold. This reset occurs between reasoning cycles, not during inference.

## Earlier TypeDB prototype of Tactical Retreat

The author initially used TypeDB schemas and inference rules to implement much of the reasoning in an earlier prototype, including logical and fuzzy expression evaluation and the computation of current and hypothetical requirement satisfaction degrees. The prototype worked, but the author found the rules difficult to maintain and observed slow execution. The author suspects that negation over inferred values contributed to the runtime overhead. Profiling has not established this cause.

Treat the prototype as engineering experience only. The Tactical Retreat chapter evaluates the procedural implementation, not the TypeDB prototype. Follow `AGENTS.md` when consulting historical code.

## Recursive aggregation and stratification (P8)

P8 builds on P7 by asking how the reasoning mechanism supports **aggregation combined with recursion**. Do not generalize the limitations of this encoding to arithmetic, aggregation, recursion, or declarative rules in general.

- The prototype used negation as failure to infer a minimum or maximum. An operand's satisfaction degree qualified if no other operand had a smaller or greater degree, respectively.
- Under this encoding, arbitrary nesting of conjunctions and disjunctions would introduce cycles involving negation between the inference rules, even when each individual expression tree is acyclic.
- **The author confirmed that the prototype deliberately restricted logical expressions to conjunctive normal form (CNF) to avoid recursion through negation and keep the rules stratified.** A disjunction could be an operand of a conjunction, but not vice versa. This restricted how expressions were represented. Do not imply that CNF was the only solution or that it necessarily reduced expressiveness.
- A procedural evaluator can use the structure of each expression tree to determine the evaluation order without imposing the same restriction. The operator semantics remain independent of the application-specific expressions.

The representational restriction motivates the comparison without a runtime benchmark. No quantitative performance comparison was established. The author deliberately omitted requirement similarity and hypothetical requirement satisfaction from P8 to keep the focus on recursive aggregation. See `agents_dump/hypothetical_fulfillment_discussion.md` for the separate discussion of hypothetical evaluation.

Implementation references relative to `code_used_in_the_chapters/tactical_retreat/tactical_retreat/`:

- `schemas/logical_expressions/logical_expression.tql:17-54`: permitted nesting of logical operators.
- `schemas/logical_expressions/fuzzy_expression.tql:95-134` and `:298-324`: permitted nesting of fuzzy operators and rules for maximum and minimum.
- `schemas/relaxed/relaxed_model.tql:245-295`: analogous aggregation rules for RELAX expressions and requirements.
- `schemas/discover_hypothetical_req_fulfillment/discover_hypothetical_req_fulfillment.tql:23-52`: explicit rationale for stratifying the impact relation subtypes in the hypothetical evaluation.
- `typedb_tactics/fuzzy/fuzzy_expressions.py:126-163`: procedural evaluation of complement, minimum, and maximum.

## Guidance for developing the argument

Use P4 to introduce the problems and motivate the comparison. Develop the implications in the following paragraphs. The aim is not an exhaustive taxonomy of reasoning techniques. Representation and reasoning are related but distinct design decisions.

For planning, distinguish finding a plan from the ability to reason about action effects and subsequent applicability. There is no need to label the latter “projection” or equate planning with search. To illustrate the role of available knowledge, contrast reasoning from modeled action effects in PLANTA with identifying candidate tactics by similarity and evaluating their effectiveness through execution in Tactical Retreat.
