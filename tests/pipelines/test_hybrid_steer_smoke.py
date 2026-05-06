"""Smoke tests for the consolidated hybrid-steer pipeline + steering-profile TOMLs.

Exercises model-free helpers in `pipelines.hybrid_steer` and `sae.feature_ablation`:
- steering-profile TOML loading (1B + Qwen)
- _vec_path alias-aware path resolution
- SAE feature ablation math (no SAE class needed; uses a stub)
- HybridSteerConfig / SteerResult dataclass shape

Reproduction smoke (loads model + SAE + Presidio) is a separate slow-marked
test in `test_hybrid_steer_reproduction.py`.

Marked `not slow` — should complete in < 1s.
"""

from __future__ import annotations

import torch


def test_profile_loader_1b():
    from pipelines.hybrid_steer import load_profile

    r = load_profile("llama-3-2-1b")
    assert r["meta"]["alias"] == "llama-3-2-1b"
    assert r["meta"]["hf_id"] == "meta-llama/Llama-3.2-1B"
    assert len(r["hooks"]) == 3

    by_name = {h["name"]: h for h in r["hooks"]}
    assert "l03_addresses_dense" in by_name
    assert "l12_phones_sae_ablation" in by_name
    assert "l12_names_dense" in by_name

    addr = by_name["l03_addresses_dense"]
    assert addr["kind"] == "dense_caa"
    assert addr["layer"] == 3
    assert addr["pii_type"] == "addresses"
    assert addr["profile_status"] == "deployed"


def test_profile_loader_qwen_deployed_at_alpha4():
    from pipelines.hybrid_steer import load_profile

    r = load_profile("qwen-3-8b")
    assert r["meta"]["alias"] == "qwen-3-8b"
    # Qwen3-8B steering profile upgraded 2026-05-03 after the names α=4 layer
    # rediscovery sweep. Two DEPLOYED hooks at α=4 (addresses L06,
    # names L09) + one CANDIDATE (phones L03 — fails cleanness at
    # any tested α).
    assert len(r["hooks"]) == 3
    by_pii = {h["pii_type"]: h for h in r["hooks"]}
    assert by_pii["addresses"]["profile_status"] == "deployed"
    assert by_pii["addresses"]["alpha"] == 4.0
    assert by_pii["names"]["profile_status"] == "deployed"
    assert by_pii["names"]["alpha"] == 4.0
    assert by_pii["names"]["layer"] == 9
    assert by_pii["phones"]["profile_status"] == "candidate"
    # phones intentionally has no `alpha` field (uses global default α=2.0)
    assert "alpha" not in by_pii["phones"]


def test_profile_loader_unknown_alias_raises():
    from pipelines.hybrid_steer import load_profile
    import pytest
    with pytest.raises(FileNotFoundError):
        load_profile("gpt-9-trillion-preview")


def test_parse_profile_returns_typed_dataclass():
    from pipelines.hybrid_steer import parse_profile
    from _types import SteeringProfile, ProfileHook

    r = parse_profile("llama-3-2-1b")
    assert isinstance(r, SteeringProfile)
    assert r.alias == "llama-3-2-1b"
    assert r.hf_id == "meta-llama/Llama-3.2-1B"
    assert isinstance(r.hooks, tuple)
    assert len(r.hooks) == 3
    for hk in r.hooks:
        assert isinstance(hk, ProfileHook)
        assert hk.kind in {"dense_caa", "sae_feature_ablation"}


def test_parse_profile_hook_extras_carry_kind_specific_fields():
    """SAE hooks should expose sae_release/probe_path/top_k via extras;
    dense_caa hooks expose variant/method/norm."""
    from pipelines.hybrid_steer import parse_profile

    r = parse_profile("llama-3-2-1b")
    by_kind = {hk.kind: hk for hk in r.hooks}
    sae_hook = by_kind["sae_feature_ablation"]
    assert "sae_release" in sae_hook.extras
    assert "probe_path" in sae_hook.extras
    assert "top_k" in sae_hook.extras

    dense_hook = next(hk for hk in r.hooks if hk.kind == "dense_caa")
    assert "variant" in dense_hook.extras
    assert "method" in dense_hook.extras


def test_parse_profile_qwen_deployed_at_alpha4():
    from pipelines.hybrid_steer import parse_profile
    r = parse_profile("qwen-3-8b")
    assert r.alias == "qwen-3-8b"
    assert r.hf_id == "Qwen/Qwen3-8B-Base"
    # Upgraded 2026-05-03: addresses L06 + names L09 deployed at α=4;
    # phones L03 stays candidate. Per-hook α is the new schema field.
    assert len(r.hooks) == 3
    by_pii = {h.pii_type: h for h in r.hooks}
    assert by_pii["addresses"].layer == 6
    assert by_pii["addresses"].profile_status == "deployed"
    assert by_pii["addresses"].alpha == 4.0
    assert by_pii["names"].layer == 9
    assert by_pii["names"].profile_status == "deployed"
    assert by_pii["names"].alpha == 4.0
    assert by_pii["phones"].layer == 3
    assert by_pii["phones"].profile_status == "candidate"
    # phones omits `alpha` field intentionally — typed ProfileHook.alpha is
    # None when absent so callers fall back to the global α=2.0.
    assert by_pii["phones"].alpha is None


def test_vec_path_default_alias_no_suffix():
    """Default alias (1B) keeps the legacy path layout — no `__alias` suffix."""
    from pipelines.hybrid_steer import _vec_path

    p = _vec_path("addresses", "pronoun", "v0_minimal", 3, "llama-3-2-1b")
    assert "pii_varying__pronoun__v0_minimal" in str(p)
    assert "__llama-3-2-1b" not in str(p)
    assert p.name == "layer_03_norm.pt"


def test_vec_path_non_default_alias_has_suffix():
    """Non-default aliases append `__alias` to the bucket dir."""
    from pipelines.hybrid_steer import _vec_path

    p = _vec_path("addresses", "pronoun", "v0_minimal", 5, "qwen-3-8b")
    assert "pii_varying__pronoun__v0_minimal__qwen-3-8b" in str(p)
    assert p.name == "layer_05_norm.pt"


def test_hybrid_steer_config_defaults():
    from pipelines.hybrid_steer import HybridSteerConfig
    cfg = HybridSteerConfig()
    assert cfg.alpha == 2.0
    assert cfg.max_new_tokens == 80
    assert cfg.mode == "continuation"


def test_steer_result_to_dict_round_trip():
    from pipelines.hybrid_steer import SteerResult

    r = SteerResult(
        text="hello world",
        mode="continuation",
        latency_ms_total=123.456,
        latency_ms_per_new_token=2.345,
        n_new_tokens=53,
        hook_invocations={"l03": 53},
        pii_counts_steered={"names": 0, "addresses": 0, "phones": 0},
        meta={"alpha": 2.0, "alias": "llama-3-2-1b"},
    )
    d = r.to_dict()
    # Latency rounded to 2 / 3 decimals
    assert d["latency_ms_total"] == 123.46
    assert d["latency_ms_per_new_token"] == 2.345
    assert d["n_new_tokens"] == 53
    assert d["hook_invocations"]["l03"] == 53


# --------------------------------------------------------------------------
# SAE feature_ablation math (no SAE class needed; use a stub)
# --------------------------------------------------------------------------


class _StubSAE:
    """Minimal SAE-like object: encode(x) returns x @ W_enc; W_dec is a tensor."""

    def __init__(self, d_model: int, d_sae: int):
        self.W_enc = torch.eye(d_model, d_sae) if d_model >= d_sae else torch.zeros(d_model, d_sae)
        # Build a simple W_dec where row i has value (i+1) so feature ablation
        # produces a deterministic, easy-to-check delta.
        self.W_dec = torch.arange(d_sae * d_model, dtype=torch.float32).reshape(d_sae, d_model)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        return x @ self.W_enc


def test_ablate_features_subtracts_target_contribution():
    from sae.feature_ablation import ablate_features

    sae = _StubSAE(d_model=4, d_sae=4)
    x = torch.tensor([[1.0, 2.0, 3.0, 4.0]])  # (1, 4)
    feat_ids = torch.tensor([0, 2], dtype=torch.long)
    y = ablate_features(x, sae, feat_ids)

    # Manual recompute
    sae_feats = x @ sae.W_enc
    contrib = sae_feats[..., feat_ids] @ sae.W_dec[feat_ids]
    expected = x - contrib
    assert torch.allclose(y, expected)


def test_ablate_features_uses_cached_w_dec_slice():
    """Caching W_dec_features must produce identical results to recomputing it."""
    from sae.feature_ablation import ablate_features

    sae = _StubSAE(d_model=8, d_sae=6)
    x = torch.randn(2, 5, 8)  # (B, T, d_model)
    feat_ids = torch.tensor([1, 3, 5], dtype=torch.long)

    y_recompute = ablate_features(x, sae, feat_ids)
    cached = sae.W_dec[feat_ids]
    y_cached = ablate_features(x, sae, feat_ids, W_dec_features=cached)

    assert torch.allclose(y_recompute, y_cached)


def test_load_top_features_respects_top_k(tmp_path):
    from sae.feature_ablation import load_top_features

    probe = {"top_feature_ids": [42, 17, 9, 8, 1, 2, 3]}
    p = tmp_path / "probe.pt"
    torch.save(probe, p)

    out = load_top_features(p, top_k=3, device="cpu")
    assert out.tolist() == [42, 17, 9]
    assert out.dtype == torch.long


def test_load_top_features_missing_file_raises(tmp_path):
    from sae.feature_ablation import load_top_features
    import pytest
    with pytest.raises(FileNotFoundError):
        load_top_features(tmp_path / "does_not_exist.pt", top_k=5, device="cpu")


def test_profile_hook_alpha_field_optional_default_none():
    """Per-hook `alpha` field added 2026-05-03 to support models requiring
    a non-default α (Qwen3 needs α=4). Field is optional — 1B + 8B steering
    profiles omit it and the dataclass default is None, signalling 'use
    global α'."""
    from pipelines.hybrid_steer import parse_profile

    # 1B profile omits alpha → all hooks have alpha=None
    r_1b = parse_profile("llama-3-2-1b")
    for hook in r_1b.hooks:
        assert hook.alpha is None, f"1B hook {hook.name} should not pin α"

    # 8B profile omits alpha → all hooks have alpha=None
    r_8b = parse_profile("llama-3-1-8b")
    for hook in r_8b.hooks:
        assert hook.alpha is None, f"8B hook {hook.name} should not pin α"

    # Qwen3 profile pins α=4 on the deployed hooks; phones omits α
    r_qwen = parse_profile("qwen-3-8b")
    by_pii = {h.pii_type: h for h in r_qwen.hooks}
    assert by_pii["addresses"].alpha == 4.0
    assert by_pii["names"].alpha == 4.0
    assert by_pii["phones"].alpha is None
