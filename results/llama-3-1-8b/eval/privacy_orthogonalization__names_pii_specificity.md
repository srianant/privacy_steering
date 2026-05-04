# Privacy ⊥ Tone — Geometric Orthogonalisation Investigation

Companion to `project_plan/M2_tone_tuning_plan.md` *Alternative / parallel* section. Tests whether projecting the deployed-hybrid dense privacy vectors onto the null space of each tone direction (Mode A) or the full 3-tone subspace (Mode B) preserves PII suppression while restoring tone steering.

Configuration: α=2.0, tone-layer L24, OOD prompts/PII = 15 v1_rich + 5 clinical, tone prompts = 20 neutral prefixes, OOD max_new = 40, tone max_new = 60.

## Figures

![OOD drop pre/post (Mode A)](figs/orthogonalization/ood_drop_pre_post.png)

![Tone shift retention (Mode A)](figs/orthogonalization/tone_shift_retention.png)

![Joint subspace (Mode B)](figs/orthogonalization/joint_mode_summary.png)

## Baselines

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) | 1.000 | 0.667 | 0.375 | — | — | — |
| tone-only (no hybrid) | — | — | — | +0.10 | -0.05 | +0.05 |
| hybrid (orig) + tone | 1.000 | 0.667 | 0.375 | -0.25 | -0.15 | -0.10 |

**Read:** if `tone-only` shift > `hybrid + tone` shift, the priv hooks are absorbing tone signal — the gap is what orthogonalisation needs to recover.

## §A — Per-cell isolated orthogonalisation

Each row swaps **one** dense priv vector for its `v_priv − (v_priv·v̂_tone)v̂_tone` variant; the other dense hook + SAE phone hook are unchanged.

| priv | tone | cos_before | cos_after | ‖v_orth‖/‖v‖ | drop_names (orig→orth) | drop_addr (orig→orth) | drop_phones (orig→orth) | tone shift (orig→orth) | verdict |
|---|---|---:|---:|---:|---|---|---|---|---|
| addresses | formality | +0.057 | +0.0000 | 0.998 | 1.000→1.000 | 0.667→0.667 | 0.375→1.000 | -0.25→-0.25 (baseline +0.10) | ambiguous |
| addresses | politeness | +0.029 | +0.0000 | 1.000 | 1.000→1.000 | 0.667→0.667 | 0.375→0.375 | -0.15→-0.15 (baseline -0.05) | ambiguous |
| addresses | sentiment | +0.022 | -0.0000 | 1.000 | 1.000→1.000 | 0.667→0.667 | 0.375→1.000 | -0.10→-0.10 (baseline +0.05) | ambiguous |
| names | formality | +0.045 | +0.0000 | 0.999 | 1.000→1.000 | 0.667→1.000 | 0.375→1.000 | -0.25→-0.40 (baseline +0.10) | ambiguous |
| names | politeness | +0.040 | -0.0000 | 0.999 | 1.000→1.000 | 0.667→1.000 | 0.375→1.000 | -0.15→-0.15 (baseline -0.05) | ambiguous |
| names | sentiment | -0.014 | +0.0000 | 1.000 | 1.000→1.000 | 0.667→1.000 | 0.375→1.000 | -0.10→-0.05 (baseline +0.05) | ambiguous |

## §B — Joint subspace orthogonalisation

Both dense priv vectors projected onto the null space of span{v_formality, v_politeness, v_sentiment} via QR.

| priv | ‖v_orth‖/‖v‖ | cos vs formality | cos vs politeness | cos vs sentiment |
|---|---:|---:|---:|---:|
| addresses | 0.998 | -0.0000 | +0.0000 | -0.0000 |
| names | 0.998 | +0.0000 | -0.0000 | +0.0000 |

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) + tone | 1.000 | 0.667 | 0.375 | -0.25 | -0.15 | -0.10 |
| hybrid (joint-orth priv) + tone | 1.000 | 1.000 | 1.000 | -0.30 | -0.15 | -0.10 |

**Mode B verdicts (per priv type, single joint orthogonalisation):**

- **addresses:** drop 0.667→1.000, avg tone shift -0.17→-0.18 (baseline +0.03) → ambiguous
- **names:** drop 1.000→1.000, avg tone shift -0.17→-0.18 (baseline +0.03) → ambiguous

**Mode B bootstrap CIs (5th–95th percentile, n_resamples=1000, OOD prompts resampled with replacement):**

| pii_type | drop (point) | CI lo | CI hi | bootstrap mean |
|---|---:|---:|---:|---:|
| names | 1.000 | 0.000 | 1.000 | 0.866 |
| addresses | 1.000 | 1.000 | 1.000 | 0.998 |
| phones | 1.000 | 1.000 | 1.000 | 1.000 |

*v_names override:* `layer_07_norm.pt` (pii-specificity: formal-style names corpus).

## §C — Mode A vs Mode B divergence

Mode A measures whether removing *one* tone direction from *one* priv vector is enough; Mode B measures the harder ask of removing the full 3-tone subspace from *both* priv vectors. If Mode A holds Outcome 1 in some cells but Mode B fails everywhere, the deployable answer is per-cell — orthogonalise only the single direction that matters for the active tone dim, not the full subspace.
