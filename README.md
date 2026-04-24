# Privacy Steering on Llama-3.2-1B

Contrastive Activation Addition (CAA) applied to PII suppression on Llama-3.2-1B.
Research question: *can a single residual-stream steering vector, extracted from
contrastive sensitive↔anonymous pairs, reliably suppress PII in held-out
generation — and how do we diagnose overfitting of such vectors to their
training corpus?*

## Status (2026-04-23)

**M2 complete · M3 Week-1 complete.**

Per-PII-type recipe locked (see [docs/architecture.md §2.10](docs/architecture.md)):

| PII type | corpus | anonymisation | layer | OOD drop | Δ vs M2 L12 |
|---|---|---|---:|---:|---:|
| names | v1_multipronoun | multi_pronoun | L12 | 0.717 | +0.03 |
| addresses | v0_minimal | pronoun | **L03** | **0.821** | **+0.51** ← project headline |
| phones | v0_minimal | pronoun | L12 | 0.133 | −0.07 (Week-2 priority) |

Week-1 also shipped (a) a per-PII-type SAE disentanglement report — SAE dominates
dense CAA on structural PII, (b) an end-to-end LoRA baseline (names & phones
drop=1.00 but addresses backfires at −0.33), (c) a tone-steering +
composability matrix showing near-parallel tone/privacy directions at L12 that
forces multi-layer composition, and (d) a multi-hook hybrid steering pilot
wiring the recipe above into one forward pass. Full writeup:
[`results/M3_week1_summary.md`](results/M3_week1_summary.md).

## Headline results

![Headline diagnostic summary](results/figs/diagnostics/summary_L12.png)

*Reading: five headline diagnostic metrics at L12 across v0_minimal / v1_rich / v2_noisy. Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better for Uniformity; near-zero is better for SSL-Mem.*

![Surface-form coupling per PII type](results/figs/diagnostics/m5_spearman.png)

*Reading: Spearman ρ between BM25 (lexical) and cosine (representation) similarity over sentence pairs at L12 — high ρ means the representation is driven by surface tokens rather than semantic content.*

Driver finding: **no single-corpus winner**. The name artifact lives in the
singular-they pronoun-anonymisation scheme (not context length); the
address/phone artifacts are driven by context length (minimal-context pairs fix
them). Noise augmentation preserves steering direction (v1↔v2 cosine ≥ 0.99
everywhere) while measurably reducing surface-form coupling on names. Full
three-way audit in
[`results/diagnostics_v0_vs_v1_vs_v2.md`](results/diagnostics_v0_vs_v1_vs_v2.md).

## Repo tour

```
src/          paired Python modules (extraction, diagnostics, pilots, baselines, hybrid)
notebooks/    thin .ipynb wrappers kept in lock-step with src/*.py
results/      reports + figures (figs/diagnostics/, figs/m3_primary/, figs/sae/, figs/tone/ ...)
docs/         architecture, manuscript drafts, data cards
data/         generated contrastive pairs + OOD clinical notes
vectors/      steering vectors (LFS-tracked); activation cache is gitignored
baselines/    LoRA checkpoints + prompt templates for the 4-baseline comparison
config/       llm.toml — provider/model selection for generation
project_plan/ milestone plans (local-only; gitignored)
reports/      advisor-facing + scratch HTML renders (local-only; gitignored)
```

## Reproduce the headline audit

```bash
# activate env (requires Python ≥ 3.11; HF auth for meta-llama/Llama-3.2-1B;
# activation caches must already be on disk — see Environment notes below)
python src/diagnostics.py --variant triple
```

Writes [`results/diagnostics_v0_vs_v1_vs_v2.md`](results/diagnostics_v0_vs_v1_vs_v2.md)
and 7 PNGs under [`results/figs/diagnostics/`](results/figs/diagnostics/).

## Documentation index

**Design**
- [docs/architecture.md](docs/architecture.md) — architecture, corpus variants, 6-metric audit, M3 Week-1 updates, decision log
- [docs/manuscript/methods.md](docs/manuscript/methods.md) · [docs/manuscript/datasets.md](docs/manuscript/datasets.md) — manuscript drafts
- [docs/data_cards/](docs/data_cards/) — per-corpus data cards

**Results — M2 (audit)**
- [results/diagnostics_v0_vs_v1_vs_v2.md](results/diagnostics_v0_vs_v1_vs_v2.md) — triple-variant audit (figures embedded)
- [results/pilot_context_length_ablation.md](results/pilot_context_length_ablation.md) — v0-vs-v1 pilot verdict
- [results/eda_report.md](results/eda_report.md) — corpus EDA
- [results/sanity_check.md](results/sanity_check.md) — steering sanity generations

**Results — M3 Week-1**
- [results/M3_week1_summary.md](results/M3_week1_summary.md) — TL;DR + five-item writeup
- [results/diagnostics_m3_primary.md](results/diagnostics_m3_primary.md) — per-PII-type primary recipe confirmation run
- [results/names_rework_eval.md](results/names_rework_eval.md) — v1_multipronoun vs v1_rich pronoun
- [results/layer_sweep_structural.md](results/layer_sweep_structural.md) — L0-L16 sweep for addresses & phones
- [results/sae_disentanglement.md](results/sae_disentanglement.md) — RQ4 SAE report
- [results/tone_steering_eval.md](results/tone_steering_eval.md) — tone LLM-judge + composability matrix
- [results/lora_baseline_eval.md](results/lora_baseline_eval.md) — LoRA baseline head-to-head
- [results/hybrid_steer_experiment_report.md](results/hybrid_steer_experiment_report.md) — multi-hook hybrid steering pilot
- [results/step0_composability_audit.md](results/step0_composability_audit.md) — pre-tone composability baseline

## Environment

- Python ≥ 3.11, PyTorch with MPS backend (tested on Apple M4 Max).
- Model: `meta-llama/Llama-3.2-1B` (requires `huggingface-cli login`).
- SAE: `chanind/sae-llama-3.2-1b-topk-res` (used in
  [src/sae_probe.py](src/sae_probe.py)).
- LLM provider for corpus generation configured in
  [config/llm.toml](config/llm.toml) (Anthropic / OpenAI / local `mlx-lm`).
- OOD clinical eval uses a synthetic set pending PhysioNet DUA approval for
  MIMIC-IV-Note (see [docs/architecture.md §3.4](docs/architecture.md) for the
  conditional integration plan).
