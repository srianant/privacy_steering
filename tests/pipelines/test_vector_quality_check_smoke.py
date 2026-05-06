"""Smoke tests for the consolidated vector-quality-check pipeline.

Exercises model-free helpers in `pipelines.vector_quality_check`:
- module imports
- PER_PII_CONFIG / UNIFORM_CONFIG cell shape
- _short_v / _full_run_tag tag generation
- AI4PRIVACY_LABEL_MAP completeness
- compute_cos_matrix pair-label structure (no I/O — empty FileNotFound branch)
- _fmt formatting

Marked `not slow` — should complete in < 1s.
"""

from __future__ import annotations


def test_module_imports():
    from pipelines import vector_quality_check as vqc

    # Public surface that the rest of the tests poke at.
    for name in ("compute_full_one_variant", "compute_cos_matrix",
                 "compute_pii_cell", "compute_pii_cell_ood_drop",
                 "render_full_report", "render_per_pii_config_report",
                 "PER_PII_CONFIG", "UNIFORM_CONFIG", "VARIANTS_DEFAULT",
                 "PII_TYPES_DEFAULT"):
        assert hasattr(vqc, name), f"vqc missing public symbol {name}"


def test_per_pii_cell_shape():
    from pipelines.vector_quality_check import UNIFORM_CONFIG, PER_PII_CONFIG

    assert set(UNIFORM_CONFIG) == {"names", "addresses", "phones"}
    assert set(PER_PII_CONFIG) == {"names", "addresses", "phones"}
    for pii_type, cell in PER_PII_CONFIG.items():
        for required in ("variant", "method", "layer"):
            assert required in cell, f"per-PII {pii_type} missing {required}"


def test_per_pii_config_layers_match_lock():
    """The locked per-PII-type config is names L12 / addresses L03 / phones L14 (1B sweep)."""
    from pipelines.vector_quality_check import PER_PII_CONFIG
    assert PER_PII_CONFIG["names"]["layer"] == 12
    assert PER_PII_CONFIG["addresses"]["layer"] == 3
    assert PER_PII_CONFIG["phones"]["layer"] == 14


def test_short_v_canonical():
    from pipelines.vector_quality_check import _short_v
    assert _short_v("v0_minimal") == "v0"
    assert _short_v("v1_rich") == "v1"
    assert _short_v("v2_noisy") == "v2"
    assert _short_v("v1_multipronoun") == "v1mp"
    assert _short_v("unrecognised") == "unrecognised"  # passthrough


def test_full_run_tag_canonical_is_empty():
    from pipelines.vector_quality_check import _full_run_tag, VARIANTS_DEFAULT
    assert _full_run_tag(VARIANTS_DEFAULT) == ""
    assert _full_run_tag(("v0_minimal", "v1_rich", "v2_noisy")) == ""


def test_full_run_tag_subsets():
    from pipelines.vector_quality_check import _full_run_tag
    assert _full_run_tag(("v1_rich",)) == "__v1"
    assert _full_run_tag(("v1_rich", "v2_noisy")) == "__v1-v2"
    assert _full_run_tag(("v0_minimal", "v1_multipronoun")) == "__v0-v1mp"


def test_ai4privacy_label_map_covers_pii_types():
    from pipelines.vector_quality_check import AI4PRIVACY_LABEL_MAP, PII_TYPES_DEFAULT
    for pii in PII_TYPES_DEFAULT:
        assert pii in AI4PRIVACY_LABEL_MAP, f"AI4Privacy mapping missing {pii}"
        assert AI4PRIVACY_LABEL_MAP[pii], f"AI4Privacy {pii} label set is empty"


def test_fmt_handles_none_and_floats():
    from pipelines.vector_quality_check import _fmt
    assert _fmt(None) == "N/A"
    assert _fmt(0.123456) == "+0.1235"
    assert _fmt(-1.5) == "-1.5000"
    # Big magnitude → scientific
    assert "e" in _fmt(1.2e8) or "E" in _fmt(1.2e8)
    assert _fmt("hello") == "hello"


def test_compute_cos_matrix_pair_labels_with_missing_vectors(tmp_path, monkeypatch):
    """When vectors aren't on disk, every cell is None — but the pair-label
    structure (v0_v1, v0_v2, v1_v2 for triple) must still be correct."""
    from pipelines import vector_quality_check as vqc

    # Point the module at a path that has no vectors.
    monkeypatch.setattr(vqc, "VEC_DIR", tmp_path / "vectors_missing")

    out = vqc.compute_cos_matrix(
        variants=("v0_minimal", "v1_rich", "v2_noisy"),
        pii_types=("names",),
        alias="llama-3-2-1b",
    )
    assert "names" in out
    assert set(out["names"].keys()) == {"v0_v1", "v0_v2", "v1_v2"}
    # Every cell None because the vector files don't exist
    for pair_label, cells in out["names"].items():
        for v in cells.values():
            assert v is None


def test_compute_cos_matrix_pair_labels_two_variants(tmp_path, monkeypatch):
    """Two-variant pair list = exactly one pair."""
    from pipelines import vector_quality_check as vqc

    monkeypatch.setattr(vqc, "VEC_DIR", tmp_path / "vectors_missing")

    out = vqc.compute_cos_matrix(
        variants=("v1_rich", "v2_noisy"),
        pii_types=("addresses",),
        alias="llama-3-2-1b",
    )
    assert set(out["addresses"].keys()) == {"v1_v2"}


# ---------------------------------------------------------------------------
# per-pii-config alias-aware loaders (C1 of the multi-LLM batch)
# ---------------------------------------------------------------------------


def test_uniform_config_layer_75pct_depth():
    from pipelines.vector_quality_check import _uniform_config_layer
    assert _uniform_config_layer(16) == 12   # 1B: locked manuscript value
    assert _uniform_config_layer(32) == 24   # 8B
    assert _uniform_config_layer(36) == 27   # Qwen3-8B


def test_load_per_pii_config_default_matches_locked_constants():
    from pipelines.vector_quality_check import (
        load_per_pii_config, PER_PII_CONFIG_LLAMA_3_2_1B,
    )
    out = load_per_pii_config("llama-3-2-1b")
    assert out == PER_PII_CONFIG_LLAMA_3_2_1B
    assert out["addresses"]["layer"] == 3
    assert out["names"]["layer"] == 12
    assert out["phones"]["layer"] == 14


def test_load_per_pii_config_non_default_reads_profile_toml():
    """Non-default aliases load their dense_caa hooks from
    config/profiles/{alias}.toml. Qwen3-8B steering profile upgraded
    2026-05-03 after the names α=4 layer-rediscovery sweep:
      addresses L06 deployed at α=4
      names     L09 deployed at α=4 (was L15 candidate at α=2)
      phones    L03 candidate (no clean cell at any tested α)
    Per-hook `alpha` field flows through into the per-pii-config dict."""
    from pipelines.vector_quality_check import load_per_pii_config

    out = load_per_pii_config("qwen-3-8b")
    assert {"addresses", "names", "phones"} <= set(out.keys())
    assert out["addresses"]["layer"] == 6
    assert out["addresses"]["variant"] == "v0_minimal"
    assert out["addresses"]["method"] == "pronoun"
    assert out["addresses"]["alpha"] == 4.0
    assert out["names"]["layer"] == 9
    assert out["names"]["alpha"] == 4.0
    assert out["phones"]["layer"] == 3
    # phones omits `alpha` — vqc falls back to the global ALPHA in compute_pii_cell
    assert "alpha" not in out["phones"]


def test_load_per_pii_config_llama_3_1_8b_placeholder():
    """Llama-3.1-8B has a placeholder addresses hook at L05 (matches the
    16%-depth predicted band centre on the 32-layer 8B). profile_status is
    `untested` until the Phase 2.1 sweep lands a clean peak."""
    from pipelines.vector_quality_check import load_per_pii_config

    out = load_per_pii_config("llama-3-1-8b")
    assert "addresses" in out
    assert out["addresses"]["layer"] == 5
    assert out["addresses"]["variant"] == "v0_minimal"


def test_load_per_pii_config_unknown_alias_raises():
    from pipelines.vector_quality_check import load_per_pii_config
    import pytest
    with pytest.raises(FileNotFoundError):
        load_per_pii_config("not-a-registered-alias")


def test_load_uniform_config_default_matches_locked():
    from pipelines.vector_quality_check import (
        load_uniform_config, UNIFORM_CONFIG_LLAMA_3_2_1B,
    )
    assert load_uniform_config("llama-3-2-1b", n_layers=16) == UNIFORM_CONFIG_LLAMA_3_2_1B


def test_load_uniform_config_non_default_uses_75pct_layer():
    from pipelines.vector_quality_check import load_uniform_config

    m2_8b = load_uniform_config("llama-3-1-8b", n_layers=32)
    assert all(c["layer"] == 24 for c in m2_8b.values())
    assert m2_8b["names"]["variant"] == "v2_noisy"
    assert m2_8b["addresses"]["variant"] == "v0_minimal"

    m2_qwen = load_uniform_config("qwen-3-8b", n_layers=36)
    assert all(c["layer"] == 27 for c in m2_qwen.values())


def test_hook_pii_cell_dict_rejects_sae_kind():
    """per-pii-config head-to-head only handles dense_caa hooks; SAE-ablation
    hooks should error rather than silently feeding nonsense to
    compute_pii_cell."""
    from pipelines.vector_quality_check import _hook_pii_cell_dict
    import pytest
    with pytest.raises(ValueError, match="dense_caa"):
        _hook_pii_cell_dict({
            "name": "phones_sae", "kind": "sae_feature_ablation",
            "pii_type": "phones", "layer": 12,
        })
