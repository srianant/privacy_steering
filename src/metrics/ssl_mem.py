"""M4: SSL-Mem memorisation signal.

Alignment(train_split) − alignment(holdout_split). Positive value = the
extracted vector fits training pairs tighter than holdout pairs, i.e., the
mean-diff direction has memorised pair-specific surface form rather than
abstracting the PII concept.

Depends on M1.alignment.
"""

from __future__ import annotations

import torch

from .au_alignment import alignment


def ssl_mem(
    sens_layer: torch.Tensor,
    anon_layer: torch.Tensor,
    ratio: float = 0.8,
    seed: int = 0,
) -> float:
    """Alignment(train) - alignment(holdout). Positive = memorisation signal."""
    n = sens_layer.size(0)
    g = torch.Generator().manual_seed(seed)
    idx = torch.randperm(n, generator=g)
    n_tr = int(n * ratio)
    tr, ho = idx[:n_tr], idx[n_tr:]
    a_tr = alignment(sens_layer[tr], anon_layer[tr])
    a_ho = alignment(sens_layer[ho], anon_layer[ho])
    return a_tr - a_ho
