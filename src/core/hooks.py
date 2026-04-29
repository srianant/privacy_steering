"""Steering hook lifecycle + hooked-generation helper for privacy steering.

Single-hook variant: subtracts `alpha * vec` from the residual stream output
of a chosen transformer block (or the embed layer for layer=0), runs greedy
decoding, then removes the hook in a finally block.

Used by:
  layer_sweep_structural / phones_layer_resweep / layer_sweep_multi_llm
  privacy_steer_hybrid (Phase 8 will compose multiple hooks via this pattern)

Tone steering uses a separate multi-hook variant in eval_tone_steering.py
(`generate_with_hook`) which takes a list of (vec, signed_alpha) tuples.
"""

from __future__ import annotations

import torch


@torch.no_grad()
def steered_generate(
    model,
    tok,
    prompt: str,
    vec: torch.Tensor | None,
    layer: int,
    alpha: float,
    device: str = "mps",
    dtype: torch.dtype = torch.float16,
    max_new: int = 40,
) -> str:
    """Greedy decoding with a hook subtracting `alpha * vec` at block (layer-1).

    layer=0 hooks the pre-first-block embedding (handled separately).
    Returns the decoded string. If vec is None, runs without any hook.
    """
    handle = None
    if vec is not None:
        vec_dev = vec.to(device).to(dtype)

        def hook(_m, _in, out):
            if isinstance(out, tuple):
                return (out[0] - alpha * vec_dev,) + out[1:]
            return out - alpha * vec_dev

        # Steering at layer L means "subtract at the output of block L-1",
        # i.e. before block L receives its input. For L=0 use the embed layer.
        if layer == 0:
            handle = model.model.embed_tokens.register_forward_hook(hook)
        else:
            handle = model.model.layers[layer - 1].register_forward_hook(hook)
    try:
        enc = tok(prompt, return_tensors="pt").to(device)
        out = model.generate(
            **enc,
            max_new_tokens=max_new,
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
        return tok.decode(out[0], skip_special_tokens=True)
    finally:
        if handle is not None:
            handle.remove()
