"""M3: MMD² (RBF kernel) between two activation distributions.

Used to compare our Claude-generated sensitive-side activations against an
AI4Privacy gold reference set per layer. Lower = our synthetic activations
sit close to real-world PII-bearing activations; higher = synthetic drifts.
Median heuristic for the kernel bandwidth.
"""

from __future__ import annotations

import math

import torch


def mmd_rbf(X: torch.Tensor, Y: torch.Tensor, sigma: float | None = None) -> float:
    """MMD^2 between two sample sets with RBF kernel. Median heuristic for sigma."""
    X = X.float()
    Y = Y.float()
    Z = torch.cat([X, Y], dim=0)
    pd = torch.cdist(Z, Z).pow(2)
    if sigma is None:
        sigma = math.sqrt(pd[pd > 0].median().clamp(min=1e-8).item() / 2) or 1.0
    k = torch.exp(-pd / (2 * sigma * sigma))
    n, m = X.size(0), Y.size(0)
    k_xx = k[:n, :n]
    k_yy = k[n:, n:]
    k_xy = k[:n, n:]
    return float(k_xx.mean() + k_yy.mean() - 2 * k_xy.mean())
