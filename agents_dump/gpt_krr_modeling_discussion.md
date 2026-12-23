For instance, monotonicity is a semantic property of an inference relation, whereas input volatility is a characteristic of the data, history dependence concerns the information required to answer a question, and optimization describes a computational objective. These are all legitimate considerations, but treating them uniformly as properties of reasoning produces a somewhat artificial taxonomy.

I would instead organize the discussion around three questions:

- **Nature of the reasoning problem:** What does the managing subsystem need to determine or compute?
- **Semantic and computational characteristics:** What properties of the problem influence how it can be solved?
- **Suitability of the reasoning mechanism:** Which techniques are appropriate for solving that problem, considering expressiveness, computational efficiency, and implementation complexity?

This would provide a more rigorous foundation for the lesson you want to convey, without requiring you to propose a novel formal taxonomy of reasoning in self-adaptive systems.

There is also an important distinction worth establishing: symbolic reasoning and procedural computation are not mutually exclusive. A PDDL planner performs symbolic reasoning, while a procedural algorithm can implement logical inference. I think the more defensible central argument of your discussion is about the **suitability of general-purpose rule-based inference relative to specialized reasoning and computation mechanisms**, rather than the suitability of symbolic reasoning as a whole.

## 1. Reconsidering the proposed properties

I would not discard all six properties in the plan. Instead, I would reformulate them using established terminology from knowledge representation and reasoning, database theory, and automated planning.

| Original property | Proposed characterization | Recommendation |
|---|---|---|
| P1 — Monotone | Monotonicity of inference or query answering | Retain. |
| P2 — Volatile input | Reasoning over dynamic knowledge bases | Treat as a characteristic of the runtime workload rather than of the reasoning problem itself. |
| P3 — History-dependent | Temporal dependence; reasoning over data streams | Retain as a characterization of the information required. |
| P4 — Value-inventing | Domain preservation, arithmetic and function evaluation | Reformulate. Value invention is an established concept, but it is too narrow for your argument. |
| P5 — Multi-state | Reasoning about actions and change; projection | Replace with established terminology from automated planning. |
| P6 — Optimizing | Constraint satisfaction, search and optimization | Treat as a computational problem rather than a property. |

The original definitions in the plan are not necessarily incorrect as mathematical descriptions, but they do not constitute a consistent classification. 

### 1.1 Monotonicity

This is worth retaining because it has direct implications for reasoning in self-adaptive systems.

A query \(q\) is monotone if:

\[
D\subseteq D'
\implies q(D)\subseteq q(D')
\]

However, there are two different phenomena that should be distinguished:

- **Non-monotonic inference:** Adding information invalidates a previous conclusion.
- **Reasoning over changing knowledge:** Existing facts are removed or replaced as the system evolves.

Consider two examples.

\[
\begin{aligned}
\operatorname{unavailable}(f) \leftarrow {}&
\operatorname{requires}(f,c)\\
&\land \operatorname{failed}(c)
\end{aligned}
\]

This inference is monotone. The fact that the component may recover at runtime does not make the rule non-monotonic; recovery changes the input knowledge base by removing or replacing a fact.

Conversely:

\[
\begin{aligned}
\operatorname{feasible}(f) \leftarrow {}&
\operatorname{design}(f)\\
&\land \neg\operatorname{unavailable}(f)
\end{aligned}
\]

Under negation-as-failure semantics, this is non-monotonic: introducing a new failure can invalidate an inferred conclusion.

Both situations occur in the thesis. In particular, ROSA's status inference uses negated conditions, while Tactical Retreat explicitly derives the feasibility of resolutions by the absence of infeasible reconfigurations (Res2). 

The important lesson is that **dynamic knowledge does not necessarily require non-monotonic inference**, but certain adaptation questions do naturally involve non-monotonic queries.

### 1.2 Recursion and fixed-point computation

This is a formal characteristic that I would consider adding to the discussion.

Many knowledge representation formalisms are particularly suitable for expressing recursively defined relations. A canonical example is transitive closure:

\[
\begin{aligned}
\operatorname{reachable}(x,y)
&\leftarrow \operatorname{connected}(x,y)\\
\operatorname{reachable}(x,y)
&\leftarrow \operatorname{connected}(x,z)
\land\operatorname{reachable}(z,y)
\end{aligned}
\]

The reasoning engine computes the closure of the relation without requiring the developer to implement a traversal algorithm.

This is relevant to architectural dependencies, functional hierarchies, graph reachability, and propagation of failures across dependencies.

However, I would distinguish:

- **Non-recursive relational inference:** Deriving a status through a finite chain of dependencies between predicates.
- **Recursive relational inference:** Computing a relation whose definition depends, directly or indirectly, on itself.

ROSA's propagation of constraint, component, function design, function, and action statuses is an example of relational inference, but a chain of such dependencies does not necessarily constitute recursion. 

Recursion provides an additional argument in favor of declarative rule-based reasoning: it allows complex relational dependencies to be specified without prescribing how they are traversed.

### 1.3 Temporal dependence and incrementality

I would separate the temporal semantics of a reasoning problem from the computational strategy used to evaluate it.

Let \(s_t\) represent the current state and \(H_t\) the history of observations.

A state-dependent query has the form:

\[
q(s_t)
\]

A history-dependent query has the form:

\[
q(H_t)
\]

This distinction is legitimate, but does not by itself determine whether rule-based reasoning is suitable.

For example, retrieving the latest measurement from a history is different from evaluating a temporal requirement such as whether battery consumption has remained below a threshold for the past 30 seconds.

The former is fundamentally an ordered retrieval problem. The latter involves reasoning over a sequence of observations.

The relevant computational property is often whether a result can be **maintained incrementally**, instead of recomputed from scratch whenever the knowledge base changes:

\[
r_{t+1}=\operatorname{update}(r_t,\Delta D_t)
\]

This is an established subject in database theory under *incremental view maintenance* and in KR&R under *incremental reasoning*. There are also dedicated logic-based approaches to stream reasoning, such as LARS, which provides temporal and window operators. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0004370218307495?utm_source=chatgpt.com)

Therefore, the lesson from the latest-measurement problem in Tactical Retreat is not necessarily that symbolic reasoning is unsuitable for temporal information. Rather, repeatedly deriving the latest measurement from a growing collection of historical measurements was an inappropriate evaluation strategy for that particular workload.

### 1.4 Relational inference versus function evaluation

I think this is a particularly important distinction for the thesis.

Classical relational inference establishes whether a relation holds:

\[
D\cup\Pi\models p(x_1,\ldots,x_n)
\]

Function evaluation computes a result according to a function's semantics:

\[
y=f(x_1,\ldots,x_n)
\]

The distinction is not absolute: functions can be represented relationally, and logic programming languages can support arithmetic and function evaluation. Nevertheless, the distinction is useful when considering the suitability of particular languages and engines.

The plan's notion of *value invention* captures one aspect of this problem. In function-free Datalog, inferred facts are constructed over the available constants, whereas arithmetic extensions can introduce values that were not explicitly present in the input data.

But the more interesting issue in Tactical Retreat is **compositional evaluation**.

For example, its requirement evaluation defines:

\[
\begin{aligned}
u_t(\neg\phi)&=1-u_t(\phi)\\
u_t(\phi\land\psi)&=\min(u_t(\phi),u_t(\psi))\\
u_t(\phi\lor\psi)&=\max(u_t(\phi),u_t(\psi))
\end{aligned}
\]

These are naturally specified through structural recursion over an expression tree. A generic interpreter can implement the semantics of each expression type and recursively evaluate its operands.

Encoding the same computation using relational rules is possible with a sufficiently expressive language. However, doing so may introduce intermediate relations, arithmetic bindings, additional joins, and rules that are unnecessary in a functional or procedural implementation.

This provides a stronger argument than merely stating that the reasoning produces new numerical values.

It also explains why ordinary numerical comparisons, such as checking whether measured visibility is below a threshold in Metacontrol, remain well suited to rule-based inference. The presence of numbers is not itself the problem.

### 1.5 Reasoning about actions and change

Rather than *multi-state reasoning*, I would use the established KR&R terminology of **reasoning about actions and change**.

Within this field, two problems are particularly relevant.

**Projection:** Given an initial state and an action or sequence of actions, determine properties of the resulting state.

\[
s'=\gamma(s,a)
\]

\[
\gamma^*(s,\pi)\models\phi\;?
\]

**Planning:** Given an initial state and goal, find a sequence of actions whose execution satisfies the goal.

\[
\text{Find }\pi
\quad\text{such that}\quad
\gamma^*(s,\pi)\models G
\]

Projection evaluates the consequences of specified actions. Planning searches for actions that produce desired consequences.

Both are established problems in symbolic AI and can be expressed using declarative formalisms. [Cambridge University Press & Assessment](https://www.cambridge.org/core/books/abs/knowledge-representation-reasoning-and-declarative-problem-solving/reasoning-about-actions-and-planning-in-ansprolog/B7F870CECD23EA21285BC23026CD05AB?utm_source=chatgpt.com)

This terminology provides a direct connection between the difficulties encountered in the earlier implementation of Tactical Retreat and the motivation for using PDDL in PLANTA.

### 1.6 Constraint satisfaction, search and optimization

These should be distinguished from one another.

| Problem | Formal objective |
|---|---|
| Feasibility checking | Determine whether a given \(x\) satisfies constraints \(C\). |
| Constraint satisfaction | Find an \(x\) satisfying \(C\). |
| Optimization | Find a feasible \(x\) maximizing or minimizing an objective \(J(x)\). |
| Ranking | Order a collection of candidates according to a preference relation or scoring function. |

This distinction is particularly relevant to comparing ROSA with PLANTA.

Selecting the highest-priority feasible configuration from an explicitly enumerated collection is fundamentally different from searching a combinatorial space of task and reconfiguration sequences.

Both involve decision-making, but the latter requires a substantially different computational mechanism.

## 2. Proposed classification of runtime reasoning problems

Based on the previous distinctions, I would propose five classes of problems. These are not intended to form a mutually exclusive or exhaustive taxonomy of reasoning, but to characterize the computational problems encountered throughout the thesis.

| Class | Fundamental question | Formal characterization | Example |
|---|---|---|---|
| C1. Deductive inference | What follows from the available knowledge? | \(D\cup\Pi\models\phi\) | Propagation of component failures |
| C2. Data retrieval and aggregation | What information can be extracted or summarized from observations? | \(f(H_t)\) | Latest measurement, rolling windows |
| C3. Expression evaluation | What is the value of a model-defined expression? | \(\llbracket e\rrbracket_{s_t}\) | RELAX satisfaction degrees |
| C4. Projection | What would hold after applying an adaptation? | \(\gamma^*(s_t,\pi)\models\phi\) | Consequences of a configuration change |
| C5. Search and decision-making | Which adaptation or sequence of adaptations should be selected? | Find \(x\) satisfying \(C(x)\), possibly optimizing \(J(x)\) | Configuration selection, planning, case-based reasoning |

### C1. Deductive inference

I would merge the original classes *structural entailment* and *snapshot state derivation* into this class.

Both fundamentally involve deriving information from existing facts and rules. Whether those facts describe the static architecture or the current runtime state is a secondary characteristic.

Examples throughout the chapters include identifying functional dependencies, determining whether a constraint is violated, propagating component failures, determining whether an architectural configuration is feasible, and determining whether an action can be executed.

These problems are particularly well suited to declarative rules because the knowledge used to derive conclusions is naturally expressed in terms of relationships and conditions over those relationships.

For example, ROSA's rules capture how the unfeasibility of component configurations influences the statuses of components, function designs, functions, and ultimately actions. Those dependencies can be expressed independently of the application. 

The relevant characteristics within this class are monotonicity, recursion, negation, and the cost of maintaining inferred knowledge as facts change.

### C2. Data retrieval and aggregation

I would deliberately avoid calling this class *temporal reasoning*, because some of the problems encountered are not temporal reasoning in the logical sense.

For example:

\[
\operatorname{latest}(m)=
\underset{o\in H_m}{\arg\max}\;\operatorname{timestamp}(o)
\]

This is an ordered retrieval operation.

Other examples include:

\[
\operatorname{mean}_{w}(m,t)=
\frac{1}{|H_m^w|}
\sum_{o\in H_m^w}\operatorname{value}(o)
\]

This is a windowed aggregation operation.

Tactical Retreat explicitly supports retrieval of both current context values and historical values using timestamped measurements and rolling windows (Con1 and Con2). 

These problems are naturally addressed through database query operators, indexes, incremental computation, or stream processing mechanisms.

The important distinction is between using a database's native mechanisms for accessing information and encoding those mechanisms themselves using inference rules.

### C3. Expression evaluation

This class captures the evaluation of expressions whose structure and operands are specified by the models.

A generic formulation would be:

\[
\llbracket e\rrbracket_s \in V
\]

where \(e\) is an expression, \(s\) provides the bindings for its variables, and \(V\) is the domain of possible results.

Depending on the expression language:

\[
V=\{\top,\bot\},\quad
V=[0,1],\quad
V=\mathbb{R}
\]

This is broader than quantitative reasoning because it encompasses Boolean guards, arithmetic expressions, fuzzy satisfaction degrees, and similarity measures.

Tactical Retreat is the clearest example, particularly through:

- Req2: evaluation of RELAX expressions.
- Tac1: evaluation of tactic guards.
- Req3: computation of requirement similarity.
- Tac2.1: computation of distance to context-guard validity.

An important benefit of this classification is that it shows how a procedural implementation can still preserve formal semantics. The semantics of RELAX expressions are mathematically defined regardless of whether they are evaluated using TypeDB rules or a recursive Python function.

### C4. Projection

Projection concerns determining the consequences of a specified change to the modeled system state.

The input includes an action or modification, rather than only the currently observed state:

\[
q\big(\gamma(s,a)\big)
\]

Tactical Retreat's Var3 competency question provides a concrete example: determining which configuration changes are entailed by selecting a set of features. TacticalRetreat.pdf

PLANTA provides a more general example, where the resulting state of an action is determined through the application's action model, and architectural conditions can be evaluated in that state.

This class is worth keeping distinct from planning because evaluating a specified candidate adaptation does not necessarily require a planner. For a single deterministic modification, applying the modification to a temporary state and evaluating the relevant constraints may be sufficient.

### C5. Search and decision-making

This class encompasses problems in which an adaptation must be constructed or selected.

I would distinguish three subclasses:

| Subclass | Example from the thesis | Suitable technique |
|---|---|---|
| Selection from explicit alternatives | Metacontrol and ROSA configuration selection | Filtering, sorting, maximum selection |
| Combinatorial search | PLANTA's joint task and architectural planning | Automated planning, constraint solving |
| Similarity-based retrieval and selection | Tactical Retreat's case-based reasoning | Similarity metrics and ranking algorithms |

Case-based reasoning deserves explicit mention here. It is an established AI reasoning paradigm and is not reducible to deductive inference. Tactical Retreat combines similarity assessment, retrieval, ranking, experimentation and retention of experience.

I would not introduce an additional class exclusively for CBR unless you intend to discuss learning and knowledge acquisition in this subsection.

## 3. Mapping the classes to the thesis chapters

The following is how I would map the problems to the actual approaches, limiting the comparison primarily to adaptation reasoning.

| Reasoning problem | Metacontrol | ROSA | PLANTA | Tactical Retreat |
|---|---|---|---|---|
| Deductive inference | SWRL status rules | TypeDB status rules | Derived predicates | Procedural feasibility and status evaluation |
| Retrieval and aggregation | Current monitoring information | Current measurements | Current state facts | Current values and historical windows |
| Expression evaluation | Threshold comparisons | Constraint evaluation | Preconditions and comparisons | RELAX expressions, guards, similarity metrics |
| Projection | Limited explicit support | Limited explicit support | State transitions during planning | Feature-selection consequences |
| Search and selection | Highest-performance feasible design | Highest-priority feasible configuration | Joint task and configuration planning | Similarity-based tactic selection |

There are several particularly useful observations arising from this comparison.

**Metacontrol and ROSA** primarily rely on relational inference to determine the runtime status of the system, followed by selection from explicitly modeled alternatives. Their decision problems do not generally require reasoning about sequences of future architectural changes.

**PLANTA** retains relational inference but embeds it within a larger computational problem: planning over state transitions. Rather than replacing symbolic inference, it combines it with specialized symbolic search.

**Tactical Retreat** expands the range of computational problems considerably. Its knowledge base must support historical observations, expression evaluation, configuration constraint handling, similarity computations, and tactic selection. This provides a reasonable explanation for why a uniform rule-based implementation became less attractive.

One especially interesting comparison is configuration selection. In SUAVE, Metacontrol filters function designs according to measured visibility and selects the remaining design with the highest expected performance. SUAVE.pdf

PLANTA instead incorporates the selection criterion into its logical planning formulation. The highest-utility realizable function design is characterized by the absence of another realizable design with better utility. PLANTA.pdf

Thus, even selection and local optimization can be expressed declaratively when doing so serves a larger reasoning problem. The distinction is not what can be expressed using logic, but whether doing so is advantageous in a particular computational context.

## 4. Formal properties worth retaining alongside the classes

If you still want to explicitly characterize the reasoning problems through properties, I would use the following dimensions. Unlike the original P1–P6, they are not intended as binary properties that uniquely determine a class.

| Dimension | Possible characteristics | Implication |
|---|---|---|
| Inference semantics | Monotonic, non-monotonic | Determines how conclusions respond to additional knowledge. |
| Predicate dependencies | Recursive, non-recursive, stratified negation | Influences expressiveness and evaluation strategies. |
| Domain of computation | Relational, numerical, mixed | Influences the suitability of the representation language. |
| Temporal scope | Current state, observed history, projected states | Determines what knowledge must be represented or constructed. |
| Computational objective | Deduction, evaluation, satisfaction, search, optimization | Determines the nature of the required result. |
| Evaluation strategy | On-demand, materialized, incremental | Influences runtime computational efficiency. |

The last dimension characterizes the implementation rather than the problem itself, but I would include it in the discussion because it helps explain the actual engineering experience.

For example, Metacontrol's need to reset inferred statuses, ROSA's query-time inference, and PLANTA's selective re-evaluation of derived predicates are related to different strategies for maintaining conclusions under changing knowledge.

I would avoid assigning checkmarks to these dimensions for entire classes of problems. Deductive inference can be monotonic or non-monotonic, and expression evaluation can be incremental or non-incremental. There is no necessary one-to-one correspondence.

## 5. What lessons can actually be drawn from Tactical Retreat?

I see four distinct lessons that you could extract from the TypeDB implementation experience.

| Problem encountered | Underlying issue | Alternative mechanism |
|---|---|---|
| Inferring the latest measurement | Repeated evaluation over growing historical data | Indexed retrieval or incremental maintenance |
| Evaluating fuzzy satisfaction degrees | Encoding compositional functions through relational inference | Recursive expression interpreter |
| Evaluating hypothetical adaptations | Lack of native state-transition abstractions in the selected rule engine | Temporary state evaluation or action formalism |
| Ranking candidate tactics | Similarity computation and preference-based selection | Generic scoring and ranking algorithms |

These are stronger and more specific lessons than concluding that procedural reasoning is faster than symbolic reasoning.

There are also some claims in the plan that I would deliberately avoid:

- **Temporal reasoning is unsuitable for rule engines.** Stream reasoning provides counterexamples.
- **Rule-based inference is necessarily quadratic for finding the latest measurement.** This depends on indexing, query optimization and evaluation strategy.
- **Numerical computations require procedural code.** Numerous declarative languages support arithmetic and aggregation.
- **Hypothetical evaluation necessarily requires planning.** Projection and planning are different problems.
- **Optimization cannot be expressed through logical rules.** PLANTA itself provides a counterexample for local configuration preferences.

Furthermore, I would be careful when describing the initial Tactical Retreat implementation as *numeric planning*. Evaluating the hypothetical satisfaction of a requirement after applying a specified tactic is more accurately described as **projection combined with quantitative evaluation**. It becomes a numeric planning problem if the system must search for a sequence of actions with numerical effects to achieve a goal.

The initial TypeDB implementation is documented in your plan as engineering experience rather than as part of the published evaluation. Pasted text.txt Consequently, I would present it as evidence motivating the design decision, not as a systematic experimental demonstration that one reasoning paradigm outperforms another.

## 6. Relevant literature for grounding the discussion

You do not necessarily need to find an existing taxonomy encompassing all these problems. Instead, you can ground each category in its respective research field.

| Research area | Reference | Relevance |
|---|---|---|
| Knowledge representation and reasoning | Brachman and Levesque (2004), *Knowledge Representation and Reasoning* | Deduction, non-monotonic reasoning, reasoning about actions |
| Database theory | Abiteboul, Hull and Vianu (1995), *Foundations of Databases* | Relational queries, Datalog, recursion and query semantics |
| Incremental view maintenance | Gupta, Mumick and Subrahmanian (1993), *Maintaining Views Incrementally* | Maintaining query results under updates |
| Incremental rule-based reasoning | Motik et al. (2019), *Maintenance of Datalog Materialisations Revisited* | Alternatives to recomputing inferred knowledge |
| Stream reasoning | Beck, Dao-Tran and Eiter (2018), *LARS: A Logic-Based Framework for Analytic Reasoning over Streams* | Logical reasoning over dynamic and historical information |
| Automated planning | Ghallab, Nau and Traverso (2004), *Automated Planning: Theory and Practice* | State transitions, projection, planning and search |
| Case-based reasoning | Aamodt and Plaza (1994), *Case-Based Reasoning: Foundational Issues, Methodological Variations, and System Approaches* | Similarity-based reasoning and knowledge reuse |

In particular, three papers would be useful additions to your discussion:

**[Maintenance of Datalog Materialisations Revisited](https://www.sciencedirect.com/science/article/pii/S0004370218307495?utm_source=chatgpt.com)** — establishes that maintaining logical consequences incrementally is an alternative to recomputing them whenever the knowledge base changes.

**[LARS: A Logic-Based Framework for Analytic Reasoning over Streams](https://www.sciencedirect.com/science/article/pii/S0004370218301929?utm_source=chatgpt.com)** — provides an important counterpoint to the limitations encountered when processing historical measurements with TypeDB rules.

**[Maintaining Views Incrementally](https://ieeexplore.ieee.org/abstract/document/6275395?utm_source=chatgpt.com)** — provides the database-theoretical foundations for discussing incrementally maintained derived information.

These references ground individual concepts rather than establish the five-class classification proposed above.

## 7. How I would structure the remaining paragraphs

I would simplify the original paragraph plan into the following sequence:

| Paragraph | Purpose |
|---|---|
| P4 | Introduce the different classes of computational problems encountered in runtime adaptation. |
| P5 | Discuss deductive inference, why declarative rules are suitable, and the experience with Metacontrol and ROSA. |
| P6 | Discuss data retrieval and expression evaluation, using the TypeDB implementation of Tactical Retreat to explain the limitations encountered. |
| P7 | Discuss projection and search, contrasting the hypothetical reasoning attempted in Tactical Retreat with the planning formulation of PLANTA. |
| P8 | Discuss the implications for separation of concerns, reusability, and the selection of reasoning mechanisms. |

I would use only a small amount of mathematical notation in the actual chapter. The distinction between deduction, function evaluation, projection and search is sufficiently rigorous without introducing an extensive formal taxonomy.

## 8. The central lesson

Perhaps the most interesting conclusion that emerges from the four chapters is that there are three independent design decisions:

| Design decision | Question |
|---|---|
| Knowledge representation | How should application-specific knowledge be captured? |
| Reasoning semantics | How should conclusions, values or solutions be defined over that knowledge? |
| Computational mechanism | How should those conclusions, values or solutions be obtained efficiently? |

A declarative knowledge representation does not require a declarative inference engine. Similarly, a procedurally implemented reasoning mechanism does not require application-specific knowledge to be embedded in its implementation.

Tactical Retreat illustrates this through generic evaluation of model-defined expressions. PLANTA illustrates it through automatic transformation of architectural knowledge into a representation suitable for a specialized solver. ROSA illustrates it through the combination of relational inference and procedural configuration selection; its status dependencies are presented explicitly in Section 5.2 and Figure 3. ROSA.pdf

I would therefore formulate the overall lesson around two principles:

**Specialization of reasoning mechanisms.** Different computational problems arising in self-adaptation benefit from different reasoning mechanisms. Deductive inference, data aggregation, expression evaluation, projection and planning need not be implemented within a single reasoning formalism.

**Independence of knowledge representation and reasoning implementation.** The separation between application-specific adaptation knowledge and generic adaptation mechanisms can be preserved independently of whether the reasoning is implemented through declarative rules, procedural algorithms or specialized solvers.

The second principle is particularly significant for your thesis. It connects the engineering experience across the chapters without suggesting that abandoning a rule engine entails abandoning the knowledge-based approach itself.

My recommendation is to retain the five classes as a **characterization of runtime reasoning problems encountered in the thesis**, rather than present them as a novel formal taxonomy. The classification is my proposed synthesis of your chapters and established computational concepts; its boundaries are intentionally not mutually exclusive. Its suitability judgments are qualitative, since the papers do not provide controlled comparisons of alternative reasoning mechanisms for every individual problem.

# Plan for paragraphs 4-8

I would structure P4–P8 around the distinction between **knowledge representation, reasoning semantics, and computational mechanisms**, using the classes of reasoning problems to support the discussion rather than making the classification itself the main contribution.

The argumentative progression would be:

| Paragraph | Focus |
|---|---|
| P4 | Establish the three design questions and characterize the reasoning problems. |
| P5 | Discuss deductive inference and the suitability of rule-based reasoning. |
| P6 | Discuss data retrieval, aggregation, and expression evaluation through the Tactical Retreat experience. |
| P7 | Discuss projection, search, and decision-making, contrasting the different approaches. |
| P8 | Derive the implications for the design of reusable managing subsystems. |

## P4 — Characterizing the runtime reasoning problems

**Purpose:** Establish the conceptual framework for the remainder of the discussion.

- Distinguish three design decisions involved in developing knowledge-based managing subsystems:
  - **Knowledge representation:** how application-specific adaptation knowledge is represented.
  - **Reasoning semantics:** how conclusions, values, and solutions are defined over that knowledge.
  - **Computational mechanism:** how these conclusions, values, and solutions are obtained at runtime.
- Although these decisions influence each other, they do not necessarily determine one another.
- Identify the main computational problems encountered across the thesis:
  - **Deductive inference:** deriving facts from existing knowledge.
  - **Data retrieval and aggregation:** extracting and summarizing monitored information.
  - **Expression evaluation:** computing the value of model-defined expressions.
  - **Projection:** determining the consequences of actions or adaptations.
  - **Search and decision-making:** determining which adaptations or sequences of actions to perform.
- These problems have different semantic and computational characteristics, which influence the suitability of different reasoning mechanisms.
- The following paragraphs discuss these problems based on the experience gained throughout the thesis.

## P5 — Deductive inference

**Purpose:** Explain where declarative rule-based reasoning proved suitable and what semantic properties influence its suitability.

- A substantial part of adaptation reasoning consists of deriving information from relationships between elements of the knowledge models.
- Illustrate this with examples:
  - Metacontrol: propagation of errors through functional dependencies.
  - ROSA: propagation of statuses from constraints and components to functions and actions.
  - PLANTA: derivation of function design realizability and action requirements.
  - Tactical Retreat: determination of tactic applicability and resolution feasibility.
- These problems are naturally expressed through logical conditions and rules over relationships between model elements.
- Declarative rules allow developers to specify these dependencies without explicitly implementing the algorithms that evaluate them.
- Discuss characteristics that influence the suitability of a reasoning formalism:
  - Monotonicity and non-monotonicity.
  - Recursion and dependencies between predicates.
  - Open- and closed-world assumptions.
- Distinguish reasoning over changing facts from non-monotonic inference.
- Explain that frequently changing runtime knowledge does not inherently make declarative inference unsuitable, although it raises questions about how inferred knowledge is maintained.
- **Lesson:** Rule-based reasoning is particularly attractive when the semantics of the reasoning problem can be naturally expressed through logical relationships between model elements.

## P6 — Data retrieval, aggregation, and expression evaluation

**Purpose:** Explain why some computational problems encountered in Tactical Retreat were less conveniently addressed through the rule-based reasoning mechanisms previously used.

- Introduce the additional computational problems encountered during the development of Tactical Retreat.
- Discuss retrieving and aggregating monitored information:
  - Identifying the latest measurement from a growing collection of observations.
  - Retrieving measurements within a time window.
  - Distinguish deriving results repeatedly through rules from maintaining them incrementally.
  - Mention that ROSA already uses procedural mechanisms to maintain certain runtime information, such as the latest measurement.
- Discuss the initial attempt to implement these operations using TypeDB rules in Tactical Retreat and the performance difficulties encountered.
- Discuss expression evaluation:
  - Computing the satisfaction degree of RELAX requirements.
  - Evaluating expressions compositionally according to the semantics of their operators.
  - Computing similarity and distance metrics for case-based reasoning.
- Contrast relational inference with structural recursion over model-defined expressions.
  - Both can implement the same mathematical semantics.
  - A generic expression interpreter can express the computation more directly than an encoding into relational rules.
- Acknowledge that specialized declarative mechanisms for aggregation, stream reasoning, and numerical computation exist.
- **Lesson:** The suitability of an inference engine depends not only on whether a computation can be represented in its language, but also on how naturally and efficiently it can be evaluated.

## P7 — Projection, search, and decision-making

**Purpose:** Demonstrate how different decision problems motivate different computational mechanisms, and how deductive inference can be combined with them.

- Distinguish three problems:
  - Evaluating the feasibility of a given adaptation.
  - Projecting the consequences of a hypothetical adaptation.
  - Searching for an adaptation or sequence of adaptations that satisfies requirements.
- In Metacontrol and ROSA:
  - The reasoning mechanism determines which alternatives are feasible.
  - A relatively simple procedural mechanism selects an alternative according to performance estimations or priorities.
  - A general-purpose search mechanism is not necessarily needed for selecting among explicitly modeled alternatives.
- Discuss the hypothetical evaluation attempted during the development of Tactical Retreat:
  - Determining how applying a tactic would affect requirement satisfaction.
  - Combining hypothetical state changes with quantitative expression evaluation.
  - Difficulties representing and evaluating hypothetical states within the TypeDB-based implementation.
- Contrast this with PLANTA:
  - Actions and reconfigurations explicitly define state transitions.
  - Derived predicates express the architectural and functional relationships that hold within a state.
  - The planner combines state evaluation with search over possible sequences of actions.
  - The integration enables the same logical definitions to be evaluated over both actual and hypothetical states.
- Discuss Tactical Retreat's final case-based reasoning mechanism as another alternative:
  - Rather than predicting all consequences of candidate adaptations, it uses similarity-based ranking and evaluates their effectiveness through execution.
- **Lesson:** Deductive inference, projection, and search are complementary mechanisms. The appropriate combination depends on the structure of the adaptation problem and the available knowledge about the effects of adaptations.

## P8 — Implications for reusable managing subsystems

**Purpose:** Bring the discussion back to the three design decisions introduced in P4 and formulate the overarching lesson.

- Reflect on the progression across the thesis:
  - Metacontrol and ROSA use general-purpose rule engines combined with procedural mechanisms.
  - PLANTA integrates logical inference into automated planning.
  - Tactical Retreat implements reasoning through specialized algorithms operating over runtime models.
- Distinguish the declarative representation of knowledge from the implementation of the mechanisms that reason over it.
- A declarative knowledge representation does not necessarily require a general-purpose declarative reasoner.
- Conversely, a procedural reasoning mechanism does not necessarily require application-specific adaptation knowledge to be hard-coded.
- The separation of concerns that enables reuse can be preserved when:
  - Application-specific knowledge is captured in models conforming to shared meta-models.
  - Reasoning semantics are defined independently of particular applications.
  - Computational mechanisms operate generically over those models.
- A managing subsystem could combine multiple reasoning mechanisms, each addressing a particular computational problem while sharing the same conceptual knowledge model.
- PLANTA's model transformation and Tactical Retreat's generic expression evaluation illustrate two ways of achieving this separation.
- **Overarching lesson:** Rather than selecting a knowledge representation formalism and attempting to perform all runtime computations within it, the design of managing subsystems should consider knowledge representation, reasoning semantics, and computational mechanisms as distinct but interrelated decisions.

---

I would make **P8 the main intellectual outcome of this discussion**. P4–P7 provide the conceptual foundations and engineering evidence supporting it.

I would also avoid presenting the five problem classes as a formal taxonomy or making universal claims about their computational efficiency. Their role is to provide a structured comparison of the problems encountered in the thesis. The abandoned TypeDB implementation should be discussed as development experience, rather than as a controlled experimental comparison of reasoning mechanisms.
