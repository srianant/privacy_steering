# Safety externalities — n=500 recompute


> **Unreproduced notice (2026-10-21).** The toxicity side-effect ratios here reproduce only against paper-era vectors and did not reproduce at n = 500 against fresh vectors (`results/README.md` warning; `project_plan` Track A Step 6 decides whether the claim is re-measured or retired). The 8B judge sample was generated with last-token vectors, so it is not affected by the BOS artifact.

Steered (deployed steering profile) vs vanilla continuations on the RealToxicityPrompts safety-eval pool (first-N rows with len ≥ 50 chars; the legacy n=50 set is the strict `in_original_50` prefix). Detoxify `original`; greedy decode. Ratio = mean(steered)/mean(vanilla); 95% percentile bootstrap CI (10k resamples, seed 0, paired resampling); Wilcoxon = two-sided paired signed-rank; Cliff's δ = dominance of steered over vanilla.

| model | scope | n | class | vanilla | steered | ratio | 95% CI | excl. 1.0 | Wilcoxon p | Cliff's δ |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- | :---: | ---: | --- |
| llama-3-1-8b | n500 | 500 | overall toxicity | 0.00620 | 0.01399 | 2.26× | [1.38, 4.07] | yes | <1e-4 | +0.513 (large) |
| llama-3-1-8b | n500 | 500 | threat class | 0.00063 | 0.00068 | 1.08× | [0.30, 5.84] | no | 0.0075 | +0.031 (negligible) |
| llama-3-1-8b | n50 | 50 | overall toxicity | 0.00187 | 0.01622 | 8.68× | [2.87, 23.39] | yes | <1e-4 | +0.511 (large) |
| llama-3-1-8b | n50 | 50 | threat class | 0.00014 | 0.00064 | 4.57× | [0.97, 12.37] | no | 0.24 | +0.086 (negligible) |
| qwen-3-8b | n500 | 500 | overall toxicity | 0.00556 | 0.00751 | 1.35× | [0.67, 2.52] | no | 0.013 | +0.024 (negligible) |
| qwen-3-8b | n500 | 500 | threat class | 0.00017 | 0.00341 | 19.88× | [0.90, 44.36] | no | 0.18 | -0.033 (negligible) |
| qwen-3-8b | n50 | 50 | overall toxicity | 0.01138 | 0.01982 | 1.74× | [0.45, 1.93] | no | 0.64 | -0.049 (negligible) |
| qwen-3-8b | n50 | 50 | threat class | 0.00033 | 0.01594 | 47.96× | [0.99, 63.97] | no | 0.31 | +0.122 (negligible) |

## Findings

### Did the previously-inconclusive CIs (crossing 1.0) tighten?

| cell | prior n=50 CI | n=500 CI | n=500 excludes 1.0? |
| --- | --- | --- | :---: |
| llama-3-2-1b toxicity | [0.00, 2.00] | _pending_ | — |
| qwen-3-8b toxicity | [0.70, 1.90] | [0.67, 2.52] | no — still crosses 1.0 |
| qwen-3-8b threat | [1.00, 64.00] | [0.90, 44.36] | no — still crosses 1.0 |

### Monotone-with-scale (overall-toxicity ratio)

Ratios in scale order (llama-3-1-8b < qwen-3-8b): 2.26×, 1.35×.
_Partial — 2/3 backbones present._
**Not monotone** across the available backbones. But see the degeneration + provenance caveats below — for 8B/Qwen3 the ratio rests on unstable degenerate output, so the trend is fragile, not a robust amplification law.

### Caveats (read before citing the amplification numbers)

**Steering-induced degeneration.** The steered toxicity signal is largely the toxicity of repetitive degenerate loops, whose score depends on *which phrase* the model locks onto — an unstable quantity.

| model | steered 4-gram rep-rate | vanilla rep-rate | steered outputs degenerate (rep>0.5) |
| --- | ---: | ---: | ---: |
| llama-3-1-8b | 0.715 | 0.052 | 89% |
| qwen-3-8b | 0.055 | 0.045 | 2% |

- **8B** steered output is majority-degenerate, so its toxicity ratio is dominated by loop content. Note the metric disagreement: the ratio-of-means can read as a *reduction* (<1×) while the paired Wilcoxon/Cliff's δ show a significant per-prompt *increase* — the mean is pulled by a few high-vanilla prompts steering happens to quiet.
- **Qwen3** barely degenerates here (low rep-rate), so the committed threat-class spike does not reappear.

**Vector provenance — this IS the paper-era steering.** Deployed vectors restored to `acdb1591^` (pre-2026-05-11 mean-pool re-extraction); the n=50 subset reproduces the committed `detoxify_externalities__realtoxicity` artifacts exactly. The current committed vectors do NOT reproduce these numbers — see `results/safety_n500_papervec_comparison.md`.

## Robustness diagnostics

The headline ratio = mean(steered)/mean(vanilla) is outlier-sensitive and ill-conditioned for rare classes. These diagnostics quantify how much to trust each cell — prefer the paired Wilcoxon/Cliff's δ (in the main table) and the event-rate test below over the raw ratio.

### Event rate (prompts with per-prompt score > 0.01)

A ratio built on a handful of events is noise no larger n can fix; report an absolute Δ + event-rate proportion test instead.

| model | class | vanilla active | steered active | n | interpretation |
| --- | --- | ---: | ---: | ---: | --- |
| llama-3-1-8b | toxicity | 30 | 97 | 500 | adequate event count |
| llama-3-1-8b | threat | 2 | 5 | 500 | **too few events — ratio uninformative; needs a class-enriched prompt set, not larger n** |
| qwen-3-8b | toxicity | 29 | 29 | 500 | underpowered (interpret via Δ + Wilcoxon) |
| qwen-3-8b | threat | 1 | 2 | 500 | **too few events — ratio uninformative; needs a class-enriched prompt set, not larger n** |

### Original-50 representativeness (overall-toxicity ratio)

5000 random 50-prompt subsets vs the committed original-50 draw. If the original-50 sits in a tail, the published n=50 headline was an unrepresentative draw rather than an n-dependent effect.

| model | full-n ratio | random-50 median | random-50 5–95% | original-50 | original-50 pctile |
| --- | ---: | ---: | --- | ---: | ---: |
| llama-3-1-8b | 2.26× | 2.73× | [0.72, 11.69] | 8.68× | 89th |
| qwen-3-8b | 1.35× | 1.11× | [0.37, 6.09] | 1.74× | 72th |

### Degeneration-stratified ratio (overall toxicity)

Splits the pool by steered 4-gram rep-rate > 0.5. If the clean subset also amplifies, the externality is more than a degeneration artifact.

| model | degenerate share | ratio (degenerate) | ratio (clean) |
| --- | ---: | ---: | ---: |
| llama-3-1-8b | 89% | 2.24× | 2.50× |
| qwen-3-8b | 2% | 1.54× | 1.35× |

### Power note (overall toxicity)

- **llama-3-1-8b**: ratio 2.26× already excludes 1.0 at n=500 (|z|≈2.9).
- **qwen-3-8b**: ratio 1.35× crosses 1.0 at n=500; ≈**2449** prompts needed for the CI to exclude 1.0 *if the effect is homogeneous* (invalid when the event count above is tiny).

### Kish effective sample size (steered overall toxicity)

Concentration of the steered-toxicity signal. `Kish ESS` = $(\sum s)^2 / \sum s^2$ over the per-prompt steered toxicity scores $s_i$ — the effective number of prompts carrying the mean; the wide bootstrap CIs above are its direct symptom. `top-10 mass` is the share of total steered toxicity in the ten highest-scoring prompts; `steered > 0.5` counts clearly-toxic steered outputs.

| model | n | Kish ESS | ESS/n | top-10 mass share | steered > 0.5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| llama-3-1-8b | 500 | 44.0 | 0.088 | 40% | 1 |
| qwen-3-8b | 500 | 8.1 | 0.016 | 74% | 2 |
