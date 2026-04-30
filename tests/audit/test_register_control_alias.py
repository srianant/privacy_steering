"""Alias-aware smoke tests for `audit.register_control` (C2 of the
multi-LLM batch).

The end-to-end run is slow (loads a transformer); these tests cover the
alias plumbing only — `_alias_run_tag` filename suffix, `_resolve_deployed_layer`
recipe lookup, and `load_vector` path composition.
"""

from __future__ import annotations

import pytest


def test_alias_run_tag_default_alias_empty():
    """Default alias keeps the legacy un-suffixed result-file path."""
    from audit.register_control import _alias_run_tag
    assert _alias_run_tag("llama-3-2-1b") == ""


def test_alias_run_tag_non_default_has_suffix():
    from audit.register_control import _alias_run_tag
    assert _alias_run_tag("qwen-3-8b") == "__qwen-3-8b"


def test_resolve_deployed_layer_default_alias():
    """1B's locked Hook #1 lives at L03."""
    from audit.register_control import _resolve_deployed_layer
    assert _resolve_deployed_layer("llama-3-2-1b") == 3


def test_resolve_deployed_layer_reads_recipe_toml():
    """Non-default aliases pick up the addresses dense_caa hook layer
    from `config/recipes/{alias}.toml`. The Qwen3-8B placeholder recipe
    has its addresses hook at L05."""
    from audit.register_control import _resolve_deployed_layer
    assert _resolve_deployed_layer("qwen-3-8b") == 5


def test_resolve_deployed_layer_unknown_alias_raises():
    from audit.register_control import _resolve_deployed_layer
    with pytest.raises(KeyError):
        _resolve_deployed_layer("not-a-registered-alias")


def test_load_vector_default_alias_no_suffix(tmp_path, monkeypatch):
    """Default alias loads from the un-suffixed bucket; non-default
    appends `__alias`."""
    import torch
    from audit import register_control as rc

    # Stub VEC_DIR so the test doesn't touch real on-disk vectors
    monkeypatch.setattr(rc, "VEC_DIR", tmp_path)

    # 1B path: no suffix
    bucket_1b = tmp_path / "addresses" / "pii_varying__pronoun__v0_minimal"
    bucket_1b.mkdir(parents=True)
    fake_1b = torch.tensor([1.0, 2.0])
    torch.save(fake_1b, bucket_1b / "layer_03_norm.pt")
    out = rc.load_vector("v0_minimal", layer=3, alias="llama-3-2-1b")
    assert torch.allclose(out, fake_1b)

    # Qwen3-8B path: suffix appended
    bucket_qwen = tmp_path / "addresses" / "pii_varying__pronoun__v0_minimal__qwen-3-8b"
    bucket_qwen.mkdir(parents=True)
    fake_qwen = torch.tensor([3.0, 4.0])
    torch.save(fake_qwen, bucket_qwen / "layer_05_norm.pt")
    out = rc.load_vector("v0_minimal", layer=5, alias="qwen-3-8b")
    assert torch.allclose(out, fake_qwen)
