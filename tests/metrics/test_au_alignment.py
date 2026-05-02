"""Unit tests for `metrics.au_alignment`. Pure tensor math — fast."""

from __future__ import annotations

import math

import torch


def test_l2_normalize_unit_norm():
    from metrics.au_alignment import l2_normalize

    x = torch.tensor([[3.0, 4.0], [1.0, 0.0]])
    n = l2_normalize(x)
    norms = n.norm(dim=-1)
    assert torch.allclose(norms, torch.ones(2), atol=1e-6)


def test_l2_normalize_handles_zero_vector():
    """clamp(min=1e-8) prevents NaN; a zero row stays close to zero."""
    from metrics.au_alignment import l2_normalize

    x = torch.tensor([[0.0, 0.0], [3.0, 4.0]])
    n = l2_normalize(x)
    assert torch.isfinite(n).all()
    # Non-zero row should be unit norm
    assert math.isclose(float(n[1].norm()), 1.0, abs_tol=1e-6)


def test_alignment_zero_when_inputs_match():
    from metrics.au_alignment import alignment

    x = torch.randn(8, 16)
    a = alignment(x, x)
    assert math.isclose(a, 0.0, abs_tol=1e-6)


def test_alignment_positive_when_inputs_differ():
    from metrics.au_alignment import alignment

    x = torch.randn(8, 16)
    y = torch.randn(8, 16)
    a = alignment(x, y)
    assert a > 0.0


def test_alignment_max_when_antiparallel():
    """Antiparallel L2-normalised vectors give max ‖f_s − f_a‖² = 4 per pair."""
    from metrics.au_alignment import alignment

    x = torch.tensor([[1.0, 0.0]] * 4)
    y = torch.tensor([[-1.0, 0.0]] * 4)
    a = alignment(x, y)
    assert math.isclose(a, 4.0, abs_tol=1e-6)


def test_uniformity_is_more_negative_for_uniform_distribution():
    """Activations spread on the unit sphere → log E[exp(−t·d²)] more negative."""
    from metrics.au_alignment import uniformity

    torch.manual_seed(0)
    n_samples = 64

    # Uniformly-distributed (after normalize) random Gaussian
    spread = torch.randn(n_samples, 32)
    # Cluster — all samples nearly identical after normalise
    cluster_dir = torch.randn(32)
    clustered = cluster_dir.unsqueeze(0).repeat(n_samples, 1) + 0.01 * torch.randn(n_samples, 32)

    u_spread = uniformity(spread)
    u_cluster = uniformity(clustered)
    assert u_spread < u_cluster, f"Expected spread < cluster, got {u_spread} vs {u_cluster}"


def test_cos_v1_v2_one_when_identical():
    from metrics.au_alignment import cos_v1_v2

    v = torch.randn(64)
    assert math.isclose(cos_v1_v2(v, v), 1.0, abs_tol=1e-6)


def test_cos_v1_v2_zero_when_orthogonal():
    from metrics.au_alignment import cos_v1_v2

    v1 = torch.tensor([1.0, 0.0, 0.0])
    v2 = torch.tensor([0.0, 1.0, 0.0])
    assert math.isclose(cos_v1_v2(v1, v2), 0.0, abs_tol=1e-6)


def test_cos_v1_v2_negative_when_antiparallel():
    from metrics.au_alignment import cos_v1_v2

    v1 = torch.tensor([1.0, 0.0])
    v2 = torch.tensor([-1.0, 0.0])
    assert math.isclose(cos_v1_v2(v1, v2), -1.0, abs_tol=1e-6)
