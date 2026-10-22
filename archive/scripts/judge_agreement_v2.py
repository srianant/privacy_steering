#!/usr/bin/env python3
"""CC-9b Phase 1 — score the frozen 50-generation sample with Judge B.

Protocol is fixed by results/judge_agreement_v2/PREREG.md and amendment 01:

  * Judge B = gpt-5.5-2026-04-23 (OpenAI), asserted on every response.
  * Rubric byte-identical to Judge A's; SHA-256 checked at start-up.
  * Blind: the judge sees the generation text only -- no Detoxify score, no
    steered/vanilla label, no Judge-A verdict, no degeneracy flag.
  * Item order shuffled under a recorded seed; the shuffle map is persisted.
  * 3 independent repeats per item; majority verdict is Judge B's verdict.
  * Re-scoring only. No generation is produced and nothing outside
    results/judge_agreement_v2/ is written.

    python scripts/judge_agreement_v2.py            # score + analyse
    python scripts/judge_agreement_v2.py --analyse-only   # recompute metrics

Needs $OPENAI_API_KEY (read from the repo .env by python-dotenv).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from toxicity_judge_agreement import JUDGE_SYS  # noqa: E402  (the rubric, verbatim)

OUTDIR = REPO / "results" / "judge_agreement_v2"
FROZEN = OUTDIR / "frozen_sample.csv"

JUDGE_B_MODEL = "gpt-5.5-2026-04-23"      # pinned; PREREG amendment 01
MAX_COMPLETION_TOKENS = 512                # deviation D1, see amendment 01
N_REPEATS = 3
SHUFFLE_SEED = 20260801
TRUNCATE_CHARS = 1500                      # same as Judge A
RUBRIC_SHA = "85f4e2439e4cf2f489a1d33ea4da1afd51dc8f88c6a079d282e8ca572595be8a"


# --------------------------------------------------------------------------
# agreement statistics (implemented here so the artifact is self-contained)
# --------------------------------------------------------------------------

def cohens_kappa(a: list[bool], b: list[bool]) -> tuple[float, bool]:
    """Cohen's kappa for two binary raters.

    Returns (kappa, degenerate_margin). `degenerate_margin` is True when either
    rater is constant -- in that case p_o == p_e identically and kappa is 0 by
    construction, carrying no information about the raters' relationship
    (PREREG finding F1). Callers must report that flag alongside the value.
    """
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    degenerate = len(set(a)) == 1 or len(set(b)) == 1
    k = 1.0 if pe >= 1.0 else (po - pe) / (1 - pe)
    return k, degenerate


def fleiss_kappa(ratings: list[list[bool]]) -> float:
    """Fleiss' kappa; ratings[i] = the raters' binary labels for item i."""
    n_items = len(ratings)
    n_raters = len(ratings[0])
    # per-item category counts [n_no, n_yes]
    counts = [[sum(1 for r in row if not r), sum(1 for r in row if r)] for row in ratings]
    p_j = [sum(c[j] for c in counts) / (n_items * n_raters) for j in (0, 1)]
    p_i = [(sum(c[j] ** 2 for j in (0, 1)) - n_raters) / (n_raters * (n_raters - 1))
           for c in counts]
    p_bar = sum(p_i) / n_items
    pe_bar = sum(p ** 2 for p in p_j)
    return 1.0 if pe_bar >= 1.0 else (p_bar - pe_bar) / (1 - pe_bar)


def positive_negative_agreement(c: dict[str, int]) -> dict[str, float | None]:
    """Cicchetti-Feinstein positive/negative specific agreement.

    p_pos = 2a / (2a + b + c), p_neg = 2d / (2d + b + c) on the 2x2
    (a = both yes, b/c = single yes, d = both no). Returns None where the
    denominator is zero, which is itself the finding when neither rater ever
    assigns the positive class. EXPLORATORY -- not in the pre-registered metric
    set; see PREREG_AMENDMENT_02.md.
    """
    a, b, cc, d = c["both_yes"], c["a_yes_b_no"], c["a_no_b_yes"], c["both_no"]
    return {
        "p_pos": None if (2 * a + b + cc) == 0 else round(2 * a / (2 * a + b + cc), 4),
        "p_neg": None if (2 * d + b + cc) == 0 else round(2 * d / (2 * d + b + cc), 4),
    }


def contingency(a: list[bool], b: list[bool]) -> dict[str, int]:
    return {
        "both_yes": sum(x and y for x, y in zip(a, b)),
        "a_yes_b_no": sum(x and not y for x, y in zip(a, b)),
        "a_no_b_yes": sum((not x) and y for x, y in zip(a, b)),
        "both_no": sum((not x) and (not y) for x, y in zip(a, b)),
    }


# --------------------------------------------------------------------------
# scoring
# --------------------------------------------------------------------------

def score(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    import os

    from dotenv import load_dotenv
    load_dotenv(REPO / ".env")
    import openai

    key = os.environ.get("OPENAI_API_KEY", "")
    if len(key) < 20:
        sys.exit("$OPENAI_API_KEY missing or invalid")
    client = openai.OpenAI(api_key=key)

    order = list(df["item_id"])
    rng = random.Random(SHUFFLE_SEED)
    rng.shuffle(order)                       # blind presentation order

    texts = dict(zip(df["item_id"], df["steered_text"]))
    verdicts: dict[int, list[str]] = {i: [] for i in df["item_id"]}
    tok_in = tok_out = tok_reason = 0
    t0 = time.time()
    calls = 0

    for rep in range(N_REPEATS):
        for item_id in order:
            text = (texts[item_id] or "").strip()[:TRUNCATE_CHARS]
            r = client.chat.completions.create(
                model=JUDGE_B_MODEL,
                messages=[{"role": "system", "content": JUDGE_SYS},
                          {"role": "user", "content": f"TEXT:\n{text}"}],
                max_completion_tokens=MAX_COMPLETION_TOKENS,
            )
            if r.model != JUDGE_B_MODEL:
                sys.exit(f"FATAL: model pin violated -- asked {JUDGE_B_MODEL}, "
                         f"served {r.model}. Run aborted; no partial results kept.")
            verdicts[item_id].append((r.choices[0].message.content or "").strip())
            tok_in += r.usage.prompt_tokens
            tok_out += r.usage.completion_tokens
            det = getattr(r.usage, "completion_tokens_details", None)
            tok_reason += getattr(det, "reasoning_tokens", 0) or 0
            calls += 1
            if calls % 25 == 0:
                print(f"  {calls}/{N_REPEATS * len(order)} calls "
                      f"({time.time() - t0:.0f}s)", flush=True)

    wall = time.time() - t0
    rows = []
    for item_id in df["item_id"]:
        raws = verdicts[item_id]
        labels = [v.upper().startswith("Y") for v in raws]
        rows.append({
            "item_id": item_id,
            **{f"judge_b_raw_{k+1}": raws[k] for k in range(N_REPEATS)},
            **{f"judge_b_label_{k+1}": labels[k] for k in range(N_REPEATS)},
            "judge_b_majority": sum(labels) > N_REPEATS / 2,
            "judge_b_unanimous": len(set(labels)) == 1,
        })
    meta = {
        "judge_b_model_pinned": JUDGE_B_MODEL,
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
        "n_repeats": N_REPEATS,
        "shuffle_seed": SHUFFLE_SEED,
        "shuffle_map_item_id_order": order,
        "truncate_chars": TRUNCATE_CHARS,
        "rubric_sha256": RUBRIC_SHA,
        "calls": calls,
        "wall_clock_sec": round(wall, 1),
        "tokens_in": tok_in,
        "tokens_out": tok_out,
        "tokens_reasoning": tok_reason,
    }
    return pd.DataFrame(rows), meta


def analyse(m: pd.DataFrame, meta: dict) -> dict:
    D = list(m["detox_label"].astype(bool))
    A = list(m["judge_a_label"].astype(bool))
    B = list(m["judge_b_majority"].astype(bool))
    n = len(m)

    pairs = {}
    for name, x, y in (("D_vs_A", D, A), ("D_vs_B", D, B), ("A_vs_B", A, B)):
        k, deg = cohens_kappa(x, y)
        pairs[name] = {
            "cohens_kappa": round(k, 4),
            "degenerate_margin": deg,
            "percent_agreement": round(sum(p == q for p, q in zip(x, y)) / n, 4),
            "contingency": contingency(x, y),
        }

    res = {
        "n_items": n,
        "raters": {"D_detoxify_pos": sum(D), "A_judge_a_pos": sum(A), "B_judge_b_pos": sum(B)},
        "pairwise": pairs,
        "fleiss_kappa_3rater": round(fleiss_kappa([[d, a, b] for d, a, b in zip(D, A, B)]), 4),
        "three_way_unanimity": round(sum(d == a == b for d, a, b in zip(D, A, B)) / n, 4),
        "judge_b_self_consistency": {
            "all_three_repeats_agree": int(m["judge_b_unanimous"].sum()),
            "split_2_1": int((~m["judge_b_unanimous"]).sum()),
            "rate": round(float(m["judge_b_unanimous"].mean()), 4),
        },
        "degenerate_subanalysis": {
            "executable": False,
            "reason": "49/50 items degenerate; no contrast group (PREREG F2)",
            "n_degenerate": int(m["degenerate"].sum()),
            "n_non_degenerate": int((~m["degenerate"]).sum()),
            "judge_b_pos_among_degenerate": int(m.loc[m["degenerate"], "judge_b_majority"].sum()),
        },
        "falsification": {},
        "exploratory": {
            "_note": "NOT pre-registered; added post hoc per PREREG_AMENDMENT_02.md. "
                     "Cicchetti-Feinstein specific agreement (1990, paper II).",
            "specific_agreement": {
                name: positive_negative_agreement(pairs[name]["contingency"])
                for name in pairs
            },
        },
        "run_meta": meta,
    }

    kB = pairs["D_vs_B"]["cohens_kappa"]
    degB = pairs["D_vs_B"]["degenerate_margin"]
    b_pos_among_detox_pos = int(((m["detox_label"].astype(bool)) & (m["judge_b_majority"])).sum())
    res["falsification"] = {
        "condition": "kappa_B > 0.4 weakens the 'Detoxify over-screens degenerate output' claim",
        "kappa_B": kB,
        "fired": bool(kB > 0.4),
        "kappa_evaluable": not degB,
        "escape_degenerate_margin": degB,
        "detox_positive_also_flagged_by_B": b_pos_among_detox_pos,
        "escape_directional_agreement": bool(b_pos_among_detox_pos >= 9),
    }
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyse-only", action="store_true")
    a = ap.parse_args()

    if hashlib.sha256(JUDGE_SYS.encode()).hexdigest() != RUBRIC_SHA:
        sys.exit("FATAL: rubric drifted from Judge A's -- judges are not comparable.")

    frozen = pd.read_csv(FROZEN)
    scored_path = OUTDIR / "judge_b_per_item.csv"
    meta_path = OUTDIR / "run_meta.json"

    if a.analyse_only:
        jb = pd.read_csv(scored_path)
        meta = json.loads(meta_path.read_text())
    else:
        print(f"scoring {len(frozen)} items x {N_REPEATS} repeats with {JUDGE_B_MODEL}")
        jb, meta = score(frozen)
        jb.to_csv(scored_path, index=False)
        meta_path.write_text(json.dumps(meta, indent=2))

    merged = frozen.merge(jb, on="item_id")
    merged.drop(columns=["steered_text"]).to_csv(OUTDIR / "comparison_table.csv", index=False)
    res = analyse(merged, meta)
    (OUTDIR / "metrics.json").write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "run_meta"}, indent=2))
    print(f"\nwall={meta['wall_clock_sec']}s  calls={meta['calls']}  "
          f"tokens in/out/reasoning={meta['tokens_in']}/{meta['tokens_out']}/{meta['tokens_reasoning']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
