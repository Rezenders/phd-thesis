# TODO: Tactical Retreat chapter

Imported on 2026-12-17 from the paper repository's HEAD (`f662103`) into
`tactical_retreat/` by `tactical_retreat/import_from_paper.py` (one-shot; do not
re-run it). The chapter is thesis-owned from now on: formatting-only edits.

## Needs your input

1. **Footnote citation.** `tactical_retreat/tactical_retreat.tex:19` has an empty
   `\cite{}` (biber warns "Citation '' undefined"). Add a bib entry for the paper
   and put its key there.
2. **"Objective.We" in the abstract.** The paper source has `\textit{Objective}.%`, and
   the `%` eats the space, so both the paper PDF and the chapter print
   "Objective.We aim…". The other abstract headings (Context, Method, Results,
   Conclusion) have their space. Fix in the paper (and here) if you agree.
3. **Paper changes after the import.** If the paper changes again, port the changes
   by hand. Re-running the import script would overwrite the thesis formatting.

## Formatting decisions taken during the import (check them in the PDF)

4. **Listings stay on `listings`** (your decision), so the DSL listings look
   different from the piton listings in the other chapters. Their style
   (`eclipseStyle`) has `breaklines` turned on because some lines are wider than the
   thesis text width. Check the wrapped lines in Listings 5.1 and 5.4.
5. **SUAVE results table (Table 5.8).** The column headers are split over two lines
   with `\makecell` so the table fits the text width.
6. **Equations are centred.** The paper uses the `fleqn` class option (left-aligned
   equations). The thesis centres them. `\mathindent` is defined as 2.5em for the
   manual indents in the Relax Requirement box.
7. **`\mathbbm{I}`** (indicator function in the requirement-similarity equation) is
   typeset with the unicode-math double-struck alphabet. bbm's Metafont font would
   only give bitmap fonts.
8. **`\textubuntu`** (meta-model entity names) uses the system-wide Ubuntu font. The
   paper bundles static Ubuntu .ttf files for XeLaTeX, but they make LuaTeX fail when
   it writes the PDF. Where Ubuntu is not installed (e.g. Overleaf), it falls back to
   the thesis sans-serif font.
9. **Class diagrams** are the PDFs that the paper's svg package had exported
   (`svg-inkscape/*_svg-raw.pdf`, `inkscapelatex=false`). The drawing is the same and
   no `-shell-escape` is needed.
10. **Dropped Elsevier front matter:** highlights, keywords, CRediT statement,
    author affiliations and `\maketitle`. The Funding statement is kept as the
    chapter's last, unnumbered section, after the appendix ("Elicited
    Uncertainties", now Section 5.8).
11. **Float placement** is still the paper's (mostly default or `[!htb]`). The
    general TODO says to move floats to `[tbp]`. Not done here.

## Bibliography

12. Paper keys mapped to existing thesis entries: `alberts2025software` →
    `ALBERTS2025112258`, `camara2020software` → `CAMARASoftwareArchitectureTask2020`,
    `cheng2020ac` → `ACROS`, `gherardi2015rra` → `rra_nico`, `MAPEbirth` →
    `kepharTheVision2003`, `SUAVE` → `suave`, `weyns2013patterns` →
    `weyns_patterns_2013`. The paper's `typeql` is Dorn and Pribadi's type-theory
    paper (the thesis's `typeql` is a different paper), so it maps to `dorn2023type`.
    It is only cited in commented-out text.
13. 30 entries were appended verbatim from the paper's `full_references.bib` (block
    at the end of `dissertation.bib`). Two fixes: the `shorthand` fields of `D6.1`
    and `riskawareness` were removed (biblatex printed "[D6.1]"/"[D3.5]" instead of
    numbers), and `Metzger2024`'s `month={Apr}` became `month=apr`. The entries were
    not normalised or checked against Crossref/DBLP. Run a bib check before
    submission.

## Leftovers kept verbatim

14. About 450 lines of commented-out text are kept from the paper sources,
    including old TypeDB/TypeQL material and reviewer notes such as `% \gustavo{…}`.
    They do not print. Strip them if you want a cleaner source.
15. F-003 (the introduction's description of this chapter) is still open; you plan
    to handle it with the introduction.
