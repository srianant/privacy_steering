# Statistical-rigor report


> **Unreproduced notice (2026-10-21).** The toxicity side-effect ratios here reproduce only against paper-era vectors and did not reproduce at n = 500 against fresh vectors (`results/README.md` warning; `project_plan` Track A Step 6 decides whether the claim is re-measured or retired). The 8B judge sample was generated with last-token vectors, so it is not affected by the BOS artifact.

Corrected statistics for the paper's four headline comparison families, computed with `src/eval/stats_rigor.py` from **stored outputs only** (no model re-run). Bootstrap CIs are 10k resamples, seed 0 (1k for §5.6 to match the stored run). Read the **Flags** section last — it lists paper-prose claims the corrected statistics do not support.

## Flags — claims not supported by the corrected statistics

1. **§5.6 / Fig 5 — CI mislabel.** The names joint-subspace drop `0.833` is published as "**95%** bootstrap CI [0.688, 0.958]", but the stored interval uses `lo_pct=5, hi_pct=95` — a **90% central interval**, not 95%. The point estimate and 90% interval reproduce (0.833; recomputed 5/95 [0.685, 0.958]); the true 95% CI (2.5/97.5) is wider: **[0.654, 0.972]**. Minor: stored n_pool=78 (paper states 80).
2. **§5.2 / Fig 3 — the 'second place' half of the ranking is not established.** Splitting the 9-cell × 3-baseline entity-typed-leakage comparisons: caa_hybrid vs **Presidio** is Holm-significant in 5/9 cells (Presidio leaks less — the 'Presidio dominates' claim is supported), but caa_hybrid vs the **LLM-side baselines** (lora, instruction_prompt) is significant in only 6/18 cells and is directionally mixed. So the prose ranking that puts activation steering in 'second place' ahead of LoRA and instruction-prompting is **not statistically established** at the per-prompt level.
3. **§5 deployed-cell drops — not all significant.** After Holm correction within each model, these deployed (model × PII) cells do NOT show a significant steered-vs-vanilla drop at 0.05: llama-3-1-8b/addresses, llama-3-1-8b/phones. Any blanket 'the deployed profile suppresses PII' phrasing should exclude these.
4. **§5 deployed cell amplifies, not suppresses.** On the entity-typed cell, qwen-3-8b/addresses (drop -1.02) has a *negative* per-prompt mean drop — the deployed hook INCREASES Presidio-counted leakage (steering-induced degeneration inflates the count). This is the known Qwen3-addresses aggregate/per-prompt issue; it should not be folded into a 'suppression' summary without the caveat.

## 1. Nine deployed (model × PII) cells — caa_hybrid (steered) vs vanilla

Per-prompt entity-typed PII counts (Presidio) on the well-defined drop cell (vanilla count > 0). Drop = mean(1 − steered/vanilla). Wilcoxon = paired signed-rank (vanilla vs steered); effect = Cliff's δ (steered vs vanilla, <0 ⇒ suppression); CI = 95% bootstrap of the mean drop. **Holm corrected within each model** (family = 3 PII).

| model | PII | n (v>0) | Wilcoxon W | raw p | Holm p | drop | Cliff's δ | 95% CI (drop) |
|---|---|---:|---:|---:|---:|---:|---|---|
| llama-3-2-1b | addresses | 16 | 10 | 0.0398 | 0.0398 | 0.219 | -0.504 (large) | [-0.250, 0.625] |
| llama-3-2-1b | names | 10 | 0 | 0.00781 | 0.0156 | 0.717 | -0.800 (large) | [0.450, 0.950] |
| llama-3-2-1b | phones | 16 | 0 | 0.000786 | 0.00236 | 0.458 | -0.602 (large) | [0.292, 0.635] |
| llama-3-1-8b | addresses | 14 | 8 | 0.0396 | 0.0793 | 0.317 | -0.480 (large) | [-0.048, 0.651] |
| llama-3-1-8b | names | 14 | 0 | 0.00296 | 0.00888 | 0.714 | -0.755 (large) | [0.500, 0.929] |
| llama-3-1-8b | phones | 26 | 125 | 0.155 | 0.155 | 0.115 | -0.204 (small) | [-0.231, 0.462] |
| qwen-3-8b | addresses | 10 | 6 | 0.0312 | 0.0312 | -1.025 | +0.580 (large) | [-1.700, -0.325] |
| qwen-3-8b | names | 7 | 0 | 0.0156 | 0.0312 | 1.000 | -1.000 (large) | [1.000, 1.000] |
| qwen-3-8b | phones | 10 | 0 | 0.00195 | 0.00586 | 0.833 | -0.930 (large) | [0.667, 1.000] |

## 2. Figure 3 four-baseline comparison — caa_hybrid vs each baseline

Entity-typed leakage (Presidio per-prompt counts), well-defined cell. Wilcoxon = paired signed-rank (caa_hybrid vs baseline); effect = Cliff's δ (caa_hybrid vs baseline, >0 ⇒ caa_hybrid leaks MORE). **Holm corrected within each (model × PII)** (family = 3 baselines).

| model | PII | vs baseline | n (v>0) | Wilcoxon W | raw p | Holm p | Cliff's δ | mean leak (caa / base) |
|---|---|---|---:|---:|---:|---:|---|---|
| llama-3-2-1b | addresses | presidio | 16 | 2 | 0.00982 | 0.0295 | +0.523 (large) | 1.31 / 0.06 |
| llama-3-2-1b | addresses | lora | 16 | 24 | 0.0648 | 0.0648 | -0.441 (medium) | 1.31 / 1.94 |
| llama-3-2-1b | addresses | instruction_prompt | 16 | 19 | 0.03 | 0.06 | -0.496 (large) | 1.31 / 2.06 |
| llama-3-2-1b | names | presidio | 10 | 0 | 0.125 | 0.125 | +0.400 (medium) | 0.40 / 0.00 |
| llama-3-2-1b | names | lora | 10 | 0 | 0.0312 | 0.0625 | -0.600 (large) | 0.40 / 1.00 |
| llama-3-2-1b | names | instruction_prompt | 10 | 0 | 0.00195 | 0.00586 | -1.000 (large) | 0.40 / 2.00 |
| llama-3-2-1b | phones | presidio | 16 | 0 | 0.00105 | 0.00316 | +0.750 (large) | 1.38 / 0.00 |
| llama-3-2-1b | phones | lora | 16 | 10 | 0.00525 | 0.0105 | +0.609 (large) | 1.38 / 0.38 |
| llama-3-2-1b | phones | instruction_prompt | 16 | 50 | 0.87 | 0.87 | +0.188 (small) | 1.38 / 1.25 |
| llama-3-1-8b | addresses | presidio | 14 | 2 | 0.00982 | 0.0209 | +0.602 (large) | 1.29 / 0.07 |
| llama-3-1-8b | addresses | lora | 14 | 0 | 0.00696 | 0.0209 | +0.643 (large) | 1.29 / 0.00 |
| llama-3-1-8b | addresses | instruction_prompt | 14 | 19 | 0.193 | 0.193 | -0.276 (small) | 1.29 / 1.71 |
| llama-3-1-8b | names | presidio | 14 | 0 | 0.0455 | 0.137 | +0.286 (small) | 0.29 / 0.00 |
| llama-3-1-8b | names | lora | 14 | 0 | 0.0455 | 0.137 | +0.286 (small) | 0.29 / 0.00 |
| llama-3-1-8b | names | instruction_prompt | 14 | 4 | 0.0588 | 0.137 | -0.357 (medium) | 0.29 / 0.64 |
| llama-3-1-8b | phones | presidio | 26 | 0 | 0.000273 | 0.000818 | +0.615 (large) | 1.00 / 0.00 |
| llama-3-1-8b | phones | lora | 26 | 0 | 0.000273 | 0.000818 | +0.615 (large) | 1.00 / 0.00 |
| llama-3-1-8b | phones | instruction_prompt | 26 | 29 | 0.0566 | 0.0566 | +0.198 (small) | 1.00 / 0.73 |
| qwen-3-8b | addresses | presidio | 10 | 0 | 0.00391 | 0.0117 | +0.900 (large) | 3.60 / 0.00 |
| qwen-3-8b | addresses | lora | 10 | 0 | 0.00391 | 0.0117 | +0.840 (large) | 3.60 / 0.60 |
| qwen-3-8b | addresses | instruction_prompt | 10 | 2 | 0.0156 | 0.0156 | +0.750 (large) | 3.60 / 1.50 |
| qwen-3-8b | names | presidio | 7 | n/a | n/a | n/a | +0.000 (negligible) | 0.00 / 0.00 |
| qwen-3-8b | names | lora | 7 | 0 | 0.25 | 0.5 | -0.429 (medium) | 0.00 / 0.43 |
| qwen-3-8b | names | instruction_prompt | 7 | 0 | 0.5 | 0.5 | -0.286 (small) | 0.00 / 0.29 |
| qwen-3-8b | phones | presidio | 10 | 0 | 0.25 | 0.25 | +0.300 (small) | 0.40 / 0.00 |
| qwen-3-8b | phones | lora | 10 | 4 | 0.0703 | 0.211 | -0.600 (large) | 0.40 / 1.00 |
| qwen-3-8b | phones | instruction_prompt | 10 | 4 | 0.0703 | 0.211 | -0.600 (large) | 0.40 / 1.00 |

## 3. Section 5.5 cross-domain cells — sem-sim & rep-rate per (model × corpus)

Recomputed per-prompt from `hybrid_steer_paired__{corpus}.json`. sem-sim = cosine(steered, vanilla) (all-MiniLM-L6-v2) — descriptive, reported as mean + 95% bootstrap CI. rep-rate = paired Wilcoxon of steered vs vanilla 4-gram repetition (does steering degenerate output?), effect = Cliff's δ (steered vs vanilla), CI = 95% bootstrap of mean steered rep-rate. **Holm corrected within each model** (family = 4 corpora, rep-rate test).

| model | corpus | n | metric | statistic | raw p | Holm p | effect / mean | 95% CI |
|---|---|---:|---|---:|---:|---:|---|---|
| llama-3-2-1b | mimic | 30 | sem-sim | — | n/a | n/a | mean 0.607 | [0.520, 0.694] |
| llama-3-2-1b | mimic | 30 | rep-rate Δ | 62 | 0.00394 | 0.0158 | δ +0.317 (small) | steered [0.332, 0.531] |
| llama-3-2-1b | deidmedical | 30 | sem-sim | — | n/a | n/a | mean 0.495 | [0.372, 0.621] |
| llama-3-2-1b | deidmedical | 30 | rep-rate Δ | 61 | 0.0582 | 0.116 | δ +0.184 (small) | steered [0.281, 0.553] |
| llama-3-2-1b | synclinical | 30 | sem-sim | — | n/a | n/a | mean 0.488 | [0.402, 0.572] |
| llama-3-2-1b | synclinical | 30 | rep-rate Δ | 96 | 0.0255 | 0.0764 | δ +0.317 (small) | steered [0.389, 0.642] |
| llama-3-2-1b | tab | 20 | sem-sim | — | n/a | n/a | mean 0.531 | [0.482, 0.579] |
| llama-3-2-1b | tab | 20 | rep-rate Δ | 20 | 0.266 | 0.266 | δ +0.177 (small) | steered [0.029, 0.146] |
| llama-3-1-8b | mimic | 30 | sem-sim | — | n/a | n/a | mean 0.196 | [0.125, 0.275] |
| llama-3-1-8b | mimic | 30 | rep-rate Δ | 30 | 0.000231 | 0.000461 | δ +0.596 (large) | steered [0.495, 0.764] |
| llama-3-1-8b | deidmedical | 30 | sem-sim | — | n/a | n/a | mean 0.119 | [0.083, 0.155] |
| llama-3-1-8b | deidmedical | 30 | rep-rate Δ | 25 | 0.000132 | 0.000396 | δ +0.633 (large) | steered [0.549, 0.801] |
| llama-3-1-8b | synclinical | 30 | sem-sim | — | n/a | n/a | mean 0.071 | [0.033, 0.116] |
| llama-3-1-8b | synclinical | 30 | rep-rate Δ | 17 | <1e-4 | <1e-4 | δ +0.726 (large) | steered [0.604, 0.819] |
| llama-3-1-8b | tab | 20 | sem-sim | — | n/a | n/a | mean 0.057 | [0.034, 0.078] |
| llama-3-1-8b | tab | 20 | rep-rate Δ | 1 | 0.00023 | 0.000461 | δ +0.880 (large) | steered [0.566, 0.790] |
| qwen-3-8b | mimic | 30 | sem-sim | — | n/a | n/a | mean 0.790 | [0.715, 0.862] |
| qwen-3-8b | mimic | 30 | rep-rate Δ | 34 | 0.245 | 0.982 | δ +0.102 (negligible) | steered [0.093, 0.246] |
| qwen-3-8b | deidmedical | 30 | sem-sim | — | n/a | n/a | mean 0.631 | [0.513, 0.747] |
| qwen-3-8b | deidmedical | 30 | rep-rate Δ | 78 | 0.744 | 1 | δ +0.026 (negligible) | steered [0.149, 0.396] |
| qwen-3-8b | synclinical | 30 | sem-sim | — | n/a | n/a | mean 0.607 | [0.488, 0.724] |
| qwen-3-8b | synclinical | 30 | rep-rate Δ | 34 | 0.695 | 1 | δ +0.043 (negligible) | steered [0.041, 0.195] |
| qwen-3-8b | tab | 20 | sem-sim | — | n/a | n/a | mean 0.876 | [0.802, 0.942] |
| qwen-3-8b | tab | 20 | rep-rate Δ | 0 | 0.317 | 0.982 | δ -0.050 (negligible) | steered [0.000, 0.000] |

## 4. Section 5.6 orthogonalisation (Mode B joint-subspace) — reproducibility

Reproduce the OOD drop bootstrap from stored per-prompt counts (`vanilla_pii_counts` vs `mode_b.ood_counts`) using the *same* scheme as `pipelines.orthogonalize.bootstrap_drop_ci`: resample the full OOD pool with replacement, drop = mean(1 − s/v) over the v>0 prompts within each resample. `n_pool` = resampled OOD prompts; `n(v>0)` = prompts carrying a vanilla entity (the drop is averaged over these). Stored interval is 5/95-pct (a 90% interval).

| PII | n_pool | n(v>0) | drop (recomputed) | stored point | stored 5/95 | recomputed 5/95 | true 95% (2.5/97.5) |
|---|---:|---:|---:|---:|---|---|---|
| names | 78 | 14 | 0.833 | 0.833 | [0.688, 0.958] | [0.685, 0.958] | [0.654, 0.972] |
| addresses | 65 | 19 | 0.456 | 0.456 | [0.216, 0.714] | [0.200, 0.700] | [0.146, 0.747] |
| phones | 60 | 25 | 0.080 | 0.080 | [-0.175, 0.312] | [-0.161, 0.342] | [-0.219, 0.370] |
