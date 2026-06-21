r"""WS6.1 --- shared publication style for every paper figure.

Single source of truth for fonts, the colorblind-safe palette, the locked
model->color map, and vector-PDF output. Usage in a figure script:

    import sys; sys.path.insert(0, "src")
    from plotting import pubstyle as pst
    pst.use()
    fig, ax = pst.figure(width_frac=1.0, aspect=0.55)
    ax.plot(..., color=pst.model_color("llama-3-1-8b"), label=pst.model_label("llama-3-1-8b"))
    pst.save(fig, "results/figs/analysis/myfig")   # writes .pdf (vector) + .png

Design constraints (committed):
- Measured paper column width: \columnwidth = \textwidth = 6.5 in (469.75 pt),
  single-column article + arxiv.sty. Figures are sized in column-width fractions
  so that, included at the matching \textwidth fraction, fonts render at their
  native pt size with NO downscaling.
- Minimum font 9 pt body / 10 pt axis labels; an 8 pt hard floor is enforced at
  save time (`save()` raises if any text is below it).
- One fixed Okabe-Ito palette with a LOCKED model->color map used in every figure
  (shared with the TikZ pipeline/audit figures for paper-wide consistency).
- Vector PDF output, Type-42 fonts, tight bbox.
- `guard_text` / `text` / `annotate` REFUSE in-figure body text longer than
  60 chars, forcing exposition into the caption.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

# Measured \the\columnwidth (arxiv.sty, letterpaper, textwidth=6.5in, single column).
COLUMN_WIDTH_IN = 6.5

# Okabe-Ito colorblind-safe palette (hex shared with paper/figures/fig1_pipeline.tex).
OKABE_ITO = {
    "blue": "#0072B2", "orange": "#E69F00", "green": "#009E73",
    "vermilion": "#D55E00", "skyblue": "#56B4E9", "yellow": "#F0E442",
    "purple": "#CC79A7", "gray": "#444444",
}

# LOCKED model -> color (used in EVERY figure; do not override per-script).
MODEL_COLORS = {
    "llama-3-2-1b": OKABE_ITO["blue"],
    "llama-3-1-8b": OKABE_ITO["orange"],
    "qwen-3-8b":    OKABE_ITO["green"],
}
MODEL_LABELS = {
    "llama-3-2-1b": "Llama-3.2-1B",
    "llama-3-1-8b": "Llama-3.1-8B",
    "qwen-3-8b":    "Qwen3-8B",
}
# Secondary locked map: PII type -> color.
PII_COLORS = {
    "addresses": OKABE_ITO["blue"], "names": OKABE_ITO["orange"], "phones": OKABE_ITO["green"],
}

MAX_BODY_TEXT = 60     # in-figure text longer than this is refused (caption discipline)
MIN_PT = 8.0           # hard floor; nothing renders below this

_RC = {
    "pdf.fonttype": 42, "ps.fonttype": 42,            # editable/embeddable vector text
    "font.family": "sans-serif",
    "font.size": 9, "axes.labelsize": 10, "axes.titlesize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "figure.titlesize": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.30, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "legend.frameon": False,
    "figure.dpi": 120, "savefig.dpi": 200,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
    "axes.prop_cycle": mpl.cycler(color=[OKABE_ITO[k] for k in
                                          ("blue", "orange", "green", "vermilion",
                                           "skyblue", "purple", "yellow", "gray")]),
}


def use() -> None:
    """Install the shared style. Call once at the top of every figure script."""
    mpl.rcParams.update(_RC)


def model_color(alias: str) -> str:
    return MODEL_COLORS[alias]


def model_label(alias: str) -> str:
    return MODEL_LABELS.get(alias, alias)


def figure(width_frac: float = 1.0, aspect: float = 0.62, nrows: int = 1, ncols: int = 1,
           **kw):
    r"""Figure sized to ``width_frac`` of the paper column (so it is included at
    width=``width_frac``\textwidth with no downscaling). ``aspect`` = height/width."""
    w = width_frac * COLUMN_WIDTH_IN
    h = w * aspect
    kw.setdefault("layout", "constrained")    # auto inter-axes spacing for multi-panel
    return plt.subplots(nrows, ncols, figsize=(w, h), **kw)


def guard_text(s):
    """Refuse in-figure body text longer than MAX_BODY_TEXT chars."""
    if s is not None and len(str(s)) > MAX_BODY_TEXT:
        raise ValueError(
            f"In-figure text is {len(str(s))} chars (> {MAX_BODY_TEXT}); move it to the "
            f"caption. Offending text: {str(s)[:60]!r}...")
    return s


def text(ax, x, y, s, **kw):
    """ax.text with the 60-char guard + 8 pt floor."""
    guard_text(s)
    if kw.get("fontsize", 9) < MIN_PT:
        raise ValueError(f"fontsize {kw['fontsize']} below {MIN_PT}pt floor")
    return ax.text(x, y, s, **kw)


def annotate(ax, s, *args, **kw):
    """ax.annotate with the 60-char guard + 8 pt floor."""
    guard_text(s)
    if kw.get("fontsize", 9) < MIN_PT:
        raise ValueError(f"fontsize {kw['fontsize']} below {MIN_PT}pt floor")
    return ax.annotate(s, *args, **kw)


def _check_min_font(fig) -> None:
    for t in fig.findobj(match=mpl.text.Text):
        if t.get_text().strip() and t.get_fontsize() < MIN_PT - 1e-6:
            raise ValueError(
                f"Figure has text below the {MIN_PT}pt floor: {t.get_text()[:40]!r} "
                f"@ {t.get_fontsize()}pt")


def save(fig, path, also_png: bool = True) -> Path:
    """Save vector PDF (+ PNG preview). Enforces the 8 pt floor before writing."""
    fig.canvas.draw()                 # finalise autosized text before the floor check
    _check_min_font(fig)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    pdf = p.with_suffix(".pdf")
    fig.savefig(pdf)
    if also_png:
        fig.savefig(p.with_suffix(".png"), dpi=200)
    plt.close(fig)
    return pdf
