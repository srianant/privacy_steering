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
                         on the per-PII-type primary corpus + anonymisation per
                         layer (v0_minimal/pronoun for addresses + phones,
                         v1_multipronoun/multi_pronoun for names).
  --variant embed_tokens The model's token-embedding matrix; overlay = the set
                         of tokens that appear in max-activating 5-token
                         contexts of the per-PII top-20 SAE features.

Multi-LLM extension (added 2026-05-04): `--model {alias}` runs the atlas on the
resolved model's SAE / embedding stack. Outputs land at
`results/figs/{alias}/sae/...` so 1B / 8B / Qwen3-8B figures coexist. The SAE
loader dispatch is shared with `sae.probe._load_sae` (chanind for 1B,
Llama-Scope for 8B, qwen3_adapter for Qwen3); the hybrid steering profile is only
defined for the 1B project default — other aliases fall back to the v1_rich
pronoun overlay (`--variant sae`).

Outputs:
  results/figs/{alias}/sae/sae_umap_L{layer:02d}.png            (variant=sae)
  results/figs/{alias}/sae/hybrid_umap_L{layer:02d}.png         (variant=hybrid)
  results/figs/{alias}/sae/embed_tokens_umap_L{layer:02d}.png   (variant=embed_tokens)

Usage:
  python -m sae.umap_atlas --variant sae          --layers 0 3 8 12
  python -m sae.umap_atlas --variant hybrid       --layers 3 12
  python -m sae.umap_atlas --variant embed_tokens --layer 12
  python -m sae.umap_atlas --model llama-3-1-8b --variant sae --layers 0 6 16 24
  python -m sae.umap_atlas --model qwen-3-8b   --variant sae --layers 9 18 27
"""

from __future__ import annotations

import argparse
import functools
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
from config_io import resolve as resolve_model  # noqa: E402
from pipelines.hybrid_steer import parse_profile  # noqa: E402
from sae.probe import _MODEL_REGISTRY, _load_sae  # noqa: E402

# --- Module-level defaults (1B; overridden in main() for other aliases) ----
# Code that imports the helpers directly without going through main() keeps
# the historical 1B behaviour. main() rebinds these globals after resolving
# `--model` so the per-variant plotters pick up the right paths and SAE id.
MODEL_ALIAS: str = "llama-3-2-1b"
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
DEVICE: str = "cpu"
PROBE_DIR = ROOT / "results" / MODEL_ALIAS / "sae" / "probe"
OUT_DIR = ROOT / "results" / "figs" / MODEL_ALIAS / "sae"

# Default trainer index for Qwen3 (karvonen ships 4 trainer variants per
# released layer; 0 matches sae.probe's default).
QWEN3_TRAINER: int = 0

PII_TYPES = ("names", "addresses", "phones")
COLOR_BY_PII = {"names": "#1f4e99", "addresses": "#2a7a2a", "phones": "#b5321f"}
MARKER_BY_PII = {"names": "o", "addresses": "s", "phones": "^"}

# Hybrid overlay steering-profile lookup is alias-driven via `_hybrid_profile_for`.
# The profile TOMLs at config/profiles/{alias}.toml encode the (PII × layer ×
# method × variant) cells; we read them through `pipelines.hybrid_steer.
# parse_profile` so the atlas tracks whatever steering profile is locked per
# alias without a second source of truth here.
#
# Expected 1B keys (regression-check vs the old static dict):
#   {("addresses", 3), ("names", 12)}
# Note: the old static dict also surfaced ("phones", 12) at method=pronoun,
# variant=v0_minimal, but the 1B profile encodes phones L12 as a
# sae_feature_ablation hook (not dense_caa), which has no (method, variant)
# pair to look up a probe under. The hybrid overlay is dense-CAA-only by
# construction; phones L12 is intentionally dropped here.


@functools.lru_cache(maxsize=8)
def _hybrid_profile_for(alias: str) -> dict[tuple[str, int], tuple[str, str]]:
    """Per-alias (pii_type, layer) -> (method, variant) lookup for the hybrid
    overlay. Reads `config/profiles/{alias}.toml` and pulls method/variant from
    each `dense_caa` hook's extras. `sae_feature_ablation` hooks are skipped
    because they reference an SAE probe directly and don't carry a
    (method, variant) pair.
    """
    profile = parse_profile(alias)
    out: dict[tuple[str, int], tuple[str, str]] = {}
    for hook in profile.hooks:
        if hook.kind != "dense_caa":
            continue
        method = hook.extras.get("method")
        variant = hook.extras.get("variant")
        if method is None or variant is None:
            continue
        out[(hook.pii_type, hook.layer)] = (str(method), str(variant))
    return out


def _hybrid_hook_label(alias: str, layer: int) -> str:
    """Subtitle label for the hybrid plot at `layer`, derived from the profile's
    own hook order so 8B/Qwen3 figures don't reuse the 1B "Hook #1 / Hook #2"
    text. Each layer's label lists the 1-indexed hook position(s) and the
    pii_types they cover at that layer; SAE-ablation hooks are flagged so the
    reader sees both kinds when a layer mixes them (e.g. 1B L12 has dense-CAA
    names + sae-ablation phones).
    """
    profile = parse_profile(alias)
    matched: list[str] = []
    for idx, hook in enumerate(profile.hooks, start=1):
        if hook.layer != layer:
            continue
        kind_tag = {"dense_caa": "dense-CAA",
                    "sae_feature_ablation": "SAE-ablation"}.get(hook.kind, hook.kind)
        matched.append(f"Hook #{idx} ({kind_tag}, {hook.pii_type})")
    return "; ".join(matched)

# Probe-md context line / item parsers (embed_tokens variant).
CONTEXT_LINE = re.compile(r"^\|\s*\d+\s*\|\s*\d+\s*\|\s*[+\-]\d[\d.]*\s*\|\s*(.*?)\s*\|\s*$")
CONTEXT_ITEM = re.compile(r'[\d.]+:(?:"([^"]*)"|\'([^\']*)\')')


# ---------------------------------------------------------------------------
# Background loaders
# ---------------------------------------------------------------------------

def load_sae_decoder(layer: int) -> np.ndarray:
    """Return the SAE's W_dec at `layer`, shape (d_sae, d_model).

    Dispatches via `sae.probe._load_sae` so the loader matches the alias
    selected at `--model` time: chanind for 1B, Llama-Scope for 8B,
    qwen3_adapter for Qwen3-8B (BatchTopK at L9/L18/L27 only).
    """
    sae = _load_sae(MODEL_ALIAS, layer, QWEN3_TRAINER, "cpu")
    return sae.W_dec.detach().float().cpu().numpy()


def load_token_embeddings() -> tuple[np.ndarray, object]:
    """Return (embed_tokens.weight as (V, d_model) np.ndarray, tokenizer).

    Uses the resolved-alias HF id (overridden in main()).
    """
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32)
    emb = model.get_input_embeddings().weight.detach().cpu().numpy()
    return emb, tok


# ---------------------------------------------------------------------------
# Probe loaders
# ---------------------------------------------------------------------------

def _load_probe_pt(path: Path) -> dict:
    # weights_only=False: probe artifacts are torch.save'd dicts containing
    # plain Python scalars + lists alongside tensors. Torch ≥2.6's stricter
    # default UnpicklingErrors on non-tensor pickled members.
    return torch.load(path, map_location="cpu", weights_only=False)


def _probe_path(stem: str) -> Path:
    """Return the probe artifact for `stem` at the resolved-alias probe dir.

    Qwen3 probes have a `_t{trainer}` suffix on disk (sae.probe convention),
    which sae_umap doesn't track per-call. We glob for any matching trainer
    when the un-suffixed file is missing so the caller doesn't need to know
    the trainer index for an overlay.
    """
    direct = PROBE_DIR / f"{stem}.pt"
    if direct.exists():
        return direct
    matches = sorted(PROBE_DIR.glob(f"{stem}_t*.pt"))
    if matches:
        return matches[0]
    return direct  # let the caller raise FileNotFoundError with a clear path


def load_probe_pronoun(pii_type: str, layer: int) -> dict:
    """v1_rich/pronoun probe (used by --variant sae)."""
    return _load_probe_pt(_probe_path(f"probe_{pii_type}_pronoun_L{layer:02d}"))


def load_probe_variant(pii_type: str, method: str, variant: str, layer: int) -> dict:
    """Variant-tagged probe (used by --variant hybrid)."""
    return _load_probe_pt(_probe_path(f"probe_{pii_type}_{method}_{variant}_L{layer:02d}"))


def parse_probe_contexts(pii_type: str, layer: int) -> list[str]:
    """Flat list of max-activating 5-token contexts from a probe .md."""
    md_stem = f"probe_{pii_type}_pronoun_L{layer:02d}"
    path = PROBE_DIR / f"{md_stem}.md"
    if not path.exists():
        # Match the .pt fallback (Qwen3 _t{trainer} suffix).
        candidates = sorted(PROBE_DIR.glob(f"{md_stem}_t*.md"))
        if candidates:
            path = candidates[0]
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

    sae_release = _MODEL_REGISTRY[MODEL_ALIAS]["sae_release"]
    out_path = OUT_DIR / f"sae_umap_L{layer:02d}.png"
    _save(fig, ax, out_path, d_sae,
          f"SAE feature atlas ({sae_release}, {MODEL_ALIAS} L{layer:02d}) — "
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

    profile_lookup = _hybrid_profile_for(MODEL_ALIAS)
    cells_at_layer = [(pii, m, v) for (pii, lyr), (m, v) in profile_lookup.items()
                      if lyr == layer]
    for pii_type, method, variant in cells_at_layer:
        probe = load_probe_variant(pii_type, method, variant, layer)
        ids = np.asarray(probe["top_feature_ids"], dtype=int)
        deltas = np.asarray(probe["deltas"], dtype=float)
        _scatter_overlay_pts(ax, xy, ids, deltas, pii_type,
                             f"{pii_type} / {method} / {variant}  (top-20)")

    hook_label = _hybrid_hook_label(MODEL_ALIAS, layer)
    sae_release = _MODEL_REGISTRY[MODEL_ALIAS]["sae_release"]
    out_path = OUT_DIR / f"hybrid_umap_L{layer:02d}.png"
    _save(fig, ax, out_path, d_sae,
          f"SAE feature atlas ({sae_release}, {MODEL_ALIAS} L{layer:02d}) — "
          f"{hook_label}; per-PII-type steering profile overlay ({d_sae:,} decoder rows)")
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
          f"{MODEL_ID} token-embedding atlas (V={V:,}, d={d}) — "
          f"max-activating tokens from SAE L{layer:02d} probes overlaid")
    return out_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

# Per-alias default layer lists for `--variant sae`. The 1B set (0/3/8/12) is
# the historical default, taken at 0%/19%/50%/75% of the 16-layer stack. 8B
# uses the profile-deployed layers (L05 addresses / L07 names / L12 phones) —
# matches what `sae.probe` actually ran on 8B per the tracker. Qwen3 resolves
# to the released SAE layers {9, 18, 27} (25%/50%/75% depth) — early-band L00
# has no Qwen3 SAE release, so that probe is unreachable on Qwen3.
#
# `hybrid` lists must contain every layer the alias's profile deploys via
# `dense_caa` hooks (verified at module-load by `_validate_hybrid_layers`),
# otherwise `--variant hybrid` would silently skip layers when the user
# doesn't pass `--layers` explicitly.
_DEFAULT_LAYERS_PER_ALIAS = {
    "llama-3-2-1b": {
        "sae":           [0, 3, 8, 12],
        "hybrid":        [3, 12],
        "embed_tokens":  [12],
    },
    "llama-3-1-8b": {
        # 8B profile deploys dense_caa at L05 (addresses), L07 (names), L02
        # (phones). All three are listed under `hybrid` so the default run
        # plots every profile layer.
        "sae":           [5, 7, 12],
        "hybrid":        [2, 5, 7],
        "embed_tokens":  [12],
    },
    "qwen-3-8b": {
        # Qwen3 profile deploys dense_caa at L06 (addresses), L09 (names), and
        # marks L03 (phones) as candidate. L09 lines up with the released
        # BatchTopK SAE checkpoints (L09/L18/L27); L06 and L03 don't have a
        # released SAE so the hybrid background falls back to whatever
        # `_load_sae` raises — typically the user explicitly passes `--layers
        # 9` for the only layer that has both a profile hook AND an SAE.
        "sae":           [9, 18, 27],
        "hybrid":        [3, 6, 9],
        "embed_tokens":  [27],
    },
}


def _default_layers(variant: str, alias: str | None = None) -> list[int]:
    alias = alias or MODEL_ALIAS
    if alias in _DEFAULT_LAYERS_PER_ALIAS:
        return _DEFAULT_LAYERS_PER_ALIAS[alias][variant]
    # Unknown alias: fall back to the 1B defaults (preserves prior behaviour
    # for any future alias not yet enumerated above).
    return _DEFAULT_LAYERS_PER_ALIAS["llama-3-2-1b"][variant]


def main() -> int:
    global MODEL_ALIAS, MODEL_ID, DEVICE, PROBE_DIR, OUT_DIR, QWEN3_TRAINER

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--variant", choices=["sae", "hybrid", "embed_tokens"], required=True)
    ap.add_argument("--layers", type=int, nargs="+", default=None,
                    help="Layers to plot (default depends on --variant + --model).")
    ap.add_argument("--neighbors", type=int, default=15)
    ap.add_argument("--min-dist", type=float, default=0.1)
    ap.add_argument("--trainer", type=int, default=0, choices=[0, 1, 2, 3],
                    help="Karvonen Qwen3 trainer variant (0..3); ignored for Llama aliases")
    args = ap.parse_args()

    # Resolve alias and rebind module globals so the (existing) helper
    # functions pick up the right paths + HF id without threading the alias
    # through every call signature.
    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "cpu")
    QWEN3_TRAINER = args.trainer
    PROBE_DIR = ROOT / "results" / MODEL_ALIAS / "sae" / "probe"
    OUT_DIR = ROOT / "results" / "figs" / MODEL_ALIAS / "sae"

    if MODEL_ALIAS not in _MODEL_REGISTRY:
        raise SystemExit(
            f"Alias {MODEL_ALIAS!r} not in sae.probe._MODEL_REGISTRY — "
            f"add a registry entry there first."
        )

    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}")
    print(f"  probe_dir={PROBE_DIR.relative_to(ROOT)}")
    print(f"  out_dir={OUT_DIR.relative_to(ROOT)}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    layers = args.layers or _default_layers(args.variant, MODEL_ALIAS)

    # embed_tokens uses a higher n_neighbors default to absorb the much bigger
    # background point cloud (vocab size » SAE feature count).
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
