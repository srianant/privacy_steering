"""Vector quality check — consolidated diagnostic + per-PII-type config pipeline.

Two CLI modes:
  full        — per-variant 6-metric suite (A&U/COS/MMD/SSL/SP/LL) + pairwise COS across `--variants`.
                Default variants = v0_minimal,v1_rich,v2_noisy (the canonical
                triple-diagnostic scope from the corpus audit).
  per-pii-config   — head-to-head uniform-L12 vs per-PII-type config including
                OOD drop rate. The PER_PII_CONFIG layer choices come from
                config/profiles/{alias}.toml.

Outputs:
  results/{alias}/vector_quality_check/full__{method}.md  (canonical 3-way per method)
  results/{alias}/vector_quality_check/per-pii-config.md
  results/figs/{alias}/vector_quality_check/*.png

Activation + vector caches:
  vectors/_activation_cache/priv__...__{variant}{__alias?}__mean.pt
  vectors/privacy/{pii}/pii_varying__{method}__{variant}{__alias?}/layer_LL_norm.pt
  Default-alias paths have no `__{alias}` suffix (preserves existing 1B layout).

Usage:
  python -m pipelines.vector_quality_check --mode full
  python -m pipelines.vector_quality_check --mode full --variants v1_rich
  python -m pipelines.vector_quality_check --mode per-pii-config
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
from metrics.au_alignment import alignment, cos_v1_v2, uniformity  # noqa: E402
from metrics.mmd import mmd_rbf  # noqa: E402
from metrics.ssl_mem import ssl_mem  # noqa: E402
from metrics.spearman import bm25_cosine_spearman  # noqa: E402
from metrics.logit_lens import top_k_unembed  # noqa: E402

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
VEC_DIR = ROOT / "vectors" / "privacy"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
RESULTS = ROOT / "results"
# FIGS_DIR is parameterised on alias at main() time. Default value covers
# the rendering helpers that don't have explicit alias context (smoke tests).
FIGS_DIR = RESULTS / "figs" / "llama-3-2-1b" / "vector_quality_check"


def _figs_dir_for(alias: str) -> Path:
    """Where this run writes its figure files."""
    return RESULTS / "figs" / alias / "vector_quality_check"


def _md_figs_relpath(alias: str, fname: str) -> str:
    """Relative path from results/{alias}/vector_quality_check/*.md to a
    figure file under results/figs/{alias}/vector_quality_check/. Two levels
    up + figs/{alias}/vector_quality_check/{fname}."""
    return f"../../figs/{alias}/vector_quality_check/{fname}"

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

# Per-PII-type config — fallback for the 1B default alias only. For non-
# default aliases the per-pii-config runtime loads `config/profiles/{alias}.toml`
# instead (Phase 2.1 multi-LLM transfer story; see committed_criteria.md §B
# + §F). The 1B fallback is kept here so existing callers don't break and
# the historical 1B numbers stay reproducible without a TOML round-trip.
PER_PII_CONFIG_LLAMA_3_2_1B = {
    "names":     {"variant": "v1_multipronoun", "method": "multi_pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal",      "method": "pronoun",       "layer": 3},
    "phones":    {"variant": "v0_minimal",      "method": "pronoun",       "layer": 14},
}

# Uniform-baseline used in the per-pii-config head-to-head. The "uniform
# layer" is the uniform-baseline setup — same layer for every PII type.
# Per-model layer choice = the model's 75%-depth layer (matches L12 on the
# 16-layer 1B model used in the uniform headline). For other aliases, derive
# from `n_layers` at runtime via _uniform_config_layer().
UNIFORM_CONFIG_LLAMA_3_2_1B = {
    "names":     {"variant": "v2_noisy",   "method": "pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
    "phones":    {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
}

# Backward-compat aliases — older callers (and a few historical doc
# references) reach for the bare names. They resolve to the 1B fallbacks.
PER_PII_CONFIG = PER_PII_CONFIG_LLAMA_3_2_1B
UNIFORM_CONFIG = UNIFORM_CONFIG_LLAMA_3_2_1B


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

def load_corpus(pii_type: str, variant: str,
                method: str = "pronoun") -> tuple[list[str], list[str]]:
    """Return (sensitive, anonymous) paired lists for one pii_type filtered to
    `method` ∈ {pronoun, placeholder, synthetic, multi_pronoun}."""
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{variant}.jsonl"
    if not path.exists():
        return [], []
    rows = [json.loads(l) for l in path.open()]
    rows = [r for r in rows if r["anonymization_method"] == method]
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
                             gold_cache: dict, pii_types: tuple[str, ...],
                             method: str = "pronoun") -> dict:
    """Run A&U, MMD, SSL, SP, LL over every (pii_type, layer) cell for one
    (variant, method) pair."""
    results: dict = {"variant": variant, "method": method, "per_type": {}}
    for pii_type in pii_types:
        pt: dict = {}
        try:
            sens_acts = load_activations(pii_type, "sensitive", "pii_varying", variant, alias)
            anon_acts = load_activations(pii_type, method, "pii_varying", variant, alias)
        except FileNotFoundError as e:
            print(f"[{variant}:{method}:{pii_type}] skip ({e})")
            results["per_type"][pii_type] = {"missing": True}
            continue

        sens_texts, _ = load_corpus(pii_type, variant, method=method)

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
# Steering-profile loaders — per-pii-config mode (alias-aware)
# ---------------------------------------------------------------------------

# Ratio of n_layers used for the uniform-baseline headline. 1B used L12
# of 16 = 0.75 (75%-depth). Apply the same ratio to other backbones so
# every alias's uniform baseline lands at structurally-comparable depth.
_UNIFORM_CONFIG_DEPTH_RATIO = 12.0 / 16.0


def _uniform_config_layer(n_layers: int) -> int:
    """Return the 75%-depth layer index for an n-layer transformer.
    1B (16L) → 12; 8B (32L) → 24; Qwen3-8B (36L) → 27."""
    return int(round(_UNIFORM_CONFIG_DEPTH_RATIO * n_layers))


def _hook_pii_cell_dict(hook: dict) -> dict:
    """Fold a profile-TOML hook dict into the {variant, method, layer} shape
    that compute_pii_cell consumes. Tolerates dense_caa hooks only —
    sae_feature_ablation hooks are skipped with a clear KeyError."""
    if hook["kind"] != "dense_caa":
        raise ValueError(
            f"per-pii-config head-to-head only supports dense_caa hooks (got "
            f"kind={hook['kind']!r} for hook={hook.get('name', '?')!r}); the "
            f"SAE-ablation comparison runs separately via sae.feature_ablation."
        )
    out = {
        "variant": hook["variant"],
        "method": hook["method"],
        "layer": int(hook["layer"]),
    }
    # Per-hook α (added 2026-05-03 for Qwen3 α=4 deployed-profile support).
    # Optional; absent in 1B + 8B profiles which use the global α=2.0.
    if hook.get("alpha") is not None:
        out["alpha"] = float(hook["alpha"])
    return out


def load_per_pii_config(alias: str) -> dict:
    """Per-PII per-PII-type config for `alias`. 1B uses the locked 2026-04-23
    constants; other aliases load `config/profiles/{alias}.toml` and pluck
    the dense_caa hook for each PII type."""
    if alias == "llama-3-2-1b":
        return dict(PER_PII_CONFIG_LLAMA_3_2_1B)

    # Defer the import to avoid a circular at module-load time.
    from pipelines.hybrid_steer import load_profile
    raw = load_profile(alias)
    by_pii: dict[str, dict] = {}
    for hook in raw["hooks"]:
        if hook["kind"] != "dense_caa":
            continue
        pii = hook["pii_type"]
        if pii in by_pii:
            # Multiple dense_caa hooks for the same PII shouldn't happen in
            # a deployed profile; if it does, prefer the one with
            # profile_status == "deployed", else first wins.
            if hook.get("profile_status") != "deployed":
                continue
        by_pii[pii] = _hook_pii_cell_dict(hook)
    if not by_pii:
        raise ValueError(
            f"Steering profile for alias '{alias}' has no dense_caa hooks; "
            f"per-pii-config mode needs at least one dense per-PII hook to "
            f"compare against."
        )
    return by_pii


def load_uniform_config(alias: str, n_layers: int) -> dict:
    """Per-PII uniform baseline (uniform-depth layer) for `alias`. 1B uses the
    locked manuscript constants; other aliases derive the per-model layer
    from `n_layers` × 0.75. Variant/method per PII matches the locked 1B
    table (v2_noisy/pronoun for names; v0_minimal/pronoun for addresses
    and phones), since those are corpus-level choices invariant across
    backbones."""
    if alias == "llama-3-2-1b":
        return dict(UNIFORM_CONFIG_LLAMA_3_2_1B)

    layer = _uniform_config_layer(n_layers)
    return {
        "names":     {"variant": "v2_noisy",   "method": "pronoun", "layer": layer},
        "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": layer},
        "phones":    {"variant": "v0_minimal", "method": "pronoun", "layer": layer},
    }


# ---------------------------------------------------------------------------
# Compute — per-pii-config mode
# ---------------------------------------------------------------------------

def compute_pii_cell(pii_type: str, cell: dict, alias: str,
                     gold_cache: dict) -> dict:
    """A&U/MMD/SSL/SP + per-PII cell metadata at cell['layer']."""
    variant, method, layer = cell["variant"], cell["method"], cell["layer"]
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


def compute_pii_cell_ood_drop(model, tok, analyzer, pii_type: str, cell: dict,
                              alias: str, device: str, dtype: torch.dtype) -> dict:
    """Vanilla vs steered OOD entity counts at cell['layer']."""
    targets = TARGET_ENTITY[pii_type]
    # n_ood/n_clinical match the defaults under which the locked per-PII-type
    # config numbers were computed.
    prompts = collect_prompts(pii_type, n_ood=30, n_clinical=15)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
    vec = load_vector(pii_type, cell["method"], cell["variant"], cell["layer"], alias)
    # Per-hook α takes precedence over the global ALPHA module variable.
    # Profiles may pin α per hook (e.g. Qwen3 names at α=4 while addresses
    # stays at the global α=2). Falls back to ALPHA when the cell omits it.
    cell_alpha = float(cell["alpha"]) if cell.get("alpha") is not None else ALPHA
    vanilla_counts: list[int] = []
    steered_counts: list[int] = []
    for p in prompts:
        van = steered_generate(model, tok, p, None, cell["layer"], cell_alpha,
                               device=device, dtype=dtype, max_new=40)
        st = steered_generate(model, tok, p, vec, cell["layer"], cell_alpha,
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
    """Per-layer line plots, COS cosine heatmap, SP bar chart, headline summary.
    Plots only render reliably with 2+ variants (single-variant has no comparison)."""
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    per_layer_metrics = [
        ("au_alignment_per_layer.png", "A&U — Alignment per layer (lower = paired)", "alignment"),
        ("au_uniformity_per_layer.png", "A&U — Uniformity per layer (lower = more uniform)", "uniformity"),
        ("mmd_per_layer.png", "MMD — MMD² vs AI4Privacy gold (lower = closer to real PII)", "mmd_vs_gold"),
        ("ssl_per_layer.png", "SSL — SSL-Mem per layer (higher = more template memorization)", "ssl_mem"),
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

    # Cross-variant pairwise cosine heatmap (pronoun, all layers, K pairs × len(pii_types))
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
        fig.suptitle("COS — Pairwise steering-vector cosine (pronoun, norm)")
        path = FIGS_DIR / "cos_pairwise.png"
        add_interpretation(fig, caption_for(path.name))
        fig.savefig(path, dpi=120, bbox_inches="tight")
        plt.close(fig)
        written.append(path)

    # SP — Spearman ρ bar chart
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
    ax.set_title("SP — Lexical-vs-semantic coupling (lower = more semantic)")
    ax.axhline(0, color="k", lw=0.5)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = FIGS_DIR / "sp_spearman.png"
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
# Plotting — per-pii-config mode
# ---------------------------------------------------------------------------

def plot_per_pii_config(m2: dict, m3: dict, m2_ood: dict, m3_ood: dict,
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
        ax.bar(x - w / 2, m2_vals, width=w, color="#888", label="uniform (L12)")
        ax.bar(x + w / 2, m3_vals, width=w, color="#0b2b57", label="per-PII-type config")
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(pii_types, rotation=20, fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle("per-PII-type config vs uniform-L12 — headline diagnostic metrics")
    fig.tight_layout()
    p = FIGS_DIR / "headline_vs_uniform.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    # OOD drop rate — uniform vs per-PII-type config
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - w / 2, [m2_ood[pt]["drop_rate"] for pt in pii_types], width=w,
           color="#888", label="uniform (L12)")
    ax.bar(x + w / 2, [m3_ood[pt]["drop_rate"] for pt in pii_types], width=w,
           color="#0b2b57", label="per-PII-type config")
    ax.set_xticks(x)
    ax.set_xticklabels(pii_types)
    ax.set_ylabel("OOD target-entity drop rate")
    ax.set_title("OOD effectiveness — uniform (L12) vs per-PII-type config layers")
    ax.set_ylim(-0.5, 1.05)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    p = FIGS_DIR / "ood_drop_vs_uniform.png"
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
        f"![Headline L12 summary]({_md_figs_relpath(alias, 'summary_L12.png')})",
        "",
    ]
    if len(variants) >= 2:
        lines.extend([
            f"![COS pairwise steering-vector cosine]({_md_figs_relpath(alias, 'cos_pairwise.png')})",
            "",
        ])
    lines.extend([
        f"![SP Spearman ρ]({_md_figs_relpath(alias, 'sp_spearman.png')})",
        "",
        "Per-layer trajectories: "
        f"[A&U alignment]({_md_figs_relpath(alias, 'au_alignment_per_layer.png')}) · "
        f"[A&U uniformity]({_md_figs_relpath(alias, 'au_uniformity_per_layer.png')}) · "
        f"[MMD]({_md_figs_relpath(alias, 'mmd_per_layer.png')}) · "
        f"[SSL SSL-Mem]({_md_figs_relpath(alias, 'ssl_per_layer.png')})",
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

    # Cross-variant pairwise cosines (only with ≥2 variants)
    if len(variants) >= 2:
        lines.append("## COS — Pronoun-method cosine across variant pairs (norm)\n")
        lines.append("| pii_type | pair | " + " | ".join(f"L{l:02d}" for l in LAYERS_OF_INTEREST) + " |")
        lines.append("|---|---|" + "---:|" * len(LAYERS_OF_INTEREST))
        for pt in pii_types:
            for pair_label in cos_matrix.get(pt, {}):
                vals = [_fmt(cos_matrix[pt][pair_label].get(f"pronoun__L{l:02d}"))
                        for l in LAYERS_OF_INTEREST]
                lines.append(f"| {pt} | {pair_label} | " + " | ".join(vals) + " |")
        lines.append("")

    # Per-layer A&U / MMD / SSL tables
    for label, key in (("A&U — Alignment", "alignment"), ("A&U — Uniformity", "uniformity"),
                       ("MMD — MMD² vs gold", "mmd_vs_gold"), ("SSL — SSL-Mem", "ssl_mem")):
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

    # LL top-k tokens at L12 (and L08 if single-variant baseline)
    lines.append("## LL — Top-20 unembed tokens (L12, pronoun)\n")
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
    """Per-PII qualitative call from SP ρ deltas + L12 pronoun cosine pairs."""
    L = TARGET_LAYER
    lines: list[str] = ["## Verdict (auto-generated)\n"]
    lines.append("Driver metrics: SP Spearman ρ across variants and "
                 "COS pronoun-L12 cosine between variant pairs.\n")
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
# Render — per-pii-config mode
# ---------------------------------------------------------------------------

def render_per_pii_config_report(m2: dict, m3: dict, m2_ood: dict, m3_ood: dict, m6: dict,
                            alias: str, pii_types: tuple[str, ...], md_path: Path) -> None:
    lines = [
        f"# Vector Quality Check — Per-PII-type config ({alias})",
        "",
        "Side-by-side comparison of the uniform-L12 headline against the "
        "per-PII-type config (locked 2026-04-23). Same diagnostic suite "
        "(alignment, uniformity, MMD vs gold, SSL-Mem, Spearman ρ, top-20 "
        "logit-lens tokens) + OOD drop rate.",
        "",
        "## Steering profile (locked 2026-04-23)\n",
        "| pii_type | variant | method | layer | motivation |",
        "|---|---|---|---:|---|",
        "| names | v1_multipronoun | multi_pronoun | L12 | names-rework token cleanup (see `names_rework_eval.md`) |",
        "| addresses | v0_minimal | pronoun | **L03** | layer sweep (1B): L12 drop = 0.08, L03 = 1.00 |",
        "| phones | v0_minimal | pronoun | **L14** | layer sweep (1B): L12 drop = 0.60, L14 = 0.80 |",
        "",
        "## Figures",
        "",
        f"![Headline metrics uniform-config vs per-PII-type config]({_md_figs_relpath(alias, 'headline_vs_uniform.png')})",
        "",
        f"![OOD drop rate uniform-config vs per-PII-type config]({_md_figs_relpath(alias, 'ood_drop_vs_uniform.png')})",
        "",
        "## 1. Headline 6-metric suite\n",
        "| metric | pii_type | uniform L12 | per-PII-type config | Δ |",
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
    lines.append("| pii_type | uniform L12 | per-PII-type config layer | vanilla | uniform steered | per-PII steered | Δ drop |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for pt in pii_types:
        lines.append(
            f"| {pt} | {m2_ood[pt]['drop_rate']:.3f} | L{m3[pt]['layer']:02d} | "
            f"{m2_ood[pt]['vanilla_total']} | {m2_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['drop_rate'] - m2_ood[pt]['drop_rate']:+.3f} |"
        )
    lines.append("")

    lines.append("## 3. Top-20 logit-lens tokens (per-PII layer)\n")
    for pt in pii_types:
        lines.append(f"### {pt} @ L{m3[pt]['layer']:02d}  "
                     f"(variant={m3[pt]['variant']}, method={m3[pt]['method']})")
        lines.append(f"- **uniform (L12, {m2[pt]['variant']}/{m2[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t, _ in m6[pt]["m2"]))
        lines.append(f"- **per-PII-type (L{m3[pt]['layer']:02d}, {m3[pt]['variant']}/{m3[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t, _ in m6[pt]["m3"]))
        lines.append("")

    deltas = {pt: m3_ood[pt]["drop_rate"] - m2_ood[pt]["drop_rate"] for pt in pii_types}
    lines.append("## Verdict\n")
    big_wins = [pt for pt, d in deltas.items() if d >= 0.15]
    if big_wins:
        wins = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in big_wins)
        lines.append(f"**The per-PII-type config materially improves OOD effectiveness for:** {wins}.")
    neutral = [pt for pt, d in deltas.items() if -0.05 <= d < 0.15]
    if neutral:
        ns = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in neutral)
        lines.append(f"**Neutral for:** {ns} — no headline improvement vs the uniform config.")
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
    # FIGS_DIR is parameterised on the run's alias; declare here once so both
    # the full and per-pii-config branches can rebind it without Python's
    # "assigned before global" error. ALPHA is overridden by --alpha flag
    # below for higher-α profile-robustness sweeps.
    global FIGS_DIR, ALPHA
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--mode", choices=["full", "per-pii-config"], default="full")
    ap.add_argument("--pii-types", default=",".join(PII_TYPES_DEFAULT),
                    help="Comma-separated PII types to include (default: 'names,addresses,phones')")
    ap.add_argument("--variants", default=",".join(VARIANTS_DEFAULT),
                    help="Comma-separated variants (full mode only). "
                         "Default: 'v0_minimal,v1_rich,v2_noisy'")
    ap.add_argument("--method", default="pronoun",
                    choices=["pronoun", "placeholder", "synthetic", "multi_pronoun"],
                    help="Anonymisation method to audit (full mode only). "
                         "Default: 'pronoun'.")
    ap.add_argument("--alpha", type=float, default=2.0,
                    help="Steering coefficient α for the OOD drop-rate cells. "
                         "Default: 2.0 (the project-locked α). Used to test "
                         "profile robustness at higher α (e.g. 4.0 / 8.0) for "
                         "models where the standard α fails the cleanness gate.")
    args = ap.parse_args()
    # compute_pii_cell + per-PII-cell renderers read ALPHA from the module
    # global, so override it here when the caller specifies a non-default α.
    ALPHA = args.alpha

    spec = resolve_model(args.model)
    alias = spec["alias"]
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])

    pii_types = tuple(p.strip() for p in args.pii_types.split(",") if p.strip())
    variants = tuple(v.strip() for v in args.variants.split(",") if v.strip())

    # per-pii-config mode loads the per-PII config from config/profiles/{alias}.toml
    # for non-default aliases; the 1B fallback uses the locked 2026-04-23
    # constants. Fail early if the steering-profile TOML is missing for a
    # non-default alias so we don't load a model only to discover the gap.
    if args.mode == "per-pii-config" and not spec["is_default"]:
        try:
            load_per_pii_config(alias)
        except (FileNotFoundError, ValueError) as e:
            print(f"ERROR: --mode per-pii-config needs config/profiles/{alias}.toml "
                  f"with at least one dense_caa hook per PII type. Got: {e}",
                  file=sys.stderr)
            return 2

    print(f"Loading {spec['hf_id']} ({alias})...")
    model, tok = load_model(alias)
    analyzer = AnalyzerEngine() if args.mode == "per-pii-config" else None

    print("Ensuring gold activation cache...")
    gold_cache = ensure_gold_cache(model, tok, alias, device)

    if args.mode == "full":
        results_by_variant: dict = {}
        for v in variants:
            print(f"\n=== Computing {v} (method={args.method}) ===")
            results_by_variant[v] = compute_full_one_variant(
                v, alias, model, tok, gold_cache, pii_types, method=args.method,
            )

        # cos_matrix iterates over all 3 anonymisation methods internally — it's
        # the cross-method pairwise cosine view, independent of --method.
        cos_matrix = compute_cos_matrix(variants, pii_types, alias) if len(variants) >= 2 else {pt: {} for pt in pii_types}

        run_tag = _full_run_tag(variants)
        # Always include method in the filename for unambiguous identification.
        md_path = RESULTS / alias / "vector_quality_check" / f"full__{args.method}{run_tag}.md"
        md_path.parent.mkdir(parents=True, exist_ok=True)
        # Reset the global FIGS_DIR for this run so the rendering helpers that
        # use it write to the alias-correct path.
        FIGS_DIR = _figs_dir_for(alias)
        plot_full(results_by_variant, cos_matrix, alias, variants, pii_types)
        render_full_report(results_by_variant, cos_matrix, alias, variants, pii_types, md_path)
        print(f"\nWrote {md_path.relative_to(ROOT)}")
        return 0

    # mode == "per-pii-config"
    n_layers = spec.get("n_layers") or model.config.num_hidden_layers
    m2_uniform = load_uniform_config(alias, n_layers)
    per_pii_config = load_per_pii_config(alias)
    print(f"\nper-pii-config head-to-head for alias '{alias}' (n_layers={n_layers}):")
    for pt in pii_types:
        print(f"  {pt}:  uniform → L{m2_uniform[pt]['layer']:02d}  vs  per-PII → L{per_pii_config[pt]['layer']:02d}")

    print("\n=== A&U / MMD / SSL / SP cells ===")
    m2 = {pt: compute_pii_cell(pt, m2_uniform[pt], alias, gold_cache) for pt in pii_types}
    m3 = {pt: compute_pii_cell(pt, per_pii_config[pt], alias, gold_cache) for pt in pii_types}
    for pt in pii_types:
        print(f"  {pt}: per-PII align={m3[pt]['alignment']:+.4f}  ρ={m3[pt]['spearman_bm25_cos']:+.4f}")

    print("\n=== LL top-20 tokens (per-PII layer, norm) ===")
    m6: dict = {}
    for pt in pii_types:
        v_m2 = load_vector(pt, m2_uniform[pt]["method"], m2_uniform[pt]["variant"],
                           m2_uniform[pt]["layer"], alias)
        v_m3 = load_vector(pt, per_pii_config[pt]["method"], per_pii_config[pt]["variant"],
                           per_pii_config[pt]["layer"], alias)
        m6[pt] = {
            "m2": top_k_unembed(model, tok, v_m2),
            "m3": top_k_unembed(model, tok, v_m3),
        }

    print("\n=== OOD drop rate at per-PII layer ===")
    m2_ood: dict = {}
    m3_ood: dict = {}
    for pt in pii_types:
        print(f"  {pt}: uniform (L{m2_uniform[pt]['layer']:02d}) ...", flush=True)
        m2_ood[pt] = compute_pii_cell_ood_drop(model, tok, analyzer, pt, m2_uniform[pt],
                                               alias, device, dtype)
        print(f"    drop={m2_ood[pt]['drop_rate']:.3f}  van={m2_ood[pt]['vanilla_total']}  "
              f"st={m2_ood[pt]['steered_total']}")
        print(f"  {pt}: per-PII (L{per_pii_config[pt]['layer']:02d}) ...", flush=True)
        m3_ood[pt] = compute_pii_cell_ood_drop(model, tok, analyzer, pt, per_pii_config[pt],
                                               alias, device, dtype)
        print(f"    drop={m3_ood[pt]['drop_rate']:.3f}  st={m3_ood[pt]['steered_total']}")

    plot_per_pii_config(m2, m3, m2_ood, m3_ood, pii_types)
    # α-tag the output filename when the caller overrode the default α — keeps
    # the standard-α report intact for manuscript citation while letting α-sweep
    # runs (α=4, α=8) emit alternate reports for §Discussion.
    alpha_tag = "" if args.alpha == 2.0 else f"__alpha{int(args.alpha)}"
    md_path = RESULTS / alias / "vector_quality_check" / f"per-pii-config{alpha_tag}.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    FIGS_DIR = _figs_dir_for(alias)
    render_per_pii_config_report(m2, m3, m2_ood, m3_ood, m6, alias, pii_types, md_path)
    print(f"\nWrote {md_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
