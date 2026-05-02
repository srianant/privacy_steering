"""Tests for `pipelines.layer_sweep` render + vector-path helpers using
synthetic Outcome / PerLayerAggregate data — no model load."""

from __future__ import annotations

from pathlib import Path

import pytest

from _types import Cleanness, Outcome, PerLayerAggregate, SeedLayerDrop


def _per_layer_agg(n_layers: int, peak_layer: int, peak_drop: float) -> dict:
    """Synthetic per-layer aggregate with a single peak."""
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
        pii_type=pii_type,
        n_layers=n_layers,
        depth_band_pct_nominal="0–25%" if in_band else "60–85%",
        depth_band_layers=(0, 4) if in_band else (10, 14),
        multi_seed_peak=peak_layer,
        peak_relative_depth=peak_layer / n_layers,
        peak_mean_drop=peak_drop,
        peak_std_drop=0.02,
        peak_agree_count=3 if clean else 1,
        cleanness=Cleanness(drop_pass=clean, agree_pass=clean, std_pass=clean),
        in_band=in_band,
        outcome_tag=("in-band-clean" if (in_band and clean)
                     else "in-band-unclean" if in_band
                     else "out-of-band-clean" if clean
                     else "out-of-band-unclean"),
    )


def test_render_report_canonical_two_pii(tmp_path, monkeypatch):
    from pipelines import layer_sweep

    n_layers = 16
    pii_run = ["addresses", "names"]
    outcomes = {
        "addresses": _outcome("addresses", n_layers, peak_layer=3,
                              peak_drop=0.85, in_band=True, clean=True),
        "names":     _outcome("names",     n_layers, peak_layer=12,
                              peak_drop=0.80, in_band=True, clean=True),
    }
    agg_by_pii = {
        "addresses": _per_layer_agg(n_layers, 3, 0.85),
        "names":     _per_layer_agg(n_layers, 12, 0.80),
    }
    pool_sizes = {"addresses": 100, "names": 100}

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    (tmp_path / "results").mkdir()
    fig_path = Path("figs/llama-3-2-1b/layer_sweep/drop_by_layer__canonical.png")
    layer_sweep.render_report(
        alias="llama-3-2-1b", hf_id="meta-llama/Llama-3.2-1B",
        n_layers=n_layers, pool_sizes=pool_sizes,
        seed_results_by_pii={}, agg_by_pii=agg_by_pii,
        peaks_by_pii={}, outcomes=outcomes, fig_path=fig_path,
    )

    md = (tmp_path / "results" / "llama-3-2-1b" / "layer_sweep" / "canonical.md").read_text()
    assert "# Phase 2.1 Layer Sweep — llama-3-2-1b" in md
    assert "L03" in md and "L12" in md
    # Both PII passed → "Both PII transferred" verdict
    assert "Both PII transferred" in md


def test_render_report_phones_only_uses_phase_1_1_header(tmp_path, monkeypatch):
    from pipelines import layer_sweep

    n_layers = 16
    outcomes = {
        "phones": _outcome("phones", n_layers, peak_layer=14,
                           peak_drop=0.80, in_band=False, clean=True),
    }
    agg_by_pii = {"phones": _per_layer_agg(n_layers, 14, 0.80)}
    pool_sizes = {"phones": 100}

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    (tmp_path / "results").mkdir()
    layer_sweep.render_report(
        alias="llama-3-2-1b", hf_id="meta-llama/Llama-3.2-1B",
        n_layers=n_layers, pool_sizes=pool_sizes,
        seed_results_by_pii={}, agg_by_pii=agg_by_pii,
        peaks_by_pii={}, outcomes=outcomes,
        fig_path=Path("figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones.png"),
    )

    md = (tmp_path / "results" / "llama-3-2-1b" / "layer_sweep" / "phones.md").read_text()
    assert "Phase 1.1" in md
    # Single-PII path — verdict is the narrow form, not "Both PII transferred"
    assert "Both PII transferred" not in md
    assert "phones" in md


def test_render_report_partial_transfer_verdict(tmp_path, monkeypatch):
    """One PII passes, one fails — 'Partial transfer' branch."""
    from pipelines import layer_sweep

    n_layers = 16
    outcomes = {
        "addresses": _outcome("addresses", n_layers, peak_layer=3,
                              peak_drop=0.85, in_band=True, clean=True),
        "names":     _outcome("names",     n_layers, peak_layer=4,
                              peak_drop=0.30, in_band=False, clean=False),
    }
    agg_by_pii = {
        "addresses": _per_layer_agg(n_layers, 3, 0.85),
        "names":     _per_layer_agg(n_layers, 4, 0.30),
    }
    pool_sizes = {"addresses": 100, "names": 100}

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    (tmp_path / "results").mkdir()
    layer_sweep.render_report(
        alias="qwen-3-8b", hf_id="Qwen/Qwen3-8B-Base",
        n_layers=n_layers, pool_sizes=pool_sizes,
        seed_results_by_pii={}, agg_by_pii=agg_by_pii,
        peaks_by_pii={}, outcomes=outcomes,
        fig_path=Path("figs/qwen-3-8b/layer_sweep/drop_by_layer__canonical.png"),
    )

    md = (tmp_path / "results" / "qwen-3-8b" / "layer_sweep" / "canonical.md").read_text()
    assert "Partial transfer for qwen-3-8b" in md
    # PII-axis partial outcome label
    assert "B2" in md


def test_render_report_no_transfer_verdict(tmp_path, monkeypatch):
    """Neither PII passes — 'No transfer' branch."""
    from pipelines import layer_sweep

    n_layers = 16
    outcomes = {
        "addresses": _outcome("addresses", n_layers, peak_layer=8,
                              peak_drop=0.30, in_band=False, clean=False),
        "names":     _outcome("names",     n_layers, peak_layer=4,
                              peak_drop=0.20, in_band=False, clean=False),
    }
    agg_by_pii = {
        "addresses": _per_layer_agg(n_layers, 8, 0.30),
        "names":     _per_layer_agg(n_layers, 4, 0.20),
    }
    pool_sizes = {"addresses": 100, "names": 100}

    monkeypatch.setattr(layer_sweep, "ROOT", tmp_path)
    (tmp_path / "results").mkdir()
    layer_sweep.render_report(
        alias="some-model", hf_id="Some/Model",
        n_layers=n_layers, pool_sizes=pool_sizes,
        seed_results_by_pii={}, agg_by_pii=agg_by_pii,
        peaks_by_pii={}, outcomes=outcomes,
        fig_path=Path("figs/some-model/layer_sweep/drop_by_layer__canonical.png"),
    )

    md = (tmp_path / "results" / "some-model" / "layer_sweep" / "canonical.md").read_text()
    assert "No transfer for some-model" in md


def test_load_vector_path_uses_pii_spec(tmp_path, monkeypatch):
    """load_vector composes the path from PII_SPECS[pii].variant + .method."""
    from pipelines import layer_sweep
    import torch

    monkeypatch.setattr(layer_sweep, "VEC_DIR", tmp_path)
    # Build the path the loader expects for default-alias addresses:
    bucket = tmp_path / "addresses" / "pii_varying__pronoun__v0_minimal"
    bucket.mkdir(parents=True)
    fake = torch.tensor([1.0, 2.0, 3.0])
    torch.save(fake, bucket / "layer_03_norm.pt")

    out = layer_sweep.load_vector("addresses", layer=3, alias="llama-3-2-1b")
    assert torch.allclose(out, fake)
