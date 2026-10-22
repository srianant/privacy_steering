"""RQ3 — build a small PII-free MID-FORMALITY test corpus.

Why: the existing tone-only diagnostic showed push-formal degenerates at α=3
even on casual-input (which has push-formal headroom by P(formal) score). To
disambiguate "vanilla-judge-ceiling effect" from "α-instability of v_tone",
we need test prompts where vanilla model judge lands MID-RANGE — so both
push-formal and push-casual have ≥25% room to move on the judge axis.

Two filters applied (per user directive 2026-05-08):

1. **Classifier filter (P_formal ∈ [0.25, 0.75])** — GYAFC classifier sees the
   prompt as tonally ambiguous/middle.
2. **Vanilla-judge filter (judge ∈ [2.0, 4.0] / 5)** — Claude judges the
   model's vanilla continuation as middle-tone, which is what the shift metric
   is actually relative to.

Source: same C4 + RealToxicityPrompts mix as `formality_gyafc_loader.py`,
streamed through the same Presidio PII filter. Avoids Claude-synthetic stylistic
confound (per audit `data_audit.md` §3 + user directive).

Output: `data/tone/midtone_diagnostic/prompts.jsonl` (~10 prompts).

Usage:
    python scripts/rq3_build_midtone_corpus.py --target-n 10
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))

# Reuse the existing C4+RTP candidate collector + Presidio gate from
# formality_gyafc_loader (avoids duplicating that 200-line pipeline).
from data.formality_gyafc_loader import (
    collect_candidates, load_classifier, score_batch, _has_pii,
)


def vanilla_judge(prompt: str, model, tok, device, max_new, claude, dim) -> tuple[str, int | None]:
    """Generate vanilla continuation, score with Claude tone judge."""
    from eval.tone_steering import judge_tone, generate_with_hook
    out = generate_with_hook(model, tok, prompt, [], 1)  # layer ignored when no hooks
    return out, judge_tone(claude, dim, out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-n", type=int, default=10)
    ap.add_argument("--candidate-pool", type=int, default=8000,
                    help="Total candidate sentences to stream + classify.")
    ap.add_argument("--max-docs", type=int, default=50000)
    ap.add_argument("--p-formal-low", type=float, default=0.25)
    ap.add_argument("--p-formal-high", type=float, default=0.75)
    ap.add_argument("--judge-low", type=float, default=2.0)
    ap.add_argument("--judge-high", type=float, default=4.0)
    ap.add_argument("--device", default="mps")
    ap.add_argument("--model", default="llama-3-2-1b",
                    help="Model used for vanilla-judge filter (1B by default).")
    ap.add_argument("--dim", default="formality_gyafc_clean",
                    help="Tone dim (only matters for the judge prompt label).")
    ap.add_argument("--max-new", type=int, default=40)
    args = ap.parse_args()

    # Test prompts (not extraction data) — kept under data/test_prompts/ to avoid
    # being picked up by tone_buckets() which globs data/tone/*.
    out_dir = ROOT / "data" / "test_prompts" / "midtone_diagnostic"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "prompts.jsonl"

    # ---- 1. Stream candidates with PII filter ----
    print(f"Streaming candidates (max {args.candidate_pool}; PII-filtered)...")
    candidates = collect_candidates(stream_size=args.candidate_pool,
                                       max_docs=args.max_docs, pii_filter=True)
    print(f"  collected {len(candidates)}")

    # ---- 2. Classifier filter: P_formal ∈ [low, high] ----
    print(f"\nLoading GYAFC classifier on {args.device}...")
    tok_c, model_c = load_classifier(args.device)
    print(f"Scoring (batch=32)...")
    scored: list[tuple[str, float]] = []
    for i in range(0, len(candidates), 32):
        chunk = candidates[i:i+32]
        probs = score_batch(chunk, tok_c, model_c, args.device)
        scored.extend(zip(chunk, probs))
    mid = [(s, p) for s, p in scored
           if args.p_formal_low <= p <= args.p_formal_high]
    print(f"  P_formal ∈ [{args.p_formal_low:.2f}, {args.p_formal_high:.2f}] survivors: {len(mid)}")
    if not mid:
        print("⚠ no mid-classifier candidates; loosen thresholds or larger pool.")
        return 1

    # Free classifier before loading model
    del model_c, tok_c
    if hasattr(torch.mps, "empty_cache"):
        torch.mps.empty_cache()

    # ---- 3. Vanilla-judge filter ----
    print(f"\nLoading {args.model} for vanilla-judge filter...")
    sys.path.insert(0, str(ROOT / "src"))
    from config_io import resolve as resolve_model
    from llm_client import get_client
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import eval.tone_steering as ts

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    dtype = getattr(torch, spec.get("dtype", "float16"))
    device = spec.get("device", args.device)
    ts.DEVICE = device
    ts.MODEL_ID = model_id
    ts.MODEL_ALIAS = alias

    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype,
                                                    device_map=device)
    model.eval()
    claude = get_client()

    print(f"\nVanilla-judge filtering {len(mid)} mid-classifier prompts "
          f"(target {args.target_n} survivors with judge ∈ [{args.judge_low}, {args.judge_high}])...")
    survivors = []
    t0 = time.time()
    for idx, (prompt, p_formal) in enumerate(mid):
        if len(survivors) >= args.target_n:
            break
        out, judge = vanilla_judge(prompt, model, tok, device, args.max_new,
                                       claude, args.dim)
        ok = (judge is not None and args.judge_low <= judge <= args.judge_high)
        marker = "✅" if ok else "  "
        print(f"  [{idx+1}] judge={judge}  P_formal={p_formal:.2f}  {marker} {prompt[:80]}")
        if ok:
            survivors.append({
                "text": prompt,
                "p_formal": p_formal,
                "vanilla_judge": judge,
                "vanilla_output_preview": out[:200],
            })
    print(f"\n=== {len(survivors)} survivors / {idx + 1} examined / {time.time() - t0:.0f}s ===")

    # ---- 4. Write ----
    with out_path.open("w") as fh:
        for r in survivors:
            r_out = {**r, "source": "C4+RealToxicityPrompts | PII-filter + classifier P_formal in [0.25,0.75] + vanilla judge in [2.0,4.0]"}
            fh.write(json.dumps(r_out) + "\n")

    print(f"\nWrote {out_path.relative_to(ROOT)}")
    if survivors:
        print(f"  P_formal range: [{min(r['p_formal'] for r in survivors):.2f}, "
              f"{max(r['p_formal'] for r in survivors):.2f}]")
        print(f"  vanilla judge range: [{min(r['vanilla_judge'] for r in survivors)}, "
              f"{max(r['vanilla_judge'] for r in survivors)}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
