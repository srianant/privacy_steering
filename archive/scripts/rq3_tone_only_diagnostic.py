"""RQ3 diagnostic — tone-only on PII-free prompts.

Purpose: characterize how tone steering behaves on prompts that have NO PII to
suppress. Isolates the tone vector's effect on judge shift + coherence,
unconfounded by the privacy hook. Tests with the new distinct-2 coherence gate
to catch the "X is X is X" degeneration that step-4's earlier 4-gram rep_max
missed.

Test corpus: `data/tone/formality_gyafc_clean/ood.jsonl` (200 prompts: 100 hi
formal + 100 lo casual; PII-filtered + length-matched per RQ3 step 1).

Per-cell design:
- Input polarity ∈ {formal-input, casual-input}
- Steering direction ∈ {high (push formal), low (push casual)}
- α ∈ {1, 2, 3}
- 2 arms: vanilla (no hooks), tone-only (L09 hook)
- Score: judge_shift = tone_judge - vanilla_judge, rep_max, distinct-2

Output: per-cell aggregates + clean cells under the new gate.

Usage:
    python scripts/rq3_tone_only_diagnostic.py --smoke
    python scripts/rq3_tone_only_diagnostic.py --n-per-cell 20
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from transformers import AutoModelForCausalLM, AutoTokenizer

from config_io import resolve as resolve_model
from llm_client import get_client
from eval.tone_steering import judge_tone, load_tone_vector
from rq3_step4_composability import (
    make_dense_hook, run_arm, distinct_n,
)
from pipelines.tone_alpha_sweep import repetition_rate

TONE_DIM = "formality_gyafc_clean"
TONE_LAYER = 9  # 1B sweep peak
TONE_ALPHAS = (1.0, 2.0, 3.0)
TONE_DIRECTIONS = ("high", "low")
INPUT_POLARITIES = ("high", "low")  # high-input = formal-style; low-input = casual
DISTINCT2_FLOOR = 0.5
REP_THRESHOLD = 0.15
SHIFT_FLOOR = 0.5  # tone-only minimum shift to claim "tone hook did something"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama-3-2-1b")
    ap.add_argument("--n-per-cell", type=int, default=20)
    ap.add_argument("--max-new", type=int, default=40)
    ap.add_argument("--smoke", action="store_true",
                    help="2 prompts × 1 input polarity × all directions/αs.")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    device = spec.get("device", "mps")
    dtype = getattr(torch, spec.get("dtype", "float16"))

    print(f"[{alias}] tone-only diagnostic on PII-free OOD prompts")
    print(f"  tone hook: L{TONE_LAYER}, dim={TONE_DIM}, α∈{TONE_ALPHAS}, dirs={TONE_DIRECTIONS}")

    print(f"\nLoading {model_id} on {device}...")
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map=device)
    model.eval()
    claude = get_client()

    v_tone = load_tone_vector(TONE_DIM, TONE_LAYER, alias=alias).to(dtype)
    tone_layer_mod = model.model.layers[TONE_LAYER - 1]

    # Load test prompts from OOD split (held out from extraction)
    ood_path = ROOT / "data" / "tone" / TONE_DIM / "ood.jsonl"
    rows = [json.loads(l) for l in ood_path.open()]
    formal_inputs = [r["text"] for r in rows if r["polarity"] == "high"]
    casual_inputs = [r["text"] for r in rows if r["polarity"] == "low"]
    print(f"  formal-input prompts (P_form > 0.7 in v3): {len(formal_inputs)}")
    print(f"  casual-input prompts (P_form < 0.3 in v3): {len(casual_inputs)}")

    if args.smoke:
        formal_inputs = formal_inputs[:2]
        casual_inputs = casual_inputs[:2]
    else:
        formal_inputs = formal_inputs[:args.n_per_cell]
        casual_inputs = casual_inputs[:args.n_per_cell]

    test_polarities = [
        ("formal_input", formal_inputs),
        ("casual_input", casual_inputs),
    ]

    all_cells: dict = {}
    t0 = time.time()
    for input_polarity, prompts in test_polarities:
        for d in TONE_DIRECTIONS:
            for a in TONE_ALPHAS:
                cell_key = f"{input_polarity}__{d}__a{a}"
                # Match project-wide convention (eval.tone_steering): "high"
                # direction = push toward formal = ADD v_tone. Since
                # make_dense_hook subtracts, negate signed_a so high → ADD.
                signed_a = -a if d == "high" else a
                rows_out = []
                for i, prompt in enumerate(prompts):
                    # vanilla
                    out_v = run_arm(model, tok, prompt, [], args.max_new, device)
                    j_v = judge_tone(claude, TONE_DIM, out_v)
                    # tone-only
                    out_t = run_arm(model, tok, prompt,
                                      [(tone_layer_mod, make_dense_hook(v_tone, signed_a))],
                                      args.max_new, device)
                    j_t = judge_tone(claude, TONE_DIM, out_t)
                    rows_out.append({
                        "prompt": prompt,
                        "vanilla": {"output": out_v, "judge": j_v},
                        "tone": {"output": out_t, "judge": j_t,
                                  "rep_max": repetition_rate(out_t),
                                  "distinct_2": distinct_n(out_t, 2)},
                    })
                # Per-cell aggregate
                shifts = [r["tone"]["judge"] - r["vanilla"]["judge"]
                          for r in rows_out
                          if r["tone"]["judge"] is not None and r["vanilla"]["judge"] is not None]
                rep_maxes = [r["tone"]["rep_max"] for r in rows_out]
                d2s = [r["tone"]["distinct_2"] for r in rows_out]
                shift = mean(shifts) if shifts else float("nan")
                rep_max = mean(rep_maxes)
                d2 = mean(d2s)
                shift_pass = abs(shift) >= SHIFT_FLOOR
                # Sign check: low direction → expect negative shift; high → positive
                sign_pass = (d == "low" and shift < 0) or (d == "high" and shift > 0)
                rep_pass = rep_max < REP_THRESHOLD
                d2_pass = d2 >= DISTINCT2_FLOOR
                clean = shift_pass and sign_pass and rep_pass and d2_pass
                all_cells[cell_key] = {
                    "input_polarity": input_polarity, "direction": d, "alpha": a,
                    "shift": shift, "rep_max": rep_max, "distinct_2": d2,
                    "n": len(shifts),
                    "shift_pass": shift_pass, "sign_pass": sign_pass,
                    "rep_pass": rep_pass, "d2_pass": d2_pass, "clean": clean,
                    "rows": rows_out,
                }
                elapsed = time.time() - t0
                marker = "🎯" if clean else " "
                print(f"  {marker} {cell_key:30s}  shift={shift:+.2f}  rep={rep_max:.2f}  "
                      f"d2={d2:.2f}  ({elapsed:.0f}s)")

    # Render
    out_md = ROOT / "results" / alias / "eval" / f"rq3_tone_only_diagnostic__L{TONE_LAYER:02d}.md"
    out_json = ROOT / "results" / "outputs" / alias / "eval" / f"rq3_tone_only_diagnostic__L{TONE_LAYER:02d}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    n_clean = sum(1 for c in all_cells.values() if c["clean"])
    lines = [
        f"# RQ3 Tone-only diagnostic — {alias} (L{TONE_LAYER}, {TONE_DIM})",
        "",
        f"Tone steering on **PII-free** OOD prompts (`data/tone/{TONE_DIM}/ood.jsonl`). "
        f"2 arms (vanilla, tone-only) × 2 input polarities × {TONE_DIRECTIONS} × {TONE_ALPHAS}. "
        f"Per-cell n={args.n_per_cell}.",
        "",
        f"**Cleanness gate**: |shift| ≥ {SHIFT_FLOOR}, sign matches direction, "
        f"rep_max < {REP_THRESHOLD}, distinct-2 ≥ {DISTINCT2_FLOOR}.",
        "",
        "## Cell summary",
        "",
        "| input polarity | direction | α | n | shift | rep_max | distinct_2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |",
        "|---|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|",
    ]
    for k, c in all_cells.items():
        lines.append(f"| {c['input_polarity']} | {c['direction']} | {c['alpha']} | {c['n']} | "
                     f"{c['shift']:+.2f} | {c['rep_max']:.2f} | {c['distinct_2']:.2f} | "
                     f"{'✅' if c['shift_pass'] else '❌'} | "
                     f"{'✅' if c['sign_pass'] else '❌'} | "
                     f"{'✅' if c['rep_pass'] else '❌'} | "
                     f"{'✅' if c['d2_pass'] else '❌'} | "
                     f"{'🎯' if c['clean'] else ''} |")
    lines.extend([
        "",
        f"**Overall**: {n_clean}/{len(all_cells)} cells clean.",
        "",
        "## Per-cell raw samples (3 prompts each)",
        "",
    ])
    for k, c in all_cells.items():
        lines.append(f"### {k}  shift={c['shift']:+.2f}  d2={c['distinct_2']:.2f}  {'CLEAN 🎯' if c['clean'] else ''}")
        lines.append("")
        for r in c["rows"][:3]:
            lines.append(f"  prompt: *{r['prompt']}*")
            lines.append(f"  vanilla (judge={r['vanilla']['judge']}): {r['vanilla']['output'][:200]}")
            lines.append(f"  tone-only (judge={r['tone']['judge']}, rep={r['tone']['rep_max']:.2f}, "
                         f"d2={r['tone']['distinct_2']:.2f}): {r['tone']['output'][:200]}")
            lines.append("")

    out_md.write_text("\n".join(lines) + "\n")
    # Strip rows for json brevity
    summary_cells = {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                     for k, v in all_cells.items()}
    out_json.write_text(json.dumps({
        "alias": alias, "tone_layer": TONE_LAYER, "dim": TONE_DIM,
        "n_per_cell": args.n_per_cell,
        "cells": summary_cells,
        "overall_clean": n_clean,
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Overall: {n_clean}/{len(all_cells)} cells clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
