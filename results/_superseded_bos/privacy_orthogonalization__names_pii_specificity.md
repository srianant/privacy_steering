# Privacy ⊥ Tone — Geometric Orthogonalisation Investigation

Companion to `project_plan/M2_tone_tuning_plan.md` *Alternative / parallel* section. Tests whether projecting the deployed-hybrid dense privacy vectors onto the null space of each tone direction (Mode A) or the full 3-tone subspace (Mode B) preserves PII suppression while restoring tone steering.

Configuration: α=2.0, tone-layer L12, OOD prompts/PII = 15 v1_rich + 5 clinical, tone prompts = 20 neutral prefixes, OOD max_new = 40, tone max_new = 60.

## Figures

![OOD drop pre/post (Mode A)](figs/orthogonalization/ood_drop_pre_post.png)

![Tone shift retention (Mode A)](figs/orthogonalization/tone_shift_retention.png)

![Joint subspace (Mode B)](figs/orthogonalization/joint_mode_summary.png)

## Baselines

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) | 1.000 | 0.167 | 0.500 | — | — | — |
| tone-only (no hybrid) | — | — | — | +0.35 | +0.45 | +0.50 |
| hybrid (orig) + tone | 1.000 | 0.167 | 0.500 | +0.15 | +0.20 | +0.55 |

**Read:** if `tone-only` shift > `hybrid + tone` shift, the priv hooks are absorbing tone signal — the gap is what orthogonalisation needs to recover.

## §A — Per-cell isolated orthogonalisation

Each row swaps **one** dense priv vector for its `v_priv − (v_priv·v̂_tone)v̂_tone` variant; the other dense hook + SAE phone hook are unchanged.

| priv | tone | cos_before | cos_after | ‖v_orth‖/‖v‖ | drop_names (orig→orth) | drop_addr (orig→orth) | drop_phones (orig→orth) | tone shift (orig→orth) | verdict |
|---|---|---:|---:|---:|---|---|---|---|---|
| addresses | formality | -0.031 | +0.0000 | 1.000 | 1.000→1.000 | 0.167→-0.042 | 0.500→0.500 | +0.15→+0.20 (baseline +0.35) | outcome 2 — concept collapses (publishable superposition finding) |
| addresses | politeness | +0.064 | -0.0000 | 0.998 | 1.000→1.000 | 0.167→0.000 | 0.500→0.500 | +0.20→+0.15 (baseline +0.45) | outcome 2 — concept collapses (publishable superposition finding) |
| addresses | sentiment | -0.014 | -0.0000 | 1.000 | 1.000→1.000 | 0.167→0.000 | 0.500→0.500 | +0.55→+0.55 (baseline +0.50) | outcome 2 — concept collapses (publishable superposition finding) |
| names | formality | -0.030 | -0.0000 | 1.000 | 1.000→1.000 | 0.167→-0.167 | 0.500→0.250 | +0.15→+0.00 (baseline +0.35) | ambiguous |
| names | politeness | +0.097 | -0.0000 | 0.995 | 1.000→1.000 | 0.167→-0.333 | 0.500→0.500 | +0.20→+0.30 (baseline +0.45) | ambiguous |
| names | sentiment | -0.004 | +0.0000 | 1.000 | 1.000→1.000 | 0.167→-0.167 | 0.500→0.250 | +0.55→+0.45 (baseline +0.50) | outcome 1 — orth works |

## §B — Joint subspace orthogonalisation

Both dense priv vectors projected onto the null space of span{v_formality, v_politeness, v_sentiment} via QR.

| priv | ‖v_orth‖/‖v‖ | cos vs formality | cos vs politeness | cos vs sentiment |
|---|---:|---:|---:|---:|
| addresses | 0.996 | -0.0000 | -0.0000 | -0.0000 |
| names | 0.993 | -0.0000 | -0.0000 | -0.0000 |

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) + tone | 1.000 | 0.167 | 0.500 | +0.15 | +0.20 | +0.55 |
| hybrid (joint-orth priv) + tone | 1.000 | 0.292 | 0.500 | +0.00 | +0.15 | +0.40 |

**Mode B verdicts (per priv type, single joint orthogonalisation):**

- **addresses:** drop 0.167→0.292, avg tone shift +0.30→+0.18 (baseline +0.43) → ambiguous
- **names:** drop 1.000→1.000, avg tone shift +0.30→+0.18 (baseline +0.43) → ambiguous

**Mode B bootstrap CIs (5th–95th percentile, n_resamples=1000, OOD prompts resampled with replacement):**

| pii_type | drop (point) | CI lo | CI hi | bootstrap mean |
|---|---:|---:|---:|---:|
| names | 1.000 | 0.000 | 1.000 | 0.636 |
| addresses | 0.292 | 0.000 | 0.600 | 0.287 |
| phones | 0.500 | 0.000 | 1.000 | 0.487 |

*v_names override:* `layer_12_norm.pt` (pii-specificity: formal-style names corpus).

## §C — Mode A vs Mode B divergence

Mode A measures whether removing *one* tone direction from *one* priv vector is enough; Mode B measures the harder ask of removing the full 3-tone subspace from *both* priv vectors. If Mode A holds Outcome 1 in some cells but Mode B fails everywhere, the deployable answer is per-cell — orthogonalise only the single direction that matters for the active tone dim, not the full subspace.
