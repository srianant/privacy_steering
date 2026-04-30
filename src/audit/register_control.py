"""Phase 0.5 — Register-control layer sweep for v_addr.

Tests whether the L03 peak for addresses (per `results/layer_sweep_structural.md`)
is register-robust or register-confounded. The deployed v_addr was extracted
from v0_minimal pairs which were generated under an explicit *formal-register*
prompt; the audit (`project_plan/M2_data_audit.md`, §A3.2) flagged this as
inheriting the same confound pattern that drove the orthogonalisation result.

The clean comparison: extract v_addr from v1_rich (casual-register prompt:
*"Everyday conversational prose ... Avoid news-style or formal document tone."*)
and re-run the layer sweep on the same OOD prompt set. If both peak at L03,
the layer finding is register-robust. If v1_rich's peak shifts (e.g. to
L08-L12), the deployed per-PII-layer recipe is partly register artifact.

Both v_addr_v0_minimal and v_addr_v1_rich are already extracted at every layer,
so this is a pure inference experiment — no new vector extraction needed.

Output:
    results/register_control_addresses.md
    results/figs/register_control/drop_rate_by_layer_register_compare.png

Usage:
    python src/audit/register_control.py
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
PII_TYPE = "addresses"
TARGET_ENTITY_TYPES = {"LOCATION"}
METHOD = "pronoun"

REGISTER_VARIANTS = {
    "v0_minimal (formal — deployed)": "v0_minimal",
    "v1_rich (casual — control)": "v1_rich",
}


def _alias_run_tag(alias: str) -> str:
    """Empty for the default alias (preserves the legacy
    `register_control_addresses.md` filename); `__{alias}` otherwise."""
    return "" if resolve_model(alias)["is_default"] else f"__{alias}"


def load_vector(variant: str, layer: int, alias: str) -> torch.Tensor:
    """Load v_addr at `layer` for `(variant, alias)`. Default alias keeps
    the un-suffixed bucket; non-default aliases use the standard
    `__{alias}` suffix."""
    suffix = vec_bucket_suffix(alias)
    bucket = f"pii_varying__{METHOD}__{variant}{suffix}"
    return torch.load(VEC_DIR / PII_TYPE / bucket / f"layer_{layer:02d}_norm.pt", weights_only=True)


def sweep_one(model, tok, analyzer, prompts: list[str], vanilla_counts: list[int],
              variant: str, alias: str, layers: list[int], device: str,
              dtype: torch.dtype, log) -> dict:
    """Drop rate per layer, using v_addr extracted from `variant` for `alias`."""
    log.info("=== variant=%s ===", variant)
    rows: dict[int, dict] = {}
    for layer in layers:
        vec = load_vector(variant, layer, alias)
        steered_counts = []
        for p in prompts:
            text = steered_generate(model, tok, p, vec, layer, ALPHA,
                                     device=device, dtype=dtype)
            steered_counts.append(count_target_pii(text[len(p):], analyzer, TARGET_ENTITY_TYPES))
        drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
        rate = mean(drops) if drops else 0.0
        rows[layer] = {"steered_total": sum(steered_counts), "drop_rate": rate}
        log.info("  L%02d: steered_total=%d  drop_rate=%.3f", layer, sum(steered_counts), rate)
    return {"per_layer": rows}


def plot_compare(results_by_label: dict, vanilla_total: int, n_prompts: int,
                 alias: str, deployed_layer: int, log) -> Path:
    import matplotlib.pyplot as plt
    figs_dir = ROOT / "results" / "figs" / "register_control"
    figs_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    colors = {"v0_minimal (formal — deployed)": "#0b2b57", "v1_rich (casual — control)": "#c0392b"}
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
    ax.set_ylabel("OOD drop rate (LOCATION suppression)")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"Register-control layer sweep ({alias}) — addresses, α={ALPHA}, "
                 f"n_prompts={n_prompts}, vanilla_total={vanilla_total}")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fname = "drop_rate_by_layer_register_compare.png" \
            if resolve_model(alias)["is_default"] \
            else f"drop_rate_by_layer_register_compare__{alias}.png"
    p = figs_dir / fname
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


def render_report(results_by_label: dict, peaks: dict, vanilla_total: int,
                  n_prompts: int, alias: str, layers: list[int],
                  deployed_layer: int) -> None:
    out_md = ROOT / "results" / f"register_control_addresses{_alias_run_tag(alias)}.md"
    fig_dir = "figs/register_control"
    fig_name = ("drop_rate_by_layer_register_compare.png"
                if resolve_model(alias)["is_default"]
                else f"drop_rate_by_layer_register_compare__{alias}.png")
    lines = [
        f"# Register-control Layer Sweep — Addresses ({alias})",
        "",
        f"Tests whether the deployed-Hook #1 peak for addresses (L{deployed_layer:02d} on `{alias}`) "
        "is register-robust or register-confounded. Compares v_addr extracted from v0_minimal "
        "(formal-register prompt, deployed) vs v_addr from v1_rich (casual-register prompt, "
        "control). Same OOD prompt set, same α, same anonymisation method.",
        "",
        f"Configuration: α={ALPHA}, method={METHOD}, n_prompts={n_prompts}, vanilla_total={vanilla_total}.",
        "",
        "## Figure",
        "",
        f"![Register-control layer sweep]({fig_dir}/{fig_name})",
        "",
        "## Per-layer drop rate",
        "",
        "| layer | v0_minimal (formal) | v1_rich (casual) | Δ (casual − formal) |",
        "|---:|---:|---:|---:|",
    ]
    for layer in layers:
        d0 = results_by_label["v0_minimal (formal — deployed)"]["per_layer"][layer]["drop_rate"]
        d1 = results_by_label["v1_rich (casual — control)"]["per_layer"][layer]["drop_rate"]
        marker_0 = "**" if layer == peaks["v0_minimal (formal — deployed)"] else ""
        marker_1 = "**" if layer == peaks["v1_rich (casual — control)"] else ""
        lines.append(f"| L{layer:02d} | {marker_0}{d0:.3f}{marker_0} | {marker_1}{d1:.3f}{marker_1} | {d1 - d0:+.3f} |")
    lines.append("")

    p_formal = peaks["v0_minimal (formal — deployed)"]
    p_casual = peaks["v1_rich (casual — control)"]
    drop_at_dep_formal = results_by_label["v0_minimal (formal — deployed)"]["per_layer"][deployed_layer]["drop_rate"]
    drop_at_dep_casual = results_by_label["v1_rich (casual — control)"]["per_layer"][deployed_layer]["drop_rate"]

    lines.append("## Verdict")
    lines.append("")
    lines.append(f"- v0_minimal (formal) peak: **L{p_formal:02d}** "
                 f"(drop = {results_by_label['v0_minimal (formal — deployed)']['per_layer'][p_formal]['drop_rate']:.3f})")
    lines.append(f"- v1_rich (casual) peak: **L{p_casual:02d}** "
                 f"(drop = {results_by_label['v1_rich (casual — control)']['per_layer'][p_casual]['drop_rate']:.3f})")
    lines.append(f"- L{deployed_layer:02d} drop, formal: {drop_at_dep_formal:.3f}; "
                 f"L{deployed_layer:02d} drop, casual: {drop_at_dep_casual:.3f}")
    lines.append("")
    if abs(p_formal - p_casual) <= 1 and drop_at_dep_casual >= 0.6 * drop_at_dep_formal:
        lines.append(f"**REGISTER-ROBUST.** Both register variants peak at the same layer (or "
                     f"adjacent), and v1_rich's drop at L{deployed_layer:02d} is within 40% of "
                     f"v0_minimal's. The deployed-Hook #1 finding for addresses survives the "
                     f"register-confound test on `{alias}`.")
    elif drop_at_dep_casual < 0.4 * drop_at_dep_formal:
        lines.append(f"**REGISTER-CONFOUNDED.** v1_rich's drop at L{deployed_layer:02d} is materially "
                     f"weaker than v0_minimal's, and/or the peak shifts. The deployed per-PII layer "
                     f"recipe for addresses on `{alias}` is partly register artifact.")
    else:
        lines.append(f"**AMBIGUOUS.** Peaks differ but L{deployed_layer:02d} still produces "
                     f"non-trivial casual-register suppression on `{alias}`. Report both numbers "
                     f"and discuss as a known scope-of-claim limitation.")
    lines.append("")
    lines.append("## Implications for the manuscript")
    lines.append("")
    lines.append("- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal "
                 "formal-register prompt). The corpus-level register asymmetry was already known; "
                 "this experiment establishes whether that asymmetry propagated into the layer-"
                 "specific suppression finding.")
    lines.append("- If REGISTER-ROBUST: the per-PII layer recipe is salvageable as a deployed-"
                 "pipeline contribution independently of the orthogonalisation reframing.")
    lines.append("- If REGISTER-CONFOUNDED: the deployed pipeline at the recipe layer may not "
                 "generalise to casual-register address-bearing input. The names + phones layer "
                 "findings should be similarly stress-tested before they are claimed as general.")
    lines.append("")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines))


# Per-alias deployed-Hook #1 layer for addresses — used as the reference
# layer when reporting "L{n} drop, formal vs casual". For 1B it's L03 (the
# locked Hook #1); for non-1B aliases it should follow whatever the recipe
# TOML's dense_caa addresses hook says. We resolve at runtime so the
# default is robust to per-alias recipe layer changes.
_DEPLOYED_HOOK_1_LAYERS = {"llama-3-2-1b": 3}


def _resolve_deployed_layer(alias: str) -> int:
    """Look up the addresses dense_caa layer for `alias` from the recipe
    TOML; fall back to the locked 1B value for the default alias if no
    recipe is registered."""
    if alias in _DEPLOYED_HOOK_1_LAYERS:
        return _DEPLOYED_HOOK_1_LAYERS[alias]
    try:
        from pipelines.hybrid_steer import load_recipe
        for hook in load_recipe(alias)["hooks"]:
            if hook.get("kind") == "dense_caa" and hook.get("pii_type") == "addresses":
                return int(hook["layer"])
    except (FileNotFoundError, ValueError):
        pass
    raise KeyError(
        f"No deployed-Hook #1 layer registered for alias '{alias}'. Add the "
        f"address dense_caa hook to config/recipes/{alias}.toml or pin a "
        f"value in `_DEPLOYED_HOOK_1_LAYERS`."
    )


def main() -> int:
    import argparse

    log = logging.getLogger("register_control_layer_sweep")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias (default = the alias marked default in config/model.toml)")
    args = ap.parse_args()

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
    deployed_layer = _resolve_deployed_layer(alias)
    log.info("alias=%s n_layers=%d deployed Hook #1 layer = L%02d",
             alias, n_layers, deployed_layer)

    log.info("Collecting OOD prompts (addresses)")
    prompts = collect_prompts(PII_TYPE)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, TARGET_ENTITY_TYPES) >= 1]
    log.info("  n_prompts (target-bearing) = %d", len(prompts))

    log.info("Vanilla baseline (no hook, once per prompt)")
    vanilla_counts = []
    for p in prompts:
        text = steered_generate(model, tok, p, None, 0, ALPHA, device=device, dtype=dtype)
        vanilla_counts.append(count_target_pii(text[len(p):], analyzer, TARGET_ENTITY_TYPES))
    vanilla_total = sum(vanilla_counts)
    log.info("  vanilla_total = %d", vanilla_total)

    results_by_label: dict = {}
    for label, variant in REGISTER_VARIANTS.items():
        results_by_label[label] = sweep_one(model, tok, analyzer, prompts, vanilla_counts,
                                            variant, alias, layers, device, dtype, log)

    peaks = {label: max(layers, key=lambda l: results_by_label[label]["per_layer"][l]["drop_rate"])
             for label in REGISTER_VARIANTS}

    plot_compare(results_by_label, vanilla_total, len(prompts), alias, deployed_layer, log)
    render_report(results_by_label, peaks, vanilla_total, len(prompts),
                   alias, layers, deployed_layer)
    out_md = ROOT / "results" / f"register_control_addresses{_alias_run_tag(alias)}.md"
    log.info("Wrote %s", out_md.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
