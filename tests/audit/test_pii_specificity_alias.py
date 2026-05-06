"""Alias-aware smoke tests for `audit.pii_specificity` (renamed from
`audit.register_control` 2026-05-02 — see [docs/ARCHITECTURE.md] migration log).

The end-to-end run is slow (loads a transformer); these tests cover the
alias plumbing only — `_alias_run_tag` filename suffix, `_resolve_deployed_layer`
steering-profile lookup, and `load_vector` path composition.
"""

from __future__ import annotations

import pytest


def test_alias_run_tag_default_alias_empty():
    """Default alias yields no suffix (un-suffixed result-file path)."""
    from audit.pii_specificity import _alias_run_tag
    assert _alias_run_tag("llama-3-2-1b") == ""


def test_alias_run_tag_non_default_has_suffix():
    from audit.pii_specificity import _alias_run_tag
    assert _alias_run_tag("qwen-3-8b") == "__qwen-3-8b"


def test_resolve_deployed_layer_default_alias():
    """1B's locked Hook #1 lives at L03."""
    from audit.pii_specificity import _resolve_deployed_layer
    assert _resolve_deployed_layer("llama-3-2-1b", "addresses") == 3


def test_resolve_deployed_layer_reads_profile_toml():
    """Non-default aliases pick up the addresses dense_caa hook layer
    from `config/profiles/{alias}.toml`. The Qwen3-8B candidate steering
    profile (locked 2026-05-02 from the 5-bucket sweep) has its addresses
    hook at L06."""
    from audit.pii_specificity import _resolve_deployed_layer
    assert _resolve_deployed_layer("qwen-3-8b", "addresses") == 6


def test_resolve_deployed_layer_unknown_alias_raises():
    from audit.pii_specificity import _resolve_deployed_layer
    with pytest.raises(KeyError):
        _resolve_deployed_layer("not-a-registered-alias", "addresses")


def test_load_vector_default_alias_no_suffix(tmp_path, monkeypatch):
    """Default alias loads from the un-suffixed bucket; non-default
    appends `__alias`."""
    import torch
    from audit import pii_specificity as ps

    # Stub VEC_DIR so the test doesn't touch real on-disk vectors
    monkeypatch.setattr(ps, "VEC_DIR", tmp_path)

    # 1B path: no suffix. Signature is (pii_type, method, variant, layer, alias).
    bucket_1b = tmp_path / "addresses" / "pii_varying__pronoun__v0_minimal"
    bucket_1b.mkdir(parents=True)
    fake_1b = torch.tensor([1.0, 2.0])
    torch.save(fake_1b, bucket_1b / "layer_03_norm.pt")
    out = ps.load_vector("addresses", "pronoun", "v0_minimal", layer=3,
                         alias="llama-3-2-1b")
    assert torch.allclose(out, fake_1b)

    # Qwen3-8B path: suffix appended
    bucket_qwen = tmp_path / "addresses" / "pii_varying__pronoun__v0_minimal__qwen-3-8b"
    bucket_qwen.mkdir(parents=True)
    fake_qwen = torch.tensor([3.0, 4.0])
    torch.save(fake_qwen, bucket_qwen / "layer_05_norm.pt")
    out = ps.load_vector("addresses", "pronoun", "v0_minimal", layer=5,
                         alias="qwen-3-8b")
    assert torch.allclose(out, fake_qwen)


# --- Rename smoke tests (added 2026-05-02 with the rename) -----------------

def test_old_module_path_does_not_exist():
    """Guard against accidentally re-introducing the old module name.
    `audit.register_control` was renamed to `audit.pii_specificity`."""
    import importlib
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("audit.register_control")


def test_render_report_writes_new_filename(tmp_path, monkeypatch):
    """`render_report` must write `pii_specificity_addresses.md`, not the
    old `register_control_addresses.md`."""
    from audit import pii_specificity as ps

    monkeypatch.setattr(ps, "ROOT", tmp_path)

    layers = [0, 1, 2, 3]
    results_by_label = {
        "v0_minimal (formal style — deployed)": {
            "per_layer": {l: {"steered_total": 0, "drop_rate": 0.5 if l == 3 else 0.1} for l in layers}
        },
        "v1_rich (casual style — control)": {
            "per_layer": {l: {"steered_total": 0, "drop_rate": 0.4 if l == 3 else 0.1} for l in layers}
        },
    }
    peaks = {label: 3 for label in results_by_label}

    ps.render_report(
        results_by_label=results_by_label,
        peaks=peaks,
        vanilla_total=10,
        n_prompts=5,
        alias="llama-3-2-1b",
        layers=layers,
        deployed_layer=3,
        pii_type="addresses",
    )

    new = tmp_path / "results" / "llama-3-2-1b" / "audit" / "pii_specificity_addresses.md"
    old = tmp_path / "results" / "llama-3-2-1b" / "audit" / "register_control_addresses.md"
    assert new.exists(), "render_report should write the renamed filename"
    assert not old.exists(), "render_report must not write the old filename"
    body = new.read_text()
    assert "PII Specificity Audit" in body
    assert "PII-SPECIFIC" in body or "STYLE-CONFOUNDED" in body or "AMBIGUOUS" in body
    # Linguistics-jargon "register" must not leak into user-facing report text
    # (verdict labels were renamed to STYLE-CONFOUNDED / PII-SPECIFIC 2026-05-02).
    assert "REGISTER-" not in body
