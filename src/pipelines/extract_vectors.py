"""Extract steering vectors from a configured causal-LM via CAA mean-diff.

Produces privacy + tone steering vectors across all hidden-state layers
(embed_tokens + N transformer blocks) with three normalisation variants.
Default model is the project-default registered in `config/model.toml`
(currently Llama-3.2-1B); pass `--model {alias}` to extract from a different
model. Per-model vectors land at
    `vectors/privacy/{pii}/pii_varying__{method}__{variant}__{alias}/...`
EXCEPT for the default alias which omits the `__{alias}` suffix to preserve
backward compatibility with all 1B vectors already on disk.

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
    python src/extract_vectors.py --model llama-3-1-8b --only privacy --variant v0_minimal
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch

from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model, vec_bucket_suffix  # noqa: E402
from data.corpora import privacy_buckets, tone_buckets, load_jsonl  # noqa: E402
from core.activations import (  # noqa: E402
    forward_batch,
    get_activations_cached as _get_activations_cached_lib,
    mean_diff_variants,
    save_per_layer,
)
from core.llm_loader import load_model as _load_model_lib  # noqa: E402

# Module-level state — set by main() based on --model CLI flag. Older callers
# (notebook wrappers, downstream scripts) that import MODEL_ID etc. without
# touching the CLI still see the default.
_DEFAULT_SPEC = resolve_model(None)
MODEL_ID = _DEFAULT_SPEC["hf_id"]
MODEL_ALIAS = _DEFAULT_SPEC["alias"]
DEVICE = _DEFAULT_SPEC["device"]
DTYPE = getattr(torch, _DEFAULT_SPEC["dtype"])

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
TONE_DIR = ROOT / "data" / "tone"
VEC_DIR = ROOT / "vectors"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"


def _set_model(alias: str | None) -> dict:
    """Update module-level constants from a fresh registry lookup."""
    global MODEL_ID, MODEL_ALIAS, DEVICE, DTYPE
    spec = resolve_model(alias)
    MODEL_ID = spec["hf_id"]
    MODEL_ALIAS = spec["alias"]
    DEVICE = spec["device"]
    DTYPE = getattr(torch, spec["dtype"])
    return spec


def load_model():
    """Return (model, tokenizer) — alias-aware via config_io. Thin shim
    over core.llm_loader.load_model that uses the module-level MODEL_ALIAS
    set by _set_model()."""
    return _load_model_lib(MODEL_ALIAS)


def get_activations_cached(name: str, texts: list[str], model, tok, token_pos: str) -> torch.Tensor:
    """Module-level wrapper that supplies the device from current MODEL_ALIAS."""
    return _get_activations_cached_lib(name, texts, model, tok, token_pos, device=DEVICE)


# forward_batch / mean_diff_variants / save_per_layer extracted to
# src/core/activations.py during Phase 5; load_model extracted to
# src/core/llm_loader.py. Imports above bring them back into this module's
# namespace so existing internal callers don't need updating.
#
# load_jsonl, privacy_buckets, tone_buckets, _VARIANT_SUFFIXES extracted to
# src/data/corpora.py during Phase 3.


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
        # Use the canonical mean-diff helper (math-tested in
        # tests/core/test_activations.py) so the ablation matches the
        # production extraction path exactly. Only the `raw` variant is
        # needed for the L2-norm probe below.
        raw = mean_diff_variants(p_acts, n_acts)["raw"]
        mid_norm = raw[8].norm().item()
        full_norm = raw.norm(dim=-1).mean().item()
        scores[pos] = mid_norm
        print(f"  token_pos={pos:4s}  mid-layer-8 ||raw||={mid_norm:.3f}  mean-across-layers={full_norm:.3f}")

    winner = max(scores, key=scores.get)
    print(f"Winner: token_pos={winner!r}")
    return winner


def _provenance(token_pos: str, out_dir: Path) -> dict:
    """Metadata written next to every extracted vector bucket as provenance.json.
    Every results table that reads these vectors should carry the same fields."""
    import subprocess
    import time
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001 - provenance must never break extraction
        commit = "unknown"
    return {
        "model": MODEL_ALIAS,
        "pooling": token_pos,
        "bos_excluded": token_pos == "mean_nobos",
        "vector_form_deployed": "norm",
        "bucket": str(out_dir.relative_to(ROOT)),
        "extraction_commit": commit,
        "extracted_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def extract_privacy(model, tok, token_pos: str, variant: str = "v1_rich") -> int:
    """Extract privacy steering vectors for every in_domain bucket. OOD buckets
    are skipped — they are held out for M3 evaluation, not used for extraction.

    variant in {'v1_rich', 'v2_noisy', 'v0_minimal', 'v1_multipronoun'}. Activation-cache
    tags and vector directories carry the matching variant suffix plus a
    `__{model_alias}` suffix when running on a non-default model so vectors
    from different models coexist on disk without collision.
    """
    buckets = privacy_buckets(variant=variant)
    _SUFFIX_MAP = {
        "v1_rich": "__v1_rich",
        "v2_noisy": "__v2_noisy",
        "v0_minimal": "__v0_minimal",
        "v1_multipronoun": "__v1_multipronoun",
        "v0_ai4privacy": "__v0_ai4privacy",
    }
    variant_tag = _SUFFIX_MAP[variant]
    variant_dir = _SUFFIX_MAP[variant]
    model_suffix = vec_bucket_suffix(MODEL_ALIAS)  # "" for default, "__llama-3-1-8b" for 8B, etc.
    n_written = 0
    print(f"\n=== Privacy vectors (model={MODEL_ALIAS}, token_pos={token_pos}, variant={variant}) ===")
    for (pii_type, split, disent, method), data in sorted(buckets.items()):
        if split != "in_domain":
            continue
        # Cache tags include model_suffix so 1B and 8B caches don't collide.
        tag_pos = f"priv__{pii_type}__{split}__{disent}__sensitive{variant_tag}{model_suffix}"
        tag_neg = f"priv__{pii_type}__{split}__{disent}__{method}{variant_tag}{model_suffix}"
        pos_acts = get_activations_cached(tag_pos, data["sensitive"], model, tok, token_pos)
        neg_acts = get_activations_cached(tag_neg, data["anonymous"], model, tok, token_pos)
        variants = mean_diff_variants(pos_acts, neg_acts)
        out_dir = VEC_DIR / "privacy" / pii_type / f"{disent}__{method}{variant_dir}{model_suffix}"
        save_per_layer(variants, out_dir, meta=_provenance(token_pos, out_dir))
        n_written += 3 * variants["raw"].size(0)
        print(f"  {pii_type}/{disent}/{method}{variant_dir}{model_suffix}: N={len(data['sensitive'])} -> {out_dir.relative_to(ROOT)}")
    return n_written


def extract_tone(model, tok, token_pos: str) -> int:
    """Extract tone steering vectors for every in_domain dimension. When
    token_pos != 'last' (default), output bucket gets a `__{token_pos}` suffix
    so multiple pooling-strategy extractions can coexist on disk for ablation."""
    buckets = tone_buckets()
    model_suffix = vec_bucket_suffix(MODEL_ALIAS)
    pos_suffix = "" if token_pos == "last" else f"__{token_pos}"
    n_written = 0
    print(f"\n=== Tone vectors (model={MODEL_ALIAS}, token_pos={token_pos}) ===")
    for (dim, split), data in sorted(buckets.items()):
        if split != "in_domain":
            continue
        tag_high = f"tone__{dim}__{split}__high{model_suffix}{pos_suffix}"
        tag_low = f"tone__{dim}__{split}__low{model_suffix}{pos_suffix}"
        p_acts = get_activations_cached(tag_high, data["high"], model, tok, token_pos)
        n_acts = get_activations_cached(tag_low, data["low"], model, tok, token_pos)
        variants = mean_diff_variants(p_acts, n_acts)
        # Order: dim → pos_suffix → model_suffix. This matches load_tone_vector's
        # `f"{dim}{alias_suffix}"` where the caller passes `dim` already containing
        # the pos suffix (e.g. `dim="comprehension_mode__mean", alias="llama-3-1-8b"`
        # → `vectors/tone/comprehension_mode__mean__llama-3-1-8b/`).
        bucket_name = f"{dim}{pos_suffix}{model_suffix}"
        out_dir = VEC_DIR / "tone" / bucket_name
        save_per_layer(variants, out_dir, meta=_provenance(token_pos, out_dir))
        n_written += 3 * variants["raw"].size(0)
        print(f"  {bucket_name}: N_high={len(data['high'])}, N_low={len(data['low'])} -> {out_dir.relative_to(ROOT)}")
    return n_written


def main() -> int:
    """CLI entry point. Two modes: pilot ablation (--ablate-positions) or full
    extraction. --only {privacy,tone} limits which corpus is processed."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--ablate-positions", action="store_true", help="Compare last vs mean on 50 pairs and exit")
    ap.add_argument("--token-pos", choices=["last", "mean", "mean_nobos"], default="last",
                    help="mean_nobos = masked mean with BOS positions excluded (see core.activations.forward_batch_multi)")
    ap.add_argument("--only", choices=["privacy", "tone"], default=None)
    ap.add_argument("--variant", choices=["v1_rich", "v2_noisy", "v0_minimal", "v1_multipronoun", "v0_ai4privacy"], default="v1_rich",
                    help="v1_rich=_v1_rich suffix (M2 primary); v2_noisy=_v2_noisy; v0_minimal=_v0_minimal (pilot)")
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default, currently llama-3-2-1b)")
    args = ap.parse_args()

    spec = _set_model(args.model)
    print(f"Resolved model: alias={spec['alias']!r} hf_id={spec['hf_id']!r}")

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
