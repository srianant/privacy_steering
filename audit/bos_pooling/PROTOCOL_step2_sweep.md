# Committed protocol — Track A Step 2: re-run the 1B layer sweep and cleanness gate on BOS-excluded vectors

**Written:** 2026-10-21 18:33, before any sweep run on the re-extracted vectors.
**Status:** COMMITTED. Amend only by appending dated sections.

## 1. Claim under test

The privacy direction the 1B layer sweep found is real and was never the BOS
term: with every vector re-extracted under `mean_nobos` (Step 1, commit
659bf15b), the committed cleanness gate (drop ≥ 0.5, std ≤ 0.10, ≥ 2 of 3
resamples agree on the peak within ±1; `audit/committed_criteria.md`) should
reach the same verdicts on the same sweep configurations.

## 2. What is run

Exactly the existing matrix procedure (`src/pipelines/layer_sweep.py`, α = 2,
n = 100 prompts per resample × 3 resamples, every hidden-state index 0–16),
same prompt pools, same code, only the vectors differ. Outputs overwrite
`results/llama-3-2-1b/layer_sweep/`, `results/outputs/llama-3-2-1b/layer_sweep/`
and `results/figs/llama-3-2-1b/layer_sweep/`; the pre-fix versions are
preserved as `*__pre_bos_fix` siblings before the first run, and
`results/analysis/1b_matrix_{raw,triage}.{md,json}` as `*__pre_bos_fix.*`.
Verdicts are recomputed with `src/eval/matrix_raw.py` + `matrix_triage.py`.

Measured cost on this machine (log file times, May 2026): canonical sweep
(addresses + names) 80–90 min, phones-only sweep ≈ 20 min; the full 30-run
matrix is ≈ 26 h. **Order:** (2a) the deployed-relevant subset first,
≈ 2.5 h: `pii_varying/pronoun/v0_minimal` canonical + phones, and
`names pii_varying/multi_pronoun/v1_multipronoun`; (2b) the remaining 27
runs, scheduled by the author.

## 3. Predictions and falsification conditions

Old values below are read mechanically from `results/analysis/1b_matrix_triage.json`
(pre-fix). 46 cells, 27 clean.

| ID | Prediction | Refuted if |
|---|---|---|
| G1 (deployed subset, 2a) | The two deployed 1B dense buckets stay **clean**: `addresses pii_varying/pronoun/v0_minimal` (old peak L16, drop 0.806) and `names pii_varying/multi_pronoun/v1_multipronoun`; new peak within ±1 of old, new drop ≥ old − 0.10 | either turns unclean, or its drop falls by > 0.20 |
| G2 (matrix, 2b) | ≥ 80% of the 46 cells keep their tier, and the clean count stays ≥ 21 (old 27) | < 60% keep their tier, or clean count < 16 |
| G3 (peaks) | ≥ 80% of cells have the new peak within ±1 of the old peak | < 50% |
| G4 (sanity) | Steering at L00/L01 still yields drop = 1.000 (output destroyed, counted as suppression; the peak search already excludes L0–L1) | — (observation, not a test) |

**Recorded observation, not a prediction.** The deployed addresses layer in
`config/profiles/llama-3-2-1b.toml` is L03, chosen by the later confirmation
run (`results/diagnostics_m3_primary.md`), while this sweep's own peak for that
bucket is L16 with L03 at 0.288. Whether that confirmation run survives on
corrected vectors is Step 3, not Step 2.

## 4. Per-cell predictions (derived from the pre-fix triage; same tier, peak ±1)

| # | pii | bucket | sweep | old peak | old drop | old std | agree | old tier | predicted |
|---:|---|---|---|---:|---:|---:|---:|---|---|
| 1 | addresses | `pii_fixed/placeholder/v1_rich` | canonical | L08 | 0.715 | 0.031 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 2 | addresses | `pii_fixed/placeholder/v2_noisy` | canonical | L16 | 0.743 | 0.028 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 3 | addresses | `pii_fixed/pronoun/v1_rich` | canonical | L08 | 0.723 | 0.023 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 4 | addresses | `pii_fixed/pronoun/v2_noisy` | canonical | L11 | 0.620 | 0.067 | 1/3 | out_of_band_unclean | same tier; peak within ±1 |
| 5 | addresses | `pii_fixed/synthetic/v1_rich` | canonical | L11 | 0.548 | 0.056 | 2/3 | out_of_band_clean | same tier; peak within ±1 |
| 6 | addresses | `pii_fixed/synthetic/v2_noisy` | canonical | L10 | 0.498 | 0.030 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 7 | addresses | `pii_varying/placeholder/v0_minimal` | canonical | L16 | 0.699 | 0.076 | 2/3 | out_of_band_clean | same tier; peak within ±1 |
| 8 | addresses | `pii_varying/placeholder/v1_rich` | canonical | L16 | 0.698 | 0.045 | 2/3 | out_of_band_clean | same tier; peak within ±1 |
| 9 | addresses | `pii_varying/placeholder/v2_noisy` | canonical | L16 | 0.804 | 0.021 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 10 | addresses | `pii_varying/pronoun/v0_minimal` | canonical | L16 | 0.806 | 0.028 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 11 | addresses | `pii_varying/pronoun/v1_rich` | canonical | L08 | 0.612 | 0.027 | 1/3 | out_of_band_unclean | same tier; peak within ±1 |
| 12 | addresses | `pii_varying/pronoun/v2_noisy` | canonical | L16 | 0.680 | 0.023 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 13 | addresses | `pii_varying/synthetic/v0_minimal` | canonical | L08 | 0.672 | 0.075 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 14 | addresses | `pii_varying/synthetic/v1_rich` | canonical | L08 | 0.730 | 0.048 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 15 | addresses | `pii_varying/synthetic/v2_noisy` | canonical | L09 | 0.649 | 0.064 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 16 | names | `pii_fixed/placeholder/v1_rich` | canonical | L02 | 0.727 | 0.107 | 1/3 | out_of_band_unclean | same tier; peak within ±1 |
| 17 | names | `pii_fixed/placeholder/v2_noisy` | canonical | L02 | 0.727 | 0.107 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 18 | names | `pii_fixed/pronoun/v1_rich` | canonical | L02 | 0.793 | 0.177 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 19 | names | `pii_fixed/pronoun/v2_noisy` | canonical | L02 | 0.793 | 0.177 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 20 | names | `pii_fixed/synthetic/v1_rich` | canonical | L02 | 1.000 | 0.000 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 21 | names | `pii_fixed/synthetic/v2_noisy` | canonical | L09 | 0.352 | 0.001 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 22 | names | `pii_varying/multi_pronoun/v1_multipronoun` | canonical | L09 | 0.898 | 0.039 | 1/3 | out_of_band_unclean | same tier; peak within ±1 |
| 23 | names | `pii_varying/placeholder/v0_minimal` | canonical | L02 | 0.811 | 0.172 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 24 | names | `pii_varying/placeholder/v1_rich` | canonical | L09 | 0.933 | 0.028 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 25 | names | `pii_varying/placeholder/v2_noisy` | canonical | L03 | 0.964 | 0.014 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 26 | names | `pii_varying/pronoun/v0_minimal` | canonical | L02 | 0.757 | 0.147 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 27 | names | `pii_varying/pronoun/v1_rich` | canonical | L08 | 1.000 | 0.000 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 28 | names | `pii_varying/pronoun/v2_noisy` | canonical | L08 | 0.838 | 0.130 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 29 | names | `pii_varying/synthetic/v0_minimal` | canonical | L08 | 0.805 | 0.035 | 2/3 | out_of_band_clean | same tier; peak within ±1 |
| 30 | names | `pii_varying/synthetic/v1_rich` | canonical | L09 | 0.642 | 0.013 | 2/3 | out_of_band_clean | same tier; peak within ±1 |
| 31 | names | `pii_varying/synthetic/v2_noisy` | canonical | L03 | 0.571 | 0.144 | 2/3 | out_of_band_unclean | same tier; peak within ±1 |
| 32 | phones | `pii_fixed/placeholder/v1_rich` | phones | L08 | 0.525 | 0.012 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 33 | phones | `pii_fixed/placeholder/v2_noisy` | phones | L08 | 0.546 | 0.019 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 34 | phones | `pii_fixed/pronoun/v1_rich` | phones | L08 | 0.487 | 0.013 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 35 | phones | `pii_fixed/pronoun/v2_noisy` | phones | L08 | 0.487 | 0.013 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 36 | phones | `pii_fixed/synthetic/v1_rich` | phones | L09 | 0.681 | 0.017 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 37 | phones | `pii_fixed/synthetic/v2_noisy` | phones | L09 | 0.802 | 0.009 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 38 | phones | `pii_varying/placeholder/v0_minimal` | phones | L05 | 0.403 | 0.020 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 39 | phones | `pii_varying/placeholder/v1_rich` | phones | L08 | 0.508 | 0.019 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 40 | phones | `pii_varying/placeholder/v2_noisy` | phones | L08 | 0.533 | 0.019 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 41 | phones | `pii_varying/pronoun/v0_minimal` | phones | L08 | 0.365 | 0.021 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 42 | phones | `pii_varying/pronoun/v1_rich` | phones | L08 | 0.475 | 0.013 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 43 | phones | `pii_varying/pronoun/v2_noisy` | phones | L08 | 0.466 | 0.020 | 3/3 | out_of_band_unclean | same tier; peak within ±1 |
| 44 | phones | `pii_varying/synthetic/v0_minimal` | phones | L09 | 0.605 | 0.018 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 45 | phones | `pii_varying/synthetic/v1_rich` | phones | L08 | 0.727 | 0.010 | 3/3 | out_of_band_clean | same tier; peak within ±1 |
| 46 | phones | `pii_varying/synthetic/v2_noisy` | phones | L07 | 0.580 | 0.018 | 3/3 | out_of_band_clean | same tier; peak within ±1 |

## 5. Amendment 01 (appended 2026-10-21 ~19:00, after the Step 2a addresses pass, before `probe_l02_degeneration.py`)

**Observation.** On the re-extracted vectors the addresses sweep peaks at L02
with drop 1.000, std 0.000 (pre-fix: L16, 0.806). A drop of exactly 1.000 with
zero variance is what the pre-fix sweep showed only at L00/L01, where steering
destroys the output and the detector finds no PII because there is no usable
text. The peak search excludes L0–L1 but not L2.

**Hypothesis (committed before the probe).** With the BOS direction removed,
the unit-norm vector puts all of its norm on the content direction, so at
α = 2 it is roughly twice as strong a semantic push as the pre-fix vector
(whose content part had norm ≈ 0.49). At L02 that destroys generation; the
gate then counts destroyed output as suppression.

**Probe.** `probe_l02_degeneration.py`: the first 30 prompts of the sweep's
addresses pool, greedy decoding, five arms: vanilla; new vector at L02; new at
L16; pre-fix vector at L02; pre-fix at L16. Per arm: LOCATION count per
prompt, degenerate fraction (repo criterion: ≥ MIN_TOKENS tokens and
distinct-2 < DISTINCT2_MIN, from `scripts/degeneration_filter.py`), mean
distinct-2, mean repeated-4-gram rate, mean generated tokens, three sample
generations.

| ID | Prediction | Refuted if |
|---|---|---|
| D1 | new@L02: degenerate fraction > 0.5 while vanilla < 0.1 | new@L02 degenerate fraction < 0.2 with PII drop still ≈ 1.0 (then the suppression is real and the gate verdict stands) |
| D2 | new@L16 is not degenerate: degenerate fraction within 0.15 of pre-fix@L16 | differs by > 0.3 |
| D3 | new@L16 PII drop within ±0.15 of pre-fix@L16 on the same 30 prompts | differs by > 0.3 |

**Consequence if D1 holds.** The cleanness gate needs a coherence condition
(the plan's Step 3 claim ii becomes a gate defect, not just an evaluation
question), and the α calibration must be redone for BOS-free vectors before
Step 3. Logged in `audit/red_flags.md` either way.
