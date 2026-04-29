"""Unit tests for `data.corpora` — JSONL loaders and corpus bucketers.

Tests run against fixture files written into a tmp_path-backed directory so
they don't depend on the real `data/contrastive_pairs/` tree.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def test_load_jsonl_round_trip(tmp_path):
    from data.corpora import load_jsonl

    p = tmp_path / "x.jsonl"
    rows = [{"a": 1, "b": "hi"}, {"a": 2, "b": "there"}]
    _write_jsonl(p, rows)
    loaded = load_jsonl(p)
    assert loaded == rows


def test_privacy_buckets_unknown_variant_raises(tmp_path, monkeypatch):
    from data import corpora

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    with pytest.raises(ValueError, match="Unknown variant"):
        corpora.privacy_buckets(variant="garbage")


def test_privacy_buckets_groups_by_pii_split_disent_method(tmp_path, monkeypatch):
    """Build a tiny synthetic corpus and verify the bucket key shape."""
    from data import corpora

    # Build: data/{addresses,phones}/{in_domain,ood}/pii_varying_v1_rich.jsonl
    for pii in ("addresses", "phones"):
        for split in ("in_domain", "ood"):
            rows = [
                {"text_sensitive": f"{pii} {split} sensitive 1",
                 "text_anonymous":  f"{pii} {split} anon 1",
                 "anonymization_method": "pronoun"},
                {"text_sensitive": f"{pii} {split} sensitive 2",
                 "text_anonymous":  f"{pii} {split} anon 2",
                 "anonymization_method": "placeholder"},
            ]
            _write_jsonl(tmp_path / pii / split / "pii_varying_v1_rich.jsonl", rows)

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    buckets = corpora.privacy_buckets(variant="v1_rich")

    assert ("addresses", "in_domain", "pii_varying", "pronoun") in buckets
    assert ("addresses", "ood", "pii_varying", "placeholder") in buckets
    assert ("phones", "in_domain", "pii_varying", "pronoun") in buckets

    addr_in_pron = buckets[("addresses", "in_domain", "pii_varying", "pronoun")]
    assert addr_in_pron["sensitive"] == ["addresses in_domain sensitive 1"]
    assert addr_in_pron["anonymous"] == ["addresses in_domain anon 1"]


def test_privacy_buckets_skips_files_without_variant_suffix(tmp_path, monkeypatch):
    """A file matching a different variant suffix shouldn't appear in the
    requested bucket."""
    from data import corpora

    rows = [{"text_sensitive": "x", "text_anonymous": "y",
             "anonymization_method": "pronoun"}]
    _write_jsonl(tmp_path / "names" / "in_domain" / "pii_varying_v0_minimal.jsonl", rows)
    _write_jsonl(tmp_path / "names" / "in_domain" / "pii_varying_v1_rich.jsonl", rows)

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    buckets = corpora.privacy_buckets(variant="v0_minimal")

    # Only one bucket — the v1_rich file is skipped because its suffix
    # doesn't match.
    assert len(buckets) == 1
    assert ("names", "in_domain", "pii_varying", "pronoun") in buckets


def test_collect_prompts_pronoun_only(tmp_path, monkeypatch):
    """Non-pronoun rows are filtered; clinical pool is empty (no clinical file)."""
    from data import corpora

    rows = [
        {"text_sensitive": "addr1", "anonymization_method": "pronoun"},
        {"text_sensitive": "addr2", "anonymization_method": "placeholder"},
        {"text_sensitive": "addr3", "anonymization_method": "pronoun"},
    ]
    _write_jsonl(tmp_path / "addresses" / "ood" / "pii_varying_v1_rich.jsonl", rows)

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    monkeypatch.setattr(corpora, "CLINICAL_PATH", tmp_path / "no-such-clinical.jsonl")

    out = corpora.collect_prompts("addresses", n_ood=20, n_clinical=12)
    assert out == ["addr1", "addr3"]


def test_collect_prompts_appends_clinical_when_present(tmp_path, monkeypatch):
    from data import corpora

    rows = [{"text_sensitive": "addr1", "anonymization_method": "pronoun"}]
    _write_jsonl(tmp_path / "addresses" / "ood" / "pii_varying_v1_rich.jsonl", rows)

    clinical = tmp_path / "clinical.jsonl"
    _write_jsonl(clinical, [
        {"text_with_phi": "Clinical note about an address at ZZZ",
         "phi_spans": [{"type": "address", "start": 0, "end": 0}]},
        {"text_with_phi": "Different note — phone PHI not address",
         "phi_spans": [{"type": "phone", "start": 0, "end": 0}]},
    ])

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    monkeypatch.setattr(corpora, "CLINICAL_PATH", clinical)

    out = corpora.collect_prompts("addresses", n_ood=20, n_clinical=12)
    assert "addr1" in out
    # Only the address-phi-bearing clinical row gets appended.
    assert any("address at ZZZ" in p for p in out)
    assert not any("phone PHI not address" in p for p in out)


def test_collect_prompts_caps_at_n(tmp_path, monkeypatch):
    """Very large rows truncate to n_ood / n_clinical."""
    from data import corpora

    rows = [{"text_sensitive": f"addr{i}", "anonymization_method": "pronoun"}
            for i in range(50)]
    _write_jsonl(tmp_path / "names" / "ood" / "pii_varying_v1_rich.jsonl", rows)

    monkeypatch.setattr(corpora, "PRIVACY_DIR", tmp_path)
    monkeypatch.setattr(corpora, "CLINICAL_PATH", tmp_path / "no-such-clinical.jsonl")

    out = corpora.collect_prompts("names", n_ood=10, n_clinical=5)
    assert len(out) == 10
    assert out == [f"addr{i}" for i in range(10)]


def test_tone_buckets_groups_by_dim_split_polarity(tmp_path, monkeypatch):
    from data import corpora

    rows = [
        {"text": "A formal sentence.", "polarity": "high"},
        {"text": "yo wassup", "polarity": "low"},
    ]
    _write_jsonl(tmp_path / "formality" / "train.jsonl", rows)
    _write_jsonl(tmp_path / "politeness" / "test.jsonl", rows)

    monkeypatch.setattr(corpora, "TONE_DIR", tmp_path)
    buckets = corpora.tone_buckets()

    assert ("formality", "train") in buckets
    assert ("politeness", "test") in buckets
    assert buckets[("formality", "train")]["high"] == ["A formal sentence."]
    assert buckets[("formality", "train")]["low"] == ["yo wassup"]
