#!/usr/bin/env python3
r"""Import the Tactical Retreat paper sources into this chapter (tactical_retreat/).

One-shot import, run on 2026-12-17 from the paper repository's HEAD. After the
import the copy is thesis-owned, like the PLANTA chapter: only formatting edits
that fit the thesis template are allowed, and content changes go to the author.
Re-running this script overwrites tactical_retreat/sections/, figures/, tables/
and tikz/, so do not run it again once the copy has been formatted.

The script copies the sections used by main_els_sc.tex and the assets they use,
and applies only mechanical, non-textual transformations:

  1. Asset and \input paths are rewritten to tactical_retreat/..., because the
     thesis compiles from its own root. Files the paper keeps at its root
     (tr_process.tex, competency_questions.tex) go to sections/, ndt_fm.tex to
     figures/.
  2. \svgfigure{svgs/<name>.svg} points to the PDF that the svg package had
     already exported (svg-inkscape/<name>_svg-raw.pdf, inkscapelatex=false),
     copied to figures/<name>.pdf, so the thesis needs neither Inkscape nor
     -shell-escape.
  3. Every label and cross-reference key is prefixed with "tr:".
  4. Citation keys in CITE_KEY_MAP are renamed to the key that dissertation.bib
     already uses for the same reference.
  5. The \appendix line is dropped: the appendix becomes the last section of
     the chapter, as for the PLANTA supplement.
  6. Bibliography entries cited in active (uncommented) text and missing from
     dissertation.bib are appended to it from the paper's full_references.bib.

The chapter wrapper tactical_retreat.tex and config/ (adapted from the paper's
preamble.tex and macros.tex) are written by hand and not touched here.

Usage: python3 tactical_retreat/import_from_paper.py [PAPER_DIR]
"""

import re
import shutil
import sys
from pathlib import Path

DEFAULT_PAPER = Path.home() / "ros_workspaces/suave_rebetmc_ws/tactical_retreat_overleaf"
CHAPTER = Path(__file__).resolve().parent
THESIS = CHAPTER.parent
PREFIX_DIR = "tactical_retreat"
LABEL_PREFIX = "tr:"

# paper file -> chapter file (relative paths)
SECTIONS = [
    "introduction", "background", "approach", "approach-metamodels",
    "approach-cbr", "approach-process", "evaluation", "discussion",
    "related-work", "conclusion", "appendix",
]
TEX_FILES = {f"sections/{s}.tex": f"sections/{s}.tex" for s in SECTIONS}
TEX_FILES.update({
    "tr_process.tex": "sections/tr_process.tex",
    "competency_questions.tex": "sections/competency_questions.tex",
    "ndt_fm.tex": "figures/ndt_fm.tex",
    "tables/suave_results.tex": "tables/suave_results.tex",
    "tikz/suave_feature_model/suave_feature_model.tex": "tikz/suave_feature_model/suave_feature_model.tex",
    # forest styles, loaded from config/preamble.tex
    "tikz/fm/fm_tikz.tex": "tikz/fm/fm_tikz.tex",
    "figures/partialnav2fm/head.tex": "figures/partialnav2fm/head.tex",
})
FIGURES = [
    "TRPattern.pdf", "TR_Process_diagram.pdf", "suave_representative_run.pdf",
    "5.pdf", "repreval2baseline.pdf", "repreval2sas.pdf", "repreval2cbr.pdf",
]
SVG_FIGURES = [
    "sys_class_diagram", "ros_class_diagram", "var_class_diagram",
    "res_class_diagram", "con_class_diagram", "req_class_diagram",
    "tac_class_diagram_compact",
]
MANAGED = ["sections", "figures", "tables", "tikz"]

# Paper citation keys that dissertation.bib already holds under another key.
CITE_KEY_MAP = {
    "alberts2025software": "ALBERTS2025112258",
    "camara2020software": "CAMARASoftwareArchitectureTask2020",
    "cheng2020ac": "ACROS",
    "gherardi2015rra": "rra_nico",
    "MAPEbirth": "kepharTheVision2003",
    "SUAVE": "suave",
    "weyns2013patterns": "weyns_patterns_2013",
    # same key, different work: the paper's "typeql" is Dorn and Pribadi's
    # "Type Theory as a Unifying Paradigm for Modern Databases" (only cited in
    # commented-out text)
    "typeql": "dorn2023type",
}

REF_CMDS = (
    "label|ref|Cref|cref|Crefrange|crefrange|autoref|eqref|pageref|nameref|"
    "subref|cpageref|Cpageref|labelcref|namecref|nameCref|vref|Vref"
)
REF_RE = re.compile(r"\\(" + REF_CMDS + r")(\*?)\{([^{}]*)\}")
RANGE_RE = re.compile(r"\\([cC]refrange|[cC]pagerefrange)(\*?)\{([^{}]*)\}\{([^{}]*)\}")
LST_OPTS_RE = re.compile(r"\\(?:begin\{lstlisting\}|lstinputlisting)\[[^\]]*\]")
LST_LABEL_RE = re.compile(r"(\blabel=)(\{[^{}]*\}|[^,\]\s]+)")
CITE_RE = re.compile(r"(\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{)([^{}]*)\}")
PATH_RE = re.compile(r"\{(\s*)(figures|tables|tikz|sections)/")
SVG_RE = re.compile(r"\\svgfigure\{svgs/([^{}]+)\.svg\}")
ROOT_INPUTS = {
    "tr_process.tex": "sections/tr_process",
    "tr_process": "sections/tr_process",
    "competency_questions": "sections/competency_questions",
    "competency_questions.tex": "sections/competency_questions",
    "ndt_fm": "figures/ndt_fm",
    "ndt_fm.tex": "figures/ndt_fm",
}
ROOT_INPUT_RE = re.compile(r"\\input\{(" + "|".join(re.escape(k) for k in ROOT_INPUTS) + r")\}")


def prefix_key(key: str) -> str:
    key = key.strip()
    if not key or key.startswith(LABEL_PREFIX):
        return key
    return LABEL_PREFIX + key


def rewrite_labels(text: str) -> str:
    def keys(arg: str) -> str:
        return ",".join(prefix_key(k) for k in arg.split(","))

    text = REF_RE.sub(lambda m: f"\\{m.group(1)}{m.group(2)}{{{keys(m.group(3))}}}", text)
    text = RANGE_RE.sub(
        lambda m: f"\\{m.group(1)}{m.group(2)}{{{keys(m.group(3))}}}{{{keys(m.group(4))}}}",
        text,
    )

    # label=... inside lstlisting options, which may span several lines
    def sub(m):
        val = m.group(2)
        if val.startswith("{"):
            return f"{m.group(1)}{{{prefix_key(val[1:-1])}}}"
        return m.group(1) + prefix_key(val)

    return LST_OPTS_RE.sub(lambda m: LST_LABEL_RE.sub(sub, m.group(0)), text)


def rewrite_paths(text: str) -> str:
    text = SVG_RE.sub(lambda m: f"\\svgfigure{{{PREFIX_DIR}/figures/{m.group(1)}.pdf}}", text)
    text = ROOT_INPUT_RE.sub(lambda m: f"\\input{{{PREFIX_DIR}/{ROOT_INPUTS[m.group(1)]}}}", text)
    text = PATH_RE.sub(lambda m: f"{{{m.group(1)}{PREFIX_DIR}/{m.group(2)}/", text)
    return text


def rewrite_cites(text: str) -> str:
    def sub(m):
        keys = [CITE_KEY_MAP.get(k.strip()) or k.strip() for k in m.group(2).split(",")]
        return m.group(1) + ",".join(keys) + "}"

    return CITE_RE.sub(sub, text)


def transform(text: str, name: str) -> str:
    text = text.replace("% !TEX root = ../main_els_sc.tex", "% !TEX root = ../../dissertation.tex")
    if name == "sections/appendix.tex":
        text = re.sub(r"^\\appendix[ \t]*\n", "", text, count=1, flags=re.M)
    text = rewrite_paths(text)
    text = rewrite_cites(text)
    text = rewrite_labels(text)
    return text


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


def bib_entries(text: str) -> dict[str, str]:
    """Map each key to its raw entry text (brace-matched)."""
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        if m.group(1).lower() in ("string", "comment", "preamble"):
            continue
        depth, i = 0, text.index("{", m.start())
        for j in range(i, len(text)):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    entries[m.group(2)] = text[m.start(): j + 1]
                    break
    return entries


def append_bib(paper: Path, chapter_tex: list) -> list:
    cited = set()
    for text in chapter_tex:
        for m in CITE_RE.finditer(strip_comments(text)):
            cited.update(k.strip() for k in m.group(2).split(",") if k.strip())
    bib_path = THESIS / "dissertation.bib"
    thesis_bib = bib_path.read_text(encoding="utf-8")
    have = {k.lower() for k in bib_entries(thesis_bib)}
    paper_bib = bib_entries((paper / "full_references.bib").read_text(encoding="utf-8"))
    missing = sorted(k for k in cited if k.lower() not in have)
    unknown = [k for k in missing if k not in paper_bib]
    if unknown:
        sys.exit(f"cited keys found in neither bibliography: {unknown}")
    if missing:
        block = "\n\n% Tactical Retreat chapter: entries imported from the paper's\n"
        block += "% full_references.bib by tactical_retreat/import_from_paper.py\n\n"
        block += "\n\n".join(paper_bib[k] for k in missing) + "\n"
        bib_path.write_text(thesis_bib.rstrip("\n") + "\n" + block, encoding="utf-8")
    return missing


def main() -> None:
    paper = (Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PAPER).resolve()
    if not (paper / "main_els_sc.tex").exists():
        sys.exit(f"{paper} does not look like the Tactical Retreat paper repository")

    for d in MANAGED:
        shutil.rmtree(CHAPTER / d, ignore_errors=True)

    written = []
    for src, dst in TEX_FILES.items():
        out = CHAPTER / dst
        out.parent.mkdir(parents=True, exist_ok=True)
        text = transform((paper / src).read_text(encoding="utf-8"), dst)
        out.write_text(text, encoding="utf-8")
        written.append(text)

    (CHAPTER / "figures").mkdir(exist_ok=True)
    for f in FIGURES:
        shutil.copy2(paper / "figures" / f, CHAPTER / "figures" / f)
    for name in SVG_FIGURES:
        shutil.copy2(paper / "svg-inkscape" / f"{name}_svg-raw.pdf", CHAPTER / "figures" / f"{name}.pdf")

    added = append_bib(paper, written)
    print(f"imported {len(TEX_FILES)} TeX files, {len(FIGURES) + len(SVG_FIGURES)} figures")
    print(f"appended {len(added)} bibliography entries: {', '.join(added)}")


if __name__ == "__main__":
    main()
