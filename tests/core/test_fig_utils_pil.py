"""PIL-path tests for `core.fig_utils.stamp_png`. Uses small in-memory PNGs."""

from __future__ import annotations

from PIL import Image


def test_stamp_png_appends_caption_band(tmp_path):
    from core.fig_utils import stamp_png

    src = tmp_path / "tiny.png"
    Image.new("RGB", (200, 80), "white").save(src)

    out = stamp_png(src, "Caption text for the test", overwrite=True)
    assert out == src
    img = Image.open(out)
    # The output should be taller than 80px (band added at the bottom).
    assert img.size[0] == 200
    assert img.size[1] > 80


def test_stamp_png_overwrite_false_writes_alongside(tmp_path):
    from core.fig_utils import stamp_png

    src = tmp_path / "fig.png"
    Image.new("RGB", (100, 60), "white").save(src)

    out = stamp_png(src, "Some caption", overwrite=False)
    assert out != src
    assert out.suffix == ".png"
    assert "captioned" in out.name


def test_stamp_png_empty_text_skips_band(tmp_path):
    """Empty caption text → no wrap → return path unchanged (no extension change)."""
    from core.fig_utils import stamp_png

    src = tmp_path / "x.png"
    Image.new("RGB", (50, 30), "white").save(src)

    out = stamp_png(src, "", overwrite=True)
    # The implementation returns `path` (the original) when wrap produces no lines.
    assert out == src


def test_stamp_all_known_stamps_matching_basenames(tmp_path):
    """Create a PNG whose basename IS in the registry; stamp_all_known should
    return it."""
    from core.fig_utils import stamp_all_known, CAPTIONS

    figs = tmp_path / "figs"
    figs.mkdir()
    # Pick the first registered basename
    name = next(iter(CAPTIONS))
    Image.new("RGB", (100, 60), "white").save(figs / name)

    out = stamp_all_known(figs_root=figs)
    assert len(out) == 1
    assert out[0].name == name
