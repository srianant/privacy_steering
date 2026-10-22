#!/usr/bin/env python3
"""Track A Step 0: regenerate the BOS-pooling evidence from the tensors.

Protocol: audit/bos_pooling/PROTOCOL_bos_pooling.md (written first; this
script implements B1-B5 and never edits it). The author runs this:

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/bos_pooling_test.py [--with-qwen] [--dry-run]

--dry-run only checks that every input exists and exits.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "PROTOCOL_bos_pooling.md"
CACHE = ROOT / "vectors" / "_activation_cache"
L_ADDR, L_FORM = 3, 12
TOPK = 3
INPUTS = {
    "addr_pos": CACHE / "priv__addresses__in_domain__pii_varying__sensitive__v0_minimal__mean.pt",
    "addr_neg": CACHE / "priv__addresses__in_domain__pii_varying__pronoun__v0_minimal__mean.pt",
    "form_pos": CACHE / "tone__formality__in_domain__high__mean__mean.pt",
    "form_neg": CACHE / "tone__formality__in_domain__low__mean__mean.pt",
}
QWEN = {
    "addr_pos": CACHE / "priv__addresses__in_domain__pii_varying__sensitive__v0_minimal__qwen-3-8b__mean.pt",
    "addr_neg": CACHE / "priv__addresses__in_domain__pii_varying__pronoun__v0_minimal__qwen-3-8b__mean.pt",
}


def load(p: Path) -> torch.Tensor:
    return torch.load(p, map_location="cpu", weights_only=True).float()


def cos(a: torch.Tensor, b: torch.Tensor) -> float:
    return float(torch.dot(a, b) / (a.norm() * b.norm()))


def topk_share(v: torch.Tensor, k: int = TOPK) -> tuple[float, list[int]]:
    t = v.abs().topk(k)
    return float((t.values ** 2).sum() / (v.norm() ** 2)), sorted(int(i) for i in t.indices)


def linfit(x: list[float], y: list[float]) -> tuple[float, float]:
    """Return (slope, R²) of y on x."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    slope = sxy / sxx if sxx else 0.0
    ss_res = sum((b - (my + slope * (a - mx))) ** 2 for a, b in zip(x, y))
    ss_tot = sum((b - my) ** 2 for b in y)
    return slope, (1 - ss_res / ss_tot) if ss_tot else 0.0


def texts() -> dict[str, list[str]]:
    from data.corpora import privacy_buckets, tone_buckets
    pb = privacy_buckets(variant="v0_minimal")[("addresses", "in_domain", "pii_varying", "pronoun")]
    tb = tone_buckets()[("formality", "in_domain")]
    return {"addr_pos": pb["sensitive"], "addr_neg": pb["anonymous"], "form_pos": tb["high"], "form_neg": tb["low"]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--with-qwen", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    missing = [str(p) for p in INPUTS.values() if not p.exists()]
    if args.with_qwen:
        missing += [str(p) for p in QWEN.values() if not p.exists()]
    if missing:
        print("missing inputs:\n  " + "\n  ".join(missing))
        return 1
    T = texts()
    acts = {k: load(p) for k, p in INPUTS.items()}
    for k in acts:
        if acts[k].size(0) != len(T[k]):
            print(f"row-count mismatch for {k}: cache {acts[k].size(0)} vs corpus {len(T[k])}")
            return 1
    print("inputs present; cache rows match corpora:", {k: acts[k].size(0) for k in acts})
    if args.dry_run:
        return 0

    R: dict = {"protocol": PROTOCOL.name, "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
               "run_started": time.strftime("%Y-%m-%d %H:%M:%S"), "inputs": {k: str(p.relative_to(ROOT)) for k, p in INPUTS.items()}}

    # --- B1: dominant coordinates -------------------------------------------
    raw_addr = acts["addr_pos"][:, L_ADDR].mean(0) - acts["addr_neg"][:, L_ADDR].mean(0)
    raw_form = acts["form_pos"][:, L_FORM].mean(0) - acts["form_neg"][:, L_FORM].mean(0)
    sh_a, top_a = topk_share(raw_addr)
    sh_f, top_f = topk_share(raw_form)
    R["B1"] = {"share_addr_L03": round(sh_a, 4), "top3_addr": top_a, "share_form_L12": round(sh_f, 4), "top3_form": top_f,
               "holds": sh_a > 0.5 and sh_f > 0.5 and top_a == top_f, "refuted": sh_a < 0.3 or sh_f < 0.3 or top_a != top_f}
    coords = top_a
    R["cos_cache_derived_mean"] = round(cos(raw_addr, raw_form), 4)

    # --- token counts -------------------------------------------------------
    from transformers import AutoTokenizer
    from config_io import resolve as resolve_model
    tok = AutoTokenizer.from_pretrained(resolve_model("llama-3-2-1b")["hf_id"])
    R["bos_token_id_llama"] = tok.bos_token_id
    Tcount = {k: [len(tok(t)["input_ids"]) for t in v] for k, v in T.items()}   # includes BOS

    # --- B2 / B3: 1/T law and sign -------------------------------------------
    B2, B3 = {}, {}
    for corpus, (pk, nk, layer) in {"addresses": ("addr_pos", "addr_neg", L_ADDR), "formality": ("form_pos", "form_neg", L_FORM)}.items():
        d_inv = st.mean(1 / t for t in Tcount[pk]) - st.mean(1 / t for t in Tcount[nk])
        B3[corpus] = {"delta_mean_inv_T": round(d_inv, 5), "mean_T": [round(st.mean(Tcount[pk]), 2), round(st.mean(Tcount[nk]), 2)], "coords": {}}
        for side in (pk, nk):
            B2[f"{corpus}/{side}"] = {}
            for c in coords:
                slope, r2 = linfit([1 / t for t in Tcount[side]], acts[side][:, layer, c].tolist())
                B2[f"{corpus}/{side}"][str(c)] = {"slope": round(slope, 3), "r2": round(r2, 4)}
        raw = acts[pk][:, layer].mean(0) - acts[nk][:, layer].mean(0)
        for c in coords:
            B3[corpus]["coords"][str(c)] = {"raw_diff": round(float(raw[c]), 4), "sign_matches_delta_inv_T": (float(raw[c]) > 0) == (d_inv > 0)}
    r2s = [v["r2"] for side in B2.values() for v in side.values()]
    R["B2"] = {"fits": B2, "min_r2": round(min(r2s), 4), "holds": min(r2s) > 0.9, "refuted": min(r2s) < 0.5}
    signs = [v["sign_matches_delta_inv_T"] for c in B3.values() for v in c["coords"].values()]
    R["B3"] = {"per_corpus": B3, "holds": all(signs), "refuted": not all(signs)}

    # --- B4: counterfactual re-pooling ----------------------------------------
    from core.activations import forward_batch_multi, mean_diff_variants
    from core.llm_loader import load_model
    model, tok2 = load_model("llama-3-2-1b")
    device = str(next(model.parameters()).device)
    fresh = {k: forward_batch_multi(v, model, tok2, ("mean", "mean_nobos"), device=device) for k, v in T.items()}
    out = {}
    for pool in ("mean", "mean_nobos"):
        va = mean_diff_variants(fresh["addr_pos"][pool], fresh["addr_neg"][pool])["norm"][L_ADDR]
        vf = mean_diff_variants(fresh["form_pos"][pool], fresh["form_neg"][pool])["norm"][L_FORM]
        out[pool] = {"cos_addr_form": round(cos(va, vf), 4), "share_addr": round(topk_share(va)[0], 4),
                     "share_form": round(topk_share(vf)[0], 4)}
    out["mean"]["cos_vs_cache_derived"] = round(cos(
        mean_diff_variants(fresh["addr_pos"]["mean"], fresh["addr_neg"]["mean"])["raw"][L_ADDR], raw_addr), 4)
    drift = abs(out["mean"]["cos_addr_form"] - R["cos_cache_derived_mean"])
    nb = abs(out["mean_nobos"]["cos_addr_form"])
    R["B4"] = {**out, "abs_diff_mean_vs_cache": round(drift, 4), "holds": nb < 0.3 and drift < 0.01 and abs(out["mean"]["cos_addr_form"]) > 0.9,
               "refuted": nb > 0.5 or drift > 0.05}

    # --- B5: Qwen3 control -------------------------------------------------------
    if args.with_qwen:
        qa = load(QWEN["addr_pos"]); qn = load(QWEN["addr_neg"])
        raw_q = qa[:, 6].mean(0) - qn[:, 6].mean(0)
        sh_q, top_q = topk_share(raw_q)
        qtok = AutoTokenizer.from_pretrained(resolve_model("qwen-3-8b")["hf_id"])
        R["B5"] = {"bos_token_id_qwen": qtok.bos_token_id, "share_addr_L06": round(sh_q, 4), "top3": top_q,
                   "holds": qtok.bos_token_id is None and sh_q < 0.2, "refuted": sh_q > 0.5}

    accepted = all(R[k]["holds"] for k in ("B1", "B2", "B3", "B4"))
    R["verdict"] = "claim ACCEPTED (B1-B4 hold)" if accepted else "claim NOT accepted as written; see per-prediction rows"
    (HERE / "bos_pooling.json").write_text(json.dumps(R, indent=1))

    L = [f"# BOS-pooling evidence — regenerated {R['run_started']}", "",
         f"Auto-generated by `bos_pooling_test.py` from `bos_pooling.json`; protocol sha256 `{R['protocol_sha256'][:16]}…`. "
         f"Llama BOS token id: {R['bos_token_id_llama']}.", "", f"## Verdict: **{R['verdict']}**", "",
         "| ID | holds | refuted | key numbers |", "|---|---|---|---|",
         f"| B1 | {R['B1']['holds']} | {R['B1']['refuted']} | top-3 share addr@L03 {R['B1']['share_addr_L03']}, form@L12 {R['B1']['share_form_L12']}; coords {R['B1']['top3_addr']} vs {R['B1']['top3_form']} |",
         f"| B2 | {R['B2']['holds']} | {R['B2']['refuted']} | min R² over sides × coords = {R['B2']['min_r2']} |",
         f"| B3 | {R['B3']['holds']} | {R['B3']['refuted']} | Δmean(1/T): " + ", ".join(f"{k} {v['delta_mean_inv_T']} (T {v['mean_T'][0]} vs {v['mean_T'][1]})" for k, v in R['B3']['per_corpus'].items()) + " |",
         f"| B4 | {R['B4']['holds']} | {R['B4']['refuted']} | cos BOS-included {R['B4']['mean']['cos_addr_form']} (cache-derived {R['cos_cache_derived_mean']}), BOS-excluded {R['B4']['mean_nobos']['cos_addr_form']}; shares excl. {R['B4']['mean_nobos']['share_addr']} / {R['B4']['mean_nobos']['share_form']} |"]
    if "B5" in R:
        L.append(f"| B5 | {R['B5']['holds']} | {R['B5']['refuted']} | Qwen3 bos_token_id {R['B5']['bos_token_id_qwen']}, top-3 share {R['B5']['share_addr_L06']} |")
    L += ["", "## 1/T fits (slope, R²) per side and coordinate", "", "| side | " + " | ".join(f"c{c}" for c in coords) + " |", "|---|" + "---|" * len(coords)]
    for side, fits in R["B2"]["fits"].items():
        L.append(f"| {side} | " + " | ".join(f"{fits[str(c)]['slope']}, R²={fits[str(c)]['r2']}" for c in coords) + " |")
    (HERE / "bos_pooling.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
