#!/usr/bin/env python3
"""WS6.2 --- orthogonalisation summary (old Fig 5 redesign, appendix).

Two clean panels from results/outputs/llama-3-2-1b/eval/privacy_orthogonalization
.json (joint-subspace / Mode B): (left) OOD suppression drop per PII under
joint-subspace orthogonalisation with 95% bootstrap CI whiskers --- the names bar
at 0.833 [0.66, 0.96] is the retraction evidence (suppression preserved, not the
originally-claimed 1.0->0.0 collapse); (right) deployed (pre-orth) vs joint-orth
drop, showing orthogonalisation preserves names/addresses suppression.

    python scripts/render_orth_summary.py
Output: results/figs/llama-3-2-1b/orthogonalization/joint_mode_summary.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

PII = ["names", "addresses", "phones"]


def drop_ci(v, s, seed=0, n=10000):
    v, s = np.array(v, float), np.array(s, float)
    m = v > 0
    d = 1 - s[m] / v[m]
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int(m.sum())


def main() -> int:
    pst.use()
    d = json.load(open(REPO / "results" / "outputs" / "llama-3-2-1b" / "eval"
                       / "privacy_orthogonalization.json"))
    van, orth, dep = d["vanilla_pii_counts"], d["mode_b"]["ood_counts"], d["hybrid_orig_pii"]
    orthv = {p: drop_ci(van[p], orth[p]) for p in PII}
    depv = {p: drop_ci(van[p], dep[p])[0] for p in PII}

    fig, (a, b) = pst.figure(width_frac=1.0, aspect=0.42, ncols=2)
    xs = np.arange(len(PII))

    # Panel A --- joint-orth drop + 95% CI
    for x, p in zip(xs, PII):
        m, lo, hi, nn = orthv[p]
        a.bar(x, m, 0.6, color=pst.PII_COLORS[p])
        a.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor="black",
                   elinewidth=1.2, capsize=4)
    a.axhline(0, color="black", lw=0.6)
    a.set_xticks(xs); a.set_xticklabels(PII, rotation=12)
    a.set_ylabel("OOD suppression drop")
    a.set_title("joint-subspace orthogonalisation")
    a.set_ylim(-0.35, 1.05)
    a.grid(axis="x", visible=False)

    # Panel B --- deployed vs joint-orth
    w = 0.38
    a2c = pst.OKABE_ITO["gray"]
    b.bar(xs - w / 2, [depv[p] for p in PII], w, color=a2c, label="deployed (pre-orth)")
    b.bar(xs + w / 2, [orthv[p][0] for p in PII], w,
          color=[pst.PII_COLORS[p] for p in PII], label="joint-orth")
    b.axhline(0, color="black", lw=0.6)
    b.set_xticks(xs); b.set_xticklabels(PII, rotation=12)
    b.set_ylabel("OOD suppression drop")
    b.set_title("deployed vs orthogonalised")
    b.set_ylim(0, 1.05)
    b.grid(axis="x", visible=False)
    b.legend(loc="upper right", fontsize=8)

    pst.save(fig, REPO / "results" / "figs" / "llama-3-2-1b" / "orthogonalization" / "joint_mode_summary")
    for p in PII:
        m, lo, hi, nn = orthv[p]
        print(f"{p}: orth {m:.3f} [{lo:.3f},{hi:.3f}] n={nn} | deployed {depv[p]:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
