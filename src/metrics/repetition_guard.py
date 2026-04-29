"""Repetition-rate guard — detects degenerate-loop generation.

Computes the maximum n-gram frequency divided by the total number of n-grams
in a generation. A high ratio indicates the model is repeating itself
(e.g., "555-555-555-555…"), which often happens at high steering α.

Threshold convention: rep_rate >= 0.15 → flagged as degenerate.
The 4-gram window is the default; shorter windows over-flag normal repetition.
"""

from __future__ import annotations

from collections import Counter


def repetition_rate(text: str, n: int = 4) -> float:
    """max n-gram frequency / total n-grams. >0.15 indicates degenerate-loop generation."""
    tokens = text.split()
    if len(tokens) < n:
        return 0.0
    ngrams = [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
    if not ngrams:
        return 0.0
    counts = Counter(ngrams)
    return max(counts.values()) / len(ngrams)
