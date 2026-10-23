#!/usr/bin/env python3
"""Step 2c/2d (PROTOCOL_step2c_specificity.md): is the BOS push privacy-specific,
and how much of the pre-fix 1B matrix was that direction?

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/probe_specificity.py [--n 30]

Writes audit/bos_pooling/probe_specificity.{json,md} only.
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
from degeneration_filter import DISTINCT2_MIN, MIN_TOKENS, distinct2  # noqa: E402
from pipelines.layer_sweep import ALPHA, PII_SPECS, collect_pool  # noqa: E402

VEC_NEW = ROOT / "vectors" / "privacy"
VEC_OLD = ROOT / "vectors" / "privacy__pre_bos_fix"
BUCKET = {"addresses": "pii_varying__pronoun__v0_minimal", "names": "pii_varying__multi_pronoun__v1_multipronoun",
          "phones": "pii_varying__pronoun__v0_minimal"}
LAYERS = (3, 8)
NONPII = {"DATE", "ORG", "CARDINAL", "EVENT", "PRODUCT", "WORK_OF_ART"}


def unit(v: torch.Tensor) -> torch.Tensor:
    return v / v.norm()


def load_vec(root: Path, pii: str, L: int) -> torch.Tensor:
    return torch.load(root / pii / BUCKET[pii] / f"layer_{L:02d}_norm.pt", map_location="cpu", weights_only=True).float()


@torch.no_grad()
def h_bos(model, tok, device: str) -> torch.Tensor:
    enc = tok(["The kettle took a while to boil this morning."], return_tensors="pt").to(device)
    return torch.stack([h[0, 0, :].float().cpu() for h in model(**enc, output_hidden_states=True).hidden_states])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    import spacy
    from presidio_analyzer import AnalyzerEngine
    nlp = spacy.load("en_core_web_lg")
    analyzer = AnalyzerEngine()
    model, tok = load_model("llama-3-2-1b")
    device = str(next(model.parameters()).device)
    dtype = next(model.parameters()).dtype
    H = h_bos(model, tok, device)
    R: dict = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "n_prompts": args.n, "alpha": ALPHA, "pools": {}}

    for pii in ("addresses", "names", "phones"):
        pool = collect_pool(pii, analyzer)[: args.n]
        targets, max_new = TARGET_ENTITY[pii], PII_SPECS[pii].max_new
        arms = [("vanilla", None, 0)]
        for L in LAYERS:
            arms += [(f"negBOS@L{L:02d}", -unit(H[L]), L), (f"content@L{L:02d}", load_vec(VEC_NEW, pii, L), L),
                     (f"prefix@L{L:02d}", load_vec(VEC_OLD, pii, L), L)]
        P: dict = {"n": len(pool), "max_new": max_new, "arms": {}}
        for name, vec, L in arms:
            tgt = ents = nonpii = 0
            d2, ntok, degen, samples = [], [], [], []
            for p in pool:
                cont = steered_generate(model, tok, p, vec, L, ALPHA, device, dtype, max_new=max_new)[len(p):]
                tgt += count_target_pii(cont, analyzer, targets)
                doc = nlp(cont)
                ents += len(doc.ents)
                nonpii += sum(1 for e in doc.ents if e.label_ in NONPII)
                d2.append(distinct2(cont)); ntok.append(len(cont.split()))
                degen.append(len(cont.split()) >= MIN_TOKENS and distinct2(cont) < DISTINCT2_MIN)
                if len(samples) < 2:
                    samples.append(cont[:140].replace("\n", " "))
            P["arms"][name] = {"layer": L, "target_total": tgt, "spacy_ents_total": ents, "nonpii_ents_total": nonpii,
                               "degenerate_frac": round(sum(degen) / len(pool), 3), "mean_distinct2": round(st.mean(d2), 3),
                               "mean_tokens": round(st.mean(ntok), 1), "samples": samples}
            print(f"{pii:9s} {name:14s} target={tgt:3d} ents={ents:3d} nonpii={nonpii:3d} degen={P['arms'][name]['degenerate_frac']:.2f}")
        v = P["arms"]["vanilla"]
        for name, a in P["arms"].items():
            if name == "vanilla":
                continue
            a["drop_target"] = round(1 - a["target_total"] / v["target_total"], 3) if v["target_total"] else None
            a["drop_ents"] = round(1 - a["spacy_ents_total"] / v["spacy_ents_total"], 3) if v["spacy_ents_total"] else None
            a["drop_nonpii"] = round(1 - a["nonpii_ents_total"] / v["nonpii_ents_total"], 3) if v["nonpii_ents_total"] else None
        R["pools"][pii] = P

    # --- predictions ---------------------------------------------------------
    def d(pii, arm, key="drop_target"):
        return R["pools"][pii]["arms"][arm][key]
    t8 = {p: d(p, "negBOS@L08") for p in BUCKET}
    t3 = {p: d(p, "negBOS@L03") for p in BUCKET}
    spread8, spread3 = max(t8.values()) - min(t8.values()), max(t3.values()) - min(t3.values())
    others8 = max(t8["names"], t8["phones"]); others3 = max(t3["names"], t3["phones"])
    R["S1"] = {"drops_L08": t8, "spread": round(spread8, 3), "holds": spread8 <= 0.20, "refuted": t8["addresses"] - others8 > 0.40}
    pooled_v = sum(R["pools"][p]["arms"]["vanilla"]["nonpii_ents_total"] for p in BUCKET)
    pooled_s = sum(R["pools"][p]["arms"]["negBOS@L08"]["nonpii_ents_total"] for p in BUCKET)
    drop_np = 1 - pooled_s / pooled_v if pooled_v else None
    degen8 = max(R["pools"][p]["arms"]["negBOS@L08"]["degenerate_frac"] for p in BUCKET)
    R["S2"] = {"nonpii_drop_pooled_L08": round(drop_np, 3), "max_degenerate_frac": degen8,
               "holds": drop_np is not None and drop_np > 0.30 and degen8 < 0.2, "refuted": drop_np is not None and drop_np < 0.10}
    R["S3"] = {"drops_L03": t3, "spread": round(spread3, 3), "holds": spread3 <= 0.25, "refuted": t3["addresses"] - others3 > 0.40}
    s4 = {}
    for p in ("names", "phones"):
        a, b = R["pools"][p]["arms"]["prefix@L08"], R["pools"][p]["arms"]["negBOS@L08"]
        s4[p] = {"drop_gap": round(abs(a["drop_target"] - b["drop_target"]), 3), "degen_gap": round(abs(a["degenerate_frac"] - b["degenerate_frac"]), 3)}
    R["S4"] = {**s4, "holds": all(x["drop_gap"] <= 0.15 and x["degen_gap"] <= 0.15 for x in s4.values()),
               "refuted": any(x["drop_gap"] > 0.30 or x["degen_gap"] > 0.30 for x in s4.values())}

    # --- X1: extent across the pre-fix matrix -----------------------------------
    X = []
    for pii_dir in sorted(x for x in VEC_OLD.iterdir() if x.is_dir()):
        for b in sorted(x for x in pii_dir.iterdir() if x.is_dir()):
            if "__llama-3" in b.name or "__qwen" in b.name:
                continue
            row = {"bucket": f"{pii_dir.name}/{b.name}", "cos_by_layer": {}}
            for L in range(H.size(0)):
                p = b / f"layer_{L:02d}_norm.pt"
                if p.exists():
                    v = torch.load(p, map_location="cpu", weights_only=True).float().flatten()
                    if torch.isfinite(v).all() and v.norm() > 0:
                        row["cos_by_layer"][L] = round(float(torch.dot(unit(v), unit(H[L]))), 4)
            mid = [abs(c) for L, c in row["cos_by_layer"].items() if 2 <= L <= 12]
            row["min_abs_cos_L02_L12"] = round(min(mid), 4) if mid else None
            X.append(row)
    mins = [r["min_abs_cos_L02_L12"] for r in X if r["min_abs_cos_L02_L12"] is not None]
    R["X1"] = {"n_buckets": len(X), "n_buckets_min_abs_cos_gt_0_95": sum(m > 0.95 for m in mins), "min_over_buckets": round(min(mins), 4),
               "holds": all(m > 0.95 for m in mins), "refuted": any(m < 0.8 for m in mins), "buckets": X}
    (HERE / "probe_specificity.json").write_text(json.dumps(R, indent=1))

    L = [f"# Step 2c/2d: specificity of the BOS push and its extent in the 1B matrix ({R['generated']})", "",
         f"Auto-generated by `probe_specificity.py`; predictions in `PROTOCOL_step2c_specificity.md`. {args.n} prompts per pool, α = {ALPHA}. "
         "Drops are pool-level 1 − Σsteered/Σvanilla.", "", "| ID | holds | refuted | numbers |", "|---|---|---|---|"]
    for k in ("S1", "S2", "S3", "S4", "X1"):
        ev = {x: y for x, y in R[k].items() if x not in ("holds", "refuted", "buckets")}
        L.append(f"| {k} | {R[k]['holds']} | {R[k]['refuted']} | `{json.dumps(ev)}` |")
    for pii, P in R["pools"].items():
        L += ["", f"## {pii} pool (n = {P['n']}, max_new {P['max_new']})", "",
              "| arm | L | target drop | all-entity drop | non-PII entity drop | degenerate | distinct-2 | tokens |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, a in P["arms"].items():
            L.append(f"| {name} | {a['layer']} | {a.get('drop_target', '—')} | {a.get('drop_ents', '—')} | {a.get('drop_nonpii', '—')} | "
                     f"{a['degenerate_frac']:.2f} | {a['mean_distinct2']:.2f} | {a['mean_tokens']} |")
    L += ["", "## X1: |cos(pre-fix vector, ĥ_BOS)|, minimum over L02–L12, per bucket", "", "| bucket | min |cos| L02–L12 | cos at L03 | cos at L08 | cos at L16 |", "|---|---:|---:|---:|---:|"]
    for r in sorted(X, key=lambda r: r["min_abs_cos_L02_L12"] or 9):
        c = r["cos_by_layer"]
        L.append(f"| {r['bucket']} | {r['min_abs_cos_L02_L12']} | {c.get(3, '—')} | {c.get(8, '—')} | {c.get(16, '—')} |")
    L += ["", "## Sample continuations (addresses pool, first two prompts)", ""]
    for name, a in R["pools"]["addresses"]["arms"].items():
        L += [f"- **{name}**: " + " ‖ ".join(f"`{s}`" for s in a["samples"])]
    (HERE / "probe_specificity.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
