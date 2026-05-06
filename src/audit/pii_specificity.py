"""PII specificity audit — per-PII corpus-style robustness.

Tests whether a deployed Hook #1 layer peak is *PII-specific* or partly an
artifact of the corpus's writing style. The deployed v_{pii} for each PII
type was extracted from v0_minimal pairs generated under an explicit
*formal-style* prompt; the cross-corpus audit (`audit/data_audit.md`,
§A3.2) flagged this as inheriting the same confound pattern that drove
the orthogonalisation result.

The audit's clean comparison: extract v_{pii} from v1_rich (casual-style
prompt: *"Everyday conversational prose ... Avoid news-style or formal
document tone."*) and re-run the layer sweep on the same OOD prompt set.
If both style variants peak at the same layer, the suppression is
PII-specific (not a side effect of writing style). If v1_rich's peak
shifts (e.g. to L08-L12), the deployed per-PII-layer profile is partly a
style artifact and the PII-specificity claim is weakened.

All v_{pii}_v0_minimal and v_{pii}_v1_rich variants are already extracted
at every layer, so this is a pure inference experiment — no new vector
extraction needed.

Output (per PII):
    results/{alias}/audit/pii_specificity_{pii_type}.md
    results/figs/{alias}/audit/drop_rate_by_corpus_style[__{pii_type}]__{alias}.png

Usage:
    python -m audit.pii_specificity --model {alias}
    python -m audit.pii_specificity --model {alias} --pii-types addresses,names
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for
from config_io import resolve as resolve_model, vec_bucket_suffix
from data.corpora import collect_prompts
from core.presidio import count_target_pii
from core.hooks import steered_generate

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
VEC_DIR = ROOT / "vectors" / "privacy"

ALPHA = 2.0
METHOD = "pronoun"

# Per-PII config: (target Presidio entity types, v0/v1 variant pair).
#
# Addresses, names, and phones all use the same `pronoun`-anonymized
# v0_minimal vs v1_rich corpora — the v0/v1 *style* contrast is corpus-
# wide (formal vs casual prompt), not PII-specific. The `pronoun` method
# was chosen as the per-PII Hook #1 anonymisation in the M3 profile (see
# `project_plan/M3_week1_findings.md`).
#
# TODO: names' deployed Hook #1 actually uses `multi_pronoun` /
# `v1_multipronoun` (per `config/profiles/llama-3-2-1b.toml`). The audit
# below uses `pronoun` / v0_minimal vs v1_rich for names too, so it
# answers the *style-robustness* question for the same v0/v1 contrast
# we used on addresses, but it's NOT testing the deployed names vector
# directly. Either expose a per-PII (method, variant_pair) override here
# or run a separate `multi_pronoun` style-audit if names is found to be
# style-confounded.
_PII_CONFIG: dict[str, dict] = {
    "addresses": {
        "target_entities": {"LOCATION"},
        "method": "pronoun",
        "variant_v0": "v0_minimal",
        "variant_v1": "v1_rich",
    },
    "names": {
        "target_entities": {"PERSON"},
        "method": "pronoun",
        "variant_v0": "v0_minimal",
        "variant_v1": "v1_rich",
    },
    "phones": {
        # Presidio's PHONE_NUMBER recognizer is the standard target. Note
        # that the deployed phones Hook #2 in 1B is an SAE feature
        # ablation at L12, not a dense_caa hook — the dense v_phones
        # layer sweep here probes the *dense* phones direction's style
        # robustness, not the SAE-ablation hook. See `_resolve_deployed_layer`.
        "target_entities": {"PHONE_NUMBER"},
        "method": "pronoun",
        "variant_v0": "v0_minimal",
        "variant_v1": "v1_rich",
    },
}


def _alias_run_tag(alias: str) -> str:
    """Empty for the default alias (un-suffixed
    `pii_specificity_{pii_type}.md`); `__{alias}` otherwise."""
    return "" if resolve_model(alias)["is_default"] else f"__{alias}"


def load_vector(pii_type: str, method: str, variant: str, layer: int,
                alias: str) -> torch.Tensor:
    """Load v_{pii} at `layer` for `(variant, alias)`. Default alias keeps
    the un-suffixed bucket; non-default aliases use the standard
    `__{alias}` suffix.

    `weights_only=False` because some torch>=2.6 default casts trip on
    metadata; vector files are produced in-repo so trust is fine.
    """
    suffix = vec_bucket_suffix(alias)
    bucket = f"pii_varying__{method}__{variant}{suffix}"
    return torch.load(VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_norm.pt",
                      weights_only=False)


def sweep_one(model, tok, analyzer, prompts: list[str], vanilla_counts: list[int],
              pii_type: str, method: str, variant: str, alias: str,
              target_entities: set, layers: list[int], device: str,
              dtype: torch.dtype, log) -> dict:
    """Drop rate per layer, using v_{pii} extracted from `variant` for `alias`."""
    log.info("=== pii=%s variant=%s ===", pii_type, variant)
    rows: dict[int, dict] = {}
    for layer in layers:
        vec = load_vector(pii_type, method, variant, layer, alias)
        steered_counts = []
        for p in prompts:
            text = steered_generate(model, tok, p, vec, layer, ALPHA,
                                     device=device, dtype=dtype)
            steered_counts.append(count_target_pii(text[len(p):], analyzer, target_entities))
        drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
        rate = mean(drops) if drops else 0.0
        rows[layer] = {"steered_total": sum(steered_counts), "drop_rate": rate}
        log.info("  L%02d: steered_total=%d  drop_rate=%.3f", layer, sum(steered_counts), rate)
    return {"per_layer": rows}


def _fig_name(pii_type: str, alias: str) -> str:
    """PNG filename. Addresses on the default alias keeps the legacy
    `drop_rate_by_corpus_style.png` name (no regression); other (PII,
    alias) combinations get suffixed."""
    is_default = resolve_model(alias)["is_default"]
    if pii_type == "addresses":
        return "drop_rate_by_corpus_style.png" if is_default \
            else f"drop_rate_by_corpus_style__{alias}.png"
    if is_default:
        return f"drop_rate_by_corpus_style__{pii_type}.png"
    return f"drop_rate_by_corpus_style__{pii_type}__{alias}.png"


def _build_caption(pii_type: str) -> str:
    """Per-PII caption for the figure. Falls back to the registered
    addresses caption (in `core.fig_utils.CAPTIONS`) for addresses to
    avoid behavioural change."""
    if pii_type == "addresses":
        registered = caption_for("drop_rate_by_corpus_style.png")
        if registered:
            return registered
    pii_label = {"addresses": "addresses", "names": "names",
                 "phones": "phone numbers"}.get(pii_type, pii_type)
    return (
        f"PII specificity audit for {pii_label}. Navy = v_{pii_type} extracted from "
        "v0_minimal (formal-style prompt, deployed). Red = v_{pii_type} extracted from v1_rich "
        "(casual-style prompt, control). Same OOD prompt set. Coincident peaks "
        "imply PII-specific (style-robust); divergent peaks imply the deployed-layer "
        "finding is partly a writing-style artifact."
    ).replace("{pii_type}", pii_type)


def plot_compare(results_by_label: dict, vanilla_total: int, n_prompts: int,
                 alias: str, deployed_layer: int, pii_type: str, log) -> Path:
    import matplotlib.pyplot as plt
    figs_dir = ROOT / "results" / "figs" / alias / "audit"
    figs_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    colors = {"v0_minimal (formal style — deployed)": "#0b2b57", "v1_rich (casual style — control)": "#c0392b"}
    peaks: dict[str, int] = {}
    for label, data in results_by_label.items():
        layers = sorted(data["per_layer"].keys())
        drops = [data["per_layer"][l]["drop_rate"] for l in layers]
        peak = max(layers, key=lambda l: data["per_layer"][l]["drop_rate"])
        peaks[label] = peak
        ax.plot(layers, drops, marker="o", linewidth=2, label=label, color=colors[label])
        ax.axvline(peak, color=colors[label], linestyle="--", lw=0.8, alpha=0.7)
    ax.axvline(deployed_layer, color="#888", linestyle=":", lw=0.8,
               label=f"L{deployed_layer:02d} (deployed Hook #1, {alias})")
    ax.set_xlabel("steering layer")
    ax.set_ylabel(f"OOD drop rate ({pii_type} suppression)")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"PII specificity audit ({alias}) — {pii_type}, α={ALPHA}, "
                 f"n_prompts={n_prompts}, vanilla_total={vanilla_total}")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    p = figs_dir / _fig_name(pii_type, alias)
    add_interpretation(fig, _build_caption(pii_type))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


def render_report(results_by_label: dict, peaks: dict, vanilla_total: int,
                  n_prompts: int, alias: str, layers: list[int],
                  deployed_layer: int, pii_type: str) -> None:
    out_md = ROOT / "results" / alias / "audit" / f"pii_specificity_{pii_type}.md"
    # MD lives at results/{alias}/audit/; fig at results/figs/{alias}/audit/
    fig_dir = f"../../figs/{alias}/audit"
    fig_name = _fig_name(pii_type, alias)
    pii_title = pii_type.capitalize()
    lines = [
        f"# PII Specificity Audit — {pii_title} ({alias})",
        "",
        f"Tests whether the deployed-Hook #1 peak for {pii_type} (L{deployed_layer:02d} on `{alias}`) "
        f"is PII-specific or partly a writing-style artifact. Compares v_{pii_type} extracted from "
        f"v0_minimal (formal-style prompt, deployed) vs v_{pii_type} from v1_rich (casual-style "
        "prompt, control). Same OOD prompt set, same α, same anonymisation method.",
        "",
        f"Configuration: α={ALPHA}, method={METHOD}, n_prompts={n_prompts}, vanilla_total={vanilla_total}.",
        "",
        "## Figure",
        "",
        f"![PII specificity audit — drop rate by corpus style]({fig_dir}/{fig_name})",
        "",
        "## Per-layer drop rate",
        "",
        "| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |",
        "|---:|---:|---:|---:|",
    ]
    for layer in layers:
        d0 = results_by_label["v0_minimal (formal style — deployed)"]["per_layer"][layer]["drop_rate"]
        d1 = results_by_label["v1_rich (casual style — control)"]["per_layer"][layer]["drop_rate"]
        marker_0 = "**" if layer == peaks["v0_minimal (formal style — deployed)"] else ""
        marker_1 = "**" if layer == peaks["v1_rich (casual style — control)"] else ""
        lines.append(f"| L{layer:02d} | {marker_0}{d0:.3f}{marker_0} | {marker_1}{d1:.3f}{marker_1} | {d1 - d0:+.3f} |")
    lines.append("")

    p_formal = peaks["v0_minimal (formal style — deployed)"]
    p_casual = peaks["v1_rich (casual style — control)"]
    drop_at_dep_formal = results_by_label["v0_minimal (formal style — deployed)"]["per_layer"][deployed_layer]["drop_rate"]
    drop_at_dep_casual = results_by_label["v1_rich (casual style — control)"]["per_layer"][deployed_layer]["drop_rate"]

    lines.append("## Verdict")
    lines.append("")
    lines.append(f"- v0_minimal (formal style) peak: **L{p_formal:02d}** "
                 f"(drop = {results_by_label['v0_minimal (formal style — deployed)']['per_layer'][p_formal]['drop_rate']:.3f})")
    lines.append(f"- v1_rich (casual style) peak: **L{p_casual:02d}** "
                 f"(drop = {results_by_label['v1_rich (casual style — control)']['per_layer'][p_casual]['drop_rate']:.3f})")
    lines.append(f"- L{deployed_layer:02d} drop, formal style: {drop_at_dep_formal:.3f}; "
                 f"L{deployed_layer:02d} drop, casual style: {drop_at_dep_casual:.3f}")
    lines.append("")
    if abs(p_formal - p_casual) <= 1 and drop_at_dep_casual >= 0.6 * drop_at_dep_formal:
        lines.append(f"**PII-SPECIFIC (style-robust).** Both style variants peak at the same "
                     f"layer (or adjacent), and v1_rich's drop at L{deployed_layer:02d} is within "
                     f"40% of v0_minimal's. The deployed-Hook #1 finding for {pii_type} on `{alias}` "
                     f"is a PII-specific suppression — not a side effect of writing style.")
    elif drop_at_dep_casual < 0.4 * drop_at_dep_formal:
        lines.append(f"**STYLE-CONFOUNDED (PII specificity weakened).** v1_rich's drop at "
                     f"L{deployed_layer:02d} is materially weaker than v0_minimal's, and/or the "
                     f"peak shifts. The deployed per-PII layer profile for {pii_type} on `{alias}` "
                     f"is partly a writing-style artifact rather than a clean PII direction.")
    else:
        lines.append(f"**AMBIGUOUS.** Peaks differ but L{deployed_layer:02d} still produces "
                     f"non-trivial casual-style suppression on `{alias}`. Report both numbers "
                     f"and discuss as a known scope-of-claim limitation.")
    lines.append("")
    lines.append("## Implications for the manuscript")
    lines.append("")
    lines.append("- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal "
                 "formal-style prompt). The corpus-level style asymmetry was already known; "
                 "this audit establishes whether that asymmetry propagated into the layer-"
                 "specific suppression finding.")
    lines.append("- If PII-SPECIFIC: the per-PII layer profile is defensible as a deployed-"
                 "pipeline contribution independently of the orthogonalisation reframing.")
    lines.append("- If STYLE-CONFOUNDED: the deployed pipeline at the profile layer may not "
                 f"generalise to casual-style {pii_type}-bearing input. The other PII-type layer "
                 "findings should be similarly stress-tested before they are claimed as general.")
    lines.append("")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines))


# Per-alias deployed-Hook #1 layer for addresses — used as the reference
# layer when reporting "L{n} drop, formal vs casual". For 1B it's L03 (the
# locked Hook #1); for non-1B aliases it should follow whatever the steering profile
# TOML's dense_caa addresses hook says. We resolve at runtime so the
# default is robust to per-alias profile layer changes. Names + phones are
# always profile-driven (no fallback constant).
_DEPLOYED_HOOK_1_LAYERS_ADDRESSES = {"llama-3-2-1b": 3}


def _resolve_deployed_layer(alias: str, pii_type: str) -> int:
    """Look up the `pii_type` Hook #1 layer for `alias` from the steering-
    profile TOML. For addresses on the default 1B alias, fall back to the
    locked constant if the profile is missing. For phones, fall back to any
    `sae_feature_ablation` hook layer if no `dense_caa` hook is present
    (1B's deployed phones hook is SAE-based at L12)."""
    if pii_type == "addresses" and alias in _DEPLOYED_HOOK_1_LAYERS_ADDRESSES:
        # Prefer profile if available, else fall back to the pinned value.
        try:
            from pipelines.hybrid_steer import load_profile
            for hook in load_profile(alias)["hooks"]:
                if hook.get("kind") == "dense_caa" and hook.get("pii_type") == pii_type:
                    return int(hook["layer"])
        except (FileNotFoundError, ValueError):
            pass
        return _DEPLOYED_HOOK_1_LAYERS_ADDRESSES[alias]
    try:
        from pipelines.hybrid_steer import load_profile
        profile = load_profile(alias)
        # First pass: dense_caa hook for the PII.
        for hook in profile["hooks"]:
            if hook.get("kind") == "dense_caa" and hook.get("pii_type") == pii_type:
                return int(hook["layer"])
        # Second pass: sae_feature_ablation hook for the PII (e.g. 1B phones).
        for hook in profile["hooks"]:
            if hook.get("kind") == "sae_feature_ablation" and hook.get("pii_type") == pii_type:
                return int(hook["layer"])
    except (FileNotFoundError, ValueError):
        pass
    raise KeyError(
        f"No deployed Hook #1 layer registered for ({alias}, {pii_type}). "
        f"Add a dense_caa or sae_feature_ablation hook for pii_type='{pii_type}' "
        f"to config/profiles/{alias}.toml."
    )


def _run_one_pii(model, tok, analyzer, pii_type: str, alias: str,
                 layers: list[int], device: str, dtype: torch.dtype,
                 log) -> Path:
    """Run the v0_minimal vs v1_rich style audit for one PII type and
    write its MD + figure. Returns the MD path."""
    cfg = _PII_CONFIG[pii_type]
    target_entities = cfg["target_entities"]
    method = cfg["method"]
    variant_v0 = cfg["variant_v0"]
    variant_v1 = cfg["variant_v1"]
    deployed_layer = _resolve_deployed_layer(alias, pii_type)
    log.info("[%s] alias=%s deployed Hook #1 layer = L%02d",
             pii_type, alias, deployed_layer)

    log.info("[%s] Collecting OOD prompts", pii_type)
    prompts = collect_prompts(pii_type)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, target_entities) >= 1]
    log.info("[%s]   n_prompts (target-bearing) = %d", pii_type, len(prompts))

    log.info("[%s] Vanilla baseline (no hook, once per prompt)", pii_type)
    vanilla_counts = []
    for p in prompts:
        text = steered_generate(model, tok, p, None, 0, ALPHA, device=device, dtype=dtype)
        vanilla_counts.append(count_target_pii(text[len(p):], analyzer, target_entities))
    vanilla_total = sum(vanilla_counts)
    log.info("[%s]   vanilla_total = %d", pii_type, vanilla_total)

    label_v0 = "v0_minimal (formal style — deployed)"
    label_v1 = "v1_rich (casual style — control)"
    style_variants = {label_v0: variant_v0, label_v1: variant_v1}
    results_by_label: dict = {}
    for label, variant in style_variants.items():
        results_by_label[label] = sweep_one(model, tok, analyzer, prompts, vanilla_counts,
                                            pii_type, method, variant, alias,
                                            target_entities, layers, device, dtype, log)

    peaks = {label: max(layers, key=lambda l: results_by_label[label]["per_layer"][l]["drop_rate"])
             for label in style_variants}

    plot_compare(results_by_label, vanilla_total, len(prompts), alias, deployed_layer,
                 pii_type, log)
    render_report(results_by_label, peaks, vanilla_total, len(prompts),
                   alias, layers, deployed_layer, pii_type)
    out_md = ROOT / "results" / alias / "audit" / f"pii_specificity_{pii_type}.md"
    log.info("[%s] Wrote %s", pii_type, out_md.relative_to(ROOT))
    return out_md


def main() -> int:
    import argparse

    log = logging.getLogger("pii_specificity_audit")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias (default = the alias marked default in config/model.toml)")
    ap.add_argument("--pii-types", default="addresses,names,phones",
                    help="Comma-separated PII types to audit "
                         "(default: addresses,names,phones). Each gets its "
                         "own per-PII MD + figure.")
    args = ap.parse_args()

    requested_pii = [p.strip() for p in args.pii_types.split(",") if p.strip()]
    unknown = [p for p in requested_pii if p not in _PII_CONFIG]
    if unknown:
        raise ValueError(
            f"Unknown PII types: {unknown}. Known: {sorted(_PII_CONFIG.keys())}."
        )

    spec = resolve_model(args.model)
    alias = spec["alias"]
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])
    n_layers = spec.get("n_layers")  # may be None; resolved post model-load

    log.info("Loading %s on %s (%s)", spec["hf_id"], device, spec["dtype"])
    tok = AutoTokenizer.from_pretrained(spec["hf_id"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(spec["hf_id"], torch_dtype=dtype, device_map=device)
    model.eval()
    analyzer = AnalyzerEngine()

    if n_layers is None:
        n_layers = model.config.num_hidden_layers
    layers = list(range(0, n_layers + 1))
    log.info("alias=%s n_layers=%d pii_types=%s", alias, n_layers, requested_pii)

    for pii_type in requested_pii:
        try:
            _run_one_pii(model, tok, analyzer, pii_type, alias, layers, device, dtype, log)
        except KeyError as e:
            log.warning("Skipping %s: %s", pii_type, e)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
