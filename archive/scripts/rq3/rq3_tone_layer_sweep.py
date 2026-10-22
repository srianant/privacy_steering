"""RQ3 — tone layer sweep.

Step 2.5 showed that v_tone_clean at L12 produces shift = -0.65 at α=2 (low
direction) on 1B, well below the v1 cleanness threshold of |1.0| but above the
step 2.5 sanity gate of |0.5|. Open question: is L12 actually the right
layer for tone, or did the project lock it in early without a per-model sweep?

This script answers "what's the optimal tone-injection layer per model" for
the deployment use case. Iterates every layer × the proven `low` direction
× α=2, scores Claude judge on 20 NEUTRAL_PROMPTS. Reports per-layer judge shift
and identifies the peak.

Usage:
    python scripts/rq3_tone_layer_sweep.py --model llama-3-2-1b
    python scripts/rq3_tone_layer_sweep.py --model llama-3-2-1b --direction low --alpha 2
    python scripts/rq3_tone_layer_sweep.py --model llama-3-1-8b
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model
from eval.tone_steering import (
    NEUTRAL_PROMPTS,
    judge_tone,
    generate_with_hook,
    load_tone_vector,
)
from pipelines.tone_alpha_sweep import repetition_rate
from llm_client import get_client


def vec_suffix(alias: str, default: str = "llama-3-2-1b") -> str:
    return "" if alias == default else f"__{alias}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama-3-2-1b")
    ap.add_argument("--direction", default="low", choices=["high", "low"],
                    help="Tone direction. Step 2.5 showed `low` works on 1B; "
                         "high inert. Default low for cheapest informative sweep.")
    ap.add_argument("--alpha", type=float, default=2.0,
                    help="α for the tone hook (step 2.5 sweet spot).")
    ap.add_argument("--dim", default="formality_gyafc_clean",
                    help="Tone bucket dir name in `vectors/tone/`.")
    ap.add_argument("--n-prompts", type=int, default=20,
                    help="NEUTRAL_PROMPTS count (max 20).")
    ap.add_argument("--max-new", type=int, default=40)
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    device = spec.get("device", "mps")
    n_layers = spec["n_layers"]
    dtype = getattr(torch, spec.get("dtype", "float16"))

    # Override eval.tone_steering's globals
    import eval.tone_steering as _ts
    _ts.DEVICE = device
    _ts.MODEL_ID = model_id
    _ts.MODEL_ALIAS = alias

    print(f"[{alias}] tone layer sweep — dim={args.dim}, direction={args.direction}, "
          f"α={args.alpha}, n_prompts={args.n_prompts}, n_layers={n_layers}")

    print(f"Loading {model_id} on {device}...")
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map=device)
    model.eval()
    client = get_client()

    prompts = NEUTRAL_PROMPTS[:args.n_prompts]

    # Vanilla pass (once; layer-independent for the 0-hook case)
    print(f"\nVanilla pass over {len(prompts)} prompts...")
    vanilla_gens = [generate_with_hook(model, tok, p, [], 0) for p in prompts]
    vanilla_scores = [judge_tone(client, args.dim, g) for g in vanilla_gens]
    valid_van = [s for s in vanilla_scores if s is not None]
    vanilla_mean = mean(valid_van) if valid_van else float("nan")
    print(f"Vanilla judge mean = {vanilla_mean:.2f} (n={len(valid_van)})")

    signed_alpha = args.alpha if args.direction == "high" else -args.alpha

    # Per-layer sweep
    rows = []
    t0 = time.time()
    for L in range(n_layers):
        v = load_tone_vector(args.dim, L, alias=alias)
        steered_gens = [generate_with_hook(model, tok, p, [(v, signed_alpha)], L)
                         for p in prompts]
        steered_scores = [judge_tone(client, args.dim, g) for g in steered_gens]
        valid_s = [s for s in steered_scores if s is not None]
        steered_mean = mean(valid_s) if valid_s else float("nan")
        shift = steered_mean - vanilla_mean
        rep_rates = [repetition_rate(g) for g in steered_gens]
        rep_max = max(rep_rates) if rep_rates else 0.0
        rep_mean = mean(rep_rates) if rep_rates else 0.0
        elapsed = time.time() - t0
        print(f"  L{L:02d}  shift={shift:+.3f}  steered={steered_mean:.2f}  "
              f"rep_max={rep_max:.2f}  rep_mean={rep_mean:.2f}  ({elapsed:.0f}s)")
        rows.append({
            "layer": L, "shift": shift, "vanilla_mean": vanilla_mean,
            "steered_mean": steered_mean, "n_valid": len(valid_s),
            "rep_max": rep_max, "rep_mean": rep_mean,
        })

    # Find peak — biggest |shift| with rep_max under threshold
    REP_THRESHOLD = 0.15
    candidates = [r for r in rows if r["rep_max"] < REP_THRESHOLD]
    if candidates:
        peak = max(candidates, key=lambda r: abs(r["shift"]))
    else:
        peak = max(rows, key=lambda r: abs(r["shift"]))

    # Render report
    out_md = ROOT / "results" / alias / "eval" / f"tone_layer_sweep__{args.dim}__{args.direction}.md"
    out_json = ROOT / "results" / "outputs" / alias / "eval" / f"tone_layer_sweep__{args.dim}__{args.direction}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    deployed_l_tone = (3 * n_layers) // 4
    lines = [
        f"# Tone layer sweep — {alias} ({args.dim}, direction={args.direction}, α={args.alpha})",
        "",
        f"Per-layer Claude tone-judge shift on {len(prompts)} NEUTRAL_PROMPTS. Hook subtracts "
        f"{'+' if args.direction == 'high' else '-'}α·v_tone at the indicated layer; generation "
        f"continues with no further hook intervention. v_tone extracted from `vectors/tone/"
        f"{args.dim}{vec_suffix(alias)}/`. Vanilla judge mean = {vanilla_mean:.2f}.",
        "",
        f"**Project-locked tone layer (75% depth) for this model: L{deployed_l_tone}.** "
        f"This sweep tests whether L{deployed_l_tone} is actually the right layer.",
        "",
        "| layer | shift | steered mean | rep_max | rep_mean | flag |",
        "|---:|---:|---:|---:|---:|:---:|",
    ]
    for r in rows:
        flag = "🎯 deployed" if r["layer"] == deployed_l_tone else ""
        if r["layer"] == peak["layer"]:
            flag += " 🏆 peak"
        if r["rep_max"] >= REP_THRESHOLD:
            flag += " ⚠ rep"
        lines.append(f"| L{r['layer']:02d} | {r['shift']:+.3f} | {r['steered_mean']:.2f} | "
                     f"{r['rep_max']:.2f} | {r['rep_mean']:.2f} | {flag} |")

    lines.extend([
        "",
        "## Headline",
        "",
        f"**Peak shift**: L{peak['layer']:02d}, shift = {peak['shift']:+.3f}, rep_max = {peak['rep_max']:.2f}.",
        f"**Deployed layer** (L{deployed_l_tone}, 75% depth): shift = "
        f"{rows[deployed_l_tone]['shift']:+.3f}, rep_max = {rows[deployed_l_tone]['rep_max']:.2f}.",
        f"**Δ vs deployed**: peak is {abs(peak['shift']) - abs(rows[deployed_l_tone]['shift']):+.3f} better in absolute shift.",
        "",
    ])
    if peak["layer"] != deployed_l_tone:
        lines.append(f"**Recommendation**: shift L_tone from L{deployed_l_tone} to L{peak['layer']:02d} "
                     f"for {alias} deployment. Re-run RQ3 step 4 (joint composability) at the new layer.")
    else:
        lines.append(f"**Recommendation**: L{deployed_l_tone} is already optimal for tone steering on {alias}; "
                     f"no layer change needed. RQ3 step 4 can proceed at the locked layer.")

    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps({
        "alias": alias, "dim": args.dim, "direction": args.direction, "alpha": args.alpha,
        "n_prompts": len(prompts), "vanilla_mean": vanilla_mean,
        "peak_layer": peak["layer"], "peak_shift": peak["shift"],
        "deployed_l_tone": deployed_l_tone,
        "rows": rows,
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Wrote {out_json.relative_to(ROOT)}")
    print(f"Peak: L{peak['layer']:02d} shift={peak['shift']:+.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
