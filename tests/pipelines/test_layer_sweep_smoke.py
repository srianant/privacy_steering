"""Smoke tests for the consolidated layer-sweep pipeline.

These tests exercise the cheap, model-free helpers in `pipelines.layer_sweep`
(_run_tag, determine_outcome, peak_per_seed, _outcome_tag, the PII_SPECS
shape) without loading transformer weights. The full sweep is covered by an
integration run.

Marked `not slow` — should complete in < 1s on any machine.
"""

from __future__ import annotations


def test_pii_specs_shape():
    from pipelines.layer_sweep import PII_SPECS

    assert set(PII_SPECS) == {"addresses", "phones", "names"}
    for pii_type, spec in PII_SPECS.items():
        for required in ("variant", "method", "target_entities", "depth_band_pct",
                         "depth_band_pct_nominal", "max_new"):
            assert required in spec, f"{pii_type} missing {required}"
        lo, hi = spec["depth_band_pct"]
        assert 0.0 <= lo < hi <= 1.0
        assert isinstance(spec["target_entities"], set)


def test_max_new_per_pii():
    """Names need 80 tokens; addresses + phones default to 40 (per Qwen 2026-04-28
    methodology fix)."""
    from pipelines.layer_sweep import PII_SPECS
    assert PII_SPECS["names"]["max_new"] == 80
    assert PII_SPECS["addresses"]["max_new"] == 40
    assert PII_SPECS["phones"]["max_new"] == 40


def test_run_tag_canonical_is_empty():
    """Canonical Phase 2.1 run (addresses + names) keeps the original output paths."""
    from pipelines.layer_sweep import _run_tag
    assert _run_tag(["addresses", "names"]) == ""
    assert _run_tag(["names", "addresses"]) == ""  # order-independent
    assert _run_tag({"addresses", "names"}) == ""


def test_run_tag_subset_runs_get_suffix():
    from pipelines.layer_sweep import _run_tag
    assert _run_tag(["phones"]) == "__phones"
    assert _run_tag(["names"]) == "__names"
    assert _run_tag(["addresses"]) == "__addresses"
    assert _run_tag(["addresses", "phones"]) == "__addresses-phones"


def test_outcome_tag_matrix():
    from pipelines.layer_sweep import _outcome_tag
    assert _outcome_tag(True, True) == "in-band-clean"
    assert _outcome_tag(True, False) == "in-band-unclean"
    assert _outcome_tag(False, True) == "out-of-band-clean"
    assert _outcome_tag(False, False) == "out-of-band-unclean"


def test_peak_per_seed_excludes_l0_l1():
    """Layers 0 and 1 are pathological (generation collapse); peak picker must
    skip them so a degenerate L00 spike does not dominate."""
    from pipelines.layer_sweep import peak_per_seed, SEEDS

    n_layers = 16
    seed_results = {}
    for s in SEEDS:
        rows = {l: {"drop_rate": 0.0, "n_with_target": 100} for l in range(n_layers + 1)}
        rows[0]["drop_rate"] = 0.99   # pathological
        rows[1]["drop_rate"] = 0.99   # pathological
        rows[12]["drop_rate"] = 0.7   # the real peak
        seed_results[s] = rows

    peaks = peak_per_seed(seed_results, n_layers)
    for s in SEEDS:
        assert peaks[s] == 12, f"seed {s} picked {peaks[s]}, expected 12"


def test_determine_outcome_in_band_and_clean():
    from pipelines.layer_sweep import determine_outcome, per_layer_aggregate, SEEDS

    n_layers = 16  # 1B model
    # Build a synthetic seed_results where addresses peaks cleanly at L03 (in-band 0–25%)
    seed_results = {}
    for s in SEEDS:
        rows = {l: {"drop_rate": 0.05, "n_with_target": 100} for l in range(n_layers + 1)}
        rows[3]["drop_rate"] = 0.85  # uniform across seeds → std=0
        seed_results[s] = rows

    agg = per_layer_aggregate(seed_results, n_layers)
    peaks = {s: 3 for s in SEEDS}
    oc = determine_outcome("addresses", n_layers, agg, peaks)

    assert oc["multi_seed_peak"] == 3
    assert oc["in_band"] is True
    assert oc["cleanness_pass"] is True
    assert oc["outcome_tag"] == "in-band-clean"


def test_determine_outcome_out_of_band_unclean():
    from pipelines.layer_sweep import determine_outcome, per_layer_aggregate, SEEDS

    n_layers = 16
    # Names hypothesis is L09–L13; place a noisy peak at L05 to fire out-of-band.
    seed_results = {
        0: {l: {"drop_rate": 0.0, "n_with_target": 100} for l in range(n_layers + 1)},
        1: {l: {"drop_rate": 0.0, "n_with_target": 100} for l in range(n_layers + 1)},
        2: {l: {"drop_rate": 0.0, "n_with_target": 100} for l in range(n_layers + 1)},
    }
    seed_results[0][5]["drop_rate"] = 0.40
    seed_results[1][5]["drop_rate"] = 0.20
    seed_results[2][5]["drop_rate"] = 0.30

    agg = per_layer_aggregate(seed_results, n_layers)
    peaks = {0: 5, 1: 5, 2: 5}
    oc = determine_outcome("names", n_layers, agg, peaks)

    assert oc["multi_seed_peak"] == 5
    assert oc["in_band"] is False  # names band is 60–85% i.e. L10–L14 on 16 layers
    assert oc["cleanness_pass"] is False  # peak mean = 0.30 < 0.5
    assert oc["outcome_tag"] == "out-of-band-unclean"


def test_aggregate_seed_handles_zero_vanilla():
    """Prompts where vanilla has 0 target entities are dropped from the rate
    (avoids 1 - s/0). Aggregator must still produce a valid float."""
    from pipelines.layer_sweep import aggregate_seed

    drops = [
        {"prompt": "p0", "vanilla": 2, "steered": {0: 0, 1: 0}},  # included
        {"prompt": "p1", "vanilla": 0, "steered": {0: 0, 1: 0}},  # excluded (v=0)
        {"prompt": "p2", "vanilla": 4, "steered": {0: 2, 1: 4}},  # included
    ]
    rows = aggregate_seed(drops, [0, 1, 2], n_layers=1)
    # Layer 0: prompt0 drop = 1.0, prompt2 drop = 0.5 → mean = 0.75
    assert rows[0]["drop_rate"] == 0.75
    assert rows[0]["n_with_target"] == 2  # prompt1 excluded
