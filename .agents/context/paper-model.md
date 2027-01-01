# Paper Model

Authoritative thesis layout, build configuration, and implementation references.
Facts below were confirmed from repository evidence on 2026-11-05.

## LaTeX Configuration

- Build working directory: repository root.
- Entry point: `dissertation.tex` (class `dissertation.cls`, TU Delft template).
  `propositions.tex` (class `propositions.cls`) is a second, separate entry.
- TeX engine: LuaLaTeX (`latexmk -lualatex`). Fonts are bundled in `fonts/`.
- Bibliography: BibTeX, single database `dissertation.bib`, style
  `\bibliographystyle{unsrt}` in `dissertation.tex`. `dissertation.bst` is present
  but is not the selected style.
- Glossary/acronyms: `glossaries` via `makeglossaries -d <build dir> dissertation`
  (`glossary.tex`, `abbreviations.tex`).
- Chapters are `\include`d, so each chapter writes its `.aux` file into a
  subdirectory of the build directory. The Makefile creates these from the
  `\include` lines.
- Preamble/macros: `dissertation.tex` (shared macros such as `\entity`,
  `\relationship`, `\attribute`, `\runtime`, `\kw`, PDDL/TypeQL listing languages),
  `abbreviations.tex`, the PLANTA paper configuration `pddl/config/preamble.tex`,
  `pddl/config/macros.tex`, `pddl/navigation_experiment/plots/paper_support.tex`, and
  the Tactical Retreat configuration `tactical_retreat/config/preamble.tex`,
  `tactical_retreat/config/macros.tex`.
- Figures: `figs/` (thesis), plus per-chapter `suave/figures/`, `pddl/figures/`,
  `tactical_retreat/figures/`.
- Editorial material: none yet. `TODO` holds author reminders.
- Inactive sources (not built): `type/type.tex`, `ipa/ipadissertations_2018.tex`,
  `appendix-a/` (commented out in `dissertation.tex`).

## Validation Commands

The author's editor (VimTeX, `.nvim.lua`) compiles continuously into `build/`.
Agents must not build into, clean, or rely on `build/`, because concurrent
latexmk runs on one output directory corrupt each other's aux/log/PDF files.
Agents build into `build-agent/` by overriding the Makefile variable:

```bash
make BUILD=build-agent build-agent/dissertation.pdf    # agent thesis build (~20 s)
make BUILD=build-agent build-agent/propositions.pdf    # agent propositions build
chktex -q dissertation.tex                              # optional lint, no baseline yet
```

- Expected output: `build-agent/dissertation.pdf`, log `build-agent/dissertation.log`.
- `make`/`make all` and `make clean` act on `build/` and are author-only.
- `make all` also produces `build/dissertation_print.pdf` via Ghostscript.
- TeX Live is at `/usr/local/texlive/2026/bin/x86_64-linux`.
- Known benign warnings: `LaTeX Font Warning: Font shape ... undefined` for
  Inconsolata and Libertinus Math bold/italic shapes.
- No lint baseline has been established. Adopting one requires author approval.

## Chapter Map

| Order | File | Label | Role | Source of truth |
|---|---|---|---|---|
| front | `title/title.tex` | | Title page, committee | thesis |
| front | `summary/summary.tex` | | Summary + Samenvatting (placeholders) | thesis |
| front | `acks/acks.tex` | | Acknowledgements | thesis |
| 1 | `introduction/introduction.tex` | `introduction` | Motivation, research questions, contributions and outline | thesis |
| 2 | `suave/suave.tex` | `suave` | SUAVE exemplar paper | thesis copy (paper published) |
| 3 | `rosa/rosa.tex` | `rosa` | ROSA paper | thesis copy (paper accepted) |
| 4 | `pddl/pddl.tex` + `pddl/sections/*.tex` | `pddl` | PLANTA paper and its electronic supplement | paper repo (generated) |
| 5 | `tactical_retreat/tactical_retreat.tex` + `tactical_retreat/sections/*.tex` | `tactical_retreat` | Tactical Retreat paper (imported 2026-12-17) | thesis copy (frozen, thesis-owned) |
| 6 | `conclusion/conclusion.tex` | `conclusion` | Conclusion and future work | thesis |
| back | `cv/cv.tex`, `publications/publications.tex` | | CV and publication list | thesis |
| sep. | `propositions.tex` | | TU Delft propositions | thesis |

The directory name `pddl/` is historical: it holds PLANTA.

## Paper Chapters: Source of Truth and Sync

Each paper chapter states in a `\blfootnote` that it is a verbatim copy of the
paper. Edits to scientific content belong in the paper source, not the chapter.

### PLANTA (`pddl/`)

- Paper repo: `~/ros_workspaces/planta_ws/src/planta_paper_overleaf/` (entry `main-acm.tex`).
- Since 2026-11-09 the thesis copy is frozen and thesis-owned: `pddl/sections/`,
  `pddl/config/`, `pddl/figures/`, `pddl/tables/`, `pddl/navigation_experiment/` are
  no longer regenerated. **Do not run `pddl/sync_from_paper.py`**; it would overwrite
  thesis formatting work.
- **Formatting-only edits are allowed there** to fit the thesis template (tables,
  listings, equations, figures, floats, line breaks, LaTeX plumbing). Do not change
  content (wording, numbers, results, claims, equation meaning, citations, labels).
- Mechanical transformations the script applied when it last ran (still in place): asset paths prefixed with
  `pddl/`; every label/ref key prefixed with `planta:` (supplement labels become
  `planta:S-<key>`); citation keys renamed via `CITE_KEY_MAP` (e.g. `PlanSys2` to
  `plansys2`); supplement body written to `pddl/sections/supplement.tex`.
- `pddl/pddl.tex` holds the chapter title, abstract, footnote and `\input` list.
- Paper paths in `chapters/planta/` are already rewritten to thesis paths.

### Tactical Retreat (`tactical_retreat/`)

- Paper repo: `~/ros_workspaces/suave_rebetmc_ws/tactical_retreat_overleaf/` (entry `main_els_sc.tex`).
- PDF: `~/ros_workspaces/suave_rebetmc_ws/tactical_retreat_overleaf/build/tactical_retreat.pdf`.
- The paper is complete (methodology and results final, author 2026-12-14). It was
  imported on 2026-12-17 from the paper repo's HEAD (`f662103`) by the one-shot
  script `tactical_retreat/import_from_paper.py`. **Do not run the script again**;
  it would overwrite thesis formatting work.
- Like PLANTA, the copy is frozen and thesis-owned: `tactical_retreat/sections/`,
  `figures/`, `tables/`, `tikz/` and `config/` take **formatting-only edits** to fit
  the thesis template. Content changes go to the author.
- Mechanical transformations applied by the import: asset and `\input` paths
  prefixed with `tactical_retreat/`; every label/ref key prefixed with `tr:`
  (including `\svgfigure` labels, built as `tr:fig:<name>` in `config/macros.tex`);
  citation keys renamed via `CITE_KEY_MAP` to existing thesis keys; `\appendix`
  dropped, so the paper's appendix is the last section (`Elicited Uncertainties`);
  30 missing bib entries appended to `dissertation.bib`.
- `tactical_retreat/tactical_retreat.tex` holds the chapter title, abstract, footnote,
  `\input` list and the paper's Funding statement (unnumbered, last).
- `tactical_retreat/config/preamble.tex` and `macros.tex` are hand-adapted from the
  paper's `preamble.tex`/`macros.tex` (only what the chapter uses). The SVG class
  diagrams are the PDFs the paper's svg package had exported, so no
  `-shell-escape` is needed. `\textubuntu` uses the system Ubuntu font, with a
  sans-serif fallback.
- Pending items: `editorial/TODO_Tactical_Retreat.md`.
- All paper results use the procedural Xtext/EMF knowledge base. TypeDB was removed
  from the paper.

### SUAVE (`suave/`) and ROSA (`rosa/`)

- Chapter text lives in the thesis. The papers are published/accepted, so the
  thesis copy is authoritative. No paper repo is configured.
- The published text wins over the code (author decision 2026-11-06). The code in
  `code_used_in_the_chapters/` is context (see Implementation References).
- SUAVE depends on `\qa` from the generated `pddl/config/preamble.tex` (F-016).

## Implementation References

Code for every chapter is in `code_used_in_the_chapters/` (author, 2026-12-17).
Treat each copy as the version used in its chapter. The technical chapters are
final, so the code is context for agents: use it to check or explain how an
approach works, especially in framing chapters (introduction, conclusion). If
code and chapter text disagree, report it; never edit a chapter to match code.

- Read-only. Do not edit the code or propose code changes during thesis tasks.
- Each repo is a full git clone (`.git` inside), so `git -C <repo> log` works.
- The folder is in `.gitignore` (kept out of git and Overleaf). `.rgignore`
  re-includes it, so `rg` and Grep/Glob from the root search it (`.class`/`.jar`
  excluded). For thesis-only searches add `-g '!code_used_in_the_chapters'`.
- `AGENTS.md`, `CLAUDE.md`, `.claude/` and `.agents/` inside the repos are
  instructions for working on that code. They do not apply to thesis tasks.
- Fallback: the original workspaces under `~/ros_workspaces/` (paths in the
  chapter READMEs) hold the same repos, plus `rosa_3_ws` (later TypeDB 3 migration,
  postdates the ROSA paper) and the paper Overleaf repos.

All paths below are relative to `code_used_in_the_chapters/`.

| Chapter | Repo | What it holds |
|---|---|---|
| SUAVE | `suave/suave` | The exemplar (kas-lab/suave): managed subsystem, monitors, mission, experiment runner |
| SUAVE | `suave/bluerov2_ignition` | BlueROV2 Gazebo model |
| Metacontrol (SUAVE baseline; ROSA, PLANTA comparisons; conclusion) | `metacontrol/mc_mros_reasoner` | MROS reasoner: OWL KB, SWRL rules, Pellet call each cycle (`mros2_reasoner/mros2_reasoner/reasoner.py`) |
| Metacontrol | `metacontrol/mc_mdl_tomasys` | TOMASys meta-model in OWL |
| Metacontrol | `metacontrol/mros_ontology` | MROS ontologies |
| ROSA | `rosa/rosa` | ROSA framework (kas-lab/rosa): `rosa_kb` (TypeQL schema, rules, KB node), `rosa_monitor`, `rosa_plan` (configuration planner), `rosa_execute`, `rosa_task_planner_interfaces` (BT/PDDL) |
| ROSA | `rosa/ros_typedb` | ROS 2 / TypeDB bridge |
| ROSA | `rosa/suave_rosa` | ROSA applied to SUAVE (experiment setup) |
| PLANTA | `planta/owl_to_pddl` | OWL to PDDL translator (OWL TBox axioms to derived predicates) |
| PLANTA | `planta/pddl_tomasys` | PDDL-TOMASys ontology |
| PLANTA | `planta/plansys2` | PlanSys2 extended with derived predicates and existential preconditions |
| PLANTA | `planta/downward_ros` | Fast Downward ROS 2 package and PlanSys2 plugin |
| PLANTA | `planta/suave_planta` | PLANTA managing subsystem for SUAVE |
| PLANTA | `planta/navigation_planta` | AGV navigation scalability experiments and Cámara et al. comparison |
| Tactical Retreat | `tactical_retreat/tactical_retreat` | Knowledge base package `typedb_tactics` (kas-lab/typedb_tactics). Paper results: `typedb_tactics/xtext_tactical_retreat_interface.py`, `typedb_tactics/tactical_retreat_kb_xtext.py`. **Ignore** the `.tql` schemas, `typedb_tactical_retreat_interface.py` and their tests: abandoned TypeDB attempt, not part of the approach. Do not use or mention them unless the author asks about that attempt |
| Tactical Retreat | `tactical_retreat/tactical_retreat_models` | Ecore meta-models and Xtext DSL projects |
| Tactical Retreat | `tactical_retreat/adapt_x` | Xtext-based adaptation engine (jars) |
| Tactical Retreat | `tactical_retreat/aal` | AAL-ROS2: centralized architectural adaptation of ROS 2 nodes |
| Tactical Retreat | `tactical_retreat/rebet`, `rebet_monitors`, `rebet_frog` | ReBeT (BT nodes for reconfiguration), its monitors, Turtlebot application |
| Tactical Retreat | `tactical_retreat/ros_monitors` | Generic ROS 2 monitoring nodes |
| Tactical Retreat | `tactical_retreat/suave_rebetmc` | Tactical Retreat applied to SUAVE |
| Tactical Retreat | `tactical_retreat/sas_module_paper_replication` | Replication package: data and plots |
| Thesis experiment data | `data/` (thesis repo) | `*_experiment.csv`, `preprocess_data.py` |
