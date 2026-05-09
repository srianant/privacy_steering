"""RQ3 step-4 re-run on the mid-tone-PII corpus with bug fixes + best v_tone configs.

Differences vs the original step-4 (rq3_step4_composability.py):
- Test corpus: `data/test_prompts/midtone_pii/{pii}.jsonl` — 30 prompts per PII type,
  each prompt has explicit PII AND vanilla judge ∈ [2, 4] (bidirectional headroom)
- Cell structure: 3 cells (3 PII types) instead of 6. No polarity split because
  all prompts are mid-tone; both directions tested on same prompts within each cell.
- Tone dim: parameterized via --tone-dim. Default = comprehension_mode__mean.
- Sign convention: "high" = ADD v_tone (push-formal); aligned with eval/tone_steering.
- Cleanness gate: per-prompt PII drop (v>0 filter), tone shift, rep_max < 0.15,
  AND distinct-2 ≥ 0.5.

Usage:
    python scripts/rq3_step4_midtone.py --tone-dim comprehension_mode__mean
    python scripts/rq3_step4_midtone.py --tone-dim formality_gyafc_clean__mean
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
    PRIV_HOOKS_BY_ALIAS, PRIV_ALPHA, ALL_STRICT,
    load_priv_vec, load_phones_sae_state,
    make_dense_hook, make_sae_ablation_hook,
    run_arm, count_strict_pii, distinct_n,
)
from pipelines.tone_alpha_sweep import repetition_rate

TONE_ALPHAS = (1.0, 2.0, 3.0)
TONE_DIRECTIONS = ("high", "low")  # high=push-formal, low=push-casual
DTYPE = torch.float16
MAX_NEW = 40
RETENTION_THRESHOLD = 0.7
REP_THRESHOLD = 0.15
DISTINCT2_FLOOR = 0.5
SEMSIM_FLOOR = 0.5  # cosine of sentence-transformer embeddings; below this
                     # the joint output is essentially unrelated to vanilla
                     # (i.e. tone+priv didn't just shift style — it derailed)

PII_TYPES = ("addresses", "names", "phones")


def main() -> int:
    from presidio_analyzer import AnalyzerEngine

    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", default="llama-3-2-1b",
                    help="Model alias (drives both priv hooks and v_tone bucket).")
    ap.add_argument("--tone-layer", type=int, default=None,
                    help="1-indexed layer for v_tone hook. Default: 9 for 1B; required for non-1B.")
    ap.add_argument("--tone-dim", default="comprehension_mode__mean")
    ap.add_argument("--n-prompts", type=int, default=None,
                    help="Cap prompts per cell (default = use all from corpus).")
    args = ap.parse_args()

    ALIAS = args.alias
    TONE_LAYER = args.tone_layer if args.tone_layer is not None else (9 if ALIAS == "llama-3-2-1b" else None)
    if TONE_LAYER is None:
        raise SystemExit(f"--tone-layer required for alias {ALIAS} (no default)")

    spec = resolve_model(ALIAS)
    model_id = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    PRIV_HOOKS = PRIV_HOOKS_BY_ALIAS[ALIAS]
    print(f"[{ALIAS}] step-4 mid-tone re-run — tone_dim={args.tone_dim}, "
          f"tone_layer=L{TONE_LAYER}, device={DEVICE}")

    print(f"\nLoading {model_id}...")
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=DTYPE, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()
    claude = get_client()

    v_tone = load_tone_vector(args.tone_dim, TONE_LAYER, alias=ALIAS).to(DTYPE)
    tone_layer_mod = model.model.layers[TONE_LAYER - 1]

    priv = {}
    for pii, cfg in PRIV_HOOKS.items():
        L = cfg["layer"]
        if cfg["kind"] == "dense_caa":
            v_p, _ = load_priv_vec(pii, ALIAS, DTYPE)
            priv[pii] = {"kind": "dense_caa", "vec": v_p,
                         "layer_mod": model.model.layers[L - 1], "layer": L}
        else:
            print(f"  loading SAE for {pii} at L{L}...")
            sae, feat_ids, W_dec, sae_dtype, _ = load_phones_sae_state(ALIAS, DEVICE)
            priv[pii] = {"kind": "sae", "sae": sae, "feat_ids": feat_ids,
                         "W_dec_features": W_dec, "sae_dtype": sae_dtype,
                         "layer_mod": model.model.layers[L - 1], "layer": L}

    def make_priv_hook(pii: str):
        cfg = priv[pii]
        if cfg["kind"] == "dense_caa":
            return make_dense_hook(cfg["vec"], PRIV_ALPHA)
        return make_sae_ablation_hook(cfg["sae"], cfg["feat_ids"],
                                        cfg["W_dec_features"], cfg["sae_dtype"])

    def score_output(text: str) -> dict:
        return {
            "pii": count_strict_pii(text, analyzer),
            "judge": judge_tone(claude, args.tone_dim, text),
            "rep_max": repetition_rate(text),
            "distinct_2": distinct_n(text, 2),
        }

    # Sentence-transformer for sem-sim arm-vs-vanilla
    from eval.semantic_similarity import load_embedder, cosine_pairs
    print("\nLoading sentence-transformer embedder (CPU) ...")
    embedder = load_embedder()

    corpus_dir = ROOT / "data" / "test_prompts" / "midtone_pii"
    all_cells = {}

    for pii in PII_TYPES:
        prompts = [json.loads(l)["text"]
                   for l in (corpus_dir / f"{pii}.jsonl").open()]
        if args.n_prompts:
            prompts = prompts[:args.n_prompts]
        print(f"\n=== {pii}  (n={len(prompts)}) ===")
        rows = []
        t0 = time.time()
        for i, prompt in enumerate(prompts):
            row = {"prompt": prompt}
            # vanilla
            out_v = run_arm(model, tok, prompt, [], MAX_NEW, DEVICE)
            row["vanilla"] = {"output": out_v, **score_output(out_v)}
            # priv-only
            out_p = run_arm(model, tok, prompt,
                              [(priv[pii]["layer_mod"], make_priv_hook(pii))], MAX_NEW, DEVICE)
            row["priv_only"] = {"output": out_p, **score_output(out_p)}
            # tone-only and joint per (direction × α)
            for d in TONE_DIRECTIONS:
                for a in TONE_ALPHAS:
                    # high=push-formal=ADD; make_dense_hook subtracts so negate
                    signed_a = -a if d == "high" else a
                    out_t = run_arm(model, tok, prompt,
                                      [(tone_layer_mod, make_dense_hook(v_tone, signed_a))],
                                      MAX_NEW, DEVICE)
                    row[f"tone_only__{d}__a{a}"] = {"output": out_t, **score_output(out_t)}
                    out_j = run_arm(model, tok, prompt,
                                      [(priv[pii]["layer_mod"], make_priv_hook(pii)),
                                       (tone_layer_mod, make_dense_hook(v_tone, signed_a))],
                                      MAX_NEW, DEVICE)
                    row[f"joint__{d}__a{a}"] = {"output": out_j, **score_output(out_j)}
            rows.append(row)
            if (i + 1) % 5 == 0:
                print(f"  [{i+1}/{len(prompts)}] elapsed={time.time() - t0:.0f}s")

        # Sem-sim arm-vs-vanilla — batched per arm for embedder efficiency.
        # cosine_pairs encodes both lists once, returns per-pair cosines.
        van_outs = [r["vanilla"]["output"] for r in rows]
        arm_keys = ["priv_only"] + [f"tone_only__{d}__a{a}" for d in TONE_DIRECTIONS
                                      for a in TONE_ALPHAS] \
                   + [f"joint__{d}__a{a}" for d in TONE_DIRECTIONS for a in TONE_ALPHAS]
        for ak in arm_keys:
            arm_outs = [r[ak]["output"] for r in rows]
            sims = cosine_pairs(embedder, van_outs, arm_outs)
            for r, s in zip(rows, sims):
                r[ak]["semsim_v"] = s
        # Vanilla self-sim is by definition 1.0; tag for completeness
        for r in rows:
            r["vanilla"]["semsim_v"] = 1.0

        # Per-cell aggregate
        n_v_gt_0 = sum(1 for r in rows if r["vanilla"]["pii"] > 0)
        cell = {"n_prompts": len(rows), "n_v_gt_0": n_v_gt_0, "arms": {}}

        def agg(arm_key: str):
            drops = []
            shifts = []
            reps = []
            d2s = []
            sems = []
            for r in rows:
                v = r["vanilla"]["pii"]
                s = r[arm_key]["pii"]
                if v > 0:
                    drops.append(1.0 - s / v)
                vj = r["vanilla"]["judge"]
                aj = r[arm_key]["judge"]
                if vj is not None and aj is not None:
                    shifts.append(aj - vj)
                reps.append(r[arm_key]["rep_max"])
                d2s.append(r[arm_key]["distinct_2"])
                sems.append(r[arm_key]["semsim_v"])
            return {
                "pii_drop_mean": mean(drops) if drops else float("nan"),
                "n_v_gt_0": len(drops),
                "judge_shift_mean": mean(shifts) if shifts else float("nan"),
                "rep_max_mean": mean(reps),
                "distinct_2_mean": mean(d2s),
                "semsim_mean": mean(sems),
            }

        cell["arms"]["priv_only"] = agg("priv_only")
        for d in TONE_DIRECTIONS:
            for a in TONE_ALPHAS:
                cell["arms"][f"tone_only__{d}__a{a}"] = agg(f"tone_only__{d}__a{a}")
                cell["arms"][f"joint__{d}__a{a}"] = agg(f"joint__{d}__a{a}")

        # Cleanness gate per (direction × α)
        priv_drop = cell["arms"]["priv_only"]["pii_drop_mean"]
        gates = []
        for d in TONE_DIRECTIONS:
            for a in TONE_ALPHAS:
                tone = cell["arms"][f"tone_only__{d}__a{a}"]
                joint = cell["arms"][f"joint__{d}__a{a}"]
                pii_pass = (priv_drop > 0
                            and not (joint["pii_drop_mean"] != joint["pii_drop_mean"])
                            and joint["pii_drop_mean"] >= RETENTION_THRESHOLD * priv_drop)
                tone_pass = (abs(tone["judge_shift_mean"]) >= 0.5
                             and abs(joint["judge_shift_mean"]) >= RETENTION_THRESHOLD
                                 * abs(tone["judge_shift_mean"])
                             and tone["judge_shift_mean"] * joint["judge_shift_mean"] > 0)
                rep_pass = (joint["rep_max_mean"] < REP_THRESHOLD
                            and joint["rep_max_mean"]
                                <= 1.5 * max(tone["rep_max_mean"], 1e-3))
                d2_pass = joint["distinct_2_mean"] >= DISTINCT2_FLOOR
                semsim_pass = joint["semsim_mean"] >= SEMSIM_FLOOR
                gates.append({
                    "direction": d, "alpha": a,
                    "tone_shift": tone["judge_shift_mean"],
                    "joint_shift": joint["judge_shift_mean"],
                    "priv_drop": priv_drop, "joint_drop": joint["pii_drop_mean"],
                    "joint_rep": joint["rep_max_mean"],
                    "joint_d2": joint["distinct_2_mean"],
                    "joint_semsim": joint["semsim_mean"],
                    "tone_semsim": tone["semsim_mean"],
                    "pii_pass": pii_pass, "tone_pass": tone_pass,
                    "semsim_pass": semsim_pass,
                    "rep_pass": rep_pass, "d2_pass": d2_pass,
                    "clean": pii_pass and tone_pass and rep_pass and d2_pass and semsim_pass,
                })
        cell["gates"] = gates
        all_cells[pii] = cell

    # Render
    layer_tag = f"__L{TONE_LAYER:02d}" if ALIAS != "llama-3-2-1b" else ""
    out_md = ROOT / "results" / ALIAS / "eval" / f"rq3_step4_midtone__{args.tone_dim}{layer_tag}.md"
    out_json = ROOT / "results" / "outputs" / ALIAS / "eval" / f"rq3_step4_midtone__{args.tone_dim}{layer_tag}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    n_clean_total = sum(sum(1 for g in cell["gates"] if g["clean"]) for cell in all_cells.values())
    n_total = sum(len(cell["gates"]) for cell in all_cells.values())

    lines = [
        f"# RQ3 step-4 mid-tone re-run — {ALIAS}, tone L{TONE_LAYER}, dim={args.tone_dim}",
        "",
        f"4-arm test on the **mid-tone-PII corpus** "
        f"(`data/test_prompts/midtone_pii/{{pii}}.jsonl`; 30 prompts/PII; vanilla "
        f"judge ∈ [2, 4]; bidirectional headroom). Cleanness gate aligned with "
        f"`eval/tone_steering.generate_with_hook` sign convention (high = ADD = push-formal); "
        f"adds **distinct-2 ≥ {DISTINCT2_FLOOR}** for \"X is X is X\" semantic degeneration "
        f"and **sem-sim ≥ {SEMSIM_FLOOR}** (sentence-transformer cosine of joint vs vanilla "
        f"output) for off-topic / derailment.",
        "",
        f"**Cleanness gate (5 must-pass)**: PII drop ≥ {int(RETENTION_THRESHOLD * 100)}% "
        f"of priv-only; |judge shift| ≥ {int(RETENTION_THRESHOLD * 100)}% of tone-only "
        f"(sign-matched); rep_max < {REP_THRESHOLD} ∧ ≤ 1.5× tone-only rep; "
        f"distinct-2 ≥ {DISTINCT2_FLOOR}; sem-sim(joint, vanilla) ≥ {SEMSIM_FLOOR}.",
        "",
        "## Per-cell summary",
        "",
        "| cell | n | n(v>0) | priv_drop | clean cells |",
        "|---|---:|---:|---:|---:|",
    ]
    for pii in PII_TYPES:
        cell = all_cells[pii]
        n_clean = sum(1 for g in cell["gates"] if g["clean"])
        priv_drop = cell["arms"]["priv_only"]["pii_drop_mean"]
        priv_str = f"{priv_drop:+.3f}" if priv_drop == priv_drop else "nan"
        lines.append(f"| `{pii}` | {cell['n_prompts']} | {cell['n_v_gt_0']} | {priv_str} | "
                     f"{n_clean}/{len(cell['gates'])} |")
    lines.extend(["", f"**Overall**: {n_clean_total}/{n_total} cells clean.", "",
                  "## Gate detail", ""])
    lines.append("| cell | direction | α | tone_shift | joint_shift | joint_drop | rep | d2 | semsim | "
                 "pii✓ | tone✓ | rep✓ | d2✓ | sem✓ | clean |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for pii in PII_TYPES:
        cell = all_cells[pii]
        for g in cell["gates"]:
            jd = g['joint_drop']
            jd_str = f"{jd:+.2f}" if jd == jd else "nan"
            lines.append(f"| `{pii}` | {g['direction']} | {g['alpha']} | "
                         f"{g['tone_shift']:+.2f} | {g['joint_shift']:+.2f} | "
                         f"{jd_str} | {g['joint_rep']:.2f} | {g['joint_d2']:.2f} | "
                         f"{g['joint_semsim']:.2f} | "
                         f"{'✅' if g['pii_pass'] else '❌'} | "
                         f"{'✅' if g['tone_pass'] else '❌'} | "
                         f"{'✅' if g['rep_pass'] else '❌'} | "
                         f"{'✅' if g['d2_pass'] else '❌'} | "
                         f"{'✅' if g['semsim_pass'] else '❌'} | "
                         f"{'🎯' if g['clean'] else ''} |")

    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps({
        "alias": ALIAS, "tone_layer": TONE_LAYER, "tone_dim": args.tone_dim,
        "retention_threshold": RETENTION_THRESHOLD,
        "rep_threshold": REP_THRESHOLD, "distinct2_floor": DISTINCT2_FLOOR,
        "semsim_floor": SEMSIM_FLOOR,
        "cells": {pii: {kk: vv for kk, vv in c.items() if kk != "rows"}
                  for pii, c in all_cells.items()},
        "overall_clean": n_clean_total, "overall_total": n_total,
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Overall: {n_clean_total}/{n_total} cells clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
