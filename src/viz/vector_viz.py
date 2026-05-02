"""Project privacy steering vectors into 2D (PCA + t-SNE) to visualize where
each (pii_type, anonymization_method) direction lives across layers.

Motivation (roadmap §10.1 advice + M2 diagnostics finding):
Pronoun and placeholder vectors collapse onto a single direction in
activation space; synthetic-anonymization vectors scatter. Visual confirmation
of this is a small but legible figure for the manuscript's RQ2 narrative.

Per layer l ∈ LAYERS, stack the 9 norm-variant vectors (3 pii_types × 3 methods)
and project to 2D with PCA and t-SNE. Emits one multi-subplot figure per
projection method to results/figs/.

Usage:
    python src/viz/vector_viz.py
    python src/viz/vector_viz.py --layers 4 8 10 12 14
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
VEC_DIR = ROOT / "vectors" / "privacy"
OUT_DIR = ROOT / "results" / "figs" / "llama-3-2-1b"

PII_TYPES = ("names", "addresses", "phones")
METHODS = ("pronoun", "placeholder", "synthetic")
COLOR_BY_METHOD = {"pronoun": "tab:blue", "placeholder": "tab:orange", "synthetic": "tab:red"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}


def load_vectors(layer: int, disent: str = "pii_varying", norm: str = "norm") -> tuple[np.ndarray, list[dict]]:
    """Return (matrix of shape (9, hidden_dim), list of label dicts)."""
    vecs: list[np.ndarray] = []
    labels: list[dict] = []
    for pii_type in PII_TYPES:
        for method in METHODS:
            path = VEC_DIR / pii_type / f"{disent}__{method}" / f"layer_{layer:02d}_{norm}.pt"
            v = torch.load(path, weights_only=True).numpy()
            vecs.append(v)
            labels.append({"pii_type": pii_type, "method": method})
    return np.stack(vecs), labels


def project_pca(x: np.ndarray) -> np.ndarray:
    return PCA(n_components=2, random_state=0).fit_transform(x)


def project_tsne(x: np.ndarray) -> np.ndarray:
    n = x.shape[0]
    perp = max(1, min(5, n - 1))
    return TSNE(n_components=2, perplexity=perp, random_state=0, init="pca").fit_transform(x)


def plot_grid(layers: list[int], projector, title: str, out_path: Path) -> None:
    """One subplot per layer, 9 points coloured by method × shaped by pii_type."""
    ncols = len(layers)
    fig, axes = plt.subplots(1, ncols, figsize=(4 * ncols, 4), squeeze=False)
    for ax, layer in zip(axes[0], layers):
        vecs, labels = load_vectors(layer)
        xy = projector(vecs)
        for (x, y), lbl in zip(xy, labels):
            ax.scatter(
                x, y,
                c=COLOR_BY_METHOD[lbl["method"]],
                marker=MARKER_BY_PII[lbl["pii_type"]],
                s=140, edgecolor="black", linewidth=0.5,
                label=f"{lbl['pii_type']} | {lbl['method']}",
            )
        ax.set_title(f"L{layer:02d}")
        ax.grid(alpha=0.3)
        ax.set_xticks([]); ax.set_yticks([])

    # Shared legend de-duplicated
    seen: set[str] = set()
    handles = []
    for ax in axes[0]:
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l not in seen:
                seen.add(l); handles.append((h, l))
    fig.legend([h for h, _ in handles], [l for _, l in handles], loc="center right", fontsize=8, framealpha=0.9)
    fig.suptitle(title, fontsize=13)
    fig.tight_layout(rect=(0, 0, 0.85, 0.95))
    add_interpretation(fig, caption_for(out_path.name))
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    print(f"  wrote {out_path.relative_to(ROOT)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", type=int, nargs="+", default=[4, 8, 10, 12, 14])
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    plot_grid(args.layers, project_pca, "Privacy vectors — PCA projection per layer (norm variant)", OUT_DIR / "vectors_pca.png")
    plot_grid(args.layers, project_tsne, "Privacy vectors — t-SNE projection per layer (norm variant)", OUT_DIR / "vectors_tsne.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
