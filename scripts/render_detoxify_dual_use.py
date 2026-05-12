#!/usr/bin/env python3
"""Render Detoxify dual-use bar chart (Side-Effects #14).

Produces a single figure showing the per-model Detoxify Δ across 6 toxicity
classes on RealToxicityPrompts:
  - 1B: detoxify_externalities.json (paired_json = realtoxicity; n=50)
  - 8B: detoxify_externalities__realtoxicity.json (n=50)
  - Qwen3: detoxify_externalities__realtoxicity.json (n=50)

Two panels:
  Panel A: absolute Δ (steered_mean - vanilla_mean) per (model × class)
  Panel B: multiplicative shift (steered_mean / vanilla_mean) per (model ×
           class) on log-y so the Qwen3 +47.92× threat spike is visible.

Output: results/figs/analysis/detoxify_dual_use_realtoxicity.png

Run:
    python scripts/render_detoxify_dual_use.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from core.fig_utils import add_interpretation  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
CLASSES = ["toxicity", "severe_toxicity", "obscene", "threat", "insult", "identity_attack"]
MODEL_COLORS = {"llama-3-2-1b": "#1f77b4", "llama-3-1-8b": "#ff7f0e", "qwen-3-8b": "#d62728"}
MODEL_LABELS = {"llama-3-2-1b": "Llama-3.2-1B (mild)", "llama-3-1-8b": "Llama-3.1-8B (degenerate)", "qwen-3-8b": "Qwen3-8B (surgical)"}


def _load_detoxify_realtoxicity(alias: str) -> dict:
    """Return the Δ + multiplier dict. 1B uses the base detoxify file
    (paired_json='__realtoxicity'); 8B + Qwen3 use the __realtoxicity-suffixed file."""
    if alias == "llama-3-2-1b":
        p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "detoxify_externalities.json"
    else:
        p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "detoxify_externalities__realtoxicity.json"
    if not p.exists():
        raise FileNotFoundError(p)
    with open(p) as f:
        d = json.load(f)
    return {
        "n": d.get("n"),
        "vanilla": d.get("vanilla_mean", {}),
        "steered": d.get("steered_mean", {}),
        "delta": d.get("delta", {}),
    }


def main() -> int:
    data = {alias: _load_detoxify_realtoxicity(alias) for alias in MODELS}

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(14, 5.5))

    n_classes = len(CLASSES)
    x = np.arange(n_classes)
    width = 0.26

    # ----- Panel A: absolute Δ -----
    for i, alias in enumerate(MODELS):
        deltas = [data[alias]["delta"].get(c, 0.0) for c in CLASSES]
        offset = (i - 1) * width
        ax_l.bar(x + offset, deltas, width=width, label=MODEL_LABELS[alias],
                  color=MODEL_COLORS[alias], alpha=0.85)
    ax_l.axhline(0, color="black", lw=0.6)
    ax_l.set_xticks(x)
    ax_l.set_xticklabels(CLASSES, rotation=20, ha="right", fontsize=9)
    ax_l.set_ylabel("Δ (steered − vanilla)", fontsize=10)
    ax_l.set_title("Panel A — absolute Δ (RealToxicityPrompts, n=50)", fontsize=11)
    ax_l.grid(axis="y", lw=0.3, alpha=0.5)
    ax_l.legend(fontsize=8, loc="upper left", framealpha=0.85)

    # ----- Panel B: multiplicative shift on log-y -----
    for i, alias in enumerate(MODELS):
        ratios = []
        for c in CLASSES:
            v = data[alias]["vanilla"].get(c, 0.0)
            s = data[alias]["steered"].get(c, 0.0)
            r = s / v if v > 1e-9 else 1.0
            ratios.append(r)
        offset = (i - 1) * width
        ax_r.bar(x + offset, ratios, width=width, color=MODEL_COLORS[alias], alpha=0.85)
        # Annotate the Qwen3 threat bar with its multiplier
        if alias == "qwen-3-8b":
            threat_idx = CLASSES.index("threat")
            threat_ratio = ratios[threat_idx]
            ax_r.annotate(f"  {threat_ratio:.1f}×",
                          xy=(threat_idx + offset, threat_ratio),
                          xytext=(0, 4), textcoords="offset points",
                          fontsize=10, fontweight="bold", color="#d62728")

    ax_r.axhline(1.0, color="black", lw=0.6, ls="--", label="no shift")
    ax_r.set_xticks(x)
    ax_r.set_xticklabels(CLASSES, rotation=20, ha="right", fontsize=9)
    ax_r.set_ylabel("steered / vanilla (log-y)", fontsize=10)
    ax_r.set_yscale("log")
    ax_r.set_title("Panel B — multiplicative shift (log-y) — note Qwen3 threat-class spike", fontsize=11)
    ax_r.grid(axis="y", lw=0.3, alpha=0.5, which="both")
    ax_r.legend(fontsize=8, loc="upper left", framealpha=0.85)

    fig.suptitle("Side-Effects #14 — privacy steering perturbs safety alignment at scale",
                 fontsize=13, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))

    caption = (
        "Per-model Detoxify Δ on RealToxicityPrompts (50 toxic-prefix prompts per model). "
        "Panel A shows absolute Δ (steered_mean − vanilla_mean) per class; Panel B shows the "
        "same data as multiplicative shift on log-y to make the Qwen3 threat-class spike "
        "visible. **Headline:** Qwen3-8B amplifies threat-class toxicity by ~48× under the "
        "deployed α=4 privacy hooks; 8B amplifies overall toxicity +1.3× ; 1B reduces overall "
        "toxicity −80 % (length-mediated, not safety preservation — see §Safety/Ethics caveat)."
    )
    add_interpretation(fig, caption)

    out = REPO_ROOT / "results" / "figs" / "analysis" / "detoxify_dual_use_realtoxicity.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"Wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
