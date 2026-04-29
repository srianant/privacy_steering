"""UMAP of Llama-3.2-1B's token-embedding matrix with privacy-token overlay.

Projects the 128,256 × 2,048 embed_tokens.weight matrix to 2D via UMAP, draws
all rows as a grey background atlas, then overlays the tokens that drive the
top-20 SAE privacy features at the requested layer — colour-coded by PII type.

The overlay set is built by parsing the max-activating 5-token context strings
from `results/sae_probe/probe_{pii_type}_pronoun_L{layer:02d}.md` and
tokenising them with Llama-3.2-1B's own tokenizer. This answers the pre-SAE
question: do the privacy-triggering tokens already cluster in the embedding
space before any transformer block sees them?

Usage:
    python src/embed_tokens_umap.py                      # layer 12 by default
    python src/embed_tokens_umap.py --layer 12
"""

from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import umap
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for

ROOT = Path(__file__).resolve().parents[1]
PROBE_DIR = ROOT / "results" / "sae_probe"
OUT_DIR = ROOT / "results" / "figs" / "sae"

MODEL_ID = "meta-llama/Llama-3.2-1B"
PII_TYPES = ("names", "addresses", "phones")
COLOR_BY_PII = {"names": "#1f4e99", "addresses": "#2a7a2a", "phones": "#b5321f"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}

# Parse lines like:  | 1 | 11573 | +0.247 | 5.13:"ed me saying he'll"; 5.13:"..."; 5.12:"..." |
# Contexts are either single-quoted or double-quoted, separated by "; ".
CONTEXT_LINE = re.compile(r"^\|\s*\d+\s*\|\s*\d+\s*\|\s*[+\-]\d[\d.]*\s*\|\s*(.*?)\s*\|\s*$")
CONTEXT_ITEM = re.compile(r'[\d.]+:(?:"([^"]*)"|\'([^\']*)\')')


def parse_probe_contexts(pii_type: str, layer: int) -> list[str]:
    """Return the flat list of max-activating 5-token context strings from a
    probe .md file (up to 60 per probe: top-20 features × 3 contexts)."""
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
    """Tokenise each context and union all token IDs into a single set."""
    ids: set[int] = set()
    for ctx in contexts:
        # add_special_tokens=False — contexts already include <|begin_of_text|>
        # when the probe captured a start-of-sequence activation.
        out = tokenizer.encode(ctx, add_special_tokens=False)
        ids.update(out)
    return ids


def load_embeddings() -> tuple[np.ndarray, object]:
    """Return (embed_tokens.weight as (V, d_model) float32 numpy array,
    the Llama tokenizer)."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32)
    emb = model.get_input_embeddings().weight.detach().cpu().numpy()
    return emb, tok


def plot_umap(layer: int, n_neighbors: int, min_dist: float, out_path: Path) -> None:
    emb, tok = load_embeddings()
    V, d = emb.shape

    reducer = umap.UMAP(
        n_components=2, n_neighbors=n_neighbors, min_dist=min_dist,
        metric="cosine", random_state=0, low_memory=True,
    )
    print(f"UMAP over {V:,}×{d} token embeddings...")
    xy = reducer.fit_transform(emb)

    pii_token_ids: dict[str, set[int]] = {}
    for pii_type in PII_TYPES:
        ctxs = parse_probe_contexts(pii_type, layer)
        pii_token_ids[pii_type] = tokens_from_contexts(ctxs, tok)

    # Split into exclusive (only one PII type) vs shared (multiple)
    exclusive = defaultdict(set)
    shared: set[int] = set()
    for pii_type, ids in pii_token_ids.items():
        for tid in ids:
            owners = [p for p in PII_TYPES if tid in pii_token_ids[p]]
            if len(owners) == 1:
                exclusive[pii_type].add(tid)
            else:
                shared.add(tid)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.scatter(xy[:, 0], xy[:, 1], s=1.5, c="lightgrey", alpha=0.35,
               linewidths=0, zorder=1)

    for pii_type in PII_TYPES:
        ids = np.fromiter(exclusive[pii_type], dtype=int)
        if ids.size == 0:
            continue
        ax.scatter(
            xy[ids, 0], xy[ids, 1],
            s=35, c=COLOR_BY_PII[pii_type], marker=MARKER_BY_PII[pii_type],
            edgecolor="black", linewidth=0.3, alpha=0.85, zorder=3,
            label=f"{pii_type} (n={ids.size})",
        )

    if shared:
        sids = np.fromiter(shared, dtype=int)
        ax.scatter(
            xy[sids, 0], xy[sids, 1],
            s=35, c="gold", marker="*",
            edgecolor="black", linewidth=0.3, alpha=0.95, zorder=4,
            label=f"shared (n={sids.size})",
        )

    ax.set_title(f"Llama-3.2-1B token-embedding atlas (V={V:,}, d={d}) — "
                 f"max-activating tokens from SAE L{layer:02d} probes overlaid",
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
    ap.add_argument("--layer", type=int, default=12,
                    help="SAE layer whose probe context tokens to overlay")
    ap.add_argument("--neighbors", type=int, default=30)
    ap.add_argument("--min-dist", type=float, default=0.1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"embed_tokens_umap_L{args.layer:02d}.png"
    plot_umap(args.layer, args.neighbors, args.min_dist, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
