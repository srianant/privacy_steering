"""Tests for the file-loader helpers in `pipelines.vector_quality_check`."""

from __future__ import annotations

import json

import pytest


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def test_load_corpus_returns_only_pronoun_rows(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc

    rows = [
        {"text_sensitive": "S1", "text_anonymous": "A1", "anonymization_method": "pronoun"},
        {"text_sensitive": "S2", "text_anonymous": "A2", "anonymization_method": "placeholder"},
        {"text_sensitive": "S3", "text_anonymous": "A3", "anonymization_method": "pronoun"},
    ]
    _write_jsonl(tmp_path / "addresses" / "in_domain" / "pii_varying_v1_rich.jsonl", rows)
    monkeypatch.setattr(vqc, "PRIVACY_DIR", tmp_path)

    sens, anon = vqc.load_corpus("addresses", "v1_rich")
    assert sens == ["S1", "S3"]
    assert anon == ["A1", "A3"]


def test_load_corpus_missing_file_returns_empty(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc

    monkeypatch.setattr(vqc, "PRIVACY_DIR", tmp_path)
    sens, anon = vqc.load_corpus("addresses", "v0_minimal")
    assert sens == [] and anon == []


def test_load_pairs_texts_filters_by_method(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc

    rows = [
        {"text_sensitive": "S1", "anonymization_method": "pronoun"},
        {"text_sensitive": "S2", "anonymization_method": "multi_pronoun"},
        {"text_sensitive": "S3", "anonymization_method": "pronoun"},
    ]
    _write_jsonl(tmp_path / "names" / "in_domain" / "pii_varying_v1_multipronoun.jsonl", rows)
    monkeypatch.setattr(vqc, "PRIVACY_DIR", tmp_path)

    out = vqc.load_pairs_texts("names", "v1_multipronoun", method="pronoun")
    assert out == ["S1", "S3"]


def test_load_activations_missing_file_raises_with_helpful_message(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc
    import torch

    monkeypatch.setattr(vqc, "ACT_CACHE", tmp_path)
    with pytest.raises(FileNotFoundError, match="Run extract_vectors"):
        vqc.load_activations("addresses", "sensitive", "pii_varying", "v1_rich",
                             alias="llama-3-2-1b")


def test_load_activations_returns_cached_tensor(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc
    import torch

    monkeypatch.setattr(vqc, "ACT_CACHE", tmp_path)
    fake = torch.randn(5, 17, 8)
    name = "priv__addresses__in_domain__pii_varying__sensitive__v1_rich__mean.pt"
    torch.save(fake, tmp_path / name)

    out = vqc.load_activations("addresses", "sensitive", "pii_varying", "v1_rich",
                                alias="llama-3-2-1b")
    assert torch.allclose(out, fake)


def test_load_vector_returns_cached(tmp_path, monkeypatch):
    from pipelines import vector_quality_check as vqc
    import torch

    monkeypatch.setattr(vqc, "VEC_DIR", tmp_path)
    bucket = tmp_path / "names" / "pii_varying__multi_pronoun__v1_multipronoun"
    bucket.mkdir(parents=True)
    fake = torch.randn(2048)
    torch.save(fake, bucket / "layer_12_norm.pt")

    out = vqc.load_vector("names", method="multi_pronoun",
                          variant="v1_multipronoun", layer=12,
                          alias="llama-3-2-1b")
    assert torch.allclose(out, fake)
