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


def anonymity_guard() -> None:
    """Fail the build if an identifying string reaches the review manuscript.

    JUDGe is double-blind. The repository is open source, so the real URL is
    correct for the camera-ready and *wrong* for the submission; this guard is
    what makes that distinction enforceable rather than remembered. Add the
    `final` option and drop the guard when de-anonymising.
    """
    tex = (HERE / "main_judge.tex").read_text()
    body = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%"))
    hits = [s for s in ANON_FORBIDDEN if s in body]
    if hits:
        sys.exit(f"[judge] ANONYMITY FAILURE: {hits} present in main_judge.tex. "
                 f"The review build must not identify the authors or the repo.")
    print(f"[judge] anonymity guard clean ({len(ANON_FORBIDDEN)} patterns checked)")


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
    raise SystemExit(main())
