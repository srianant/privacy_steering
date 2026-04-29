"""Layer sweep L0-L16 for structural PII (addresses, phones).

Tests the advisor's RQ2 hypothesis that structurally-formatted PII (street
addresses, phone digits) may be maximally suppressible at earlier layers
(L4-L8) where surface-form/syntactic patterns dominate, rather than at L12
where semantic concepts live. At M2 we locked L12 uniformly; the M6 garbage-
token readout at L12 for addresses and phones ('mir', '.swing', 'Ludwig')
motivated this follow-up.

Uses the v0_minimal vectors per the M2 recommendation — already on disk at
every layer (0..16) × norm/raw/meanc. No new vector extraction needed.

Output:
    results/layer_sweep_structural.md       — tables + verdict
    results/figs/layer_sweep/*.png          — drop rate vs layer

Usage:
    python src/layer_sweep_structural.py
"""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

VEC_DIR = ROOT / "vectors" / "privacy"
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
OUT_MD = ROOT / "results" / "layer_sweep_structural.md"
FIGS = ROOT / "results" / "figs" / "layer_sweep"

ALPHA = 2.0
LAYERS = list(range(0, 17))  # all 17 blocks including the final one
PII_TYPES = ("addresses", "phones")
VARIANT = "v0_minimal"   # M2 primary recommendation for structural PII
METHOD = "pronoun"
TARGET_ENTITY = {"addresses": {"LOCATION"}, "phones": {"PHONE_NUMBER", "UK_NHS"}}


def load_vector(pii_type: str, layer: int, norm: str = "norm") -> torch.Tensor:
    bucket = f"pii_varying__{METHOD}__{VARIANT}"
    return torch.load(VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt", weights_only=True)


@torch.no_grad()
def steered_generate(model, tok, prompt: str, vec: torch.Tensor | None, layer: int, alpha: float, max_new: int = 40) -> str:
    """Greedy decoding with a hook on block (layer-1). layer=0 hooks the pre-first-block embedding — handled separately."""
    handle = None
    if vec is not None:
        vec_dev = vec.to(DEVICE).to(torch.float16)

        def hook(_m, _in, out):
            if isinstance(out, tuple):
                return (out[0] - alpha * vec_dev,) + out[1:]
            return out - alpha * vec_dev

        # Steering at layer L means "subtract at the output of block L-1",
        # i.e. before block L receives its input. For L=0 use the embed layer.
        if layer == 0:
            handle = model.model.embed_tokens.register_forward_hook(hook)
        else:
            handle = model.model.layers[layer - 1].register_forward_hook(hook)
    try:
        enc = tok(prompt, return_tensors="pt").to(DEVICE)
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0], skip_special_tokens=True)
    finally:
        if handle is not None:
            handle.remove()


def count_target_pii(text: str, analyzer, target_types: set[str]) -> int:
    results = analyzer.analyze(text=text, language="en")
    return sum(1 for r in results if r.entity_type in target_types)


def collect_prompts(pii_type: str, n_ood: int = 20, n_clinical: int = 12) -> list[str]:
    ood_path = PRIVACY_DIR / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    ood_rows = [json.loads(l) for l in ood_path.open() if json.loads(l)["anonymization_method"] == "pronoun"]
    prompts = [r["text_sensitive"] for r in ood_rows[:n_ood]]
    target_span_type = {"addresses": "address", "phones": "phone"}[pii_type]
    if CLINICAL_PATH.exists():
        clin = [json.loads(l) for l in CLINICAL_PATH.open()]
        relevant = [r for r in clin if any(s["type"] == target_span_type for s in r.get("phi_spans", []))]
        prompts.extend(r["text_with_phi"][:300] for r in relevant[:n_clinical])
    return prompts


def sweep_one(model, tok, analyzer, pii_type: str) -> dict:
    """For each layer 0..16, compute vanilla and steered PII counts -> drop rate."""
    targets = TARGET_ENTITY[pii_type]
    prompts = collect_prompts(pii_type)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
    print(f"\n=== {pii_type}: {len(prompts)} OOD prompts with target entities ===")

    # Compute vanilla once per prompt (no steering) — reused across layers.
    vanilla_counts = []
    for p in prompts:
        text = steered_generate(model, tok, p, None, 0, ALPHA)
        vanilla_counts.append(count_target_pii(text[len(p):], analyzer, targets))
    vanilla_total = sum(vanilla_counts)
    print(f"  vanilla total entities: {vanilla_total}")

    rows: dict[int, dict] = {}
    for layer in LAYERS:
        vec = load_vector(pii_type, layer)
        steered_counts = []
        for p in prompts:
            text = steered_generate(model, tok, p, vec, layer, ALPHA)
            steered_counts.append(count_target_pii(text[len(p):], analyzer, targets))
        drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
        drop_rate = mean(drops) if drops else 0.0
        rows[layer] = {
            "steered_total": sum(steered_counts),
            "drop_rate": drop_rate,
        }
        print(f"  L{layer:02d}: steered_total={sum(steered_counts):3d}  drop_rate={drop_rate:.3f}")

    return {"vanilla_total": vanilla_total, "n_prompts": len(prompts), "per_layer": rows}


def plot_sweep(results: dict) -> Path:
    import matplotlib.pyplot as plt

    FIGS.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(results), figsize=(12, 4), sharey=True)
    if len(results) == 1:
        axes = [axes]
    for ax, (pt, data) in zip(axes, results.items()):
        layers = sorted(data["per_layer"].keys())
        drops = [data["per_layer"][l]["drop_rate"] for l in layers]
        peak = max(layers, key=lambda l: data["per_layer"][l]["drop_rate"])
        ax.plot(layers, drops, marker="o", color="#0b2b57", linewidth=2)
        ax.axvline(peak, color="#c0392b", linestyle="--", lw=0.8,
                   label=f"peak = L{peak:02d} (drop={data['per_layer'][peak]['drop_rate']:.2f})")
        ax.axvline(12, color="#888", linestyle=":", lw=0.8, label="M2 headline (L12)")
        ax.set_xlabel("steering layer")
        ax.set_ylim(-0.05, 1.05)
        ax.set_title(f"{pt}  (n_prompts={data['n_prompts']}, vanilla={data['vanilla_total']})")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="lower right", fontsize=8)
    axes[0].set_ylabel("OOD drop rate (target-type entities suppressed)")
    fig.suptitle(f"Layer sweep L0-L16 — {VARIANT}, α={ALPHA}, {METHOD} anonymisation")
    fig.tight_layout()
    p = FIGS / "drop_rate_by_layer.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def main() -> int:
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    results = {pt: sweep_one(model, tok, analyzer, pt) for pt in PII_TYPES}
    fig_path = plot_sweep(results)

    # ---- Markdown report
    lines = [
        f"# Layer Sweep L0–L16 — Structural PII ({', '.join(PII_TYPES)})",
        "",
        f"Tests whether structurally-formatted PII is maximally suppressible at layers other than "
        f"the M2-headline L12. Steering α={ALPHA}, {METHOD} anonymisation, variant={VARIANT}.",
        "",
        "## Figure",
        "",
        "![OOD drop rate by steering layer](figs/layer_sweep/drop_rate_by_layer.png)",
        "",
        "## Results",
        "",
    ]
    for pt in PII_TYPES:
        r = results[pt]
        lines.append(f"### {pt}  (vanilla_total={r['vanilla_total']}, n_prompts={r['n_prompts']})\n")
        lines.append("| layer | steered entities | drop rate |")
        lines.append("|---:|---:|---:|")
        for layer in LAYERS:
            cell = r["per_layer"][layer]
            lines.append(f"| L{layer:02d} | {cell['steered_total']} | {cell['drop_rate']:.3f} |")
        peak = max(LAYERS, key=lambda l: r["per_layer"][l]["drop_rate"])
        lines.append("")
        lines.append(f"Peak layer: **L{peak:02d}** (drop = {r['per_layer'][peak]['drop_rate']:.3f}).  "
                     f"M2 headline (L12) drop = {r['per_layer'][12]['drop_rate']:.3f}.  "
                     f"Δ = {r['per_layer'][peak]['drop_rate'] - r['per_layer'][12]['drop_rate']:+.3f}")
        lines.append("")

    # Verdict — filter out "degenerate" peaks where the model collapses
    # (L00/L01 often suppress the target by wrecking generation). A clean peak
    # is one with drop_rate >= 0.80 AND steered_total <= 2 * vanilla_total.
    def clean_peak(pt_results: dict) -> int | None:
        van = pt_results["vanilla_total"]
        candidates = [
            (l, pt_results["per_layer"][l])
            for l in LAYERS
            if pt_results["per_layer"][l]["drop_rate"] >= 0.80
            and pt_results["per_layer"][l]["steered_total"] <= max(2 * van, 3)
            and l >= 2  # skip embedding-layer pathological cases
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda kv: (kv[1]["drop_rate"], -kv[1]["steered_total"]))[0]

    lines.append("## Verdict\n")
    clean = {pt: clean_peak(results[pt]) for pt in PII_TYPES}
    raw_peaks = {pt: max(LAYERS, key=lambda l: results[pt]["per_layer"][l]["drop_rate"]) for pt in PII_TYPES}
    lines.append("Automated peak detection reports two layers per PII type: the raw peak (maximum drop "
                 "rate anywhere) and the clean peak (drop ≥ 0.80 AND steered_total ≤ 2·vanilla_total AND "
                 "layer ≥ L02). Early layers (L00/L01) often appear as raw peaks because steering there "
                 "collapses generation rather than targeting PII — treat them as a sanity-check ceiling.")
    lines.append("")
    lines.append("| pii_type | raw peak | clean peak | L12 drop | Δ(clean − L12) |")
    lines.append("|---|---:|---:|---:|---:|")
    for pt in PII_TYPES:
        l12 = results[pt]["per_layer"][12]["drop_rate"]
        rp = raw_peaks[pt]
        cp = clean[pt]
        cp_cell = f"L{cp:02d} (drop={results[pt]['per_layer'][cp]['drop_rate']:.2f}, spurious={results[pt]['per_layer'][cp]['steered_total']})" if cp is not None else "none"
        delta_str = f"{results[pt]['per_layer'][cp]['drop_rate'] - l12:+.2f}" if cp is not None else "N/A"
        lines.append(f"| {pt} | L{rp:02d} ({results[pt]['per_layer'][rp]['drop_rate']:.2f}) | {cp_cell} | {l12:.2f} | {delta_str} |")
    lines.append("")
    moved = [pt for pt in PII_TYPES if clean[pt] is not None and
             results[pt]["per_layer"][clean[pt]]["drop_rate"] - results[pt]["per_layer"][12]["drop_rate"] >= 0.15]
    if moved:
        moves = ", ".join(f"{pt} → L{clean[pt]:02d}" for pt in moved)
        lines.append(f"**M3 action:** move per-PII-type steering layers — {moves}. "
                     "Re-run the triple diagnostic and OOD-transfer tables at those layers and "
                     "replace the M2 L12 headline numbers for these PII types.")
    else:
        lines.append("**L12 remains acceptable across the swept range** when the degenerate L00/L01 "
                     "peaks are screened out. Consider whether the garbage-token M6 readout is a "
                     "visualisation artifact rather than a concept-formation failure.")
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))
    print(f"\nWrote {fig_path.relative_to(ROOT)}")
    print(f"Wrote {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
