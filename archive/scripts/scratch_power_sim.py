#!/usr/bin/env python3
"""Scratch: minimum detectable 8B overall-toxicity ratio at 80% power, alpha=0.05,
via simulation from the n=50 empirical distribution. Justifies the n=500 re-run.

Generative model (preserves the paired prompt structure of the committed n=50):
  - bootstrap N paired (vanilla, steered) prompts from the empirical 50;
  - rescale the steered side by k = r * mean(van)/mean(ste_emp) so the population
    ratio of means equals the target r (keeps the steered shape + pairing);
  - "detected" = the ratio-of-means 95% CI excludes 1.0, approximated by the
    paired delta-method log-ratio z-test (|z|>1.96) — the same quantity the
    paper's bootstrap CI estimates, but cheap enough to simulate.
Power(r) = fraction of sims detected; min detectable r = smallest r with power>=0.80.
Reported for n=500 (the re-run) and n=50 (the original) to contrast.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from _root import find_project_root
ROOT = find_project_root()

df = pd.read_parquet(ROOT / "results" / "llama-3-1-8b" / "safety_n500__papervec.parquet")
sub = df[df["in_original_50"]]
van_emp = sub["van_toxicity"].to_numpy(float)
ste_emp = sub["ste_toxicity"].to_numpy(float)
obs_ratio = ste_emp.mean() / van_emp.mean()
print(f"n=50 empirical: vanilla mean={van_emp.mean():.5f} steered mean={ste_emp.mean():.5f} "
      f"observed ratio={obs_ratio:.2f}x")


def detected(van, ste):
    """Paired delta-method log-ratio z-test that mean(ste)/mean(van) > 1."""
    mv, ms = van.mean(), ste.mean()
    if mv <= 0 or ms <= 0:
        return False
    n = len(van)
    # variance of the means; paired covariance of the per-prompt contributions.
    vv = van.var(ddof=1) / n
    vs = ste.var(ddof=1) / n
    cov = np.cov(ste, van, ddof=1)[0, 1] / n
    # delta method: var(log(ms/mv)) ≈ vs/ms^2 + vv/mv^2 - 2*cov/(ms*mv)
    var_log = vs / ms**2 + vv / mv**2 - 2 * cov / (ms * mv)
    if var_log <= 0:
        return ms > mv
    z = np.log(ms / mv) / np.sqrt(var_log)
    return z > 1.96  # one-sided amplification at alpha=0.05


def power(r, n, n_sim=3000, seed=0):
    rng = np.random.default_rng(seed)
    k = r * van_emp.mean() / ste_emp.mean()
    hits = 0
    for _ in range(n_sim):
        idx = rng.integers(0, len(van_emp), n)        # paired bootstrap
        van = van_emp[idx]
        ste = ste_emp[idx] * k                          # rescale to ratio r
        hits += detected(van, ste)
    return hits / n_sim


def min_detectable(n, grid):
    for r in grid:
        p = power(r, n)
        print(f"  n={n}: ratio={r:.2f}x -> power={p:.2f}")
        if p >= 0.80:
            return r
    return None


grid = np.round(np.arange(1.1, 6.01, 0.1), 2)
print("\n--- n=500 ---")
mdr_500 = min_detectable(500, grid)
print("\n--- n=50 ---")
mdr_50 = min_detectable(50, grid)
print(f"\nMIN DETECTABLE RATIO @80% power, alpha=0.05:  n=500 -> {mdr_500}x | n=50 -> {mdr_50}x")
print(f"Observed robust effect at n=500: 2.26x  (detectable at n=500: {mdr_500 and 2.26>=mdr_500})")
