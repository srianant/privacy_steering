# RQ3 Step 2 — Geometric audit (v3 PII-filtered tone vectors)

> **CORRECTION (2026-07-03, verified by direct vector recompute — supersedes the struck line below).**
> The claim that "the 0.994 was a misread of `‖v_orth‖/‖v‖`" is **WRONG**. Loading the actual
> saved vectors and computing the cosine directly:
> - `cos(v_addr@L03_norm, v_formality@L12_norm [masked-mean])` = **+0.9925** (Pavlick) / **+0.9940** (pre-PII-filter) → the 0.994 headline is a **genuine masked-mean cosine**, not a norm-ratio artifact. The 0.994/0.787/0.195 spread across PII types (see `composability_pretone_baseline.md`) also rules out a norm-ratio misread (norm ratios would all be ≈1.0).
> - `cos(v_addr@L03_norm, v_formality@L12_norm [last-token, the default `vectors/tone/formality/`])` = **−0.0310** → the −0.031 below is simply the **last-token pooling** of the same pair, which omits the corpus-wide length/PROPN asymmetry (exactly as the paper's composability figure caption states).
> So masked-mean → 0.99–0.994, last-token → ≈0 is a **pooling difference**, and the 0.994 corpus-driven finding stands. The rows below (v1/v2/v3 at `L_tone=75%`) are last-token-pooled, hence all ≈0, and remain valid as last-token measurements only.

Tests whether the PII filter on the tone corpus (RQ3 step 1) actually moves the geometric overlap between v_tone and v_priv. The audit's headline framing (`audit/data_audit.md` §3) was that the cos(v_formality, v_addresses) ≈ 0.994 collision was corpus-driven; ~~B7.4 already showed the actual v1 cos was −0.031 (the 0.994 was a misread of `‖v_orth‖/‖v‖`)~~ *(struck — see correction above: −0.031 is the last-token variant, 0.994 is the masked-mean variant; both are correct measurements of different pooling)*. This step compares all three corpus generations on the same models to confirm the post-filter geometry.

## Per-model cosine comparison

Layers: `L_tone = 75% × n_layers` (project-locked tone deployment layer; matches `tone_alpha_sweep`); `L_addr` = per-profile deployed addresses layer (`config/profiles/{alias}.toml`). 3B uses presumptive L04 (cross-model addresses band ~15–19% depth) since the deployed profile is still in flight.

| model | L_tone | L_addr | v1 (Pavlick) | v2 (gyafc raw) | v3 (gyafc PII-filtered) |
|---|---:|---:|---:|---:|---:|
| `llama-3-2-1b` | 12 | 3 | -0.0310 | -0.1588 | -0.1442 |
| `llama-3-1-8b` | 24 | 5 | +0.0566 | -0.0414 | -0.0328 |
| `qwen-3-8b` | 27 | 6 | +0.0361 | -0.1428 | -0.1374 |
| `llama-3-2-3b` | 21 | 4 | +0.0457 | -0.0262 | -0.0311 |

## Reading guide

Per the RQ3 plan §4 step 2 decision-relevance gate:
- `|cos| < 0.1` (essentially orthogonal) → joint composition is geometrically well-posed; proceed to step 2.5.
- `|cos| ∈ [0.1, 0.3]` (moderate) → joint test still meaningful; interpret the verdict with cross-talk caveat.
- `|cos| > 0.3` (strong) → corpus filter insufficient OR genuine concept overlap; re-run filter or report alignment as finding.

## Verdict

**MODERATE** — max |v3 cos| = 0.1442. Joint test meaningful but interpret cleanness verdict with cross-talk caveat in step 5.
