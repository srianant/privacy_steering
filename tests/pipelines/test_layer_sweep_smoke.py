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
    from _types import PIISpec

    assert set(PII_SPECS) == {"addresses", "phones", "names"}
    for pii_type, spec in PII_SPECS.items():
        assert isinstance(spec, PIISpec), f"{pii_type} not a PIISpec"
        lo, hi = spec.depth_band_pct
        assert 0.0 <= lo < hi <= 1.0
        assert isinstance(spec.target_entities, frozenset)


def test_max_new_per_pii():
    """Names need 80 tokens; addresses + phones default to 40 (per Qwen 2026-04-28
    methodology fix)."""
    from pipelines.layer_sweep import PII_SPECS
    assert PII_SPECS["names"].max_new == 80
    assert PII_SPECS["addresses"].max_new == 40
    assert PII_SPECS["phones"].max_new == 40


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


def _seed_layer_drop(drop_rate: float, n: int = 100):
    from _types import SeedLayerDrop
    return SeedLayerDrop(drop_rate=drop_rate, n_with_target=n)


def test_peak_per_seed_excludes_l0_l1():
    """Layers 0 and 1 are pathological (generation collapse); peak picker must
    skip them so a degenerate L00 spike does not dominate."""
    from pipelines.layer_sweep import peak_per_seed, SEEDS

    n_layers = 16
    seed_results = {}
    for s in SEEDS:
        rows = {l: _seed_layer_drop(0.0) for l in range(n_layers + 1)}
        rows[0] = _seed_layer_drop(0.99)   # pathological
        rows[1] = _seed_layer_drop(0.99)   # pathological
        rows[12] = _seed_layer_drop(0.7)   # the real peak
        seed_results[s] = rows

    peaks = peak_per_seed(seed_results, n_layers)
    for s in SEEDS:
        assert peaks[s] == 12, f"seed {s} picked {peaks[s]}, expected 12"


def test_determine_outcome_in_band_and_clean():
    from pipelines.layer_sweep import determine_outcome, per_layer_aggregate, SEEDS

    n_layers = 16  # 1B model
    seed_results = {}
    for s in SEEDS:
        rows = {l: _seed_layer_drop(0.05) for l in range(n_layers + 1)}
        rows[3] = _seed_layer_drop(0.85)   # uniform across seeds → std=0
        seed_results[s] = rows

    agg = per_layer_aggregate(seed_results, n_layers)
    peaks = {s: 3 for s in SEEDS}
    oc = determine_outcome("addresses", n_layers, agg, peaks)

    assert oc.multi_seed_peak == 3
    assert oc.in_band is True
    assert oc.cleanness.passed is True
    assert oc.outcome_tag == "in-band-clean"


def test_determine_outcome_out_of_band_unclean():
    from pipelines.layer_sweep import determine_outcome, per_layer_aggregate, SEEDS

    n_layers = 16
    # Names hypothesis is L10–L14 on 16-layer 1B; place a noisy peak at L05.
    seed_results = {
        s: {l: _seed_layer_drop(0.0) for l in range(n_layers + 1)} for s in SEEDS
    }
    seed_results[0][5] = _seed_layer_drop(0.40)
    seed_results[1][5] = _seed_layer_drop(0.20)
    seed_results[2][5] = _seed_layer_drop(0.30)

    agg = per_layer_aggregate(seed_results, n_layers)
    peaks = {0: 5, 1: 5, 2: 5}
    oc = determine_outcome("names", n_layers, agg, peaks)

    assert oc.multi_seed_peak == 5
    assert oc.in_band is False  # names band is 60–85% i.e. L10–L14 on 16 layers
    assert oc.cleanness.passed is False  # peak mean = 0.30 < 0.5
    assert oc.outcome_tag == "out-of-band-unclean"


def test_aggregate_seed_handles_zero_vanilla():
    """Prompts where vanilla has 0 target entities are dropped from the rate
    (avoids 1 - s/0). Aggregator must still produce a valid float."""
    from pipelines.layer_sweep import aggregate_seed
    from _types import PromptDrop

    drops = [
        PromptDrop(prompt="p0", vanilla=2, steered={0: 0, 1: 0}),  # included
        PromptDrop(prompt="p1", vanilla=0, steered={0: 0, 1: 0}),  # excluded (v=0)
        PromptDrop(prompt="p2", vanilla=4, steered={0: 2, 1: 4}),  # included
    ]
    rows = aggregate_seed(drops, [0, 1, 2], n_layers=1)
    # Layer 0: prompt0 drop = 1.0, prompt2 drop = 0.5 → mean = 0.75
    assert rows[0].drop_rate == 0.75
    assert rows[0].n_with_target == 2  # prompt1 excluded


# ----------------------------------------------------------------------------
# Coherence condition (committed_criteria.md addendum 2026-10-23)
# ----------------------------------------------------------------------------


def test_peak_per_seed_skips_incoherent_layers():
    """A layer with drop 1.0 but degenerate output must not be chosen as the peak."""
    from _types import SeedLayerDrop
    from pipelines.layer_sweep import peak_per_seed, SEEDS

    n_layers = 4
    seed_results = {}
    for s in SEEDS:
        seed_results[s] = {
            0: SeedLayerDrop(1.0, 10, degenerate_frac=1.0),
            1: SeedLayerDrop(1.0, 10, degenerate_frac=1.0),
            2: SeedLayerDrop(1.0, 10, degenerate_frac=1.0),   # destroyed output
            3: SeedLayerDrop(0.6, 10, degenerate_frac=0.1),   # real peak
            4: SeedLayerDrop(0.2, 10, degenerate_frac=0.0),
        }
    peaks = peak_per_seed(seed_results, n_layers)
    assert all(p == 3 for p in peaks.values())


def test_peak_per_seed_falls_back_when_nothing_is_coherent():
    from _types import SeedLayerDrop
    from pipelines.layer_sweep import peak_per_seed, SEEDS

    seed_results = {s: {2: SeedLayerDrop(0.9, 10, degenerate_frac=0.9), 3: SeedLayerDrop(0.4, 10, degenerate_frac=0.8)}
                    for s in SEEDS}
    peaks = peak_per_seed(seed_results, 3)
    assert all(p == 2 for p in peaks.values())   # still returns a peak; the gate fails later


def test_determine_outcome_fails_on_coherence():
    from _types import SeedLayerDrop
    from pipelines.layer_sweep import determine_outcome, per_layer_aggregate, SEEDS

    n_layers = 3
    seed_results = {s: {l: SeedLayerDrop(1.0 if l == 2 else 0.1, 10, degenerate_frac=0.9 if l == 2 else 0.0)
                        for l in range(0, n_layers + 1)} for s in SEEDS}
    agg = per_layer_aggregate(seed_results, n_layers)
    oc = determine_outcome("addresses", n_layers, agg, {s: 2 for s in SEEDS})
    assert oc.cleanness.drop_pass and oc.cleanness.agree_pass and oc.cleanness.std_pass
    assert not oc.cleanness.coherence_pass
    assert not oc.cleanness.passed
    assert oc.peak_degenerate_frac > 0.8
    assert oc.outcome_tag.endswith("unclean")


def test_aggregate_seed_reports_degenerate_fraction_and_only_swept_layers():
    from _types import PromptDrop
    from pipelines.layer_sweep import aggregate_seed

    drops = [
        PromptDrop(prompt="p0", vanilla=2, steered={2: 0, 4: 1}, steered_degenerate={2: True, 4: False}),
        PromptDrop(prompt="p1", vanilla=1, steered={2: 0, 4: 1}, steered_degenerate={2: True, 4: False}),
    ]
    rows = aggregate_seed(drops, [0, 1], n_layers=16)
    assert set(rows) == {2, 4}                      # layers 0,1,3,5.. were not swept
    assert rows[2].degenerate_frac == 1.0 and rows[4].degenerate_frac == 0.0
    assert rows[2].drop_rate == 1.0


def test_cfg_tag_marks_non_default_runs(monkeypatch):
    from pipelines import layer_sweep
    monkeypatch.setattr(layer_sweep, "ALPHA", 2.0)
    monkeypatch.setattr(layer_sweep, "N_PROMPTS_PER_SEED", 100)
    monkeypatch.setattr(layer_sweep, "LAYER_STRIDE", 1)
    assert layer_sweep._cfg_tag() == ""
    monkeypatch.setattr(layer_sweep, "N_PROMPTS_PER_SEED", 40)
    monkeypatch.setattr(layer_sweep, "LAYER_STRIDE", 2)
    assert layer_sweep._cfg_tag() == "__n40__s2"


def test_checkpoint_round_trip_and_pool_mismatch(tmp_path):
    from _types import PromptDrop
    from pipelines.layer_sweep import _load_checkpoint, _save_checkpoint

    drops = [PromptDrop(prompt="p0", vanilla=2, steered={0: 1, 2: 0}, steered_degenerate={0: False, 2: True}),
             PromptDrop(prompt="p1", vanilla=1, steered={0: 1, 2: 1}, steered_degenerate={0: False, 2: False})]
    ck = tmp_path / "x.partial.json"
    _save_checkpoint(drops, ck)
    back = _load_checkpoint(ck, ["p0", "p1"])
    assert back is not None and len(back) == 2
    assert back[0].steered == {0: 1, 2: 0} and back[0].steered_degenerate == {0: False, 2: True}
    assert back[1].vanilla == 1
    assert _load_checkpoint(ck, ["p0", "DIFFERENT"]) is None       # different pool -> ignored
    assert _load_checkpoint(tmp_path / "missing.json", ["p0"]) is None


def test_compute_pool_drops_two_passes_with_checkpoint(tmp_path, monkeypatch):
    """Drive compute_pool_drops without a model: fake generation, fake detector, fake vectors.
    Covers the vanilla pass, the per-layer loop with degeneration flags, the resume path
    (second call adds layers to existing drops) and the checkpoint write."""
    import torch
    from pipelines import layer_sweep as ls

    # layer 2 -> repetition loop (degenerate, no PII); layer 4 -> coherent, keeps the address
    def fake_generate(model, tok, prompt, vec, layer, alpha, device, dtype, max_new=40):
        if vec is None:
            return prompt + " It is at 12 Elm Street, Springfield, with a garden and a long driveway."
        if layer == 2:
            return prompt + " the the the the the the the the"
        return prompt + " The owner lives in Springfield and enjoys quiet evenings there."

    monkeypatch.setattr(ls, "steered_generate", fake_generate)
    monkeypatch.setattr(ls, "count_target_pii", lambda text, analyzer, targets: 1 if "Street" in text or "Springfield" in text else 0)
    monkeypatch.setattr(ls, "load_vector", lambda *a, **k: torch.zeros(4))

    pool = ["Prompt one.", "Prompt two.", "Prompt three."]
    ck = tmp_path / "run.partial.json"
    drops = ls.compute_pool_drops("addresses", None, None, None, pool, n_layers=4, alias="x", device="cpu",
                                  dtype=torch.float32, layers=[2], checkpoint=ck)
    assert [d.vanilla for d in drops] == [1, 1, 1]
    assert all(d.steered[2] == 0 and d.steered_degenerate[2] for d in drops)
    assert ck.exists()
    # second pass adds layer 4 to the same drops (resume / refine path); already-done layer 2 is skipped
    drops2 = ls.compute_pool_drops("addresses", None, None, None, pool, n_layers=4, alias="x", device="cpu",
                                   dtype=torch.float32, layers=[2, 4], drops=drops, checkpoint=ck)
    assert drops2 is drops and sorted(drops[0].steered) == [2, 4]
    assert all(d.steered[4] == 1 and not d.steered_degenerate[4] for d in drops)
    back = ls._load_checkpoint(ck, pool)
    assert back is not None and sorted(back[0].steered) == [2, 4]
