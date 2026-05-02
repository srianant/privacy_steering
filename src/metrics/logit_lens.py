"""M6: Logit-lens projection of a mid-layer steering vector onto vocab tokens.

Reads the model's lm_head matrix and projects v through the model's final
RMSNorm before the unembedding. Returns the top-k tokens that the vector
"means" in vocabulary space.

W_U is trained for normalised-post-final-block inputs, so direct W_U @ v on
a raw mid-layer residual produces noise. The RMSNorm pass bridges the gap.

This is the M6 metric from the project's 6-metric diagnostic suite — it
catches confounds that M1–M5 miss. For the names corpus, M6 surfaced the
gendered-pronoun confound (top tokens her/herself/his/she/himself) that
motivated the v1_multipronoun rework.
"""

from __future__ import annotations

import torch


@torch.no_grad()
def top_k_unembed(model, tok, vec: torch.Tensor, k: int = 20, device: str | None = None) -> list[tuple[str, float]]:
    """Logit-lens projection of a mid-layer vector onto vocab tokens.

    Applies the model's final RMSNorm before the unembedding matmul — direct
    W_U @ v on an un-normalised mid-layer residual produces noise, because W_U
    is trained for normalised-post-final-block inputs.

    `device` defaults to `model.device` (resolves to whatever the model was
    loaded on — `cuda` on Linux/H100 pods, `mps` on Apple Silicon, `cpu` for
    forced-CPU runs). Pass an explicit string to override."""
    if device is None:
        device = str(next(model.parameters()).device)
    v = vec.to(device).to(torch.float16).unsqueeze(0)  # (1, hidden)
    v_normed = model.model.norm(v).squeeze(0).to(torch.float32)
    W_U = model.lm_head.weight.detach().to("cpu").float()
    logits = W_U @ v_normed.cpu()
    top_vals, top_ids = logits.topk(k)
    return [(tok.decode([int(i)]).strip() or f"<{int(i)}>", float(v)) for v, i in zip(top_vals, top_ids)]
