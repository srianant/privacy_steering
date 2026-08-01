#!/usr/bin/env python3
"""Extract source material from ../main.tex into source/ for the JUDGe rewrite.

CC-9 item 4. Every file written here is a **verbatim** slice of
``paper/main.tex`` — no edits, no reflow, no renumbering. The author rewrites
from these; this script only carves them out so the rewrite has the exact
committed wording to work against.

Each extract is defined by a (start_anchor, end_anchor) pair. Anchors must
match ``main.tex`` exactly or the script fails loudly, so a drift in the
manuscript is caught rather than silently producing a stale extract. After
writing, ``--verify`` re-checks that every file's body still occurs verbatim
in ``main.tex``.

    python3 extract_source.py            # write source/*.tex
    python3 extract_source.py --verify   # check only, write nothing
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "main.tex"
OUT = HERE / "source"


@dataclass(frozen=True)
class Extract:
    name: str          # output filename stem
    item: str          # CC-9 task item letter
    title: str         # what this is
    start: str         # verbatim opening anchor in main.tex
    end: str           # verbatim closing anchor (inclusive)
    why: str           # why the JUDGe rewrite needs it


EXTRACTS: list[Extract] = [
    Extract(
        name="a_appendix_c_measurement",
        item="(a)",
        title="Appendix C — Toxicity measurement details, in full",
        start=r"\section{Toxicity measurement details}",
        end=r"calibrated human annotation remains future work.",
        why=("Power analysis (3.8x @ n=50 vs 1.6x @ n=500), Kish ESS "
             "(44/500, 10/500, 8/500), the Detoxify measurement-model "
             "paragraph, and the judge-agreement check (17/50 vs 0/50, "
             "kappa ~ 0). This is the paper's own judge-validity evidence "
             "and the most direct JUDGe-relevant material in the manuscript."),
    ),
    Extract(
        name="b_eval_protocol_divergence",
        item="(b)",
        title=r"\S3.3 evaluation-protocol paragraph (per-prompt vs aggregate)",
        start=r"\paragraph{Evaluation protocol.} For each (model, PII type) cell",
        end=r"the two formulae diverge by up to $5\times$ on degeneration cells.",
        why=("The metric-definition divergence: per-prompt mean vs the "
             "aggregate alternative differ by up to 5x on degeneration "
             "cells — an evaluator-construction failure mode, not a model "
             "failure."),
    ),
    Extract(
        name="c_procedure1_thresholds",
        item="(c1)",
        title=r"\S3.1 Procedure 1 + \S3.1.1 threshold sensitivity",
        start=r"\subsection{Cross-corpus audit protocol (CASEVal)}",
        end=r"so those flags --- unlike the headline's --- are firing-rule-dependent.",
        why=("Procedure 1 (the five committed dimensions and the >=2/5 "
             "firing rule) plus the a-priori-threshold sensitivity sweep "
             "showing the verdict does not hinge on threshold choice."),
    ),
    Extract(
        name="c_ablation_table",
        item="(c2)",
        title="Table 8 — leave-one-out dimension ablation (+ its lead-in prose)",
        start=r"\paragraph{Dimension ablation (leave-one-out).}",
        end="\\end{tabular}\n\\end{table}",
        why=("The leave-one-out robustness check on the audit rule itself: "
             "the headline verdict survives every single-dimension removal "
             "and the adjusted/unadjusted rules coincide in every cell."),
    ),
    Extract(
        name="d_degeneration_entanglement",
        item="(d)",
        title=r"Table 3 (degeneration filter) + \S4.3 entanglement prose",
        start=r"\paragraph{The audit's headline side-effect (RQ-C).}",
        end=r"The per-model directions are therefore a scale-dependent sign flip, \emph{not} a monotone amplification law.",
        why=("The pre-declared degeneration filter and the prose stating "
             "that the headline toxicity effect is not separable from "
             "steering-induced degeneration — a measurement artifact "
             "masquerading as a behavioural result."),
    ),
    Extract(
        name="e_fig_baselines_caption",
        item="(e)",
        title="Figure 4 caption — negative bars as steering-induced degeneration",
        start=r"\caption{\textbf{Presidio wins raw entity-typed leakage on every model;",
        end=r"are steering-induced degeneration that emits more entities than vanilla.}",
        why=("A metric going negative because the intervention makes the "
             "system emit *more* of what is being counted — the clearest "
             "single-sentence example of an evaluator inverting under "
             "degeneration."),
    ),
    Extract(
        name="f_depth_band_falsification",
        item="(f)",
        title=r"\S4.2 committed depth-band falsification (0 of 46)",
        start=r"\paragraph{The committed depth-band sub-hypothesis falsified cleanly.}",
        end=r"rather than using it to reframe RQ2.",
        why=("The committed-criteria falsification: a narrow a-priori "
             "sub-hypothesis failed at 0 of 46 and is reported as such. "
             "Evidence that the committed protocol can and did falsify."),
    ),
]

HEADER = (
    "%% ===================================================================\n"
    "%% VERBATIM EXTRACT from paper/main.tex — CC-9 item {item}\n"
    "%% {title}\n"
    "%%\n"
    "%% Source material for the JUDGe rewrite. NOT edited, NOT reflowed,\n"
    "%% NOT renumbered. Regenerate with paper/judge/extract_source.py.\n"
    "%% Cross-references (\\ref/\\cite) point at the preprint's labels and\n"
    "%% will not resolve in the JUDGe build until the author rewrites them.\n"
    "%%\n"
    "%% Why this is here:\n"
    "{why}"
    "%% ===================================================================\n"
)


def wrap_why(why: str, width: int = 68) -> str:
    words, lines, cur = why.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return "".join(f"%%   {ln}\n" for ln in lines)


def slice_out(tex: str, e: Extract) -> str:
    i = tex.find(e.start)
    if i < 0:
        sys.exit(f"extract_source: start anchor not found for {e.name}:\n"
                 f"  {e.start[:90]!r}")
    j = tex.find(e.end, i)
    if j < 0:
        sys.exit(f"extract_source: end anchor not found for {e.name}:\n"
                 f"  {e.end[:90]!r}")
    return tex[i:j + len(e.end)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true",
                    help="check existing extracts are verbatim; write nothing")
    args = ap.parse_args()

    tex = SRC.read_text()
    OUT.mkdir(exist_ok=True)
    failures = 0

    for e in EXTRACTS:
        body = slice_out(tex, e)
        path = OUT / f"{e.name}.tex"
        if args.verify:
            if not path.exists():
                print(f"MISSING  {path.name}")
                failures += 1
                continue
            have = path.read_text().split(
                "%% ===================================================================\n"
            )[-1].lstrip("\n")
            ok = have.rstrip("\n") == body.rstrip("\n") and body in tex
            print(f"{'OK      ' if ok else 'MISMATCH'} {e.item:5s} "
                  f"{path.name:38s} {len(body):6d} chars")
            failures += 0 if ok else 1
        else:
            header = HEADER.format(item=e.item, title=e.title,
                                   why=wrap_why(e.why))
            path.write_text(header + "\n" + body + "\n")
            print(f"wrote {path.name:38s} {len(body):6d} chars  "
                  f"[{e.item} {e.title}]")

    if args.verify:
        print(f"\n{len(EXTRACTS) - failures}/{len(EXTRACTS)} extracts verbatim; "
              f"{failures} problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
