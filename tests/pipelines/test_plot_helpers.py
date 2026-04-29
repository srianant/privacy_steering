"""Plot-helper tests for layer_sweep + vector_quality_check using synthetic
data. Uses matplotlib's Agg backend (set via env in conftest) — no display
required."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

from pathlib import Path

import pytest

from _types import Cleanness, Outcome, PerLayerAggregate


def _per_layer_agg(n_layers: int, peak_layer: int, peak_drop: float):
    out = {}
    for l in range(n_layers + 1):
        if l == peak_layer:
            out[l] = PerLayerAggregate(mean_drop=peak_drop, std_drop=0.02,
                                       per_seed={0: peak_drop, 1: peak_drop, 2: peak_drop})
        else:
            out[l] = PerLayerAggregate(mean_drop=0.05, std_drop=0.01,
                                       per_seed={0: 0.05, 1: 0.05, 2: 0.05})
    return out


def _outcome(pii_type, n_layers, peak_layer, peak_drop, in_band, clean):
    return Outcome(
        pii_type=pii_type, n_layers=n_layers,
        depth_band_pct_nominal="0–25%" if in_band else "60–85%",
        depth_band_layers=(0, 4) if in_band else (10, 14),
        multi_seed_peak=peak_layer,
        peak_relative_depth=peak_layer / n_layers,
        peak_mean_drop=peak_drop, peak_std_drop=0.02,
        peak_agree_count=3 if clean else 1,
        cleanness=Cleanness(drop_pass=clean, agree_pass=clean, std_pass=clean),
        in_band=in_band,
        outcome_tag=("in-band-clean" if (in_band and clean)
                     else "in-band-unclean" if in_band
                     else "out-of-band-clean" if clean
                     else "out-of-band-unclean"),
    )


def test_layer_sweep_plot_two_pii(tmp_path, monkeypatch):
    """plot_sweep with the canonical addresses + names selection."""
    from pipelines import layer_sweep

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    n_layers = 16
    outcomes = {
        "addresses": _outcome("addresses", n_layers, 3, 0.85, True, True),
        "names": _outcome("names", n_layers, 12, 0.80, True, True),
    }
    agg_by_pii = {
        "addresses": _per_layer_agg(n_layers, 3, 0.85),
        "names": _per_layer_agg(n_layers, 12, 0.80),
    }
    out = layer_sweep.plot_sweep("llama-3-2-1b", n_layers, agg_by_pii, outcomes)
    assert out.is_file()
    assert out.name == "drop_by_layer__llama-3-2-1b.png"


def test_layer_sweep_plot_phones_only(tmp_path, monkeypatch):
    """Subset run gets a __phones suffix."""
    from pipelines import layer_sweep

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    n_layers = 16
    outcomes = {"phones": _outcome("phones", n_layers, 14, 0.80, False, True)}
    agg_by_pii = {"phones": _per_layer_agg(n_layers, 14, 0.80)}
    out = layer_sweep.plot_sweep("llama-3-2-1b", n_layers, agg_by_pii, outcomes)
    assert out.is_file()
    assert out.name == "drop_by_layer__llama-3-2-1b__phones.png"


def _vqc_results(variants):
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


def test_vqc_plot_full_canonical_triple(tmp_path, monkeypatch):
    from pipelines import vector_quality_check

    monkeypatch.setattr(vector_quality_check, "FIGS_DIR", tmp_path / "figs")
    results = _vqc_results(list(vector_quality_check.VARIANTS_DEFAULT))
    cos_matrix = {
        "names": {
            "v0_v1": {f"pronoun__L{l:02d}": 0.9 for l in (4, 8, 10, 12, 14)},
            "v0_v2": {f"pronoun__L{l:02d}": 0.85 for l in (4, 8, 10, 12, 14)},
            "v1_v2": {f"pronoun__L{l:02d}": 0.99 for l in (4, 8, 10, 12, 14)},
        }
    }
    written = vector_quality_check.plot_full(
        results, cos_matrix, alias="llama-3-2-1b",
        variants=vector_quality_check.VARIANTS_DEFAULT,
        pii_types=("names",),
    )
    assert len(written) >= 4   # 4 per-layer plots + summary + (optional) M2 + M5
    for p in written:
        assert p.is_file()


def test_vqc_plot_full_single_variant(tmp_path, monkeypatch):
    """Single-variant run: M2 cosine heatmap is skipped (no pairs)."""
    from pipelines import vector_quality_check

    monkeypatch.setattr(vector_quality_check, "FIGS_DIR", tmp_path / "figs")
    results = _vqc_results(["v1_rich"])
    cos_matrix = {"names": {}}
    written = vector_quality_check.plot_full(
        results, cos_matrix, alias="llama-3-2-1b",
        variants=("v1_rich",), pii_types=("names",),
    )
    # M2 cosine heatmap should NOT be present.
    names = {p.name for p in written}
    assert "m2_cos_pairwise.png" not in names


def test_vqc_plot_m3_recipe(tmp_path, monkeypatch):
    from pipelines import vector_quality_check

    monkeypatch.setattr(vector_quality_check, "FIGS_DIR", tmp_path / "figs")
    pii_types = ("addresses", "names")
    m2 = {pt: {"alignment": 0.5, "uniformity": -1.0, "mmd_vs_gold": 0.1,
               "ssl_mem": 0.02, "spearman_bm25_cos": 0.4} for pt in pii_types}
    m3 = {pt: {"alignment": 0.4, "uniformity": -1.1, "mmd_vs_gold": 0.08,
               "ssl_mem": 0.01, "spearman_bm25_cos": 0.35} for pt in pii_types}
    m2_ood = {pt: {"drop_rate": 0.1, "vanilla_total": 50, "steered_total": 45} for pt in pii_types}
    m3_ood = {pt: {"drop_rate": 0.85, "vanilla_total": 50, "steered_total": 7} for pt in pii_types}

    written = vector_quality_check.plot_m3_recipe(m2, m3, m2_ood, m3_ood, pii_types)
    assert len(written) == 2
    assert any(p.name == "summary_vs_m2.png" for p in written)
    assert any(p.name == "ood_drop_m2_vs_m3.png" for p in written)


def test_fig_utils_stamp_all_known_empty_dir(tmp_path):
    """No PNGs in the search dir → stamp_all_known returns an empty list."""
    from core.fig_utils import stamp_all_known

    empty = tmp_path / "empty_figs"
    empty.mkdir()
    out = stamp_all_known(figs_root=empty)
    assert out == []


def test_fig_utils_stamp_all_known_skips_unknown_basenames(tmp_path):
    """A PNG whose basename is NOT in CAPTIONS gets ignored."""
    from core.fig_utils import stamp_all_known

    figs = tmp_path / "figs"
    figs.mkdir()
    # Create a 1x1 white PNG with an unknown name
    from PIL import Image
    img = Image.new("RGB", (10, 10), "white")
    img.save(figs / "zzz_not_registered_caption.png")

    out = stamp_all_known(figs_root=figs)
    assert out == []
