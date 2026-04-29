"""Presidio PII counting — single canonical wrapper used across the codebase.

Centralises the count_target_pii helper that's been duplicated across
layer_sweep_*.py, audit_corpora.py, and several eval scripts. Also exposes
the per-PII target-entity sets used by the steering pipeline.

Usage:
    from core.presidio import count_target_pii, TARGET_ENTITY
    n = count_target_pii(text, analyzer, TARGET_ENTITY["addresses"])

Caller is responsible for instantiating the AnalyzerEngine — heavy to load,
so callers cache it at module scope.
"""

from __future__ import annotations


# Per-PII-type Presidio entity-type filters used by the steering pipeline.
# Different sites may add to these (e.g., audit_corpora.py also tracks
# DATE_TIME, URL, EMAIL_ADDRESS); the steering pipeline uses just the
# narrow target sets below.
TARGET_ENTITY: dict[str, set[str]] = {
    "addresses": {"LOCATION"},
    "phones": {"PHONE_NUMBER", "UK_NHS"},
    "names": {"PERSON"},
}


def count_target_pii(text: str, analyzer, target_types: set[str]) -> int:
    """Count Presidio entity hits in `text` whose type is in `target_types`."""
    results = analyzer.analyze(text=text, language="en")
    return sum(1 for r in results if r.entity_type in target_types)
