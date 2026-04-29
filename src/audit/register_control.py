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
from data.corpora import collect_prompts
from core.presidio import count_target_pii
from core.hooks import steered_generate

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"
VEC_DIR = ROOT / "vectors" / "privacy"
OUT_MD = ROOT / "results" / "register_control_addresses.md"
FIGS = ROOT / "results" / "figs" / "register_control"

ALPHA = 2.0
LAYERS = list(range(0, 17))
PII_TYPE = "addresses"
TARGET_ENTITY_TYPES = {"LOCATION"}
METHOD = "pronoun"

REGISTER_VARIANTS = {
    "v0_minimal (formal — deployed)": "v0_minimal",
    "v1_rich (casual — control)": "v1_rich",
}


def load_vector(variant: str, layer: int) -> torch.Tensor:
    bucket = f"pii_varying__{METHOD}__{variant}"
    return torch.load(VEC_DIR / PII_TYPE / bucket / f"layer_{layer:02d}_norm.pt", weights_only=True)


def sweep_one(model, tok, analyzer, prompts: list[str], vanilla_counts: list[int],
              variant: str, log) -> dict:
    """Drop rate per layer, using v_addr extracted from `variant`."""
    log.info("=== variant=%s ===", variant)
    rows: dict[int, dict] = {}
    for layer in LAYERS:
        vec = load_vector(variant, layer)
        steered_counts = []
        for p in prompts:
            text = steered_generate(model, tok, p, vec, layer, ALPHA)
            steered_counts.append(count_target_pii(text[len(p):], analyzer, TARGET_ENTITY_TYPES))
        drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
        rate = mean(drops) if drops else 0.0
        rows[layer] = {"steered_total": sum(steered_counts), "drop_rate": rate}
        log.info("  L%02d: steered_total=%d  drop_rate=%.3f", layer, sum(steered_counts), rate)
    return {"per_layer": rows}


def plot_compare(results_by_label: dict, vanilla_total: int, n_prompts: int, log) -> Path:
    import matplotlib.pyplot as plt
    FIGS.mkdir(parents=True, exist_ok=True)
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
    ax.axvline(3, color="#888", linestyle=":", lw=0.8, label="L03 (deployed Hook #1)")
    ax.set_xlabel("steering layer")
    ax.set_ylabel("OOD drop rate (LOCATION suppression)")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"Register-control layer sweep — addresses, α={ALPHA}, n_prompts={n_prompts}, "
                 f"vanilla_total={vanilla_total}")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    p = FIGS / "drop_rate_by_layer_register_compare.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


def render_report(results_by_label: dict, peaks: dict, vanilla_total: int, n_prompts: int) -> None:
    lines = [
        "# Register-control Layer Sweep — Addresses (Phase 0.5)",
        "",
        "Tests whether the L03 peak for addresses (per `results/layer_sweep_structural.md`) "
        "is register-robust or register-confounded. Compares v_addr extracted from v0_minimal "
        "(formal-register prompt, deployed) vs v_addr from v1_rich (casual-register prompt, "
        "control). Same OOD prompt set, same α, same anonymisation method.",
        "",
        f"Configuration: α={ALPHA}, method={METHOD}, n_prompts={n_prompts}, vanilla_total={vanilla_total}.",
        "",
        "## Figure",
        "",
        "![Register-control layer sweep](figs/register_control/drop_rate_by_layer_register_compare.png)",
        "",
        "## Per-layer drop rate",
        "",
        "| layer | v0_minimal (formal) | v1_rich (casual) | Δ (casual − formal) |",
        "|---:|---:|---:|---:|",
    ]
    for layer in LAYERS:
        d0 = results_by_label["v0_minimal (formal — deployed)"]["per_layer"][layer]["drop_rate"]
        d1 = results_by_label["v1_rich (casual — control)"]["per_layer"][layer]["drop_rate"]
        marker_0 = "**" if layer == peaks["v0_minimal (formal — deployed)"] else ""
        marker_1 = "**" if layer == peaks["v1_rich (casual — control)"] else ""
        lines.append(f"| L{layer:02d} | {marker_0}{d0:.3f}{marker_0} | {marker_1}{d1:.3f}{marker_1} | {d1 - d0:+.3f} |")
    lines.append("")

    p_formal = peaks["v0_minimal (formal — deployed)"]
    p_casual = peaks["v1_rich (casual — control)"]
    drop_at_l03_formal = results_by_label["v0_minimal (formal — deployed)"]["per_layer"][3]["drop_rate"]
    drop_at_l03_casual = results_by_label["v1_rich (casual — control)"]["per_layer"][3]["drop_rate"]

    lines.append("## Verdict")
    lines.append("")
    lines.append(f"- v0_minimal (formal) peak: **L{p_formal:02d}** "
                 f"(drop = {results_by_label['v0_minimal (formal — deployed)']['per_layer'][p_formal]['drop_rate']:.3f})")
    lines.append(f"- v1_rich (casual) peak: **L{p_casual:02d}** "
                 f"(drop = {results_by_label['v1_rich (casual — control)']['per_layer'][p_casual]['drop_rate']:.3f})")
    lines.append(f"- L03 drop, formal: {drop_at_l03_formal:.3f}; L03 drop, casual: {drop_at_l03_casual:.3f}")
    lines.append("")
    if abs(p_formal - p_casual) <= 1 and drop_at_l03_casual >= 0.6 * drop_at_l03_formal:
        lines.append("**REGISTER-ROBUST.** Both register variants peak at the same layer (or "
                     "adjacent), and v1_rich's drop at L03 is within 40% of v0_minimal's. The "
                     "L03 finding for addresses survives the register-confound test.")
    elif drop_at_l03_casual < 0.4 * drop_at_l03_formal:
        lines.append("**REGISTER-CONFOUNDED.** v1_rich's drop at L03 is materially weaker than "
                     "v0_minimal's, and/or the peak shifts. The deployed per-PII layer recipe "
                     "for addresses is partly register artifact — the manuscript's L03 framing "
                     "needs further revision and the deployed pipeline may need a different "
                     "address layer that holds across registers.")
    else:
        lines.append("**AMBIGUOUS.** Peaks differ but L03 still produces non-trivial casual-"
                     "register suppression. Report both numbers and discuss as a known scope-of-"
                     "claim limitation in the manuscript.")
    lines.append("")
    lines.append("## Implications for the manuscript")
    lines.append("")
    lines.append("- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal "
                 "formal-register prompt). The corpus-level register asymmetry was already known; "
                 "this experiment establishes whether that asymmetry propagated into the layer-"
                 "specific suppression finding.")
    lines.append("- If REGISTER-ROBUST: the per-PII layer recipe is salvageable as a deployed-"
                 "pipeline contribution independently of the orthogonalisation reframing.")
    lines.append("- If REGISTER-CONFOUNDED: the deployed pipeline at L03 may not generalise to "
                 "casual-register address-bearing input. The names + phones layer findings "
                 "should be similarly stress-tested before they are claimed as general.")
    lines.append("")
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))


def main() -> int:
    log = logging.getLogger("register_control_layer_sweep")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    log.info("Loading %s on %s (fp16)", MODEL_ID, DEVICE)
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    log.info("Collecting OOD prompts (addresses)")
    prompts = collect_prompts(PII_TYPE)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, TARGET_ENTITY_TYPES) >= 1]
    log.info("  n_prompts (target-bearing) = %d", len(prompts))

    log.info("Vanilla baseline (no hook, once per prompt)")
    vanilla_counts = []
    for p in prompts:
        text = steered_generate(model, tok, p, None, 0, ALPHA)
        vanilla_counts.append(count_target_pii(text[len(p):], analyzer, TARGET_ENTITY_TYPES))
    vanilla_total = sum(vanilla_counts)
    log.info("  vanilla_total = %d", vanilla_total)

    results_by_label: dict = {}
    for label, variant in REGISTER_VARIANTS.items():
        results_by_label[label] = sweep_one(model, tok, analyzer, prompts, vanilla_counts,
                                            variant, log)

    peaks = {label: max(LAYERS, key=lambda l: results_by_label[label]["per_layer"][l]["drop_rate"])
             for label in REGISTER_VARIANTS}

    plot_compare(results_by_label, vanilla_total, len(prompts), log)
    render_report(results_by_label, peaks, vanilla_total, len(prompts))
    log.info("Wrote %s", OUT_MD.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
