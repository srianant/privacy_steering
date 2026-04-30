# Module × Model Tracker

Source-of-truth matrix of which pipeline / audit / eval / sae / viz module
has executed against which model alias. Updated whenever a per-model run
lands or a code change retires a 🚫 cell.

**Active aliases** (per [config/model.toml](../config/model.toml)):
`llama-3-2-1b` (default), `llama-3-1-8b`, `qwen-3-8b`.

**Retired aliases:**
- `mistral-7b-v0-3` — de-scoped 2026-04-29 ([committed_criteria.md §E](../audit/committed_criteria.md))
- `qwen-2-5-7b` — superseded by `qwen-3-8b` 2026-04-29 ([committed_criteria.md §F](../audit/committed_criteria.md))

**Legend:** ✅ done · 🟡 partial / placeholder · ❌ not started, in scope · 🚫 out-of-scope by design

---

## Pipelines

| pipeline | 1B | 8B | Qwen3-8B | evidence / blocking |
|---|:---:|:---:|:---:|---|
| `pipelines.extract_vectors` | ✅ | ❌ | ❌ | 1B vectors at legacy un-suffixed paths; 8B + Qwen3 pending Phase 2.1 |
| `pipelines.layer_sweep` (canonical addr+names) | ✅ | ❌ | ❌ | [`results/layer_sweep__llama-3-2-1b.md`](../results/layer_sweep__llama-3-2-1b.md) |
| `pipelines.layer_sweep --pii-types phones` | ✅ | ❌ | ❌ | 1B outcome A3 in [`results/layer_sweep__llama-3-2-1b__phones.md`](../results/layer_sweep__llama-3-2-1b__phones.md) |
| `pipelines.vector_quality_check --mode full` | ✅ historical | ❌ | ❌ | 1B has historical [`results/diagnostics_v0_vs_v1_vs_v2.md`](../results/diagnostics_v0_vs_v1_vs_v2.md) |
| `pipelines.vector_quality_check --mode m3-recipe` | ✅ | ❌ | ❌ | C1 of multi-LLM batch (2026-04-29) made it alias-aware; 8B/Qwen3 need recipe TOMLs from the layer sweeps first |
| `pipelines.hybrid_steer` | ✅ deployed | ❌ | 🟡 placeholder | Qwen3-8B: untested L05 placeholder hook in [`config/recipes/qwen-3-8b.toml`](../config/recipes/qwen-3-8b.toml) |
| `pipelines.orthogonalize` | ✅ | ❌ | ❌ | 1B-recipe-locked by reference; extending = ~1–2 h/model after vectors land |
| `pipelines.lora_finetune` | ✅ | ❌ | ❌ | optional cross-model LoRA |
| `pipelines.tone_alpha_sweep` | ✅ outcome FAIL | ❌ | ❌ | scope re-opened 2026-04-29 — testing whether 1B FAIL is model-scale or corpus-ceiling. Needs per-model tone-vector extraction first. |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ❌ | ❌ | trivial, ~5 min/model |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.eda` | ✅ | n/a | n/a | corpus-only — model-independent by design |
| `pipelines.post_steering_eda` | ✅ implemented (C4 2026-04-29) | ❌ | ❌ | runs on hybrid_steer JSON outputs |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ❌ via Llama-Scope | ❌ via adamkarvonen | 8B is sae_lens-drop-in; Qwen3 needs `dictionary_learning` adapter |
| `sae.feature_ablation` | ✅ | ❌ | ❌ | same constraints |
| `sae.umap_atlas` | ✅ 3 variants | ❌ | ❌ | per-model UMAP rerun |
| `sae.disentanglement_figs` | ✅ | ❌ | ❌ | pure plotting on cached probes |
| `audit.corpus_audit` | ✅ | 🚫 corpus-only | 🚫 corpus-only | A1/A2/A3 are Presidio + spaCy on the corpora; no transformer involved |
| `audit.pavlick_survival` | ✅ | 🚫 | 🚫 | Pavlick structural property; model-agnostic |
| `audit.register_control` | ✅ | ❌ | ❌ | C2 of multi-LLM batch (2026-04-29) added `--model` flag |
| `eval.tone_steering` | ✅ | ❌ | ❌ | needs per-model tone vectors |
| `eval.composability` | ✅ | ❌ | ❌ | runs hybrid + tone composability per model |
| `eval.names_rework` | ✅ | ❌ informational | ❌ informational | corpus-comparison conclusion; not load-bearing for transferability |
| `eval.baselines` | ✅ | ❌ | ❌ | LoRA + Presidio + prompt + steer per model |
| `viz.architecture_diagram`, `viz.vector_viz` | ✅ | n/a | n/a | pure plotting, model-independent |

## Active code changes (Batch A — 2026-04-29)

- **C1** [pipelines/vector_quality_check.py](../src/pipelines/vector_quality_check.py): m3-recipe mode now reads `config/recipes/{alias}.toml` for non-default aliases; M2 baseline derives the per-model 75%-depth layer.
- **C2** [audit/register_control.py](../src/audit/register_control.py): added `--model` flag; result-file path picks up `__{alias}` suffix for non-default; deployed-Hook #1 layer resolved from recipe TOML.
- **C3** [pipelines/steer.py](../src/pipelines/steer.py): implemented as single-hook CLI (was empty stub).
- **C4** [pipelines/post_steering_eda.py](../src/pipelines/post_steering_eda.py): new pipeline for analysing hybrid_steer JSON outputs (length / Presidio / vocab delta).
- **C5** This document; tone caveat in [docs/RESULTS.md §8](RESULTS.md) softened to reflect the queued 8B/Qwen3 runs.

## Compute prerequisites (still to land)

See [project_plan/M3_plan.md](../project_plan/M3_plan.md) §"Multi-LLM Phase 2.1 — Qwen3-8B substitution + re-runs" for detailed M.1–M.8 catalog.
