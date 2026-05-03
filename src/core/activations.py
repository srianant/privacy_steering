"""Activation extraction + caching + mean-diff vector computation.

Pure-tensor library extracted from extract_vectors.py during Phase 5 of the
src/ structure refactor. No model loading, no CLI parsing — just the four
operations that produce steering vectors:

  forward_batch          — run the model, return (N, L, H) per-text activations
  get_activations_cached — wrap forward_batch with a shape-validated disk cache
  mean_diff_variants     — three normalisation variants of the mean-diff vector
  save_per_layer         — persist one .pt file per (variant × layer)

The activation cache lives at `vectors/_activation_cache/{tag}__{token_pos}.pt`.
"""

from __future__ import annotations

from pathlib import Path

import torch

from _root import find_project_root

ROOT = find_project_root()
ACT_CACHE = ROOT / "vectors" / "_activation_cache"


@torch.no_grad()
def forward_batch(
    texts: list[str],
    model,
    tok,
    token_pos: str,
    device: str = "mps",
    batch_size: int = 16,
) -> torch.Tensor:
    """Run the model and return per-text activations at every hidden-state layer.

    Returns a (N, n_layers, hidden_dim) fp32 tensor on CPU. token_pos selects
    how to collapse the sequence dimension T:
      'last' -> hidden state at the last non-pad position
      'mean' -> attention-masked mean across all non-pad positions
    Padding truncates at 128 tokens — safe for our <= ~130-char sentences.
    """
    all_acts: list[torch.Tensor] = []
    for i in range(0, len(texts), batch_size):
        chunk = texts[i : i + batch_size]
        enc = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=128).to(device)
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


def get_activations_cached(
    name: str,
    texts: list[str],
    model,
    tok,
    token_pos: str,
    device: str = "mps",
) -> torch.Tensor:
    """Return cached activations if shape matches, otherwise recompute and overwrite.

    Shape mismatch (cached N != current len(texts)) triggers recompute — protects
    against stale caches when the underlying dataset changed.
    """
    ACT_CACHE.mkdir(parents=True, exist_ok=True)
    cache_path = ACT_CACHE / f"{name}__{token_pos}.pt"
    if cache_path.exists():
        try:
            cached = torch.load(cache_path, weights_only=True)
        except (EOFError, RuntimeError, OSError) as e:
            # Truncated/corrupt cache from an interrupted previous extraction —
            # recompute and overwrite. Surfaced 2026-05-02 when a partial 8B
            # extract run left empty .pt files that crashed downstream torch.load.
            print(f"  [cache corrupt] {cache_path.name}: {e}; recomputing")
        else:
            if cached.size(0) == len(texts):
                return cached
            print(f"  [cache miss] {cache_path.name}: cached N={cached.size(0)} vs current N={len(texts)}; recomputing")
    acts = forward_batch(texts, model, tok, token_pos, device=device)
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
