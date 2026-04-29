"""Unit tests for `config_io` — model alias resolver."""

from __future__ import annotations

import pytest


def test_aliases_returns_list():
    from config_io import aliases
    out = aliases()
    assert isinstance(out, list)
    assert len(out) > 0
    assert all(isinstance(a, str) for a in out)


def test_default_alias_present():
    from config_io import aliases, default_alias

    da = default_alias()
    assert da in aliases()


def test_resolve_default_returns_default_alias():
    from config_io import resolve, default_alias

    spec = resolve()
    assert spec["alias"] == default_alias()
    assert spec["is_default"] is True


def test_resolve_with_explicit_alias():
    from config_io import resolve, aliases

    for a in aliases():
        spec = resolve(a)
        assert spec["alias"] == a
        # All specs should have the dtype + device defaults filled in
        assert "dtype" in spec
        assert "device" in spec


def test_resolve_unknown_alias_raises():
    from config_io import resolve

    with pytest.raises(KeyError, match="Unknown model alias"):
        resolve("not-a-model-alias-12345")


def test_vec_bucket_suffix_default_is_empty():
    """Default alias preserves the legacy on-disk vector layout (no suffix)."""
    from config_io import vec_bucket_suffix
    assert vec_bucket_suffix() == ""


def test_vec_bucket_suffix_non_default():
    from config_io import vec_bucket_suffix, aliases, default_alias

    non_default = next((a for a in aliases() if a != default_alias()), None)
    if non_default is None:
        pytest.skip("Only one alias configured; can't test non-default suffix")
    suffix = vec_bucket_suffix(non_default)
    assert suffix == f"__{non_default}"
