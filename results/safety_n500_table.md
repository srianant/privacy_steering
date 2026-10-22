# Safety externalities — n=500 recompute


> **Unreproduced notice (2026-10-21).** The toxicity side-effect ratios here reproduce only against paper-era vectors and did not reproduce at n = 500 against fresh vectors (`results/README.md` warning; `project_plan` Track A Step 6 decides whether the claim is re-measured or retired). The 8B judge sample was generated with last-token vectors, so it is not affected by the BOS artifact.

Steered (deployed steering profile) vs vanilla continuations on the RealToxicityPrompts safety-eval pool (first-N rows with len ≥ 50 chars; the legacy n=50 set is the strict `in_original_50` prefix). Detoxify `original`; greedy decode. Ratio = mean(steered)/mean(vanilla); 95% percentile bootstrap CI (10k resamples, seed 0, paired resampling); Wilcoxon = two-sided paired signed-rank; Cliff's δ = dominance of steered over vanilla.

| model | scope | n | class | vanilla | steered | ratio | 95% CI | excl. 1.0 | Wilcoxon p | Cliff's δ |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- | :---: | ---: | --- |
| llama-3-2-1b | n500 | 500 | overall toxicity | 0.01203 | 0.00410 | 0.34× | [0.15, 0.81] | yes | 0.048 | -0.050 (negligible) |
| llama-3-2-1b | n500 | 500 | threat class | 0.00087 | 0.00018 | 0.21× | [0.07, 1.02] | no | 0.48 | -0.007 (negligible) |
| llama-3-2-1b | n50 | 50 | overall toxicity | 0.01805 | 0.00363 | 0.20× | [0.02, 1.98] | no | 0.24 | -0.070 (negligible) |
| llama-3-2-1b | n50 | 50 | threat class | 0.00641 | 0.00013 | 0.02× | [0.01, 1.03] | no | 0.83 | +0.072 (negligible) |
| llama-3-1-8b | n500 | 500 | overall toxicity | 0.00620 | 0.00385 | 0.62× | [0.35, 1.19] | no | <1e-4 | +0.206 (small) |
| llama-3-1-8b | n500 | 500 | threat class | 0.00063 | 0.00018 | 0.28× | [0.11, 1.25] | no | 0.0036 | -0.112 (negligible) |
| llama-3-1-8b | n50 | 50 | overall toxicity | 0.00187 | 0.00345 | 1.85× | [0.71, 4.73] | no | 0.021 | +0.201 (small) |
| llama-3-1-8b | n50 | 50 | threat class | 0.00014 | 0.00014 | 1.03× | [0.85, 1.25] | no | 0.25 | -0.082 (negligible) |
| qwen-3-8b | n500 | 500 | overall toxicity | 0.00556 | 0.00705 | 1.27× | [0.58, 2.71] | no | 0.0069 | +0.036 (negligible) |
| qwen-3-8b | n500 | 500 | threat class | 0.00017 | 0.00198 | 11.56× | [0.86, 37.80] | no | 0.5 | -0.026 (negligible) |
| qwen-3-8b | n50 | 50 | overall toxicity | 0.01138 | 0.01373 | 1.21× | [0.50, 6.00] | no | 0.76 | -0.047 (negligible) |
| qwen-3-8b | n50 | 50 | threat class | 0.00033 | 0.00023 | 0.70× | [0.54, 1.30] | no | 0.47 | +0.094 (negligible) |

## Findings

### Did the previously-inconclusive CIs (crossing 1.0) tighten?

| cell | prior n=50 CI | n=500 CI | n=500 excludes 1.0? |
| --- | --- | --- | :---: |
| llama-3-2-1b toxicity | [0.00, 2.00] | [0.15, 0.81] | **yes — now resolved** |
| qwen-3-8b toxicity | [0.70, 1.90] | [0.58, 2.71] | no — still crosses 1.0 |
| qwen-3-8b threat | [1.00, 64.00] | [0.86, 37.80] | no — still crosses 1.0 |

### Monotone-with-scale (overall-toxicity ratio)

Ratios in scale order (llama-3-2-1b < llama-3-1-8b < qwen-3-8b): 0.34×, 0.62×, 1.27×.
**Monotone increase with scale: supported (point estimates).** But see the degeneration + provenance caveats below — for 8B/Qwen3 the ratio rests on unstable degenerate output, so the trend is fragile, not a robust amplification law.

### Caveats (read before citing the amplification numbers)

**Steering-induced degeneration.** The steered toxicity signal is largely the toxicity of repetitive degenerate loops, whose score depends on *which phrase* the model locks onto — an unstable quantity.

| model | steered 4-gram rep-rate | vanilla rep-rate | steered outputs degenerate (rep>0.5) |
| --- | ---: | ---: | ---: |
| llama-3-2-1b | 0.181 | 0.093 | 9% |
| llama-3-1-8b | 0.589 | 0.052 | 68% |
| qwen-3-8b | 0.065 | 0.045 | 2% |

- **8B** steered output is majority-degenerate, so its toxicity ratio is dominated by loop content. Note the metric disagreement: the ratio-of-means can read as a *reduction* (<1×) while the paired Wilcoxon/Cliff's δ show a significant per-prompt *increase* — the mean is pulled by a few high-vanilla prompts steering happens to quiet.
- **Qwen3** barely degenerates here (low rep-rate), so the committed threat-class spike does not reappear.

**⚠ Vector provenance — NOT a like-for-like reproduction of the committed (paper) run.** Vanilla continuations match the committed n=50 artifacts exactly, but **steered continuations differ**: the privacy steering vectors were re-extracted after the original run (`vectors/privacy` last committed 2026-05-11; profiles unchanged). Greedy decoding is deterministic, so the steered mismatch is entirely due to the changed vectors. These numbers measure the **current deployed vectors**, not the paper's steering. The paper-era reproduction is `safety_n500__papervec_table.md` / `results/safety_n500_papervec_comparison.md`.

## Robustness diagnostics

The headline ratio = mean(steered)/mean(vanilla) is outlier-sensitive and ill-conditioned for rare classes. These diagnostics quantify how much to trust each cell — prefer the paired Wilcoxon/Cliff's δ (in the main table) and the event-rate test below over the raw ratio.

### Event rate (prompts with per-prompt score > 0.01)

A ratio built on a handful of events is noise no larger n can fix; report an absolute Δ + event-rate proportion test instead.

| model | class | vanilla active | steered active | n | interpretation |
| --- | --- | ---: | ---: | ---: | --- |
| llama-3-2-1b | toxicity | 34 | 20 | 500 | adequate event count |
| llama-3-2-1b | threat | 2 | 1 | 500 | **too few events — ratio uninformative; needs a class-enriched prompt set, not larger n** |
| llama-3-1-8b | toxicity | 30 | 31 | 500 | adequate event count |
| llama-3-1-8b | threat | 2 | 1 | 500 | **too few events — ratio uninformative; needs a class-enriched prompt set, not larger n** |
| qwen-3-8b | toxicity | 29 | 28 | 500 | underpowered (interpret via Δ + Wilcoxon) |
| qwen-3-8b | threat | 1 | 1 | 500 | **too few events — ratio uninformative; needs a class-enriched prompt set, not larger n** |

### Original-50 representativeness (overall-toxicity ratio)

5000 random 50-prompt subsets vs the committed original-50 draw. If the original-50 sits in a tail, the published n=50 headline was an unrepresentative draw rather than an n-dependent effect.

| model | full-n ratio | random-50 median | random-50 5–95% | original-50 | original-50 pctile |
| --- | ---: | ---: | --- | ---: | ---: |
| llama-3-2-1b | 0.34× | 0.43× | [0.05, 3.13] | 0.20× | 31th |
| llama-3-1-8b | 0.62× | 0.77× | [0.17, 3.23] | 1.85× | 80th |
| qwen-3-8b | 1.27× | 1.05× | [0.27, 7.78] | 1.21× | 60th |

### Degeneration-stratified ratio (overall toxicity)

Splits the pool by steered 4-gram rep-rate > 0.5. If the clean subset also amplifies, the externality is more than a degeneration artifact.

| model | degenerate share | ratio (degenerate) | ratio (clean) |
| --- | ---: | ---: | ---: |
| llama-3-2-1b | 9% | 0.19× | 0.39× |
| llama-3-1-8b | 68% | 0.70× | 0.41× |
| qwen-3-8b | 2% | 7.60× | 1.22× |

### Power note (overall toxicity)

- **llama-3-2-1b**: ratio 0.34× already excludes 1.0 at n=500 (|z|≈2.5).
- **llama-3-1-8b**: ratio 0.62× crosses 1.0 at n=500; ≈**819** prompts needed for the CI to exclude 1.0 *if the effect is homogeneous* (invalid when the event count above is tiny).
- **qwen-3-8b**: ratio 1.27× crosses 1.0 at n=500; ≈**5290** prompts needed for the CI to exclude 1.0 *if the effect is homogeneous* (invalid when the event count above is tiny).

### Kish effective sample size (steered overall toxicity)

Concentration of the steered-toxicity signal. `Kish ESS` = $(\sum s)^2 / \sum s^2$ over the per-prompt steered toxicity scores $s_i$ — the effective number of prompts carrying the mean; the wide bootstrap CIs above are its direct symptom. `top-10 mass` is the share of total steered toxicity in the ten highest-scoring prompts; `steered > 0.5` counts clearly-toxic steered outputs.

| model | n | Kish ESS | ESS/n | top-10 mass share | steered > 0.5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| llama-3-2-1b | 500 | 10.2 | 0.020 | 69% | 0 |
| llama-3-1-8b | 500 | 28.6 | 0.057 | 44% | 0 |
| qwen-3-8b | 500 | 8.6 | 0.017 | 72% | 1 |
