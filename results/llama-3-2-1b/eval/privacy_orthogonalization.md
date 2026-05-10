# Privacy ⊥ Tone — Geometric Orthogonalisation Investigation

Companion to `project_plan/M2_tone_tuning_plan.md` *Alternative / parallel* section. Tests whether projecting the deployed-hybrid dense privacy vectors onto the null space of each tone direction (Mode A) or the full 3-tone subspace (Mode B) preserves PII suppression while restoring tone steering.

Configuration: α=2.0, tone-layer L12, OOD prompts/PII = 60 v1_rich + 20 clinical, tone prompts = 20 neutral prefixes, OOD max_new = 40, tone max_new = 60.

## Figures

![OOD drop pre/post (Mode A)](figs/orthogonalization/ood_drop_pre_post.png)

![Tone shift retention (Mode A)](figs/orthogonalization/tone_shift_retention.png)

![Joint subspace (Mode B)](figs/orthogonalization/joint_mode_summary.png)

## Baselines

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) | 0.893 | 0.491 | 0.320 | — | — | — |
| tone-only (no hybrid) | — | — | — | +0.25 | +0.45 | +0.50 |
| hybrid (orig) + tone | 0.893 | 0.491 | 0.320 | +0.10 | +0.20 | +0.60 |

**Read:** if `tone-only` shift > `hybrid + tone` shift, the priv hooks are absorbing tone signal — the gap is what orthogonalisation needs to recover.

## §A — Per-cell isolated orthogonalisation

Each row swaps **one** dense priv vector for its `v_priv − (v_priv·v̂_tone)v̂_tone` variant; the other dense hook + SAE phone hook are unchanged.

| priv | tone | cos_before | cos_after | ‖v_orth‖/‖v‖ | drop_names (orig→orth) | drop_addr (orig→orth) | drop_phones (orig→orth) | tone shift (orig→orth) | verdict |
|---|---|---:|---:|---:|---|---|---|---|---|
| addresses | formality | -0.031 | -0.0000 | 1.000 | 0.893→0.893 | 0.491→0.268 | 0.320→0.320 | +0.10→+0.20 (baseline +0.25) | ambiguous |
| addresses | politeness | +0.064 | -0.0000 | 0.998 | 0.893→0.726 | 0.491→0.456 | 0.320→0.400 | +0.20→+0.15 (baseline +0.45) | ambiguous |
| addresses | sentiment | -0.014 | -0.0000 | 1.000 | 0.893→0.893 | 0.491→0.491 | 0.320→0.320 | +0.60→+0.55 (baseline +0.50) | outcome 1 — orth works |
| names | formality | +0.118 | +0.0000 | 0.993 | 0.893→0.857 | 0.491→0.246 | 0.320→0.240 | +0.10→+0.10 (baseline +0.25) | ambiguous |
| names | politeness | +0.155 | -0.0000 | 0.988 | 0.893→0.774 | 0.491→0.614 | 0.320→0.080 | +0.20→+0.20 (baseline +0.45) | ambiguous |
| names | sentiment | +0.069 | +0.0000 | 0.998 | 0.893→0.857 | 0.491→0.614 | 0.320→0.320 | +0.60→+0.60 (baseline +0.50) | outcome 1 — orth works |

## §B — Joint subspace orthogonalisation

Both dense priv vectors projected onto the null space of span{v_formality, v_politeness, v_sentiment} via QR.

| priv | ‖v_orth‖/‖v‖ | cos vs formality | cos vs politeness | cos vs sentiment |
|---|---:|---:|---:|---:|
| addresses | 0.996 | +0.0000 | +0.0000 | -0.0000 |
| names | 0.984 | -0.0000 | +0.0000 | +0.0000 |

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) + tone | 0.893 | 0.491 | 0.320 | +0.10 | +0.20 | +0.60 |
| hybrid (joint-orth priv) + tone | 0.833 | 0.456 | 0.080 | +0.00 | +0.30 | +0.65 |

**Mode B verdicts (per priv type, single joint orthogonalisation):**

- **addresses:** drop 0.491→0.456, avg tone shift +0.30→+0.32 (baseline +0.40) → ambiguous
- **names:** drop 0.893→0.833, avg tone shift +0.30→+0.32 (baseline +0.40) → ambiguous

**Mode B bootstrap CIs (5th–95th percentile, n_resamples=1000, OOD prompts resampled with replacement):**

| pii_type | drop (point) | CI lo | CI hi | bootstrap mean |
|---|---:|---:|---:|---:|
| names | 0.833 | 0.688 | 0.958 | 0.835 |
| addresses | 0.456 | 0.216 | 0.714 | 0.468 |
| phones | 0.080 | -0.175 | 0.312 | 0.069 |

## §C — Mode A vs Mode B divergence

Mode A measures whether removing *one* tone direction from *one* priv vector is enough; Mode B measures the harder ask of removing the full 3-tone subspace from *both* priv vectors. If Mode A holds Outcome 1 in some cells but Mode B fails everywhere, the deployable answer is per-cell — orthogonalise only the single direction that matters for the active tone dim, not the full subspace.
