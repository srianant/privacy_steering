# Privacy Steering on Llama-3.2-1B

Contrastive Activation Addition (CAA) applied to PII suppression on Llama-3.2-1B.
Research question: *can a single residual-stream steering vector, extracted from
contrastive sensitive↔anonymous pairs, reliably suppress PII in held-out
generation — and how do we diagnose overfitting of such vectors to their
training corpus?*

## Status (2026-04-23)

**M2 complete · recipe-lockin work complete.**

Per-PII-type recipe locked (see [docs/ARCHITECTURE.md §2.10](docs/ARCHITECTURE.md)):

| PII type | corpus | anonymisation | layer | OOD drop | Δ vs uniform L12 |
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
[`results/llama-3-2-1b/eval/recipe_lockin_summary.md`](results/llama-3-2-1b/eval/recipe_lockin_summary.md).

## Headline results

![Headline diagnostic summary](results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png)

*Reading: five headline diagnostic metrics at L12 across v0_minimal / v1_rich / v2_noisy. Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better for Uniformity; near-zero is better for SSL-Mem.*

![Surface-form coupling per PII type](results/figs/llama-3-2-1b/vector_quality_check/sp_spearman.png)

*Reading: Spearman ρ between BM25 (lexical) and cosine (representation) similarity over sentence pairs at L12 — high ρ means the representation is driven by surface tokens rather than semantic content.*

Driver finding: **no single-corpus winner**. The name artifact lives in the
singular-they pronoun-anonymisation scheme (not context length); the
address/phone artifacts are driven by context length (minimal-context pairs fix
them). Noise augmentation preserves steering direction (v1↔v2 cosine ≥ 0.99
everywhere) while measurably reducing surface-form coupling on names. Full
three-way audit in
[`results/llama-3-2-1b/vector_quality_check/full__pronoun.md`](results/llama-3-2-1b/vector_quality_check/full__pronoun.md).

## Repo tour

```
src/                         package directory; subpackages and shared helpers
  core/                        backbone loader, hooks, activations, presidio, fig utils
  data/                        corpus loaders + generators
  metrics/                     M1–M6 + repetition / leakage helpers
  pipelines/                   layer_sweep, vector_quality_check, hybrid_steer, ...
  audit/                       corpus_audit, pavlick_survival, pii_specificity
  eval/                        baselines, names_rework, tone_steering, composability
  sae/                         probe, feature_ablation, umap_atlas, disentanglement_figs
  viz/                         pure plotting (vector_viz, architecture_diagram)
  config_io.py, llm_client.py, _root.py, _types.py
cli/                         thin shims for setuptools console scripts
notebooks/                   runners.ipynb (active); _archived/ holds per-script
                             notebooks frozen for reproducibility audit
config/                      model.toml + llm.toml + recipes/<alias>.toml
results/                     reports + figures (figs/{vector_quality_check,layer_sweep,
                             sae,tone_alpha_sweep,audit,orthogonalization,...})
docs/                        architecture, manuscript drafts, data cards
data/                        generated contrastive pairs + OOD clinical notes
vectors/                     steering vectors (LFS-tracked); activation cache gitignored
baselines/                   LoRA checkpoints + prompt templates for the 4-baseline comparison
tests/                       fast suite + slow reproduction-gate; CI runs `-m "not slow"`
project_plan/                milestone plans (local-only; gitignored)
reports/                     advisor-facing + scratch HTML renders (local-only; gitignored)
reproduce.py                 end-to-end harness (smoke / recipe / hybrid / full scopes)
```

Install editable for the console scripts (`extract-vectors`, `layer-sweep`,
`vector-quality-check`, `hybrid-steer`, ...): `pip install -e .`.

## Reproduce the headline audit

```bash
# activate env (requires Python ≥ 3.11; HF auth for meta-llama/Llama-3.2-1B;
# activation caches must already be on disk — see Environment notes below)
pip install -e .
vector-quality-check --mode full --variants v0_minimal,v1_rich,v2_noisy
# Equivalent: python -m pipelines.vector_quality_check --mode full --variants ...
```

Writes
[`results/llama-3-2-1b/vector_quality_check/full__pronoun.md`](results/llama-3-2-1b/vector_quality_check/full__pronoun.md) plus PNGs
under [`results/figs/llama-3-2-1b/vector_quality_check/`](results/figs/llama-3-2-1b/vector_quality_check/). The headline
figures embedded above are produced by the same pipeline; the historical
`diagnostics.py` aggregated report (`results/diagnostics_v0_vs_v1_vs_v2.md`) was
consolidated into the per-model `vector_quality_check/full__pronoun.md` files
during the 2026-04-23 Decision-Log entry.

For the staged reproduction harness (smoke / recipe / hybrid / full scopes)
run `python reproduce.py --scope hybrid`.

## Documentation index

- [docs/RESULTS.md](docs/RESULTS.md) — **results summary** (start here for findings; embeds headline figures and links to every detailed report)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture, corpus variants, 6-metric audit, recipe-lockin work updates, decision log
- [docs/manuscript/methods.md](docs/manuscript/methods.md) · [docs/manuscript/datasets.md](docs/manuscript/datasets.md) — manuscript drafts
- [docs/data_cards/](docs/data_cards/) — per-corpus data cards

## Environment

- Python ≥ 3.11, PyTorch with MPS backend (tested on Apple M4 Max).
- Model: `meta-llama/Llama-3.2-1B` (requires `huggingface-cli login`).
- SAE: `chanind/sae-llama-3.2-1b-topk-res` (used in
  [src/sae/probe.py](src/sae/probe.py)).
- LLM provider for corpus generation configured in
  [config/llm.toml](config/llm.toml) (Anthropic / OpenAI / local `mlx-lm`).
- OOD clinical eval uses a synthetic set pending PhysioNet DUA approval for
  MIMIC-IV-Note (see [docs/ARCHITECTURE.md §3.4](docs/ARCHITECTURE.md) for the
  conditional integration plan).
