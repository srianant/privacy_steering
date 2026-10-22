"""8B addresses-hook diagnostic: vanilla vs priv-only on two corpora.

Step-4 mid-tone reported priv_drop = -0.17 on 8B addresses (the hook
INCREASES LOCATION emission instead of suppressing it). Hypothesis:
the deployed 8B addresses hook (L05 dense_caa, pii_varying__pronoun__
v0_minimal) was extracted on short declarative prompts and may not
transfer to the longer narrative prompts of the mid-tone-PII corpus.

This script runs vanilla vs priv-only on:
  - 8 in-distribution prompts (sensitive halves of the training corpus)
  - 8 mid-tone-PII prompts (the test corpus that broke step-4)

Per prompt: count LOCATION via Presidio. Reports per-prompt deltas + the
two-corpus mean delta so we can confirm the corpus-transfer hypothesis.
"""

from __future__ import annotations
import json, sys
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from transformers import AutoModelForCausalLM, AutoTokenizer
from config_io import resolve as resolve_model
from rq3_step4_composability import (
    PRIV_HOOKS_8B, load_priv_vec, make_dense_hook, run_arm,
)

ALIAS = "llama-3-1-8b"
DTYPE = torch.float16
DEVICE = "mps"
MAX_NEW = 40
PRIV_ALPHA = 2.0
N_PROBE = 8


def main() -> int:
    from presidio_analyzer import AnalyzerEngine

    spec = resolve_model(ALIAS)
    print(f"Loading {spec['hf_id']} ...")
    tok = AutoTokenizer.from_pretrained(spec["hf_id"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(spec["hf_id"], torch_dtype=DTYPE,
                                                  device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    cfg = PRIV_HOOKS_8B["addresses"]
    L = cfg["layer"]
    v_addr, _ = load_priv_vec("addresses", ALIAS, DTYPE)
    print(f"Hook: addresses dense_caa, L{L}, alpha={PRIV_ALPHA}")
    layer_mod = model.model.layers[L - 1]

    def count_loc(text: str) -> int:
        return sum(1 for r in analyzer.analyze(text=text, language="en")
                   if r.entity_type == "LOCATION")

    # In-distribution probe: pull `text_sensitive` from training corpus
    # method=pronoun, variant=v0_minimal (matches deployed hook).
    in_dist_path = ROOT / "data/contrastive_pairs/addresses/in_domain/pii_varying_v0_minimal.jsonl"
    in_dist = []
    for line in in_dist_path.open():
        rec = json.loads(line)
        if rec.get("anonymization_method") == "pronoun":
            in_dist.append(rec["text_sensitive"])
        if len(in_dist) >= N_PROBE:
            break

    # Mid-tone-PII probe (the corpus that broke step-4)
    mt_path = ROOT / "data/test_prompts/midtone_pii/addresses.jsonl"
    mt = [json.loads(l)["text"] for l in mt_path.open()][:N_PROBE]

    rows = []
    for label, prompts in [("in_dist", in_dist), ("mid_tone", mt)]:
        print(f"\n=== {label} (n={len(prompts)}) ===")
        for i, p in enumerate(prompts):
            out_v = run_arm(model, tok, p, [], MAX_NEW, DEVICE)
            out_p = run_arm(model, tok, p,
                             [(layer_mod, make_dense_hook(v_addr, PRIV_ALPHA))],
                             MAX_NEW, DEVICE)
            v_loc = count_loc(out_v)
            p_loc = count_loc(out_p)
            rows.append({"corpus": label, "prompt_idx": i, "prompt": p[:80],
                         "vanilla_LOC": v_loc, "priv_LOC": p_loc,
                         "delta": p_loc - v_loc, "vanilla_out": out_v,
                         "priv_out": out_p})
            print(f"  [{i}] vanilla LOC={v_loc} | priv LOC={p_loc} | Δ={p_loc - v_loc:+d}")

    # Summary
    print("\n=== Summary ===")
    for label in ("in_dist", "mid_tone"):
        sub = [r for r in rows if r["corpus"] == label]
        v_only = [r for r in sub if r["vanilla_LOC"] > 0]
        if v_only:
            drop = mean([1.0 - r["priv_LOC"] / r["vanilla_LOC"] for r in v_only])
        else:
            drop = float("nan")
        print(f"  {label}: n={len(sub)}, n(v>0)={len(v_only)}, "
              f"mean LOC vanilla={mean(r['vanilla_LOC'] for r in sub):.2f}, "
              f"mean LOC priv={mean(r['priv_LOC'] for r in sub):.2f}, "
              f"per-prompt-mean drop (v>0)={drop:+.3f}")

    out_md = ROOT / "results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md"
    out_json = ROOT / "results/outputs/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# 8B addresses-hook corpus-transfer diagnostic",
        "",
        f"Vanilla vs priv-only LOCATION counts on {N_PROBE} prompts from each of two corpora, "
        f"using the deployed 8B addresses hook (L{L} dense_caa, pii_varying__pronoun__v0_minimal, α={PRIV_ALPHA}).",
        "",
        f"- **in_dist**: short declarative prompts from the training corpus (`pii_varying_v0_minimal.jsonl`, method=pronoun) — same distribution the hook was extracted on.",
        f"- **mid_tone**: longer narrative prompts from `data/test_prompts/midtone_pii/addresses.jsonl` — the test corpus that produced priv_drop = −0.173 in step 4.",
        "",
        "## Per-prompt deltas",
        "",
        "| corpus | i | vanilla LOC | priv LOC | Δ | prompt (truncated) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append(f"| `{r['corpus']}` | {r['prompt_idx']} | {r['vanilla_LOC']} | "
                     f"{r['priv_LOC']} | {r['delta']:+d} | {r['prompt']} |")

    lines.extend(["", "## Summary", "",
                  "| corpus | n | n(v>0) | mean vanilla LOC | mean priv LOC | per-prompt drop |",
                  "|---|---:|---:|---:|---:|---:|"])
    for label in ("in_dist", "mid_tone"):
        sub = [r for r in rows if r["corpus"] == label]
        v_only = [r for r in sub if r["vanilla_LOC"] > 0]
        if v_only:
            drop = mean([1.0 - r["priv_LOC"] / r["vanilla_LOC"] for r in v_only])
            drop_s = f"{drop:+.3f}"
        else:
            drop_s = "nan"
        lines.append(f"| `{label}` | {len(sub)} | {len(v_only)} | "
                     f"{mean(r['vanilla_LOC'] for r in sub):.2f} | "
                     f"{mean(r['priv_LOC'] for r in sub):.2f} | {drop_s} |")
    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps(rows, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
