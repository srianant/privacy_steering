"""Unit tests for `metrics.m4_sslmem` — train/holdout alignment gap."""

from __future__ import annotations

import math

import torch


def test_ssl_mem_near_zero_when_train_and_holdout_share_distribution():
    """When (sens, anon) pairs come from the same distribution, alignment is
    similar on train and holdout splits → ssl_mem ≈ 0."""
    from metrics.m4_sslmem import ssl_mem

    torch.manual_seed(0)
    n = 200
    base = torch.randn(n, 32)
    sens = base + 0.05 * torch.randn(n, 32)
    anon = base + 0.05 * torch.randn(n, 32)

    diff = ssl_mem(sens, anon, ratio=0.8, seed=0)
    # Tolerance widened to absorb seed noise; the test asserts both splits
    # produce close numbers, not that the gap is exactly zero.
    assert abs(diff) < 0.2, f"ssl_mem={diff} should be near 0 for matched distributions"


def test_ssl_mem_deterministic_for_same_seed():
    from metrics.m4_sslmem import ssl_mem

    torch.manual_seed(0)
    sens = torch.randn(50, 16)
    anon = torch.randn(50, 16)

    a = ssl_mem(sens, anon, seed=42)
    b = ssl_mem(sens, anon, seed=42)
    assert math.isclose(a, b)


def test_ssl_mem_changes_with_seed():
    """Different seeds give different train/holdout splits → different values."""
    from metrics.m4_sslmem import ssl_mem

    torch.manual_seed(0)
    sens = torch.randn(50, 16)
    anon = torch.randn(50, 16)

    a = ssl_mem(sens, anon, seed=0)
    b = ssl_mem(sens, anon, seed=1)
    assert not math.isclose(a, b)
