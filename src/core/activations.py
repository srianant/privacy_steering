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


POOLINGS = ("last", "mean", "mean_nobos")


@torch.no_grad()
def forward_batch_multi(
    texts: list[str],
    model,
    tok,
    poolings: tuple[str, ...] = ("mean",),
    device: str = "mps",
    batch_size: int = 16,
    max_length: int = 128,
) -> dict[str, torch.Tensor]:
    """Run the model once and return per-text activations under several poolings.

    Returns {pooling: (N, n_layers, hidden_dim) fp32 tensor on CPU}. Poolings:
      'last'       -> hidden state at the last non-pad position
      'mean'       -> attention-masked mean across all non-pad positions
                      (includes the BOS position; the legacy deployed form)
      'mean_nobos' -> attention-masked mean with every BOS-token position
                      excluded. BOS carries massive activations whose 1/T
                      dilution dominates masked-mean difference vectors on
                      Llama (paper/aaai/audit/bos_dilution_test.md). On a
                      tokenizer with no BOS (Qwen3) this equals 'mean'.
    Padding truncates at `max_length` tokens (128 by default — safe for our
    <= ~130-char sentences; raise it for planted / long corpora).
    """
    unknown = set(poolings) - set(POOLINGS)
    if unknown:
        raise ValueError(f"Unknown token_pos: {sorted(unknown)}")
    bos_id = getattr(tok, "bos_token_id", None)
    acts: dict[str, list[torch.Tensor]] = {p: [] for p in poolings}
    for i in range(0, len(texts), batch_size):
        chunk = texts[i : i + batch_size]
        enc = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=max_length).to(device)
        out = model(**enc, output_hidden_states=True)
        hs = torch.stack(out.hidden_states, dim=1)  # (B, L, T, H)
        attn = enc["attention_mask"]
        for p in poolings:
            if p == "last":
                last_idx = attn.sum(dim=1) - 1
                b_idx = torch.arange(hs.size(0), device=hs.device)
                picked = hs[b_idx, :, last_idx, :]
            else:
                m = attn
                if p == "mean_nobos" and bos_id is not None:
                    m = m * (enc["input_ids"] != bos_id).to(m.dtype)
                m4 = m.unsqueeze(1).unsqueeze(-1).to(hs.dtype)
                picked = (hs * m4).sum(dim=2) / m4.sum(dim=2).clamp(min=1)
            acts[p].append(picked.float().cpu())
    return {p: torch.cat(v, dim=0) for p, v in acts.items()}


def forward_batch(
    texts: list[str],
    model,
    tok,
    token_pos: str,
    device: str = "mps",
    batch_size: int = 16,
) -> torch.Tensor:
    """Run the model and return per-text activations at every hidden-state layer.

    Returns a (N, n_layers, hidden_dim) fp32 tensor on CPU. token_pos is one of
    `POOLINGS` ('last', 'mean', 'mean_nobos'); see `forward_batch_multi`.
    """
    return forward_batch_multi(texts, model, tok, (token_pos,), device=device, batch_size=batch_size)[token_pos]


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


def save_per_layer(vectors: dict[str, torch.Tensor], out_dir: Path, meta: dict | None = None) -> None:
    """Write one .pt per (variant, layer). `.clone()` avoids saving the whole
    parent tensor storage along with each slice.

    `meta`, when given, is written next to the vectors as `provenance.json`
    (pooling, BOS handling, model, extraction commit). `scripts/verify_vectors.py`
    compares it against the pooling the saved vector actually matches."""
    out_dir.mkdir(parents=True, exist_ok=True)
    n_layers = vectors["raw"].size(0)
    for variant, v in vectors.items():
        for layer in range(n_layers):
            torch.save(v[layer].clone(), out_dir / f"layer_{layer:02d}_{variant}.pt")
    if meta is not None:
        import json
        (out_dir / "provenance.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
