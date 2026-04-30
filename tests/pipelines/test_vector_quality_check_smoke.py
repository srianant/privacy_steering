"""Smoke tests for the consolidated vector-quality-check pipeline.

Exercises model-free helpers in `pipelines.vector_quality_check`:
- module imports
- M3_PRIMARY / M2_HEADLINE recipe shape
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
                 "compute_recipe_cell", "compute_recipe_ood_drop",
                 "render_full_report", "render_m3_recipe_report",
                 "M3_PRIMARY", "M2_HEADLINE", "VARIANTS_DEFAULT",
                 "PII_TYPES_DEFAULT"):
        assert hasattr(vqc, name), f"vqc missing public symbol {name}"


def test_recipe_shape():
    from pipelines.vector_quality_check import M2_HEADLINE, M3_PRIMARY

    assert set(M2_HEADLINE) == {"names", "addresses", "phones"}
    assert set(M3_PRIMARY) == {"names", "addresses", "phones"}
    for pii_type, recipe in M3_PRIMARY.items():
        for required in ("variant", "method", "layer"):
            assert required in recipe, f"M3 {pii_type} missing {required}"


def test_m3_recipe_layers_match_lock():
    """The locked M3 recipe is names L12 / addresses L03 / phones L14 (1B sweep)."""
    from pipelines.vector_quality_check import M3_PRIMARY
    assert M3_PRIMARY["names"]["layer"] == 12
    assert M3_PRIMARY["addresses"]["layer"] == 3
    assert M3_PRIMARY["phones"]["layer"] == 14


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
# m3-recipe alias-aware loaders (C1 of the multi-LLM batch)
# ---------------------------------------------------------------------------


def test_m2_uniform_layer_75pct_depth():
    from pipelines.vector_quality_check import _m2_uniform_layer
    assert _m2_uniform_layer(16) == 12   # 1B: locked manuscript value
    assert _m2_uniform_layer(32) == 24   # 8B
    assert _m2_uniform_layer(36) == 27   # Qwen3-8B


def test_load_m3_primary_default_matches_locked_constants():
    from pipelines.vector_quality_check import (
        load_m3_primary, M3_PRIMARY_LLAMA_3_2_1B,
    )
    out = load_m3_primary("llama-3-2-1b")
    assert out == M3_PRIMARY_LLAMA_3_2_1B
    assert out["addresses"]["layer"] == 3
    assert out["names"]["layer"] == 12
    assert out["phones"]["layer"] == 14


def test_load_m3_primary_non_default_reads_recipe_toml():
    """Non-default aliases load their dense_caa hooks from
    config/recipes/{alias}.toml. Qwen3-8B has a placeholder addresses hook
    at L05."""
    from pipelines.vector_quality_check import load_m3_primary

    out = load_m3_primary("qwen-3-8b")
    assert "addresses" in out
    assert out["addresses"]["layer"] == 5
    assert out["addresses"]["variant"] == "v0_minimal"
    assert out["addresses"]["method"] == "pronoun"


def test_load_m3_primary_llama_3_1_8b_placeholder():
    """Llama-3.1-8B has a placeholder addresses hook at L05 (matches the
    16%-depth predicted band centre on the 32-layer 8B). recipe_status is
    `untested` until the Phase 2.1 sweep lands a clean peak."""
    from pipelines.vector_quality_check import load_m3_primary

    out = load_m3_primary("llama-3-1-8b")
    assert "addresses" in out
    assert out["addresses"]["layer"] == 5
    assert out["addresses"]["variant"] == "v0_minimal"


def test_load_m3_primary_unknown_alias_raises():
    from pipelines.vector_quality_check import load_m3_primary
    import pytest
    with pytest.raises(FileNotFoundError):
        load_m3_primary("not-a-registered-alias")


def test_load_m2_headline_default_matches_locked():
    from pipelines.vector_quality_check import (
        load_m2_headline, M2_HEADLINE_LLAMA_3_2_1B,
    )
    assert load_m2_headline("llama-3-2-1b", n_layers=16) == M2_HEADLINE_LLAMA_3_2_1B


def test_load_m2_headline_non_default_uses_75pct_layer():
    from pipelines.vector_quality_check import load_m2_headline

    m2_8b = load_m2_headline("llama-3-1-8b", n_layers=32)
    assert all(c["layer"] == 24 for c in m2_8b.values())
    assert m2_8b["names"]["variant"] == "v2_noisy"
    assert m2_8b["addresses"]["variant"] == "v0_minimal"

    m2_qwen = load_m2_headline("qwen-3-8b", n_layers=36)
    assert all(c["layer"] == 27 for c in m2_qwen.values())


def test_hook_recipe_dict_rejects_sae_kind():
    """m3-recipe head-to-head only handles dense_caa hooks; SAE-ablation
    hooks should error rather than silently feeding nonsense to
    compute_recipe_cell."""
    from pipelines.vector_quality_check import _hook_recipe_dict
    import pytest
    with pytest.raises(ValueError, match="dense_caa"):
        _hook_recipe_dict({
            "name": "phones_sae", "kind": "sae_feature_ablation",
            "pii_type": "phones", "layer": 12,
        })
