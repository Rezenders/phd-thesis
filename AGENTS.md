# AGENTS.md
<!-- scientific-writing-agent canonical-workflow -->

## Scientific-Writing Agent Workflow

This project uses `.agents/` as the canonical shared workflow layer:

- `.agents/agents/` contains reusable agent role instructions.
- `.agents/skills/` contains reusable manuscript workflows.
- `.agents/context/` contains project-specific scientific context and guardrails.

Harness-specific directories such as `.claude/` and `.pi/` are adapters only. Prefer generated mirrors rather than divergent hand-maintained copies, especially for Overleaf-compatible repositories where symlinks are not supported. Reviewer and critic agents diagnose only; the writer uses an author-approved passage contract, human-approved findings, and at most one targeted revision. Follow `.agents/latex-safe-editing.md` for protected constructs, minimal diffs, and validation of approved edits.

Prefer direct collaboration for routine manuscript work. When the author
requests delegation or an applicable skill calls for it, prefer the matching
role in `.agents/agents/` over a generic subagent, if the role is available.
Keep reviews diagnostic and obtain the author's approval before editing
manuscript files. If the role cannot be launched, follow the fallback in
`.agents/HARNESS.md`.

## PhD Thesis Rules

This repository is a PhD thesis (`dissertation.tex`) made of framing chapters and
four paper chapters. Start from `.agents/context/manuscript-context.md`.

- **Paper chapters are verbatim copies of papers.** Load `.agents/context/chapters/<name>/`
  for any task in a paper chapter. Diagnose freely, but scientific edits belong in
  the paper repository, not the thesis.
- **PLANTA files are thesis-owned, formatting-only** (`pddl/sections/`, `pddl/config/`,
  `pddl/figures/`, `pddl/tables/`, `pddl/navigation_experiment/`). They are no longer
  synced from the paper; do not run `pddl/sync_from_paper.py`. Edit them only to fit
  the thesis template (layout of tables, listings, equations, figures, floats; line
  breaks; LaTeX plumbing). Do not change content: wording, numbers, results, claims,
  equation meaning, citations, labels. Content changes go to the author first.
- **Tactical Retreat files are thesis-owned, formatting-only** (`tactical_retreat/sections/`,
  `tactical_retreat/config/`, `tactical_retreat/figures/`, `tactical_retreat/tables/`,
  `tactical_retreat/tikz/`). Imported once from the paper on 2026-12-17; do not run
  `tactical_retreat/import_from_paper.py` again. Same rules as for PLANTA.
- **Ignore the Tactical Retreat TypeDB code.** Tactical Retreat does not use TypeDB. Its
  knowledge base is procedural (Python over the Xtext/EMF runtime models). The leftover
  `.tql` schemas, `typedb_tactical_retreat_interface.py` and their tests in
  `code_used_in_the_chapters/tactical_retreat/tactical_retreat/` are an abandoned earlier
  attempt. Do not search, cite, compare against, or mention them, unless the author asks
  about that attempt. The package name `typedb_tactics` is only a legacy name.
- **Build into `build-agent/`, never `build/`.** The author's VimTeX owns `build/`.
  Use `make BUILD=build-agent build-agent/dissertation.pdf`. Do not run `make clean`.
- `\planta` means PLANTA everywhere in the thesis.
- **Chapter code is in `code_used_in_the_chapters/`** (read-only, git-ignored, one
  git clone per repo). The chapter-to-code map is in `.agents/context/paper-model.md`
  (Implementation References). Use it as context, never to edit a chapter. The
  `AGENTS.md`, `CLAUDE.md`, `.claude/` and `.agents/` files inside it belong to those
  code repos and do not apply to thesis tasks.
- Framing chapters must not summarize a chapter result more strongly than that
  chapter's `claim-ledger.md` and `do-not-say.md` allow.
- **Any wording you propose follows `.agents/context/style-preferences.md`.** This
  includes reviewer fix suggestions, not only edits. In particular, no semicolons and
  no em or en dashes in prose: use separate sentences or restructure.
