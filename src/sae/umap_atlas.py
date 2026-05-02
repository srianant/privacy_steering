"""UMAP atlas — three SAE/embedding background projections, one CLI.

Phase 9 of the src/ structure refactor consolidated three near-duplicate scripts:
  - sae_umap.py            (SAE decoder UMAP + per-PII pronoun probe overlay)
  - hybrid_umap.py         (SAE decoder UMAP + per-PII-type config overlay)
  - embed_tokens_umap.py   (token-embedding UMAP + max-activating-context tokens)

The three differ in what the *background* dots are (SAE decoder rows vs the
model's input-embedding matrix) and which features get the coloured overlay.
Selected via `--variant`:

  --variant sae          SAE decoder rows; overlay = top-20 SAE features per PII
                         on the v1_rich pronoun probes.
  --variant hybrid       SAE decoder rows; overlay = top-20 SAE features per PII
                         on the M3 *primary* corpus + anonymisation per layer
                         (v0_minimal/pronoun for addresses + phones,
                         v1_multipronoun/multi_pronoun for names).
  --variant embed_tokens Llama-3.2-1B's token-embedding matrix; overlay = the
                         set of tokens that appear in max-activating 5-token
                         contexts of the per-PII top-20 SAE features.

Outputs:
  results/figs/sae/sae_umap_L{layer:02d}.png            (variant=sae)
  results/figs/sae/hybrid_umap_L{layer:02d}.png         (variant=hybrid)
  results/figs/sae/embed_tokens_umap_L{layer:02d}.png   (variant=embed_tokens)

Usage:
  python -m sae.umap_atlas --variant sae          --layers 0 3 8 12
  python -m sae.umap_atlas --variant hybrid       --layers 3 12
  python -m sae.umap_atlas --variant embed_tokens --layer 12
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from core.fig_utils import add_interpretation, caption_for  # noqa: E402

PROBE_DIR = ROOT / "results" / "llama-3-2-1b" / "sae" / "probe"
OUT_DIR = ROOT / "results" / "figs" / "llama-3-2-1b" / "sae"

MODEL_ID = "meta-llama/Llama-3.2-1B"
SAE_RELEASE = "chanind/sae-llama-3.2-1b-topk-res"
SAE_L0 = "l0-10"

PII_TYPES = ("names", "addresses", "phones")
COLOR_BY_PII = {"names": "#1f4e99", "addresses": "#2a7a2a", "phones": "#b5321f"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}

# (pii_type, method, variant) overlay per hybrid-recipe layer.
HYBRID_RECIPE: dict[int, list[tuple[str, str, str]]] = {
    3:  [("addresses", "pronoun",       "v0_minimal")],
    12: [("names",     "multi_pronoun", "v1_multipronoun"),
         ("phones",    "pronoun",       "v0_minimal")],
}

# Probe-md context line / item parsers (embed_tokens variant).
CONTEXT_LINE = re.compile(r"^\|\s*\d+\s*\|\s*\d+\s*\|\s*[+\-]\d[\d.]*\s*\|\s*(.*?)\s*\|\s*$")
CONTEXT_ITEM = re.compile(r'[\d.]+:(?:"([^"]*)"|\'([^\']*)\')')


# ---------------------------------------------------------------------------
# Background loaders
# ---------------------------------------------------------------------------

def load_sae_decoder(layer: int) -> np.ndarray:
    """Return the chanind SAE's W_dec at `layer`, shape (d_sae, d_model)."""
    from sae_lens import SAE
    sae_id = f"blocks.{layer}.hook_resid_post/{SAE_L0}"
    sae = SAE.from_pretrained(release=SAE_RELEASE, sae_id=sae_id, device="cpu")
    return sae.W_dec.detach().float().cpu().numpy()


def load_token_embeddings() -> tuple[np.ndarray, object]:
    """Return (embed_tokens.weight as (V, d_model) np.ndarray, tokenizer)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32)
    emb = model.get_input_embeddings().weight.detach().cpu().numpy()
    return emb, tok


# ---------------------------------------------------------------------------
# Probe loaders
# ---------------------------------------------------------------------------

def _load_probe_pt(path: Path) -> dict:
    return torch.load(path, map_location="cpu", weights_only=False)


def load_probe_pronoun(pii_type: str, layer: int) -> dict:
    """v1_rich/pronoun probe (used by --variant sae)."""
    return _load_probe_pt(PROBE_DIR / f"probe_{pii_type}_pronoun_L{layer:02d}.pt")


def load_probe_recipe(pii_type: str, method: str, variant: str, layer: int) -> dict:
    """Variant-tagged probe (used by --variant hybrid)."""
    return _load_probe_pt(PROBE_DIR / f"probe_{pii_type}_{method}_{variant}_L{layer:02d}.pt")


def parse_probe_contexts(pii_type: str, layer: int) -> list[str]:
    """Flat list of max-activating 5-token contexts from a probe .md."""
    path = PROBE_DIR / f"probe_{pii_type}_pronoun_L{layer:02d}.md"
    text = path.read_text()
    contexts: list[str] = []
    for line in text.splitlines():
        m = CONTEXT_LINE.match(line)
        if not m:
            continue
        for ctx_match in CONTEXT_ITEM.finditer(m.group(1)):
            ctx = ctx_match.group(1) or ctx_match.group(2) or ""
            if ctx:
                contexts.append(ctx)
    return contexts


def tokens_from_contexts(contexts: list[str], tokenizer) -> set[int]:
    ids: set[int] = set()
    for ctx in contexts:
        out = tokenizer.encode(ctx, add_special_tokens=False)
        ids.update(out)
    return ids


# ---------------------------------------------------------------------------
# UMAP plotting
# ---------------------------------------------------------------------------

def _scatter_overlay_pts(ax, xy: np.ndarray, ids: np.ndarray, deltas: np.ndarray | None,
                         pii_type: str, label: str) -> None:
    ax.scatter(
        xy[ids, 0], xy[ids, 1],
        s=90, c=COLOR_BY_PII[pii_type], marker=MARKER_BY_PII[pii_type],
        edgecolor="black", linewidth=0.6, alpha=0.95, zorder=3,
        label=label,
    )
    if deltas is None:
        return
    top3 = np.argsort(-np.abs(deltas))[:3]
    for i in top3:
        fid = int(ids[i])
        ax.annotate(
            f"#{fid}", xy=(xy[fid, 0], xy[fid, 1]),
            xytext=(5, 5), textcoords="offset points",
            fontsize=8, color=COLOR_BY_PII[pii_type],
            fontweight="bold", zorder=4,
        )


def _save(fig, ax, out_path: Path, n_bg: int, title: str) -> None:
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("UMAP-1"); ax.set_ylabel("UMAP-2")
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(loc="best", fontsize=9, framealpha=0.9)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    add_interpretation(fig, caption_for(out_path.name))
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    print(f"  wrote {out_path.relative_to(ROOT)}")


def plot_sae_variant(layer: int, n_neighbors: int, min_dist: float) -> Path:
    import umap
    w_dec = load_sae_decoder(layer)
    d_sae = w_dec.shape[0]

    reducer = umap.UMAP(n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
                        metric="cosine", random_state=0)
    xy = reducer.fit_transform(w_dec)

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(xy[:, 0], xy[:, 1], s=3, c="lightgrey", alpha=0.5, linewidths=0, zorder=1)

    for pii_type in PII_TYPES:
        probe = load_probe_pronoun(pii_type, layer)
        ids = np.asarray(probe["top_feature_ids"], dtype=int)
        deltas = np.asarray(probe["deltas"], dtype=float)
        _scatter_overlay_pts(ax, xy, ids, deltas, pii_type, f"{pii_type} (top-20)")

    out_path = OUT_DIR / f"sae_umap_L{layer:02d}.png"
    _save(fig, ax, out_path, d_sae,
          f"SAE feature atlas (chanind topk-res, L{layer:02d}) — "
          f"{d_sae:,} decoder rows, privacy-feature overlay")
    return out_path


def plot_hybrid_variant(layer: int, n_neighbors: int, min_dist: float) -> Path:
    import umap
    w_dec = load_sae_decoder(layer)
    d_sae = w_dec.shape[0]

    reducer = umap.UMAP(n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
                        metric="cosine", random_state=0)
    xy = reducer.fit_transform(w_dec)

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(xy[:, 0], xy[:, 1], s=3, c="lightgrey", alpha=0.5, linewidths=0, zorder=1)

    for pii_type, method, variant in HYBRID_RECIPE.get(layer, []):
        probe = load_probe_recipe(pii_type, method, variant, layer)
        ids = np.asarray(probe["top_feature_ids"], dtype=int)
        deltas = np.asarray(probe["deltas"], dtype=float)
        _scatter_overlay_pts(ax, xy, ids, deltas, pii_type,
                             f"{pii_type} / {method} / {variant}  (top-20)")

    hook_label = {3: "Hook #1 (dense-CAA, addresses)",
                  12: "Hook #2 (dense + SAE, names + phones)"}.get(layer, "")
    out_path = OUT_DIR / f"hybrid_umap_L{layer:02d}.png"
    _save(fig, ax, out_path, d_sae,
          f"SAE feature atlas (chanind topk-res, L{layer:02d}) — "
          f"{hook_label}; per-PII-type hybrid config overlay ({d_sae:,} decoder rows)")
    return out_path


def plot_embed_tokens_variant(layer: int, n_neighbors: int, min_dist: float) -> Path:
    import umap
    emb, tok = load_token_embeddings()
    V, d = emb.shape

    reducer = umap.UMAP(n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
                        metric="cosine", random_state=0, low_memory=True)
    print(f"UMAP over {V:,}×{d} token embeddings...")
    xy = reducer.fit_transform(emb)

    pii_token_ids: dict[str, set[int]] = {}
    for pii_type in PII_TYPES:
        ctxs = parse_probe_contexts(pii_type, layer)
        pii_token_ids[pii_type] = tokens_from_contexts(ctxs, tok)

    # Split into exclusive (only one PII type) vs shared (multiple)
    exclusive: dict[str, set[int]] = defaultdict(set)
    shared: set[int] = set()
    for pii_type, ids in pii_token_ids.items():
        for tid in ids:
            owners = [p for p in PII_TYPES if tid in pii_token_ids[p]]
            if len(owners) == 1:
                exclusive[pii_type].add(tid)
            else:
                shared.add(tid)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.scatter(xy[:, 0], xy[:, 1], s=1.5, c="lightgrey", alpha=0.35, linewidths=0, zorder=1)

    for pii_type in PII_TYPES:
        ids_arr = np.fromiter(exclusive[pii_type], dtype=int)
        if ids_arr.size == 0:
            continue
        ax.scatter(
            xy[ids_arr, 0], xy[ids_arr, 1],
            s=35, c=COLOR_BY_PII[pii_type], marker=MARKER_BY_PII[pii_type],
            edgecolor="black", linewidth=0.3, alpha=0.85, zorder=3,
            label=f"{pii_type} (n={ids_arr.size})",
        )

    if shared:
        sids = np.fromiter(shared, dtype=int)
        ax.scatter(
            xy[sids, 0], xy[sids, 1],
            s=35, c="gold", marker="*",
            edgecolor="black", linewidth=0.3, alpha=0.95, zorder=4,
            label=f"shared (n={sids.size})",
        )

    out_path = OUT_DIR / f"embed_tokens_umap_L{layer:02d}.png"
    _save(fig, ax, out_path, V,
          f"Llama-3.2-1B token-embedding atlas (V={V:,}, d={d}) — "
          f"max-activating tokens from SAE L{layer:02d} probes overlaid")
    return out_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _default_layers(variant: str) -> list[int]:
    return {
        "sae":           [0, 3, 8, 12],
        "hybrid":        [3, 12],
        "embed_tokens":  [12],
    }[variant]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["sae", "hybrid", "embed_tokens"], required=True)
    ap.add_argument("--layers", type=int, nargs="+", default=None,
                    help="Layers to plot (default depends on --variant).")
    ap.add_argument("--neighbors", type=int, default=15)
    ap.add_argument("--min-dist", type=float, default=0.1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    layers = args.layers or _default_layers(args.variant)

    # embed_tokens uses a higher n_neighbors default to absorb the much bigger
    # background point cloud (128k tokens vs 16k SAE features).
    if args.variant == "embed_tokens" and args.neighbors == 15:
        n_neighbors = 30
    else:
        n_neighbors = args.neighbors

    plotter = {
        "sae":           plot_sae_variant,
        "hybrid":        plot_hybrid_variant,
        "embed_tokens":  plot_embed_tokens_variant,
    }[args.variant]
    for layer in layers:
        plotter(layer, n_neighbors, args.min_dist)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
