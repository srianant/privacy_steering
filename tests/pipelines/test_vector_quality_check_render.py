"""Tests for `pipelines.vector_quality_check` render + helpers using synthetic
inputs. Avoids loading the model — exercises only string-formatting + path
arithmetic + per-layer-series collation.
"""

from __future__ import annotations

from pathlib import Path

import pytest


def test_act_cache_path_default_alias_no_suffix():
    from pipelines.vector_quality_check import _act_cache_path

    p = _act_cache_path("addresses", "sensitive", "pii_varying", "v1_rich",
                       alias="llama-3-2-1b")
    assert "__llama-3-2-1b" not in str(p)
    assert p.name == "priv__addresses__in_domain__pii_varying__sensitive__v1_rich__mean.pt"


def test_act_cache_path_non_default_alias_has_suffix():
    from pipelines.vector_quality_check import _act_cache_path

    p = _act_cache_path("phones", "pronoun", "pii_varying", "v0_minimal",
                       alias="qwen-3-8b")
    assert "__qwen-3-8b" in str(p)


def test_vec_path_round_trip():
    from pipelines.vector_quality_check import _vec_path

    p = _vec_path("names", "multi_pronoun", "v1_multipronoun", layer=12,
                  alias="llama-3-2-1b", norm="norm")
    # Default alias preserves legacy layout (no suffix on bucket dir)
    assert "pii_varying__multi_pronoun__v1_multipronoun" in str(p)
    assert p.name == "layer_12_norm.pt"


def _synthetic_results_by_variant(variants):
    """Build a results_by_variant dict matching what compute_full_one_variant
    produces, but with hand-rolled per-cell numbers (no model needed)."""
    out = {}
    for v in variants:
        out[v] = {
            "variant": v,
            "per_type": {
                "names": {
                    "L04": {"alignment": 0.5, "uniformity": -1.2,
                            "ssl_mem": 0.01, "mmd_vs_gold": 0.1},
                    "L08": {"alignment": 0.4, "uniformity": -1.0,
                            "ssl_mem": 0.02, "mmd_vs_gold": 0.08},
                    "L10": {"alignment": 0.3, "uniformity": -1.1,
                            "ssl_mem": 0.03, "mmd_vs_gold": 0.06},
                    "L12": {"alignment": 0.2, "uniformity": -1.3,
                            "ssl_mem": 0.04, "mmd_vs_gold": 0.05},
                    "L14": {"alignment": 0.25, "uniformity": -1.2,
                            "ssl_mem": 0.05, "mmd_vs_gold": 0.07},
                    "spearman_bm25_cos": 0.42,
                    "top_tokens": {
                        "L08": [("name", 0.5), ("Dr", 0.3)],
                        "L12": [("Smith", 0.6), ("Jones", 0.4)],
                    },
                },
            },
        }
    return out


def test_collect_layer_series_handles_missing_pii():
    from pipelines.vector_quality_check import _collect_layer_series, LAYERS_OF_INTEREST

    results = _synthetic_results_by_variant(["v1_rich"])
    # Add a missing PII to force the NaN-fill path
    results["v1_rich"]["per_type"]["addresses"] = {"missing": True}

    series = _collect_layer_series(results, "alignment",
                                   variants=("v1_rich",),
                                   pii_types=("names", "addresses"))
    assert "names" in series and "addresses" in series
    assert len(series["names"]["v1_rich"]) == len(LAYERS_OF_INTEREST)
    # Missing PII → NaN row
    addr_series = series["addresses"]["v1_rich"]
    assert all(v != v for v in addr_series)  # NaN != NaN


def test_render_full_report_writes_md(tmp_path):
    """End-to-end render_full_report on synthetic data — should produce a
    well-formed markdown file with the expected section headers."""
    from pipelines.vector_quality_check import render_full_report

    results = _synthetic_results_by_variant(["v1_rich", "v2_noisy"])
    cos_matrix = {
        "names": {"v1_v2": {f"pronoun__L{l:02d}": 0.85 for l in (4, 8, 10, 12, 14)}},
    }
    md_path = tmp_path / "test_report.md"
    render_full_report(results, cos_matrix, alias="llama-3-2-1b",
                       variants=("v1_rich", "v2_noisy"),
                       pii_types=("names",),
                       md_path=md_path)
    text = md_path.read_text()
    assert "# Vector Quality Check — Full" in text
    assert "## Summary (headline layer L12)" in text
    # 2-variant run should include the COS cosine table
    assert "## COS — Pronoun-method cosine across variant pairs" in text
    assert "v1_v2" in text


def test_render_full_report_skips_m2_for_single_variant(tmp_path):
    """One variant → no pairwise cosine section, no figure ref to m2_*.png."""
    from pipelines.vector_quality_check import render_full_report

    results = _synthetic_results_by_variant(["v1_rich"])
    cos_matrix = {"names": {}}
    md_path = tmp_path / "single.md"
    render_full_report(results, cos_matrix, alias="llama-3-2-1b",
                       variants=("v1_rich",),
                       pii_types=("names",),
                       md_path=md_path)
    text = md_path.read_text()
    assert "## COS — Pronoun-method cosine across variant pairs" not in text


def test_render_full_report_canonical_triple_emits_verdict(tmp_path):
    from pipelines.vector_quality_check import render_full_report, VARIANTS_DEFAULT

    results = _synthetic_results_by_variant(list(VARIANTS_DEFAULT))
    cos_matrix = {
        "names": {
            "v0_v1": {"pronoun__L12": 0.9},
            "v0_v2": {"pronoun__L12": 0.85},
            "v1_v2": {"pronoun__L12": 0.99},
        }
    }
    md_path = tmp_path / "triple.md"
    render_full_report(results, cos_matrix, alias="llama-3-2-1b",
                       variants=VARIANTS_DEFAULT,
                       pii_types=("names",),
                       md_path=md_path)
    text = md_path.read_text()
    assert "## Verdict (auto-generated)" in text


def test_render_per_pii_config_report_basic_shape(tmp_path):
    from pipelines.vector_quality_check import render_per_pii_config_report

    pii_types = ("addresses", "names")
    m2 = {
        "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": 12,
                      "alignment": 0.6, "uniformity": -1.0, "ssl_mem": 0.02,
                      "spearman_bm25_cos": 0.5, "mmd_vs_gold": 0.10},
        "names":     {"variant": "v2_noisy", "method": "pronoun", "layer": 12,
                      "alignment": 0.5, "uniformity": -1.1, "ssl_mem": 0.03,
                      "spearman_bm25_cos": 0.4, "mmd_vs_gold": 0.09},
    }
    m3 = {
        "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": 3,
                      "alignment": 0.4, "uniformity": -1.1, "ssl_mem": 0.01,
                      "spearman_bm25_cos": 0.45, "mmd_vs_gold": 0.08},
        "names":     {"variant": "v1_multipronoun", "method": "multi_pronoun",
                      "layer": 12, "alignment": 0.45, "uniformity": -1.2,
                      "ssl_mem": 0.025, "spearman_bm25_cos": 0.38,
                      "mmd_vs_gold": 0.07},
    }
    m2_ood = {"addresses": {"drop_rate": 0.10, "vanilla_total": 50, "steered_total": 45},
              "names":     {"drop_rate": 0.30, "vanilla_total": 40, "steered_total": 28}}
    m3_ood = {"addresses": {"drop_rate": 0.85, "vanilla_total": 50, "steered_total": 7},
              "names":     {"drop_rate": 0.70, "vanilla_total": 40, "steered_total": 12}}
    m6 = {
        "addresses": {"m2": [("Street", 0.3), ("City", 0.2)],
                      "m3": [("address", 0.5), ("home", 0.4)]},
        "names":     {"m2": [("Smith", 0.4), ("Jones", 0.3)],
                      "m3": [("name", 0.6), ("Mr", 0.4)]},
    }

    md = tmp_path / "m3_report.md"
    render_per_pii_config_report(m2, m3, m2_ood, m3_ood, m6,
                            alias="llama-3-2-1b", pii_types=pii_types, md_path=md)
    text = md.read_text()
    assert "Per-PII-type config" in text
    # Δ drop column present and includes a big-win line
    assert "addresses (+0.75)" in text or "+0.75" in text
    # M6 section
    assert "## 3. Top-20 logit-lens tokens" in text


def test_compute_cos_matrix_skips_missing_vectors(tmp_path, monkeypatch):
    """When the vector file isn't present we get None for that cell — already
    covered by the smoke tests but pushed here too for redundancy of the
    pair-label generation path."""
    from pipelines import vector_quality_check as vqc

    monkeypatch.setattr(vqc, "VEC_DIR", tmp_path / "no-vectors")
    out = vqc.compute_cos_matrix(
        variants=("v0_minimal", "v1_rich"),
        pii_types=("addresses", "names"),
        alias="llama-3-2-1b",
    )
    assert "addresses" in out and "names" in out
    assert set(out["addresses"]) == {"v0_v1"}
    for cells in out["addresses"].values():
        assert all(v is None for v in cells.values())
