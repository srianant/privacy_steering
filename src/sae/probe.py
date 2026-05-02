"""SAE probe for RQ4 — identifies candidate 'privacy' sparse features.

Primary path: chanind/sae-llama-3.2-1b-topk-res (TopK k=10, d_sae=16384,
Llama-3.2-1B resid_post; 15 layers available: blocks.0 .. blocks.14).

Usage:
    python src/sae/probe.py --n-pairs 80 --pii-type names
    python src/sae/probe.py --n-pairs 80 --pii-type names --layer 12
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from sae_lens import SAE, HookedSAETransformer

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
OUT_DIR = ROOT / "results" / "llama-3-2-1b" / "sae" / "probe"

MODEL_ID = "meta-llama/Llama-3.2-1B"
SAE_RELEASE = "chanind/sae-llama-3.2-1b-topk-res"
SAE_L0 = "l0-10"  # the only L0 variant published in this repo
DEVICE = "mps"


VARIANT_SUFFIXES = {
    "v1_rich": "v1_rich",
    "v2_noisy": "v2_noisy",
    "v0_minimal": "v0_minimal",
    "v1_multipronoun": "v1_multipronoun",
}


def load_pairs(pii_type: str, n: int, method: str = "pronoun",
               variant: str = "v1_rich") -> tuple[list[str], list[str]]:
    """Return up to n (sensitive, anonymous) text pairs from in_domain/pii_varying.

    `variant` selects the source corpus — default v1_rich is the uniform baseline; pass
    v0_minimal for addresses/phones per-PII-type config, or v1_multipronoun (names only)
    for the M3 names per-PII-type config.
    """
    suffix = VARIANT_SUFFIXES[variant]
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{suffix}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    rows = [r for r in rows if r["anonymization_method"] == method][:n]
    return [r["text_sensitive"] for r in rows], [r["text_anonymous"] for r in rows]


@torch.no_grad()
def encode_batch(model: HookedSAETransformer, sae: SAE, hook_name: str, texts: list[str], token_pos: str = "mean") -> torch.Tensor:
    """Encode each text through backbone + SAE and pool the sequence dim.
    Returns (N, d_sae) sparse-feature vectors on CPU."""
    feats = []
    for t in texts:
        tokens = model.to_tokens(t, prepend_bos=True).to(DEVICE)
        _, cache = model.run_with_cache(tokens, names_filter=[hook_name])
        resid = cache[hook_name][0].to(sae.W_enc.dtype)  # (T, d_model)
        sae_acts = sae.encode(resid)  # (T, d_sae)
        if token_pos == "last":
            feats.append(sae_acts[-1].float().cpu())
        else:
            feats.append(sae_acts.mean(dim=0).float().cpu())
    return torch.stack(feats)


def top_activating_tokens(
    model: HookedSAETransformer,
    sae: SAE,
    hook_name: str,
    texts: list[str],
    feature_ids: list[int],
    top_k: int = 3,
) -> dict[int, list[tuple[float, str]]]:
    """For each candidate feature, scan every text and record the top-k
    (activation, 5-token context) tuples at the peak-activating position.
    Used to validate monosemanticity of candidate features by human inspection."""
    per_feat_records: dict[int, list[tuple[float, str]]] = {fid: [] for fid in feature_ids}
    for t in texts:
        tokens = model.to_tokens(t, prepend_bos=True).to(DEVICE)
        _, cache = model.run_with_cache(tokens, names_filter=[hook_name])
        resid = cache[hook_name][0].to(sae.W_enc.dtype)
        sae_acts = sae.encode(resid).float().cpu()
        token_strs = [model.to_string(tokens[0, i]) for i in range(tokens.shape[1])]
        for fid in feature_ids:
            col = sae_acts[:, fid]
            best_idx = int(col.argmax().item())
            best_val = float(col[best_idx].item())
            ctx_lo = max(0, best_idx - 3)
            ctx_hi = min(len(token_strs), best_idx + 2)
            ctx = "".join(token_strs[ctx_lo:ctx_hi])
            per_feat_records[fid].append((best_val, ctx))
    return {fid: sorted(r, key=lambda x: -x[0])[:top_k] for fid, r in per_feat_records.items()}


def main() -> int:
    """Run an SAE probe for one (pii_type, method, layer) cell and write a
    Markdown report plus a .pt of top feature IDs to results/llama-3-2-1b/sae/probe/."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-pairs", type=int, default=80)
    ap.add_argument("--pii-type", default="names", choices=["names", "addresses", "phones"])
    ap.add_argument("--method", default="pronoun",
                    choices=["pronoun", "placeholder", "synthetic", "multi_pronoun"])
    ap.add_argument("--variant", default="v1_rich",
                    choices=list(VARIANT_SUFFIXES.keys()),
                    help="Source corpus variant (default v1_rich — the uniform baseline)")
    ap.add_argument("--layer", type=int, default=8, help="Decoder layer (0..14) for SAE hook")
    ap.add_argument("--top-k-features", type=int, default=20)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    sae_id = f"blocks.{args.layer}.hook_resid_post/{SAE_L0}"
    hook_name = f"blocks.{args.layer}.hook_resid_post"

    sens, anon = load_pairs(args.pii_type, args.n_pairs, args.method, args.variant)
    print(f"Loaded {len(sens)} pairs (pii_type={args.pii_type}, method={args.method}, "
          f"variant={args.variant})")

    print(f"Loading SAE ({SAE_RELEASE} @ {sae_id})...")
    sae = SAE.from_pretrained(release=SAE_RELEASE, sae_id=sae_id, device=DEVICE)

    print(f"Loading backbone ({MODEL_ID})...")
    kwargs = dict(sae.cfg.metadata.model_from_pretrained_kwargs or {})
    model = HookedSAETransformer.from_pretrained_no_processing(MODEL_ID, device=DEVICE, dtype=torch.float16, **kwargs)

    print("Encoding sensitive set...")
    sens_feats = encode_batch(model, sae, hook_name, sens)
    print("Encoding anonymous set...")
    anon_feats = encode_batch(model, sae, hook_name, anon)

    delta = sens_feats.mean(dim=0) - anon_feats.mean(dim=0)
    top_vals, top_ids = delta.topk(args.top_k_features)
    top_ids_list = top_ids.tolist()
    print(f"\nTop-{args.top_k_features} features (sensitive - anonymous mean delta):")
    for fid, val in zip(top_ids_list, top_vals.tolist()):
        print(f"  feature {fid:6d}  delta={val:+.3f}")

    print("\nProbing max-activating tokens per feature (on sensitive set)...")
    activations = top_activating_tokens(model, sae, hook_name, sens, top_ids_list, top_k=3)

    report_lines = [
        "# SAE Probe — RQ4 candidate privacy features",
        f"Model: {MODEL_ID}  |  SAE: {SAE_RELEASE} @ {sae_id}",
        f"SAE type: TopK (k={sae.cfg.k}), d_sae={sae.cfg.d_sae}, d_in={sae.cfg.d_in}",
        f"PII type: {args.pii_type}  |  anonymization: {args.method}  |  corpus variant: {args.variant}  |  n_pairs: {len(sens)}",
        "",
        "## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))",
        "",
        "| rank | feature_id | delta | top-3 max-activating contexts |",
        "|---:|---:|---:|---|",
    ]
    for rank, (fid, val) in enumerate(zip(top_ids_list, top_vals.tolist()), start=1):
        ctx_strs = "; ".join(f"{v:.2f}:{c.strip()!r}" for v, c in activations[fid])
        report_lines.append(f"| {rank} | {fid} | {val:+.3f} | {ctx_strs} |")

    # Filename tagging: v1_rich (the original baseline corpus) keeps the
    # existing untagged naming for backward compatibility with the L00/L03/L08/
    # L12 v1_rich probes already on disk; other variants embed the variant tag.
    if args.variant == "v1_rich":
        tag = f"{args.pii_type}_{args.method}_L{args.layer:02d}"
    else:
        tag = f"{args.pii_type}_{args.method}_{args.variant}_L{args.layer:02d}"
    report_path = OUT_DIR / f"probe_{tag}.md"
    report_path.write_text("\n".join(report_lines))
    print(f"\nWrote {report_path}")

    torch.save(
        {
            "top_feature_ids": top_ids_list,
            "deltas": top_vals.tolist(),
            "pii_type": args.pii_type,
            "method": args.method,
            "variant": args.variant,
            "layer": args.layer,
            "sae_id": sae_id,
        },
        OUT_DIR / f"probe_{tag}.pt",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
