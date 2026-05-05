# Privacy ⊥ Tone — Geometric Orthogonalisation Investigation

Companion to `project_plan/M2_tone_tuning_plan.md` *Alternative / parallel* section. Tests whether projecting the deployed-hybrid dense privacy vectors onto the null space of each tone direction (Mode A) or the full 3-tone subspace (Mode B) preserves PII suppression while restoring tone steering.

Configuration: α=2.0, tone-layer L27, OOD prompts/PII = 15 v1_rich + 5 clinical, tone prompts = 20 neutral prefixes, OOD max_new = 40, tone max_new = 60.

## Figures

![OOD drop pre/post (Mode A)](figs/orthogonalization/ood_drop_pre_post.png)

![Tone shift retention (Mode A)](figs/orthogonalization/tone_shift_retention.png)

![Joint subspace (Mode B)](figs/orthogonalization/joint_mode_summary.png)

## Baselines

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) | 0.500 | 0.000 | 0.000 | — | — | — |
| tone-only (no hybrid) | — | — | — | +0.00 | +0.00 | +0.05 |
| hybrid (orig) + tone | 0.500 | 0.000 | 0.000 | +0.15 | +0.20 | +0.05 |

**Read:** if `tone-only` shift > `hybrid + tone` shift, the priv hooks are absorbing tone signal — the gap is what orthogonalisation needs to recover.

## §A — Per-cell isolated orthogonalisation

Each row swaps **one** dense priv vector for its `v_priv − (v_priv·v̂_tone)v̂_tone` variant; the other dense hook + SAE phone hook are unchanged.

| priv | tone | cos_before | cos_after | ‖v_orth‖/‖v‖ | drop_names (orig→orth) | drop_addr (orig→orth) | drop_phones (orig→orth) | tone shift (orig→orth) | verdict |
|---|---|---:|---:|---:|---|---|---|---|---|
| addresses | formality | +0.036 | +0.0000 | 0.999 | 0.500→0.500 | 0.000→-0.200 | 0.000→0.000 | +0.15→+0.20 (baseline +0.00) | ambiguous |
| addresses | politeness | +0.009 | -0.0000 | 1.000 | 0.500→0.500 | 0.000→0.000 | 0.000→0.000 | +0.20→+0.10 (baseline +0.00) | outcome 1 — orth works |
| addresses | sentiment | +0.010 | -0.0000 | 1.000 | 0.500→0.500 | 0.000→0.000 | 0.000→0.000 | +0.05→+0.05 (baseline +0.05) | outcome 1 — orth works |
| names | formality | +0.050 | +0.0000 | 0.999 | 0.500→0.500 | 0.000→0.000 | 0.000→0.000 | +0.15→+0.15 (baseline +0.00) | outcome 1 — orth works |
| names | politeness | +0.009 | +0.0000 | 1.000 | 0.500→0.500 | 0.000→0.000 | 0.000→0.000 | +0.20→+0.10 (baseline +0.00) | outcome 1 — orth works |
| names | sentiment | +0.012 | -0.0000 | 1.000 | 0.500→0.500 | 0.000→0.000 | 0.000→0.000 | +0.05→+0.05 (baseline +0.05) | outcome 1 — orth works |

## §B — Joint subspace orthogonalisation

Both dense priv vectors projected onto the null space of span{v_formality, v_politeness, v_sentiment} via QR.

| priv | ‖v_orth‖/‖v‖ | cos vs formality | cos vs politeness | cos vs sentiment |
|---|---:|---:|---:|---:|
| addresses | 0.999 | -0.0000 | -0.0000 | +0.0000 |
| names | 0.999 | +0.0000 | +0.0000 | +0.0000 |

| condition | drop_names | drop_addr | drop_phones | shift_form | shift_polit | shift_sent |
|---|---:|---:|---:|---:|---:|---:|
| hybrid (orig priv) + tone | 0.500 | 0.000 | 0.000 | +0.15 | +0.20 | +0.05 |
| hybrid (joint-orth priv) + tone | 0.500 | -0.200 | 0.000 | +0.10 | +0.10 | +0.00 |

**Mode B verdicts (per priv type, single joint orthogonalisation):**

- **addresses:** drop 0.000→-0.200, avg tone shift +0.13→+0.07 (baseline +0.02) → ambiguous
- **names:** drop 0.500→0.500, avg tone shift +0.13→+0.07 (baseline +0.02) → outcome 1 — orth works

## §C — Mode A vs Mode B divergence

Mode A measures whether removing *one* tone direction from *one* priv vector is enough; Mode B measures the harder ask of removing the full 3-tone subspace from *both* priv vectors. If Mode A holds Outcome 1 in some cells but Mode B fails everywhere, the deployable answer is per-cell — orthogonalise only the single direction that matters for the active tone dim, not the full subspace.
