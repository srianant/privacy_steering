"""Tests for the mean-diff vector extraction (advisor item 5 — load-bearing component #1).

`extract_vectors.mean_diff_variants` produces three steering-vector variants per layer
from positive and negative activation tensors:
  raw   = mean(pos) - mean(neg)
  norm  = raw / ||raw||  (per layer)
  meanc = raw projected onto the null space of the batch centroid

Tests below cover the math layer (no LLM forward pass needed).
"""

from __future__ import annotations

import math

import pytest
import torch

from core.activations import mean_diff_variants


# ----------------------------------------------------------------------------
# Fixtures
# ----------------------------------------------------------------------------


@pytest.fixture
def simple_pos_neg() -> tuple[torch.Tensor, torch.Tensor]:
    """Hand-crafted (N, L, H) tensors with a known mean-diff:

    - 1 layer (L=1), 4 hidden dims (H=4)
    - 2 positive samples, 2 negative samples
    - mean(pos) = [2, 4, 6, 8] ; mean(neg) = [1, 2, 3, 4]
    - raw = [1, 2, 3, 4]  ;  ||raw|| = sqrt(30)
    """
    pos = torch.tensor([
        [[1.0, 3.0, 5.0, 7.0]],   # sample 0
        [[3.0, 5.0, 7.0, 9.0]],   # sample 1
    ])
    neg = torch.tensor([
        [[0.0, 1.0, 2.0, 3.0]],
        [[2.0, 3.0, 4.0, 5.0]],
    ])
    return pos, neg


# ----------------------------------------------------------------------------
# raw — the headline mean-diff
# ----------------------------------------------------------------------------


def test_raw_is_difference_of_means(simple_pos_neg):
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    expected = torch.tensor([[1.0, 2.0, 3.0, 4.0]])
    assert torch.allclose(out["raw"], expected, atol=1e-6)


def test_raw_shape_matches_per_layer(simple_pos_neg):
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    assert out["raw"].shape == (1, 4)


def test_raw_zero_when_pos_equals_neg():
    """If positive and negative samples are identical distributions, raw = 0."""
    same = torch.randn(8, 3, 16)
    out = mean_diff_variants(same, same)
    assert torch.allclose(out["raw"], torch.zeros_like(out["raw"]), atol=1e-6)


def test_raw_dtype_preserved():
    pos = torch.randn(4, 2, 8, dtype=torch.float32)
    neg = torch.randn(4, 2, 8, dtype=torch.float32)
    out = mean_diff_variants(pos, neg)
    assert out["raw"].dtype == torch.float32


# ----------------------------------------------------------------------------
# norm — L2-unit version of raw
# ----------------------------------------------------------------------------


def test_norm_has_unit_length_per_layer(simple_pos_neg):
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    norms = out["norm"].norm(dim=-1)
    assert torch.allclose(norms, torch.ones_like(norms), atol=1e-6)


def test_norm_direction_matches_raw(simple_pos_neg):
    """norm and raw point the same direction (cosine similarity = 1)."""
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    raw_unit = out["raw"] / out["raw"].norm(dim=-1, keepdim=True)
    cos = (raw_unit * out["norm"]).sum(dim=-1)
    assert torch.allclose(cos, torch.ones_like(cos), atol=1e-6)


def test_norm_handles_multiple_layers():
    """Each layer normalised independently."""
    pos = torch.randn(8, 5, 16)  # 5 layers
    neg = torch.randn(8, 5, 16)
    out = mean_diff_variants(pos, neg)
    norms = out["norm"].norm(dim=-1)
    assert norms.shape == (5,)
    assert torch.allclose(norms, torch.ones_like(norms), atol=1e-6)


# ----------------------------------------------------------------------------
# meanc — raw with the batch-centroid component projected away
# ----------------------------------------------------------------------------


def test_meanc_orthogonal_to_centroid(simple_pos_neg):
    """meanc must be orthogonal to the batch centroid by construction."""
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    centroid = 0.5 * (pos.mean(dim=0) + neg.mean(dim=0))
    centroid_unit = centroid / centroid.norm(dim=-1, keepdim=True)
    proj_along_centroid = (out["meanc"] * centroid_unit).sum(dim=-1)
    assert torch.allclose(proj_along_centroid, torch.zeros_like(proj_along_centroid), atol=1e-5)


def test_meanc_shape_matches_raw(simple_pos_neg):
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    assert out["meanc"].shape == out["raw"].shape


# ----------------------------------------------------------------------------
# Variant dict contract
# ----------------------------------------------------------------------------


def test_returns_three_named_variants(simple_pos_neg):
    pos, neg = simple_pos_neg
    out = mean_diff_variants(pos, neg)
    assert set(out.keys()) == {"raw", "norm", "meanc"}


# ----------------------------------------------------------------------------
# Numerical-stability edge cases
# ----------------------------------------------------------------------------


def test_zero_raw_doesnt_blow_up_norm():
    """When raw is near zero, the norm clamp keeps the unit vector finite."""
    same = torch.randn(8, 2, 16)
    out = mean_diff_variants(same, same)
    # norm of raw is ~0, so unit_norm should be finite (not NaN/Inf).
    assert torch.isfinite(out["norm"]).all()
