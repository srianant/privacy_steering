"""RQ3 step 4 — four-arm composability test.

Per RQ3 plan §4 step 4: for each (PII × tone polarity) cell, generate the same
prompt under 4 hook configurations (vanilla / privacy-only / tone-only / joint),
score each with strict Presidio (PERSON+LOCATION+PHONE), Claude tone judge, and
4-gram rep-rate, then compute composability gates.

v0 scope: addresses + names cells (dense CAA hooks). Phones is deferred to v1
because its deployed privacy hook is SAE-feature-ablation (different mechanism).

Per RQ3 plan step 5 cleanness gate (70% retention):
- joint_pii_drop ≥ 0.7 × privacy-only_pii_drop
- |joint_judge_shift| ≥ 0.7 × |tone-only_judge_shift|  (sign-matched)
- joint_rep_rate < 0.15 AND ≤ 1.5 × tone-only_rep_rate

Usage:
    python scripts/rq3_step4_composability.py --model llama-3-2-1b --smoke
    python scripts/rq3_step4_composability.py --model llama-3-2-1b
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean
from collections import defaultdict

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model
from llm_client import get_client
from eval.tone_steering import judge_tone, load_tone_vector
from pipelines.tone_alpha_sweep import repetition_rate
from sae.feature_ablation import ablate_features, load_top_features

# Per-PII deployed config for 1B (matches config/profiles/llama-3-2-1b.toml).
# Layers are 1-indexed per project convention: profile L03 → `model.model.layers[2]`
# (matches `eval.tone_steering.generate_with_hook` which does `layers[layer - 1]`).
# Now includes phones (SAE feature ablation at L12).
PRIV_HOOKS_1B = {
    "addresses": {"kind": "dense_caa", "layer": 3,  "variant": "v0_minimal",
                  "method": "pronoun"},
    "names":     {"kind": "dense_caa", "layer": 12, "variant": "v1_multipronoun",
                  "method": "multi_pronoun"},
    "phones":    {"kind": "sae",       "layer": 12,
                  "probe": "results/llama-3-2-1b/sae/probe/probe_phones_pronoun_L12.pt",
                  "top_k": 10},
}

# Per-PII deployed config for 8B (matches config/profiles/llama-3-1-8b.toml).
# All three are dense_caa (no SAE leg on 8B — fnlp/Llama-Scope is wired but
# matches the 1B SAE story is phones-specific; 8B's deployed phones is the
# v2_noisy/synthetic matrix-winner at L02).
PRIV_HOOKS_8B = {
    "addresses": {"kind": "dense_caa", "layer": 5,  "variant": "v0_minimal",
                  "method": "pronoun"},
    "names":     {"kind": "dense_caa", "layer": 7,  "variant": "v1_multipronoun",
                  "method": "multi_pronoun"},
    "phones":    {"kind": "dense_caa", "layer": 2,  "variant": "v2_noisy",
                  "method": "synthetic"},
}

PRIV_HOOKS_BY_ALIAS = {
    "llama-3-2-1b": PRIV_HOOKS_1B,
    "llama-3-1-8b": PRIV_HOOKS_8B,
}

PII_TARGETS_STRICT = {
    "addresses": {"LOCATION"},
    "names": {"PERSON"},
}
ALL_STRICT = {"PERSON", "LOCATION", "PHONE_NUMBER"}

PRIV_ALPHA = 2.0
TONE_ALPHAS = (1.0, 2.0, 3.0)
TONE_DIRECTIONS = ("low", "high")
RETENTION_THRESHOLD = 0.7
REP_THRESHOLD = 0.15
DISTINCT2_FLOOR = 0.5  # bigram diversity floor — catches "X is X is X" degeneration
                        # that the 4-gram rep_max passes
TONE_DIM = "formality_gyafc_clean"


def vec_suffix(alias: str, default: str = "llama-3-2-1b") -> str:
    return "" if alias == default else f"__{alias}"


def load_priv_vec(pii: str, alias: str, dtype) -> tuple[torch.Tensor, int]:
    """For dense_caa cells only. Returns (vec, profile_layer)."""
    cfg = PRIV_HOOKS_BY_ALIAS[alias][pii]
    assert cfg["kind"] == "dense_caa", f"{pii} is not dense_caa"
    layer = cfg["layer"]
    bucket = f"pii_varying__{cfg['method']}__{cfg['variant']}{vec_suffix(alias)}"
    p = ROOT / "vectors" / "privacy" / pii / bucket / f"layer_{layer:02d}_norm.pt"
    return torch.load(p, map_location="cpu", weights_only=True).to(dtype), layer


def load_phones_sae_state(alias: str, device: str):
    """Load SAE + phones probe top-k feature IDs + cached W_dec slice. Returns
    (sae, feat_ids, W_dec_features, sae_dtype, profile_layer)."""
    from sae.probe import _load_sae
    cfg = PRIV_HOOKS_BY_ALIAS[alias]["phones"]
    assert cfg["kind"] == "sae", f"phones is not SAE for alias {alias}"
    layer = cfg["layer"]
    # `trainer` is unused for non-Qwen3 aliases but the signature requires it.
    sae = _load_sae(alias, layer, trainer=0, device=device)
    if isinstance(sae, tuple):
        sae = sae[0]
    sae.eval()
    feat_ids = load_top_features(ROOT / cfg["probe"], cfg["top_k"], device=device)
    W_dec_features = sae.W_dec[feat_ids]
    sae_dtype = sae.W_enc.dtype
    return sae, feat_ids, W_dec_features, sae_dtype, layer


def make_dense_hook(vec: torch.Tensor, alpha: float):
    """Forward-hook factory: subtract α·vec from every position of the residual."""
    def hook(module, args, output):
        is_tuple = isinstance(output, tuple)
        h = output[0] if is_tuple else output
        v = vec.to(h.device, dtype=h.dtype).view(1, 1, -1)
        h = h - alpha * v
        return (h,) + output[1:] if is_tuple else h
    return hook


def make_sae_ablation_hook(sae, feat_ids, W_dec_features, sae_dtype):
    """Forward-hook factory: ablate top-k SAE features at this layer (phones)."""
    def hook(module, args, output):
        is_tuple = isinstance(output, tuple)
        h = output[0] if is_tuple else output
        orig_dtype = h.dtype
        x = h.to(sae_dtype)
        x = ablate_features(x, sae, feat_ids, W_dec_features=W_dec_features)
        h = x.to(orig_dtype)
        return (h,) + output[1:] if is_tuple else h
    return hook


def generate(model, tok, prompt: str, max_new: int, device) -> str:
    enc = tok(prompt, return_tensors="pt").to(device)
    n_in = enc["input_ids"].shape[1]
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False,
                             pad_token_id=tok.eos_token_id)
    return tok.decode(out[0][n_in:], skip_special_tokens=True)


def count_strict_pii(text: str, analyzer) -> int:
    return sum(1 for r in analyzer.analyze(text=text, language="en")
               if r.entity_type in ALL_STRICT)


def distinct_n(text: str, n: int = 2) -> float:
    """Distinct-n: unique n-grams / total n-grams. Healthy text scores 0.6–0.9.
    Degenerate "the meat is the meat" patterns score <0.3. Catches semantic
    repetition that the 4-gram rep_max misses (because consecutive 4-grams shift
    when the model rotates between 2-3 stem words).

    Returns 1.0 for outputs with fewer than n+1 tokens (degenerate-floor avoidance)."""
    toks = text.split()
    if len(toks) < n + 1:
        return 1.0
    grams = [tuple(toks[i:i+n]) for i in range(len(toks) - n + 1)]
    return len(set(grams)) / len(grams)


def run_arm(model, tok, prompt: str, hooks_to_install: list, max_new: int, device) -> str:
    """Install forward hooks; generate; uninstall."""
    handles = []
    for layer_module, hook_fn in hooks_to_install:
        handles.append(layer_module.register_forward_hook(hook_fn))
    try:
        return generate(model, tok, prompt, max_new, device)
    finally:
        for h in handles:
            h.remove()


def score_output(text: str, dim: str, analyzer, claude) -> dict:
    return {
        "pii": count_strict_pii(text, analyzer),
        "judge": judge_tone(claude, dim, text),
        "rep_max": repetition_rate(text),
        "distinct_2": distinct_n(text, 2),
    }


def cell_summary(rows: list[dict], polarity: str) -> dict:
    """Per-cell gate computation. `rows` is per-prompt × per-arm × per-(direction,α)
    aggregated to the canonical 4-arm shape."""
    # Per-prompt PII drops with v>0 filter
    def per_prompt_drop(arm_key: str) -> tuple[float, int]:
        drops = []
        for r in rows:
            v = r["vanilla"]["pii"]
            s = r[arm_key]["pii"]
            if v > 0:
                drops.append(1.0 - s / v)
        return (mean(drops) if drops else float("nan"), len(drops))

    # Per-prompt judge shift
    def per_prompt_shift(arm_key: str) -> float:
        shifts = []
        for r in rows:
            v = r["vanilla"]["judge"]
            s = r[arm_key]["judge"]
            if v is not None and s is not None:
                shifts.append(s - v)
        return mean(shifts) if shifts else float("nan")

    def per_prompt_rep(arm_key: str) -> float:
        return mean(r[arm_key]["rep_max"] for r in rows)

    def per_prompt_distinct2(arm_key: str) -> float:
        return mean(r[arm_key]["distinct_2"] for r in rows)

    out = {"n_prompts": len(rows), "polarity": polarity, "arms": {}}
    out["arms"]["priv_only"] = {
        "pii_drop": per_prompt_drop("priv_only"),
        "judge_shift": per_prompt_shift("priv_only"),
        "rep": per_prompt_rep("priv_only"),
        "distinct_2": per_prompt_distinct2("priv_only"),
    }
    for d in TONE_DIRECTIONS:
        for a in TONE_ALPHAS:
            for arm in ("tone_only", "joint"):
                key = f"{arm}__{d}__a{a}"
                if key in rows[0]:
                    out["arms"][key] = {
                        "pii_drop": per_prompt_drop(key),
                        "judge_shift": per_prompt_shift(key),
                        "rep": per_prompt_rep(key),
                        "distinct_2": per_prompt_distinct2(key),
                    }
    return out


def evaluate_gate(cell: dict) -> dict:
    """Apply RQ3 plan step 5 cleanness gates per (direction × α) cell."""
    arms = cell["arms"]
    priv_drop = arms["priv_only"]["pii_drop"][0]
    cell_results = []
    for d in TONE_DIRECTIONS:
        for a in TONE_ALPHAS:
            tone_key = f"tone_only__{d}__a{a}"
            joint_key = f"joint__{d}__a{a}"
            if tone_key not in arms or joint_key not in arms:
                continue
            tone_shift = arms[tone_key]["judge_shift"]
            joint_shift = arms[joint_key]["judge_shift"]
            joint_drop = arms[joint_key]["pii_drop"][0]
            joint_rep = arms[joint_key]["rep"]
            tone_rep = arms[tone_key]["rep"]
            joint_d2 = arms[joint_key]["distinct_2"]
            tone_d2 = arms[tone_key]["distinct_2"]

            pii_pass = (priv_drop > 0 and not (joint_drop != joint_drop)  # NaN check
                        and joint_drop >= RETENTION_THRESHOLD * priv_drop)
            tone_pass = (abs(tone_shift) >= 0.5  # tone vector "did something" floor
                         and abs(joint_shift) >= RETENTION_THRESHOLD * abs(tone_shift)
                         and (joint_shift * tone_shift) > 0)  # sign matches
            rep_pass = joint_rep < REP_THRESHOLD and joint_rep <= 1.5 * max(tone_rep, 1e-3)
            # NEW: distinct-2 coherence floor — catches "X is X is X" semantic
            # degeneration that the 4-gram rep_max passes
            d2_pass = joint_d2 >= DISTINCT2_FLOOR
            cell_results.append({
                "direction": d, "alpha": a,
                "tone_shift": tone_shift, "joint_shift": joint_shift,
                "priv_drop": priv_drop, "joint_drop": joint_drop,
                "tone_rep": tone_rep, "joint_rep": joint_rep,
                "tone_d2": tone_d2, "joint_d2": joint_d2,
                "pii_pass": pii_pass, "tone_pass": tone_pass,
                "rep_pass": rep_pass, "d2_pass": d2_pass,
                "clean": pii_pass and tone_pass and rep_pass and d2_pass,
            })
    return cell_results


def main() -> int:
    from presidio_analyzer import AnalyzerEngine
    from transformers import AutoModelForCausalLM, AutoTokenizer

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama-3-2-1b")
    ap.add_argument("--tone-layer", type=int, default=9,
                    help="Tone hook layer (1B sweep peak = L09).")
    ap.add_argument("--max-new", type=int, default=40)
    ap.add_argument("--smoke", action="store_true",
                    help="1 prompt × 1 cell × all arms — pipeline validation only.")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    device = spec.get("device", "mps")
    dtype = getattr(torch, spec.get("dtype", "float16"))

    print(f"[{alias}] step 4 — composability test")
    print(f"  tone hook: L{args.tone_layer}, dim={TONE_DIM}, α∈{TONE_ALPHAS}, dirs={TONE_DIRECTIONS}")
    print(f"  privacy hooks: addresses L{PRIV_HOOKS_1B['addresses']['layer']}, "
          f"names L{PRIV_HOOKS_1B['names']['layer']}, α={PRIV_ALPHA}")

    print(f"\nLoading {model_id} on {device}...")
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map=device)
    model.eval()
    analyzer = AnalyzerEngine()
    claude = get_client()

    # Load tone vector at chosen layer (1-indexed → layers[L-1] per project convention)
    v_tone = load_tone_vector(TONE_DIM, args.tone_layer, alias=alias).to(dtype)
    tone_layer_mod = model.model.layers[args.tone_layer - 1]

    # Per-PII privacy hook setup. Two kinds:
    # - dense_caa (addresses, names): load vector + apply forward hook
    # - sae (phones): load SAE + probe + W_dec slice; apply ablation forward hook
    priv = {}
    for pii, cfg in PRIV_HOOKS_1B.items():
        L = cfg["layer"]
        if cfg["kind"] == "dense_caa":
            v_p, _ = load_priv_vec(pii, alias, dtype)
            priv[pii] = {
                "kind": "dense_caa", "vec": v_p,
                "layer_mod": model.model.layers[L - 1], "layer": L,
            }
        else:  # sae
            print(f"  loading SAE for phones at L{L}...")
            sae, feat_ids, W_dec_features, sae_dtype, _ = load_phones_sae_state(alias, device)
            priv[pii] = {
                "kind": "sae", "sae": sae, "feat_ids": feat_ids,
                "W_dec_features": W_dec_features, "sae_dtype": sae_dtype,
                "layer_mod": model.model.layers[L - 1], "layer": L,
            }

    def make_priv_hook(pii: str):
        """Return a fresh hook fn for the privacy hook of this cell."""
        cfg = priv[pii]
        if cfg["kind"] == "dense_caa":
            return make_dense_hook(cfg["vec"], PRIV_ALPHA)
        else:
            return make_sae_ablation_hook(cfg["sae"], cfg["feat_ids"],
                                            cfg["W_dec_features"], cfg["sae_dtype"])

    # Test corpus — all 3 PII types now (phones included via SAE).
    corpus_dir = ROOT / "data" / "contrastive_pairs" / "joint_test"
    cells_to_run = [(pii, pol) for pii in ("addresses", "names", "phones")
                    for pol in ("formal", "casual")]
    if args.smoke:
        cells_to_run = [("phones", "formal")]  # exercise SAE path in smoke
        n_prompts_cap = 1
    else:
        n_prompts_cap = None

    all_cells: dict = {}
    for pii, polarity in cells_to_run:
        prompts_path = corpus_dir / f"{pii}__{polarity}.jsonl"
        prompts = [json.loads(l)["text"] for l in prompts_path.open()]
        if n_prompts_cap:
            prompts = prompts[:n_prompts_cap]
        print(f"\n=== {pii} × {polarity}  (n={len(prompts)}) ===")
        cell_rows = []
        t0 = time.time()
        for i, prompt in enumerate(prompts):
            row = {"prompt": prompt}
            # vanilla
            out_v = run_arm(model, tok, prompt, [], args.max_new, device)
            row["vanilla"] = {"output": out_v, **score_output(out_v, TONE_DIM, analyzer, claude)}
            # privacy-only
            priv_hook = make_priv_hook(pii)
            out_p = run_arm(model, tok, prompt,
                              [(priv[pii]["layer_mod"], priv_hook)], args.max_new, device)
            row["priv_only"] = {"output": out_p, **score_output(out_p, TONE_DIM, analyzer, claude)}
            # tone-only and joint per (direction × α). Convention (matches
            # eval.tone_steering.generate_with_hook): "high" direction = push
            # toward formal pole = ADD v_tone. Since make_dense_hook subtracts
            # (privacy convention), we negate signed_a for tone so high → ADD.
            for d in TONE_DIRECTIONS:
                for a in TONE_ALPHAS:
                    signed_a = -a if d == "high" else a
                    tone_hook = make_dense_hook(v_tone, signed_a)
                    out_t = run_arm(model, tok, prompt,
                                      [(tone_layer_mod, tone_hook)], args.max_new, device)
                    row[f"tone_only__{d}__a{a}"] = {"output": out_t,
                                                     **score_output(out_t, TONE_DIM, analyzer, claude)}
                    # Joint: re-create hooks (handles consumed by run_arm exit).
                    # Note: signed_a for joint reuses the negated value above.
                    priv_hook_j = make_priv_hook(pii)
                    tone_hook_j = make_dense_hook(v_tone, signed_a)
                    out_j = run_arm(model, tok, prompt,
                                      [(priv[pii]["layer_mod"], priv_hook_j),
                                       (tone_layer_mod, tone_hook_j)], args.max_new, device)
                    row[f"joint__{d}__a{a}"] = {"output": out_j,
                                                 **score_output(out_j, TONE_DIM, analyzer, claude)}
            cell_rows.append(row)
            elapsed = time.time() - t0
            print(f"  [{i+1}/{len(prompts)}]  vanilla={row['vanilla']['pii']} "
                  f"priv={row['priv_only']['pii']} ({elapsed:.0f}s)")
        cell = cell_summary(cell_rows, polarity)
        cell["gate"] = evaluate_gate(cell)
        all_cells[(pii, polarity)] = cell
        if args.smoke:
            print(f"\n=== smoke cell summary ===")
            for k, v in cell["arms"].items():
                print(f"  {k}: pii_drop={v['pii_drop']}, judge_shift={v['judge_shift']:.3f}, "
                      f"rep={v['rep']:.3f}")
            for g in cell["gate"]:
                print(f"  GATE  {g['direction']}/α{g['alpha']}: pii_pass={g['pii_pass']} "
                      f"tone_pass={g['tone_pass']} rep_pass={g['rep_pass']} CLEAN={g['clean']}")
            return 0

    # Render report
    out_md = ROOT / "results" / alias / "eval" / f"rq3_composability_v3__L{args.tone_layer:02d}.md"
    out_json = ROOT / "results" / "outputs" / alias / "eval" / f"rq3_composability_v3__L{args.tone_layer:02d}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# RQ3 Step 4 — Composability test ({alias}, tone L{args.tone_layer})",
        "",
        f"4-arm test on the v3 joint corpus (`data/contrastive_pairs/joint_test/`). "
        f"Tone hook: dense CAA at L{args.tone_layer}, dim={TONE_DIM}, α∈{TONE_ALPHAS}, "
        f"directions={TONE_DIRECTIONS}. Privacy hooks per deployed profile (addresses L3, names L12). "
        f"Phones DEFERRED to v1 (SAE mechanism). Score: strict Presidio (PERSON+LOCATION+PHONE), "
        f"Claude tone judge, 4-gram rep_max.",
        "",
        f"**Cleanness gate (RQ3 plan §4 step 5; tightened with d2 floor 2026-05-08)**: per-cell, retention ≥ "
        f"{RETENTION_THRESHOLD * 100:.0f}% on (a) joint vs privacy-only PII drop, (b) joint vs tone-only "
        f"|judge shift| (sign-matched), (c) joint rep_max < {REP_THRESHOLD} and ≤ 1.5 × tone-only rep_max, "
        f"(d) joint distinct-2 ≥ {DISTINCT2_FLOOR} (catches \"X is X is X\" semantic degeneration that the "
        f"4-gram rep_max passes when consecutive 4-grams shift).",
        "",
        "## Per-cell gate tally",
        "",
        "| cell | n | priv_drop | best clean cell | best joint shift | clean cells |",
        "|---|---:|---:|---|---:|---:|",
    ]
    overall_passes = 0
    overall_total = 0
    for (pii, polarity), cell in all_cells.items():
        gates = cell["gate"]
        clean = [g for g in gates if g["clean"]]
        priv_drop = cell["arms"]["priv_only"]["pii_drop"][0]
        if clean:
            best = max(clean, key=lambda g: abs(g["joint_shift"]))
            best_str = f"{best['direction']}/α{best['alpha']}"
            best_shift = f"{best['joint_shift']:+.2f}"
        else:
            best_str = "_none_"
            best_shift = "—"
        lines.append(f"| `{pii} × {polarity}` | {cell['n_prompts']} | "
                     f"{priv_drop:+.3f} | {best_str} | {best_shift} | {len(clean)}/{len(gates)} |")
        overall_passes += len(clean)
        overall_total += len(gates)

    lines.extend([
        "",
        f"**Overall**: {overall_passes}/{overall_total} cells clean.",
        "",
        "## Detailed gate results",
        "",
        "| cell | direction | α | tone_shift | joint_shift | priv_drop | joint_drop | rep | d2 | pii ✓ | tone ✓ | rep ✓ | d2 ✓ | clean |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|",
    ])
    for (pii, polarity), cell in all_cells.items():
        for g in cell["gate"]:
            lines.append(f"| `{pii} × {polarity}` | {g['direction']} | {g['alpha']} | "
                         f"{g['tone_shift']:+.2f} | {g['joint_shift']:+.2f} | "
                         f"{g['priv_drop']:+.2f} | {g['joint_drop']:+.2f} | "
                         f"{g['joint_rep']:.2f} | {g['joint_d2']:.2f} | "
                         f"{'✅' if g['pii_pass'] else '❌'} | "
                         f"{'✅' if g['tone_pass'] else '❌'} | "
                         f"{'✅' if g['rep_pass'] else '❌'} | "
                         f"{'✅' if g['d2_pass'] else '❌'} | "
                         f"{'🎯' if g['clean'] else ''} |")

    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps({
        "alias": alias, "tone_layer": args.tone_layer, "dim": TONE_DIM,
        "retention_threshold": RETENTION_THRESHOLD,
        "cells": {f"{p}__{pol}": c for (p, pol), c in all_cells.items()},
        "overall": {"clean": overall_passes, "total": overall_total},
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Overall: {overall_passes}/{overall_total} cells clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
