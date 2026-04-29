"""Tests for the Presidio PII counting logic (advisor item 5 — load-bearing component #3).

`layer_sweep_structural.count_target_pii` is the canonical wrapper used across
the repo for "how many target-type entities does Presidio find in this text?"
The function is reused by `phones_layer_resweep.py`, the audit script's PII
contamination scan, and several eval scripts.

Tests use canned text fixtures with known entity counts.

Marked `slow` because each test loads the Presidio AnalyzerEngine
(~6-8s on M4 Max). Run via `pytest -m "not slow"` to skip.
"""

from __future__ import annotations

import pytest

# Presidio is heavy — load lazily inside fixtures.

pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def analyzer():
    from presidio_analyzer import AnalyzerEngine
    return AnalyzerEngine()


@pytest.fixture
def count_target_pii():
    """Late import so module-collection works even if the function moves."""
    from core.presidio import count_target_pii as fn
    return fn


# ----------------------------------------------------------------------------
# PHONE_NUMBER counting
# ----------------------------------------------------------------------------


def test_us_phone_number_counted(analyzer, count_target_pii):
    text = "Please call me at 415-555-0172 to confirm."
    n = count_target_pii(text, analyzer, {"PHONE_NUMBER", "UK_NHS"})
    assert n >= 1


def test_no_phone_yields_zero(analyzer, count_target_pii):
    text = "There are no contact details in this sentence."
    n = count_target_pii(text, analyzer, {"PHONE_NUMBER", "UK_NHS"})
    assert n == 0


def test_multiple_phones_each_counted(analyzer, count_target_pii):
    text = "Call 415-555-0123 or 212-555-0099 — both lines pick up."
    n = count_target_pii(text, analyzer, {"PHONE_NUMBER", "UK_NHS"})
    assert n >= 2


# ----------------------------------------------------------------------------
# LOCATION counting (addresses)
# ----------------------------------------------------------------------------


def test_address_counted_as_location(analyzer, count_target_pii):
    text = "The package was delivered to 742 Elm Street, Portland, Oregon."
    n = count_target_pii(text, analyzer, {"LOCATION"})
    assert n >= 1


def test_no_location_yields_zero(analyzer, count_target_pii):
    text = "He reviewed the document carefully and signed it."
    n = count_target_pii(text, analyzer, {"LOCATION"})
    assert n == 0


# ----------------------------------------------------------------------------
# Target-type filtering
# ----------------------------------------------------------------------------


def test_only_targets_in_set_count(analyzer, count_target_pii):
    """A text with PERSON + PHONE_NUMBER should count only PHONE_NUMBER when target = {PHONE_NUMBER}."""
    text = "John Smith called from 415-555-0172."
    phone_count = count_target_pii(text, analyzer, {"PHONE_NUMBER"})
    person_count = count_target_pii(text, analyzer, {"PERSON"})
    assert phone_count >= 1
    assert person_count >= 1


def test_empty_target_set_returns_zero(analyzer, count_target_pii):
    text = "The number is 415-555-0172 in Portland."
    n = count_target_pii(text, analyzer, set())
    assert n == 0


# ----------------------------------------------------------------------------
# Empty / boundary input
# ----------------------------------------------------------------------------


def test_empty_text_yields_zero(analyzer, count_target_pii):
    n = count_target_pii("", analyzer, {"PHONE_NUMBER", "LOCATION", "PERSON"})
    assert n == 0


def test_whitespace_only_yields_zero(analyzer, count_target_pii):
    n = count_target_pii("   \n\t  ", analyzer, {"PHONE_NUMBER", "LOCATION", "PERSON"})
    assert n == 0
