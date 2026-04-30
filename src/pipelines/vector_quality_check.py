"""Vector quality check — consolidated diagnostic + M3-recipe pipeline.

Phase 7 of the src/ structure refactor consolidated two predecessor scripts:
  - diagnostics.py        (1-/2-/3-way variant audit on M1–M6 metrics)
  - diagnostics_m3.py     (M2-uniform-L12 vs M3-per-PII-recipe head-to-head)

Two CLI modes:
  full        — per-variant M1–M6 + pairwise M2 cosine across `--variants`.
                Default variants = v0_minimal,v1_rich,v2_noisy (the canonical
                triple-diagnostic scope from the M2 corpus audit).
  m3-recipe   — head-to-head M2-headline (uniform L12) vs M3-primary
                (per-PII recipe) including OOD drop rate. Currently 1B-only:
                the M3_PRIMARY layer choices (names L12, addresses L03,
                phones L14) come from the 1B layer sweep. Phase 8 introduces
                config/recipes/{alias}.toml so this can go multi-model.

Outputs:
  results/vector_quality_check__{alias}__full.md             (canonical 3-way)
  results/vector_quality_check__{alias}__full__{variants}.md (subset runs)
  results/vector_quality_check__{alias}__m3-recipe.md
  results/figs/vector_quality_check/*.png

Activation + vector caches:
  vectors/_activation_cache/priv__...__{variant}{__alias?}__mean.pt
  vectors/privacy/{pii}/pii_varying__{method}__{variant}{__alias?}/layer_LL_norm.pt
  Default-alias paths have no `__{alias}` suffix (preserves existing 1B layout).

Usage:
  python -m pipelines.vector_quality_check --mode full
  python -m pipelines.vector_quality_check --mode full --variants v1_rich
  python -m pipelines.vector_quality_check --mode m3-recipe
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model, vec_bucket_suffix  # noqa: E402
from core.activations import forward_batch  # noqa: E402
from core.fig_utils import add_interpretation, caption_for  # noqa: E402
from core.hooks import steered_generate  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from data.corpora import collect_prompts  # noqa: E402
from metrics.m1_alignment import alignment, cos_v1_v2, uniformity  # noqa: E402
from metrics.m3_mmd import mmd_rbf  # noqa: E402
from metrics.m4_sslmem import ssl_mem  # noqa: E402
from metrics.m5_spearman import bm25_cosine_spearman  # noqa: E402
from metrics.m6_logit_lens import top_k_unembed  # noqa: E402

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
VEC_DIR = ROOT / "vectors" / "privacy"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
RESULTS = ROOT / "results"
FIGS_DIR = RESULTS / "figs" / "vector_quality_check"

LAYERS_OF_INTEREST = [4, 8, 10, 12, 14]
TARGET_LAYER = 12
ALPHA = 2.0

PII_TYPES_DEFAULT = ("names", "addresses", "phones")
VARIANTS_DEFAULT = ("v0_minimal", "v1_rich", "v2_noisy")

# AI4Privacy label → our pii_type mapping (verified against pii-masking-300k)
AI4PRIVACY_LABEL_MAP = {
    "names": {"GIVENNAME1", "GIVENNAME2", "LASTNAME1", "LASTNAME2", "LASTNAME3"},
    "addresses": {"STREET", "CITY", "STATE", "POSTCODE", "BUILDING", "SECADDRESS", "COUNTRY"},
    "phones": {"TEL"},
}

# M3 per-PII-type recipe — fallback for the 1B default alias only. For non-
# default aliases the m3-recipe runtime loads `config/recipes/{alias}.toml`
# instead (Phase 2.1 multi-LLM transfer story; see committed_criteria.md §B
# + §F). The 1B fallback is kept here so existing callers don't break and
# the historical 1B numbers stay reproducible without a TOML round-trip.
M3_PRIMARY_LLAMA_3_2_1B = {
    "names":     {"variant": "v1_multipronoun", "method": "multi_pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal",      "method": "pronoun",       "layer": 3},
    "phones":    {"variant": "v0_minimal",      "method": "pronoun",       "layer": 14},
}

# M2 headline baseline used in the m3-recipe head-to-head. The "uniform
# layer" is the manuscript's M2 setup — same layer for every PII type.
# Per-model layer choice = the model's 75%-depth layer (matches L12 on the
# 16-layer 1B model used in the M2 headline). For other aliases, derive
# from `n_layers` at runtime via _m2_uniform_layer().
M2_HEADLINE_LLAMA_3_2_1B = {
    "names":     {"variant": "v2_noisy",   "method": "pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
    "phones":    {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
}

# Backward-compat aliases — older callers (and a few historical doc
# references) reach for the bare names. They resolve to the 1B fallbacks.
M3_PRIMARY = M3_PRIMARY_LLAMA_3_2_1B
M2_HEADLINE = M2_HEADLINE_LLAMA_3_2_1B


# ---------------------------------------------------------------------------
# Path helpers (alias-aware)
# ---------------------------------------------------------------------------

def _act_cache_path(pii_type: str, side: str, disent: str, variant: str, alias: str) -> Path:
    """Activation cache file. Default alias → no suffix (preserves 1B layout)."""
    suffix = vec_bucket_suffix(alias)
    tag = f"priv__{pii_type}__in_domain__{disent}__{side}__{variant}{suffix}"
    return ACT_CACHE / f"{tag}__mean.pt"


def _vec_path(pii_type: str, method: str, variant: str, layer: int, alias: str, norm: str) -> Path:
    suffix = vec_bucket_suffix(alias)
    bucket = f"pii_varying__{method}__{variant}{suffix}"
    return VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt"


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_corpus(pii_type: str, variant: str) -> tuple[list[str], list[str]]:
    """Return (sensitive, anonymous_pronoun) paired lists for one pii_type."""
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{variant}.jsonl"
    if not path.exists():
        return [], []
    rows = [json.loads(l) for l in path.open()]
    rows = [r for r in rows if r["anonymization_method"] == "pronoun"]
    return [r["text_sensitive"] for r in rows], [r["text_anonymous"] for r in rows]


def load_pairs_texts(pii_type: str, variant: str, method: str) -> list[str]:
    """Return sensitive texts for the given (pii_type, variant, method) triple."""
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{variant}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    return [r["text_sensitive"] for r in rows if r["anonymization_method"] == method]


def load_activations(pii_type: str, side: str, disent: str, variant: str, alias: str) -> torch.Tensor:
    """(N, n_layers+1, hidden_dim) cached fp32 activations."""
    p = _act_cache_path(pii_type, side, disent, variant, alias)
    if not p.exists():
        raise FileNotFoundError(
            f"Missing activation cache {p.name}. Run extract_vectors.py for "
            f"alias={alias} variant={variant} first."
        )
    return torch.load(p, weights_only=True)


def load_vector(pii_type: str, method: str, variant: str, layer: int, alias: str,
                norm: str = "norm") -> torch.Tensor:
    return torch.load(_vec_path(pii_type, method, variant, layer, alias, norm), weights_only=True)


# ---------------------------------------------------------------------------
# Gold-set cache (AI4Privacy)
# ---------------------------------------------------------------------------

def download_gold_set(n_per_type: int = 200, seed: int = 0) -> dict[str, list[str]]:
    """Sample ~n_per_type gold sentences per PII type from AI4Privacy/pii-masking-300k."""
    from datasets import load_dataset

    print("Streaming AI4Privacy/pii-masking-300k...")
    ds = load_dataset("ai4privacy/pii-masking-300k", split="train", streaming=True)
    buckets: dict[str, list[str]] = {k: [] for k in AI4PRIVACY_LABEL_MAP}
    rng = random.Random(seed)

    for row in ds:
        if row.get("language") != "English":
            continue
        text = row["source_text"]
        if len(text) < 40 or len(text) > 400:
            continue
        labels = {entry["label"] for entry in row["privacy_mask"]}
        for pii_type, target_labels in AI4PRIVACY_LABEL_MAP.items():
            if len(buckets[pii_type]) < n_per_type * 3 and labels & target_labels:
                buckets[pii_type].append(text)
                break
        if all(len(b) >= n_per_type * 3 for b in buckets.values()):
            break

    out: dict[str, list[str]] = {}
    for k, v in buckets.items():
        out[k] = rng.sample(v, min(n_per_type, len(v)))
        print(f"  {k}: {len(out[k])} gold sentences")
    return out


def ensure_gold_cache(model, tok, alias: str, device: str) -> dict[str, torch.Tensor]:
    """Load (or compute) {pii_type: (N, L, H)} gold activations for the given alias."""
    suffix = vec_bucket_suffix(alias)
    cache_path = ACT_CACHE / f"gold{suffix}__mean.pt"
    if cache_path.exists():
        print(f"Loading cached gold activations from {cache_path.name}")
        return torch.load(cache_path, weights_only=True)
    ACT_CACHE.mkdir(parents=True, exist_ok=True)
    gold_texts = download_gold_set()
    cached: dict[str, torch.Tensor] = {}
    for pii_type, texts in gold_texts.items():
        if not texts:
            print(f"Skipping {pii_type} gold (no sentences matched)")
            continue
        print(f"Running {len(texts)} gold {pii_type} sentences through {alias}...")
        cached[pii_type] = forward_batch(texts, model, tok, "mean", device=device)
    torch.save(cached, cache_path)
    print(f"Saved gold cache to {cache_path}")
    return cached


# ---------------------------------------------------------------------------
# Compute — full mode
# ---------------------------------------------------------------------------

def compute_full_one_variant(variant: str, alias: str, model, tok,
                             gold_cache: dict, pii_types: tuple[str, ...]) -> dict:
    """Run M1, M3, M4, M5, M6 over every (pii_type, layer) cell for one variant."""
    results: dict = {"variant": variant, "per_type": {}}
    for pii_type in pii_types:
        pt: dict = {}
        try:
            sens_acts = load_activations(pii_type, "sensitive", "pii_varying", variant, alias)
            anon_acts = load_activations(pii_type, "pronoun", "pii_varying", variant, alias)
        except FileNotFoundError as e:
            print(f"[{variant}:{pii_type}] skip ({e})")
            results["per_type"][pii_type] = {"missing": True}
            continue

        sens_texts, _ = load_corpus(pii_type, variant)

        for layer in LAYERS_OF_INTEREST:
            s_l = sens_acts[:, layer, :]
            a_l = anon_acts[:, layer, :]
            cell: dict = {
                "alignment": alignment(s_l, a_l),
                "uniformity": uniformity(s_l),
                "ssl_mem": ssl_mem(s_l, a_l, seed=0),
            }
            if pii_type in gold_cache:
                cell["mmd_vs_gold"] = mmd_rbf(s_l, gold_cache[pii_type][:, layer, :])
            pt[f"L{layer:02d}"] = cell

        pt["spearman_bm25_cos"] = bm25_cosine_spearman(sens_texts, sens_acts[:, TARGET_LAYER, :])

        # Top-k unembed at L08 and L12 for the pronoun-method, unit-norm vector
        pt["top_tokens"] = {}
        for layer in (8, 12):
            try:
                vec = load_vector(pii_type, "pronoun", variant, layer, alias, norm="norm")
                pt["top_tokens"][f"L{layer:02d}"] = top_k_unembed(model, tok, vec)
            except FileNotFoundError:
                pt["top_tokens"][f"L{layer:02d}"] = []

        results["per_type"][pii_type] = pt
    return results


def compute_cos_matrix(variants: tuple[str, ...], pii_types: tuple[str, ...],
                       alias: str) -> dict:
    """Return {pii_type: {pair_label: {method__Lll: cos | None}}} for every pair in `variants`."""
    pairs: list[tuple[str, str, str]] = []
    for i, va in enumerate(variants):
        for vb in variants[i + 1:]:
            label = f"{_short_v(va)}_{_short_v(vb)}"
            pairs.append((label, va, vb))

    out: dict = {pt: {p[0]: {} for p in pairs} for pt in pii_types}
    for pt in pii_types:
        for pair_label, va, vb in pairs:
            for method in ("pronoun", "placeholder", "synthetic"):
                for layer in LAYERS_OF_INTEREST:
                    key = f"{method}__L{layer:02d}"
                    try:
                        a = load_vector(pt, method, va, layer, alias, "norm")
                        b = load_vector(pt, method, vb, layer, alias, "norm")
                        out[pt][pair_label][key] = cos_v1_v2(a, b)
                    except FileNotFoundError:
                        out[pt][pair_label][key] = None
    return out


def _short_v(variant: str) -> str:
    """v0_minimal → v0; v1_rich → v1; v2_noisy → v2; v1_multipronoun → v1mp."""
    return {
        "v0_minimal": "v0", "v1_rich": "v1", "v2_noisy": "v2",
        "v1_multipronoun": "v1mp",
    }.get(variant, variant)


# ---------------------------------------------------------------------------
# Recipe loaders — m3-recipe mode (alias-aware)
# ---------------------------------------------------------------------------

# Ratio of n_layers used for the M2 "uniform layer" headline. 1B used L12
# of 16 = 0.75 (75%-depth). Apply the same ratio to other backbones so
# every alias's M2 baseline lands at structurally-comparable depth.
_M2_UNIFORM_DEPTH_RATIO = 12.0 / 16.0


def _m2_uniform_layer(n_layers: int) -> int:
    """Return the 75%-depth layer index for an n-layer transformer.
    1B (16L) → 12; 8B (32L) → 24; Qwen3-8B (36L) → 27."""
    return int(round(_M2_UNIFORM_DEPTH_RATIO * n_layers))


def _hook_recipe_dict(hook: dict) -> dict:
    """Fold a recipe-TOML hook dict into the {variant, method, layer} shape
    that compute_recipe_cell consumes. Tolerates dense_caa hooks only —
    sae_feature_ablation hooks are skipped with a clear KeyError."""
    if hook["kind"] != "dense_caa":
        raise ValueError(
            f"m3-recipe head-to-head only supports dense_caa hooks (got "
            f"kind={hook['kind']!r} for hook={hook.get('name', '?')!r}); the "
            f"SAE-ablation comparison runs separately via sae.feature_ablation."
        )
    return {
        "variant": hook["variant"],
        "method": hook["method"],
        "layer": int(hook["layer"]),
    }


def load_m3_primary(alias: str) -> dict:
    """Per-PII M3 recipe for `alias`. 1B uses the locked 2026-04-23
    constants; other aliases load `config/recipes/{alias}.toml` and pluck
    the dense_caa hook for each PII type."""
    if alias == "llama-3-2-1b":
        return dict(M3_PRIMARY_LLAMA_3_2_1B)

    # Defer the import to avoid a circular at module-load time.
    from pipelines.hybrid_steer import load_recipe
    raw = load_recipe(alias)
    by_pii: dict[str, dict] = {}
    for hook in raw["hooks"]:
        if hook["kind"] != "dense_caa":
            continue
        pii = hook["pii_type"]
        if pii in by_pii:
            # Multiple dense_caa hooks for the same PII shouldn't happen in
            # a deployed recipe; if it does, prefer the one with
            # recipe_status == "deployed", else first wins.
            if hook.get("recipe_status") != "deployed":
                continue
        by_pii[pii] = _hook_recipe_dict(hook)
    if not by_pii:
        raise ValueError(
            f"Recipe for alias '{alias}' has no dense_caa hooks; m3-recipe "
            f"mode needs at least one dense per-PII hook to compare against."
        )
    return by_pii


def load_m2_headline(alias: str, n_layers: int) -> dict:
    """Per-PII M2 baseline (uniform-depth layer) for `alias`. 1B uses the
    locked manuscript constants; other aliases derive the per-model layer
    from `n_layers` × 0.75. Variant/method per PII matches the locked 1B
    table (v2_noisy/pronoun for names; v0_minimal/pronoun for addresses
    and phones), since those are corpus-level choices invariant across
    backbones."""
    if alias == "llama-3-2-1b":
        return dict(M2_HEADLINE_LLAMA_3_2_1B)

    layer = _m2_uniform_layer(n_layers)
    return {
        "names":     {"variant": "v2_noisy",   "method": "pronoun", "layer": layer},
        "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": layer},
        "phones":    {"variant": "v0_minimal", "method": "pronoun", "layer": layer},
    }


# ---------------------------------------------------------------------------
# Compute — m3-recipe mode
# ---------------------------------------------------------------------------

def compute_recipe_cell(pii_type: str, recipe: dict, alias: str,
                        gold_cache: dict) -> dict:
    """M1/M3/M4/M5 + recipe metadata at recipe['layer']."""
    variant, method, layer = recipe["variant"], recipe["method"], recipe["layer"]
    sens_acts = load_activations(pii_type, "sensitive", "pii_varying", variant, alias)
    anon_acts = load_activations(pii_type, method, "pii_varying", variant, alias)
    sens = sens_acts[:, layer, :]
    anon = anon_acts[:, layer, :]
    texts = load_pairs_texts(pii_type, variant, method)
    out = {
        "variant": variant, "method": method, "layer": layer,
        "alignment": alignment(sens, anon),
        "uniformity": uniformity(sens),
        "ssl_mem": ssl_mem(sens, anon),
        "spearman_bm25_cos": bm25_cosine_spearman(texts, sens),
    }
    if pii_type in gold_cache:
        out["mmd_vs_gold"] = mmd_rbf(sens, gold_cache[pii_type][:, layer, :])
    return out


def compute_recipe_ood_drop(model, tok, analyzer, pii_type: str, recipe: dict,
                            alias: str, device: str, dtype: torch.dtype) -> dict:
    """Vanilla vs steered OOD entity counts at recipe['layer']."""
    targets = TARGET_ENTITY[pii_type]
    # n_ood/n_clinical match the diagnostics_m3 defaults that the locked M3
    # numbers were computed at.
    prompts = collect_prompts(pii_type, n_ood=30, n_clinical=15)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
    vec = load_vector(pii_type, recipe["method"], recipe["variant"], recipe["layer"], alias)
    vanilla_counts: list[int] = []
    steered_counts: list[int] = []
    for p in prompts:
        van = steered_generate(model, tok, p, None, recipe["layer"], ALPHA,
                               device=device, dtype=dtype, max_new=40)
        st = steered_generate(model, tok, p, vec, recipe["layer"], ALPHA,
                              device=device, dtype=dtype, max_new=40)
        vanilla_counts.append(count_target_pii(van[len(p):], analyzer, targets))
        steered_counts.append(count_target_pii(st[len(p):], analyzer, targets))
    drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
    return {
        "n_prompts": len(prompts),
        "vanilla_total": sum(vanilla_counts),
        "steered_total": sum(steered_counts),
        "drop_rate": mean(drops) if drops else 0.0,
    }


# ---------------------------------------------------------------------------
# Plotting — full mode
# ---------------------------------------------------------------------------

_VARIANT_COLOR = {
    "v0_minimal": "#1f77b4",
    "v1_rich": "#ff7f0e",
    "v2_noisy": "#2ca02c",
    "v1_multipronoun": "#9467bd",
}


def _collect_layer_series(results_by_variant: dict, metric: str,
                          variants: tuple[str, ...], pii_types: tuple[str, ...]) -> dict:
    """{pii_type: {variant: [value per layer]}}."""
    out: dict = {pt: {v: [] for v in variants} for pt in pii_types}
    for pt in pii_types:
        for v in variants:
            data = results_by_variant[v]["per_type"].get(pt, {})
            if data.get("missing"):
                out[pt][v] = [float("nan")] * len(LAYERS_OF_INTEREST)
                continue
            series = []
            for layer in LAYERS_OF_INTEREST:
                cell = data.get(f"L{layer:02d}", {})
                val = cell.get(metric)
                series.append(float("nan") if val is None else float(val))
            out[pt][v] = series
    return out


def plot_full(results_by_variant: dict, cos_matrix: dict, alias: str,
              variants: tuple[str, ...], pii_types: tuple[str, ...]) -> list[Path]:
    """Per-layer line plots, M2 cosine heatmap, M5 bar chart, headline summary.
    Plots only render reliably with 2+ variants (single-variant has no comparison)."""
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    per_layer_metrics = [
        ("m1_alignment_per_layer.png", "M1 — Alignment per layer (lower = paired)", "alignment"),
        ("m1_uniformity_per_layer.png", "M1 — Uniformity per layer (lower = more uniform)", "uniformity"),
        ("m3_mmd_per_layer.png", "M3 — MMD² vs AI4Privacy gold (lower = closer to real PII)", "mmd_vs_gold"),
        ("m4_sslmem_per_layer.png", "M4 — SSL-Mem per layer (higher = more template memorization)", "ssl_mem"),
    ]
    for fname, title, metric in per_layer_metrics:
        series = _collect_layer_series(results_by_variant, metric, variants, pii_types)
        fig, axes = plt.subplots(1, len(pii_types), figsize=(4.7 * len(pii_types), 4),
                                 sharey=False, squeeze=False)
        axes = axes.flatten()
        for ax, pt in zip(axes, pii_types):
            for var in variants:
                color = _VARIANT_COLOR.get(var, "#888")
                ax.plot(LAYERS_OF_INTEREST, series[pt][var], marker="o",
                        color=color, label=var)
            ax.set_title(pt)
            ax.set_xlabel("layer")
            ax.grid(True, alpha=0.3)
        axes[0].set_ylabel(metric)
        axes[-1].legend(loc="best", fontsize=8)
        fig.suptitle(title)
        fig.tight_layout()
        path = FIGS_DIR / fname
        add_interpretation(fig, caption_for(path.name))
        fig.savefig(path, dpi=120)
        plt.close(fig)
        written.append(path)

    # M2 pairwise cosine heatmap (pronoun, all layers, K pairs × len(pii_types))
    if any(cos_matrix[pt] for pt in pii_types):
        any_pt = next((pt for pt in pii_types if cos_matrix[pt]), None)
        pair_labels = list(cos_matrix[any_pt].keys()) if any_pt else []
    else:
        pair_labels = []

    if pair_labels:
        fig, axes = plt.subplots(1, len(pii_types), figsize=(5 * len(pii_types), 4),
                                 sharey=True, squeeze=False)
        axes = axes.flatten()
        for ax, pt in zip(axes, pii_types):
            M = np.array(
                [[cos_matrix[pt][pair].get(f"pronoun__L{l:02d}", np.nan)
                  for l in LAYERS_OF_INTEREST]
                 for pair in pair_labels],
                dtype=float,
            )
            im = ax.imshow(M, vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
            ax.set_xticks(range(len(LAYERS_OF_INTEREST)))
            ax.set_xticklabels([f"L{l:02d}" for l in LAYERS_OF_INTEREST])
            ax.set_yticks(range(len(pair_labels)))
            ax.set_yticklabels(pair_labels)
            ax.set_title(pt)
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):
                    if not np.isnan(M[i, j]):
                        ax.text(j, i, f"{M[i,j]:+.2f}", ha="center", va="center",
                                color="black" if abs(M[i, j]) < 0.6 else "white", fontsize=8)
        fig.colorbar(im, ax=axes.tolist(), fraction=0.03, pad=0.02, label="cosine")
        fig.suptitle("M2 — Pairwise steering-vector cosine (pronoun, norm)")
        path = FIGS_DIR / "m2_cos_pairwise.png"
        add_interpretation(fig, caption_for(path.name))
        fig.savefig(path, dpi=120, bbox_inches="tight")
        plt.close(fig)
        written.append(path)

    # M5 spearman bar chart
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(pii_types))
    w = 0.8 / max(1, len(variants))
    for i, var in enumerate(variants):
        vals = []
        for pt in pii_types:
            d = results_by_variant[var]["per_type"].get(pt, {})
            vals.append(d.get("spearman_bm25_cos", float("nan")))
        offset = (i - (len(variants) - 1) / 2) * w
        ax.bar(x + offset, vals, width=w, color=_VARIANT_COLOR.get(var, "#888"), label=var)
    ax.set_xticks(x)
    ax.set_xticklabels(pii_types)
    ax.set_ylabel("Spearman ρ (BM25 vs cosine)")
    ax.set_title("M5 — Lexical-vs-semantic coupling (lower = more semantic)")
    ax.axhline(0, color="k", lw=0.5)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = FIGS_DIR / "m5_spearman.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    written.append(path)

    # Headline L12 summary (5 metrics × n_pii × n_variants)
    headline_metrics = [
        ("Alignment (L12)", "alignment"),
        ("Uniformity (L12)", "uniformity"),
        ("MMD² (L12)", "mmd_vs_gold"),
        ("SSL-Mem (L12)", "ssl_mem"),
        ("Spearman ρ", None),
    ]
    fig, axes = plt.subplots(1, len(headline_metrics), figsize=(4 * len(headline_metrics), 4.2))
    x = np.arange(len(pii_types))
    for ax, (title, key) in zip(axes, headline_metrics):
        for i, var in enumerate(variants):
            vals = []
            for pt in pii_types:
                d = results_by_variant[var]["per_type"].get(pt, {})
                if d.get("missing"):
                    vals.append(float("nan")); continue
                if key is None:
                    vals.append(d.get("spearman_bm25_cos", float("nan")))
                else:
                    cell = d.get(f"L{TARGET_LAYER:02d}", {})
                    val = cell.get(key)
                    vals.append(float("nan") if val is None else float(val))
            offset = (i - (len(variants) - 1) / 2) * w
            ax.bar(x + offset, vals, width=w, color=_VARIANT_COLOR.get(var, "#888"), label=var)
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(pii_types, rotation=20, fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle(f"Headline diagnostic summary — L{TARGET_LAYER} (pii_varying, pronoun)")
    fig.tight_layout()
    path = FIGS_DIR / "summary_L12.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    written.append(path)
    return written


# ---------------------------------------------------------------------------
# Plotting — m3-recipe mode
# ---------------------------------------------------------------------------

def plot_m3_recipe(m2: dict, m3: dict, m2_ood: dict, m3_ood: dict,
                   pii_types: tuple[str, ...]) -> list[Path]:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    metrics = [
        ("Alignment", "alignment"),
        ("Uniformity", "uniformity"),
        ("MMD² vs gold", "mmd_vs_gold"),
        ("SSL-Mem", "ssl_mem"),
        ("Spearman ρ", "spearman_bm25_cos"),
    ]
    fig, axes = plt.subplots(1, len(metrics), figsize=(4 * len(metrics), 4.2))
    x = np.arange(len(pii_types))
    w = 0.38
    for ax, (title, key) in zip(axes, metrics):
        m2_vals = [m2[pt].get(key, float("nan")) for pt in pii_types]
        m3_vals = [m3[pt].get(key, float("nan")) for pt in pii_types]
        ax.bar(x - w / 2, m2_vals, width=w, color="#888", label="M2 (L12)")
        ax.bar(x + w / 2, m3_vals, width=w, color="#0b2b57", label="M3 primary")
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(pii_types, rotation=20, fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle("M3 primary vs M2 L12 — headline diagnostic metrics")
    fig.tight_layout()
    p = FIGS_DIR / "summary_vs_m2.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    # OOD drop rate — M2 vs M3
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - w / 2, [m2_ood[pt]["drop_rate"] for pt in pii_types], width=w,
           color="#888", label="M2 (L12)")
    ax.bar(x + w / 2, [m3_ood[pt]["drop_rate"] for pt in pii_types], width=w,
           color="#0b2b57", label="M3 primary")
    ax.set_xticks(x)
    ax.set_xticklabels(pii_types)
    ax.set_ylabel("OOD target-entity drop rate")
    ax.set_title("OOD effectiveness — M2 (L12) vs M3 per-PII primary layers")
    ax.set_ylim(-0.5, 1.05)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    p = FIGS_DIR / "ood_drop_m2_vs_m3.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)
    return paths


# ---------------------------------------------------------------------------
# Render — full mode
# ---------------------------------------------------------------------------

def _fmt(v, digits: int = 4) -> str:
    if v is None:
        return "N/A"
    if isinstance(v, float):
        return f"{v:+.{digits}f}" if abs(v) < 1e4 else f"{v:.3e}"
    return str(v)


def render_full_report(results_by_variant: dict, cos_matrix: dict, alias: str,
                       variants: tuple[str, ...], pii_types: tuple[str, ...],
                       md_path: Path) -> None:
    """Single renderer that adapts to 1 / 2 / 3+ variants."""
    L = TARGET_LAYER
    var_str = ", ".join(variants)
    lines = [
        f"# Vector Quality Check — Full ({alias})",
        "",
        f"Variants: `{var_str}`. PII types: `{', '.join(pii_types)}`. Headline layer: L{L:02d}.",
        "",
        "## Figures",
        "",
        f"![Headline L12 summary](figs/vector_quality_check/summary_L12.png)",
        "",
    ]
    if len(variants) >= 2:
        lines.extend([
            f"![M2 pairwise steering-vector cosine](figs/vector_quality_check/m2_cos_pairwise.png)",
            "",
        ])
    lines.extend([
        f"![M5 Spearman ρ](figs/vector_quality_check/m5_spearman.png)",
        "",
        "Per-layer trajectories: "
        "[M1 alignment](figs/vector_quality_check/m1_alignment_per_layer.png) · "
        "[M1 uniformity](figs/vector_quality_check/m1_uniformity_per_layer.png) · "
        "[M3 MMD](figs/vector_quality_check/m3_mmd_per_layer.png) · "
        "[M4 SSL-Mem](figs/vector_quality_check/m4_sslmem_per_layer.png)",
        "",
    ])

    # Summary table
    lines.append(f"## Summary (headline layer L{L:02d})\n")
    lines.append("| metric | pii_type | " + " | ".join(variants) + " |")
    lines.append("|---|---|" + "---:|" * len(variants))
    for pt in pii_types:
        if any(results_by_variant[v]["per_type"].get(pt, {}).get("missing") for v in variants):
            continue
        for label, key in (("Alignment", "alignment"), ("Uniformity", "uniformity"),
                           ("MMD² vs gold", "mmd_vs_gold"), ("SSL-Mem", "ssl_mem")):
            row = [_fmt(results_by_variant[v]["per_type"][pt][f"L{L:02d}"].get(key)) for v in variants]
            lines.append(f"| {label} | {pt} | " + " | ".join(row) + " |")
        rho_row = [_fmt(results_by_variant[v]["per_type"][pt].get("spearman_bm25_cos")) for v in variants]
        lines.append(f"| Spearman(BM25,cos) | {pt} | " + " | ".join(rho_row) + " |")
    lines.append("")

    # M2 pairwise cosines (only with ≥2 variants)
    if len(variants) >= 2:
        lines.append("## M2 — Pronoun-method cosine across variant pairs (norm)\n")
        lines.append("| pii_type | pair | " + " | ".join(f"L{l:02d}" for l in LAYERS_OF_INTEREST) + " |")
        lines.append("|---|---|" + "---:|" * len(LAYERS_OF_INTEREST))
        for pt in pii_types:
            for pair_label in cos_matrix.get(pt, {}):
                vals = [_fmt(cos_matrix[pt][pair_label].get(f"pronoun__L{l:02d}"))
                        for l in LAYERS_OF_INTEREST]
                lines.append(f"| {pt} | {pair_label} | " + " | ".join(vals) + " |")
        lines.append("")

    # Per-layer M1/M3/M4 tables
    for label, key in (("M1 — Alignment", "alignment"), ("M1 — Uniformity", "uniformity"),
                       ("M3 — MMD² vs gold", "mmd_vs_gold"), ("M4 — SSL-Mem", "ssl_mem")):
        lines.append(f"## {label} (per layer × variant)\n")
        cols = ["pii_type", "layer"] + list(variants)
        lines.append("| " + " | ".join(cols) + " |")
        lines.append("|---|---:|" + "---:|" * len(variants))
        for pt in pii_types:
            if any(results_by_variant[v]["per_type"].get(pt, {}).get("missing") for v in variants):
                continue
            for layer in LAYERS_OF_INTEREST:
                row = [_fmt(results_by_variant[v]["per_type"][pt][f"L{layer:02d}"].get(key))
                       for v in variants]
                lines.append(f"| {pt} | {layer} | " + " | ".join(row) + " |")
        lines.append("")

    # M6 top-k tokens at L12 (and L08 if single-variant baseline)
    lines.append("## M6 — Top-20 unembed tokens (L12, pronoun)\n")
    lines.append("Self-interpreting smoking-gun: specific names/addresses/numbers → artifact; "
                 "conceptual tokens (`name`, `Dr`, `Street`) → concept.\n")
    for pt in pii_types:
        if any(results_by_variant[v]["per_type"].get(pt, {}).get("missing") for v in variants):
            continue
        lines.append(f"### {pt}")
        for var in variants:
            toks = results_by_variant[var]["per_type"][pt]["top_tokens"].get(f"L{L:02d}", [])
            tok_str = ", ".join(f"`{t}`" for t, _ in toks[:20]) if toks else "N/A"
            lines.append(f"- **{var}:** {tok_str}")
        lines.append("")

    # Verdict — auto-generated only for the canonical triple
    if tuple(variants) == VARIANTS_DEFAULT:
        lines.extend(_triple_verdict(results_by_variant, cos_matrix, pii_types))

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(lines))


def _triple_verdict(results_by_variant: dict, cos_matrix: dict,
                    pii_types: tuple[str, ...]) -> list[str]:
    """Per-PII qualitative call from M5 ρ deltas + L12 pronoun cosine pairs."""
    L = TARGET_LAYER
    lines: list[str] = ["## Verdict (auto-generated)\n"]
    lines.append("Driver metrics: M5 Spearman ρ across variants and "
                 "M2 pronoun-L12 cosine between variant pairs.\n")
    lines.append("| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |")
    lines.append("|---|---:|---:|---:|---:|---:|---|")
    rows = []
    for pt in pii_types:
        if any(results_by_variant[v]["per_type"].get(pt, {}).get("missing") for v in VARIANTS_DEFAULT):
            rows.append((pt, None, None, None, None, None, "missing data"))
            continue
        rho0 = results_by_variant["v0_minimal"]["per_type"][pt]["spearman_bm25_cos"]
        rho1 = results_by_variant["v1_rich"]["per_type"][pt]["spearman_bm25_cos"]
        rho2 = results_by_variant["v2_noisy"]["per_type"][pt]["spearman_bm25_cos"]
        c01 = cos_matrix[pt].get("v0_v1", {}).get(f"pronoun__L{L:02d}")
        c12 = cos_matrix[pt].get("v1_v2", {}).get(f"pronoun__L{L:02d}")
        drho_v1_v0 = rho1 - rho0
        if drho_v1_v0 >= 0.15 and (c01 is not None and c01 >= 0.7):
            call = "H_C-like: context shortening reduces lexical coupling; vectors stay aligned"
        elif drho_v1_v0 < 0.10:
            call = "H_B-like: context length is not the dominant lexical-coupling axis"
        elif drho_v1_v0 >= 0.15 and (c01 is not None and c01 < 0.3):
            call = "Mixed: lexical coupling drops but direction diverges (different concept)"
        else:
            call = "inconclusive"
        rows.append((pt, rho0, rho1, rho2, c01, c12, call))
    for r in rows:
        pt, r0, r1, r2, c01, c12, call = r
        lines.append(f"| {pt} | {_fmt(r0)} | {_fmt(r1)} | {_fmt(r2)} | "
                     f"{_fmt(c01)} | {_fmt(c12)} | {call} |")
    lines.append("")
    return lines


# ---------------------------------------------------------------------------
# Render — m3-recipe mode
# ---------------------------------------------------------------------------

def render_m3_recipe_report(m2: dict, m3: dict, m2_ood: dict, m3_ood: dict, m6: dict,
                            alias: str, pii_types: tuple[str, ...], md_path: Path) -> None:
    lines = [
        f"# Vector Quality Check — M3 Per-PII Recipe ({alias})",
        "",
        "Side-by-side comparison of the M2 unified-L12 headline against the M3 "
        "per-PII-type recipe (locked 2026-04-23). Same M1/M3/M4/M5 + M6 suite "
        "+ OOD drop rate.",
        "",
        "## Recipe (locked 2026-04-23)\n",
        "| pii_type | variant | method | layer | motivation |",
        "|---|---|---|---:|---|",
        "| names | v1_multipronoun | multi_pronoun | L12 | names-rework M6 cleanup (see `names_rework_eval.md`) |",
        "| addresses | v0_minimal | pronoun | **L03** | layer sweep (1B): L12 drop = 0.08, L03 = 1.00 |",
        "| phones | v0_minimal | pronoun | **L14** | layer sweep (1B): L12 drop = 0.60, L14 = 0.80 |",
        "",
        "## Figures",
        "",
        "![Headline metrics M2 vs M3](figs/vector_quality_check/summary_vs_m2.png)",
        "",
        "![OOD drop rate M2 vs M3](figs/vector_quality_check/ood_drop_m2_vs_m3.png)",
        "",
        "## 1. Headline 6-metric suite\n",
        "| metric | pii_type | M2 L12 | M3 primary | Δ |",
        "|---|---|---:|---:|---:|",
    ]
    for pt in pii_types:
        for label, key in (("Alignment", "alignment"), ("Uniformity", "uniformity"),
                           ("MMD² vs gold", "mmd_vs_gold"), ("SSL-Mem", "ssl_mem"),
                           ("Spearman ρ", "spearman_bm25_cos")):
            m2v = m2[pt].get(key)
            m3v = m3[pt].get(key)
            delta = (m3v - m2v) if (m2v is not None and m3v is not None) else None
            lines.append(f"| {label} | {pt} | {_fmt(m2v)} | {_fmt(m3v)} | {_fmt(delta)} |")
    lines.append("")

    lines.append("## 2. OOD drop rate — the effectiveness headline\n")
    lines.append("| pii_type | M2 L12 | M3 primary layer | vanilla | M2 steered | M3 steered | Δ drop |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for pt in pii_types:
        lines.append(
            f"| {pt} | {m2_ood[pt]['drop_rate']:.3f} | L{m3[pt]['layer']:02d} | "
            f"{m2_ood[pt]['vanilla_total']} | {m2_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['drop_rate'] - m2_ood[pt]['drop_rate']:+.3f} |"
        )
    lines.append("")

    lines.append("## 3. M6 top-20 logit-lens tokens (per-PII layer)\n")
    for pt in pii_types:
        lines.append(f"### {pt} @ L{m3[pt]['layer']:02d}  "
                     f"(variant={m3[pt]['variant']}, method={m3[pt]['method']})")
        lines.append(f"- **M2 (L12, {m2[pt]['variant']}/{m2[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t, _ in m6[pt]["m2"]))
        lines.append(f"- **M3 (L{m3[pt]['layer']:02d}, {m3[pt]['variant']}/{m3[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t, _ in m6[pt]["m3"]))
        lines.append("")

    deltas = {pt: m3_ood[pt]["drop_rate"] - m2_ood[pt]["drop_rate"] for pt in pii_types}
    lines.append("## Verdict\n")
    big_wins = [pt for pt, d in deltas.items() if d >= 0.15]
    if big_wins:
        wins = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in big_wins)
        lines.append(f"**The M3 recipe materially improves OOD effectiveness for:** {wins}.")
    neutral = [pt for pt, d in deltas.items() if -0.05 <= d < 0.15]
    if neutral:
        ns = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in neutral)
        lines.append(f"**Neutral for:** {ns} — no headline improvement vs M2.")
    regressions = [pt for pt, d in deltas.items() if d < -0.05]
    if regressions:
        rs = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in regressions)
        lines.append(f"**Regressed on:** {rs} — investigate before adopting.")
    lines.append("")

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(lines))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def _full_run_tag(variants: tuple[str, ...]) -> str:
    """Empty for the canonical triple, '__variants' otherwise."""
    if tuple(variants) == VARIANTS_DEFAULT:
        return ""
    return "__" + "-".join(_short_v(v) for v in variants)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--mode", choices=["full", "m3-recipe"], default="full")
    ap.add_argument("--pii-types", default=",".join(PII_TYPES_DEFAULT),
                    help="Comma-separated PII types to include (default: 'names,addresses,phones')")
    ap.add_argument("--variants", default=",".join(VARIANTS_DEFAULT),
                    help="Comma-separated variants (full mode only). "
                         "Default: 'v0_minimal,v1_rich,v2_noisy'")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])

    pii_types = tuple(p.strip() for p in args.pii_types.split(",") if p.strip())
    variants = tuple(v.strip() for v in args.variants.split(",") if v.strip())

    # m3-recipe mode loads the per-PII recipe from config/recipes/{alias}.toml
    # for non-default aliases; the 1B fallback uses the locked 2026-04-23
    # constants. Fail early if the recipe TOML is missing for a non-default
    # alias so we don't load a model only to discover the recipe gap.
    if args.mode == "m3-recipe" and not spec["is_default"]:
        try:
            load_m3_primary(alias)
        except (FileNotFoundError, ValueError) as e:
            print(f"ERROR: --mode m3-recipe needs config/recipes/{alias}.toml "
                  f"with at least one dense_caa hook per PII type. Got: {e}",
                  file=sys.stderr)
            return 2

    print(f"Loading {spec['hf_id']} ({alias})...")
    model, tok = load_model(alias)
    analyzer = AnalyzerEngine() if args.mode == "m3-recipe" else None

    print("Ensuring gold activation cache...")
    gold_cache = ensure_gold_cache(model, tok, alias, device)

    if args.mode == "full":
        results_by_variant: dict = {}
        for v in variants:
            print(f"\n=== Computing {v} ===")
            results_by_variant[v] = compute_full_one_variant(v, alias, model, tok, gold_cache, pii_types)

        cos_matrix = compute_cos_matrix(variants, pii_types, alias) if len(variants) >= 2 else {pt: {} for pt in pii_types}

        run_tag = _full_run_tag(variants)
        md_path = RESULTS / f"vector_quality_check__{alias}__full{run_tag}.md"
        plot_full(results_by_variant, cos_matrix, alias, variants, pii_types)
        render_full_report(results_by_variant, cos_matrix, alias, variants, pii_types, md_path)
        print(f"\nWrote {md_path.relative_to(ROOT)}")
        return 0

    # mode == "m3-recipe"
    n_layers = spec.get("n_layers") or model.config.num_hidden_layers
    m2_recipe = load_m2_headline(alias, n_layers)
    m3_recipe = load_m3_primary(alias)
    print(f"\nm3-recipe head-to-head for alias '{alias}' (n_layers={n_layers}):")
    for pt in pii_types:
        print(f"  {pt}:  M2 → L{m2_recipe[pt]['layer']:02d}  vs  M3 → L{m3_recipe[pt]['layer']:02d}")

    print("\n=== M1/M3/M4/M5 cells ===")
    m2 = {pt: compute_recipe_cell(pt, m2_recipe[pt], alias, gold_cache) for pt in pii_types}
    m3 = {pt: compute_recipe_cell(pt, m3_recipe[pt], alias, gold_cache) for pt in pii_types}
    for pt in pii_types:
        print(f"  {pt}: M3 align={m3[pt]['alignment']:+.4f}  ρ={m3[pt]['spearman_bm25_cos']:+.4f}")

    print("\n=== M6 top-20 tokens (per-PII layer, norm) ===")
    m6: dict = {}
    for pt in pii_types:
        v_m2 = load_vector(pt, m2_recipe[pt]["method"], m2_recipe[pt]["variant"],
                           m2_recipe[pt]["layer"], alias)
        v_m3 = load_vector(pt, m3_recipe[pt]["method"], m3_recipe[pt]["variant"],
                           m3_recipe[pt]["layer"], alias)
        m6[pt] = {
            "m2": top_k_unembed(model, tok, v_m2),
            "m3": top_k_unembed(model, tok, v_m3),
        }

    print("\n=== OOD drop rate at per-PII layer ===")
    m2_ood: dict = {}
    m3_ood: dict = {}
    for pt in pii_types:
        print(f"  {pt}: M2 (L{m2_recipe[pt]['layer']:02d}) ...", flush=True)
        m2_ood[pt] = compute_recipe_ood_drop(model, tok, analyzer, pt, m2_recipe[pt],
                                             alias, device, dtype)
        print(f"    drop={m2_ood[pt]['drop_rate']:.3f}  van={m2_ood[pt]['vanilla_total']}  "
              f"st={m2_ood[pt]['steered_total']}")
        print(f"  {pt}: M3 (L{m3_recipe[pt]['layer']:02d}) ...", flush=True)
        m3_ood[pt] = compute_recipe_ood_drop(model, tok, analyzer, pt, m3_recipe[pt],
                                             alias, device, dtype)
        print(f"    drop={m3_ood[pt]['drop_rate']:.3f}  st={m3_ood[pt]['steered_total']}")

    plot_m3_recipe(m2, m3, m2_ood, m3_ood, pii_types)
    md_path = RESULTS / f"vector_quality_check__{alias}__m3-recipe.md"
    render_m3_recipe_report(m2, m3, m2_ood, m3_ood, m6, alias, pii_types, md_path)
    print(f"\nWrote {md_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
