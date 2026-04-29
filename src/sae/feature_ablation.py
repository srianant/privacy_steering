"""SAE feature-level ablation — surgical residual subtraction.

Given a loaded SAE, a list of feature IDs, and a residual stream activation,
remove only the contribution of the targeted features without re-encoding /
re-decoding the entire activation. Leaves all other SAE features and the
SAE's reconstruction error untouched.

Math:
    sae_feats   = sae.encode(x)                        # (..., d_sae)
    contrib     = sae_feats[..., feat_ids] @ W_dec[feat_ids]
                                                       # (..., d_model)
    x_clean     = x - contrib

This is preferred over `x = x - alpha * sae.decode(sae.encode(x))[feat_only]`
because it does not amplify the SAE's reconstruction error (the SAE is lossy;
re-encoding then decoding everything would shift unrelated features).

Used by:
- `pipelines.hybrid_steer` for the L12 phones-SAE-ablation hook in the
  deployed 1B recipe.
"""

from __future__ import annotations

import torch


def ablate_features(
    x: torch.Tensor,
    sae,
    feat_ids: torch.Tensor,
    W_dec_features: torch.Tensor | None = None,
) -> torch.Tensor:
    """Subtract the SAE-decoded contribution of `feat_ids` from `x`.

    Parameters
    ----------
    x : (..., d_model) tensor (typically the residual stream at one layer)
    sae : a loaded sae_lens.SAE instance with .encode() and .W_dec
    feat_ids : (k,) integer tensor of SAE feature indices to ablate
    W_dec_features : optional (k, d_model) cached slice of sae.W_dec[feat_ids].
        Pass this in hot loops (e.g., a forward hook) to avoid re-slicing the
        decoder weight on every call.

    Returns
    -------
    A tensor with the same shape and device as `x` with the targeted features'
    contribution removed.
    """
    if W_dec_features is None:
        W_dec_features = sae.W_dec[feat_ids]

    # Cast x into the SAE's compute dtype, do the math, cast back at the call
    # site if needed. We keep the cast-back logic out of this helper so the
    # caller controls the final dtype (different hosts use different dtypes
    # in the residual stream vs. SAE).
    sae_feats = sae.encode(x)
    # Shapes: sae_feats (..., d_sae); slice (..., k); W_dec_features (k, d_model)
    contrib = sae_feats[..., feat_ids] @ W_dec_features
    return x - contrib


def load_top_features(probe_path, top_k: int, device: str = "mps") -> torch.Tensor:
    """Load `top_k` feature IDs from a Phase-3 SAE probe artifact.

    The probe artifact is a torch.save'd dict with key `top_feature_ids`
    (list[int] sorted by descending feature contribution to the PII concept).
    `pipelines.hybrid_steer` calls this once at startup, then passes the
    returned tensor + cached W_dec slice into `ablate_features` on every
    forward hook.
    """
    from pathlib import Path

    p = Path(probe_path)
    if not p.exists():
        raise FileNotFoundError(
            f"Missing SAE probe artifact: {p}. Run sae_probe.py first."
        )
    probe = torch.load(p, weights_only=True)
    ids = probe["top_feature_ids"][:top_k]
    return torch.tensor(ids, device=device, dtype=torch.long)
