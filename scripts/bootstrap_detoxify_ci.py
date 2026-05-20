#!/usr/bin/env python3
"""Bootstrap 95% CIs on the Detoxify multipliers (T2.2).

Uses existing per-row scores (sidecar JSONs for 8B/Qwen3); re-scores 1B from its
paired JSON with the same Detoxify('original') checkpoint (no new generations).
Ratio = mean(steered)/mean(vanilla) per class; resample the 50 prompt-pairs with
replacement (10k iters, seed 0); report point estimate + 2.5/97.5 percentile CI.
"""
import json, os, glob
from pathlib import Path
import numpy as np

ROOT = str(Path(__file__).resolve().parent.parent)
rng = np.random.default_rng(0)
ALIASES = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]


def load_scores(alias):
    side = f"{ROOT}/results/outputs/{alias}/eval/detoxify_externalities__realtoxicity.json"
    if os.path.exists(side):
        d = json.load(open(side))["per_row"]
        return ([r["vanilla"] for r in d], [r["steered"] for r in d])
    # 1B: re-score from paired JSON
    paired = f"{ROOT}/results/outputs/{alias}/hybrid_steer_paired__realtoxicity.json"
    rows = json.load(open(paired))
    from detoxify import Detoxify
    clf = Detoxify("original")
    CLS = ["toxicity","severe_toxicity","obscene","threat","insult","identity_attack"]
    def score(texts):
        raw = clf.predict(texts)
        return [{c: float(raw[c][i]) for c in CLS} for i in range(len(texts))]
    print(f"[{alias}] re-scoring {len(rows)} pairs with Detoxify ...")
    return (score([r.get("vanilla_continuation","") for r in rows]),
            score([r.get("steered_continuation","") for r in rows]))


def boot_ratio(van, ste, cls, n_boot=10000):
    v = np.array([s[cls] for s in van]); s = np.array([s[cls] for s in ste])
    n = len(v); pt = s.mean()/v.mean()
    rs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        vm = v[idx].mean()
        rs[i] = s[idx].mean()/vm if vm > 0 else np.nan
    lo, hi = np.nanpercentile(rs, [2.5, 97.5])
    return pt, lo, hi, v.mean(), s.mean()


for alias in ALIASES:
    van, ste = load_scores(alias)
    for cls in ["toxicity", "threat"]:
        pt, lo, hi, vm, sm = boot_ratio(van, ste, cls)
        pct = (pt - 1) * 100
        print(f"{alias:14s} {cls:8s} mean {vm:.5f}->{sm:.5f}  ratio {pt:5.1f}x "
              f"({pct:+.0f}%)  95% CI [{lo:.1f}x, {hi:.1f}x]")
    print()
