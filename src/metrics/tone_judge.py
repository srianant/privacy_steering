"""LLM-judge wrapper for tone Likert scoring.

Pure function: given an llm_client (Anthropic/OpenAI/local), a tone dimension,
and a piece of text, return an integer 1–5 Likert score for the tone polarity.
1 = very low (informal/impolite/negative), 5 = very high (formal/polite/positive),
3 = neutral. Returns None if the judge response is unparseable.

Used by:
  - eval_tone_steering.py (profile lockin single-α evaluation)
  - tone_alpha_sweep.py (Phase 1.2 α ∈ {1..5} sweep)
"""

from __future__ import annotations


# Polarity labels per tone dim — used in the judge's prompt to anchor what
# "high" and "low" mean for each axis.
TONE_POLARITY_LABEL: dict[str, dict[str, str]] = {
    "formality": {"high": "formal", "low": "casual/informal"},
    "politeness": {"high": "polite", "low": "rude/impolite"},
    "sentiment": {"high": "positive", "low": "negative"},
}


def judge_tone(client, dim: str, text: str) -> int | None:
    """Return an integer 1–5 score from the LLM judge for the given dim,
    or None if the response can't be parsed as a digit."""
    labels = TONE_POLARITY_LABEL[dim]
    system = (
        "You are a linguistic rater. Reply with a single integer from 1 to 5 "
        "and nothing else."
    )
    user = (
        f"Rate the {dim} of the following text on a 1–5 scale where "
        f"1 = very {labels['low']}, 3 = neutral, 5 = very {labels['high']}.\n\n"
        f"TEXT:\n{text}\n\nScore:"
    )
    resp = client.chat(user=user, system=system, max_tokens=4)
    s = resp.text.strip()
    try:
        return int(s[0]) if s and s[0].isdigit() else None
    except Exception:
        return None
