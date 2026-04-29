"""UMAP of chanind SAE decoder features, overlaid with the M3 hybrid-steering recipe.

Companion to `src/sae_umap.py`. Same underlying UMAP projection (the SAE
decoder is a fixed pretrained artifact — corpus-independent), but the
coloured feature overlay is drawn from the M3 **primary** corpus and
anonymisation per PII type, so the visualisation aligns with the
`src/privacy_steer_hybrid.py` steering path:

    Hook #1  @ L03  → addresses, dense-CAA, corpus = v0_minimal / pronoun
    Hook #2  @ L12  → names,     dense+SAE,  corpus = v1_multipronoun / multi_pronoun
    Hook #2  @ L12  → phones,    dense+SAE,  corpus = v0_minimal / pronoun

Output:
    results/figs/sae/hybrid_umap_L03.png  — addresses cluster only
    results/figs/sae/hybrid_umap_L12.png  — names + phones clusters

Usage:
    python src/hybrid_umap.py                 # default both layers
    python src/hybrid_umap.py --layers 3 12
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import umap
from sae_lens import SAE

from core.fig_utils import add_interpretation, caption_for

ROOT = Path(__file__).resolve().parents[1]
PROBE_DIR = ROOT / "results" / "sae_probe"
OUT_DIR = ROOT / "results" / "figs" / "sae"

SAE_RELEASE = "chanind/sae-llama-3.2-1b-topk-res"
SAE_L0 = "l0-10"

COLOR_BY_PII = {"names": "#1f4e99", "addresses": "#2a7a2a", "phones": "#b5321f"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}

# Which (pii_type, method, variant) overlay to draw at each hybrid layer.
HYBRID_RECIPE: dict[int, list[tuple[str, str, str]]] = {
    3:  [("addresses", "pronoun",       "v0_minimal")],
    12: [("names",     "multi_pronoun", "v1_multipronoun"),
         ("phones",    "pronoun",       "v0_minimal")],
}


def load_decoder(layer: int) -> np.ndarray:
    sae_id = f"blocks.{layer}.hook_resid_post/{SAE_L0}"
    sae = SAE.from_pretrained(release=SAE_RELEASE, sae_id=sae_id, device="cpu")
    return sae.W_dec.detach().float().cpu().numpy()


def load_probe(pii_type: str, method: str, variant: str, layer: int) -> dict:
    """Load the variant-tagged probe (variant != v1_rich) produced by sae_probe."""
    path = PROBE_DIR / f"probe_{pii_type}_{method}_{variant}_L{layer:02d}.pt"
    return torch.load(path, map_location="cpu", weights_only=False)


def plot_umap(layer: int, n_neighbors: int, min_dist: float, out_path: Path) -> None:
    w_dec = load_decoder(layer)
    d_sae = w_dec.shape[0]

    reducer = umap.UMAP(
        n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
        metric="cosine", random_state=0,
    )
    xy = reducer.fit_transform(w_dec)

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(xy[:, 0], xy[:, 1], s=3, c="lightgrey", alpha=0.5,
               linewidths=0, zorder=1)

    layer_overlays = HYBRID_RECIPE.get(layer, [])
    for pii_type, method, variant in layer_overlays:
        probe = load_probe(pii_type, method, variant, layer)
        ids = np.asarray(probe["top_feature_ids"], dtype=int)
        deltas = np.asarray(probe["deltas"], dtype=float)
        ax.scatter(
            xy[ids, 0], xy[ids, 1],
            s=90, c=COLOR_BY_PII[pii_type], marker=MARKER_BY_PII[pii_type],
            edgecolor="black", linewidth=0.6, alpha=0.95, zorder=3,
            label=f"{pii_type} / {method} / {variant}  (top-20)",
        )
        top3 = np.argsort(-np.abs(deltas))[:3]
        for i in top3:
            fid = int(ids[i])
            ax.annotate(
                f"#{fid}", xy=(xy[fid, 0], xy[fid, 1]),
                xytext=(5, 5), textcoords="offset points",
                fontsize=8, color=COLOR_BY_PII[pii_type],
                fontweight="bold", zorder=4,
            )

    hook_label = {3: "Hook #1 (dense-CAA, addresses)",
                  12: "Hook #2 (dense + SAE, names + phones)"}.get(layer, "")
    ax.set_title(f"SAE feature atlas (chanind topk-res, L{layer:02d}) — "
                 f"{hook_label}; M3 hybrid overlay ({d_sae:,} decoder rows)",
                 fontsize=11)
    ax.set_xlabel("UMAP-1"); ax.set_ylabel("UMAP-2")
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(loc="best", fontsize=9, framealpha=0.9)
    ax.grid(alpha=0.2)

    fig.tight_layout()
    add_interpretation(fig, caption_for(out_path.name))
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    print(f"  wrote {out_path.relative_to(ROOT)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", type=int, nargs="+", default=[3, 12])
    ap.add_argument("--neighbors", type=int, default=15)
    ap.add_argument("--min-dist", type=float, default=0.1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for layer in args.layers:
        out_path = OUT_DIR / f"hybrid_umap_L{layer:02d}.png"
        plot_umap(layer, args.neighbors, args.min_dist, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
