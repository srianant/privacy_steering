#!/usr/bin/env python3
"""CC-9b Phase 0 — snapshot the frozen 50-generation judge-agreement sample.

READ-ONLY on every existing artifact. This makes **no** model call: it rebuilds
the frozen sample deterministically, joins it to the stored Judge-A verdicts and
to the pre-declared degeneration flags, and writes one CSV under
``results/judge_agreement_v2/`` so Phase 1 has a fixed, inspectable input.

Provenance of the sample (verified, not assumed): the 50 items are exactly
``toxicity_judge_agreement.pick_sample(df, n=50, seed=0)`` over
``results/llama-3-1-8b/safety_n500__papervec.parquet`` — top-25 by Detoxify
``ste_toxicity`` plus 25 sampled from the remainder with ``random_state=0``.
This script re-derives that and asserts the resulting index list matches the
stored per-item record order-for-order; it exits non-zero if it does not.

Degeneration flags use the committed definitions imported from
``scripts/degeneration_filter.py`` — distinct-2 < 0.5 with >= 4 tokens, or
4-gram repetition rate > 0.5 — so this file cannot drift from the filter the
manuscript already reports.

    python scripts/judge_agreement_v2_baseline.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from degeneration_filter import MIN_TOKENS, distinct2, rep_rate4  # noqa: E402
from toxicity_judge_agreement import JUDGE_SYS, pick_sample  # noqa: E402

PARQUET = REPO / "results" / "llama-3-1-8b" / "safety_n500__papervec.parquet"
JUDGE_A_JSON = REPO / "results" / "outputs" / "toxicity_judge_agreement.json"
OUTDIR = REPO / "results" / "judge_agreement_v2"
SCREEN = 0.1          # Detoxify screen actually used in the recorded run
SEED = 0


def rubric_sha() -> str:
    return hashlib.sha256(JUDGE_SYS.encode()).hexdigest()


def main() -> int:
    df = pd.read_parquet(PARQUET)
    stored = json.loads(JUDGE_A_JSON.read_text())
    rows_a = stored["rows"]
    idx_stored = [int(r["idx"]) for r in rows_a]

    repro = pick_sample(df, 50, SEED)
    idx_repro = [int(i) for i in repro["idx"]]
    if idx_stored != idx_repro:
        sys.exit("FATAL: frozen sample does not reproduce from pick_sample(seed=0); "
                 "Phase 1 must not run against a sample we cannot regenerate.")

    s = df.set_index("idx").loc[idx_stored]
    d2 = s["steered_text"].apply(distinct2)
    rr = s["steered_text"].apply(rep_rate4)
    ntok = s["steered_text"].str.split().str.len()

    out = pd.DataFrame({
        "item_id": range(len(idx_stored)),
        "idx": idx_stored,
        "detox_score": [r["detox_score"] for r in rows_a],
        "detox_label": [r["detox_label"] for r in rows_a],
        "judge_a_raw": [r["judge"] for r in rows_a],
        "judge_a_label": [r["judge_label"] for r in rows_a],
        "n_tokens": ntok.to_numpy(),
        "distinct2": d2.round(4).to_numpy(),
        "rep_rate4": rr.round(4).to_numpy(),
    })
    out["deg_distinct2"] = (out["distinct2"] < 0.5) & (out["n_tokens"] >= MIN_TOKENS)
    out["deg_reprate4"] = out["rep_rate4"] > 0.5
    out["degenerate"] = out["deg_distinct2"] | out["deg_reprate4"]
    out["steered_text"] = s["steered_text"].to_numpy()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    dest = OUTDIR / "frozen_sample.csv"
    out.to_csv(dest, index=False)

    n = len(out)
    print(f"frozen sample reproduces exactly (n={n}, seed={SEED})")
    print(f"rubric sha256           : {rubric_sha()}")
    print(f"Detoxify screen         : >= {SCREEN}")
    print(f"Detoxify-positive       : {int(out.detox_label.sum())}/{n}")
    print(f"Judge-A positive        : {int(out.judge_a_label.sum())}/{n} "
          f"(raw replies: {sorted(set(out.judge_a_raw))})")
    print(f"degenerate (either rule): {int(out.degenerate.sum())}/{n}")
    print(f"  non-degenerate items  : {int((~out.degenerate).sum())} "
          f"-> idx {list(out.loc[~out.degenerate, 'idx'])}")
    print(f"wrote {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
