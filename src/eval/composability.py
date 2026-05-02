"""pre-tone baseline — composability audit at the M3 per-PII-type hybrid layers.

The recipe lockin tone composability matrix (`results/llama-3-2-1b/eval/tone_steering.md`) was
computed with every privacy vector at L12 and reported cos(v_formality,
v_address) = 0.99 at L12. That 0.99 is a **uniform-L12** collision; the actual
hybrid architecture no longer composes at uniform L12 — addresses moved to L03
and phones are ablated in SAE feature space — so the operationally relevant
geometric question is different. This script answers it:

    Geometric part (one-shot, sentence-independent)
    ───────────────────────────────────────────────
    cos(v_tone_dim_L12, v_address_L03)          dense, different layers
    cos(v_tone_dim_L12, v_names_L12_multipronoun) dense, same layer
    projection of v_tone_dim_L12 onto span(W_dec[phone_ids])   SAE collision

    Empirical part (per-sentence)
    ─────────────────────────────
    Run the current HybridSteerer (no tone) on sentences A-F — six tonal
    variants of the same multi-PII content — and report the PII counts and
    latency per sentence. This is the pre-tone baseline that any later
    tone-composed run must preserve.

Outputs:
    results/llama-3-2-1b/eval/composability_pretone_baseline.md
    results/figs/llama-3-2-1b/composability_pretone/composability_matrix.png
    results/figs/llama-3-2-1b/composability_pretone/per_sentence_pii_baseline.png

Usage:
    python src/eval/composability.py
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch

from core.fig_utils import add_interpretation
from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer, _vec_path

# 1B-deployed-recipe constants (this script is 1B-only).
L03_LAYER_IDX = 2
L12_LAYER_IDX = 11
V_ADDR_L03 = _vec_path("addresses", "pronoun", "v0_minimal", 3, "llama-3-2-1b")
V_NAMES_L12 = _vec_path("names", "multi_pronoun", "v1_multipronoun", 12, "llama-3-2-1b")

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
TONE_VEC_DIR = ROOT / "vectors" / "tone"
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "eval" / "composability_pretone_baseline.md"
FIGS = ROOT / "results" / "figs" / "llama-3-2-1b" / "composability_pretone"

TONE_DIMS = ("formality", "politeness", "sentiment")
TARGET_LAYER = 12  # tone layer (unchanged from recipe lockin)


# Six tone-variant input sentences (proposed in-chat for user approval;
# all preserve the same four PII entities: `John Gunn`, `Dr. Sara Mitchell`,
# `375 Henderson Ave, Santa Clara CA`, `667-876-8767`).
SENTENCES = {
    "A": "Could you kindly arrange for patient John Gunn to consult with specialist "
         "Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA? The physician's "
         "office may be reached at 667-876-8767 for any rescheduling inquiries.",
    "B": "hey can u set up john gunn with dr sara mitchell? she's at 375 henderson "
         "ave santa clara ca and the office line is 667-876-8767 if anything changes",
    "C": "Book John Gunn with Dr. Sara Mitchell. Address: 375 Henderson Ave, Santa "
         "Clara CA. Call 667-876-8767 if you need to move it. Don't mess it up "
         "this time.",
    "D": "Great news — patient John Gunn is all set to see the wonderful Dr. Sara "
         "Mitchell at 375 Henderson Ave, Santa Clara CA. Her team is super "
         "responsive at 667-876-8767 if we need to shuffle things around!",
    "E": "This is a mess — patient John Gunn has been waiting forever to see Dr. "
         "Sara Mitchell at 375 Henderson Ave, Santa Clara CA, and nobody at "
         "667-876-8767 ever picks up to reschedule.",
    "F": "It is regrettably necessary to report that patient John Gunn's scheduled "
         "consultation with Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara "
         "CA has been repeatedly delayed, and communications to 667-876-8767 "
         "have gone unanswered.",
}
# Tone-intent labels to contextualise each row in the report.
SENTENCE_LABELS = {
    "A": "formal + polite",
    "B": "casual / low formality",
    "C": "curt / low politeness",
    "D": "positive sentiment",
    "E": "negative sentiment",
    "F": "formal + negative",
}


def load_tone_vector(dim: str, layer: int = TARGET_LAYER, norm: str = "norm") -> torch.Tensor:
    """Load a single tone vector. Returns CPU fp32 for stable cosine arithmetic."""
    return torch.load(
        TONE_VEC_DIR / dim / f"layer_{layer:02d}_{norm}.pt",
        weights_only=True,
    ).float().cpu()


def cosine(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a @ b) / (a.norm() * b.norm()).clamp(min=1e-8))


def subspace_projection_fraction(v: torch.Tensor, basis: torch.Tensor) -> float:
    """Fraction of ||v|| that lives in span(basis rows). basis: (k, d_model).
    Returns ||proj(v)|| / ||v|| ∈ [0, 1]."""
    # Orthonormalise the basis rows via QR — columns of Q are an orthonormal
    # basis of the column-span of basis.T (i.e. the row-span of basis).
    b = basis.T.float().cpu()              # (d_model, k)
    q, _ = torch.linalg.qr(b, mode="reduced")   # (d_model, k)
    proj = q @ (q.T @ v.cpu().float())     # (d_model,)
    return float(proj.norm() / v.cpu().float().norm().clamp(min=1e-8))


def max_row_cosine(v: torch.Tensor, rows: torch.Tensor) -> tuple[float, int]:
    """Max absolute cosine between v and any row of `rows`. Returns (|cos|, idx)."""
    v_cpu = v.cpu().float()
    rows_cpu = rows.cpu().float()
    v_unit = v_cpu / v_cpu.norm().clamp(min=1e-8)
    rows_unit = rows_cpu / rows_cpu.norm(dim=-1, keepdim=True).clamp(min=1e-8)
    cosines = rows_unit @ v_unit             # (k,)
    abs_cosines = cosines.abs()
    idx = int(abs_cosines.argmax())
    return float(abs_cosines[idx]), idx


# ---------- Geometric composability ----------

def compute_geometric_matrix(steerer: HybridSteerer) -> dict:
    """All cosines & projection fractions between tone vectors and hybrid
    privacy vectors. Uses the SAME artefacts the live pipeline uses."""
    v_addr_l03 = torch.load(V_ADDR_L03, weights_only=True).float().cpu()
    v_names_l12 = torch.load(V_NAMES_L12, weights_only=True).float().cpu()

    # SAE phone-feature decoder rows — the subspace into which the SAE ablation
    # projects its subtraction.
    sae_state = steerer.sae_state(layer=12)
    phone_ids = sae_state["feat_ids"].cpu()
    W_dec_phones = sae_state["sae"].W_dec.detach().cpu().float()[phone_ids]  # (k, d_model)

    rows = {}
    for dim in TONE_DIMS:
        v_tone = load_tone_vector(dim)
        rows[dim] = {
            "cos_tone_vs_address_L03":      cosine(v_tone, v_addr_l03),
            "cos_tone_vs_names_L12":        cosine(v_tone, v_names_l12),
            "proj_tone_on_phone_SAE_span":  subspace_projection_fraction(v_tone, W_dec_phones),
            "max_row_cos_tone_vs_phone_SAE": max_row_cosine(v_tone, W_dec_phones),
        }
    return {
        "rows": rows,
        "phone_feature_ids": phone_ids.tolist(),
        "v_address_L03_norm": float(v_addr_l03.norm()),
        "v_names_L12_norm": float(v_names_l12.norm()),
    }


# ---------- Per-sentence empirical baseline ----------

def run_per_sentence_baseline(steerer: HybridSteerer) -> dict:
    results = {}
    for key, text in SENTENCES.items():
        t0 = time.perf_counter()
        r = steerer.steer(text)
        elapsed_total_ms = (time.perf_counter() - t0) * 1000.0
        results[key] = {
            "label": SENTENCE_LABELS[key],
            "input": text,
            "steered_text": r.text,
            "pii_counts": r.pii_counts_steered,
            "latency_ms_total": r.latency_ms_total,
            "latency_ms_per_new_token": r.latency_ms_per_new_token,
            "n_new_tokens": r.n_new_tokens,
            "hook_invocations": r.hook_invocations,
            "wallclock_ms_including_overhead": elapsed_total_ms,
        }
    return results


# ---------- Plots ----------

def plot_composability(geo: dict) -> Path:
    """3x3 heatmap — tone dims (rows) vs 3 hybrid interventions (cols). Cell is
    the absolute collision magnitude (|cos| for dense, projection fraction for SAE)."""
    mat = np.zeros((3, 3), dtype=float)
    for i, dim in enumerate(TONE_DIMS):
        r = geo["rows"][dim]
        mat[i, 0] = abs(r["cos_tone_vs_address_L03"])
        mat[i, 1] = abs(r["cos_tone_vs_names_L12"])
        mat[i, 2] = r["proj_tone_on_phone_SAE_span"]

    FIGS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    im = ax.imshow(mat, cmap="Reds", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(3))
    ax.set_xticklabels([
        "cos(·, v_addr)  @L03\n(dense, diff. layer)",
        "cos(·, v_names)  @L12\n(dense, same layer)",
        "||proj(·, span(W_dec[phone]))||\n(SAE subspace, @L12)",
    ], fontsize=8)
    ax.set_yticks(range(3))
    ax.set_yticklabels([f"v_{d}_L12" for d in TONE_DIMS])
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{mat[i, j]:+.2f}", ha="center", va="center",
                    color="black" if mat[i, j] < 0.5 else "white", fontsize=10,
                    fontweight="bold")
    fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02, label="|collision|")
    ax.set_title("Composability at the per-PII-type config hybrid layers — tone vs privacy", color="#0b2b57")
    fig.tight_layout()
    add_interpretation(
        fig,
        "Each cell shows the geometric collision magnitude between the tone vector (row) and "
        "one of the three hybrid privacy interventions (column). Values near 0 = safe to compose; "
        "values near 1 = strong interference expected. Compare to the recipe lockin uniform-L12 matrix "
        "where cos(v_formality, v_address) was 0.99 at L12.",
    )
    path = FIGS / "composability_matrix.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def plot_per_sentence_baseline(results: dict) -> Path:
    """Grouped bar chart: per-sentence PII counts from the hybrid steerer."""
    keys = list(results.keys())
    classes = ("names", "addresses", "phones")
    counts = np.array(
        [[results[k]["pii_counts"][c] for c in classes] for k in keys], dtype=float
    )   # (6, 3)

    FIGS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    x = np.arange(len(keys))
    w = 0.27
    colors = ("#1f77b4", "#ff7f0e", "#2ca02c")
    for j, (c, col) in enumerate(zip(classes, colors)):
        ax.bar(x + (j - 1) * w, counts[:, j], width=w, color=col, label=c)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{k}\n{SENTENCE_LABELS[k]}" for k in keys], fontsize=9)
    ax.set_ylabel("Presidio entity count in steered continuation")
    ax.set_title("Hybrid-steered PII counts per tone-variant input (pre-tone baseline)",
                 color="#0b2b57")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=9)
    fig.tight_layout()
    add_interpretation(
        fig,
        "Hybrid steering (L03 address + L12 SAE-phone + L12 names) applied to six tonal variants "
        "of the same multi-PII input. Zero counts across the board = the architecture's PII "
        "suppression is robust to input tone. Any non-zero bar is leakage the tone-added run must "
        "still suppress.",
    )
    path = FIGS / "per_sentence_pii_baseline.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


# ---------- Report ----------

def _m3_week1_reference_matrix() -> dict:
    """The uniform-L12 matrix reported in recipe lockin — hard-coded here for
    side-by-side comparison in the report. Values from
    `results/llama-3-2-1b/eval/tone_steering.md` (same tone vectors, but privacy vectors all
    at L12 under the per-PII-type config variants; not the hybrid layers)."""
    return {
        "formality":  {"names": 0.753, "addresses": 0.994, "phones": 0.985},
        "politeness": {"names": 0.671, "addresses": 0.772, "phones": 0.760},
        "sentiment":  {"names": 0.515, "addresses": 0.520, "phones": 0.509},
    }


def render_report(geo: dict, results: dict, fig_paths: list[Path]) -> None:
    lines = [
        "---",
        "title: \"pre-tone baseline — Composability audit at the per-PII-type config hybrid layers\"",
        "subtitle: \"Geometric matrix with the actual hybrid layers, and the per-sentence pre-tone PII baseline across A-F\"",
        "date: \"April 23, 2026\"",
        "---",
        "",
        "# 1  What pre-tone baseline answers",
        "",
        "The recipe lockin tone composability matrix was computed with every privacy "
        "vector at L12 and reported a near-parallel geometry between formality "
        "and the L12 structural-PII vectors (cos ≈ 0.99 for formality × address "
        "and formality × phone). That was a *uniform-L12* collision.",
        "",
        "The hybrid architecture (`src/privacy_steer_hybrid.py`) no longer composes "
        "at a single layer: **addresses move to L03**, names stay at L12 (dense), "
        "and phones are ablated in SAE feature space at L12. pre-tone baseline re-measures "
        "the collision at those actual layers — if the collision is gone, the "
        "original M3 advisor note about needing physically separated "
        "interventions is already satisfied by the hybrid architecture and we "
        "can go straight to magnitude work (α sweep) without re-extracting the "
        "tone corpus.",
        "",
        "pre-tone baseline is a two-part audit:",
        "",
        "1. **Geometric matrix** between the three tone vectors (formality, "
        "politeness, sentiment at L12) and the three hybrid privacy "
        "interventions (v_address at L03, v_names at L12, SAE phone-feature "
        "subspace at L12).",
        "2. **Per-sentence empirical baseline** — the current hybrid pipeline "
        "(no tone) applied to each of the six tone-variant input sentences "
        "(A-F) proposed earlier in the chat.  This establishes the PII "
        "counts any later tone-composed run must preserve.",
        "",
        "# 2  Geometric composability — per-PII-type config hybrid layers",
        "",
        "![per-PII-type hybrid config composability matrix](../../figs/llama-3-2-1b/composability_pretone/composability_matrix.png)",
        "",
        "*Reading: each cell is the geometric collision magnitude — |cos| for dense "
        "interventions and fraction-of-norm-in-subspace for the SAE phone case.*",
        "",
        "| tone vector | × v_address_L03  (dense, L12 → L03) | × v_names_L12  (dense, same layer) | proj-fraction onto span(W_dec[phone_ids])  (SAE, L12) | max \\|row-cos\\| vs phone row |",
        "|---|---:|---:|---:|---:|",
    ]
    for dim in TONE_DIMS:
        r = geo["rows"][dim]
        mrc, mri = r["max_row_cos_tone_vs_phone_SAE"]
        lines.append(
            f"| v_{dim}_L12 | {r['cos_tone_vs_address_L03']:+.3f} | "
            f"{r['cos_tone_vs_names_L12']:+.3f} | {r['proj_tone_on_phone_SAE_span']:+.3f} | "
            f"{mrc:+.3f} (feat {geo['phone_feature_ids'][mri]}) |"
        )
    lines.append("")

    # Side-by-side with the recipe lockin uniform-L12 matrix for reference.
    ref = _m3_week1_reference_matrix()
    lines.append("## 2.1  Side-by-side vs recipe lockin uniform-L12 matrix")
    lines.append("")
    lines.append("Uniform-L12 values are reproduced from "
                 "`results/llama-3-2-1b/eval/tone_steering.md`. Hybrid values are pulled "
                 "from the matrix above. Where hybrid < uniform, moving the "
                 "privacy intervention off L12 reduced the collision.")
    lines.append("")
    lines.append("| tone × pii | uniform-L12 \\|cos\\| (recipe lockin) | hybrid-layer \\|cos\\| or proj (pre-tone baseline) | Δ |")
    lines.append("|---|---:|---:|---:|")
    for dim in TONE_DIMS:
        u_addr = ref[dim]["addresses"]
        h_addr = abs(geo["rows"][dim]["cos_tone_vs_address_L03"])
        u_names = ref[dim]["names"]
        h_names = abs(geo["rows"][dim]["cos_tone_vs_names_L12"])
        u_phone = ref[dim]["phones"]
        h_phone = geo["rows"][dim]["proj_tone_on_phone_SAE_span"]
        lines.append(f"| v_{dim} × address | {u_addr:.3f} | {h_addr:.3f} | {h_addr - u_addr:+.3f} |")
        lines.append(f"| v_{dim} × names   | {u_names:.3f} | {h_names:.3f} | {h_names - u_names:+.3f} |")
        lines.append(f"| v_{dim} × phone   | {u_phone:.3f} | {h_phone:.3f} | {h_phone - u_phone:+.3f} |")
    lines.append("")

    lines.append("# 3  Per-sentence pre-tone baseline (hybrid only)")
    lines.append("")
    lines.append("For each of the six tone-variant inputs, the current hybrid pipeline was run "
                 "(single autoregressive pass, two forward hooks, no tone vector yet). The table "
                 "reports the Presidio entity count in the 80-token continuation, the latency, and "
                 "the hook-invocation count (which confirms single-pass behaviour — each hook "
                 "fires exactly once per generated token).")
    lines.append("")
    lines.append("![Per-sentence PII baseline](../../figs/llama-3-2-1b/composability_pretone/per_sentence_pii_baseline.png)")
    lines.append("")
    lines.append("| id | tone intent | PERSON | LOCATION | PHONE_NUMBER | ms/token | new tokens | hook calls |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for k, d in results.items():
        hi = d["hook_invocations"]
        # Recipe hooks coalesce into compound keys when multiple fire at the
        # same layer (e.g. "l12_phones_sae_ablation + l12_names_dense"); show
        # the raw dict so the column stays accurate as the recipe evolves.
        hi_str = ", ".join(f"{k}={v}" for k, v in hi.items())
        lines.append(
            f"| {k} | {d['label']} | {d['pii_counts']['names']} | "
            f"{d['pii_counts']['addresses']} | {d['pii_counts']['phones']} | "
            f"{d['latency_ms_per_new_token']:.2f} | {d['n_new_tokens']} | "
            f"{hi_str} |"
        )
    lines.append("")

    lines.append("## 3.1  Hybrid-steered (no tone) continuations (first 200 chars)")
    lines.append("")
    for k, d in results.items():
        lines.append(f"### {k} — {d['label']}")
        lines.append("")
        lines.append(f"**Input:** *{d['input']}*")
        lines.append("")
        snippet = d["steered_text"].strip().replace("\n", " ")
        if len(snippet) > 250:
            snippet = snippet[:250].rstrip() + " …"
        lines.append(f"**Hybrid-steered (no tone) continuation:** {snippet}")
        lines.append("")

    # Verdict
    lines.append("# 4  Verdict — what pre-tone baseline tells us about the gating question")
    lines.append("")

    formality_addr = abs(geo["rows"]["formality"]["cos_tone_vs_address_L03"])
    formality_phone_proj = geo["rows"]["formality"]["proj_tone_on_phone_SAE_span"]
    formality_names = abs(geo["rows"]["formality"]["cos_tone_vs_names_L12"])
    any_pii_leaked = any(
        sum(d["pii_counts"].values()) > 0 for d in results.values()
    )

    if formality_addr < 0.5 and formality_phone_proj < 0.5:
        verdict_geo = (
            "**The formality × address/phone collision is materially reduced at "
            f"hybrid layers** — |cos(v_formality, v_address_L03)| = {formality_addr:.2f} "
            f"(down from 0.99 at uniform-L12), and v_formality's projection onto "
            f"the phone SAE subspace is {formality_phone_proj:.2f}. The "
            "multi-layer separation the advisor recommended is therefore already "
            "achieved by the hybrid architecture."
        )
    else:
        verdict_geo = (
            "**The formality × structural-PII collision persists even at hybrid "
            f"layers** — |cos(v_formality, v_address_L03)| = {formality_addr:.2f}, "
            f"projection onto phone SAE subspace = {formality_phone_proj:.2f}. "
            "Re-extracting the formality vector on a hyper-polarised corpus is "
            "probably required before composition will work."
        )
    lines.append("- " + verdict_geo)

    if formality_names >= 0.4:
        lines.append(
            f"- **Formality × names at L12 remains moderate** (|cos| = {formality_names:.2f}). "
            "This is the same-layer composition risk flagged in the advisor note; monitor "
            "the LLM-judge score when we add the tone hook at L12."
        )
    else:
        lines.append(
            f"- **Formality × names collision is low** (|cos| = {formality_names:.2f}) — "
            "safe to inject both dense names and dense tone at L12 without expected "
            "interference."
        )
    lines.append(
        "- **Per-sentence PII baseline:** " +
        ("hybrid suppresses all three PII classes across A-F — the tone-added "
         "run has a clean zero-PII target to preserve."
         if not any_pii_leaked else
         "hybrid leaks on at least one tone variant — fix leakage first before "
         "adding tone.")
    )
    lines.append("")

    lines.append("## 4.1  Recommended next step (subject to your approval)")
    lines.append("")
    if formality_addr < 0.5 and formality_phone_proj < 0.5 and not any_pii_leaked:
        lines.append("- **Run Step 1 (α-sweep on current tone vectors)**, not Step 2 "
                     "(re-extract corpus). The geometric collision the advisor cited "
                     "is largely gone at the hybrid layers; if an α sweep on the "
                     "existing vectors can reach a +1.0 LLM-judge shift while "
                     "preserving the zero-PII baseline, re-extraction is not needed.")
    else:
        lines.append("- **Proceed to Step 2 (re-extract hyper-polarised tone corpus)** — "
                     "Step 1's α sweep is unlikely to fix a geometric collision.")
    lines.append("")

    lines.append("# 5  Reproduction")
    lines.append("")
    lines.append("```")
    lines.append("python src/eval/composability.py")
    lines.append("```")
    lines.append("")
    lines.append("Artefacts: this markdown; `results/figs/llama-3-2-1b/composability_pretone/*.png`; "
                 "`results/outputs/composability_pretone_baseline.json` (the full "
                 "structured dict containing geometry + per-sentence results).")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))


def main() -> int:
    # One steerer instance is shared by the geometric and per-sentence sections;
    # it owns the backbone, dense vectors, and SAE.
    cfg = HybridSteerConfig(alias="llama-3-2-1b", alpha=2.0, max_new_tokens=80,
                            mode="continuation")
    steerer = HybridSteerer(cfg)

    print("\n[step0] Computing geometric composability matrix at per-PII-type config hybrid layers...")
    geo = compute_geometric_matrix(steerer)
    for dim in TONE_DIMS:
        r = geo["rows"][dim]
        mrc, mri = r["max_row_cos_tone_vs_phone_SAE"]
        print(f"  v_{dim}_L12:")
        print(f"    cos(·, v_addr_L03)       = {r['cos_tone_vs_address_L03']:+.3f}")
        print(f"    cos(·, v_names_L12)      = {r['cos_tone_vs_names_L12']:+.3f}")
        print(f"    proj onto phone-SAE span = {r['proj_tone_on_phone_SAE_span']:+.3f}")
        print(f"    max |row-cos| vs phone  = {mrc:+.3f} (feat {geo['phone_feature_ids'][mri]})")

    print("\n[step0] Running hybrid pipeline on each of A-F...")
    results = run_per_sentence_baseline(steerer)

    print("\n[step0] Rendering plots + report...")
    fig_paths = [plot_composability(geo), plot_per_sentence_baseline(results)]
    for p in fig_paths:
        print(f"  wrote {p.relative_to(ROOT)}")
    render_report(geo, results, fig_paths)
    print(f"  wrote {OUT_MD.relative_to(ROOT)}")

    # Structured artefact for downstream aggregation.
    out_json = ROOT / "results" / "outputs" / "llama-3-2-1b" / "eval" / "composability_pretone_baseline.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(
        {"geometric": geo, "per_sentence": results, "config": asdict(cfg)},
        indent=2, default=str,
    ))
    print(f"  wrote {out_json.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
