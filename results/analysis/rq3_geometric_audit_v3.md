# RQ3 Step 2 — Geometric audit (v3 PII-filtered tone vectors)

Tests whether the PII filter on the tone corpus (RQ3 step 1) actually moves the geometric overlap between v_tone and v_priv. The audit's headline framing (`audit/data_audit.md` §3) was that the cos(v_formality, v_addresses) ≈ 0.994 collision was corpus-driven; B7.4 already showed the actual v1 cos was −0.031 (the 0.994 was a misread of `‖v_orth‖/‖v‖`). This step compares all three corpus generations on the same models to confirm the post-filter geometry.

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
