#!/usr/bin/env python3
"""Prepare the JUDGe (NeurIPS 2026 workshop) build.

Unlike ``paper/acl/build_acl.py``, this does **not** generate the manuscript
from ``../main.tex``: the JUDGe paper is a 6-page rewrite the author writes by
hand in ``main_judge.tex``, working from the verbatim material in ``source/``.

What this script does before LaTeX runs:

  1. ``extract_source.py`` then ``--verify`` — re-carve ``source/`` from
     ``../main.tex`` (fails loudly if an anchor no longer matches), then assert
     every file is a verbatim slice. Regenerating rather than only checking is
     what makes the target build from scratch.
  2. ``../values.py`` drift check — every headline number, CI bracket, and
     Procedure 1 threshold must still occur in the manuscript source.
  3. writes ``values_generated.tex`` — the ``\\newcommand`` block the skeleton
     ``\\input``s, so no numeric literal is typed into ``main_judge.tex``.

Run from paper/judge/:  python3 build_judge.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
OUT = HERE / "values_generated.tex"

sys.path.insert(0, str(PAPER))
from values import HEADLINE, SUPPORTING, latex_macros  # noqa: E402


def run(label: str, argv: list[str]) -> None:
    print(f"[judge] {label}")
    r = subprocess.run(argv, cwd=HERE, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        sys.exit(f"[judge] FAILED: {label}")
    # keep the summary line, drop the per-value chatter
    tail = [ln for ln in r.stdout.strip().splitlines() if ln.strip()][-1:]
    for ln in tail:
        print(f"[judge]   {ln}")


ANON_FORBIDDEN = [
    "privacy_steering", "srianant", "github.com/srianant",
    "/Users/", "Ananthakrishnan", "Vizuara",
]



# Everything that reaches a reviewer. CC-21 widened this from main_judge.tex
# alone: the checklist is the likeliest place for an author URL to be pasted,
# and figure assets can carry build paths in their bytes.
#   * neurips_2026.tex excluded -- unmodified NeurIPS template, not in the build.
#   * source/*.tex excluded -- verbatim slices of the NON-anonymous ../main.tex,
#     never \input, so they never reach the PDF; scanning them would fail the
#     build on strings no reviewer can see.
ANON_TEX = ["main_judge.tex", "checklist.tex", "values_generated.tex"]
ANON_ASSETS = ["fig_pipeline_judge.pdf", "fig2_audit.pdf", "fig3_downstream.pdf"]

def anonymity_guard() -> None:
    """Fail the build if an identifying string reaches the review manuscript.

    JUDGe is double-blind. The repository is open source, so the real URL is
    correct for the camera-ready and *wrong* for the submission; this guard is
    what makes that distinction enforceable rather than remembered. Add the
    `final` option and drop the guard when de-anonymising.
    """
    failures = []
    for name in ANON_TEX:
        path = HERE / name
        if not path.exists():
            continue
        text = "\n".join(l for l in path.read_text().splitlines()
                         if not l.lstrip().startswith("%"))
        hits = [s for s in ANON_FORBIDDEN if s in text]
        if hits:
            failures.append(f"{name}: {hits}")

    figs = HERE.parent / "figures"
    for name in ANON_ASSETS:
        path = figs / name
        if not path.exists():
            continue
        raw = path.read_bytes()
        hits = [s for s in ANON_FORBIDDEN if s.encode() in raw]
        if hits:
            failures.append(f"figures/{name} (embedded in asset bytes): {hits}")

    if failures:
        sys.exit("[judge] ANONYMITY FAILURE:\n  " + "\n  ".join(failures) +
                 "\nThe review build must not identify the authors or the repo.")
    print(f"[judge] anonymity guard clean "
          f"({len(ANON_FORBIDDEN)} patterns x {len(ANON_TEX)} sources "
          f"+ {len(ANON_ASSETS)} figure assets)")


# --------------------------------------------------------------------------
# Extraction check (CC-32). Runs AFTER pdflatex, against the built PDF.
#
# Every other check in this repo verifies that a value has a source. This one
# verifies something no lint covered: that what a reader's tools extract from
# the page matches what the page renders. matplotlib's default Type 3 embedding
# ships glyph subsets with no ToUnicode map, so Figure 3's minus sign and kappa
# rendered correctly and extracted as nothing -- "Fleiss 0.128" instead of the
# signed value. A reviewer read the extracted text and filed it as a
# figure/table inconsistency.
#
# Note that Type 3 alone is not the defect: the \texttt{} bitmap fonts in this
# build are Type 3 and round-trip fine. The defect is a glyph that renders but
# does not extract, which is what this asserts against directly.
# --------------------------------------------------------------------------

PDF = HERE / "main_judge.pdf"

# Greek the JUDGe build prints, and every signed value in the values roster.
EXTRACT_GREEK = ["\u03ba", "\u03b1", "\u03c1", "\u03b4"]


def _signed_values() -> list[str]:
    """Signed numbers the paper typesets, taken from the values roster."""
    from values import ALL
    out = []
    for v in ALL.values():
        tex = v.tex.strip()
        if tex.startswith("-") and tex[1:2].isdigit():
            out.append(tex)
    return sorted(set(out))


def check_extraction() -> int:
    try:
        import pymupdf as fitz
    except ImportError:
        print("[judge] extraction check SKIPPED (pymupdf not installed)")
        return 0
    if not PDF.exists():
        sys.exit(f"[judge] extraction check: {PDF.name} missing -- run pdflatex first")

    doc = fitz.open(PDF)
    # normalise the typographic minus so extracted text compares to the roster
    text = "\n".join(doc[p].get_text() for p in range(len(doc))).replace("\u2212", "-")

    failures = []
    for g in EXTRACT_GREEK:
        if g not in text:
            failures.append(f"Greek {g!r} renders in the build but does not extract")
    for val in _signed_values():
        if val not in text:
            failures.append(f"signed value {val!r} does not extract from the PDF")

    # The figure assets get the root-cause check rather than the symptom one:
    # a font with no ToUnicode map cannot round-trip, whatever it happens to
    # render. Verified to flag the pre-fix fig3_downstream.pdf and to pass all
    # four current assets.
    #
    # Deliberately NOT applied to main_judge.pdf: TeX embeds \texttt{} as Type 3
    # bitmap fonts (F61, F238) that carry no ToUnicode and still extract
    # correctly through their built-in encoding. The paper is covered by the
    # token round-trip above, which is what a reader actually experiences.
    for name in ANON_ASSETS:
        for cand in (HERE.parent / "figures" / name, HERE / "figs" / name):
            if not cand.exists():
                continue
            asset = fitz.open(cand)
            for pno in range(len(asset)):
                for font in asset[pno].get_fonts(full=True):
                    if asset.xref_get_key(font[0], "ToUnicode")[0] == "null":
                        failures.append(
                            f"{name}: font {font[3]} ({font[2]}) has no ToUnicode "
                            f"map, so its glyphs render but cannot extract")
            break

    if failures:
        sys.exit("[judge] EXTRACTION FAILURE:\n  " + "\n  ".join(failures) +
                 "\nWhat the page shows and what a reader's tools see must agree.")
    print(f"[judge] extraction check clean "
          f"({len(EXTRACT_GREEK)} Greek + {len(_signed_values())} signed "
          f"values round-trip; {len(ANON_ASSETS)} figure assets)")
    return 0


def main() -> int:
    anonymity_guard()
    run("extracting source/ material from ../main.tex",
        [sys.executable, str(HERE / "extract_source.py")])
    run("verifying source/ extracts are verbatim slices of ../main.tex",
        [sys.executable, str(HERE / "extract_source.py"), "--verify"])
    run("checking shared numerics against ../main.tex",
        [sys.executable, str(PAPER / "values.py"), "--check"])

    OUT.write_text(latex_macros())
    print(f"[judge] wrote {OUT.name} "
          f"({len(HEADLINE)} headline + {len(SUPPORTING)} supporting values "
          f"+ 6 Procedure 1 thresholds)")
    return 0


if __name__ == "__main__":
    # --verify-pdf runs the post-LaTeX extraction check only; the canonical
    # order is: build_judge.py -> pdflatex/bibtex -> build_judge.py --verify-pdf
    if "--verify-pdf" in sys.argv:
        raise SystemExit(check_extraction())
    raise SystemExit(main())
