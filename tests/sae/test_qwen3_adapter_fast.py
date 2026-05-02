"""Fast (mocked-download) tests for sae.qwen3_adapter.

Mirrors the assertions in test_qwen3_adapter.py (which downloads the
real ~134 MB karvonen SAE and is marked `slow`), but uses a synthetic
state_dict + config built in tmp_path so CI can run without HF access.

Tests `monkeypatch` `huggingface_hub.hf_hub_download` to return paths
inside tmp_path, so QwenSAE.__init__ reads from local fake artifacts.
The synthetic SAE is much smaller (d_sae=64, d_in=32) for speed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))


# ---------------------------------------------------------------------------
# Fixtures — build a synthetic SAE artifact set in tmp_path, monkeypatch
# `hf_hub_download` so QwenSAE finds them.
# ---------------------------------------------------------------------------

_SMALL_D_IN = 32
_SMALL_D_SAE = 64
_SMALL_K = 8


def _write_synthetic_sae(tmp_path: Path, layer: int, trainer: int) -> dict[str, Path]:
    """Build a synthetic karvonen-format SAE at tmp_path and return the paths
    so the monkeypatch can resolve the HF download to local files."""
    cfg = {
        "trainer": {
            "trainer_class": "BatchTopKTrainer",
            "dict_class": "BatchTopKSAE",
            "activation_dim": _SMALL_D_IN,
            "dict_size": _SMALL_D_SAE,
            "k": _SMALL_K,
            "layer": layer,
        }
    }
    state = {
        "encoder.weight": torch.randn(_SMALL_D_SAE, _SMALL_D_IN),
        "encoder.bias": torch.zeros(_SMALL_D_SAE),
        "decoder.weight": torch.randn(_SMALL_D_IN, _SMALL_D_SAE),
        "b_dec": torch.zeros(_SMALL_D_IN),
        # JumpReLU threshold — small positive so most acts pass; tests that
        # care about JumpReLU behaviour will check pre>thr branching.
        "threshold": torch.tensor(0.0),
        "k": torch.tensor(_SMALL_K),
    }

    cell_dir = tmp_path / f"cell_L{layer}_T{trainer}"
    cell_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = cell_dir / "config.json"
    ae_path = cell_dir / "ae.pt"
    cfg_path.write_text(json.dumps(cfg))
    torch.save(state, ae_path)
    return {"config.json": cfg_path, "ae.pt": ae_path}


@pytest.fixture
def fake_sae(tmp_path, monkeypatch):
    """Patch `hf_hub_download` to return synthetic artifacts under tmp_path.

    The patch maps any (repo_id, filename) call to one of the two files
    written by `_write_synthetic_sae`. Layer/trainer extracted from the
    filename so the L9/L18/L27 × trainer 0..3 grid still works in tests."""
    paths_by_cell: dict[tuple[int, int], dict[str, Path]] = {}

    def _fake_download(repo_id, filename, **kwargs):
        # filename: "saes_Qwen_Qwen3-8B_batch_top_k/resid_post_layer_{L}/trainer_{T}/{kind}"
        parts = filename.split("/")
        layer = int(parts[1].rsplit("_", 1)[-1])
        trainer = int(parts[2].rsplit("_", 1)[-1])
        kind = parts[3]
        if (layer, trainer) not in paths_by_cell:
            paths_by_cell[(layer, trainer)] = _write_synthetic_sae(tmp_path, layer, trainer)
        return str(paths_by_cell[(layer, trainer)][kind])

    monkeypatch.setattr("sae.qwen3_adapter.hf_hub_download", _fake_download)


# ---------------------------------------------------------------------------
# Tests — same coverage as the slow file but on synthetic data.
# ---------------------------------------------------------------------------

def test_load_returns_correct_cfg(fake_sae):
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)
    assert sae.cfg.d_in == _SMALL_D_IN
    assert sae.cfg.d_sae == _SMALL_D_SAE
    assert sae.cfg.k == _SMALL_K
    # probe.py:128 reads metadata.model_from_pretrained_kwargs and passes it
    # into HookedSAETransformer — must be a dict
    assert isinstance(sae.cfg.metadata.model_from_pretrained_kwargs, dict)


def test_w_dec_shape(fake_sae):
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)
    # feature_ablation.py:51 does sae.W_dec[feat_ids] expecting (k, d_model)
    assert sae.W_dec.shape == (_SMALL_D_SAE, _SMALL_D_IN)
    feat_ids = torch.tensor([0, 5, 30])
    sliced = sae.W_dec[feat_ids]
    assert sliced.shape == (3, _SMALL_D_IN)


def test_w_enc_dtype_accessible(fake_sae):
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32)
    # probe.py:62 does cache[hook_name][0].to(sae.W_enc.dtype)
    assert sae.W_enc.dtype == torch.float32


def test_encode_shape(fake_sae):
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                         attention_sink_filter=False)
    x = torch.randn(4, _SMALL_D_IN, dtype=torch.float32)
    codes = sae.encode(x)
    assert codes.shape == (4, _SMALL_D_SAE)


def test_encode_jumprelu_math(fake_sae):
    """encode == where(pre > threshold, pre, 0) — exact, no filter."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                         attention_sink_filter=False)
    x = torch.randn(4, _SMALL_D_IN, dtype=torch.float32)
    codes = sae.encode(x)
    pre = x @ sae.W_enc.t() + sae.b_enc
    expected = torch.where(pre > sae.threshold, pre, torch.zeros_like(pre))
    assert torch.allclose(codes, expected)


def test_attention_sink_filter_zeroes_high_norm(fake_sae):
    """Token with norm 100× others gets zeroed codes when filter is on; left
    intact when filter is off; non-sink tokens identical between the two."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae_filt = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                               attention_sink_filter=True)
    sae_unfilt = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                                 attention_sink_filter=False)

    torch.manual_seed(0)
    x = torch.randn(8, _SMALL_D_IN, dtype=torch.float32)
    x[3] *= 100.0  # mark token 3 as the attention sink

    codes_filt = sae_filt.encode(x)
    codes_unfilt = sae_unfilt.encode(x)

    assert codes_filt[3].abs().sum() == 0
    assert codes_unfilt[3].abs().sum() > 0
    keep = torch.tensor([True, True, True, False, True, True, True, True])
    assert torch.allclose(codes_filt[keep], codes_unfilt[keep])


def test_decode_round_trip(fake_sae):
    """decode(encode(x)) — sanity that the decoder API works.
    Not a reconstruction-quality test (the SAE is random); just shape + no-throw."""
    from sae.qwen3_adapter import load_qwen3_sae

    sae = load_qwen3_sae(layer=18, trainer=0, device="cpu", dtype=torch.float32,
                         attention_sink_filter=False)
    x = torch.randn(4, _SMALL_D_IN, dtype=torch.float32)
    codes = sae.encode(x)
    recon = sae.decode(codes)
    assert recon.shape == x.shape


def test_supported_layers_grid(fake_sae):
    """All three released layers L9 / L18 / L27 load successfully."""
    from sae.qwen3_adapter import load_qwen3_sae, SUPPORTED_LAYERS

    for layer in SUPPORTED_LAYERS:
        sae = load_qwen3_sae(layer=layer, trainer=0, device="cpu", dtype=torch.float32)
        assert sae.layer == layer


def test_supported_trainers_grid(fake_sae):
    """All four trainer variants load successfully at one layer."""
    from sae.qwen3_adapter import load_qwen3_sae, SUPPORTED_TRAINERS

    for trainer in SUPPORTED_TRAINERS:
        sae = load_qwen3_sae(layer=18, trainer=trainer, device="cpu", dtype=torch.float32)
        assert sae.trainer == trainer
