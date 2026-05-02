"""CPU-runnable smoke tests for sae.qwen3_adapter.

Marked `slow` because each test downloads ~134 MB SAE on first call (cached
afterwards via HF). Run manually with `pytest -m slow tests/sae/`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))


# ---------------------------------------------------------------------------
# Construction + cfg surface
# ---------------------------------------------------------------------------

@pytest.mark.slow
def test_load_l18_trainer0_default():
    """Default load: L18 trainer 0 (k=80, 16k width). Verifies the cfg
    interface that probe.py:149 reads."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)

    assert sae.cfg.d_in == 4096
    assert sae.cfg.d_sae == 16384
    assert sae.cfg.k == 80
    # probe.py reads metadata.model_from_pretrained_kwargs (line 128) — must
    # be a dict (empty is fine; HookedSAETransformer uses defaults)
    assert isinstance(sae.cfg.metadata.model_from_pretrained_kwargs, dict)


@pytest.mark.slow
def test_w_dec_shape_and_slice():
    """feature_ablation.py:51 does `W_dec_features = sae.W_dec[feat_ids]`,
    expecting (k, d_model). Verify both the full shape and a slice."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)

    assert sae.W_dec.shape == (16384, 4096)
    feat_ids = torch.tensor([0, 100, 1000, 16000])
    sliced = sae.W_dec[feat_ids]
    assert sliced.shape == (4, 4096)


@pytest.mark.slow
def test_w_enc_dtype_is_accessible():
    """probe.py:62 does `cache[hook_name][0].to(sae.W_enc.dtype)`. The
    attribute must exist and yield a torch.dtype."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)
    assert sae.W_enc.dtype == torch.float32


# ---------------------------------------------------------------------------
# Encode shape, sparsity, JumpReLU semantics
# ---------------------------------------------------------------------------

@pytest.mark.slow
def test_encode_shape():
    """probe.py:63 / 87 expects `sae.encode(resid)` to map (T, d_model) →
    (T, d_sae)."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                         attention_sink_filter=False)
    x = torch.randn(8, 4096, dtype=torch.float32)
    codes = sae.encode(x)
    assert codes.shape == (8, 16384)


@pytest.mark.slow
def test_encode_jumprelu_threshold():
    """JumpReLU: codes are zero where pre-activation ≤ threshold, equal to
    pre-activation where above. Verifies the gating math against a hand-
    computed reference on a tiny batch."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                         attention_sink_filter=False)
    x = torch.randn(4, 4096, dtype=torch.float32)
    codes = sae.encode(x)

    # Hand-recompute: pre = x @ W_enc.T + b_enc; codes = where(pre > thr, pre, 0)
    pre = x @ sae.W_enc.t() + sae.b_enc
    expected = torch.where(pre > sae.threshold, pre, torch.zeros_like(pre))
    assert torch.allclose(codes, expected)


@pytest.mark.slow
def test_attention_sink_filter_zeroes_high_norm_token():
    """Inject a single high-norm token (100× the others) and verify the
    filter zeroes its codes when enabled, leaves them when disabled."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae_filt = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                               attention_sink_filter=True)
    sae_unfilt = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                                 attention_sink_filter=False)

    # 7 normal tokens + 1 sink token (100× norm)
    torch.manual_seed(0)
    x = torch.randn(8, 4096, dtype=torch.float32)
    x[3] = x[3] * 100.0  # mark token 3 as a sink

    codes_filt = sae_filt.encode(x)
    codes_unfilt = sae_unfilt.encode(x)

    # Token 3 (the sink) should be all-zero with filter on
    assert codes_filt[3].abs().sum() == 0
    # And NON-zero with filter off (the high-norm token has plenty of
    # post-threshold activations)
    assert codes_unfilt[3].abs().sum() > 0
    # Non-sink tokens should be IDENTICAL between filtered and unfiltered
    # (same JumpReLU math, sink-mask doesn't touch them)
    keep_mask = torch.tensor([True, True, True, False, True, True, True, True])
    assert torch.allclose(codes_filt[keep_mask], codes_unfilt[keep_mask])


# ---------------------------------------------------------------------------
# Validation guards
# ---------------------------------------------------------------------------

def test_unsupported_layer_raises():
    """Karvonen released only L9/L18/L27; other layers should fail loud."""
    from sae.qwen3_adapter import load_qwen3_sae

    with pytest.raises(ValueError, match="released at"):
        load_qwen3_sae(layer=12, trainer=0, device="cpu")


def test_unsupported_trainer_raises():
    from sae.qwen3_adapter import load_qwen3_sae

    with pytest.raises(ValueError, match="trainer must be"):
        load_qwen3_sae(layer=18, trainer=4, device="cpu")
