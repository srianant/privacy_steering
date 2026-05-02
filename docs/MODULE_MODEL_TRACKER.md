# Module × Model Tracker

Source-of-truth matrix of which pipeline / audit / eval / sae / viz module
has executed against which model alias. Updated whenever a per-model run
lands or a code change retires a 🚫 cell.

**Active aliases** (per [config/model.toml](../config/model.toml)):
`llama-3-2-1b` (default), `llama-3-1-8b`, `qwen-3-8b`.

**Retired aliases:**
- `mistral-7b-v0-3` — de-scoped 2026-04-29 ([committed_criteria.md §E](../audit/committed_criteria.md))

**Legend:** ✅ done · 🟡 partial / placeholder · ❌ not started, in scope · 🚫 out-of-scope by design

---

## Pipelines

| pipeline | 1B | 8B | Qwen3-8B | evidence / blocking |
|---|:---:|:---:|:---:|---|
| `pipelines.extract_vectors` | ✅ | ✅ | ❌ | 8B all 4 privacy variants + tone landed 2026-04-29 |
| `pipelines.layer_sweep` (canonical addr+names) | ✅ full matrix | 🟡 B2 partial | ❌ | 1B 15-bucket matrix (3 methods × 3 variants pii_varying + 3 methods × 2 variants pii_fixed + multi_pronoun) complete 2026-05-01 via [scripts/run_1b_matrix.sh](../scripts/run_1b_matrix.sh) (824 min wall, dual-runner parallelism via [scripts/adaptive_launch.sh](../scripts/adaptive_launch.sh)); 8B [`results/llama-3-1-8b/layer_sweep/canonical.md`](../results/llama-3-1-8b/layer_sweep/canonical.md) — addresses ✅ in-band-clean L05; names ✅ clean but out-of-band L07 |
| `pipelines.layer_sweep --pii-types phones` | ✅ full matrix | 🟡 B2 partial | ❌ | 1B 15 phones-only buckets complete 2026-05-01; 8B [`results/llama-3-1-8b/layer_sweep/phones.md`](../results/llama-3-1-8b/layer_sweep/phones.md) — peak L04 drop=0.402 in-band but unclean; mirrors 1B A3 outcome and motivates SAE path |
| `pipelines.vector_quality_check --mode full` | ✅ method × variant matrix | ❌ | ❌ | 1B 3 methods (pronoun, placeholder, synthetic) × 3 variants (v0/v1/v2) at [`results/llama-3-2-1b/vector_quality_check/full__\{pronoun,placeholder,synthetic\}.md`](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) complete 2026-05-01 |
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | ❌ | ❌ | 8B addresses L05 promoted `untested`→`candidate` in [`config/recipes/llama-3-1-8b.toml`](../config/recipes/llama-3-1-8b.toml) 2026-04-30; Qwen3 still placeholder |
| `pipelines.hybrid_steer` | ✅ deployed | 🟡 candidate | 🟡 placeholder | 8B addresses-only candidate hook; Qwen3 untested L05 placeholder in [`config/recipes/qwen-3-8b.toml`](../config/recipes/qwen-3-8b.toml) |
| `pipelines.orthogonalize` | ✅ | ❌ | ❌ | 1B-recipe-locked by reference; extending = ~1–2 h/model after vectors land |
| `pipelines.lora_finetune` | ✅ | ❌ | ❌ | optional cross-model LoRA |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ❌ | ❌ | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analyses/tone_corpus_pii_contamination.md`](../results/analyses/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ❌ | ❌ | trivial, ~5 min/model |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.post_steering_eda` | 🟡 code-only (C4 2026-04-29) | ❌ | ❌ | implemented + unit-smoke-tested but no end-to-end run on real JSON yet — needs a matched vanilla/steered hybrid_steer output (existing single-record JSONs are not paired-schema) |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ❌ via Llama-Scope | ❌ via adamkarvonen | 8B is sae_lens-drop-in; Qwen3 needs `dictionary_learning` adapter |
| `sae.feature_ablation` | ✅ | ❌ | ❌ | same constraints |
| `sae.umap_atlas` | ✅ 3 variants | ❌ | ❌ | per-model UMAP rerun |
| `sae.disentanglement_figs` | ✅ | ❌ | ❌ | pure plotting on cached probes |
| `audit.register_control` | ✅ | ❌ | ❌ | C2 of multi-LLM batch (2026-04-29) added `--model` flag |
| `eval.tone_steering` | ✅ | ❌ | ❌ | needs per-model tone vectors |
| `eval.composability` | ✅ | ❌ | ❌ | runs hybrid + tone composability per model |
| `eval.names_rework` | ✅ | ❌ informational | ❌ informational | corpus-comparison conclusion; not load-bearing for transferability |
| `eval.baselines` | ✅ implemented (2026-05-01) | ❌ | ❌ | Five-baseline dispatch ([`src/eval/baselines.py`](../src/eval/baselines.py)): vanilla, presidio, instruction_prompt, lora, caa_hybrid. Smoke-tested on 2 prompts × addresses × 3 cheaper baselines; full 30-prompt × 3-PII × 5-baseline run pending. |

## Model-independent modules

These don't load a backbone model — corpus-only audits, structural-property
checks, and pure-plotting figures. Status is binary (executed once or not).

| module | status | notes |
|---|:---:|---|
| `pipelines.eda` | ✅ | corpus-only EDA on contrastive pairs; runs once per corpus version |
| `audit.corpus_audit` | ✅ | A1/A2/A3 — Presidio + spaCy on the contrastive-pair corpora; no transformer involved |
| `audit.pavlick_survival` | ✅ | Pavlick formality structural property; model-agnostic |
| `viz.architecture_diagram`, `viz.vector_viz` | ✅ | pure plotting from cached state |

## Active code changes (Batch A — 2026-04-29)

- **C1** [pipelines/vector_quality_check.py](../src/pipelines/vector_quality_check.py): per-pii-config mode now reads `config/recipes/{alias}.toml` for non-default aliases; uniform baseline derives the per-model 75%-depth layer.
- **C2** [audit/register_control.py](../src/audit/register_control.py): added `--model` flag; result-file path picks up `__{alias}` suffix for non-default; deployed-Hook #1 layer resolved from recipe TOML.
- **C3** [pipelines/steer.py](../src/pipelines/steer.py): implemented as single-hook CLI (was empty stub).
- **C4** [pipelines/post_steering_eda.py](../src/pipelines/post_steering_eda.py): new pipeline for analysing hybrid_steer JSON outputs (length / Presidio / vocab delta).
- **C5** This document; tone caveat in [docs/RESULTS.md §8](RESULTS.md) softened to reflect the queued 8B/Qwen3 runs.

## Llama-3.2-1B post-OOD-refresh re-run (2026-05-01)

After the OOD-pool expansion (`data/contrastive_pairs/{addr,names,phones}/ood/pii_varying_v1_rich.jsonl` grew from 30 → 100 source rows on 2026-04-28), every 1B module that consumes the OOD pool was re-run via [scripts/run_1b_remaining.sh](../scripts/run_1b_remaining.sh):

- Queue A — short / GPU-light, 19 min: sanity_check, register_control, tone_steering, names_rework, composability, sae.umap_atlas (sae/hybrid/embed_tokens), sae.disentanglement_figs.
- Queue B — long / GPU-heavy, 31 min: tone_alpha_sweep, orthogonalize, lora_finetune, sae.probe (15 cells: 12 canonical + 3 specials).
- All 30 jobs landed; numbers in 24 result MDs were refreshed against the new OOD pool. Findings unchanged — addresses L03 still wins, phones still struggle, LoRA still leaks.

Runner-level fixes during the re-run (path drift after the results/ reorg):
- **C7** [config/recipes/llama-3-2-1b.toml](../config/recipes/llama-3-2-1b.toml): `probe_path` updated `results/sae_probe/...` → `results/llama-3-2-1b/sae/probe/...`. Affected `pipelines.hybrid_steer` consumers (composability, orthogonalize).
- **C8** [src/audit/register_control.py](../src/audit/register_control.py): output MD + fig moved to per-alias layout (`results/{alias}/audit/`, `results/figs/{alias}/audit/`).
- **C9** [src/pipelines/sanity_check.py](../src/pipelines/sanity_check.py): added `--corpus-variant` flag (default `v1_rich`) — vector dirs are now variant-suffixed (`pii_varying__pronoun__v1_rich`, not bare `pii_varying__pronoun`).
- **C10** [src/eval/composability.py](../src/eval/composability.py): hook-key dict access made schema-tolerant (recipe hooks now coalesce into compound keys); fig dir + filename de-stale (`figs/step0/composability_matrix_m3.png` → `figs/{alias}/composability_pretone/composability_matrix.png`).

## Runner stability fixes — 2026-04-30

- **C6** [scripts/run_phase_2_1.sh](../scripts/run_phase_2_1.sh) `run()` helper: replaced `/usr/bin/time -p` wrapper with shell-level wall-clock timing. macOS `/usr/bin/time` SIGBUSes when reaping large-RSS python children (~27 GB for Llama-3.1-8B fp16) — confirmed twice (canonical sweep 2026-04-29 PID 29131; phones sweep 2026-04-30 PID 26442). The crash propagated through `set -euo pipefail` and silently killed P1 vqc + the Qwen3-8B alias loop. Patch preserves per-step `elapsed:` reporting and uses `PIPESTATUS[0]` so the python rc — not `tee`'s — drives `set -e`.

## Llama-3.1-8B aggregate verdict (Phase 2.1, 2026-04-30)

Three sweeps complete; verdict **B2 partial across all PII types**:
- addresses: ✅ in-band-clean L05 (15.6% depth, drop=0.655, 3/3 seeds) — only fully-passing PII type
- names: ✅ clean but ❌ out-of-band L07 (21.9% depth, drop=0.855, 2/3 seeds); deep-band hypothesis falsified on **both** 1B and 8B (1B canonical also failed in-band) → see [project_plan/names_divergence_plan.md](../project_plan/names_divergence_plan.md)
- phones: ✅ in-band but ❌ unclean L04 (12.5% depth, drop=0.402, 3/3 seeds); mirrors 1B Phase 1.1 outcome A3 → motivates SAE path

## Compute prerequisites (still to land)

See [project_plan/M3_plan.md](../project_plan/M3_plan.md) §"Multi-LLM Phase 2.1 — Qwen3-8B substitution + re-runs" for the detailed M.1–M.8 catalog.

Immediate runner backlog (resumable via `nohup scripts/run_phase_2_1.sh &`, gates handle skips):
1. **P1 vqc per-pii-config** for `llama-3-1-8b` — addresses-only candidate hook, ~5 min, non-fatal if recipe shape is incomplete.
2. **Qwen3-8B alias loop:** CP1 prefetch (cached), CP2 4 privacy variants (~5 min), CP3 tone (~10 min, fresh), CP4a canonical sweep (36 layers, est. ~7 h), CP4b phones (~2 h), P1 vqc.
