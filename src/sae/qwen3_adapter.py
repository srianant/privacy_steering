"""sae_lens-compatible adapter for the karvonen Qwen3-8B BatchTopK SAEs.

Wraps `adamkarvonen/qwen3-8b-saes` (BatchTopK SAEs at L9 / L18 / L27 of
Qwen/Qwen3-8B) behind the minimal sae_lens.SAE interface that
`src/sae/probe.py` and `src/sae/feature_ablation.py` consume.

Loading strategy
----------------

Each release artifact is a plain torch state_dict at
`saes_Qwen_Qwen3-8B_batch_top_k/resid_post_layer_{L}/trainer_{T}/ae.pt`
with six tensors:

  encoder.weight: (d_sae, d_model)
  encoder.bias:   (d_sae,)
  decoder.weight: (d_model, d_sae)        # = W_dec.T in sae_lens convention
  b_dec:          (d_model,)
  threshold:      scalar                  # JumpReLU activation threshold
  k:              scalar                  # BatchTopK k (training only)

We deliberately avoid depending on either the PyPI `dictionary-learning`
package or the saprmarks/dictionary_learning git library — the
state_dict is small enough to load and use directly with plain torch.

Inference uses the **JumpReLU** form (per the karvonen README):

    pre   = x @ encoder.weight.T + encoder.bias
    codes = where(pre > threshold, pre, 0)

This avoids the batch-dependent activations that BatchTopK has at
training time and gives deterministic per-token sparse codes.

Attention-sink filtering
------------------------

Qwen models exhibit "attention sinks" at non-BOS positions where token
norm is 100-1000× the median (about 0.1% of tokens). The karvonen
training filtered these (saprmarks/dictionary_learning#52); inference
must apply the same filter or reconstruction error spikes 10×.

Per-encode call:
  1. Compute per-token L2 norm.
  2. Find the median norm across the encode batch.
  3. Tokens whose norm > 10× median get zeroed codes (passthrough during
     subsequent decode = no contribution to feature deltas).

Layer / trainer choice
----------------------

Released layers: L9 (25%), L18 (50%), L27 (75%) of the 36-layer Qwen3-8B.
4 trainer variants per layer, differing in (k, dict_size):

  trainer_0:  k=80,  d_sae=16384   ← default; closest to chanind 1B's 16k
  trainer_1:  k=160, d_sae=16384
  trainer_2:  k=80,  d_sae=65536
  trainer_3:  k=160, d_sae=65536

Use `--trainer N` (0..3) on the probe CLI to swap.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import torch
from huggingface_hub import hf_hub_download

REPO_ID = "adamkarvonen/qwen3-8b-saes"
SUPPORTED_LAYERS = (9, 18, 27)
SUPPORTED_TRAINERS = (0, 1, 2, 3)

# Karvonen training filter constant — tokens with norm > NORM_THRESHOLD ×
# batch-median get masked. Source: saprmarks/dictionary_learning
# pytorch_buffer.py:220 (`remove_high_norm = 10`).
NORM_THRESHOLD = 10.0


@dataclass
class _Metadata:
    """Mirror of sae_lens.SAE.cfg.metadata for the bits probe.py reads.

    `model_from_pretrained_kwargs` is the only field probe.py actually
    consults (line 128 — passed into HookedSAETransformer). Empty dict is
    safe; HookedSAETransformer will use its defaults for Qwen3.
    """
    model_from_pretrained_kwargs: dict = field(default_factory=dict)


@dataclass
class _Cfg:
    """Mirror of sae_lens.SAE.cfg for the bits probe.py reads.

    Probe.py:149 prints `k`, `d_sae`, `d_in`. Feature_ablation.py reads
    nothing from cfg directly. Keep this minimal and explicit.
    """
    k: int
    d_sae: int
    d_in: int
    metadata: _Metadata = field(default_factory=_Metadata)


class QwenSAE(torch.nn.Module):
    """JumpReLU SAE wrapping a karvonen BatchTopK checkpoint at inference.

    sae_lens-compatible surface:
      .encode(x)  -> (..., d_sae)
      .W_enc      -> (d_sae, d_in) — used only for `.W_enc.dtype` in probe.py
      .W_dec      -> (d_sae, d_model) — sliced by feature_ablation.py
      .cfg.{k, d_sae, d_in, metadata.model_from_pretrained_kwargs}
    """

    def __init__(
        self,
        layer: int,
        trainer: int = 0,
        device: str = "cpu",
        dtype: torch.dtype = torch.float32,
        attention_sink_filter: bool = True,
    ) -> None:
        super().__init__()
        if layer not in SUPPORTED_LAYERS:
            raise ValueError(
                f"Qwen3-8B SAEs released at L{SUPPORTED_LAYERS}, got L{layer}. "
                f"Use one of {SUPPORTED_LAYERS}."
            )
        if trainer not in SUPPORTED_TRAINERS:
            raise ValueError(f"trainer must be in {SUPPORTED_TRAINERS}, got {trainer}")

        self.layer = layer
        self.trainer = trainer
        self.attention_sink_filter = attention_sink_filter

        cfg_path = hf_hub_download(
            REPO_ID,
            f"saes_Qwen_Qwen3-8B_batch_top_k/resid_post_layer_{layer}/trainer_{trainer}/config.json",
        )
        ae_path = hf_hub_download(
            REPO_ID,
            f"saes_Qwen_Qwen3-8B_batch_top_k/resid_post_layer_{layer}/trainer_{trainer}/ae.pt",
        )
        karvonen_cfg = json.loads(Path(cfg_path).read_text())
        state = torch.load(ae_path, map_location="cpu", weights_only=False)

        # The karvonen state_dict stores encoder.weight as (d_sae, d_in) and
        # decoder.weight as (d_in, d_sae). sae_lens convention is W_enc:
        # (d_sae, d_in) and W_dec: (d_sae, d_model). We expose both.
        d_sae = karvonen_cfg["trainer"]["dict_size"]
        d_in = karvonen_cfg["trainer"]["activation_dim"]
        k = int(karvonen_cfg["trainer"]["k"])

        # Register as buffers so .to(device) moves them and .dtype works.
        self.register_buffer("W_enc", state["encoder.weight"].to(dtype))     # (d_sae, d_in)
        self.register_buffer("b_enc", state["encoder.bias"].to(dtype))       # (d_sae,)
        self.register_buffer("W_dec", state["decoder.weight"].T.contiguous().to(dtype))  # (d_sae, d_model)
        self.register_buffer("b_dec", state["b_dec"].to(dtype))              # (d_model,)
        self.register_buffer("threshold", state["threshold"].to(dtype).reshape(()))  # scalar

        self.cfg = _Cfg(
            k=k,
            d_sae=d_sae,
            d_in=d_in,
            metadata=_Metadata(model_from_pretrained_kwargs={}),
        )

        if device != "cpu":
            self.to(device)

    # ------------------------------------------------------------------
    # sae_lens-compatible forward
    # ------------------------------------------------------------------

    def _attention_sink_mask(self, x: torch.Tensor) -> torch.Tensor:
        """Return a bool mask of shape `x.shape[:-1]`. True = keep, False =
        attention-sink token (zero its codes). Uses 10× batch-median per
        karvonen training (saprmarks/dictionary_learning#52)."""
        norms = x.norm(dim=-1)
        median = norms.median()
        return norms <= NORM_THRESHOLD * median

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """JumpReLU encode + attention-sink filter.

        Parameters
        ----------
        x : (..., d_in) residual-stream activations.

        Returns
        -------
        codes : (..., d_sae) sparse codes. Tokens identified as attention
                sinks have an all-zero row in the output.
        """
        # x @ W_enc.T : (..., d_sae)  — equivalent to encoder.weight @ x for each token
        pre = torch.matmul(x, self.W_enc.t()) + self.b_enc
        codes = torch.where(pre > self.threshold, pre, torch.zeros_like(pre))

        if self.attention_sink_filter:
            keep = self._attention_sink_mask(x)  # (...,)
            codes = codes * keep.unsqueeze(-1).to(codes.dtype)

        return codes

    def decode(self, codes: torch.Tensor) -> torch.Tensor:
        """Reconstruct from sparse codes. Provided for symmetry; not on the
        critical path of probe.py / feature_ablation.py."""
        return torch.matmul(codes, self.W_dec) + self.b_dec


# ---------------------------------------------------------------------------
# Public entry point used by probe.py / feature_ablation.py dispatch
# ---------------------------------------------------------------------------

def load_qwen3_sae(
    layer: int,
    trainer: int = 0,
    device: str = "cuda",
    dtype: torch.dtype = torch.float16,
    attention_sink_filter: bool = True,
) -> QwenSAE:
    """Load a karvonen Qwen3-8B SAE at the given layer + trainer index.

    Parameters
    ----------
    layer : 9 | 18 | 27
    trainer : 0..3 (0 = k=80 / 16k width, default; matches chanind 1B profile)
    device : "cuda" / "cpu" / "mps"
    dtype : torch.float16 (matches Qwen3-8B fp16) or torch.float32 for CPU dev
    attention_sink_filter : True (recommended; matches karvonen training)
    """
    return QwenSAE(
        layer=layer,
        trainer=trainer,
        device=device,
        dtype=dtype,
        attention_sink_filter=attention_sink_filter,
    )
