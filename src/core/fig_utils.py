"""Shared figure utilities — on-figure reading-guide captions.

Every PNG under `results/figs/` should carry a one-liner interpretation at the
bottom. Two entry points:

- `add_interpretation(fig, text)` — matplotlib helper for new plots. Call
  AFTER `tight_layout()` but BEFORE `savefig()`; it reserves a bottom band,
  writes the caption, and returns the Figure.
- `stamp_png(path, text)` — PIL helper for existing PNGs that were produced
  before this util existed. Loads the PNG, extends the canvas with a white
  band, draws the caption text, saves in place.

The canonical caption text per figure filename lives in `CAPTIONS` below and is
the single source of truth shared by [results/figs/FIGURE_INTERPRETATIONS.md].
"""

from __future__ import annotations

import textwrap
from pathlib import Path

CAPTION_COLOR = "#555"
CAPTION_FONT_SIZE_PT = 9  # matplotlib
CAPTION_FONT_SIZE_PX = 14  # PIL fallback

# Keyed by figure filename (basename only; sub-directory inferred from the
# canonical output path in the source scripts). Keep these in sync with
# `results/figs/FIGURE_INTERPRETATIONS.md`.
CAPTIONS: dict[str, str] = {
    # vector_quality_check/ — full mode (was: diagnostics/)
    "summary_L12.png": (
        "Five headline diagnostic metrics at L12 across the three corpus variants. "
        "Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better "
        "for Uniformity; near-zero is better for SSL-Mem."
    ),
    "m2_cos_pairwise.png": (
        "Cosine similarity: 1.0 = identical direction, 0 = orthogonal, −1 = opposite. "
        "Each cell is cos(v_a[layer], v_b[layer]) for the labelled corpus pair."
    ),
    "m5_spearman.png": (
        "Spearman ρ between BM25 (lexical) and cosine (representation) similarity over "
        "sentence pairs at L12. High ρ = representation driven by surface tokens, not "
        "semantic content."
    ),
    "m1_alignment_per_layer.png": (
        "Mean squared L2 distance between L2-normalised (sensitive, anonymous) "
        "activation pairs at each layer. Lower = the two sides of a pair sit closer on "
        "the unit sphere (Wang & Isola 2020)."
    ),
    "m1_uniformity_per_layer.png": (
        "log E[exp(−t·‖f(x)−f(y)‖²)] per layer. More-negative = activations spread more "
        "uniformly on the sphere (Wang & Isola 2020)."
    ),
    "m3_mmd_per_layer.png": (
        "MMD² (RBF kernel) between our sensitive-side activations and an AI4Privacy gold "
        "sample per layer. Lower = closer to real-world PII-bearing text."
    ),
    "m4_sslmem_per_layer.png": (
        "Alignment(train 80%) − Alignment(holdout 20%) per layer. Positive = vector fits "
        "training pairs tighter than holdout — memorisation signal."
    ),
    # names_rework/
    "cos_pronoun_vs_multipronoun.png": (
        "Cosine similarity: 1.0 = identical direction, 0 = orthogonal, −1 = opposite. "
        "High values per layer mean the pronoun-scheme rework did not rotate the steering "
        "direction."
    ),
    # layer_sweep/
    "drop_rate_by_layer.png": (
        "OOD target-entity suppression rate as a function of the decoder layer at which "
        "the steering hook is applied. Peaks indicate where the target concept is most "
        "controllable. L00/L01 peaks are often pathological (generation collapse)."
    ),
    # layer_sweep/ — consolidated entry point (pipelines.layer_sweep)
    # Canonical Phase 2.1 multi-LLM (addresses + names): drop_by_layer__{alias}.png
    # Phase 1.1 phones-only / names-only / addresses-only: drop_by_layer__{alias}__{pii}.png
    "drop_by_layer__llama-3-2-1b.png": (
        "Phase 2.1 multi-LLM layer sweep on Llama-3.2-1B (reference). Two subplots: "
        "addresses (left) and names (right). Shaded green = committed depth band "
        "per criteria commit §B (addresses 0–25%, names 60–85%). Navy line = multi-seed mean; "
        "band = ±1 std-dev across 3 seeds × n=100/seed prompts."
    ),
    "drop_by_layer__llama-3-1-8b.png": (
        "Phase 2.1 multi-LLM layer sweep on Llama-3.1-8B. Same axes as the 1B reference; "
        "8B has 32 transformer blocks, so the committed bands map to L0–L8 "
        "(addresses) and L19–L27 (names). Cleanness criterion ≥0.5 marked dotted."
    ),
    "drop_by_layer__qwen-3-8b.png": (
        "Phase 2.1 multi-LLM layer sweep on Qwen3-8B (36 transformer blocks). Committed "
        "bands map to L0–L9 (addresses) and L22–L31 (names). Cleanness criterion ≥0.5 dotted. "
        "Substituted from Qwen-2.5-7B on 2026-04-29 (committed_criteria.md §F) so SAE-feature "
        "ablation extends to a non-Llama model via adamkarvonen/qwen3-8b-saes."
    ),
    "drop_by_layer__qwen-2-5-7b.png": (
        "[SUPERSEDED] Phase 2.1 sweep on Qwen-2.5-7B (28 transformer blocks). The Qwen vendor-"
        "axis test moved to Qwen3-8B on 2026-04-29 (committed_criteria.md §F). Kept as historical."
    ),
    "drop_by_layer__llama-3-2-1b__phones.png": (
        "Phase 1.1 phones-only re-sweep on Llama-3.2-1B with multi-seed protocol "
        "(n=100/seed × 3 seeds). Shaded green = committed 0–25% depth band (L0–L4 per "
        "committed_criteria.md §A). Navy line = multi-seed mean; band = ±1 std-dev. "
        "Outcome (A1/A2/A3) reflected in title."
    ),
    "drop_by_layer__llama-3-2-1b__names.png": (
        "Names-only regression sweep on Llama-3.2-1B (max_new=80) — focused run after "
        "the methodology fix that doubled continuation length. Shaded green = committed "
        "60–85% depth band (§B). Same axes as the canonical Phase 2.1 right panel."
    ),
    # tone_alpha_sweep/ — Phase 1.2 of main_track_plan.md
    "judge_shift_vs_alpha.png": (
        "Tone α-sweep at L12. Per-dim subplots show LLM-judge shift (steered − vanilla) "
        "vs α ∈ {1..5} for high (navy) and low (red) polarity. Green dashed lines = "
        "judge-shift cleanness threshold ±1.0. Red ✗ markers = cells failing the "
        "repetition-rate guard (>0.15) or PII guard (>0)."
    ),
    # vector_quality_check/ — m3-recipe mode (was: m3_primary/)
    "summary_vs_m2.png": (
        "Five headline diagnostic metrics at each PII type's own M3 steering layer (navy) "
        "vs M2 uniform-L12 (grey). Interpretation matches the L12 summary figure."
    ),
    "ood_drop_m2_vs_m3.png": (
        "Mean per-prompt fraction of target-type PII entities suppressed vs vanilla. "
        "1.0 = all eliminated, negative = steering increased leakage. Height delta "
        "between M2 (grey) and M3 (navy) = effect of M3 layer choice."
    ),
    # names_rework — OOD drop rate (generic, reused in other dirs)
    "ood_drop_rate.png": (
        "Mean per-prompt fraction of target-type PII entities suppressed in the steered "
        "continuation vs vanilla. 1.0 = all eliminated, 0 = no effect, negative = "
        "increased leakage."
    ),
    # sae/
    "sae_top_feature_deltas.png": (
        "Top-5 SAE feature deltas δ = mean(sensitive) − mean(anonymous) per (pii_type × "
        "layer). Larger δ = feature fires more on PII-bearing text than on its "
        "anonymised counterpart."
    ),
    "sae_feature_overlap.png": (
        "Presence heatmap of top-10 SAE features across six (pii_type × layer) cells. "
        "Columns marked in only one row = PII-type-specific features; columns marked in "
        "≥2 rows = features shared across cells."
    ),
    "sae_monosemanticity_counts.png": (
        "Count of top-10 SAE features classified {monosemantic / polysemantic / noise} "
        "per cell based on max-activating-context coherence. Higher 'mono' = stronger "
        "RQ4 interpretability claim."
    ),
    "sae_umap_L00.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L00 — "
        "the shallowest SAE layer (blocks.0.hook_resid_post). The projection is "
        "corpus-independent (the SAE is a fixed pretrained artifact). Coloured overlay "
        "is from v1_rich pronoun activations (probe_*_pronoun_L00.pt; names=blue●, "
        "addresses=green■, phones=red▲)."
    ),
    "embed_tokens_umap_L12.png": (
        "UMAP (cosine, n_neighbors=30) of Llama-3.2-1B's 128,256 token-embedding rows — "
        "the pre-transformer input space. The projection is corpus-independent (fixed "
        "pretrained embedding matrix). Coloured overlay is from v1_rich pronoun probes "
        "at L12: tokens in the max-activating 5-token contexts of the top-20 SAE "
        "features per PII type (names=blue●, addresses=green■, phones=red▲, gold★="
        "shared across PII types). Pre-SAE clustering is weak, confirming that per-PII "
        "geometry is learned through the stack, not an embedding-level artifact."
    ),
    "sae_umap_L03.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L03 — "
        "the Hook #1 layer where the addresses dense-CAA vector is injected. The "
        "projection is corpus-independent (fixed pretrained SAE). Coloured overlay "
        "is from v1_rich pronoun activations (probe_*_pronoun_L03.pt; names=blue●, "
        "addresses=green■, phones=red▲)."
    ),
    "sae_umap_L08.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L08. "
        "The projection is corpus-independent (fixed pretrained SAE); coloured overlay "
        "is from v1_rich pronoun activations (probe_*_pronoun_L08.pt; names=blue●, "
        "addresses=green■, phones=red▲). Co-clustering by colour = PII-type-specific "
        "feature neighbourhood."
    ),
    "sae_umap_L12.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L12. "
        "The projection is corpus-independent (fixed pretrained SAE); coloured overlay "
        "is from v1_rich pronoun activations (probe_*_pronoun_L12.pt; names=blue●, "
        "addresses=green■, phones=red▲). Co-clustering by colour = PII-type-specific "
        "feature neighbourhood."
    ),
    "hybrid_umap_L03.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L03 — "
        "the M3 hybrid recipe's Hook #1 (dense-CAA). Projection is corpus-independent. "
        "Coloured overlay is the top-20 addresses features recomputed on the M3 primary "
        "corpus for addresses (v0_minimal / pronoun) — i.e., same activations that feed "
        "the deployed steering vector, not the v1_rich baseline used in sae_umap_L03.png."
    ),
    "hybrid_umap_L12.png": (
        "UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L12 — "
        "the M3 hybrid recipe's Hook #2 (dense + SAE). Projection is corpus-independent. "
        "Coloured overlay: top-20 names features from v1_multipronoun / multi_pronoun "
        "(blue●) and top-20 phones features from v0_minimal / pronoun (red▲) — each PII "
        "type projected from its own M3 primary corpus, matching the deployed steering "
        "path. Compare against sae_umap_L12.png (same layer, uniform v1_rich overlay)."
    ),
    # register_control/
    "drop_rate_by_layer_register_compare.png": (
        "Phase 0.5 register-control test for addresses. Navy = v_addr extracted from "
        "v0_minimal (formal-register prompt, deployed). Red = v_addr extracted from v1_rich "
        "(casual-register prompt, control). Same OOD prompt set. Coincident peaks ⇒ "
        "register-robust; divergent peaks ⇒ L03 finding is partly register artifact."
    ),
    # audit/
    "tone_pii_density.png": (
        "A1 — Presidio entity hit rate per (tone_dim × polarity) cell, by entity type. "
        "Cells should be near zero. Asymmetric high/low rates within a dim = privacy-adjacent "
        "signal in the tone corpus → cos(v_priv, v_tone) is partly trivial overlap."
    ),
    "length_distributions.png": (
        "A2 — char-length histograms. Top row: tone corpora high (blue) vs low (red) per dim. "
        "Bottom row: privacy corpora sensitive (blue) vs anonymous (red). Length asymmetries "
        "flowing the same way on both sides imply a length-axis confound in the cosine."
    ),
    "vocab_jaccard.png": (
        "A2 — Jaccard overlap between (priv corpus / side) vocabulary and (tone dim / polarity) "
        "vocabulary. High values = shared vocabulary that contributes trivially to the cosine."
    ),
    # orthogonalization/
    "ood_drop_pre_post.png": (
        "Mode A — per-cell isolated orthogonalisation. Each pair of bars shows on-target "
        "PII drop with the original priv vector (grey) and with priv ⊥ v_tone (navy), one "
        "tone direction at a time. Outcome 1 = navy ≈ grey; Outcome 2 = navy collapses to 0."
    ),
    "tone_shift_retention.png": (
        "Mode A — LLM-judge shift (steered − vanilla, 1–5 Likert). Magenta = tone-only "
        "ceiling (no priv hooks); grey = hybrid_orig + tone (priv hooks absorb tone); navy = "
        "hybrid_orth + tone. Navy approaching magenta = orthogonalisation restored tone signal."
    ),
    "joint_mode_summary.png": (
        "Mode B — both dense priv vectors projected onto null span{v_formality, v_politeness, "
        "v_sentiment} via QR. Left: PII drop per type before/after. Right: tone shift per dim "
        "(magenta=tone-only, grey=hybrid_orig+tone, navy=joint-orth+tone)."
    ),
    # tone/
    "tone_shift.png": (
        "Mean shift in LLM-judge score (1–5 Likert, steered − vanilla) per (tone_dim, "
        "direction). 'High' should be positive, 'low' negative. Magnitude ≥ 0.5 ≈ "
        "perceptibly different register."
    ),
    "composability_matrix.png": (
        "Cosine between each tone vector and each privacy vector at L12. Near-0 = "
        "orthogonal (safe to compose), near-1 = near-parallel (compositional "
        "interference)."
    ),
    # root figs/
    "pii_length_hist.png": (
        "Sentence-length histogram per PII type / split — distributional sanity check "
        "for the generated corpus."
    ),
    "presidio_leaks.png": (
        "Count of Presidio-detected PII entities per corpus cell — sanity check that "
        "synthetic data uses reserved placeholders (555-range phones, fictional names)."
    ),
    "vectors_pca.png": (
        "PCA projection of the sensitive-side activation centroids to 2D. Nearby points "
        "in 2D = similar representations in the full 2048-d residual space."
    ),
    "vectors_tsne.png": (
        "t-SNE projection of the sensitive-side activation centroids to 2D — non-linear; "
        "preserves local neighbourhoods rather than global variance."
    ),
}


# ---------- matplotlib helper (for new figures) ----------

def add_interpretation(fig, text: str, fontsize: int = CAPTION_FONT_SIZE_PT) -> None:
    """Attach a bottom-of-figure italic caption. Reserves canvas space via
    `subplots_adjust` so the caption doesn't collide with tick labels or
    xlabels. Call AFTER `fig.tight_layout()` and BEFORE `fig.savefig()`."""
    if not text:
        return
    # Wrap to ~110 chars per line; matplotlib will honour newlines.
    wrapped = "\n".join(textwrap.wrap(text, width=110, break_long_words=False))
    n_lines = wrapped.count("\n") + 1
    # Scale reserved bottom margin by figure height so the gap below axes is
    # consistent across short (4") and tall (8") figures. 45 px is enough
    # clearance for x-tick labels; caption takes ~17 px per line at 9 pt.
    h_in = fig.get_size_inches()[1] or 4.0
    px_to_fig = 1.0 / (fig.dpi * h_in)
    gap_px = 45
    line_px = fontsize * 1.9
    bottom_margin = (gap_px + line_px * n_lines) * px_to_fig
    bottom_margin = max(bottom_margin, 0.22)
    try:
        fig.subplots_adjust(bottom=bottom_margin)
    except Exception:
        pass
    fig.text(
        0.5, 0.02, wrapped,
        ha="center", va="bottom",
        fontsize=fontsize, style="italic", color=CAPTION_COLOR,
    )


def caption_for(fig_name: str) -> str:
    """Return the canonical caption for `fig_name` (basename). Falls back to a
    polite placeholder if unknown — callers can still pass custom text."""
    return CAPTIONS.get(fig_name, "")


# ---------- PIL helper (for stamping existing PNGs in place) ----------

def stamp_png(path: str | Path, text: str, overwrite: bool = True,
              font_size: int = CAPTION_FONT_SIZE_PX) -> Path:
    """Extend an existing PNG's canvas with a white caption band at the bottom
    and draw `text` in italic grey. Returns the saved path.

    Uses PIL only — no matplotlib dependency. If a TrueType font can't be
    located (rare on Linux/CI), falls back to `ImageFont.load_default()`."""
    from PIL import Image, ImageDraw, ImageFont

    path = Path(path)
    img = Image.open(path).convert("RGB")
    W, H = img.size

    # Try to load an italic sans font from common macOS/Linux locations.
    font = None
    for candidate in (
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
        "/Library/Fonts/Arial Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    ):
        try:
            font = ImageFont.truetype(candidate, font_size)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()

    # Word-wrap. The goal is ~8px per char in italic at our font size, so use
    # image width to decide a char-count target.
    wrap_width = max(40, int(W / (font_size * 0.55)))
    wrapped_lines = textwrap.wrap(text, width=wrap_width, break_long_words=False)
    if not wrapped_lines:
        return path

    line_height = font_size + 4
    band_pad = 12
    band_height = band_pad * 2 + line_height * len(wrapped_lines)

    out = Image.new("RGB", (W, H + band_height), "white")
    out.paste(img, (0, 0))
    draw = ImageDraw.Draw(out)
    y = H + band_pad
    for line in wrapped_lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = max(0, (W - tw) // 2)
        draw.text((x, y), line, fill=CAPTION_COLOR, font=font)
        y += line_height

    dst = path if overwrite else path.with_suffix(".captioned.png")
    out.save(dst)
    return dst


def stamp_all_known(figs_root: str | Path = "results/figs") -> list[Path]:
    """Find every figure under `figs_root` whose basename is in `CAPTIONS` and
    stamp it with the canonical caption. Returns list of updated paths."""
    figs_root = Path(figs_root)
    updated: list[Path] = []
    for png in figs_root.rglob("*.png"):
        cap = CAPTIONS.get(png.name)
        if not cap:
            continue
        stamp_png(png, cap)
        updated.append(png)
    return updated


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--figs-root", default="results/figs")
    args = ap.parse_args()
    updated = stamp_all_known(args.figs_root)
    for p in updated:
        print(f"stamped {p}")
    print(f"\nTotal: {len(updated)} PNGs stamped with on-figure captions.")
