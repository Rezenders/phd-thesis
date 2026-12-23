I read the paragraphs against the chapter guardrails, `writing_plans/lessons_learned_krr.md`, `agents_dump/claude_reasoning_properties.md` and the Tactical Retreat code history. I haven't edited anything.

## The main problem: the TypeDB discussion is missing

Your opening paragraph (`conclusion/conclusion.tex:37`) promises to "use these classes to explain the difficulties encountered when using TypeDB for Tactical Retreat". No paragraph does that, and it's the part your red note calls a MUST. The closing paragraph even says Tactical Retreat "could have been implemented using TypeDB", as if it had never been tried. Your sources give you what you need to write it:

- **A concrete case from the code.** Commit `6f310e0` in the Tactical Retreat repo says: *"trying to make fetch applicable faster, making latest non-inferred helped a lot, but it is still a bit slow."* Finding the latest measurement means asking "no newer measurement exists", which depends on history and needs negation over all measurements. That is a reasoning class your problem list (`:46`) doesn't include.
- **A likely hard limit.** As far as I know, TypeDB 2.x rules can't do arithmetic or aggregation in the rule head. If so, satisfaction degrees (min/max/1−u) and similarity scores *cannot* be written as rules at all. That is a stronger claim than ":52" makes ("additional level of indirection without necessarily providing an advantage"). Please check this against the TypeDB version you used; the repo moved to `typedb2`. **My comments:** You can do basic arithmetic with typedb2 rules such as `+`, `-`, `*`, `/` . You cannot do min or max directly but you can workaround that with extra rules. But it doesnt really matter that it cannot be done in typedb2, it can be done in typedb3. Since this section is conceptual, it doesn't matter that the version we tried earlier was not able to do this. We are not discussing a failed implementation but rather possibilities. We should not write that we did this in typedb2 and failed.
- **A better list of reasoning classes.** `agents_dump/claude_reasoning_properties.md` already has one (monotone, volatile input, history-dependent, computing new values, multi-state, optimizing), with the usual literature names. The list in `:46` is coarser and leaves out the two classes that probably caused the TypeDB trouble: history-dependence and aggregation/arithmetic.

## Paragraph by paragraph

**Opening paragraph (`:37`)**
- "reuse comes from separating … rather than from a particular formalism" is a causal claim. Reusability was never measured (ROSA do-not-say), and the closing paragraph only says procedural code "does not necessarily compromise" the separation. Soften it to "suggests that reuse depends on…". **My comment** This paragraph doesn't say that ROSA is reusable, so it is not violating the "do-not-say" constraint. Also, the sentence starts with "indicates" which is as soft as "suggest".
- The roadmap promises a "resulting lesson". The closing paragraph gives one, but about combining several mechanisms, not about reuse. Align the two. **My comment** The promissed lesson is not saying there is a lesson about reuse. Furthermore, I agree this "lesson" is disconnected. Also, I dont want it to focus on the difficulties encountered when using TypeDB with Tactical Retreat, this is definetely not the goal of this subsection.

**Closed and open world (`:40`)**
- I agree with your red note: cut the "who writes the models" part (from "Finally, in all four approaches…"). The part on how knowledge is split into models has one real point: the six models must be kept consistent with each other. Keep it in one sentence or drop it. **My comments:** I removed the "who writes the models" part

- Your own notes contain an idea that is missing here. The monotonicity problem is handled in three different ways:
  - Metacontrol resets statuses procedurally.
  - TypeDB doesn't store inferred facts, so nothing needs retracting.
  - The PLANTA planner re-derives facts per state, and PlanSys2 re-evaluates them through the dependency graph.
  
  That is a sharper comparison than the closed-world/open-world contrast alone. **My comment:** Indeed, we are missing this information.
- "with PDDL, both are then merged" is a comma splice; use a semicolon. **My comment** I don't want semicolons to be used in the writing, add this information to the agent instructions
- "the Tactical Retreat DSLs are interpreted under the closed-world assumption" is loose. The DSLs have no logical semantics of their own; the procedural knowledge base treats absent elements as false.

**Where the reasoning runs (`:43`)**
- A possible rewording of the unclear sentence: *"Derived predicates are not stored as facts but are recomputed from the facts of each state, so the planner re-derives them for every state it explores during search."*
- Please check "re-evaluates only the derived predicates that depend on the predicates modified by an action". `pddl/sections/implementation.tex` describes a graph pruned *per plan*, so this may misstate the granularity.
- I share your doubt about the declarative/procedural split. Configuration selection is procedural in ROSA, and also in Metacontrol (an application-specific utility function, per the Tactical Retreat related work). The closing paragraph then argues for mixing the two anyway. A better closing sentence would say *which problems each approach hands to a reasoner*, which leads naturally into the next paragraph. The second distinction (current state vs. hypothetical states) is good; keep it.

**Classes of reasoning problems (`:46`)**
- "Deductive inference" doesn't separate anything, because all four approaches deduce. You mean deriving relations, possibly recursively, over a model graph.
- "Evaluation of expressions … ranges from evaluating Boolean conditions" blurs into the first class, since Boolean conditions are what rules do. The real dividing line is whether a problem computes new values (degrees, scores) or only combines existing facts.
- "Similarity-based reasoning" is really arithmetic plus ranking, i.e., an ordering or optimization problem.
- The last sentence is garbled: problems don't have "suitability for a mechanism". Suggestion: *"Which mechanism suits each problem can therefore be decided separately from the choice of formalism."*
- Add history-dependence (see above).

**When rules fit (`:49`)**
- "Some of these rules express non-monotonic inference" is the payoff of the monotonicity point in `:40`, but the two aren't linked. Say explicitly that SWRL can't express this, so Metacontrol works around it.
- "The suitability … therefore depends on…" doesn't follow from one example; put the general claim before the example.
- "could also be addressed through declarative rules": they *were* addressed that way, in the TypeDB version. Say so. That makes this paragraph the "what worked in TypeDB" half, and the expression-evaluation paragraph the "what didn't" half. **My comment:** Lets not say we did something in TypeDB for tactical retreat, the paper only reports the XText version, it would be weird to say we did something without any chapters supporting it.
- The paragraph lists only advantages. Your note asks for disadvantages too. Material you can use:
  - evaluation order and cost are hidden, so the slow "latest" query was hard to fix;
  - the PLANTA discussion notes that derived predicates limit which planners can be used and can't be combined with numeric fluents;
  - OWL→PDDL translation only works for a Horn fragment.

**Computing values (`:52`)**
- See the TypeDB-2 point above. If it holds, "could be encoded using declarative rules" is false for TypeDB, and "without necessarily providing an advantage" understates the problem.
- The last sentence ("semantics … remain independent of the applications…") is the reuse argument. It belongs in the closing paragraph.

**Feasibility vs. consequences (`:55`)**
- This is the strongest paragraph. Its last sentence (suitability also depends on the knowledge available) is a real insight; consider promoting it into the lesson.
- "select architectural configurations based on their feasibility and expected quality attributes" conflicts with `:43`, where ROSA picks the feasible configuration with the highest priority. Make them consistent.
- "modelling" (British spelling) is used here, but the rest of the section uses "modeled/modeling".

**Closing lesson (paragraph after `:55`)**
- Replace the counterfactual "could have been implemented using TypeDB" with what actually happened: TypeDB was tried, and the reasoning classes explain why it was dropped.
- Tie the ending back to the reuse claim in the opening paragraph, softened as suggested above.

**Suggested order for the rewrite:**
1. Opening paragraph.
2. Closed/open world plus how each approach handles monotonicity (trimmed).
3. Where the reasoning runs (rewritten around which problems each approach hands to a reasoner).
4. Classes of reasoning problems (revised list).
5. When rules fit.
6. Computing values, with the TypeDB experience.
7. Feasibility vs. consequences.
8. Lesson.

I can draft the TypeDB paragraph with the `write-to-intent` workflow. First you'd need to confirm the TypeDB version and whether "rules can't compute values" matches what you saw.
