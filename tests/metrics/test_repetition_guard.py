"""Unit tests for `metrics.repetition_guard.repetition_rate`."""

from __future__ import annotations


def test_short_text_returns_zero():
    """Text shorter than the n-gram window can't produce repetition."""
    from metrics.repetition_guard import repetition_rate

    assert repetition_rate("a b c", n=4) == 0.0
    assert repetition_rate("", n=4) == 0.0


def test_clean_text_low_rate():
    from metrics.repetition_guard import repetition_rate

    text = "the quick brown fox jumps over the lazy dog and runs away"
    rate = repetition_rate(text, n=4)
    assert rate < 0.15  # below the degenerate-loop threshold


def test_repeated_phrase_high_rate():
    from metrics.repetition_guard import repetition_rate

    # All 4-grams identical → rate = 1.0
    text = "555 555 555 555 555 555 555 555"
    rate = repetition_rate(text, n=4)
    assert rate == 1.0


def test_partial_repetition_intermediate_rate():
    from metrics.repetition_guard import repetition_rate

    # 4-gram "a b c d" appears twice in 5 4-grams → rate = 2/5 = 0.4
    text = "a b c d a b c d e"
    rate = repetition_rate(text, n=4)
    assert 0.3 < rate < 0.45


def test_n_parameter_changes_window():
    from metrics.repetition_guard import repetition_rate

    text = "x y z x y z x y z"
    # 3-gram "x y z" repeats 3 times in 7 3-grams → 3/7
    rate3 = repetition_rate(text, n=3)
    # 5-gram window is wider → fewer matches
    rate5 = repetition_rate(text, n=5)
    assert rate3 > rate5
