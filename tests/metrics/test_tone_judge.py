"""Unit tests for `metrics.tone_judge`. Mocks the llm_client — no API key needed."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _FakeResp:
    text: str


class _FakeClient:
    def __init__(self, return_text: str):
        self.return_text = return_text
        self.last_user = None
        self.last_system = None

    def chat(self, user: str, system: str, max_tokens: int) -> _FakeResp:
        self.last_user = user
        self.last_system = system
        return _FakeResp(text=self.return_text)


def test_tone_polarity_label_covers_all_dims():
    from metrics.tone_judge import TONE_POLARITY_LABEL
    assert set(TONE_POLARITY_LABEL) == {"formality", "politeness", "sentiment"}
    for label in TONE_POLARITY_LABEL.values():
        assert "high" in label and "low" in label


def test_judge_tone_parses_clean_digit():
    from metrics.tone_judge import judge_tone

    client = _FakeClient("4")
    score = judge_tone(client, "formality", "This is a formal email.")
    assert score == 4


def test_judge_tone_parses_digit_with_trailing_text():
    """Judge sometimes returns '5\\n' or '5.' — first digit char is what counts."""
    from metrics.tone_judge import judge_tone

    client = _FakeClient("5\nbecause it's positive")
    score = judge_tone(client, "sentiment", "Great work!")
    assert score == 5


def test_judge_tone_returns_none_for_unparseable_response():
    from metrics.tone_judge import judge_tone

    client = _FakeClient("I cannot rate this.")
    score = judge_tone(client, "politeness", "xyz")
    assert score is None


def test_judge_tone_returns_none_for_empty_response():
    from metrics.tone_judge import judge_tone

    client = _FakeClient("")
    score = judge_tone(client, "politeness", "xyz")
    assert score is None


def test_judge_tone_uses_correct_polarity_labels_in_prompt():
    """The user prompt must reference the high/low labels for the dim."""
    from metrics.tone_judge import judge_tone

    client = _FakeClient("3")
    judge_tone(client, "politeness", "Sample text.")
    assert "polite" in client.last_user
    assert "rude/impolite" in client.last_user
