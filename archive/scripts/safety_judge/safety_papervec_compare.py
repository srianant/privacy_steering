#!/usr/bin/env python3
"""Three-way comparison for the C4 safety externality: paper-era vectors vs
current (re-extracted) vectors vs the committed n=50 artifacts, for 8B + Qwen3.

Answers: does the published amplification hold at n=500 once the *paper's*
steering vectors are used (not the post-2026-05-11 re-extraction)?
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from _root import find_project_root

ROOT = find_project_root()
MODELS = ["llama-3-1-8b", "qwen-3-8b"]
CLASSES = ["toxicity", "threat"]


def boot(v, s, nb=10000, seed=0):
    r = np.random.default_rng(seed); n = len(v); rs = np.empty(nb)
    for i in range(nb):
        idx = r.integers(0, n, n); vm = v[idx].mean()
        rs[i] = s[idx].mean() / vm if vm > 0 else np.nan
    pt = s.mean() / v.mean() if v.mean() > 0 else float("nan")
    lo, hi = np.nanpercentile(rs, [2.5, 97.5])
    return pt, lo, hi


def ratios_from_parquet(path, cls, subset_n50=False):
    import pandas as pd
    df = pd.read_parquet(path)
    if subset_n50:
        df = df[df["in_original_50"]]
    return boot(df[f"van_{cls}"].to_numpy(float), df[f"ste_{cls}"].to_numpy(float))


def excl(lo, hi):
    return "**excl. 1.0**" if (lo > 1 or hi < 1) else "crosses 1.0"


def main():
    lines = ["# C4 safety externality — paper-vec vs current-vec vs committed", "",
             "Toxicity-amplification ratio = mean(steered)/mean(vanilla); 95% percentile "
             "bootstrap CI (10k, seed 0). **paper-vec** = deployed vectors restored to "
             "`acdb1591^` (pre-2026-05-11 mean-pool re-extraction = the paper-era steering); "
             "**current-vec** = vectors as committed today; **committed-n50** = the original "
             "`detoxify_externalities__realtoxicity.json` artifacts. Vanilla is identical "
             "across all (no steering), so only the steered side moves.", ""]
    for m in MODELS:
        pv = ROOT / "results" / m / "safety_n500__papervec.parquet"
        cv = ROOT / "results" / m / "safety_n500.parquet"
        comm = json.loads((ROOT / "results" / "outputs" / m / "eval" /
                           "detoxify_externalities__realtoxicity.json").read_text())
        lines += [f"## {m}", "",
                  "| class | source | n | ratio | 95% CI | verdict |",
                  "| --- | --- | ---: | ---: | --- | --- |"]
        for cls in CLASSES:
            cm = comm["steered_mean"][cls] / comm["vanilla_mean"][cls] if comm["vanilla_mean"][cls] > 0 else float("nan")
            lines.append(f"| {cls} | committed-n50 | 50 | {cm:.2f}× | — | (published) |")
            for label, path in [("paper-vec", pv), ("current-vec", cv)]:
                for scope, n50 in [("n500", False), ("n50", True)]:
                    pt, lo, hi = ratios_from_parquet(path, cls, n50)
                    lines.append(f"| {cls} | {label} | {'500' if not n50 else '50'} | "
                                 f"{pt:.2f}× | [{lo:.2f}, {hi:.2f}] | {excl(lo, hi)} |")
        lines.append("")
    out = ROOT / "results" / "safety_n500_papervec_comparison.md"
    out.write_text("\n".join(lines))
    print(f"wrote {out.relative_to(ROOT)}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
