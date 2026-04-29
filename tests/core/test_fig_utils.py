"""Unit tests for `core.fig_utils`. Covers caption_for + add_interpretation
without requiring matplotlib display backends."""

from __future__ import annotations

import matplotlib

# Use a non-interactive backend so tests run on CI / headless machines.
matplotlib.use("Agg")


def test_caption_for_known_figure():
    from core.fig_utils import caption_for, CAPTIONS

    # Spot-check a registered caption
    name = next(iter(CAPTIONS))
    assert caption_for(name) == CAPTIONS[name]


def test_caption_for_unknown_returns_empty():
    from core.fig_utils import caption_for

    assert caption_for("not_a_real_caption.png") == ""


def test_caption_registry_keys_are_basenames():
    """All caption keys are file *basenames* (no slashes) — `caption_for` is
    looked up by the basename, not the full path."""
    from core.fig_utils import CAPTIONS

    for key in CAPTIONS:
        assert "/" not in key
        assert key.endswith(".png")


def test_caption_registry_values_nonempty_strings():
    from core.fig_utils import CAPTIONS

    for key, val in CAPTIONS.items():
        assert isinstance(val, str)
        assert val.strip(), f"{key} has empty caption"


def test_add_interpretation_appends_text_to_figure():
    from core.fig_utils import add_interpretation
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [1, 4, 9])
    n_texts_before = len(fig.texts)
    add_interpretation(fig, "Test caption — should appear under the axes.")
    plt.close(fig)
    # add_interpretation appends one fig.text(...)
    assert len(fig.texts) == n_texts_before + 1
    assert "Test caption" in fig.texts[-1].get_text()


def test_add_interpretation_skips_empty_text():
    """Empty caption is a no-op — useful when caption_for returns ''."""
    from core.fig_utils import add_interpretation
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    ax.plot([1, 2], [3, 4])
    n_texts_before = len(fig.texts)
    add_interpretation(fig, "")
    plt.close(fig)
    assert len(fig.texts) == n_texts_before
