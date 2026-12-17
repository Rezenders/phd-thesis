# Tactical Retreat implementation notes

Excerpt of the paper repo's `.agents/context/paper-model.md` (2026-11-05). Paths
point to the thesis copy of the code (2026-12-17); the repo there is a git clone, so
the TypeDB history (e.g. commit 6f310e0) can be read with `git -C`. Fallback:
`~/ros_workspaces/suave_rebetmc_ws/src/typedb_tactics/`. Updated 2026-12-14: the paper's results come
from the procedural (Xtext/EMF) knowledge base, and TypeDB is no longer part of the paper.

## Implementation References

Use implementation files as read-only ground truth when manuscript claims depend on them. Do not propose code changes during paper tasks.

| What to verify | Where to look |
|---|---|
| Runtime behavior of the knowledge base used for all paper results | `code_used_in_the_chapters/tactical_retreat/tactical_retreat/typedb_tactics/xtext_tactical_retreat_interface.py` (Python over Xtext/EMF models via JPype), `code_used_in_the_chapters/tactical_retreat/tactical_retreat/typedb_tactics/tactical_retreat_kb_xtext.py` (ROS 2 node) |
| Historical TypeDB knowledge base (not in the paper; engineering experience only) | `code_used_in_the_chapters/tactical_retreat/tactical_retreat/schemas/`, `code_used_in_the_chapters/tactical_retreat/tactical_retreat/typedb_tactics/typedb_tactical_retreat_interface.py` |
| Running example instances in the old TypeQL form | `code_used_in_the_chapters/tactical_retreat/tactical_retreat/schemas/relaxed/relaxed_paper_example.tql` |
| Design notes and module overview | `code_used_in_the_chapters/tactical_retreat/tactical_retreat/README.md`, `code_used_in_the_chapters/tactical_retreat/tactical_retreat/docs/agent-notes.md` |

## High-Risk Interfaces

The naming notes below were written against the TypeDB implementation. When verifying
behavior, check the procedural interface first.

- `applicable_tactic_rules` (paper) vs `applicable_tactics` (implementation); `tactic_rule_target_node` (paper) vs `tactic_target_node` (implementation). The paper intentionally uses the more descriptive names.
- `applicable_tactic_rules` selects rules whose target is the host node itself OR any node in `connected_nodes(host)`. The host-equality branch (`same_node(H,TN)`) is separate from reachability and easy to omit.
- `interface_hosts` covers three interface types: ActionServer, ServiceServer, and Publisher. Descriptions listing only two are incomplete.
- `InferenceRules` blocks are pedagogical Datalog, not TypeQL. Accepted abstractions: `node_running(N)` (abstracts `not end_time(N,_)`), two-argument `set_nodes_parameters(RA,N)` (schema relation has three roles), `resolution_action_of(VR,RA)` (abstracts the `resolution_action` role in `variant_resolution`), and pedagogical helpers `afferent_of`, `efferent_of`, `same_node`, `direct_neighbours`. Fact tables may be omitted when the predicate name is self-explanatory (e.g. `lifecycle_transition_allowed`). Do not flag these as divergences.

## Presentation conventions

Do not flag readability-oriented ROS/DSL name normalization as an implementation discrepancy unless it changes meaning or creates ambiguity:

- Generated `_slash_...` identifiers may be rendered as conventional ROS names with `/`.
- Compact examples may omit a redundant `_node` suffix, such as `/water_visibility_observer.diagnostics` for the `/water_visibility_observer_node` diagnostic source.
- Ordinary prose about "performing the action to search for the pipeline" can mean the managed mission behavior, rather than a ROS action server or a resolution action, when context is clear.
