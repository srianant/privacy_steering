"""M1–M2: paired-activation alignment, uniformity, and cross-vector cosine.

Pure-tensor functions extracted from src/diagnostics.py during Phase 4 of the
src/ structure refactor. No model loading, no I/O — just numerics.

M1.alignment    — E[||f(x) - f(y)||^2] on L2-normalised paired activations.
                  Lower = the (sensitive, anonymous) pair is closer in
                  representation space.
M1.uniformity   — log E[exp(-t · ||f(x) - f(y)||^2)] over distinct pairs.
                  More-negative = activations spread more uniformly on the
                  unit sphere (Wang & Isola 2020).
M2.cos_v1_v2    — cosine between two steering vectors. Used to detect
                  whether two corpus-variant vectors point the same direction
                  (1.0 = identical), where 0.99+ means the variants don't
                  rotate the steering direction.
"""

from __future__ import annotations

import torch


def l2_normalize(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    """Unit-normalise along `dim`, guarding against zero-norm rows."""
    return x / x.norm(dim=dim, keepdim=True).clamp(min=1e-8)


def alignment(sens_layer: torch.Tensor, anon_layer: torch.Tensor) -> float:
    """E_{(sens_i, anon_i)}[||f(sens_i) - f(anon_i)||^2], with f = L2-normalise.
    Lower = paired sensitive/anonymous activations live near each other."""
    f_s = l2_normalize(sens_layer)
    f_a = l2_normalize(anon_layer)
    return float(((f_s - f_a).pow(2).sum(-1)).mean())


def uniformity(acts_layer: torch.Tensor, t: float = 2.0) -> float:
    """log E_{x!=y}[exp(-t * ||f(x) - f(y)||^2)]. Lower = more uniform on the sphere."""
    f = l2_normalize(acts_layer)
    sq = torch.cdist(f, f).pow(2)
    mask = ~torch.eye(sq.size(0), dtype=torch.bool, device=sq.device)
    return float(torch.log(torch.exp(-t * sq[mask]).mean()))


def cos_v1_v2(v1: torch.Tensor, v2: torch.Tensor) -> float:
    """Cosine between two steering vectors of shape (hidden_dim,)."""
    return float((v1 @ v2) / (v1.norm().clamp(min=1e-8) * v2.norm().clamp(min=1e-8)))
