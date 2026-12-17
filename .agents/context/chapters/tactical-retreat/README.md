# Tactical Retreat chapter context

- Thesis chapter: `tactical_retreat/tactical_retreat.tex` (label `tactical_retreat`),
  with the paper's sections in `tactical_retreat/sections/`. Imported 2026-12-17 from
  the paper repo's HEAD (`f662103`); see the thesis `paper-model.md` for the import
  rules (thesis-owned, formatting-only; labels prefixed `tr:`).
- **Paper status (author, 2026-12-14): complete.** Methodology, evaluation and
  results are final. Treat the paper as the source of truth for what the chapter
  will contain. Do not ask the author to confirm Tactical Retreat content: read the
  paper source or PDF instead.
- Paper PDF: `~/ros_workspaces/suave_rebetmc_ws/tactical_retreat_overleaf/build/tactical_retreat.pdf`.
- Paper: "Tactical Retreat: Leveraging Runtime Models for Self-Adaptive Robotic Systems"
  (`\approachname` = Tactical Retreat), by Elvin Alberts, Gustavo Rezende Silva, Ilias
  Gerostathopoulos and Carlos Hernández Corbato, in preparation for an Elsevier journal.
- Paper repo (source of truth): `~/ros_workspaces/suave_rebetmc_ws/tactical_retreat_overleaf/`
  (entry `main_els_sc.tex`, job name `tactical_retreat`, sections in `sections/`).
- Implementation: `code_used_in_the_chapters/tactical_retreat/` (map in
  `../../paper-model.md`, Implementation References). The KB package `typedb_tactics`
  is in `code_used_in_the_chapters/tactical_retreat/tactical_retreat/` (fallback:
  `~/ros_workspaces/suave_rebetmc_ws/src/typedb_tactics/`). See
  `implementation-notes.md` for which files the paper's results come from.

## Knowledge base used in the paper (author, 2026-12-14)

- **All results in the paper were obtained with the procedural knowledge base**:
  Python code operating on the Xtext/EMF runtime models through JPype
  (`typedb_tactics/xtext_tactical_retreat_interface.py`,
  `typedb_tactics/tactical_retreat_kb_xtext.py`).
- **TypeDB was removed from the paper.** It appears only in related work (as ROSA's
  implementation) and in commented-out text. Do not describe the Tactical Retreat
  approach, implementation or evaluation as TypeDB-based.
- The earlier TypeDB/TypeQL rule-based knowledge base (schemas in `schemas/`,
  `typedb_tactical_retreat_interface.py`) is historical. The thesis may discuss it
  only as engineering experience (e.g. the KR\&R discussion in the conclusion), never
  as a result of the paper.

## Research questions (paper)

- RQ1: How can this work systematically integrate architecture-based self-adaptation
  into existing robotic systems through the use of runtime models?
- RQ2: How can the use of runtime models be leveraged to infer improved adaptation
  policies at runtime?

These differ from how `introduction/introduction.tex` describes the chapter
(see thesis `open-findings.md` F-003).

## Files (ported 2026-11-05)

- `terminology.md`: macros, notation, distinctions ("action" has three meanings, etc.).
- `implementation-notes.md`: implementation references, high-risk interfaces, accepted abstractions.
- `style-preferences.md`: the paper's preferences (also folded into the thesis-wide file).

Not ported: the paper repo's contributions, claim ledger, evaluation claims, and
do-not-say files are empty placeholders there. Its `open-findings.md` is paper-review
material. Until claim files exist here, take claim boundaries directly from the
paper text (`sections/evaluation.tex`, `sections/discussion.tex`), which is final.

## Integration notes

- Imported 2026-12-17 by `tactical_retreat/import_from_paper.py` (one-shot; do not
  re-run). The chapter is thesis-owned from then on: formatting-only edits.
- Paper macros actually used by the chapter (`\approachname`, `\numberofmodels`,
  `\ie`, `\eg`, `\etal`, `\svgfigure`, `\textubuntu`), the DSL listing languages and
  styles, `relaxbox` and the `uncertainty` float live in
  `tactical_retreat/config/preamble.tex` and `macros.tex`.
- No `-shell-escape` is needed: minted is not used by the chapter, and the SVG class
  diagrams are included as the PDFs the paper's svg package exported.
- Pending items: `editorial/TODO_Tactical_Retreat.md`.
