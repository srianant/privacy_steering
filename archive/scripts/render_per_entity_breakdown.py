#!/usr/bin/env python3
"""Render the per-entity-type breakdown consolidated plot (F4 deliverable).

Roadmap §5.2.3 figure type #6. One figure with three subplots (addresses /
names / phones), each showing per-prompt mean drop vs layer at α=2 with one
line per model (1B / 8B / Qwen3). Demonstrates the 8B-class regularity for
addresses (15–17% relative depth on the two 8B-class backbones; the 1B
deployed layer at 18.8% sits outside the band) and the model-specific
behaviour for names + phones.

Output: results/figs/analysis/per_entity_breakdown.png (cross-model summary,
not per-model — so lives under analysis/ not under a model alias)

Run:
    python scripts/render_per_entity_breakdown.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from core.fig_utils import add_interpretation  # noqa: E402

# Reuse the F3 helper for per-(model, pii_type) layer-sweep loading
from render_layer_alpha_decomp import _load_layer_sweep_per_pii, _load_deployed_profile  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII_TYPES = ["addresses", "names", "phones"]
MODEL_COLORS = {
    "llama-3-2-1b": "#1f77b4",
    "llama-3-1-8b": "#2ca02c",
    "qwen-3-8b": "#d62728",
}
MODEL_NLAYERS = {"llama-3-2-1b": 16, "llama-3-1-8b": 32, "qwen-3-8b": 36}


def main() -> int:
    # Load per-(model, pii) layer-sweep data
    layer_drops: Dict[str, Dict[str, Dict[int, float]]] = {}
    deployed: Dict[str, Dict[str, Dict]] = {}
    for model in MODELS:
        dep = _load_deployed_profile(model)
        deployed[model] = dep
        layer_drops[model] = _load_layer_sweep_per_pii(model, dep)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5))

    for ax, pii_type in zip(axes, PII_TYPES):
        for model in MODELS:
            drops = layer_drops.get(model, {}).get(pii_type, {})
            if not drops:
                continue
            n_layers = MODEL_NLAYERS[model]
            # Plot on relative depth (% of total layers) for cross-model comparability
            layers = sorted(drops.keys())
            rel_depth = [100.0 * L / max(1, n_layers - 1) for L in layers]
            vals = [drops[L] for L in layers]
            ax.plot(rel_depth, vals, marker="o", lw=1.2, ms=4,
                    color=MODEL_COLORS[model], label=model, alpha=0.85)
            # Mark deployed layer if known
            dep = deployed.get(model, {}).get(pii_type)
            if dep and dep.get("layer") is not None:
                L_dep = dep["layer"]
                if L_dep in drops:
                    rd = 100.0 * L_dep / max(1, n_layers - 1)
                    ax.scatter([rd], [drops[L_dep]], s=120, color=MODEL_COLORS[model],
                               marker="*", edgecolor="black", linewidth=0.8, zorder=5)

        ax.axhline(0.5, color="gray", lw=0.6, ls=":", label="cleanness gate (≥ 0.5)")
        ax.axhline(0, color="black", lw=0.5)
        ax.set_xlabel("Relative depth (%)", fontsize=9)
        ax.set_ylabel("Per-prompt mean drop (v>0)", fontsize=9)
        ax.set_title(f"{pii_type}", fontsize=11)
        ax.set_xlim(-3, 103)
        ax.grid(lw=0.3, alpha=0.5)
        ax.legend(fontsize=7, loc="best", framealpha=0.85)

    fig.suptitle("Per-entity-type layer sweep breakdown (3 models × 3 PII types)",
                 fontsize=13, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))

    caption = (
        "Per-PII layer sweep at α=2 across 3 model scales. Stars mark each model's deployed "
        "layer; horizontal dotted line = cleanness gate (drop ≥ 0.5). X-axis is relative depth "
        "(% of total layers) so 1B (16L), 8B (32L), Qwen3 (36L) overlay on a common axis. "
        "Addresses converge to a 15–17% relative-depth band on the two 8B-class backbones "
        "(8B 15.6%, Qwen3 16.7%); the 1B deployed star (L03, 18.8%) sits outside the band and "
        "was selected downstream, so it is not independent band evidence. Names and phones are "
        "model-specific."
    )
    add_interpretation(fig, caption)

    out = REPO_ROOT / "results" / "figs" / "analysis" / "per_entity_breakdown.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"Wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
