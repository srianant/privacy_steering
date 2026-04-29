"""Unit tests for `metrics.m3_mmd` — RBF MMD² between two activation samples."""

from __future__ import annotations

import math

import torch


def test_mmd_zero_for_identical_distributions():
    from metrics.m3_mmd import mmd_rbf

    torch.manual_seed(0)
    X = torch.randn(32, 16)
    # MMD² between a sample and itself: should be zero (or floating-point noise)
    m = mmd_rbf(X, X)
    assert abs(m) < 1e-5


def test_mmd_positive_for_separated_distributions():
    from metrics.m3_mmd import mmd_rbf

    torch.manual_seed(0)
    X = torch.randn(32, 8)
    Y = torch.randn(32, 8) + 5.0   # shift far away
    m = mmd_rbf(X, Y)
    assert m > 0.0


def test_mmd_smaller_for_closer_distributions():
    """Two samples drawn from the same Gaussian have smaller MMD than two from
    very different shifts."""
    from metrics.m3_mmd import mmd_rbf

    torch.manual_seed(0)
    X = torch.randn(32, 8)
    Y_close = torch.randn(32, 8) + 0.1
    Y_far = torch.randn(32, 8) + 5.0

    m_close = mmd_rbf(X, Y_close)
    m_far = mmd_rbf(X, Y_far)
    assert m_close < m_far


def test_mmd_explicit_sigma_is_finite():
    from metrics.m3_mmd import mmd_rbf

    torch.manual_seed(0)
    X = torch.randn(16, 8)
    Y = torch.randn(16, 8)
    m = mmd_rbf(X, Y, sigma=1.0)
    assert math.isfinite(m)
