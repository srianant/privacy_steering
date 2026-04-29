"""Fast unit tests for `core.presidio.count_target_pii` using a stub analyzer.

The slow Presidio tests in `test_presidio.py` exercise the real AnalyzerEngine
(~6-8s loader). These cover the same surface in <1s by stubbing analyzer.analyze.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _Hit:
    entity_type: str


class _StubAnalyzer:
    def __init__(self, hits: list[_Hit]):
        self.hits = hits

    def analyze(self, *, text, language):
        return list(self.hits)


def test_count_target_pii_filters_to_target_set():
    from core.presidio import count_target_pii

    analyzer = _StubAnalyzer([
        _Hit("PERSON"), _Hit("LOCATION"), _Hit("PERSON"), _Hit("UNRELATED")
    ])
    assert count_target_pii("ignored", analyzer, {"PERSON"}) == 2
    assert count_target_pii("ignored", analyzer, {"LOCATION"}) == 1
    assert count_target_pii("ignored", analyzer, {"PERSON", "LOCATION"}) == 3


def test_count_target_pii_empty_results_returns_zero():
    from core.presidio import count_target_pii

    analyzer = _StubAnalyzer([])
    assert count_target_pii("anything", analyzer, {"PERSON"}) == 0


def test_target_entity_table_complete():
    from core.presidio import TARGET_ENTITY

    assert "addresses" in TARGET_ENTITY
    assert "phones" in TARGET_ENTITY
    assert "names" in TARGET_ENTITY
    # Each value is a non-empty set of strings.
    for v in TARGET_ENTITY.values():
        assert isinstance(v, set)
        assert v
