"""Tests for the steering-profile → compiled-hooks path in `pipelines.hybrid_steer`.

Exercises HybridSteerer's _compile_hooks + accessors (dense_vector,
replace_dense_vector, sae_state) without loading a model. We construct an
instance via __new__ to bypass __init__'s model load, then plug in the
attributes the methods read.
"""

from __future__ import annotations

import logging
import types
from pathlib import Path

import pytest
import torch


@pytest.fixture
def fake_steerer(tmp_path, monkeypatch):
    """Build a HybridSteerer whose _compile_hooks() runs against a synthetic
    on-disk vector for the dense_caa hook + a stubbed sae_state for the SAE
    hook. No transformer model loaded."""
    from pipelines import hybrid_steer

    # 1) Stub out resolve_model + load_profile to point at a known profile shape.
    # Note: we use the real 'llama-3-2-1b' alias name so that vec_bucket_suffix
    # (which goes through config_io.resolve, not the patched resolve_model)
    # returns the expected empty suffix. The HF model id is fake but never
    # actually loaded thanks to the _load_backbone monkeypatch below.
    fake_spec = {
        "alias": "llama-3-2-1b",
        "hf_id": "fake/Fake-1B",
        "device": "cpu",
        "dtype": "float32",
        "is_default": True,
        "n_layers": 16,
    }
    monkeypatch.setattr(hybrid_steer, "resolve_model", lambda alias=None: fake_spec)

    fake_profile = {
        "meta": {"alias": "llama-3-2-1b", "hf_id": "fake/Fake-1B", "notes": ""},
        "hooks": [
            {
                "name": "l03_addresses_dense", "kind": "dense_caa",
                "pii_type": "addresses", "layer": 3,
                "variant": "v0_minimal", "method": "pronoun", "norm": "norm",
                "profile_status": "deployed",
            },
            {
                "name": "l12_phones_sae", "kind": "sae_feature_ablation",
                "pii_type": "phones", "layer": 12,
                "sae_release": "stub", "sae_id": "stub",
                "probe_path": "stub/probe.pt", "top_k": 4,
                "profile_status": "deployed",
            },
            {
                "name": "l12_names_dense", "kind": "dense_caa",
                "pii_type": "names", "layer": 12,
                "variant": "v1_multipronoun", "method": "multi_pronoun",
                "norm": "norm", "profile_status": "deployed",
            },
        ],
    }
    monkeypatch.setattr(hybrid_steer, "load_profile", lambda alias: fake_profile)

    # 2) Stub VEC_DIR + write the dense vectors the profile references.
    monkeypatch.setattr(hybrid_steer, "VEC_DIR", tmp_path / "vectors")

    addr_dir = tmp_path / "vectors" / "addresses" / "pii_varying__pronoun__v0_minimal"
    addr_dir.mkdir(parents=True)
    torch.save(torch.randn(2048), addr_dir / "layer_03_norm.pt")

    names_dir = tmp_path / "vectors" / "names" / "pii_varying__multi_pronoun__v1_multipronoun"
    names_dir.mkdir(parents=True)
    torch.save(torch.randn(2048), names_dir / "layer_12_norm.pt")

    # 3) Stub _load_sae_state so the SAE hook compiles without sae_lens.
    fake_sae = types.SimpleNamespace(
        W_enc=torch.eye(2048, 8),
        W_dec=torch.randn(8, 2048),
        encode=lambda x: x @ torch.eye(2048, 8),
    )
    monkeypatch.setattr(hybrid_steer.HybridSteerer, "_load_sae_state",
                        lambda self, hk: {
                            "sae": fake_sae,
                            "feat_ids": torch.tensor([0, 1, 2, 3], dtype=torch.long),
                            "W_dec_features": fake_sae.W_dec[[0, 1, 2, 3]],
                        })
    # _load_backbone is the model-loading step we want to skip entirely.
    monkeypatch.setattr(hybrid_steer.HybridSteerer, "_load_backbone",
                        lambda self: None)
    # The Presidio AnalyzerEngine load is also deferred to runtime; stub it.
    monkeypatch.setattr(hybrid_steer, "AnalyzerEngine",
                        lambda *a, **kw: types.SimpleNamespace(analyze=lambda **kw: []))

    cfg = hybrid_steer.HybridSteerConfig(alias="llama-3-2-1b", alpha=2.0,
                                         max_new_tokens=40,
                                         log_level=logging.WARNING)
    s = hybrid_steer.HybridSteerer(cfg)
    return s


def test_compile_hooks_groups_by_layer(fake_steerer):
    """Two hooks at L12 (phones SAE + names dense) get fused into one
    compiled_hooks entry."""
    layers = sorted(fake_steerer.compiled_hooks)
    assert layers == [3, 12]

    l12 = fake_steerer.compiled_hooks[12]
    assert "sae_feature_ablation" in l12["kind"]
    assert "dense_caa" in l12["kind"]


def test_compile_hooks_dense_terms_track_pii_type(fake_steerer):
    """Each dense_caa term is stored as (alpha, vec, pii_type)."""
    l3 = fake_steerer._compile_entries[3]
    assert len(l3["dense_terms"]) == 1
    alpha, vec, pii = l3["dense_terms"][0]
    assert pii == "addresses"
    assert alpha == 2.0
    assert vec.shape == (2048,)

    l12 = fake_steerer._compile_entries[12]
    assert len(l12["dense_terms"]) == 1
    _, _, pii12 = l12["dense_terms"][0]
    assert pii12 == "names"


def test_dense_vector_accessor(fake_steerer):
    addr_v = fake_steerer.dense_vector("addresses")
    assert addr_v.shape == (2048,)
    names_v = fake_steerer.dense_vector("names")
    assert names_v.shape == (2048,)


def test_dense_vector_unknown_pii_raises(fake_steerer):
    with pytest.raises(KeyError):
        fake_steerer.dense_vector("phones")  # no dense hook for phones in profile


def test_replace_dense_vector_swap_round_trip(fake_steerer):
    original = fake_steerer.dense_vector("addresses").clone()
    new = torch.zeros_like(original)
    fake_steerer.replace_dense_vector("addresses", new)
    assert torch.allclose(fake_steerer.dense_vector("addresses"), new)
    # Restore
    fake_steerer.replace_dense_vector("addresses", original)
    assert torch.allclose(fake_steerer.dense_vector("addresses"), original)


def test_replace_dense_vector_unknown_pii_raises(fake_steerer):
    with pytest.raises(KeyError):
        fake_steerer.replace_dense_vector("addresses_typo", torch.zeros(2048))


def test_sae_state_accessor(fake_steerer):
    state = fake_steerer.sae_state(layer=12)
    assert "sae" in state
    assert "feat_ids" in state
    assert "W_dec_features" in state
    assert state["feat_ids"].tolist() == [0, 1, 2, 3]


def test_sae_state_missing_layer_raises(fake_steerer):
    """Layer 3 has only a dense_caa hook — no SAE state there."""
    with pytest.raises(KeyError):
        fake_steerer.sae_state(layer=3)
    with pytest.raises(KeyError):
        fake_steerer.sae_state(layer=99)


def test_compiled_hook_callable_runs_on_synthetic_residual(fake_steerer):
    """The closure produced by _build_layer_hook should accept a residual
    tensor and return a tensor of the same shape with the dense terms +
    SAE contribution subtracted."""
    l12_hook = fake_steerer.compiled_hooks[12]["build"]

    # Mimic what HuggingFace passes: a (B, T, H) residual tensor as `outputs`.
    fake_steerer._hook_counts = {}
    residual = torch.randn(1, 5, 2048)
    out = l12_hook(_module=None, _inputs=None, outputs=residual)
    assert out.shape == residual.shape
    # The hook subtracts something — output should differ from input.
    assert not torch.allclose(out, residual)


def test_compiled_hook_handles_tuple_output(fake_steerer):
    """HF transformer blocks return tuples; the hook should preserve the rest
    of the tuple and only modify outputs[0]."""
    l12_hook = fake_steerer.compiled_hooks[12]["build"]

    fake_steerer._hook_counts = {}
    residual = torch.randn(1, 5, 2048)
    sentinel = torch.tensor([42.0])  # untouched cached values
    outputs = (residual, sentinel, "irrelevant_metadata")
    out = l12_hook(_module=None, _inputs=None, outputs=outputs)
    assert isinstance(out, tuple)
    assert len(out) == 3
    assert torch.allclose(out[1], sentinel)
    assert out[2] == "irrelevant_metadata"
    assert out[0].shape == residual.shape


def test_dense_only_hook_skips_sae_path(fake_steerer):
    """L3 hook is dense-only — exercises the `else` branch in _build_layer_hook."""
    l3_hook = fake_steerer.compiled_hooks[3]["build"]
    fake_steerer._hook_counts = {}
    residual = torch.randn(1, 5, 2048)
    out = l3_hook(_module=None, _inputs=None, outputs=residual)
    assert out.shape == residual.shape
    assert not torch.allclose(out, residual)
