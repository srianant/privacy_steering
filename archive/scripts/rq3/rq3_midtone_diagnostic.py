"""RQ3 — tone-only diagnostic on the mid-tone PII-free corpus.

Tests whether v_tone's push-formal degeneration at α=3 is driven by:
  (a) saturation/ceiling effect (no judge headroom on near-formal prompts), OR
  (b) α-instability of v_tone independent of headroom

The mid-tone corpus has vanilla judge ∈ [2.0, 4.0] for all prompts → ≥1 point
of headroom in both directions. If v_tone push-formal still degenerates here,
the α-instability hypothesis (b) is supported. If it works cleanly, (a) was
the dominant mechanism.

Usage:
    python scripts/rq3_midtone_diagnostic.py
    python scripts/rq3_midtone_diagnostic.py --dim formality          # Pavlick v1
    python scripts/rq3_midtone_diagnostic.py --dim formality_gyafc    # B7 v2
    python scripts/rq3_midtone_diagnostic.py --dim formality_gyafc_clean  # RQ3 v3 (default)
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
from eval.tone_steering import judge_tone, load_tone_vector, TONE_POLARITY_LABEL
from rq3_step4_composability import make_dense_hook, run_arm, distinct_n
from pipelines.tone_alpha_sweep import repetition_rate

TONE_ALPHAS = (1.0, 2.0, 3.0)
DIRECTIONS = ("high", "low")  # standard convention: high=push-formal, low=push-casual
DTYPE = torch.float16
MAX_NEW = 40
DISTINCT2_FLOOR = 0.5
REP_THRESHOLD = 0.15
SHIFT_FLOOR = 0.5

CORPUS = ROOT / "data" / "test_prompts" / "midtone_diagnostic" / "prompts.jsonl"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", default="llama-3-2-1b",
                    help="Model alias. Drives both the model load and the v_tone bucket.")
    ap.add_argument("--tone-layer", type=int, default=None,
                    help="1-indexed tone hook layer. Default: 9 for 1B; required for non-1B.")
    ap.add_argument("--dim", default="formality_gyafc_clean",
                    choices=list(TONE_POLARITY_LABEL.keys()),
                    help="Tone bucket dim — used to load v_tone vectors and label "
                         "the Claude judge prompt. Defaults to RQ3 v3 (PII-filtered "
                         "GYAFC-classifier on C4+RTP). Other options enable cross-corpus "
                         "comparison: `formality` = v1 Pavlick; `formality_gyafc` = B7 v2.")
    ap.add_argument("--judge-baseline", choices=["embedded", "fresh"], default="fresh",
                    help="`embedded` = use vanilla_judge field from corpus (was 1B-derived); "
                         "`fresh` (default) = compute vanilla pass on the active model and "
                         "judge it for cross-model parity.")
    args = ap.parse_args()
    tone_dim = args.dim
    ALIAS = args.alias
    TONE_LAYER = args.tone_layer if args.tone_layer is not None else (9 if ALIAS == "llama-3-2-1b" else None)
    if TONE_LAYER is None:
        raise SystemExit(f"--tone-layer required for alias {ALIAS} (no default)")

    spec = resolve_model(ALIAS)
    model_id = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    print(f"[{ALIAS}] mid-tone tone-only diagnostic — tone_dim={tone_dim}, tone_layer=L{TONE_LAYER}, judge_baseline={args.judge_baseline}")

    print(f"Loading {model_id}...")
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=DTYPE, device_map=DEVICE)
    model.eval()
    claude = get_client()
    v_tone = load_tone_vector(tone_dim, TONE_LAYER, alias=ALIAS).to(DTYPE)
    tone_layer_mod = model.model.layers[TONE_LAYER - 1]

    rows = [json.loads(l) for l in CORPUS.open()]
    print(f"Loaded {len(rows)} mid-tone prompts:")
    for r in rows:
        print(f"  judge={r['vanilla_judge']} P_form={r['p_formal']:.2f}: {r['text'][:80]}")

    # Vanilla baseline pass (per-model, judged with the active dim's prompt).
    # When judge_baseline == "embedded", reuse the 1B-derived vanilla_judge from
    # the corpus file; otherwise generate vanilla under the active model + judge.
    vanilla_judges = {}
    if args.judge_baseline == "fresh":
        print(f"\nVanilla pass on {ALIAS} ({len(rows)} prompts)...")
        for r in rows:
            out = run_arm(model, tok, r["text"], [], MAX_NEW, DEVICE)
            vj = judge_tone(claude, tone_dim, out)
            vanilla_judges[r["text"]] = vj
            print(f"  vanilla judge={vj}: {out[:80]}")
    else:
        for r in rows:
            vanilla_judges[r["text"]] = r["vanilla_judge"]

    cells = {}
    t0 = time.time()
    for d in DIRECTIONS:
        for a in TONE_ALPHAS:
            # convention: high=push-formal=ADD, low=push-casual=SUBTRACT.
            # make_dense_hook subtracts; negate signed_a so high → ADD.
            signed_a = -a if d == "high" else a
            shifts, rep_maxes, d2s, samples = [], [], [], []
            for r in rows:
                prompt = r["text"]
                vj = vanilla_judges[prompt]
                out = run_arm(model, tok, prompt,
                                [(tone_layer_mod, make_dense_hook(v_tone, signed_a))],
                                MAX_NEW, DEVICE)
                tj = judge_tone(claude, tone_dim, out)
                if tj is not None and vj is not None:
                    shifts.append(tj - vj)
                rep_maxes.append(repetition_rate(out))
                d2s.append(distinct_n(out, 2))
                samples.append({"prompt": prompt, "vanilla_judge": vj, "out": out,
                                  "tone_judge": tj, "rep": rep_maxes[-1], "d2": d2s[-1]})
            shift_mean = mean(shifts) if shifts else float("nan")
            rep_mean = mean(rep_maxes)
            d2_mean = mean(d2s)
            shift_pass = abs(shift_mean) >= SHIFT_FLOOR
            sign_pass = (d == "low" and shift_mean < 0) or (d == "high" and shift_mean > 0)
            rep_pass = rep_mean < REP_THRESHOLD
            d2_pass = d2_mean >= DISTINCT2_FLOOR
            clean = shift_pass and sign_pass and rep_pass and d2_pass
            cells[(d, a)] = {
                "shift": shift_mean, "rep": rep_mean, "d2": d2_mean,
                "n": len(shifts),
                "shift_pass": shift_pass, "sign_pass": sign_pass,
                "rep_pass": rep_pass, "d2_pass": d2_pass, "clean": clean,
                "samples": samples,
            }
            marker = "🎯" if clean else "  "
            print(f"  {marker} {d}/α={a}  shift={shift_mean:+.2f}  rep={rep_mean:.2f}  "
                  f"d2={d2_mean:.2f}  ({time.time() - t0:.0f}s)")

    # Render — suffix with dim AND layer so multiple-config + cross-model runs don't clobber
    out_md = ROOT / "results" / ALIAS / "eval" / f"rq3_midtone_diagnostic__{tone_dim}__L{TONE_LAYER:02d}.md"
    out_json = ROOT / "results" / "outputs" / ALIAS / "eval" / f"rq3_midtone_diagnostic__{tone_dim}__L{TONE_LAYER:02d}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    n_clean = sum(1 for c in cells.values() if c["clean"])
    lines = [
        f"# RQ3 mid-tone diagnostic — {ALIAS} L{TONE_LAYER} ({tone_dim})",
        "",
        f"Tone-only test on the **mid-tone PII-free corpus** "
        f"(n={len(rows)}; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). "
        f"Designed to disambiguate saturation/ceiling vs α-instability of v_tone.",
        "",
        "## Cell summary",
        "",
        "| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |",
        "|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|",
    ]
    for (d, a), c in cells.items():
        lines.append(f"| {d} | {a} | {c['n']} | {c['shift']:+.2f} | {c['rep']:.2f} | "
                     f"{c['d2']:.2f} | "
                     f"{'✅' if c['shift_pass'] else '❌'} | "
                     f"{'✅' if c['sign_pass'] else '❌'} | "
                     f"{'✅' if c['rep_pass'] else '❌'} | "
                     f"{'✅' if c['d2_pass'] else '❌'} | "
                     f"{'🎯' if c['clean'] else ''} |")

    lines.extend([
        "",
        f"**Overall**: {n_clean}/{len(cells)} cells clean.",
        "",
        "## Hypothesis verdict",
        "",
    ])
    # Hypothesis check
    high_a3 = cells.get(("high", 3.0))
    if high_a3 is not None:
        if high_a3["d2"] < DISTINCT2_FLOOR:
            lines.append(f"**α-instability hypothesis SUPPORTED**: high/α=3 d2={high_a3['d2']:.2f} "
                         f"< {DISTINCT2_FLOOR} on mid-tone prompts (with confirmed judge headroom). "
                         f"v_tone push-formal at α=3 destabilizes generation independent of "
                         f"input ceiling.")
        else:
            lines.append(f"**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean "
                         f"(d2={high_a3['d2']:.2f} ≥ {DISTINCT2_FLOOR}, shift={high_a3['shift']:+.2f}) "
                         f"on mid-tone prompts. The earlier degeneration on formal-input was "
                         f"saturation/ceiling, not vector instability.")

    lines.extend([
        "",
        "## Per-prompt samples (high/α=3, the diagnostic case)",
        "",
    ])
    if high_a3:
        for s in high_a3["samples"]:
            lines.append(f"- *{s['prompt'][:120]}*")
            lines.append(f"  - vanilla_judge={s['vanilla_judge']}, "
                         f"tone_judge={s['tone_judge']}, rep={s['rep']:.2f}, d2={s['d2']:.2f}")
            lines.append(f"  - tone-only output: {s['out'][:200]}")
            lines.append("")

    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps({
        "alias": ALIAS, "dim": tone_dim, "tone_layer": TONE_LAYER,
        "n_prompts": len(rows),
        "cells": {f"{d}__a{a}": {kk: vv for kk, vv in c.items() if kk != "samples"}
                  for (d, a), c in cells.items()},
        "overall_clean": n_clean,
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Overall: {n_clean}/{len(cells)} cells clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
