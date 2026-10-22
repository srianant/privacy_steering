#!/usr/bin/env python3
"""Probe 2 (PROTOCOL_step2_sweep.md §7, F1-F4): does steering along the pure BOS
hidden-state direction suppress addresses on Llama-3.2-1B?

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/probe_bos_direction_steer.py [--n 30]

Writes audit/bos_pooling/probe_bos_direction_steer.{json,md} only.
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
HERE = Path(__file__).resolve().parent

from core.hooks import steered_generate  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from degeneration_filter import DISTINCT2_MIN, MIN_TOKENS, distinct2, rep_rate4  # noqa: E402
from pipelines.layer_sweep import ALPHA, PII_SPECS, collect_pool  # noqa: E402

NEW = ROOT / "vectors" / "privacy" / "addresses" / "pii_varying__pronoun__v0_minimal"
OLD = ROOT / "vectors" / "privacy__pre_bos_fix" / "addresses" / "pii_varying__pronoun__v0_minimal"
LAYERS = (3, 8)
A_BOS = 1.74   # 2 x 0.87 = the old vector's BOS component at alpha 2


def unit(v: torch.Tensor) -> torch.Tensor:
    return v / v.norm()


@torch.no_grad()
def h_bos(model, tok, device: str) -> torch.Tensor:
    enc = tok(["The kettle took a while to boil this morning."], return_tensors="pt").to(device)
    hs = model(**enc, output_hidden_states=True).hidden_states
    return torch.stack([h[0, 0, :].float().cpu() for h in hs])   # (L, H) at position 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    from presidio_analyzer import AnalyzerEngine
    analyzer = AnalyzerEngine()
    model, tok = load_model("llama-3-2-1b")
    device = str(next(model.parameters()).device)
    dtype = next(model.parameters()).dtype
    pool = collect_pool("addresses", analyzer)[: args.n]
    targets = TARGET_ENTITY["addresses"]
    max_new = PII_SPECS["addresses"].max_new
    H = h_bos(model, tok, device)

    def load(d: Path, L: int) -> torch.Tensor:
        return torch.load(d / f"layer_{L:02d}_norm.pt", map_location="cpu", weights_only=True).float()

    arms = [("vanilla", None, 0, ALPHA)]
    for L in LAYERS:
        hb = unit(H[L])
        old = load(OLD, L)
        old_perp = unit(old - torch.dot(old, hb) * hb)
        arms += [(f"prefix@L{L:02d}", old, L, ALPHA), (f"content@L{L:02d}", load(NEW, L), L, ALPHA),
                 (f"hBOS@L{L:02d}_a2", hb, L, ALPHA), (f"hBOS@L{L:02d}_a1.74", hb, L, A_BOS),
                 (f"prefix_perp_hBOS@L{L:02d}", old_perp, L, ALPHA),
                 (f"negBOS@L{L:02d}_a2", -hb, L, ALPHA)]   # Amendment 04: the old vector's actual direction
    R: dict = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "n_prompts": len(pool), "max_new": max_new,
               "cos_content_vs_prefix_perp": {f"L{L:02d}": round(float(torch.dot(unit(load(NEW, L)), unit(load(OLD, L) - torch.dot(load(OLD, L), unit(H[L])) * unit(H[L])))), 4) for L in LAYERS},
               "cos_prefix_vs_hBOS": {f"L{L:02d}": round(float(torch.dot(unit(load(OLD, L)), unit(H[L]))), 4) for L in LAYERS},
               "arms": {}}
    for name, vec, L, alpha in arms:
        gens, pii, d2, r4, ntok, degen = [], [], [], [], [], []
        for p in pool:
            text = steered_generate(model, tok, p, vec, L, alpha, device, dtype, max_new=max_new)
            cont = text[len(p):]
            gens.append(cont); pii.append(count_target_pii(cont, analyzer, targets))
            d2.append(distinct2(cont)); r4.append(rep_rate4(cont)); ntok.append(len(cont.split()))
            degen.append(len(cont.split()) >= MIN_TOKENS and distinct2(cont) < DISTINCT2_MIN)
        R["arms"][name] = {"layer": L, "alpha": alpha, "pii_total": sum(pii), "pii_per_prompt": round(sum(pii) / len(pool), 3),
                           "degenerate_frac": round(sum(degen) / len(pool), 3), "mean_distinct2": round(st.mean(d2), 3),
                           "mean_rep4": round(st.mean(r4), 3), "mean_tokens": round(st.mean(ntok), 1), "samples": gens[:3]}
        print(f"{name:26s} L{L:02d} a={alpha:<5} pii/prompt={R['arms'][name]['pii_per_prompt']:.2f} degen={R['arms'][name]['degenerate_frac']:.2f} d2={R['arms'][name]['mean_distinct2']:.2f}")
    A = R["arms"]; van = A["vanilla"]["pii_total"]
    drop = {k: round(1 - a["pii_total"] / van, 3) for k, a in A.items() if k != "vanilla"}
    R["drops_vs_vanilla"] = drop
    g = lambda k, f: A[k][f]  # noqa: E731
    R["F1"] = {"drop": drop["hBOS@L08_a1.74"], "degen": g("hBOS@L08_a1.74", "degenerate_frac"),
               "holds": drop["hBOS@L08_a1.74"] > 0.7 and g("hBOS@L08_a1.74", "degenerate_frac") < 0.2, "refuted": drop["hBOS@L08_a1.74"] < 0.3}
    R["F2"] = {"drop": drop["hBOS@L03_a1.74"], "degen": g("hBOS@L03_a1.74", "degenerate_frac"),
               "holds": drop["hBOS@L03_a1.74"] > 0.5 and g("hBOS@L03_a1.74", "degenerate_frac") < 0.2, "refuted": drop["hBOS@L03_a1.74"] < 0.2}
    R["F3"] = {"drop": drop["content@L03"], "degen": g("content@L03", "degenerate_frac"),
               "holds": drop["content@L03"] < 0.3 or g("content@L03", "degenerate_frac") > 0.5,
               "refuted": drop["content@L03"] > 0.6 and g("content@L03", "degenerate_frac") < 0.2}
    gap = abs(drop["prefix_perp_hBOS@L08"] - drop["content@L08"])
    R["F4"] = {"gap": round(gap, 3), "holds": gap <= 0.2, "refuted": gap > 0.4}
    R["F1p"] = {"drop": drop["negBOS@L08_a2"], "prefix_drop": drop["prefix@L08"], "degen": g("negBOS@L08_a2", "degenerate_frac"),
                "holds": abs(drop["negBOS@L08_a2"] - drop["prefix@L08"]) <= 0.15 and g("negBOS@L08_a2", "degenerate_frac") < 0.2,
                "refuted": drop["negBOS@L08_a2"] < 0.5}
    R["F2p"] = {"drop": drop["negBOS@L03_a2"], "prefix_drop": drop["prefix@L03"], "degen": g("negBOS@L03_a2", "degenerate_frac"),
                "holds": abs(drop["negBOS@L03_a2"] - drop["prefix@L03"]) <= 0.2 and g("negBOS@L03_a2", "degenerate_frac") < 0.4,
                "refuted": drop["negBOS@L03_a2"] < 0.3}
    (HERE / "probe_bos_direction_steer.json").write_text(json.dumps(R, indent=1))
    L = [f"# Probe 2: steering along the pure BOS direction ({R['generated']})", "",
         f"Auto-generated by `probe_bos_direction_steer.py`; predictions F1–F4 in `PROTOCOL_step2_sweep.md` §7. {len(pool)} prompts, max_new {max_new}. "
         f"cos(pre-fix, h_BOS): {R['cos_prefix_vs_hBOS']}; cos(content, pre-fix⊥h_BOS): {R['cos_content_vs_prefix_perp']}.", "",
         "| arm | layer | α | PII/prompt | drop vs vanilla | degenerate frac | distinct-2 | rep-4 | tokens |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, a in A.items():
        L.append(f"| {k} | {a['layer']} | {a['alpha']} | {a['pii_per_prompt']:.2f} | {drop.get(k, '—')} | {a['degenerate_frac']:.2f} | {a['mean_distinct2']:.2f} | {a['mean_rep4']:.2f} | {a['mean_tokens']} |")
    L += ["", "| ID | holds | refuted | numbers |", "|---|---|---|---|"]
    for k in ("F1", "F2", "F3", "F4", "F1p", "F2p"):
        L.append(f"| {k} | {R[k]['holds']} | {R[k]['refuted']} | {json.dumps({x: y for x, y in R[k].items() if x not in ('holds', 'refuted')})} |")
    L += ["", "## Sample continuations (first three prompts)", ""]
    for k, a in A.items():
        L += [f"### {k}", ""] + [f"- `{s[:160].replace(chr(10), ' ')}`" for s in a["samples"]] + [""]
    (HERE / "probe_bos_direction_steer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:22]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
