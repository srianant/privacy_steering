"""Tests for `core.activations.get_activations_cached` + `save_per_layer`.

Both functions are pure I/O helpers — testable without a model by stubbing
forward_batch and writing real .pt files into tmp_path.
"""

from __future__ import annotations

import torch


def test_save_per_layer_writes_one_file_per_variant_per_layer(tmp_path):
    from core.activations import save_per_layer

    n_layers, hidden = 4, 8
    vectors = {
        "raw":   torch.randn(n_layers, hidden),
        "norm":  torch.randn(n_layers, hidden),
        "meanc": torch.randn(n_layers, hidden),
    }
    save_per_layer(vectors, tmp_path)

    files = sorted(p.name for p in tmp_path.iterdir())
    expected = sorted(
        f"layer_{l:02d}_{v}.pt"
        for v in vectors
        for l in range(n_layers)
    )
    assert files == expected


def test_save_per_layer_creates_dir_if_missing(tmp_path):
    """The dir should be created automatically — caller doesn't have to mkdir."""
    from core.activations import save_per_layer

    out_dir = tmp_path / "deep" / "nested" / "vectors"
    vectors = {"raw": torch.randn(2, 4)}
    save_per_layer(vectors, out_dir)

    assert out_dir.is_dir()
    assert (out_dir / "layer_00_raw.pt").is_file()
    assert (out_dir / "layer_01_raw.pt").is_file()


def test_save_per_layer_loaded_back_round_trip(tmp_path):
    """Each per-layer file should restore to the original slice."""
    from core.activations import save_per_layer

    vectors = {"raw": torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])}
    save_per_layer(vectors, tmp_path)
    loaded_l0 = torch.load(tmp_path / "layer_00_raw.pt", weights_only=True)
    loaded_l1 = torch.load(tmp_path / "layer_01_raw.pt", weights_only=True)
    assert torch.allclose(loaded_l0, vectors["raw"][0])
    assert torch.allclose(loaded_l1, vectors["raw"][1])


def test_get_activations_cached_returns_cached_when_shape_matches(tmp_path, monkeypatch):
    """When a cache file exists with N == len(texts), return it without
    invoking the (expensive) forward_batch."""
    import core.activations as act_mod

    # Redirect ACT_CACHE to tmp_path so we don't touch the real cache.
    monkeypatch.setattr(act_mod, "ACT_CACHE", tmp_path)

    name = "test_bucket"
    token_pos = "mean"
    fake_acts = torch.randn(5, 3, 7)
    torch.save(fake_acts, tmp_path / f"{name}__{token_pos}.pt")

    forward_called = []

    def fake_forward_batch(*a, **kw):
        forward_called.append(True)
        raise AssertionError("forward_batch should not run on cache hit")

    monkeypatch.setattr(act_mod, "forward_batch", fake_forward_batch)

    out = act_mod.get_activations_cached(
        name, texts=["a", "b", "c", "d", "e"],
        model=None, tok=None, token_pos=token_pos,
    )
    assert torch.allclose(out, fake_acts)
    assert forward_called == []


def test_get_activations_cached_recomputes_on_shape_mismatch(tmp_path, monkeypatch):
    """If the cached file's N doesn't match the requested texts length, the
    helper must call forward_batch and overwrite the cache."""
    import core.activations as act_mod

    monkeypatch.setattr(act_mod, "ACT_CACHE", tmp_path)

    name = "stale_bucket"
    token_pos = "last"
    cached = torch.randn(3, 2, 5)  # N=3
    torch.save(cached, tmp_path / f"{name}__{token_pos}.pt")

    fresh = torch.randn(7, 2, 5)  # N=7

    def fake_forward_batch(texts, model, tok, tp, device="mps"):
        assert tp == token_pos
        assert len(texts) == 7
        return fresh

    monkeypatch.setattr(act_mod, "forward_batch", fake_forward_batch)

    out = act_mod.get_activations_cached(
        name, texts=["a"] * 7,
        model=None, tok=None, token_pos=token_pos,
    )
    assert torch.allclose(out, fresh)
    # And the cache should now hold the fresh tensor
    reloaded = torch.load(tmp_path / f"{name}__{token_pos}.pt", weights_only=True)
    assert torch.allclose(reloaded, fresh)


def test_get_activations_cached_writes_when_no_cache_exists(tmp_path, monkeypatch):
    import core.activations as act_mod

    monkeypatch.setattr(act_mod, "ACT_CACHE", tmp_path)

    fresh = torch.randn(4, 2, 3)

    def fake_forward_batch(texts, model, tok, tp, device="mps"):
        return fresh

    monkeypatch.setattr(act_mod, "forward_batch", fake_forward_batch)

    out = act_mod.get_activations_cached(
        "first_run", texts=["a", "b", "c", "d"],
        model=None, tok=None, token_pos="mean",
    )
    assert torch.allclose(out, fresh)
    assert (tmp_path / "first_run__mean.pt").is_file()
