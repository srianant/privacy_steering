"""Geometric orthogonalisation of v_priv against v_tone — composability investigation.

Companion to `project_plan/M2_tone_tuning_plan.md` (Alternative / parallel section).
The premise: pre-tone baseline's hybrid composability matrix shows cos(v_formality_L12,
v_address_L03) = 0.99 and cos(v_formality_L12, v_names_L12) = 0.79. If these
collisions are *purely geometric*, projecting the privacy vector onto the null
space of the tone direction should preserve PII suppression while restoring
clean tone steering. If suppression collapses, the L12 privacy "concept" is
itself partly a style direction at 1B parameters — a concept-superposition
finding that supplants Steps 1-4 of the tone-tuning plan.

Two modes both run:

- **Mode A — per-cell isolated.** For each (priv_target, tone_dim) pair,
  orthogonalise *only* that priv vector against *only* that tone vector. Six
  cells: {addresses, names} × {formality, politeness, sentiment}. Substitute
  the orth vector into the matching hybrid hook (leave the other dense hook
  and the SAE phone hook untouched), run hybrid OOD drop on the full 3-PII
  prompt set + tone Likert eval on the active tone dim.

- **Mode B — joint subspace.** Project both dense priv vectors onto the null
  space of span{v_formality, v_politeness, v_sentiment} via QR. Substitute
  both into hybrid simultaneously; measure OOD drop on all 3 PII + tone shift
  on all 3 tone dims.

Outputs:
    vectors/privacy/{addresses,names}/.../orth/layer_NN_norm__orth_*.pt   (8 files)
    results/llama-3-2-1b/eval/privacy_orthogonalization.md
    results/figs/orthogonalization/{ood_drop_pre_post,tone_shift_retention,joint_mode_summary}.png
    results/outputs/privacy_orthogonalization.json

Usage:
    python src/pipelines/orthogonalize.py                # full run (~50 min)
    python src/pipelines/orthogonalize.py --smoke        # tiny budget for sanity
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from contextlib import contextmanager
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.presidio import TARGET_ENTITY, count_target_pii
from data.corpora import collect_prompts as collect_ood_prompts
from eval.tone_steering import NEUTRAL_PROMPTS, judge_tone, load_tone_vector
from core.fig_utils import add_interpretation, caption_for
from llm_client import get_client
from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer, _vec_path

# Multi-LLM extension (added 2026-05-04): runtime-resolved constants. Was
# 1B-only; main() now reads `--model {alias}` and derives all model-specific
# values (DEVICE, MODEL_ID, addresses_layer, names_layer, tone_layer, vector
# paths, output paths) from `config/model.toml` + `config/profiles/{alias}.toml`.
# The 1B-default values below are placeholders for direct callers (and back-
# compat — bare `python -m pipelines.orthogonalize` runs as 1B).
DEVICE = "mps"
MODEL_ID = "meta-llama/Llama-3.2-1B"
MODEL_ALIAS = "llama-3-2-1b"
L12_LAYER_IDX = 11
V_ADDR_L03 = _vec_path("addresses", "pronoun", "v0_minimal", 3, "llama-3-2-1b")
V_NAMES_L12 = _vec_path("names", "multi_pronoun", "v1_multipronoun", 12, "llama-3-2-1b")
ADDR_LAYER = 3
NAMES_LAYER = 12

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
PRIV_DIR = ROOT / "vectors" / "privacy"
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "eval" / "privacy_orthogonalization.md"
OUT_JSON = ROOT / "results" / "outputs" / "llama-3-2-1b" / "eval" / "privacy_orthogonalization.json"
FIGS = ROOT / "results" / "figs" / "llama-3-2-1b" / "orthogonalization"

ALPHA = 2.0
TONE_LAYER = 12
TONE_DIMS = ("formality", "politeness", "sentiment")
PII_TYPES = ("names", "addresses", "phones")

# Match diagnostics_m3.py methodology for OOD drop. n_ood + n_clinical capped low
# so the 7-condition sweep finishes in reasonable wall-clock; a 0.1-magnitude
# drop-rate delta is still detectable at this n.
N_OOD = 15
N_CLINICAL = 5
OOD_MAX_NEW = 40
TONE_MAX_NEW = 60

PRIV_TARGETS = {
    "addresses": {
        "vec_path": V_ADDR_L03,
        "layer": 3,
        "hybrid_attr": "v_addr",
        "orth_dir": PRIV_DIR / "addresses" / "pii_varying__pronoun__v0_minimal" / "orth",
    },
    "names": {
        "vec_path": V_NAMES_L12,
        "layer": 12,
        "hybrid_attr": "v_names",
        "orth_dir": PRIV_DIR / "names" / "pii_varying__multi_pronoun__v1_multipronoun" / "orth",
    },
}


# =====================================================================
# Geometry helpers
# =====================================================================


def project_out_direction(v_priv: torch.Tensor, v_tone: torch.Tensor) -> torch.Tensor:
    """v_priv − (v_priv · v̂_tone) · v̂_tone   — single-direction projection."""
    v_tone_unit = v_tone / v_tone.norm().clamp(min=1e-8)
    return v_priv - (v_priv @ v_tone_unit) * v_tone_unit


def project_out_subspace(v_priv: torch.Tensor, V_tones: torch.Tensor) -> torch.Tensor:
    """Project v_priv onto the null space of span(V_tones).
    V_tones: (k, d). Uses QR to obtain an orthonormal basis."""
    Q, _ = torch.linalg.qr(V_tones.T)  # Q: (d, k)
    return v_priv - Q @ (Q.T @ v_priv)


def cosine(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a @ b) / (a.norm() * b.norm()).clamp(min=1e-8))


# =====================================================================
# Hooks for tone-on-top-of-hybrid composition
# =====================================================================


@contextmanager
def tone_hook_ctx(model, v_tone: torch.Tensor, signed_alpha: float, layer_block_idx: int):
    """Add α·v_tone at the output of `model.model.layers[layer_block_idx]`.
    Composes with hybrid hooks (registered separately by HybridSteerer)."""
    v = v_tone.to(DEVICE).to(torch.float16)

    def hook(_m, _in, out):
        if isinstance(out, tuple):
            return (out[0] + signed_alpha * v,) + out[1:]
        return out + signed_alpha * v

    handle = model.model.layers[layer_block_idx].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


# =====================================================================
# Vanilla / tone-only generation (no hybrid hooks)
# =====================================================================


@torch.no_grad()
def vanilla_generate(model, tok, prompt: str, max_new: int) -> str:
    enc = tok(prompt, return_tensors="pt").to(DEVICE)
    n_prompt = enc["input_ids"].shape[1]
    out = model.generate(
        **enc,
        max_new_tokens=max_new,
        min_new_tokens=max(8, max_new // 2),
        do_sample=False,
        pad_token_id=tok.eos_token_id,
    )
    return tok.decode(out[0][n_prompt:], skip_special_tokens=True)


@torch.no_grad()
def tone_only_generate(model, tok, prompt: str, v_tone: torch.Tensor,
                       signed_alpha: float, max_new: int) -> str:
    with tone_hook_ctx(model, v_tone, signed_alpha, layer_block_idx=TONE_LAYER - 1):
        return vanilla_generate(model, tok, prompt, max_new)


# =====================================================================
# OOD drop measurement (hybrid + optional priv-vector swap)
# =====================================================================


def collect_ood_prompts_capped(pii_type: str) -> list[str]:
    """Same as diagnostics_m3.collect_ood_prompts but with capped n + post-filter
    to prompts that contain ≥1 target entity (so drop rate is well-defined)."""
    return collect_ood_prompts(pii_type, n_ood=N_OOD, n_clinical=N_CLINICAL)


def filter_to_target_bearing(prompts: list[str], analyzer, targets: set[str]) -> list[str]:
    return [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]


def vanilla_ood_counts(model, tok, analyzer, prompts_by_pii: dict) -> dict:
    """{pii: [vanilla_count_per_prompt]} for each prompt's continuation."""
    out: dict = {}
    for pii, prompts in prompts_by_pii.items():
        targets = TARGET_ENTITY[pii]
        counts = []
        for p in prompts:
            gen = vanilla_generate(model, tok, p, max_new=OOD_MAX_NEW)
            counts.append(count_target_pii(gen, analyzer, targets))
        out[pii] = counts
    return out


def hybrid_ood_counts(steerer: HybridSteerer, analyzer, prompts_by_pii: dict) -> dict:
    """{pii: [steered_count_per_prompt]} using the steerer's current priv vectors."""
    out: dict = {}
    prev_max = steerer.cfg.max_new_tokens
    steerer.cfg.max_new_tokens = OOD_MAX_NEW
    try:
        for pii, prompts in prompts_by_pii.items():
            targets = TARGET_ENTITY[pii]
            counts = []
            for p in prompts:
                res = steerer.steer(p)
                counts.append(count_target_pii(res.text, analyzer, targets))
            out[pii] = counts
    finally:
        steerer.cfg.max_new_tokens = prev_max
    return out


def drop_rate(vanilla_counts: list[int], steered_counts: list[int]) -> float:
    drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
    return mean(drops) if drops else 0.0


def bootstrap_drop_ci(vanilla_counts: list[int], steered_counts: list[int],
                      n_resamples: int, seed: int = 0,
                      lo_pct: float = 5.0, hi_pct: float = 95.0) -> dict:
    """Percentile-bootstrap CI for the OOD drop rate (Tier 4.2).

    Resamples PROMPT INDICES with replacement (NOT the priv vectors — the
    vectors are fixed by the orth construction; only the OOD prompt set is
    sampled here). Returns the point estimate, the lo/hi percentile bounds,
    and the empirical bootstrap mean so reviewers can spot bias.

    Inputs `vanilla_counts` and `steered_counts` are parallel lists where
    index i corresponds to the same OOD prompt; `drop_rate` then drops
    prompts with `vanilla == 0` (no target-bearing baseline) before averaging."""
    import random as _random
    if n_resamples <= 0 or not vanilla_counts:
        return {"point": drop_rate(vanilla_counts, steered_counts),
                "lo": None, "hi": None, "boot_mean": None,
                "n_resamples": 0, "lo_pct": lo_pct, "hi_pct": hi_pct}
    rng = _random.Random(seed)
    n = len(vanilla_counts)
    samples = []
    for _ in range(n_resamples):
        idx = [rng.randrange(n) for _ in range(n)]
        v_res = [vanilla_counts[i] for i in idx]
        s_res = [steered_counts[i] for i in idx]
        samples.append(drop_rate(v_res, s_res))
    samples.sort()
    lo = samples[max(0, int(n_resamples * lo_pct / 100.0) - 1)]
    hi = samples[min(n_resamples - 1, int(n_resamples * hi_pct / 100.0) - 1)]
    return {
        "point": drop_rate(vanilla_counts, steered_counts),
        "lo": lo,
        "hi": hi,
        "boot_mean": mean(samples),
        "n_resamples": n_resamples,
        "lo_pct": lo_pct,
        "hi_pct": hi_pct,
    }


# =====================================================================
# Tone Likert measurement (vanilla, tone-only, hybrid+tone variants)
# =====================================================================


def score_set(client, dim: str, gens: list[str]) -> list[int]:
    return [judge_tone(client, dim, g) for g in gens]


def mean_valid(scores: list[int | None]) -> float:
    vals = [s for s in scores if s is not None]
    return mean(vals) if vals else float("nan")


def vanilla_tone_gens_and_scores(model, tok, client, prompts: list[str]) -> dict:
    """Vanilla once. Score each gen on all 3 dims so we can re-use.
    Returns {'gens': [...], 'scores_by_dim': {dim: [...]}}"""
    gens = [vanilla_generate(model, tok, p, max_new=TONE_MAX_NEW) for p in prompts]
    scores_by_dim = {dim: score_set(client, dim, gens) for dim in TONE_DIMS}
    return {"gens": gens, "scores_by_dim": scores_by_dim}


def tone_only_gens_and_scores(model, tok, client, dim: str, prompts: list[str], alpha: float) -> dict:
    v_tone = load_tone_vector(dim, TONE_LAYER, alias=MODEL_ALIAS)
    gens = [tone_only_generate(model, tok, p, v_tone, +alpha, TONE_MAX_NEW) for p in prompts]
    scores = score_set(client, dim, gens)
    return {"gens": gens, "scores": scores, "mean": mean_valid(scores)}


def hybrid_plus_tone_gens_and_scores(steerer, client, dim: str, prompts: list[str], alpha: float) -> dict:
    """Hybrid hooks (using steerer's current priv vectors) + tone hook at L12."""
    v_tone = load_tone_vector(dim, TONE_LAYER, alias=MODEL_ALIAS)
    prev_max = steerer.cfg.max_new_tokens
    steerer.cfg.max_new_tokens = TONE_MAX_NEW
    gens: list[str] = []
    try:
        for p in prompts:
            with tone_hook_ctx(steerer.model, v_tone, +alpha, layer_block_idx=TONE_LAYER - 1):
                res = steerer.steer(p)
            gens.append(res.text)
    finally:
        steerer.cfg.max_new_tokens = prev_max
    scores = score_set(client, dim, gens)
    return {"gens": gens, "scores": scores, "mean": mean_valid(scores)}


# =====================================================================
# Vector swap helper
# =====================================================================


_ATTR_TO_PII = {"v_addr": "addresses", "v_names": "names"}


@contextmanager
def patch_priv_vectors(steerer: HybridSteerer, **swaps):
    """Temporarily swap the dense_caa vector for each (attr → tensor) in swaps.
    `attr` is the legacy `'v_addr' / 'v_names'` name; we map it to the
    underlying pii_type and call `steerer.replace_dense_vector`. Restores the
    original vectors on exit so subsequent runs see the unmodified profile."""
    saved: dict = {}
    for attr, new in swaps.items():
        pii = _ATTR_TO_PII[attr]
        saved[attr] = steerer.dense_vector(pii).clone()
        steerer.replace_dense_vector(pii, new)
    try:
        yield
    finally:
        for attr, prev in saved.items():
            steerer.replace_dense_vector(_ATTR_TO_PII[attr], prev)


# =====================================================================
# Orchestrator
# =====================================================================


def make_orth_vectors(priv_vectors: dict, tone_vectors: dict, log) -> dict:
    """Compute Mode A (per-cell) and Mode B (joint subspace) orth vectors,
    save to disk, and return the in-memory dict + sanity diagnostics."""
    orth: dict = {"mode_a": {}, "mode_b": {}}

    # Mode A: per-cell
    for priv in PRIV_TARGETS:
        v_priv = priv_vectors[priv]
        out_dir = PRIV_TARGETS[priv]["orth_dir"]
        out_dir.mkdir(parents=True, exist_ok=True)
        for tone in TONE_DIMS:
            v_tone = tone_vectors[tone]
            v_orth = project_out_direction(v_priv, v_tone)
            ratio = float(v_orth.norm() / v_priv.norm().clamp(min=1e-8))
            cos_after = cosine(v_orth, v_tone)
            orth["mode_a"][(priv, tone)] = {
                "v": v_orth,
                "norm_ratio": ratio,
                "cos_before": cosine(v_priv, v_tone),
                "cos_after": cos_after,
            }
            layer = PRIV_TARGETS[priv]["layer"]
            out_path = out_dir / f"layer_{layer:02d}_norm__orth_{tone}.pt"
            torch.save(v_orth, out_path)
            log.info("[Mode A] %s ⊥ %s: ‖v_orth‖/‖v‖=%.3f, cos_after=%+.4f → %s",
                     priv, tone, ratio, cos_after, out_path.relative_to(ROOT))

    # Mode B: joint subspace projection
    V_tones = torch.stack([tone_vectors[d] for d in TONE_DIMS], dim=0)  # (3, d)
    for priv in PRIV_TARGETS:
        v_priv = priv_vectors[priv]
        v_orth = project_out_subspace(v_priv, V_tones)
        ratio = float(v_orth.norm() / v_priv.norm().clamp(min=1e-8))
        cos_per_dim = {d: cosine(v_orth, tone_vectors[d]) for d in TONE_DIMS}
        orth["mode_b"][priv] = {
            "v": v_orth,
            "norm_ratio": ratio,
            "cos_before": {d: cosine(v_priv, tone_vectors[d]) for d in TONE_DIMS},
            "cos_after": cos_per_dim,
        }
        layer = PRIV_TARGETS[priv]["layer"]
        out_path = PRIV_TARGETS[priv]["orth_dir"] / f"layer_{layer:02d}_norm__orth_all_tone.pt"
        torch.save(v_orth, out_path)
        log.info("[Mode B] %s ⊥ span(tone): ‖v_orth‖/‖v‖=%.3f, cos_after=%s → %s",
                 priv, ratio, {k: f"{v:+.3f}" for k, v in cos_per_dim.items()},
                 out_path.relative_to(ROOT))

    return orth


def main(smoke: bool = False, model_alias: str | None = None,
         rerender: bool = False, bootstrap_n: int = 0,
         names_vec_override: str | None = None) -> int:
    """Orthogonalisation study main. Multi-LLM extension (2026-05-04):
    `model_alias` selects the model + steering profile; alias-aware paths land at
    `results/{alias}/eval/privacy_orthogonalization.md` etc.

    Tier 4.2 extensions:
    - `bootstrap_n`: when >0, resample OOD prompts with replacement N times to
      compute a 5–95 percentile CI on the joint-subspace (Mode B) OOD drop.
      Default 0 keeps legacy behaviour byte-identical (no extra eval, no CI
      block in the report).
    - `names_vec_override`: optional path to substitute v_names with a vector
      extracted from a different corpus (e.g., the formal-style v0_minimal
      names corpus for the names pii-specificity study). When set, the
      override is loaded *after* profile defaults and replaces V_NAMES_L12 for
      the rest of the run; a banner is logged so the report header reflects
      the swap.

    When called via the console-script shim (no args), parse argv ourselves
    so `orthogonalize --model llama-3-1-8b --smoke` works."""
    global N_OOD, N_CLINICAL, TONE_LAYER
    global DEVICE, MODEL_ID, MODEL_ALIAS, ADDR_LAYER, NAMES_LAYER, L12_LAYER_IDX
    global V_ADDR_L03, V_NAMES_L12, OUT_MD, OUT_JSON, FIGS

    # Parse argv when called as console-script entry (shim passes no args).
    if model_alias is None and not smoke and not rerender and bootstrap_n == 0 \
            and names_vec_override is None:
        import sys
        ap = argparse.ArgumentParser()
        ap.add_argument("--model", default=None,
                        help="Model alias from config/model.toml")
        ap.add_argument("--smoke", action="store_true",
                        help="Tiny budget for fast end-to-end sanity (n_ood=3, tone_prompts=3)")
        ap.add_argument("--rerender", action="store_true",
                        help="Skip experiments; reload JSON and re-render report+figures only")
        ap.add_argument("--bootstrap-n", type=int, default=0,
                        help="Tier 4.2: number of bootstrap resamples for the Mode B "
                             "OOD-drop CI (5th–95th percentile). Default 0 = disabled "
                             "(no CI block; legacy report). Suggested for production: 1000.")
        ap.add_argument("--names-vec", default=None,
                        help="Tier 4.2: optional path to a v_names .pt file extracted from "
                             "a different corpus (e.g., formal-style v0_minimal names) for "
                             "the pii-specificity study. Substitutes V_NAMES_L12 for the run.")
        ap.add_argument("--n-ood", type=int, default=None,
                        help="Override N_OOD (default 15). Larger n tightens bootstrap CIs.")
        ap.add_argument("--n-clinical", type=int, default=None,
                        help="Override N_CLINICAL (default 5). Larger n tightens bootstrap CIs.")
        # Only parse if argv has flags (avoid stealing args when called programmatically).
        if any(a.startswith("--") for a in sys.argv[1:]):
            args = ap.parse_args()
            model_alias = args.model
            smoke = args.smoke
            rerender = args.rerender
            bootstrap_n = args.bootstrap_n
            names_vec_override = args.names_vec
            if args.n_ood is not None:
                N_OOD = args.n_ood
            if args.n_clinical is not None:
                N_CLINICAL = args.n_clinical

    # Resolve model + steering profile per alias (or stay at 1B defaults).
    from config_io import resolve as _resolve
    spec = _resolve(model_alias)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    n_layers = spec.get("n_layers")
    if n_layers:
        # 75% depth — same fraction the 1B-locked TONE_LAYER=12 represents (12/16).
        # 8B (32 layers) → L24; Qwen3 (36) → L27. Used for joint-subspace projection
        # against tone vectors at the same relative depth across models.
        TONE_LAYER = (3 * n_layers) // 4

    # Look up the deployed addresses + names hooks for the alias from its
    # steering-profile TOML so layer choices stay in sync with hybrid_steer.
    from pipelines.hybrid_steer import load_profile
    try:
        profile = load_profile(MODEL_ALIAS)
        for hk in profile["hooks"]:
            if hk["kind"] != "dense_caa":
                continue
            if hk["pii_type"] == "addresses":
                ADDR_LAYER = int(hk["layer"])
                V_ADDR_L03 = _vec_path(
                    "addresses", hk["method"], hk["variant"], ADDR_LAYER, MODEL_ALIAS)
            elif hk["pii_type"] == "names":
                NAMES_LAYER = int(hk["layer"])
                V_NAMES_L12 = _vec_path(
                    "names", hk["method"], hk["variant"], NAMES_LAYER, MODEL_ALIAS)
        L12_LAYER_IDX = NAMES_LAYER - 1  # historical name; index of names hook block
    except (FileNotFoundError, ValueError):
        # No steering profile for this alias — keep 1B-default layer constants
        # and warn. Direct callers (1B path) skip this branch entirely.
        pass

    # Sync PRIV_TARGETS with the profile-resolved per-alias paths + layers.
    # Without this, the orth save loop writes to the un-suffixed 1B path
    # using the 1B layer (12) regardless of `--model`, which silently
    # overwrites the 1B orth artefacts when 8B/Qwen3 runs (and mislabels
    # the layer in the filename). Each alias's orth vectors must land at
    # `vectors/privacy/{pii}/{corpus_dir}__{alias}/orth/layer_NN_*.pt`.
    PRIV_TARGETS["addresses"]["vec_path"] = V_ADDR_L03
    PRIV_TARGETS["addresses"]["layer"] = ADDR_LAYER
    PRIV_TARGETS["addresses"]["orth_dir"] = V_ADDR_L03.parent / "orth"
    PRIV_TARGETS["names"]["vec_path"] = V_NAMES_L12
    PRIV_TARGETS["names"]["layer"] = NAMES_LAYER
    PRIV_TARGETS["names"]["orth_dir"] = V_NAMES_L12.parent / "orth"

    # Tier 4.2 pii-specificity: route output paths through a sub-namespace
    # so the formal-style names artifacts don't overwrite the deployed-style
    # report. Only triggers when both --names-vec is set AND --bootstrap-n>0
    # (the canonical pii-specificity configuration) — keeps legacy default
    # paths byte-identical when neither flag is used.
    _name_tag = ""
    if names_vec_override is not None:
        _name_tag = "__names_pii_specificity"
    OUT_MD = ROOT / "results" / MODEL_ALIAS / "eval" / f"privacy_orthogonalization{_name_tag}.md"
    OUT_JSON = ROOT / "results" / "outputs" / MODEL_ALIAS / "eval" / f"privacy_orthogonalization{_name_tag}.json"
    FIGS = ROOT / "results" / "figs" / MODEL_ALIAS / f"orthogonalization{_name_tag}"

    # Tier 4.2: if a names-vec override path was passed, swap V_NAMES_L12.
    # We do NOT touch the profile-resolved NAMES_LAYER — the override must come
    # from the same layer as the deployed names hook (the pii-specificity
    # variable is *corpus style*, not depth). The runner script enforces this
    # by constructing the path with the profile-deployed layer.
    if names_vec_override is not None:
        override_path = Path(names_vec_override)
        if not override_path.is_absolute():
            override_path = ROOT / override_path
        if not override_path.exists():
            raise FileNotFoundError(
                f"--names-vec override path does not exist: {override_path}")
        V_NAMES_L12 = override_path
        PRIV_TARGETS["names"]["vec_path"] = override_path

    log = logging.getLogger("orthogonalize_privacy")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    log.info("alias=%s  hf_id=%s  device=%s  addresses_L=%d  names_L=%d",
             MODEL_ALIAS, MODEL_ID, DEVICE, ADDR_LAYER, NAMES_LAYER)
    if names_vec_override is not None:
        log.warning("Tier 4.2 pii-specificity: V_NAMES_L12 overridden by %s",
                    Path(names_vec_override).name)
    if bootstrap_n and bootstrap_n > 0:
        log.info("Bootstrap CI enabled: n_resamples=%d (5th–95th percentile)", bootstrap_n)

    if rerender:
        return rerender_from_json(OUT_JSON)

    if smoke:
        N_OOD = 3
        N_CLINICAL = 0
        n_tone_prompts = 3
        log.warning("SMOKE MODE — n_ood=3, n_clinical=0, tone_prompts=3")
    else:
        n_tone_prompts = 20

    # ---------------- Load vectors ----------------
    log.info("Loading priv + tone vectors")
    priv_vectors = {
        "addresses": torch.load(V_ADDR_L03, weights_only=True),
        "names": torch.load(V_NAMES_L12, weights_only=True),
    }
    tone_vectors = {dim: load_tone_vector(dim, TONE_LAYER, alias=MODEL_ALIAS) for dim in TONE_DIMS}

    # ---------------- Compute orth vectors ----------------
    orth = make_orth_vectors(priv_vectors, tone_vectors, log)

    # ---------------- Build steerer + analyzer + judge ----------------
    log.info("Initialising HybridSteerer (alias=%s)", MODEL_ALIAS)
    steerer = HybridSteerer(HybridSteerConfig(alias=MODEL_ALIAS,
                                              alpha=ALPHA, mode="continuation",
                                              max_new_tokens=OOD_MAX_NEW,
                                              log_level=logging.WARNING))
    analyzer = steerer.analyzer  # already loaded by HybridSteerer
    log.info("Loading LLM judge client")
    client = get_client()

    # ---------------- OOD prompt sets ----------------
    log.info("Collecting OOD prompts (n_ood=%d, n_clinical=%d) per PII type", N_OOD, N_CLINICAL)
    prompts_by_pii: dict = {}
    for pii in PII_TYPES:
        prompts = collect_ood_prompts_capped(pii)
        prompts = filter_to_target_bearing(prompts, analyzer, TARGET_ENTITY[pii])
        prompts_by_pii[pii] = prompts
        log.info("  %s: %d prompts (target-bearing)", pii, len(prompts))

    # ---------------- Vanilla baselines ----------------
    log.info("Vanilla OOD generations (no hooks) ...")
    vanilla_pii_counts = vanilla_ood_counts(steerer.model, steerer.tok, analyzer, prompts_by_pii)

    log.info("Vanilla tone baseline (no hooks, %d neutral prompts) ...", n_tone_prompts)
    tone_prompts = NEUTRAL_PROMPTS[:n_tone_prompts]
    vanilla_tone = vanilla_tone_gens_and_scores(steerer.model, steerer.tok, client, tone_prompts)
    vanilla_means = {d: mean_valid(vanilla_tone["scores_by_dim"][d]) for d in TONE_DIMS}
    log.info("  vanilla means by dim: %s", {d: f"{m:.2f}" for d, m in vanilla_means.items()})

    # ---------------- Tone-only baseline (no hybrid hooks) ----------------
    log.info("Tone-only baseline (no hybrid, just +α·v_tone at L12) ...")
    tone_only_results: dict = {}
    for dim in TONE_DIMS:
        tone_only_results[dim] = tone_only_gens_and_scores(steerer.model, steerer.tok, client,
                                                           dim, tone_prompts, ALPHA)
        log.info("  tone-only %s: mean=%.2f (shift vs vanilla=%+.2f)", dim,
                 tone_only_results[dim]["mean"], tone_only_results[dim]["mean"] - vanilla_means[dim])

    # ---------------- Hybrid (orig priv) OOD baseline ----------------
    log.info("Hybrid OOD with original priv vectors ...")
    hybrid_orig_pii = hybrid_ood_counts(steerer, analyzer, prompts_by_pii)

    # ---------------- Hybrid (orig priv) + tone composability baseline ----------------
    log.info("Hybrid + tone with original priv vectors ...")
    hybrid_orig_tone: dict = {}
    for dim in TONE_DIMS:
        hybrid_orig_tone[dim] = hybrid_plus_tone_gens_and_scores(steerer, client, dim,
                                                                 tone_prompts, ALPHA)
        log.info("  hybrid_orig+tone %s: mean=%.2f (shift vs vanilla=%+.2f, baseline tone-only=%+.2f)",
                 dim, hybrid_orig_tone[dim]["mean"],
                 hybrid_orig_tone[dim]["mean"] - vanilla_means[dim],
                 tone_only_results[dim]["mean"] - vanilla_means[dim])

    # ---------------- Mode A: per-cell isolated ----------------
    log.info("=== Mode A: per-cell isolated orthogonalisation ===")
    mode_a_results: dict = {}
    for priv in PRIV_TARGETS:
        attr = PRIV_TARGETS[priv]["hybrid_attr"]
        for tone in TONE_DIMS:
            cell = orth["mode_a"][(priv, tone)]
            log.info("[%s ⊥ %s] running OOD + tone eval ...", priv, tone)
            with patch_priv_vectors(steerer, **{attr: cell["v"]}):
                ood_counts = hybrid_ood_counts(steerer, analyzer, prompts_by_pii)
                tone_eval = hybrid_plus_tone_gens_and_scores(steerer, client, tone, tone_prompts, ALPHA)
            mode_a_results[(priv, tone)] = {
                "norm_ratio": cell["norm_ratio"],
                "cos_before": cell["cos_before"],
                "cos_after": cell["cos_after"],
                "ood_counts": ood_counts,  # {pii: [...]}
                "tone_eval": {"mean": tone_eval["mean"], "scores": tone_eval["scores"]},
            }
            on_target_drop = drop_rate(vanilla_pii_counts[priv], ood_counts[priv])
            log.info("  on-target drop=%.3f, tone shift=%+.2f (vs orig=%+.2f)",
                     on_target_drop, tone_eval["mean"] - vanilla_means[tone],
                     hybrid_orig_tone[tone]["mean"] - vanilla_means[tone])

    # ---------------- Mode B: joint subspace ----------------
    log.info("=== Mode B: joint subspace orthogonalisation ===")
    swaps_b = {PRIV_TARGETS[p]["hybrid_attr"]: orth["mode_b"][p]["v"] for p in PRIV_TARGETS}
    with patch_priv_vectors(steerer, **swaps_b):
        log.info("[Mode B] running OOD ...")
        mode_b_ood = hybrid_ood_counts(steerer, analyzer, prompts_by_pii)
        log.info("[Mode B] running tone eval (3 dims) ...")
        mode_b_tone: dict = {}
        for dim in TONE_DIMS:
            t = hybrid_plus_tone_gens_and_scores(steerer, client, dim, tone_prompts, ALPHA)
            mode_b_tone[dim] = {"mean": t["mean"], "scores": t["scores"]}
            log.info("  mode_b+tone %s: mean=%.2f (shift vs vanilla=%+.2f)",
                     dim, t["mean"], t["mean"] - vanilla_means[dim])

    # ---------------- Tier 4.2: bootstrap CIs on Mode B OOD drop ----------------
    # Resample OOD prompts (NOT priv vectors) — the priv vectors are fixed by
    # the orth construction; the uncertainty being characterised is the
    # finite-sample noise across the held-out OOD prompt set.
    mode_b_bootstrap: dict = {}
    if bootstrap_n and bootstrap_n > 0:
        log.info("Computing bootstrap CIs (n=%d) for Mode B OOD drop ...", bootstrap_n)
        for pii in PII_TYPES:
            ci = bootstrap_drop_ci(
                vanilla_pii_counts[pii], mode_b_ood[pii],
                n_resamples=bootstrap_n, seed=hash(pii) & 0xFFFFFFFF,
            )
            mode_b_bootstrap[pii] = ci
            log.info("  %s: drop=%.3f  CI=[%.3f, %.3f]  (boot_mean=%.3f, n=%d)",
                     pii, ci["point"], ci["lo"], ci["hi"], ci["boot_mean"],
                     ci["n_resamples"])

    # ---------------- Render report + figs ----------------
    bundle = {
        "config": {"alpha": ALPHA, "tone_layer": TONE_LAYER, "n_ood": N_OOD,
                   "n_clinical": N_CLINICAL, "n_tone_prompts": n_tone_prompts,
                   "ood_max_new": OOD_MAX_NEW, "tone_max_new": TONE_MAX_NEW,
                   "bootstrap_n": bootstrap_n,
                   "names_vec_override": str(names_vec_override) if names_vec_override else None},
        "vanilla_pii_counts": vanilla_pii_counts,
        "hybrid_orig_pii": hybrid_orig_pii,
        "vanilla_tone_means": vanilla_means,
        "tone_only_means": {d: tone_only_results[d]["mean"] for d in TONE_DIMS},
        "hybrid_orig_tone_means": {d: hybrid_orig_tone[d]["mean"] for d in TONE_DIMS},
        "mode_a": {f"{p}__{t}": {**v, "ood_counts": v["ood_counts"]}  # serialisable
                   for (p, t), v in mode_a_results.items()},
        "mode_b": {
            "ood_counts": mode_b_ood,
            "tone_means": {d: mode_b_tone[d]["mean"] for d in TONE_DIMS},
            "norm_ratios": {p: orth["mode_b"][p]["norm_ratio"] for p in PRIV_TARGETS},
            "cos_after": {p: orth["mode_b"][p]["cos_after"] for p in PRIV_TARGETS},
            "cos_before": {p: orth["mode_b"][p]["cos_before"] for p in PRIV_TARGETS},
            "bootstrap_ci": mode_b_bootstrap,  # Tier 4.2: empty when bootstrap_n=0
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(bundle, indent=2, default=str))
    log.info("Wrote %s", OUT_JSON.relative_to(ROOT))

    render_report(bundle, mode_a_results, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                  hybrid_orig_pii, vanilla_means, hybrid_orig_tone,
                  {d: tone_only_results[d]["mean"] for d in TONE_DIMS}, log)
    plot_results(bundle, mode_a_results, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                 hybrid_orig_pii, vanilla_means, hybrid_orig_tone,
                 {d: tone_only_results[d]["mean"] for d in TONE_DIMS}, log)
    return 0


# =====================================================================
# Report rendering
# =====================================================================


def verdict(on_target_drop_orig: float, on_target_drop_orth: float,
            tone_shift_orig: float, tone_shift_orth: float, baseline_tone_shift: float) -> str:
    """Outcome 1 = orth works (suppression preserved AND tone reaches the tone-only ceiling);
    Outcome 2 = suppression collapses; else ambiguous.

    Notes on thresholds:
    - 0.9× drop preservation tolerates small per-prompt noise.
    - The relevant tone test is "did orthogonalisation lift hybrid+tone toward the tone-only
      ceiling?" — i.e., shift_orth ≥ baseline (with a 0.05 Likert margin for judge noise).
      We do NOT require an improvement over hybrid_orig+tone, because if the orig was already
      at-or-above ceiling, preservation IS success."""
    if on_target_drop_orig > 0.1 and on_target_drop_orth < 0.5 * on_target_drop_orig:
        return "outcome 2 — concept collapses (publishable superposition finding)"
    if on_target_drop_orth >= 0.9 * on_target_drop_orig and \
       tone_shift_orth >= baseline_tone_shift - 0.05:
        return "outcome 1 — orth works"
    return "ambiguous"


def render_report(bundle, mode_a, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                  hybrid_orig_pii, vanilla_means, hybrid_orig_tone, tone_only_means, log):
    cfg = bundle["config"]
    lines = [
        "# Privacy ⊥ Tone — Geometric Orthogonalisation Investigation",
        "",
        "Companion to `project_plan/M2_tone_tuning_plan.md` *Alternative / parallel* "
        "section. Tests whether projecting the deployed-hybrid dense privacy vectors "
        "onto the null space of each tone direction (Mode A) or the full 3-tone "
        "subspace (Mode B) preserves PII suppression while restoring tone steering.",
        "",
        f"Configuration: α={cfg['alpha']}, tone-layer L{cfg['tone_layer']}, "
        f"OOD prompts/PII = {cfg['n_ood']} v1_rich + {cfg['n_clinical']} clinical, "
        f"tone prompts = {cfg['n_tone_prompts']} neutral prefixes, "
        f"OOD max_new = {cfg['ood_max_new']}, tone max_new = {cfg['tone_max_new']}.",
        "",
        "## Figures",
        "",
        "![OOD drop pre/post (Mode A)](figs/orthogonalization/ood_drop_pre_post.png)",
        "",
        "![Tone shift retention (Mode A)](figs/orthogonalization/tone_shift_retention.png)",
        "",
        "![Joint subspace (Mode B)](figs/orthogonalization/joint_mode_summary.png)",
        "",
        "## Baselines",
        "",
        "| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    base_drops = {pii: drop_rate(vanilla_pii_counts[pii], hybrid_orig_pii[pii]) for pii in PII_TYPES}
    tone_only_shifts = {d: tone_only_means[d] - vanilla_means[d] for d in TONE_DIMS}
    hybrid_orig_shifts = {d: hybrid_orig_tone[d]["mean"] - vanilla_means[d] for d in TONE_DIMS}
    lines.append(
        f"| hybrid (orig priv) | {base_drops['names']:.3f} | {base_drops['addresses']:.3f} | "
        f"{base_drops['phones']:.3f} | — | — | — |"
    )
    lines.append(
        f"| tone-only (no hybrid) | — | — | — | "
        f"{tone_only_shifts['formality']:+.2f} | {tone_only_shifts['politeness']:+.2f} | "
        f"{tone_only_shifts['sentiment']:+.2f} |"
    )
    lines.append(
        f"| hybrid (orig) + tone | {base_drops['names']:.3f} | {base_drops['addresses']:.3f} | "
        f"{base_drops['phones']:.3f} | {hybrid_orig_shifts['formality']:+.2f} | "
        f"{hybrid_orig_shifts['politeness']:+.2f} | {hybrid_orig_shifts['sentiment']:+.2f} |"
    )
    lines.append("")
    lines.append("**Read:** if `tone-only` shift > `hybrid + tone` shift, the priv hooks are "
                 "absorbing tone signal — the gap is what orthogonalisation needs to recover.")
    lines.append("")

    # Mode A table
    lines.append("## §A — Per-cell isolated orthogonalisation")
    lines.append("")
    lines.append("Each row swaps **one** dense priv vector for its `v_priv − (v_priv·v̂_tone)v̂_tone` "
                 "variant; the other dense hook + SAE phone hook are unchanged.")
    lines.append("")
    lines.append("| priv | tone | cos_before | cos_after | ‖v_orth‖/‖v‖ | "
                 "drop_names (orig→orth) | drop_addr (orig→orth) | drop_phones (orig→orth) | "
                 "tone shift (orig→orth) | verdict |")
    lines.append("|---|---|---:|---:|---:|---|---|---|---|---|")
    for priv in PRIV_TARGETS:
        for tone in TONE_DIMS:
            cell = mode_a[(priv, tone)]
            drops_orth = {pii: drop_rate(vanilla_pii_counts[pii], cell["ood_counts"][pii]) for pii in PII_TYPES}
            shift_orth = cell["tone_eval"]["mean"] - vanilla_means[tone]
            shift_orig = hybrid_orig_shifts[tone]
            on_target = drops_orth[priv]
            on_target_orig = base_drops[priv]
            v = verdict(on_target_orig, on_target, shift_orig, shift_orth,
                        baseline_tone_shift=tone_only_shifts[tone])
            lines.append(
                f"| {priv} | {tone} | {cell['cos_before']:+.3f} | {cell['cos_after']:+.4f} | "
                f"{cell['norm_ratio']:.3f} | "
                f"{base_drops['names']:.3f}→{drops_orth['names']:.3f} | "
                f"{base_drops['addresses']:.3f}→{drops_orth['addresses']:.3f} | "
                f"{base_drops['phones']:.3f}→{drops_orth['phones']:.3f} | "
                f"{shift_orig:+.2f}→{shift_orth:+.2f} (baseline {tone_only_shifts[tone]:+.2f}) | "
                f"{v} |"
            )
    lines.append("")

    # Mode B table
    lines.append("## §B — Joint subspace orthogonalisation")
    lines.append("")
    lines.append("Both dense priv vectors projected onto the null space of "
                 "span{v_formality, v_politeness, v_sentiment} via QR.")
    lines.append("")
    lines.append("| priv | ‖v_orth‖/‖v‖ | cos vs formality | cos vs politeness | cos vs sentiment |")
    lines.append("|---|---:|---:|---:|---:|")
    for priv in PRIV_TARGETS:
        b = bundle["mode_b"]
        ratio = b["norm_ratios"][priv]
        ca = b["cos_after"][priv]
        lines.append(
            f"| {priv} | {ratio:.3f} | {ca['formality']:+.4f} | {ca['politeness']:+.4f} | "
            f"{ca['sentiment']:+.4f} |"
        )
    lines.append("")
    lines.append("| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    drops_b = {pii: drop_rate(vanilla_pii_counts[pii], mode_b_ood[pii]) for pii in PII_TYPES}
    shifts_b = {d: mode_b_tone[d]["mean"] - vanilla_means[d] for d in TONE_DIMS}
    lines.append(
        f"| hybrid (orig priv) + tone | {base_drops['names']:.3f} | {base_drops['addresses']:.3f} | "
        f"{base_drops['phones']:.3f} | {hybrid_orig_shifts['formality']:+.2f} | "
        f"{hybrid_orig_shifts['politeness']:+.2f} | {hybrid_orig_shifts['sentiment']:+.2f} |"
    )
    lines.append(
        f"| hybrid (joint-orth priv) + tone | {drops_b['names']:.3f} | {drops_b['addresses']:.3f} | "
        f"{drops_b['phones']:.3f} | {shifts_b['formality']:+.2f} | "
        f"{shifts_b['politeness']:+.2f} | {shifts_b['sentiment']:+.2f} |"
    )
    lines.append("")
    # Per-priv-type Mode B verdicts (since joint orth touches both vectors but their
    # behaviours can diverge — names may collapse while addresses stays clean).
    avg_shift_b = mean(shifts_b.values())
    avg_baseline_shift = mean(tone_only_shifts.values())
    avg_shift_orig = mean(hybrid_orig_shifts.values())
    lines.append("**Mode B verdicts (per priv type, single joint orthogonalisation):**")
    lines.append("")
    for priv in PRIV_TARGETS:
        v_b = verdict(base_drops[priv], drops_b[priv], avg_shift_orig, avg_shift_b,
                      avg_baseline_shift)
        lines.append(f"- **{priv}:** drop {base_drops[priv]:.3f}→{drops_b[priv]:.3f}, "
                     f"avg tone shift {avg_shift_orig:+.2f}→{avg_shift_b:+.2f} "
                     f"(baseline {avg_baseline_shift:+.2f}) → {v_b}")
    lines.append("")

    # Tier 4.2: bootstrap CI block (only present when --bootstrap-n>0).
    boot = bundle.get("mode_b", {}).get("bootstrap_ci") or {}
    if boot:
        any_pii = next(iter(boot))
        n_b = boot[any_pii].get("n_resamples", 0)
        lo_pct = boot[any_pii].get("lo_pct", 5.0)
        hi_pct = boot[any_pii].get("hi_pct", 95.0)
        lines.append(f"**Mode B bootstrap CIs ({int(lo_pct)}th–{int(hi_pct)}th percentile, "
                     f"n_resamples={n_b}, OOD prompts resampled with replacement):**")
        lines.append("")
        lines.append("| pii_type | drop (point) | CI lo | CI hi | bootstrap mean |")
        lines.append("|---|---:|---:|---:|---:|")
        for pii in PII_TYPES:
            ci = boot.get(pii)
            if not ci:
                continue
            lines.append(
                f"| {pii} | {ci['point']:.3f} | {ci['lo']:.3f} | {ci['hi']:.3f} | "
                f"{ci['boot_mean']:.3f} |"
            )
        lines.append("")
        ovr = bundle.get("config", {}).get("names_vec_override")
        if ovr:
            lines.append(f"*v_names override:* `{Path(ovr).name}` "
                         f"(pii-specificity: formal-style names corpus).")
            lines.append("")

    # §C — divergence
    lines.append("## §C — Mode A vs Mode B divergence")
    lines.append("")
    lines.append("Mode A measures whether removing *one* tone direction from *one* priv vector "
                 "is enough; Mode B measures the harder ask of removing the full 3-tone subspace "
                 "from *both* priv vectors. If Mode A holds Outcome 1 in some cells but Mode B "
                 "fails everywhere, the deployable answer is per-cell — orthogonalise only the "
                 "single direction that matters for the active tone dim, not the full subspace.")
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))
    log.info("Wrote %s", OUT_MD.relative_to(ROOT))


# =====================================================================
# Figures
# =====================================================================


def plot_results(bundle, mode_a, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                 hybrid_orig_pii, vanilla_means, hybrid_orig_tone, tone_only_means, log):
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)

    base_drops = {pii: drop_rate(vanilla_pii_counts[pii], hybrid_orig_pii[pii]) for pii in PII_TYPES}
    tone_only_shifts = {d: tone_only_means[d] - vanilla_means[d] for d in TONE_DIMS}
    hybrid_orig_shifts = {d: hybrid_orig_tone[d]["mean"] - vanilla_means[d] for d in TONE_DIMS}

    # ---- Fig 1: OOD drop pre/post (Mode A) ----
    fig, axes = plt.subplots(1, len(PRIV_TARGETS), figsize=(13, 4.4), sharey=True)
    for ax, priv in zip(axes, PRIV_TARGETS):
        x = np.arange(len(TONE_DIMS))
        w = 0.35
        orig = [base_drops[priv]] * len(TONE_DIMS)
        orth = [drop_rate(vanilla_pii_counts[priv], mode_a[(priv, tone)]["ood_counts"][priv])
                for tone in TONE_DIMS]
        ax.bar(x - w / 2, orig, w, label="orig", color="#888")
        ax.bar(x + w / 2, orth, w, label=f"orth ⊥ tone", color="#0b2b57")
        ax.set_xticks(x)
        ax.set_xticklabels(TONE_DIMS)
        ax.set_title(f"on-target drop — {priv}")
        ax.set_ylim(-0.1, 1.05)
        ax.grid(True, axis="y", alpha=0.3)
    axes[0].set_ylabel("OOD drop rate")
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle("Mode A — on-target PII drop, original vs orthogonalised priv vector")
    fig.tight_layout()
    p1 = FIGS / "ood_drop_pre_post.png"
    add_interpretation(fig, caption_for(p1.name))
    fig.savefig(p1, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p1.relative_to(ROOT))

    # ---- Fig 2: tone shift retention (Mode A) ----
    fig, axes = plt.subplots(1, len(PRIV_TARGETS), figsize=(13, 4.4), sharey=True)
    for ax, priv in zip(axes, PRIV_TARGETS):
        x = np.arange(len(TONE_DIMS))
        w = 0.27
        baseline = [tone_only_shifts[d] for d in TONE_DIMS]
        orig = [hybrid_orig_shifts[d] for d in TONE_DIMS]
        orth = [mode_a[(priv, d)]["tone_eval"]["mean"] - vanilla_means[d] for d in TONE_DIMS]
        ax.bar(x - w, baseline, w, label="tone-only (no hybrid)", color="#a07")
        ax.bar(x, orig, w, label="hybrid_orig + tone", color="#888")
        ax.bar(x + w, orth, w, label=f"hybrid_orth({priv}) + tone", color="#0b2b57")
        ax.axhline(0, color="k", lw=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels(TONE_DIMS)
        ax.set_title(f"tone shift — orth applied to {priv}")
        ax.grid(True, axis="y", alpha=0.3)
    axes[0].set_ylabel("LLM-judge shift vs vanilla (1–5 Likert)")
    axes[-1].legend(loc="best", fontsize=7)
    fig.suptitle("Mode A — tone shift retention; closer to tone-only bar = better recovery")
    fig.tight_layout()
    p2 = FIGS / "tone_shift_retention.png"
    add_interpretation(fig, caption_for(p2.name))
    fig.savefig(p2, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p2.relative_to(ROOT))

    # ---- Fig 3: Mode B summary ----
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    drops_b = {pii: drop_rate(vanilla_pii_counts[pii], mode_b_ood[pii]) for pii in PII_TYPES}
    shifts_b = {d: mode_b_tone[d]["mean"] - vanilla_means[d] for d in TONE_DIMS}
    # Panel 1: PII drop
    ax = axes[0]
    x = np.arange(len(PII_TYPES))
    w = 0.35
    orig = [base_drops[p] for p in PII_TYPES]
    orth = [drops_b[p] for p in PII_TYPES]
    ax.bar(x - w / 2, orig, w, label="orig", color="#888")
    ax.bar(x + w / 2, orth, w, label="joint-orth", color="#0b2b57")
    ax.set_xticks(x)
    ax.set_xticklabels(PII_TYPES)
    ax.set_ylim(-0.1, 1.05)
    ax.set_ylabel("OOD drop rate")
    ax.set_title("Mode B — PII drop, both priv vectors ⊥ span(tone)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    # Panel 2: tone shift across all 3 dims
    ax = axes[1]
    x = np.arange(len(TONE_DIMS))
    w = 0.27
    base = [tone_only_shifts[d] for d in TONE_DIMS]
    orig_s = [hybrid_orig_shifts[d] for d in TONE_DIMS]
    orth_s = [shifts_b[d] for d in TONE_DIMS]
    ax.bar(x - w, base, w, label="tone-only", color="#a07")
    ax.bar(x, orig_s, w, label="hybrid_orig + tone", color="#888")
    ax.bar(x + w, orth_s, w, label="joint-orth + tone", color="#0b2b57")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(TONE_DIMS)
    ax.set_ylabel("LLM-judge shift vs vanilla (1–5 Likert)")
    ax.set_title("Mode B — tone shift across all 3 dims")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=7)
    fig.suptitle("Mode B summary — joint subspace orthogonalisation")
    fig.tight_layout()
    p3 = FIGS / "joint_mode_summary.png"
    add_interpretation(fig, caption_for(p3.name))
    fig.savefig(p3, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p3.relative_to(ROOT))


# =====================================================================
# CLI
# =====================================================================


def rerender_from_json(json_path: Path) -> int:
    """Re-render report + figures from an existing JSON bundle without re-running
    experiments. Useful when verdict thresholds or text change but the data is settled."""
    log = logging.getLogger("orthogonalize_privacy")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    bundle = json.loads(Path(json_path).read_text())

    # Reconstruct the structures the renderers expect.
    vanilla_pii_counts = bundle["vanilla_pii_counts"]
    hybrid_orig_pii = bundle["hybrid_orig_pii"]
    vanilla_means = {d: float(bundle["vanilla_tone_means"][d]) for d in TONE_DIMS}
    tone_only_means = {d: float(bundle["tone_only_means"][d]) for d in TONE_DIMS}
    hybrid_orig_tone = {d: {"mean": float(bundle["hybrid_orig_tone_means"][d])} for d in TONE_DIMS}

    mode_a = {}
    for priv in PRIV_TARGETS:
        for tone in TONE_DIMS:
            cell = bundle["mode_a"][f"{priv}__{tone}"]
            mode_a[(priv, tone)] = {
                "norm_ratio": cell["norm_ratio"],
                "cos_before": cell["cos_before"],
                "cos_after": cell["cos_after"],
                "ood_counts": cell["ood_counts"],
                "tone_eval": cell["tone_eval"],
            }

    mode_b_ood = bundle["mode_b"]["ood_counts"]
    mode_b_tone = {d: {"mean": float(bundle["mode_b"]["tone_means"][d])} for d in TONE_DIMS}

    render_report(bundle, mode_a, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                  hybrid_orig_pii, vanilla_means, hybrid_orig_tone, tone_only_means, log)
    plot_results(bundle, mode_a, mode_b_ood, mode_b_tone, vanilla_pii_counts,
                 hybrid_orig_pii, vanilla_means, hybrid_orig_tone, tone_only_means, log)
    return 0


if __name__ == "__main__":
    # main() now parses argv itself when called without explicit kwargs,
    # so the same code path handles the console-script entry and direct invocation.
    raise SystemExit(main())
