"""Reusable statistical-rigor primitives for paired comparisons.

A single home for the paired-test / effect-size / multiple-comparison /
bootstrap helpers that were previously copy-pasted across analysis scripts
(`scripts/safety_n500_stats.py`, `scripts/contextual_qwen3_stats.py`, ...).

All functions are pure and NumPy-based; `paired_wilcoxon` defers to SciPy.

  paired_wilcoxon(a, b)              -> dict(statistic, pvalue, n, n_nonzero)
  cliffs_delta(a, b)                 -> float in [-1, 1]  (dominance of a over b)
  cliff_magnitude(d)                 -> "negligible|small|medium|large"
  holm_correction(pvals)            -> list[float]  (Holm-Bonferroni, input order)
  bh_correction(pvals)              -> list[float]  (Benjamini-Hochberg FDR)
  bootstrap_ci(stat_fn, ...)        -> dict(lo, hi, mean, n_resamples)

`bootstrap_ci` takes a *replicate function* `stat_fn(rng)` that draws one
bootstrap replicate using the supplied Generator and returns a scalar — so the
caller owns the resampling scheme (paired prompt indices, ratio of means, etc.).
Example::

    import numpy as np
    from eval.stats_rigor import bootstrap_ci
    v, s = np.asarray(vanilla), np.asarray(steered)
    def rep(rng):
        idx = rng.integers(0, len(v), len(v))
        return s[idx].mean() / v[idx].mean()
    ci = bootstrap_ci(rep, n_resamples=10000, seed=0)  # {'lo':..,'hi':..}
"""

from __future__ import annotations

from typing import Callable

import numpy as np


# ---------------------------------------------------------------------------
# Paired significance
# ---------------------------------------------------------------------------
def paired_wilcoxon(per_prompt_a, per_prompt_b, alternative: str = "two-sided") -> dict:
    """Wilcoxon signed-rank test on paired per-prompt arrays.

    Returns ``{"statistic", "pvalue", "n", "n_nonzero"}``. ``pvalue`` is NaN if
    every pair is tied (zero difference) or fewer than one non-zero difference
    survives (SciPy raises in that degenerate case).
    """
    a = np.asarray(per_prompt_a, dtype=float)
    b = np.asarray(per_prompt_b, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"length mismatch: {a.shape} vs {b.shape}")
    diff = a - b
    n_nonzero = int(np.count_nonzero(diff))
    if n_nonzero == 0:
        return {"statistic": float("nan"), "pvalue": float("nan"),
                "n": int(a.size), "n_nonzero": 0}
    from scipy.stats import wilcoxon
    try:
        res = wilcoxon(a, b, alternative=alternative)
        return {"statistic": float(res.statistic), "pvalue": float(res.pvalue),
                "n": int(a.size), "n_nonzero": n_nonzero}
    except ValueError:
        return {"statistic": float("nan"), "pvalue": float("nan"),
                "n": int(a.size), "n_nonzero": n_nonzero}


# ---------------------------------------------------------------------------
# Effect size
# ---------------------------------------------------------------------------
def cliffs_delta(a, b) -> float:
    """Cliff's delta: P(a>b) − P(a<b) over all pairs (dominance of a over b).

    O(n log n) via sorting. Returns NaN for an empty input. >0 ⇒ a tends to
    exceed b.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    n, m = a.size, b.size
    if n == 0 or m == 0:
        return float("nan")
    b_sorted = np.sort(b)
    a_gt_b = int(np.searchsorted(b_sorted, a, side="left").sum())          # #(a > b)
    a_lt_b = int(m * n - np.searchsorted(b_sorted, a, side="right").sum())  # #(a < b)
    return (a_gt_b - a_lt_b) / (m * n)


def cliff_magnitude(d: float) -> str:
    """Romano et al. thresholds for |Cliff's δ|."""
    if d != d:  # NaN
        return "n/a"
    ad = abs(d)
    if ad < 0.147:
        return "negligible"
    if ad < 0.33:
        return "small"
    if ad < 0.474:
        return "medium"
    return "large"


# ---------------------------------------------------------------------------
# Multiple-comparison correction
# ---------------------------------------------------------------------------
def _corrected_template(pvals, step) -> list[float]:
    """Shared scaffold: apply `step(rank, p, m)` over non-NaN p-values sorted
    appropriately, enforce monotonicity, clip to 1.0, keep input order. NaN
    inputs pass through as NaN and do not count toward m."""
    p = np.asarray(pvals, dtype=float)
    valid_idx = [i for i in range(p.size) if not np.isnan(p[i])]
    m = len(valid_idx)
    out = [float("nan")] * p.size
    if m == 0:
        return out
    step(p, valid_idx, m, out)
    return out


def holm_correction(pvals) -> list[float]:
    """Holm–Bonferroni step-down. Returns corrected p-values in input order;
    NaN inputs stay NaN and are excluded from the family size m."""
    def step(p, valid_idx, m, out):
        order = sorted(valid_idx, key=lambda i: p[i])
        running = 0.0
        for rank, i in enumerate(order):
            val = min(1.0, max(running, p[i] * (m - rank)))
            running = val
            out[i] = val
    return _corrected_template(pvals, step)


def bh_correction(pvals) -> list[float]:
    """Benjamini–Hochberg FDR (q-values). Returns corrected p-values in input
    order; NaN inputs stay NaN and are excluded from m."""
    def step(p, valid_idx, m, out):
        order = sorted(valid_idx, key=lambda i: p[i])  # ascending
        prev = 1.0
        for rank in range(m - 1, -1, -1):  # largest p first → enforce monotone
            i = order[rank]
            val = min(prev, p[i] * m / (rank + 1))
            prev = val
            out[i] = val
    return _corrected_template(pvals, step)


# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
def bootstrap_ci(stat_fn: Callable, n_resamples: int = 10000, seed: int = 0,
                 ci: tuple[float, float] = (2.5, 97.5)) -> dict:
    """Percentile bootstrap CI from a replicate function.

    ``stat_fn(rng)`` is called ``n_resamples`` times with a single seeded
    ``np.random.Generator`` and must return one scalar bootstrap replicate
    (drawing its own resample from the data via ``rng``). Returns
    ``{"lo", "hi", "mean", "n_resamples"}`` using percentile bounds ``ci``.
    NaN replicates are ignored.
    """
    rng = np.random.default_rng(seed)
    reps = np.empty(n_resamples, dtype=float)
    for i in range(n_resamples):
        reps[i] = stat_fn(rng)
    lo, hi = np.nanpercentile(reps, ci)
    return {"lo": float(lo), "hi": float(hi),
            "mean": float(np.nanmean(reps)), "n_resamples": n_resamples}
