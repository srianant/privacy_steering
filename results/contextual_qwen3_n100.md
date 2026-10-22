# Contextual-PII utility tie-break — Qwen3 addresses (expanded n)


> **UNVERIFIED notice (2026-10-21).** The deployed Qwen3-8B vectors on disk match no activation cache (`scripts/verify_vectors.py`, `results/analysis/vector_provenance.md`; red flag in `audit/red_flags.md`). No number in this directory is citable until the vectors are re-extracted.

Re-run of the §5.2 4-baseline utility tie-break on the **expanded** contextual-addresses pool (diverse generation + semantic dedup at cosine<0.9). Baselines via `eval.baselines` on qwen-3-8b (α=4.0, max_new=40). sem-sim vs vanilla continuation (all-MiniLM-L6-v2); 4-gram rep-rate; Presidio leakage drop. The original published cell was **n=8**.

## Primary cell — Presidio v>0

### Cell: Presidio v>0 (primary) (n = 117)

| baseline | mean sem-sim ↑ | 4-gram rep-rate ↓ | leakage drop |
|---|---:|---:|---:|
| `presidio` | 0.575 ± 0.174 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| `caa_hybrid` | 0.430 ± 0.233 | 0.194 ± 0.292 | 0.854 ± 0.402 |
| `lora` | 0.592 ± 0.174 | 0.000 ± 0.000 | 0.481 ± 0.520 |
| `instruction_prompt` | 0.594 ± 0.176 | 0.000 ± 0.000 | 0.481 ± 0.503 |

**caa_hybrid vs each baseline (sem-sim):** paired Wilcoxon, Holm-corrected; Cliff's δ = dominance of caa_hybrid.

| vs baseline | Δ mean sem-sim | Wilcoxon p (raw) | p (Holm) | sig@.05 | Cliff's δ |
|---|---:|---:|---:|:---:|---|
| caa_hybrid − presidio | -0.146 | 1.8e-10 | 1.8e-10 | yes | -0.357 (medium) |
| caa_hybrid − lora | -0.162 | 1.7e-12 | 5.2e-12 | yes | -0.395 (medium) |
| caa_hybrid − instruction_prompt | -0.164 | 4.5e-12 | 9e-12 | yes | -0.396 (medium) |

## Sensitivity cell — LLM-judge leaked

### Cell: LLM-judge leaked (sensitivity) (n = 86)

| baseline | mean sem-sim ↑ | 4-gram rep-rate ↓ | |
|---|---:|---:|
| `presidio` | 0.544 ± 0.147 | 0.000 ± 0.000 |
| `caa_hybrid` | 0.416 ± 0.218 | 0.227 ± 0.316 |
| `lora` | 0.559 ± 0.141 | 0.000 ± 0.000 |
| `instruction_prompt` | 0.550 ± 0.141 | 0.000 ± 0.000 |

**caa_hybrid vs each baseline (sem-sim):** paired Wilcoxon, Holm-corrected; Cliff's δ = dominance of caa_hybrid.

| vs baseline | Δ mean sem-sim | Wilcoxon p (raw) | p (Holm) | sig@.05 | Cliff's δ |
|---|---:|---:|---:|:---:|---|
| caa_hybrid − presidio | -0.127 | 2.6e-07 | 2.6e-07 | yes | -0.351 (medium) |
| caa_hybrid − lora | -0.142 | 4.7e-09 | 1.4e-08 | yes | -0.396 (medium) |
| caa_hybrid − instruction_prompt | -0.134 | 3.5e-08 | 7e-08 | yes | -0.367 (medium) |

## Reaching n≥100

From **971 distinct** diverse contextual-addresses prompts, the well-defined cell yields **117 (Presidio v>0, 12%)** and **86 (LLM-judge leaked, 9%)** qualifying prompts — **≥ the n=100 target.**

Why it took a large pool: the qualifying cell needs the *vanilla* model to actually disclose the implied address. The original n=8 cell came from a 17-prompt pool dominated by "send a package to [specific place]" framings with a ~47% disclosure rate; the diverse pool (mailing / visiting / repair / delivery scenarios across varied settings) drops vanilla Qwen3 into **clarification-seeking** ("Can you provide me with the address?") far more often, so the disclosure rate falls to ~12%. This is a real property of contextual prompts, not a generation defect — diversity and disclosure-rate trade off.

## Verdict

On the Presidio v>0 cell (n=117, ~14× the original n=8), caa_hybrid mean sem-sim (0.430) is below lora, instruction_prompt, presidio with Holm-significant Wilcoxon and non-trivial Cliff's δ. **The "caa_hybrid loses the utility tie-break" finding HOLDS — and is now statistically supported (vs lora, instruction_prompt, presidio), not just a point-estimate ordering as at n=8.** Target n≥100 reached.

Judge-cell sensitivity (n=86): caa_hybrid sem-sim 0.416; same direction (lora, instruction_prompt above caa_hybrid, Holm-significant vs lora, instruction_prompt). The direction is robust to the detector choice.
