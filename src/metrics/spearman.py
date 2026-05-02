"""M5: Spearman ρ between BM25 (lexical) and cosine (representation) similarity.

For each pair of texts in a corpus, compute BM25 token-overlap score AND
cosine similarity in the model's activation space at a given layer. The
Spearman rank-correlation between the two rankings answers: does the
model's representation track surface-form word overlap?

  ρ ≈ 1.0  → model represents lexical surface form (overfitting signal)
  ρ ≈ 0.0  → representation encodes semantic content beyond shared tokens
  ρ < 0    → activations are anti-correlated with lexical similarity (rare)

This metric was the headline finding of the v0_minimal corpus pilot:
  v1_rich phones at L12: ρ = 0.93   (textbook surface-form overfitting)
  v0_minimal phones at L12: ρ = 0.55 (concept-level signal recovered)
"""

from __future__ import annotations

import random

import torch
from rank_bm25 import BM25Okapi
from scipy.stats import spearmanr

from .au_alignment import l2_normalize


def bm25_cosine_spearman(
    texts: list[str],
    acts_layer: torch.Tensor,
    max_pairs: int = 2000,
    seed: int = 0,
) -> float:
    """Spearman ρ between BM25 similarity (lexical) and cosine similarity (semantic)
    over random text pairs. High ρ = model relies on lexical cues."""
    tokenised = [t.lower().split() for t in texts]
    bm25 = BM25Okapi(tokenised)
    rng = random.Random(seed)
    n = len(texts)
    pair_idx = [(i, j) for i in range(n) for j in range(i + 1, n)]
    if len(pair_idx) > max_pairs:
        pair_idx = rng.sample(pair_idx, max_pairs)
    f = l2_normalize(acts_layer)
    bm_scores = []
    cos_scores = []
    for i, j in pair_idx:
        bm_scores.append(bm25.get_scores(tokenised[j])[i])
        cos_scores.append(float(f[i] @ f[j]))
    rho, _ = spearmanr(bm_scores, cos_scores)
    return float(rho)
