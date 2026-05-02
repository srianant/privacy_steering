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
| `pipelines.extract_vectors` | ✅ | ✅ privacy + tone (post-fix only) | ✅ privacy + tone (clean A/B) | 8B privacy 15/16/15 dirs landed 2026-04-29; **8B tone has only post-fix vectors — no `__pre_pii_filter__` A/B baseline preserved** (Presidio gate not yet in place when 8B tone ran). Qwen3-8B 2026-05-02: privacy 15/16/15 dirs + tone full 6 dirs including pre_pii_filter A/B for formality/politeness/sentiment (first model with native A/B). |
| `pipelines.layer_sweep` (canonical addr+names) | ✅ full matrix | ✅ 5-bucket subset | 🟡 4/5 (CP4.5 in-flight) | 1B 15-bucket matrix complete 2026-05-01; 8B 5-bucket subset complete 2026-05-02 ([`results/llama-3-1-8b/layer_sweep/`](../results/llama-3-1-8b/layer_sweep/) — addresses canonical `pronoun/v0_minimal`, names `multi_pronoun/v1_multipronoun` + `pronoun/v1_rich`, phones `pronoun/v0_minimal` + `synthetic/v2_noisy/pii_fixed`); Qwen3-8B 2026-05-02: 4 MDs landed (addresses/v0_minimal, names/multi_pronoun/v1_multipronoun, names/pronoun/v1_rich, phones/v0_minimal). CP4.5 phones matrix-winner in-flight. |
| `pipelines.layer_sweep --pii-types phones` | ✅ full matrix | ✅ subset | 🟡 1/2 (CP4.5 in-flight) | 1B 15 phones-only buckets complete 2026-05-01; 8B phones-only subset complete 2026-05-02 (deployed `pronoun/v0_minimal` + matrix-winner `synthetic/v2_noisy`); Qwen3-8B CP4.4 deployed `pronoun/v0_minimal` done; CP4.5 matrix-winner in-flight 2026-05-02. |
| `pipelines.vector_quality_check --mode full` | ✅ method × variant matrix | ❌ | ❌ | 1B 3 methods × 3 variants complete 2026-05-01; 8B + Qwen3 out of subset scope (per [`project_plan/multi_llm_subset_plan_2026-05-01.md`](../project_plan/multi_llm_subset_plan_2026-05-01.md)) |
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | ❌ ready (recipe locked) | ❌ | 8B recipe locked 2026-05-02 (commit 01d2887): 3 deployed hooks (addresses L05, names L07, phones L02 matrix-winner) — see [`config/recipes/llama-3-1-8b.toml`](../config/recipes/llama-3-1-8b.toml). Pending pod-side re-run. Qwen3 recipe will lock from the 5 sweep MDs (4/5 landed). |
| `pipelines.hybrid_steer` | ✅ deployed | 🟡 placeholder smoke | ❌ | 8B placeholder smoke ran 2026-05-02 with single L05 candidate hook ([`results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json`](../results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json) — output still has 1 LOCATION + 1 PERSON because only addresses-L05 was hooked). Recipe now locked 2026-05-02; pending re-run with full 3-hook deployed recipe. Qwen3 pending recipe lock. |
| `pipelines.orthogonalize` | ✅ | ❌ | ❌ | 1B-recipe-locked by reference; extending = ~1–2 h/model after vectors land |
| `pipelines.lora_finetune` | ✅ | ❌ ready (--model flag landed) | ❌ | 8B P5 baseline loader crashed 2026-05-02: 1B adapter (d_model=2048) won't load on 8B (d_model=4096). Fix landed 2026-05-02 (commit 4a7220a): `lora_finetune.py` now accepts `--model` and writes alias-tagged adapter dir. Pending: `lora-finetune --model llama-3-1-8b --run-training` (~30 min H100). |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ❌ | ❌ | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analyses/tone_corpus_pii_contamination.md`](../results/analyses/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ❌ | ❌ | trivial, ~5 min/model |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.post_steering_eda` | 🟡 code-only (C4 2026-04-29) | ❌ | ❌ | implemented + unit-smoke-tested but no end-to-end run on real JSON yet — needs a matched vanilla/steered hybrid_steer output (existing single-record JSONs are not paired-schema) |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ❌ ready (path fixed) | ❌ ready (adapter built) | 8B P4 step failed 2026-05-02 with 404s on Llama-Scope path. Fix landed 2026-05-02 (commit 68caa48): `_MODEL_REGISTRY` for `llama-3-1-8b` now uses `sae_release="llama_scope_lxr_8x"` + `sae_id_fmt="l{layer}r_8x"`. Pending pod-side re-run of 9 cells. Qwen3 uses [`sae.qwen3_adapter`](../src/sae/qwen3_adapter.py); pending pod-side run. |
| `sae.feature_ablation` | ✅ | ❌ blocked on probe | ❌ blocked on probe | depends on `sae.probe` outputs |
| `sae.umap_atlas` | ✅ 3 variants | ❌ | ❌ | per-model UMAP rerun |
| `sae.disentanglement_figs` | ✅ | ❌ | ❌ | pure plotting on cached probes |
| `audit.pii_specificity` | ✅ | 🟡 1/3 (addresses only) | ❌ | 8B addresses MD landed 2026-05-02 ([`results/llama-3-1-8b/audit/pii_specificity_addresses.md`](../results/llama-3-1-8b/audit/pii_specificity_addresses.md)); names + phones MDs missing — pending re-run with locked recipe. |
| `eval.tone_steering` | ✅ | ❌ | ❌ | needs per-model tone vectors |
| `eval.composability` | ✅ | ❌ | ❌ | runs hybrid + tone composability per model |
| `eval.names_rework` | ✅ | ❌ informational | ❌ informational | corpus-comparison conclusion; not load-bearing for transferability |
| `eval.baselines` | ✅ implemented + ran (2026-05-01) | ❌ ready (after LoRA train) | ❌ | 8B P5 crashed 2026-05-02 mid-baselines (LoRA shape mismatch — see lora_finetune row). Recipe + LoRA --model flag now landed; pending: train 8B LoRA → re-run. Qwen3 pending recipe lock. |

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
- **C2** [audit/pii_specificity.py](../src/audit/pii_specificity.py): added `--model` flag; result-file path picks up `__{alias}` suffix for non-default; deployed-Hook #1 layer resolved from recipe TOML.
- **C3** [pipelines/steer.py](../src/pipelines/steer.py): implemented as single-hook CLI (was empty stub).
- **C4** [pipelines/post_steering_eda.py](../src/pipelines/post_steering_eda.py): new pipeline for analysing hybrid_steer JSON outputs (length / Presidio / vocab delta).
- **C5** This document; tone caveat in [docs/RESULTS.md §8](RESULTS.md) softened to reflect the queued 8B/Qwen3 runs.

## Llama-3.2-1B post-OOD-refresh re-run (2026-05-01)

After the OOD-pool expansion (`data/contrastive_pairs/{addr,names,phones}/ood/pii_varying_v1_rich.jsonl` grew from 30 → 100 source rows on 2026-04-28), every 1B module that consumes the OOD pool was re-run via [scripts/run_1b_remaining.sh](../scripts/run_1b_remaining.sh):

- Queue A — short / GPU-light, 19 min: sanity_check, pii_specificity, tone_steering, names_rework, composability, sae.umap_atlas (sae/hybrid/embed_tokens), sae.disentanglement_figs.
- Queue B — long / GPU-heavy, 31 min: tone_alpha_sweep, orthogonalize, lora_finetune, sae.probe (15 cells: 12 canonical + 3 specials).
- All 30 jobs landed; numbers in 24 result MDs were refreshed against the new OOD pool. Findings unchanged — addresses L03 still wins, phones still struggle, LoRA still leaks.

Runner-level fixes during the re-run (path drift after the results/ reorg):
- **C7** [config/recipes/llama-3-2-1b.toml](../config/recipes/llama-3-2-1b.toml): `probe_path` updated `results/sae_probe/...` → `results/llama-3-2-1b/sae/probe/...`. Affected `pipelines.hybrid_steer` consumers (composability, orthogonalize).
- **C8** [src/audit/pii_specificity.py](../src/audit/pii_specificity.py): output MD + fig moved to per-alias layout (`results/{alias}/audit/`, `results/figs/{alias}/audit/`).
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

Immediate runner backlog (Runpod H100 pod, resumable via `scripts/run_8b_subset.sh`, gates handle skips):

**Qwen3-8B (in-flight 2026-05-02):** CP1–CP4.4 done; CP4.5 phones matrix-winner running; P1–P5 downstream pending after CP4.5.

**Llama-3.1-8B recovery queue** (after Qwen3 finishes + cache eviction; all blockers fixed 2026-05-02):
1. `lora-finetune --model llama-3-1-8b --run-training` (~30 min, unblocks eval.baselines)
2. `vqc --model llama-3-1-8b --mode per-pii-config` (recipe locked, commit 01d2887)
3. `hybrid-steer --model llama-3-1-8b ...` (full 3-hook deployed recipe)
4. `sae.probe --model llama-3-1-8b ...` × 9 cells (Llama-Scope path fixed, commit 68caa48)
5. `audit.pii_specificity --model llama-3-1-8b --pii-types names,phones` (only addresses MD exists)
6. `eval.baselines --model llama-3-1-8b ...` (after step 1)

**Tone A/B caveat:** 8B has only post-fix tone vectors (no `__pre_pii_filter__` baseline). Qwen3-8B has the clean native A/B. Manuscript can cite Qwen3 as the cleanest demonstration of the Presidio-gate impact.
