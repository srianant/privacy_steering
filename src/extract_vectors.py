"""Extract steering vectors from Llama-3.2-1B activations (CAA mean-diff).

Produces privacy + tone steering vectors across all hidden-state layers (17:
embedding + 16 transformer blocks) with three normalisation variants.

Normalisation variants:
  raw    = mean(positive) - mean(negative)
  norm   = raw / ||raw||_2  (unit length)
  meanc  = raw with projection onto batch centroid direction removed
           (centroid = 0.5 * (mean(pos) + mean(neg)); common-mode-removed
           alternative to raw)

Token-position options:
  last  = hidden state at last non-pad token
  mean  = mean hidden state across all non-pad tokens

Usage:
    python src/extract_vectors.py --ablate-positions
    python src/extract_vectors.py --token-pos last
    python src/extract_vectors.py --token-pos last --only privacy
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"
DTYPE = torch.float16

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
TONE_DIR = ROOT / "data" / "tone"
VEC_DIR = ROOT / "vectors"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"


def load_model():
    """Return (model, tokenizer) for Llama-3.2-1B on MPS fp16. Pads with eos."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=DTYPE, device_map=DEVICE)
    model.eval()
    return model, tok


@torch.no_grad()
def forward_batch(texts: list[str], model, tok, token_pos: str, batch_size: int = 16) -> torch.Tensor:
    """Run the model and return per-text activations at every hidden-state layer.

    Returns a (N, n_layers, hidden_dim) fp32 tensor on CPU.  For Llama-3.2-1B
    n_layers = 17 (embedding + 16 transformer blocks). token_pos selects how to
    collapse the sequence dimension T:
      'last' -> hidden state at the last non-pad position
      'mean' -> attention-masked mean across all non-pad positions
    Padding truncates at 128 tokens — safe for our <= ~130-char sentences.
    """
    all_acts: list[torch.Tensor] = []
    for i in range(0, len(texts), batch_size):
        chunk = texts[i : i + batch_size]
        enc = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=128).to(DEVICE)
        out = model(**enc, output_hidden_states=True)
        hs = torch.stack(out.hidden_states, dim=1)  # (B, L, T, H)
        mask = enc["attention_mask"].unsqueeze(1).unsqueeze(-1).to(hs.dtype)
        if token_pos == "last":
            last_idx = enc["attention_mask"].sum(dim=1) - 1
            b_idx = torch.arange(hs.size(0), device=hs.device)
            picked = hs[b_idx, :, last_idx, :]
        elif token_pos == "mean":
            picked = (hs * mask).sum(dim=2) / mask.sum(dim=2).clamp(min=1)
        else:
            raise ValueError(f"Unknown token_pos: {token_pos}")
        all_acts.append(picked.float().cpu())
    return torch.cat(all_acts, dim=0)


def get_activations_cached(name: str, texts: list[str], model, tok, token_pos: str) -> torch.Tensor:
    """Return cached activations if shape matches, otherwise recompute and overwrite.

    Shape mismatch (cached N != current len(texts)) triggers recompute — protects
    against stale caches when the underlying dataset changed."""
    ACT_CACHE.mkdir(parents=True, exist_ok=True)
    cache_path = ACT_CACHE / f"{name}__{token_pos}.pt"
    if cache_path.exists():
        cached = torch.load(cache_path, weights_only=True)
        if cached.size(0) == len(texts):
            return cached
        print(f"  [cache miss] {cache_path.name}: cached N={cached.size(0)} vs current N={len(texts)}; recomputing")
    acts = forward_batch(texts, model, tok, token_pos)
    torch.save(acts, cache_path)
    return acts


def mean_diff_variants(pos_acts: torch.Tensor, neg_acts: torch.Tensor) -> dict[str, torch.Tensor]:
    """Compute the three steering-vector variants per layer.

    Inputs are (N_pos, L, H) and (N_neg, L, H). Returns a dict with:
      raw   = mean(pos) - mean(neg)                            shape (L, H)
      norm  = raw / ||raw||  per layer                         shape (L, H)
      meanc = raw with the component along the batch centroid direction removed,
              where centroid = 0.5 * (mean(pos) + mean(neg))   shape (L, H)
    """
    p_mean = pos_acts.mean(dim=0)
    n_mean = neg_acts.mean(dim=0)
    raw = p_mean - n_mean
    norms = raw.norm(dim=-1, keepdim=True).clamp(min=1e-8)
    unit_norm = raw / norms
    centroid = 0.5 * (p_mean + n_mean)
    c_unit = centroid / centroid.norm(dim=-1, keepdim=True).clamp(min=1e-8)
    proj = (raw * c_unit).sum(dim=-1, keepdim=True) * c_unit
    meanc = raw - proj
    return {"raw": raw, "norm": unit_norm, "meanc": meanc}


def save_per_layer(vectors: dict[str, torch.Tensor], out_dir: Path) -> None:
    """Write one .pt per (variant, layer). `.clone()` avoids saving the whole
    parent tensor storage along with each slice."""
    out_dir.mkdir(parents=True, exist_ok=True)
    n_layers = vectors["raw"].size(0)
    for variant, v in vectors.items():
        for layer in range(n_layers):
            torch.save(v[layer].clone(), out_dir / f"layer_{layer:02d}_{variant}.pt")


def load_jsonl(path: Path) -> list[dict]:
    """Read a JSONL file into a list of dicts."""
    return [json.loads(l) for l in path.open()]


_VARIANT_SUFFIXES = {
    "v1_rich": "_v1_rich",
    "v2_noisy": "_v2_noisy",
    "v0_minimal": "_v0_minimal",
    "v1_multipronoun": "_v1_multipronoun",
}


def privacy_buckets(variant: str = "v1_rich") -> dict:
    """Group PII JSONL rows into {(pii_type, split, disent, method): {sensitive, anonymous}}.

    All variants have an explicit suffix: v1_rich reads `{disent}_v1_rich.jsonl`,
    v2_noisy reads `{disent}_v2_noisy.jsonl`, v0_minimal reads `{disent}_v0_minimal.jsonl`.
    The disent key in the output drops the variant suffix so downstream tagging is uniform;
    the variant is carried separately into the bucket tag."""
    buckets: dict[tuple, dict[str, list[str]]] = {}
    suffix = _VARIANT_SUFFIXES.get(variant)
    if suffix is None:
        raise ValueError(f"Unknown variant: {variant}")
    for pii_type_dir in sorted(PRIVACY_DIR.iterdir()):
        if not pii_type_dir.is_dir():
            continue
        pii_type = pii_type_dir.name
        for split_dir in pii_type_dir.iterdir():
            split = split_dir.name
            for jsonl in split_dir.glob("*.jsonl"):
                stem = jsonl.stem
                if not stem.endswith(suffix):
                    continue
                disent = stem[: -len(suffix)]
                for r in load_jsonl(jsonl):
                    key = (pii_type, split, disent, r["anonymization_method"])
                    b = buckets.setdefault(key, {"sensitive": [], "anonymous": []})
                    b["sensitive"].append(r["text_sensitive"])
                    b["anonymous"].append(r["text_anonymous"])
    return buckets


def tone_buckets() -> dict:
    """Group tone JSONL rows into {(dim, split): {high, low}}."""
    buckets: dict[tuple, dict[str, list[str]]] = {}
    for dim_dir in sorted(TONE_DIR.iterdir()):
        if not dim_dir.is_dir():
            continue
        dim = dim_dir.name
        for jsonl in dim_dir.glob("*.jsonl"):
            split = jsonl.stem
            for r in load_jsonl(jsonl):
                key = (dim, split)
                b = buckets.setdefault(key, {"high": [], "low": []})
                b[r["polarity"]].append(r["text"])
    return buckets


def ablate_token_positions(model, tok, n_pairs: int = 50) -> str:
    """Compare 'last' vs 'mean' token-position choices on a 50-pair pilot set.
    Returns the winning position (larger mid-layer-8 L2 norm of mean-diff)."""
    jsonl = PRIVACY_DIR / "names" / "in_domain" / "pii_varying_v1_rich.jsonl"
    rows = [r for r in load_jsonl(jsonl) if r["anonymization_method"] == "pronoun"][:n_pairs]
    sens = [r["text_sensitive"] for r in rows]
    anon = [r["text_anonymous"] for r in rows]
    print(f"Ablation on {len(sens)} pairs (names/in_domain/pii_varying/pronoun)")

    scores: dict[str, float] = {}
    for pos in ("last", "mean"):
        p_acts = forward_batch(sens, model, tok, pos)
        n_acts = forward_batch(anon, model, tok, pos)
        raw = p_acts.mean(0) - n_acts.mean(0)
        mid_norm = raw[8].norm().item()
        full_norm = raw.norm(dim=-1).mean().item()
        scores[pos] = mid_norm
        print(f"  token_pos={pos:4s}  mid-layer-8 ||raw||={mid_norm:.3f}  mean-across-layers={full_norm:.3f}")

    winner = max(scores, key=scores.get)
    print(f"Winner: token_pos={winner!r}")
    return winner


def extract_privacy(model, tok, token_pos: str, variant: str = "v1_rich") -> int:
    """Extract privacy steering vectors for every in_domain bucket. OOD buckets
    are skipped — they are held out for M3 evaluation, not used for extraction.

    variant in {'v1_rich', 'v2_noisy', 'v0_minimal'}. Activation-cache tags and
    vector directories carry the matching `__v1_rich` / `__v2_noisy` / `__v0_minimal`
    suffix so all variants coexist side-by-side."""
    buckets = privacy_buckets(variant=variant)
    _SUFFIX_MAP = {
        "v1_rich": "__v1_rich",
        "v2_noisy": "__v2_noisy",
        "v0_minimal": "__v0_minimal",
        "v1_multipronoun": "__v1_multipronoun",
    }
    variant_tag = _SUFFIX_MAP[variant]
    variant_dir = _SUFFIX_MAP[variant]
    n_written = 0
    print(f"\n=== Privacy vectors (token_pos={token_pos}, variant={variant}) ===")
    for (pii_type, split, disent, method), data in sorted(buckets.items()):
        if split != "in_domain":
            continue
        tag_pos = f"priv__{pii_type}__{split}__{disent}__sensitive{variant_tag}"
        tag_neg = f"priv__{pii_type}__{split}__{disent}__{method}{variant_tag}"
        pos_acts = get_activations_cached(tag_pos, data["sensitive"], model, tok, token_pos)
        neg_acts = get_activations_cached(tag_neg, data["anonymous"], model, tok, token_pos)
        variants = mean_diff_variants(pos_acts, neg_acts)
        out_dir = VEC_DIR / "privacy" / pii_type / f"{disent}__{method}{variant_dir}"
        save_per_layer(variants, out_dir)
        n_written += 3 * variants["raw"].size(0)
        print(f"  {pii_type}/{disent}/{method}{variant_dir}: N={len(data['sensitive'])} -> {out_dir.relative_to(ROOT)}")
    return n_written


def extract_tone(model, tok, token_pos: str) -> int:
    """Extract tone steering vectors for every in_domain dimension."""
    buckets = tone_buckets()
    n_written = 0
    print(f"\n=== Tone vectors (token_pos={token_pos}) ===")
    for (dim, split), data in sorted(buckets.items()):
        if split != "in_domain":
            continue
        tag_high = f"tone__{dim}__{split}__high"
        tag_low = f"tone__{dim}__{split}__low"
        p_acts = get_activations_cached(tag_high, data["high"], model, tok, token_pos)
        n_acts = get_activations_cached(tag_low, data["low"], model, tok, token_pos)
        variants = mean_diff_variants(p_acts, n_acts)
        out_dir = VEC_DIR / "tone" / dim
        save_per_layer(variants, out_dir)
        n_written += 3 * variants["raw"].size(0)
        print(f"  {dim}: N_high={len(data['high'])}, N_low={len(data['low'])} -> {out_dir.relative_to(ROOT)}")
    return n_written


def main() -> int:
    """CLI entry point. Two modes: pilot ablation (--ablate-positions) or full
    extraction. --only {privacy,tone} limits which corpus is processed."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--ablate-positions", action="store_true", help="Compare last vs mean on 50 pairs and exit")
    ap.add_argument("--token-pos", choices=["last", "mean"], default="last")
    ap.add_argument("--only", choices=["privacy", "tone"], default=None)
    ap.add_argument("--variant", choices=["v1_rich", "v2_noisy", "v0_minimal", "v1_multipronoun"], default="v1_rich",
                    help="v1_rich=_v1_rich suffix (M2 primary); v2_noisy=_v2_noisy; v0_minimal=_v0_minimal (pilot)")
    args = ap.parse_args()

    t0 = time.time()
    model, tok = load_model()
    print(f"Loaded {MODEL_ID} on {DEVICE} in {time.time()-t0:.1f}s")

    if args.ablate_positions:
        winner = ablate_token_positions(model, tok)
        print(f"\nRecommended: use --token-pos {winner} for full extraction.")
        return 0

    total = 0
    if args.only in (None, "privacy"):
        total += extract_privacy(model, tok, args.token_pos, variant=args.variant)
    if args.only in (None, "tone") and args.variant == "v1_rich":
        # Tone vectors only needed in v1_rich; v2_noisy overfit story is PII-specific.
        total += extract_tone(model, tok, args.token_pos)
    print(f"\nTotal vector files written: {total}")
    print(f"Total elapsed: {time.time()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
