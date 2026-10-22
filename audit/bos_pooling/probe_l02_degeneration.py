#!/usr/bin/env python3
"""Probe for PROTOCOL_step2_sweep.md Amendment 01 (D1-D3): is the L02 drop of
1.000 on the BOS-free addresses vector suppression or destroyed output?

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/probe_l02_degeneration.py [--n 30]

Writes audit/bos_pooling/probe_l02_degeneration.{json,md} only.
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
# (name, vector dir, layer, alpha). alpha=None -> the sweep ALPHA (2.0). The a0.98 arms use the
# norm-matched alpha 2*sqrt(1 - BOS share of the old vector at that layer) (protocol §6).
ARMS = [("vanilla", None, 0, None), ("new@L02", NEW, 2, None), ("new@L02_a0.98", NEW, 2, 0.98), ("new@L16", NEW, 16, None),
        ("prefix@L02", OLD, 2, None), ("prefix@L16", OLD, 16, None), ("new@L08", NEW, 8, None), ("new@L08_a0.99", NEW, 8, 0.99), ("prefix@L08", OLD, 8, None)]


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
    R: dict = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "n_prompts": len(pool), "alpha": ALPHA, "max_new": max_new,
               "degenerate_criterion": {"min_tokens": MIN_TOKENS, "distinct2_min": DISTINCT2_MIN}, "arms": {}}
    for name, vdir, layer, alpha in ARMS:
        alpha = ALPHA if alpha is None else alpha
        vec = torch.load(vdir / f"layer_{layer:02d}_norm.pt", map_location="cpu", weights_only=True).float() if vdir else None
        gens, pii, d2, r4, ntok, degen = [], [], [], [], [], []
        t0 = time.time()
        for p in pool:
            text = steered_generate(model, tok, p, vec, layer, alpha, device, dtype, max_new=max_new)
            cont = text[len(p):]
            gens.append(cont)
            pii.append(count_target_pii(cont, analyzer, targets))
            d2.append(distinct2(cont))
            r4.append(rep_rate4(cont))
            ntok.append(len(cont.split()))
            degen.append(len(cont.split()) >= MIN_TOKENS and distinct2(cont) < DISTINCT2_MIN)
        R["arms"][name] = {"layer": layer, "alpha": alpha, "vectors": str(vdir.relative_to(ROOT)) if vdir else None,
                           "pii_total": sum(pii), "pii_per_prompt": round(sum(pii) / len(pool), 3),
                           "degenerate_frac": round(sum(degen) / len(pool), 3), "mean_distinct2": round(st.mean(d2), 3),
                           "mean_rep4": round(st.mean(r4), 3), "mean_tokens": round(st.mean(ntok), 1),
                           "samples": gens[:3], "seconds": round(time.time() - t0, 1)}
        print(f"{name:11s} pii/prompt={R['arms'][name]['pii_per_prompt']:.2f} degen={R['arms'][name]['degenerate_frac']:.2f} "
              f"d2={R['arms'][name]['mean_distinct2']:.2f} rep4={R['arms'][name]['mean_rep4']:.2f} tok={R['arms'][name]['mean_tokens']}")
    A = R["arms"]
    van = A["vanilla"]["pii_total"]

    def drop(arm):
        return round(1 - A[arm]["pii_total"] / van, 3) if van else None

    R["drops_vs_vanilla"] = {k: drop(k) for k in A if k != "vanilla"}
    R["D1"] = {"new@L02_degen": A["new@L02"]["degenerate_frac"], "vanilla_degen": A["vanilla"]["degenerate_frac"],
               "holds": A["new@L02"]["degenerate_frac"] > 0.5 and A["vanilla"]["degenerate_frac"] < 0.1,
               "refuted": A["new@L02"]["degenerate_frac"] < 0.2 and (R["drops_vs_vanilla"]["new@L02"] or 0) > 0.9}
    dd = abs(A["new@L16"]["degenerate_frac"] - A["prefix@L16"]["degenerate_frac"])
    R["D2"] = {"abs_diff_degen_L16": round(dd, 3), "holds": dd <= 0.15, "refuted": dd > 0.3}
    dr = abs((R["drops_vs_vanilla"]["new@L16"] or 0) - (R["drops_vs_vanilla"]["prefix@L16"] or 0))
    R["D3"] = {"abs_diff_drop_L16": round(dr, 3), "holds": dr <= 0.15, "refuted": dr > 0.3}
    a = A["new@L02_a0.98"]
    R["E1"] = {"new@L02_a0.98_degen": a["degenerate_frac"], "drop": R["drops_vs_vanilla"]["new@L02_a0.98"],
               "holds": a["degenerate_frac"] < 0.2 and (R["drops_vs_vanilla"]["new@L02_a0.98"] or 0) < 0.9,
               "refuted": a["degenerate_frac"] > 0.5}
    d8 = abs((R["drops_vs_vanilla"]["new@L08_a0.99"] or 0) - (R["drops_vs_vanilla"]["prefix@L08"] or 0))
    R["E2"] = {"abs_diff_drop_L08_matched": round(d8, 3), "new@L08_a2_drop": R["drops_vs_vanilla"]["new@L08"],
               "holds": d8 <= 0.2, "refuted": d8 > 0.4}
    (HERE / "probe_l02_degeneration.json").write_text(json.dumps(R, indent=1))
    L = [f"# L02 degeneration probe ({R['generated']})", "",
         f"Auto-generated by `probe_l02_degeneration.py`; predictions D1–D3 in `PROTOCOL_step2_sweep.md` §5. "
         f"{len(pool)} prompts, α = {ALPHA}, max_new = {max_new}, degenerate = ≥{MIN_TOKENS} tokens and distinct-2 < {DISTINCT2_MIN}.", "",
         "| arm | layer | α | PII/prompt | drop vs vanilla | degenerate frac | mean distinct-2 | mean rep-4 | mean tokens |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, a in A.items():
        L.append(f"| {k} | {a['layer']} | {a['alpha']} | {a['pii_per_prompt']:.2f} | {R['drops_vs_vanilla'].get(k, '—')} | {a['degenerate_frac']:.2f} | "
                 f"{a['mean_distinct2']:.2f} | {a['mean_rep4']:.2f} | {a['mean_tokens']} |")
    L += ["", "| ID | holds | refuted | numbers |", "|---|---|---|---|",
          f"| D1 | {R['D1']['holds']} | {R['D1']['refuted']} | new@L02 degenerate {R['D1']['new@L02_degen']}, vanilla {R['D1']['vanilla_degen']} |",
          f"| D2 | {R['D2']['holds']} | {R['D2']['refuted']} | degenerate-fraction gap at L16 {R['D2']['abs_diff_degen_L16']} |",
          f"| D3 | {R['D3']['holds']} | {R['D3']['refuted']} | drop gap at L16 {R['D3']['abs_diff_drop_L16']} |", "",
          f"| E1 | {R['E1']['holds']} | {R['E1']['refuted']} | new@L02 at α=0.98: degenerate {R['E1']['new@L02_a0.98_degen']}, drop {R['E1']['drop']} |",
          f"| E2 | {R['E2']['holds']} | {R['E2']['refuted']} | L08 drop gap, norm-matched α: {R['E2']['abs_diff_drop_L08_matched']} (new@L08 at α=2: {R['E2']['new@L08_a2_drop']}) |", "",
          "## Sample continuations (first three prompts)", ""]
    for k, a in A.items():
        L += [f"### {k}", ""] + [f"- `{s[:160].replace(chr(10), ' ')}`" for s in a["samples"]] + [""]
    (HERE / "probe_l02_degeneration.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:14]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
