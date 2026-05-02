"""Names-divergence exploratory analysis (CPU-only).

Implements a CPU-only subset of [project_plan/names_divergence_plan.md]
to investigate why the deep-band names hypothesis was falsified on both
1B (peak L09 / 56% depth) and 8B (peak L07 / 22% depth).

Sections produced (item codes from the plan):
  A1' — Within-model self-similarity heatmap (17×17 for 1B, 33×33 for 8B);
        the cross-model variant is dimension-mismatched (1B d=2048 vs 8B
        d=4096) so we report within-model "plateau" structure instead.
  A3  — Per-layer cosine sim names vs addresses within each model.
  A4  — Per-layer L2 norm of names vectors with depth-fraction overlay.
  A5  — Cosine sim across variants (v0/v1/v2 + v1mp where available) at
        each model's empirical peak layer.
  B1  — Enumerate all clean-passing layers on each model for names.
  B2  — Depth-fraction-normalised drop-rate overlay 1B + 8B.
  B3  — Mean drop in the *predicted* deep band per model — quantifies the
        falsification.
  C1  — Subword tokens per name across Llama-3.2 / Llama-3.1 / Qwen3
        tokenizers on the pii_varying names corpus.

CPU-only — operates on cached vectors + layer_sweep JSON outputs +
pre-downloaded HF tokenizers. No model load. Runs in ~10–15 min.

Output:
  results/analyses/names_divergence_analysis.md        (combined report)
  results/figs/names_divergence/*.png         (per-section figures)
"""
from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
import torch
from transformers import AutoTokenizer

from _root import find_project_root

ROOT = find_project_root()
RESULTS = ROOT / "results"
FIGS = RESULTS / "figs" / "analyses" / "names_divergence"
VEC_DIR = ROOT / "vectors" / "privacy"

MODELS = {
    "llama-3-2-1b": {"n_layers": 16, "hf_id": "meta-llama/Llama-3.2-1B", "vec_suffix": "", "peak_names": 9},
    "llama-3-1-8b": {"n_layers": 32, "hf_id": "meta-llama/Llama-3.1-8B", "vec_suffix": "__llama-3-1-8b", "peak_names": 7},
}


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_vec(pii: str, method: str, variant: str, alias_suffix: str, layer: int,
             norm: str = "norm") -> torch.Tensor | None:
    bucket = f"pii_varying__{method}__{variant}{alias_suffix}"
    p = VEC_DIR / pii / bucket / f"layer_{layer:02d}_{norm}.pt"
    if not p.exists():
        return None
    return torch.load(p, weights_only=True).float()


def load_all_layers(pii: str, method: str, variant: str, alias_suffix: str,
                    n_layers: int) -> list[torch.Tensor | None]:
    return [load_vec(pii, method, variant, alias_suffix, l) for l in range(n_layers + 1)]


def cos(a: torch.Tensor, b: torch.Tensor) -> float:
    return float(torch.nn.functional.cosine_similarity(a.flatten(), b.flatten(), dim=0))


# ---------------------------------------------------------------------------
# Section A1' — Within-model self-similarity heatmap
# ---------------------------------------------------------------------------

def section_a1prime() -> tuple[str, list[str]]:
    """For each model: cos(v_layer_i, v_layer_j) for all i,j across names
    layers. Reveals the 'plateau' structure: a tall plateau means the
    direction is stable across layers, an isolated peak means a unique
    direction at that depth."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    blocks: list[str] = []
    for ax, (alias, meta) in zip(axes, MODELS.items()):
        vecs = load_all_layers("names", "pronoun", "v0_minimal", meta["vec_suffix"], meta["n_layers"])
        n = len(vecs)
        M = np.full((n, n), np.nan)
        for i in range(n):
            for j in range(n):
                if vecs[i] is not None and vecs[j] is not None:
                    M[i, j] = cos(vecs[i], vecs[j])
        im = ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, origin="lower")
        ax.set_title(f"{alias} names (pronoun, v0_minimal)")
        ax.set_xlabel("layer j")
        ax.set_ylabel("layer i")
        plt.colorbar(im, ax=ax, fraction=0.04, label="cos(v_i, v_j)")
        # Mark empirical peak
        peak = meta["peak_names"]
        ax.axhline(peak, color="lime", lw=0.8, alpha=0.7)
        ax.axvline(peak, color="lime", lw=0.8, alpha=0.7)
        # Plateau width: how many neighbouring layers have cos >= 0.8 with the peak
        peak_row = M[peak]
        plateau = sum(1 for v in peak_row if not np.isnan(v) and v >= 0.8)
        blocks.append(
            f"- **{alias}**: empirical peak L{peak:02d}; plateau-width "
            f"(cos ≥ 0.80 with peak) = **{plateau} layers** out of {n}."
        )
    fig.suptitle("A1′ — Within-model names-vector self-similarity")
    fig.tight_layout()
    p = FIGS / "a1prime_self_similarity_heatmap.png"
    fig.savefig(p, dpi=120, bbox_inches="tight")
    plt.close(fig)
    md = "## A1′ — Within-model self-similarity heatmap\n\n"
    md += f"![self-similarity heatmap](figs/names_divergence/{p.name})\n\n"
    md += ("Cross-model comparison (1B-L09 vs 8B-L07) is dimension-mismatched "
           "(d=2048 vs d=4096) and requires Procrustes alignment we haven't "
           "run; instead we report within-model self-similarity. A wide "
           "plateau means the names direction is broadly stable across "
           "layers; an isolated peak means it's unique at one layer.\n\n")
    md += "\n".join(blocks) + "\n"
    return md, [str(p)]


# ---------------------------------------------------------------------------
# Section A3 — names vs addresses cosine, per layer, within each model
# ---------------------------------------------------------------------------

def section_a3() -> tuple[str, list[str]]:
    fig, ax = plt.subplots(figsize=(8, 5))
    for alias, meta in MODELS.items():
        names_vs = load_all_layers("names", "pronoun", "v0_minimal", meta["vec_suffix"], meta["n_layers"])
        addr_vs = load_all_layers("addresses", "pronoun", "v0_minimal", meta["vec_suffix"], meta["n_layers"])
        ys = []
        xs_pct = []
        for l in range(len(names_vs)):
            if names_vs[l] is not None and addr_vs[l] is not None:
                ys.append(cos(names_vs[l], addr_vs[l]))
                xs_pct.append(100 * l / meta["n_layers"])
        ax.plot(xs_pct, ys, marker="o", label=f"{alias} (n_layers={meta['n_layers']})")
    ax.set_xlabel("layer depth %")
    ax.set_ylabel("cos(names, addresses)")
    ax.set_title("A3 — Per-layer cos(names, addresses) within each model")
    ax.axhline(0, color="k", lw=0.5)
    ax.grid(True, alpha=0.3)
    ax.legend()
    p = FIGS / "a3_names_vs_addresses.png"
    fig.tight_layout()
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return (
        "## A3 — Names vs addresses cosine per layer (within each model)\n\n"
        f"![A3](figs/names_divergence/{p.name})\n\n"
        "If the shallow-mid names peak shares a direction with addresses, the "
        "two vectors should be near-parallel at the peak depth — confounding "
        "interpretation. Per-layer line shows whether the directions overlap.\n",
        [str(p)],
    )


# ---------------------------------------------------------------------------
# Section A4 — L2 norms per layer
# ---------------------------------------------------------------------------

def section_a4() -> tuple[str, list[str]]:
    fig, ax = plt.subplots(figsize=(8, 5))
    notes: list[str] = []
    for alias, meta in MODELS.items():
        vs = load_all_layers("names", "pronoun", "v0_minimal", meta["vec_suffix"], meta["n_layers"])
        norms = [float(v.norm()) if v is not None else None for v in vs]
        xs_pct = [100 * l / meta["n_layers"] for l in range(len(vs))]
        ax.plot(xs_pct, norms, marker="o", label=f"{alias}")
        peak_l = meta["peak_names"]
        notes.append(f"- **{alias}**: ‖v_L{peak_l:02d}‖ = {norms[peak_l]:.3f}; max-norm layer L{int(np.argmax([n or 0 for n in norms])):02d}")
    ax.set_xlabel("layer depth %")
    ax.set_ylabel("‖v_layer‖₂")
    ax.set_title("A4 — Per-layer L2 norm of names vector (norm-variant)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    p = FIGS / "a4_l2_norm_per_layer.png"
    fig.tight_layout()
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return (
        "## A4 — Per-layer L2 norm of names vector\n\n"
        f"![A4](figs/names_divergence/{p.name})\n\n"
        + "\n".join(notes) + "\n\n"
        "Note: vectors are saved post-normalisation (`norm` variant), so the "
        "norm is computed before the unit-normalisation step is applied at "
        "inference. The empirical peak layer being where the norm is highest "
        "would suggest 'magnitude-driven' rather than 'direction-driven' "
        "steering.\n",
        [str(p)],
    )


# ---------------------------------------------------------------------------
# Section A5 — Variant cosine at peak layer per model
# ---------------------------------------------------------------------------

def section_a5() -> tuple[str, list[str]]:
    md = "## A5 — Cosine across variants at empirical peak (names)\n\n"
    for alias, meta in MODELS.items():
        peak = meta["peak_names"]
        suffix = meta["vec_suffix"]
        variants = ["v0_minimal", "v1_rich", "v2_noisy"]
        vs = {}
        for v in variants:
            t = load_vec("names", "pronoun", v, suffix, peak)
            if t is not None:
                vs[v] = t
        # Add v1_multipronoun (1B only) — different method
        v1mp = load_vec("names", "multi_pronoun", "v1_multipronoun", suffix, peak)
        if v1mp is not None:
            vs["v1_multipronoun"] = v1mp
        keys = list(vs.keys())
        md += f"### {alias} @ L{peak:02d}\n\n| | " + " | ".join(keys) + " |\n"
        md += "|---|" + "---:|" * len(keys) + "\n"
        for ka in keys:
            cells = [f"{cos(vs[ka], vs[kb]):+.3f}" for kb in keys]
            md += f"| {ka} | " + " | ".join(cells) + " |\n"
        md += "\n"
    return md, []


# ---------------------------------------------------------------------------
# Section B1, B2, B3 — re-analysis of layer_sweep JSONs
# ---------------------------------------------------------------------------

def section_b() -> tuple[str, list[str]]:
    out_paths: list[str] = []
    md = "## B — Layer-sweep re-analysis (existing JSONs)\n\n"

    sweeps = {
        "llama-3-2-1b": json.load(open(RESULTS / "outputs/layer_sweep__llama-3-2-1b.json")),
        "llama-3-1-8b": json.load(open(RESULTS / "outputs/layer_sweep__llama-3-1-8b.json")),
    }

    # Reconstruct per-layer drops from the prompt-level data: 1 - mean(steered/vanilla)
    # excluding prompts with vanilla=0.
    def per_layer_means(d):
        n_layers = d["n_layers"]
        # outcomes[pii_type] has the ready-aggregated per-layer agg already
        # but we recompute from drops_by_pii to handle missing data
        out = {}
        for pii, drops in d["drops_by_pii"].items():
            per_layer = {l: [] for l in range(n_layers + 1)}
            for prompt_drop in drops:
                v = prompt_drop["vanilla"]
                if v <= 0:
                    continue
                for l_str, s in prompt_drop["steered"].items():
                    l = int(l_str)
                    per_layer[l].append(1 - s / v)
            out[pii] = {
                l: (mean(vals) if vals else None, np.std(vals) if vals else None)
                for l, vals in per_layer.items()
            }
        return out

    layer_means = {alias: per_layer_means(d) for alias, d in sweeps.items()}

    # B1 — clean-passing layers
    md += "### B1 — All layers passing cleanness (drop ≥ 0.5) for names\n\n"
    md += "| model | layers passing cleanness (drop ≥ 0.5) | count |\n|---|---|---:|\n"
    for alias, lm in layer_means.items():
        if "names" not in lm:
            continue
        passing = [l for l, (m, _s) in lm["names"].items() if m is not None and m >= 0.5]
        md += f"| {alias} | {', '.join(f'L{l:02d}' for l in passing) or '—'} | {len(passing)} |\n"
    md += "\n"

    # B2 — depth-fraction-normalised drop overlay
    fig, ax = plt.subplots(figsize=(9, 5))
    for alias, lm in layer_means.items():
        if "names" not in lm:
            continue
        n_layers = sweeps[alias]["n_layers"]
        xs = []
        ys = []
        for l, (m, _s) in sorted(lm["names"].items()):
            if m is not None:
                xs.append(100 * l / n_layers)
                ys.append(m)
        ax.plot(xs, ys, marker="o", label=alias)
    ax.axhline(0.5, color="#888", linestyle=":", lw=0.7, label="cleanness=0.5")
    ax.axvspan(60, 85, color="orange", alpha=0.15, label="committed deep band 60–85%")
    ax.set_xlabel("layer depth %")
    ax.set_ylabel("OOD drop rate (names)")
    ax.set_title("B2 — Depth-normalised names drop curves (1B vs 8B)")
    ax.set_ylim(-0.1, 1.05)
    ax.grid(True, alpha=0.3)
    ax.legend()
    p = FIGS / "b2_depth_normalised_overlay.png"
    fig.tight_layout()
    fig.savefig(p, dpi=120)
    plt.close(fig)
    out_paths.append(str(p))
    md += f"### B2 — Depth-normalised drop overlay\n\n![B2](figs/names_divergence/{p.name})\n\n"

    # B3 — mean drop in predicted band per model
    md += "### B3 — Mean drop in committed band 60–85% depth per model\n\n"
    md += "| model | layers in band | mean drop in band | falsification quantity |\n|---|---|---:|---|\n"
    for alias, lm in layer_means.items():
        if "names" not in lm:
            continue
        n_layers = sweeps[alias]["n_layers"]
        in_band = [l for l in range(n_layers + 1) if 0.60 <= l / n_layers <= 0.85]
        in_band_drops = [lm["names"][l][0] for l in in_band if lm["names"][l][0] is not None]
        m = mean(in_band_drops) if in_band_drops else None
        verdict = (
            "✅ in-band-clean" if m is not None and m >= 0.5
            else f"❌ band mean = {m:.3f} < 0.5 cleanness"
            if m is not None
            else "no data"
        )
        md += f"| {alias} | {', '.join(f'L{l:02d}' for l in in_band)} | {m:.3f} | {verdict} |\n"
    md += "\n"

    return md, out_paths


# ---------------------------------------------------------------------------
# Section C1 — tokenizer fragmentation
# ---------------------------------------------------------------------------

def section_c1() -> tuple[str, list[str]]:
    # Sample names from the corpus
    name_path = ROOT / "data" / "contrastive_pairs" / "names" / "ood" / "pii_varying_v1_rich.jsonl"
    rows = [json.loads(l) for l in name_path.open()]
    pronoun_rows = [r for r in rows if r["anonymization_method"] == "pronoun"]

    # Derive name strings: diff between text_sensitive and text_anonymous to
    # extract the name span. Crude but works since pronoun anonymisation
    # replaces only the name with a pronoun.
    import re
    name_set = set()
    for r in pronoun_rows[:100]:
        s = r["text_sensitive"]
        a = r["text_anonymous"]
        # Find the first 1-3 word capitalised span in s that's not in a
        for m in re.finditer(r"(?:Dr\. |Mr\. |Mrs\. |Ms\. |Prof\. )?[A-Z][a-z]+(?: [A-Z][a-z]+){1,2}", s):
            cand = m.group(0)
            if cand not in a:
                name_set.add(cand)
                break
    names = sorted(name_set)[:50]

    tokenisers = {
        "Llama-3.2-1B": "meta-llama/Llama-3.2-1B",
        "Llama-3.1-8B": "meta-llama/Llama-3.1-8B",
        "Qwen3-8B-Base": "Qwen/Qwen3-8B-Base",
    }
    counts: dict[str, list[int]] = {}
    for label, hf_id in tokenisers.items():
        try:
            tok = AutoTokenizer.from_pretrained(hf_id)
        except Exception as e:
            counts[label] = []
            continue
        counts[label] = [len(tok.encode(n, add_special_tokens=False)) for n in names]

    md = "## C1 — Subword tokens per name across tokenizers\n\n"
    md += f"Sample: {len(names)} names from `pii_varying_v1_rich.jsonl` (pronoun rows).\n\n"
    md += "| tokenizer | mean tokens/name | median | max | min |\n|---|---:|---:|---:|---:|\n"
    for label, c in counts.items():
        if not c:
            md += f"| {label} | (load failed) | — | — | — |\n"
            continue
        md += f"| {label} | {np.mean(c):.2f} | {int(np.median(c))} | {max(c)} | {min(c)} |\n"
    md += "\n"

    fig, ax = plt.subplots(figsize=(8, 5))
    width = 0.25
    x = np.arange(len(names))
    for i, (label, c) in enumerate(counts.items()):
        if c:
            ax.bar(x + i * width, c, width, label=label)
    ax.set_xlabel(f"name index (0..{len(names)-1})")
    ax.set_ylabel("subword tokens")
    ax.set_title("C1 — Tokens per name across tokenizers")
    ax.legend()
    p = FIGS / "c1_tokens_per_name.png"
    fig.tight_layout()
    fig.savefig(p, dpi=120)
    plt.close(fig)
    md += f"![C1](figs/names_divergence/{p.name})\n"
    return md, [str(p)]


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def main() -> int:
    FIGS.mkdir(parents=True, exist_ok=True)
    sections = []
    print("running A1' (within-model self-similarity)...")
    sections.append(section_a1prime())
    print("running A3 (names vs addresses cosine)...")
    sections.append(section_a3())
    print("running A4 (L2 norms)...")
    sections.append(section_a4())
    print("running A5 (variant cosines at peak)...")
    sections.append(section_a5())
    print("running B (layer_sweep re-analysis)...")
    sections.append(section_b())
    print("running C1 (tokenizer fragmentation)...")
    sections.append(section_c1())
    md = (
        "# Names-divergence exploratory analysis (1B vs 8B)\n\n"
        "Generated by [`src/eval/names_divergence_eda.py`](../src/eval/names_divergence_eda.py). "
        "Implements CPU-only items A1′/A3/A4/A5 + B1/B2/B3 + C1 from "
        "[`project_plan/names_divergence_plan.md`](../project_plan/names_divergence_plan.md). "
        "No transformer load; runs in ~10–15 min on cached vectors and JSONs.\n\n"
    )
    for s, _ in sections:
        md += s + "\n---\n\n"
    out = RESULTS / "analyses" / "names_divergence_analysis.md"
    out.write_text(md)
    print(f"\nWrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
