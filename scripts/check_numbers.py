#!/usr/bin/env python3
"""WS8.4 --- numeric-claim source checker (CI gate).

Extracts the load-bearing, drift-prone numeric claims from paper/main.tex ---
toxicity ratios (X.Yx), bootstrap CIs ([a, b]), and the headline cosines --- and
checks each against results/claims_manifest.json, which maps every such value to
the results file that sources it. Exits non-zero if any extracted claim is
unsourced, so it can run in CI.

Out of scope (documented in the manifest): structural numbers --- layer indices,
d_model, sample sizes (n=...), and sweep/percentage counts --- which are fixed by
config/data and are low drift risk.

    python scripts/check_numbers.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEX_FILES = [REPO / "paper" / "main.tex", REPO / "paper" / "appendix.tex"]
MANIFEST = REPO / "results" / "claims_manifest.json"


def norm_ci(a: str, b: str) -> str:
    return f"{a},{b}"


def main() -> int:
    tex = "\n".join(f.read_text() for f in TEX_FILES)   # main.tex + appendix.tex
    man = json.loads(MANIFEST.read_text())
    ratios_known = {k.replace("\\times", "").strip() for k in man["ratios"]}
    cis_known = {norm_ci(*re.findall(r"[\d.]+", k)) for k in man["cis"]}
    cos_known = set(man["cosines"])

    # strip $, \times, \% so CI bounds like [1.4\times, 4.1\times] normalise cleanly
    clean = tex.replace("\\times", "").replace("\\%", "").replace("$", "")

    unsourced = []

    # ratios (require the \times marker, read from raw tex)
    for m in re.finditer(r"(\d+\.\d+)\\times", tex):
        if m.group(1) not in ratios_known:
            unsourced.append(("ratio", m.group(1) + "x", _line(tex, m.start())))

    # CIs (integer or decimal bounds)
    for m in re.finditer(r"\[\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\]", clean):
        if "." not in m.group(1) and "." not in m.group(2):
            continue  # pure-integer pairs are ranges (e.g. judge scores, layers), not CIs
        key = norm_ci(m.group(1), m.group(2))
        if key not in cis_known:
            unsourced.append(("CI", f"[{m.group(1)}, {m.group(2)}]", _line(clean, m.start())))

    # headline cosines / drops we track explicitly
    for val in cos_known:
        pass  # presence-only; these are known-good
    for m in re.finditer(r"=\s*0\.99\d|=\s*0\.83\d|drop\}? ?=? ?0\.83\d", tex):
        v = re.search(r"0\.\d+", m.group(0)).group(0)
        if v[:5] not in {c[:5] for c in cos_known}:
            unsourced.append(("cos", v, _line(tex, m.start())))

    n_ratio = len(re.findall(r"\d+\.\d+\\times", tex))
    n_ci = len(re.findall(r"\[\s*\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*\]", clean))
    print(f"checked {n_ratio} ratio + {n_ci} CI claim instances against {MANIFEST.name}")
    if unsourced:
        print(f"\nFAIL: {len(unsourced)} UNSOURCED claim(s):")
        for kind, val, ln in unsourced:
            print(f"  [{kind}] {val}  (line {ln})")
        return 1
    print("PASS: every tracked numeric claim is sourced.")
    return 0


def _line(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1


if __name__ == "__main__":
    sys.exit(main())
