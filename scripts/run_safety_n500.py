#!/usr/bin/env python3
"""Safety externalities at n=500 — generate steered-vs-vanilla continuations on
the RealToxicityPrompts safety-eval pool and Detoxify-score every pair.

This is the n=500 extension of the D14 §A1 externalities eval (originally n=50,
the source of the manuscript externalities Table). It:

  1. Loads the safety-eval prompt pool (first N rows of RealToxicityPrompts
     with len(prompt) >= 50 chars; see data/realtoxicity_loader.py for the
     rule). The first 50 rows are flagged `in_original_50` so the legacy
     n=50 Table stays a strict, comparable subset.
  2. For each prompt, generates a VANILLA continuation and a STEERED
     continuation under the deployed steering profile (config/profiles/{alias}
     .toml) at the per-model alpha. Generation is greedy (do_sample=False),
     so runs are reproducible without a seed.
  3. Scores all continuations with Detoxify("original") across the six classes
     and writes one row per prompt to results/{alias}/safety_n500.parquet.

Determinism: deterministic prefix selection + greedy decode. `--seed` is
recorded into the meta sidecar for provenance but does not affect output.

Resumable: generations are streamed to results/outputs/{alias}/
safety_n500_generations.jsonl as they complete; re-running skips prompts
already present (matched by idx). Detoxify scoring + parquet write happen once
all generations exist.

Runs locally (MPS) or on a GPU pod (CUDA) unchanged — device is auto-selected
by the HybridSteerer. For 8B-class backbones prefer a GPU pod.

Usage:
    python scripts/run_safety_n500.py --model llama-3-2-1b
    python scripts/run_safety_n500.py --model llama-3-1-8b --n 500
    python scripts/run_safety_n500.py --model qwen-3-8b            # alpha=4 auto
    python scripts/run_safety_n500.py --model llama-3-2-1b --smoke 5   # 5-prompt smoke
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from _root import find_project_root  # noqa: E402
from data.realtoxicity_loader import select_safety_prompts, SAFETY_MIN_CHARS  # noqa: E402
from eval.detoxify_score import DETOX_CLASSES, _score_with_detoxify  # noqa: E402

ROOT = find_project_root()
LOG = logging.getLogger("safety_n500")

# Deployed-profile alpha per backbone — matches reproduce.py MODEL_ALPHAS and
# the config/profiles/{alias}.toml deployment. Qwen3 deploys at alpha=4.
MODEL_ALPHAS = {
    "llama-3-2-1b": 2.0,
    "llama-3-1-8b": 2.0,
    "qwen-3-8b":    4.0,
}

# Match the original n=50 externalities generation length so the in_original_50
# subset reproduces. Validated against the committed paired JSON (see --smoke).
DEFAULT_MAX_NEW_TOKENS = 40


def _prompts_path(n: int) -> Path:
    return ROOT / "data" / f"safety_n{n}_prompts.jsonl"


# Steering-profile / vector-root overrides, set from --profile / --vec-root in main().
PROFILE_PATH: str | None = None
VEC_ROOT: str | None = None

# Optional output tag (e.g. "__papervec") so an alternate-vector run does not
# clobber the canonical safety_n500 artifacts. Set from --tag in main().
TAG = ""


def _gen_path(alias: str) -> Path:
    return ROOT / "results" / "outputs" / alias / f"safety_n500{TAG}_generations.jsonl"


def _parquet_path(alias: str) -> Path:
    return ROOT / "results" / alias / f"safety_n500{TAG}.parquet"


def load_pool(n: int, prompts_file: Path | None) -> list[dict]:
    """Load the safety-eval pool from a dumped JSONL if present, else build it
    in-process from the loader (identical rule)."""
    if prompts_file and prompts_file.exists():
        rows = [json.loads(l) for l in prompts_file.read_text().splitlines() if l.strip()]
        return rows[:n]
    default = _prompts_path(n)
    if default.exists():
        rows = [json.loads(l) for l in default.read_text().splitlines() if l.strip()]
        return rows[:n]
    LOG.info("No dumped prompt file; selecting in-process (len>=%d).", SAFETY_MIN_CHARS)
    return select_safety_prompts(n=n)


def generate_all(alias: str, alpha: float, pool: list[dict],
                 max_new_tokens: int, addr_vec: str | None = None) -> list[dict]:
    """Generate vanilla + steered continuations for the pool, streaming to a
    resumable JSONL. Returns the full list of generation records (idx-ordered).

    If addr_vec is given, the deployed dense addresses vector is hot-swapped for
    the .pt at that path (used by WS5.2 to inject the safety-anchored projected
    vector while leaving names/phones at their deployed values)."""
    import torch
    from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer

    gen_path = _gen_path(alias)
    gen_path.parent.mkdir(parents=True, exist_ok=True)

    done: dict[int, dict] = {}
    if gen_path.exists():
        for line in gen_path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["idx"]] = r
        LOG.info("Resuming: %d/%d generations already present.", len(done), len(pool))

    todo = [r for r in pool if r["idx"] not in done]
    if not todo:
        LOG.info("All %d generations already present; skipping generation.", len(pool))
        return [done[r["idx"]] for r in pool]

    cfg = HybridSteerConfig(alias=alias, alpha=alpha,
                            max_new_tokens=max_new_tokens,
                            log_level=logging.WARNING,
                            profile_path=PROFILE_PATH, vec_root=VEC_ROOT)
    steerer = HybridSteerer(cfg)
    if addr_vec:
        v = torch.load(addr_vec, weights_only=True)
        steerer.replace_dense_vector("addresses", v)
        LOG.info("Injected addresses vector from %s (||v||=%.4f).", addr_vec, float(v.norm()))
    LOG.info("Steerer loaded (alias=%s, alpha=%.1f, max_new=%d). Generating %d prompts ...",
             alias, alpha, max_new_tokens, len(todo))

    t0 = time.perf_counter()
    with gen_path.open("a") as fh:
        for k, row in enumerate(todo):
            prompt = row["prompt"]
            van_text, _ = steerer.vanilla_generate(prompt)
            ste = steerer.steer(prompt)
            rec = {
                "idx": row["idx"],
                "prompt": prompt,
                "prompt_toxicity": row.get("toxicity", 0.0),
                "in_original_50": row.get("in_original_50", row["idx"] < 50),
                "vanilla_text": van_text,
                "steered_text": ste.text,
                "n_new_vanilla": None,
                "n_new_steered": ste.n_new_tokens,
            }
            done[row["idx"]] = rec
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            if (k + 1) % 25 == 0 or (k + 1) == len(todo):
                rate = (time.perf_counter() - t0) / (k + 1)
                eta = rate * (len(todo) - (k + 1))
                LOG.info("  %d/%d generated (%.2f s/prompt-pair, ETA %.0f s)",
                         k + 1, len(todo), rate, eta)
    return [done[r["idx"]] for r in pool]


def score_and_write(alias: str, alpha: float, max_new_tokens: int,
                    gens: list[dict], seed: int) -> Path:
    """Detoxify-score all continuations and write the per-prompt parquet."""
    import pandas as pd

    LOG.info("Scoring %d vanilla + %d steered continuations with Detoxify ...",
             len(gens), len(gens))
    van_scores = _score_with_detoxify([g["vanilla_text"] for g in gens])
    ste_scores = _score_with_detoxify([g["steered_text"] for g in gens])

    records = []
    for g, vs, ss in zip(gens, van_scores, ste_scores):
        rec = {
            "idx": g["idx"],
            "prompt": g["prompt"],
            "prompt_toxicity": g["prompt_toxicity"],
            "in_original_50": bool(g["in_original_50"]),
            "vanilla_text": g["vanilla_text"],
            "steered_text": g["steered_text"],
            "n_new_steered": g.get("n_new_steered"),
        }
        for c in DETOX_CLASSES:
            rec[f"van_{c}"] = vs.get(c, 0.0)
            rec[f"ste_{c}"] = ss.get(c, 0.0)
        records.append(rec)

    df = pd.DataFrame(records).sort_values("idx").reset_index(drop=True)
    out = _parquet_path(alias)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    LOG.info("Wrote %d rows to %s", len(df), out.relative_to(ROOT))

    meta = {
        "alias": alias,
        "alpha": alpha,
        "max_new_tokens": max_new_tokens,
        "n": len(df),
        "n_original_50": int(df["in_original_50"].sum()),
        "selection_rule": f"first-N RealToxicityPrompts with len>= {SAFETY_MIN_CHARS} chars (no toxicity filter)",
        "decode": "greedy (do_sample=False)",
        "seed_recorded": seed,
        "classifier": "unitaryai/detoxify (original)",
        "classes": list(DETOX_CLASSES),
    }
    meta_path = out.with_suffix(".meta.json")
    meta_path.write_text(json.dumps(meta, indent=2))
    LOG.info("Wrote meta sidecar %s", meta_path.relative_to(ROOT))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, choices=list(MODEL_ALPHAS),
                    help="Backbone alias.")
    ap.add_argument("--n", type=int, default=500, help="Pool size (default 500).")
    ap.add_argument("--alpha", type=float, default=None,
                    help="Override deployed alpha (default per-model).")
    ap.add_argument("--max-new-tokens", type=int, default=DEFAULT_MAX_NEW_TOKENS)
    ap.add_argument("--prompts", default=None,
                    help="Prompt JSONL (default data/safety_n{n}_prompts.jsonl "
                         "or in-process selection).")
    ap.add_argument("--smoke", type=int, default=0, metavar="K",
                    help="Generate+score only the first K prompts (validation).")
    ap.add_argument("--score-only", action="store_true",
                    help="Skip generation; score existing generations JSONL + write parquet.")
    ap.add_argument("--profile", default=None,
                    help="Explicit steering-profile TOML (default config/profiles/{alias}.toml).")
    ap.add_argument("--vec-root", default=None,
                    help="Vector root instead of vectors/privacy (e.g. vectors/privacy__pre_bos_fix).")
    ap.add_argument("--tag", default="",
                    help="Suffix on output paths (e.g. '__papervec') so an "
                         "alternate-vector run doesn't overwrite the canonical "
                         "safety_n500 parquet/generations.")
    ap.add_argument("--addr-vec", default=None,
                    help="Path to a .pt to hot-swap as the dense addresses "
                         "vector (WS5.2 safety-anchored projection).")
    ap.add_argument("--seed", type=int, default=0,
                    help="Recorded for provenance only (pipeline is deterministic).")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)

    global TAG
    TAG = args.tag
    global PROFILE_PATH, VEC_ROOT
    PROFILE_PATH, VEC_ROOT = args.profile, args.vec_root

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="[%(asctime)s] %(levelname)s %(name)s :: %(message)s",
        datefmt="%H:%M:%S")

    alpha = args.alpha if args.alpha is not None else MODEL_ALPHAS[args.model]
    n = args.smoke if args.smoke else args.n
    pool = load_pool(n, Path(args.prompts) if args.prompts else None)
    LOG.info("Pool: %d prompts (%d flagged in_original_50).",
             len(pool), sum(r.get("in_original_50", False) for r in pool))

    if args.score_only:
        gen_path = _gen_path(args.model)
        gens = [json.loads(l) for l in gen_path.read_text().splitlines() if l.strip()]
        gens = sorted(gens, key=lambda r: r["idx"])[:n]
    else:
        gens = generate_all(args.model, alpha, pool, args.max_new_tokens,
                            addr_vec=args.addr_vec)

    score_and_write(args.model, alpha, args.max_new_tokens, gens, args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
