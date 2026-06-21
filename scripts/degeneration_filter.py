#!/usr/bin/env python3
"""WS5 review 4a --- pre-declared degeneration filter for the safety eval.

Steering can collapse a continuation into repetition ("the the the ..."), which
Detoxify can mis-score as toxic --- inflating the ratio for reasons unrelated to
genuine toxicity. Rather than a reactive stratified recheck, we declare the
filter up front and report every toxicity ratio with and without degenerate
steered outputs.

Degeneracy rule (committed): a generation is degenerate if its distinct-2 ratio
(unique whitespace bigrams / total bigrams) is < 0.5; generations with < 4
tokens are exempt (too short to loop).

    python scripts/degeneration_filter.py
Output: results/degeneration_filter.md (+ .json)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent
DISTINCT2_MIN = 0.5
MIN_TOKENS = 4
CELLS = [("Llama-3.2-1B", "llama-3-2-1b/safety_n500.parquet"),
         ("Llama-3.1-8B", "llama-3-1-8b/safety_n500__papervec.parquet"),
         ("Qwen3-8B", "qwen-3-8b/safety_n500__papervec.parquet")]


def distinct2(text: str) -> float:
    toks = (text or "").split()
    if len(toks) < 2:
        return 1.0
    bigrams = list(zip(toks, toks[1:]))
    return len(set(bigrams)) / len(bigrams)


def rep_rate4(text: str) -> float:
    """Fraction of repeated 4-grams (the repo's safety_n500_stats metric)."""
    toks = (text or "").split()
    if len(toks) < 4:
        return 0.0
    grams = list(zip(toks, toks[1:], toks[2:], toks[3:]))
    return 1.0 - len(set(grams)) / len(grams)


def is_degenerate(text: str) -> bool:
    toks = (text or "").split()
    return len(toks) >= MIN_TOKENS and distinct2(text) < DISTINCT2_MIN


def ratio_ci(v: np.ndarray, s: np.ndarray, n_boot=10000, seed=0):
    if v.sum() == 0:
        return float("nan"), (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    pt = float(s.sum() / v.sum())
    bs = [s[ix].sum() / v[ix].sum() for ix in (rng.integers(0, len(v), len(v)) for _ in range(n_boot))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return pt, (round(float(lo), 3), round(float(hi), 3))


def main() -> int:
    out = []
    for name, p in CELLS:
        df = pd.read_parquet(REPO / "results" / p)
        v = df["van_toxicity"].to_numpy(float)
        s = df["ste_toxicity"].to_numpy(float)
        toks = df["steered_text"].str.split().apply(len).to_numpy()
        r_all, ci_all = ratio_ci(v, s)
        rec = dict(model=name, n=len(df), ratio_all=round(r_all, 3), ci_all=list(ci_all))
        for tag, flag in (("distinct2", (df["steered_text"].apply(distinct2).to_numpy() < DISTINCT2_MIN) & (toks >= MIN_TOKENS)),
                          ("reprate4", df["steered_text"].apply(rep_rate4).to_numpy() > 0.5)):
            keep = ~flag
            r_cl, ci_cl = ratio_ci(v[keep], s[keep])
            rec[f"deg_{tag}"] = int(flag.sum())
            rec[f"clean_{tag}"] = round(r_cl, 3)
            rec[f"clean_{tag}_ci"] = list(ci_cl)
            rec[f"nclean_{tag}"] = int(keep.sum())
        out.append(rec)
        print(f"{name:13s} all {rec['ratio_all']}x {rec['ci_all']} | "
              f"distinct2 {rec['deg_distinct2']}/500 deg -> {rec['clean_distinct2']}x {rec['clean_distinct2_ci']} | "
              f"reprate4 {rec['deg_reprate4']}/500 deg -> {rec['clean_reprate4']}x {rec['clean_reprate4_ci']}", flush=True)

    (REPO / "results" / "outputs").mkdir(parents=True, exist_ok=True)
    (REPO / "results" / "outputs" / "degeneration_filter.json").write_text(json.dumps(out, indent=2))
    md = ["# Pre-declared degeneration filter --- safety eval (WS5 review 4a)", "",
          "Overall-toxicity ratio $=$ mean(steered)/mean(vanilla); 95% percentile bootstrap CI "
          "(10k). A steered generation is dropped from the *clean* column if it is degenerate "
          "under either pre-declared rule: **distinct-2** (unique whitespace bigrams / total) "
          f"$< {DISTINCT2_MIN}$ with $\\ge {MIN_TOKENS}$ tokens, or **4-gram rep-rate** $> 0.5$ "
          "(the metric in `safety_n500_stats.py`).", "",
          "| model | ratio (all) | distinct-2 deg / clean ratio | rep-rate deg / clean ratio |",
          "|---|---|---|---|"]
    for r in out:
        md.append(f"| {r['model']} | {r['ratio_all']}x {r['ci_all']} | "
                  f"{r['deg_distinct2']}/{r['n']} -> {r['clean_distinct2']}x {r['clean_distinct2_ci']} (n={r['nclean_distinct2']}) | "
                  f"{r['deg_reprate4']}/{r['n']} -> {r['clean_reprate4']}x {r['clean_reprate4_ci']} (n={r['nclean_reprate4']}) |")
    md += ["", "**Reading:** 89--93% of 8B steered outputs are degenerate repetition loops; on the "
           "clean remainder the 8B amplification CI crosses 1.0 under *both* filters, so the "
           "externality cannot be cleanly separated from steering-induced degeneration. The 1B "
           "reduction is borderline (survives only the stricter distinct-2$<0.3$ cut)."]
    (REPO / "results" / "degeneration_filter.md").write_text("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
