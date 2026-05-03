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
| `pipelines.layer_sweep` (canonical addr+names) | ✅ full matrix | ✅ 5-bucket subset | ✅ 5-bucket subset | 1B 15-bucket matrix complete 2026-05-01; 8B 5-bucket subset complete 2026-05-02 ([`results/llama-3-1-8b/layer_sweep/`](../results/llama-3-1-8b/layer_sweep/)); Qwen3-8B 5-bucket subset complete 2026-05-02 ([`results/qwen-3-8b/layer_sweep/`](../results/qwen-3-8b/layer_sweep/)) — **no Qwen3 cell passes cleanness at α=2.0** (addresses L06 drop=0.253, names L15 drop=0.396, phones L03 drop=0.158). |
| `pipelines.layer_sweep --pii-types phones` | ✅ full matrix | ✅ subset | ✅ subset | 1B 15 phones-only buckets complete 2026-05-01; 8B phones-only subset complete 2026-05-02; Qwen3-8B phones subset complete 2026-05-02. |
| `pipelines.vector_quality_check --mode full` | ✅ method × variant matrix | ❌ | ❌ | 1B 3 methods × 3 variants complete 2026-05-01; 8B + Qwen3 out of subset scope (per [`project_plan/multi_llm_subset_plan_2026-05-01.md`](../project_plan/multi_llm_subset_plan_2026-05-01.md)) |
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | ✅ deployed-recipe | ✅ candidate-recipe | 8B per-pii-config landed 2026-05-02 ([`results/llama-3-1-8b/vector_quality_check/per-pii-config.md`](../results/llama-3-1-8b/vector_quality_check/per-pii-config.md)) — head-to-head: per-PII vs uniform L24 ties on names (drop=0.667), wins on addresses (0.111→0.148) + phones (0.000→0.056). Qwen3-8B per-pii-config landed 2026-05-02 ([`results/qwen-3-8b/vector_quality_check/per-pii-config.md`](../results/qwen-3-8b/vector_quality_check/per-pii-config.md)) — uniform L27 wins on names (0.125→0.000), per-PII wins on addresses (0.000→0.200) + phones (0.000→0.050). Multi-LLM transferability: graceful-degradation by scale + architecture. |
| `pipelines.hybrid_steer` | ✅ deployed | ✅ deployed-recipe | ✅ candidate-recipe | 8B 3-hook deployed-recipe smoke 2026-05-02 ([`results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json`](../results/outputs/llama-3-1-8b/hybrid_steer_smoketest.json)). Qwen3-8B 3-hook candidate-recipe smoke 2026-05-02 ([`results/outputs/qwen-3-8b/hybrid_steer_smoketest.json`](../results/outputs/qwen-3-8b/hybrid_steer_smoketest.json)). |
| `pipelines.orthogonalize` | ✅ | ❌ | ❌ | 1B-recipe-locked by reference; extending = ~1–2 h/model after vectors land |
| `pipelines.lora_finetune` | ✅ | ✅ alias-tagged adapter | ✅ alias-tagged adapter | 8B + Qwen3 LoRA adapters trained 2026-05-02 (Runpod H100, alias-tagged paths `baselines/lora_checkpoints/all_pii_pronoun__{alias}/`). 8B OOD eval: addresses drop=1.000, names 0.500, phones 1.000 ([`results/llama-3-1-8b/eval/lora_baseline.md`](../results/llama-3-1-8b/eval/lora_baseline.md)). Qwen3-8B eval at [`results/qwen-3-8b/eval/lora_baseline.md`](../results/qwen-3-8b/eval/lora_baseline.md). |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ❌ | ❌ | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analyses/tone_corpus_pii_contamination.md`](../results/analyses/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ❌ | ❌ | trivial, ~5 min/model |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.post_steering_eda` | 🟡 code-only (C4 2026-04-29) | ❌ | ❌ | implemented + unit-smoke-tested but no end-to-end run on real JSON yet — needs a matched vanilla/steered hybrid_steer output (existing single-record JSONs are not paired-schema) |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ✅ Llama-Scope (9 cells) | ✅ qwen3_adapter (9 cells) | 8B 9 cells (3 PII × L05/L07/L12) landed 2026-05-02 via `llama_scope_lxr_8x` ([`results/llama-3-1-8b/sae/probe/`](../results/llama-3-1-8b/sae/probe/)). Qwen3-8B 9 cells (3 PII × L09/L18/L27 — only the karvonen-released layers) landed 2026-05-02 via [`sae.qwen3_adapter`](../src/sae/qwen3_adapter.py) ([`results/qwen-3-8b/sae/probe/`](../results/qwen-3-8b/sae/probe/)). |
| `sae.feature_ablation` | ✅ | ❌ blocked on probe | ❌ blocked on probe | depends on `sae.probe` outputs |
| `sae.umap_atlas` | ✅ 3 variants | ❌ | ❌ | per-model UMAP rerun |
| `sae.disentanglement_figs` | ✅ | ❌ | ❌ | pure plotting on cached probes |
| `audit.pii_specificity` | ✅ | 🟡 1/3 (addresses only) | 🟡 1/3 (addresses only) | 8B addresses MD ([`results/llama-3-1-8b/audit/pii_specificity_addresses.md`](../results/llama-3-1-8b/audit/pii_specificity_addresses.md)) verdict AMBIGUOUS — formal-style peak L01, casual-style peak L21, deployed L05 drop≈0.4-0.5 in both styles. Qwen3-8B addresses MD ([`results/qwen-3-8b/audit/pii_specificity_addresses.md`](../results/qwen-3-8b/audit/pii_specificity_addresses.md)) verdict AMBIGUOUS — same pattern. Names + phones audits not run (audit module is addresses-specific by design). |
| `eval.tone_steering` | ✅ | ❌ | ❌ | needs per-model tone vectors |
| `eval.composability` | ✅ | ❌ | ❌ | runs hybrid + tone composability per model |
| `eval.names_rework` | ✅ | ❌ informational | ❌ informational | corpus-comparison conclusion; not load-bearing for transferability |
| `eval.baselines` | ✅ ran (2026-05-01) | ✅ 5-baseline × 3 PII | ✅ 5-baseline × 3 PII | 8B + Qwen3 baselines landed 2026-05-02 ([`results/llama-3-1-8b/eval/baselines.md`](../results/llama-3-1-8b/eval/baselines.md), [`results/qwen-3-8b/eval/baselines.md`](../results/qwen-3-8b/eval/baselines.md)). All five baselines (vanilla / presidio / instruction_prompt / lora / caa_hybrid) populated for both models. **Multi-LLM §4 manuscript table now complete across 1B + 8B + Qwen3.** |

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

## Multi-LLM Phase 2.1 — completion log (2026-05-02)

Both 8B and Qwen3-8B recovery queues completed 2026-05-02 on Runpod H100. All §4 manuscript table cells populated; per-pii-config head-to-head + sae.probe interpretability + LoRA baselines landed for all three models.

**Multi-LLM transferability summary** (from per-pii-config OOD drops):

| PII | 1B per-PII | 8B uniform L24 → per-PII (L05/L07/L02) | Qwen3 uniform L27 → per-PII (L06/L15/L03) |
|---|---|---|---|
| addresses | clean, decisive win | 0.111 → **0.148** | 0.000 → **0.200** |
| names | clean, decisive win | 0.667 → 0.667 (tie) | **0.125** → 0.000 (uniform wins) |
| phones | clean, decisive win | 0.000 → **0.056** | 0.000 → **0.050** |

**Headline finding:** the per-PII recipe shows graceful-degradation by scale + architecture — wins decisively on 1B; small wins on addresses + phones at 8B/Qwen3; **fails on names at 8B+ scale** (8B: tie; Qwen3: uniform actually beats per-PII). Worth a §Limitations/§Discussion treatment.

**Qwen3 cleanness verdict:** zero of five sweep cells passes the cleanness gate (drop ≥ 0.5) at α=2.0 — captured in `config/recipes/qwen-3-8b.toml` as `recipe_status = "candidate"` rather than `"deployed"`.

**Tone A/B caveat:** 8B has only post-fix tone vectors (no `__pre_pii_filter__` baseline). Qwen3-8B has the clean native A/B. Manuscript can cite Qwen3 as the cleanest demonstration of the Presidio-gate impact.

## Remaining backlog (post-recovery)

Optional polishing, not blocking the multi-LLM manuscript spine:

- `pipelines.tone_alpha_sweep` on 8B / Qwen3 — needs per-model tone vectors at higher α; out of subset scope, deferred.
- `pipelines.orthogonalize` on 8B / Qwen3 — extending = ~1–2 h/model.
- `pipelines.pilot_context_length` on 8B / Qwen3 — corpus-design pilot; verifies the 1B conclusion holds at scale.
- `eval.tone_steering` / `eval.composability` on 8B / Qwen3 — paired with tone re-extraction.
- `audit.pii_specificity` for names + phones — current module is addresses-specific by design; extension = ~1–2 h.
- `sae.feature_ablation` on 8B / Qwen3 — depends on `sae.probe` outputs (now landed).
- `sae.umap_atlas` / `sae.disentanglement_figs` on 8B / Qwen3 — pure plotting from cached probes.
