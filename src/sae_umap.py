"""UMAP of chanind SAE decoder features with privacy-feature overlay.

Per layer l ∈ {0, 3, 8, 12}, project the 16384 SAE decoder rows to 2D via UMAP,
draw all features as grey background dots, then overlay the top-20 features per
PII type (pronoun anonymisation) — identified by `src/sae_probe.py` and cached
to `results/sae_probe/probe_{pii_type}_pronoun_L{l:02d}.pt`.

Layer choice:
- L00 — shallowest SAE layer; establishes a representational baseline.
- L03 — Hook #1 in the M3 hybrid recipe (addresses dense-CAA).
- L08 — mid-stack; one of the two layers the existing sae_disentanglement
  report is built on.
- L12 — Hook #2 (SAE-assisted names + phones steering).

Hypothesis under test: do the top privacy features for names/addresses/phones
cluster together (single privacy concept) or split into three sub-clusters by
PII type (the sae_disentanglement finding that top-10 cell overlap is near
zero predicts split)?

Usage:
    python src/sae_umap.py                         # default layers 0 3 8 12
    python src/sae_umap.py --layers 0 3 8 12
    python src/sae_umap.py --layers 3 --neighbors 15 --min-dist 0.1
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
PII_TYPES = ("names", "addresses", "phones")
COLOR_BY_PII = {"names": "#1f4e99", "addresses": "#2a7a2a", "phones": "#b5321f"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}


def load_decoder(layer: int) -> np.ndarray:
    """Return the SAE decoder matrix W_dec of shape (d_sae, d_model)."""
    sae_id = f"blocks.{layer}.hook_resid_post/{SAE_L0}"
    sae = SAE.from_pretrained(release=SAE_RELEASE, sae_id=sae_id, device="cpu")
    # sae-lens stores W_dec as (d_sae, d_model)
    w_dec = sae.W_dec.detach().float().cpu().numpy()
    return w_dec


def load_probe(pii_type: str, layer: int) -> dict:
    path = PROBE_DIR / f"probe_{pii_type}_pronoun_L{layer:02d}.pt"
    return torch.load(path, map_location="cpu", weights_only=False)


def plot_umap(layer: int, n_neighbors: int, min_dist: float, out_path: Path) -> None:
    w_dec = load_decoder(layer)
    d_sae = w_dec.shape[0]

    reducer = umap.UMAP(
        n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
        metric="cosine", random_state=0,
    )
    xy = reducer.fit_transform(w_dec)

    probes = {p: load_probe(p, layer) for p in PII_TYPES}

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(xy[:, 0], xy[:, 1], s=3, c="lightgrey", alpha=0.5, linewidths=0, zorder=1)

    for pii_type in PII_TYPES:
        probe = probes[pii_type]
        ids = np.asarray(probe["top_feature_ids"], dtype=int)
        deltas = np.asarray(probe["deltas"], dtype=float)
        ax.scatter(
            xy[ids, 0], xy[ids, 1],
            s=90, c=COLOR_BY_PII[pii_type], marker=MARKER_BY_PII[pii_type],
            edgecolor="black", linewidth=0.6, alpha=0.95, zorder=3,
            label=f"{pii_type} (top-20)",
        )
        # Annotate the 3 highest-|δ| features for readability
        top3 = np.argsort(-np.abs(deltas))[:3]
        for i in top3:
            fid = int(ids[i])
            ax.annotate(
                f"#{fid}", xy=(xy[fid, 0], xy[fid, 1]),
                xytext=(5, 5), textcoords="offset points",
                fontsize=8, color=COLOR_BY_PII[pii_type],
                fontweight="bold", zorder=4,
            )

    ax.set_title(f"SAE feature atlas (chanind topk-res, L{layer:02d}) — "
                 f"{d_sae:,} decoder rows, privacy-feature overlay",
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
    ap.add_argument("--layers", type=int, nargs="+", default=[0, 3, 8, 12])
    ap.add_argument("--neighbors", type=int, default=15)
    ap.add_argument("--min-dist", type=float, default=0.1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for layer in args.layers:
        out_path = OUT_DIR / f"sae_umap_L{layer:02d}.png"
        plot_umap(layer, args.neighbors, args.min_dist, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
