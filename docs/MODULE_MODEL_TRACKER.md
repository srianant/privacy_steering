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
| `pipelines.extract_vectors` | ✅ | ✅ | ❌ | 8B all 4 privacy variants + tone landed 2026-04-29; Qwen3-8B 4 privacy variants extracted 2026-05-02 (in-flight) |
| `pipelines.layer_sweep` (canonical addr+names) | ✅ full matrix | ✅ 5-bucket subset | 🟡 in-flight | 1B 15-bucket matrix complete 2026-05-01; 8B 5-bucket subset complete 2026-05-02 ([`results/llama-3-1-8b/layer_sweep/`](../results/llama-3-1-8b/layer_sweep/) — addresses canonical `pronoun/v0_minimal`, names `multi_pronoun/v1_multipronoun` + `pronoun/v1_rich`, phones `pronoun/v0_minimal` + `synthetic/v2_noisy/pii_fixed`); Qwen3-8B 5-bucket subset in-flight 2026-05-02 (CP4.1 ~17/35 layers done) |
| `pipelines.layer_sweep --pii-types phones` | ✅ full matrix | ✅ subset | 🟡 in-flight | 1B 15 phones-only buckets complete 2026-05-01; 8B phones-only subset complete 2026-05-02 (deployed `pronoun/v0_minimal` + matrix-winner `synthetic/v2_noisy`); Qwen3-8B pending |
| `pipelines.vector_quality_check --mode full` | ✅ method × variant matrix | ❌ | ❌ | 1B 3 methods × 3 variants complete 2026-05-01; 8B + Qwen3 out of subset scope (per [`project_plan/multi_llm_subset_plan_2026-05-01.md`](../project_plan/multi_llm_subset_plan_2026-05-01.md)) |
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | 🟡 skipped | ❌ | 8B P1 step skipped 2026-05-02 because [`config/recipes/llama-3-1-8b.toml`](../config/recipes/llama-3-1-8b.toml) still has `recipe_status = "untested"` for the placeholder hook. Pending: lock candidates from the 5 layer-sweep MDs, then re-run. |
| `pipelines.hybrid_steer` | ✅ deployed | 🟡 placeholder smoke | 🟡 placeholder | 8B P2 smoke ran with placeholder L05 candidate hook 2026-05-02 ([`results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json`](../results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json) — output still has 1 LOCATION + 1 PERSON; placeholder ≠ deployed); needs full 3-hook recipe lock |
| `pipelines.orthogonalize` | ✅ | ❌ | ❌ | 1B-recipe-locked by reference; extending = ~1–2 h/model after vectors land |
| `pipelines.lora_finetune` | ✅ | ❌ shape-mismatch crash | ❌ | 8B P5 baseline loader crashed 2026-05-02: adapter at `baselines/lora_checkpoints/all_pii_pronoun/` is sized for Llama-3.2-1B (d_model=2048) and won't load on Llama-3.1-8B (d_model=4096). Need `lora-finetune --run-training --model llama-3-1-8b` (~30min on H100) before `eval.baselines` can fire. |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ❌ | ❌ | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analyses/tone_corpus_pii_contamination.md`](../results/analyses/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ❌ | ❌ | trivial, ~5 min/model |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.post_steering_eda` | 🟡 code-only (C4 2026-04-29) | ❌ | ❌ | implemented + unit-smoke-tested but no end-to-end run on real JSON yet — needs a matched vanilla/steered hybrid_steer output (existing single-record JSONs are not paired-schema) |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ❌ 404 on Llama-Scope path | 🟡 adapter built | 8B P4 step failed 2026-05-02: all 9 cells got `404 Client Error` on `OpenMOSS-Team/Llama-Scope/.../L{N}R-8x/cfg.json`. The probe.py `_MODEL_REGISTRY` for `llama-3-1-8b` uses `sae_release="fnlp/Llama-Scope"` + `sae_id_fmt="L{layer}R-8x"`, but sae_lens redirects fnlp → OpenMOSS-Team and the actual subdir naming is `l{layer}r_8x` via the registry release `llama_scope_lxr_8x`. Fix: update `_MODEL_REGISTRY`. Qwen3 uses `sae.qwen3_adapter` ([commit e91c5b4](../src/sae/qwen3_adapter.py)). |
| `sae.feature_ablation` | ✅ | ❌ blocked on probe | ❌ blocked on probe | depends on `sae.probe` outputs |
| `sae.umap_atlas` | ✅ 3 variants | ❌ | ❌ | per-model UMAP rerun |
| `sae.disentanglement_figs` | ✅ | ❌ | ❌ | pure plotting on cached probes |
| `audit.register_control` | ✅ | ✅ | ❌ | 8B [`results/llama-3-1-8b/audit/register_control_addresses.md`](../results/llama-3-1-8b/audit/register_control_addresses.md) landed 2026-05-02 |
| `eval.tone_steering` | ✅ | ❌ | ❌ | needs per-model tone vectors |
| `eval.composability` | ✅ | ❌ | ❌ | runs hybrid + tone composability per model |
| `eval.names_rework` | ✅ | ❌ informational | ❌ informational | corpus-comparison conclusion; not load-bearing for transferability |
| `eval.baselines` | ✅ implemented + ran (2026-05-01) | ❌ crashed on LoRA | ❌ | 8B P5 step crashed 2026-05-02 mid-baselines (LoRA shape mismatch — see lora_finetune row); the four other baselines (vanilla / presidio / instruction_prompt / caa_hybrid) didn't get a chance to write the comparison MD because the loader threw before the loop completed. Pending: train 8B LoRA, then re-run. |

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
