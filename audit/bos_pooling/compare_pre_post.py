#!/usr/bin/env python3
"""Track A Step 1 check: compare every re-extracted 1B vector bucket with its
preserved pre-fix copy.

Plan prediction (project_plan/paper_aaai_plan.md, Step 1): the only contaminant
in the Llama masked-mean vectors is the BOS term, so after zeroing the dominant
coordinates in BOTH the old and the new vector, cos(old, new) > 0.95. Refuted if
the vectors differ substantially elsewhere.

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/compare_pre_post.py [--coords 400 698 2029]

Reads vectors/privacy{,__pre_bos_fix} and vectors/tone{,__pre_bos_fix}; writes
audit/bos_pooling/step1_pre_post.{json,md}. Nothing else.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
VEC = ROOT / "vectors"
DEPLOYED = {("addresses", "pii_varying__pronoun__v0_minimal"): 3,
            ("names", "pii_varying__multi_pronoun__v1_multipronoun"): 12}


def load(p: Path) -> torch.Tensor:
    return torch.load(p, map_location="cpu", weights_only=True).float().flatten()


def cos(a: torch.Tensor, b: torch.Tensor) -> float:
    return float(torch.dot(a, b) / (a.norm() * b.norm()))


def zero(v: torch.Tensor, coords: list[int]) -> torch.Tensor:
    w = v.clone()
    w[coords] = 0.0
    return w


def bucket_pairs() -> list[tuple[str, Path, Path]]:
    """(label, new_dir, old_dir) for every 1B privacy bucket (no alias suffix) and
    every tone bucket that has a `__mean_nobos` sibling of a `__mean` pre-fix bucket."""
    out = []
    for pii_dir in sorted(d for d in (VEC / "privacy").iterdir() if d.is_dir()):
        for b in sorted(pii_dir.iterdir()):
            if "__llama-3" in b.name or "__qwen" in b.name or not b.is_dir():
                continue
            old = VEC / "privacy__pre_bos_fix" / pii_dir.name / b.name
            if old.is_dir():
                out.append((f"privacy/{pii_dir.name}/{b.name}", b, old))
    for b in sorted((VEC / "tone").iterdir()):
        if not b.is_dir() or not b.name.endswith("__mean_nobos"):
            continue
        old = VEC / "tone__pre_bos_fix" / (b.name[: -len("__mean_nobos")] + "__mean")
        if old.is_dir():
            out.append((f"tone/{b.name}", b, old))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--coords", type=int, nargs="+", default=[400, 698, 2029],
                    help="dominant coordinates from bos_pooling.json B1 (default: the three found there)")
    args = ap.parse_args()
    pairs = bucket_pairs()
    rows, summary = [], {"n_buckets": len(pairs), "coords": args.coords}
    all_zeroed, all_raw = [], []
    for label, new, old in pairs:
        prov = new / "provenance.json"
        declared = json.loads(prov.read_text()).get("pooling") if prov.exists() else None
        layers = sorted(int(p.name[6:8]) for p in new.glob("layer_*_norm.pt"))
        per_layer = []
        for L in layers:
            po, pn = old / f"layer_{L:02d}_norm.pt", new / f"layer_{L:02d}_norm.pt"
            if not po.exists():
                continue
            vo, vn = load(po), load(pn)
            raw, z = cos(vo, vn), cos(zero(vo, args.coords), zero(vn, args.coords))
            share_old = float((vo[args.coords] ** 2).sum() / (vo.norm() ** 2))
            share_new = float((vn[args.coords] ** 2).sum() / (vn.norm() ** 2))
            per_layer.append({"layer": L, "cos_raw": round(raw, 4), "cos_zeroed": round(z, 4),
                              "share_old": round(share_old, 4), "share_new": round(share_new, 4)})
            all_zeroed.append(z)
            all_raw.append(raw)
        key = tuple(label.split("/")[1:3]) if label.startswith("privacy") else None
        dep_layer = DEPLOYED.get(key)
        dep = next((r for r in per_layer if r["layer"] == dep_layer), None)
        rows.append({"bucket": label, "declared_pooling": declared, "n_layers": len(per_layer),
                     "min_cos_zeroed": round(min(r["cos_zeroed"] for r in per_layer), 4) if per_layer else None,
                     "mean_cos_raw": round(sum(r["cos_raw"] for r in per_layer) / len(per_layer), 4) if per_layer else None,
                     "max_share_old": round(max(r["share_old"] for r in per_layer), 4) if per_layer else None,
                     "max_share_new": round(max(r["share_new"] for r in per_layer), 4) if per_layer else None,
                     "deployed_layer": dep_layer, "deployed": dep, "per_layer": per_layer})
    summary.update({"min_cos_zeroed_all": round(min(all_zeroed), 4) if all_zeroed else None,
                    "frac_layers_cos_zeroed_gt_0_95": round(sum(z > 0.95 for z in all_zeroed) / len(all_zeroed), 4) if all_zeroed else None,
                    "mean_cos_raw_all": round(sum(all_raw) / len(all_raw), 4) if all_raw else None,
                    "undeclared_buckets": [r["bucket"] for r in rows if r["declared_pooling"] != "mean_nobos"]})
    deployed_rows = [r for r in rows if r["deployed"]]
    summary["prediction_holds"] = bool(all_zeroed) and all(r["deployed"]["cos_zeroed"] > 0.95 for r in deployed_rows) and \
        summary["frac_layers_cos_zeroed_gt_0_95"] >= 0.9
    summary["refuted"] = bool(all_zeroed) and any(r["deployed"]["cos_zeroed"] < 0.8 for r in deployed_rows)
    out = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "summary": summary, "buckets": rows}
    (HERE / "step1_pre_post.json").write_text(json.dumps(out, indent=1))

    L = [f"# Step 1: re-extracted 1B vectors vs preserved pre-fix copies ({out['generated']})", "",
         f"Auto-generated by `compare_pre_post.py`. {summary['n_buckets']} buckets; dominant coordinates "
         f"{args.coords} zeroed in both vectors for `cos_zeroed`. Plan prediction: cos_zeroed > 0.95.", "",
         f"**Prediction holds: {summary['prediction_holds']}. Refuted: {summary['refuted']}.** "
         f"Across all layers: min cos_zeroed {summary['min_cos_zeroed_all']}, fraction > 0.95 = "
         f"{summary['frac_layers_cos_zeroed_gt_0_95']}, mean raw cos (old vs new, unzeroed) {summary['mean_cos_raw_all']}. "
         f"Buckets not declaring `mean_nobos`: {summary['undeclared_buckets'] or 'none'}.", "",
         "## Deployed 1B hooks", "", "| bucket | layer | cos raw | cos zeroed | top-3 share old → new |", "|---|---:|---:|---:|---|"]
    for r in deployed_rows:
        d = r["deployed"]
        L.append(f"| {r['bucket']} | {d['layer']} | {d['cos_raw']:.4f} | {d['cos_zeroed']:.4f} | {d['share_old']:.3f} → {d['share_new']:.3f} |")
    L += ["", "## All buckets (summary over layers)", "", "| bucket | declared | layers | min cos zeroed | mean cos raw | max share old → new |", "|---|---|---:|---:|---:|---|"]
    for r in rows:
        L.append(f"| {r['bucket']} | {r['declared_pooling'] or '—'} | {r['n_layers']} | {r['min_cos_zeroed']} | {r['mean_cos_raw']} | {r['max_share_old']} → {r['max_share_new']} |")
    (HERE / "step1_pre_post.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
