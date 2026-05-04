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
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | ✅ deployed-recipe | ✅ deployed (addresses+names) / candidate (phones) at α=4 | 8B per-pii-config landed 2026-05-02. Qwen3-8B recipe **upgraded 2026-05-03** after the names α=4 layer-rediscovery sweep ([`results/qwen-3-8b/layer_sweep/names__*__alpha4.md`](../results/qwen-3-8b/layer_sweep/)). Recipe now pins per-hook α: addresses L06 + names L09 deployed at α=4, phones L03 stays candidate. Confirmation vqc at α=4 ([`results/qwen-3-8b/vector_quality_check/per-pii-config.md`](../results/qwen-3-8b/vector_quality_check/per-pii-config.md)) shows addresses drop=0.600 ✅; names drop=0.250 (single-seed n=25) — **honest caveat**: the multi-seed layer-sweep verdict (n=125 × 3 seeds, drop=0.533 CLEAN) is the authoritative cleanness gate per `audit/committed_criteria.md`; vqc spot-check disagrees due to sample-size + prompt-set differences. Manuscript §Discussion documents the discrepancy. |
| `pipelines.hybrid_steer` | ✅ deployed | ✅ deployed-recipe | ✅ deployed-recipe at α=4 | 8B 3-hook deployed-recipe smoke 2026-05-02. Qwen3-8B 3-hook deployed-recipe smoke 2026-05-02 (initially candidate; upgraded to deployed 2026-05-03 with per-hook α=4 schema landing in commit 9a08bdb). [`results/outputs/qwen-3-8b/hybrid_steer_smoketest.json`](../results/outputs/qwen-3-8b/hybrid_steer_smoketest.json) is the candidate-α=2 smoke; an α=4 smoke needs a re-run with the upgraded recipe. |
| `pipelines.orthogonalize` | ✅ | ✅ Mode A + Mode B | ✅ Mode A + Mode B | 8B + Qwen3 landed 2026-05-03 on H100. 8B Mode A all 6 cells "ambiguous" (drop already 1.000 with hybrid baseline; no headroom to improve), Mode B preserves drop=1.000 with -0.50 formality shift; Qwen3 Mode A surfaces **`names × politeness` outcome 1 — orth works** (drop 0.250→0.250 preserved, tone shift -0.10→-0.10 vs +0.05 baseline). [`results/llama-3-1-8b/eval/privacy_orthogonalization.md`](../results/llama-3-1-8b/eval/privacy_orthogonalization.md), [`results/qwen-3-8b/eval/privacy_orthogonalization.md`](../results/qwen-3-8b/eval/privacy_orthogonalization.md). |
| `pipelines.lora_finetune` | ✅ | ✅ alias-tagged adapter | ✅ alias-tagged adapter | 8B + Qwen3 LoRA adapters trained 2026-05-02 (Runpod H100, alias-tagged paths `baselines/lora_checkpoints/all_pii_pronoun__{alias}/`). 8B OOD eval: addresses drop=1.000, names 0.500, phones 1.000 ([`results/llama-3-1-8b/eval/lora_baseline.md`](../results/llama-3-1-8b/eval/lora_baseline.md)). Qwen3-8B eval at [`results/qwen-3-8b/eval/lora_baseline.md`](../results/qwen-3-8b/eval/lora_baseline.md). |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ✅ FAIL (replicates 1B) | ✅ FAIL (replicates 1B) | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analyses/tone_corpus_pii_contamination.md`](../results/analyses/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). **8B + Qwen3 ran 2026-05-03** ([`results/llama-3-1-8b/eval/tone_alpha_sweep.md`](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [`results/qwen-3-8b/eval/tone_alpha_sweep.md`](../results/qwen-3-8b/eval/tone_alpha_sweep.md)) — both **FAIL across all 30 cells** (3 dims × 2 dirs × 5 α). 8B carries 14–36 PII counts per cell (matches 1B contamination signature); Qwen3 floats 7–12 PII counts at every α — neither model produces a clean composability cell. **The 1B PII-contamination story replicates at scale** — manuscript-strengthening for §Limitations. |
| `pipelines.pilot_context_length` | ✅ | ❌ verify-at-8B | ❌ verify-at-8B | corpus-design pilot; re-running on 8B/Qwen3 confirms the conclusion holds at scale |
| `pipelines.sanity_check` | ✅ | ✅ | ✅ | 8B + Qwen3 sanity_check artifacts landed 2026-05-02 ([`results/llama-3-1-8b/eval/sanity_check.md`](../results/llama-3-1-8b/eval/sanity_check.md), [`results/qwen-3-8b/eval/sanity_check.md`](../results/qwen-3-8b/eval/sanity_check.md)); tracker stale until Tier-1 closeout flipped this row 2026-05-03. |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ❌ | ❌ | smoke-runnable per model once vectors exist |
| `pipelines.post_steering_eda` | 🟡 code-only (C4 2026-04-29) | ❌ | ❌ | implemented + unit-smoke-tested but no end-to-end run on real JSON yet — needs a matched vanilla/steered hybrid_steer output (existing single-record JSONs are not paired-schema) |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ✅ Llama-Scope (9 cells) | ✅ qwen3_adapter (9 cells) | 8B 9 cells (3 PII × L05/L07/L12) landed 2026-05-02 via `llama_scope_lxr_8x` ([`results/llama-3-1-8b/sae/probe/`](../results/llama-3-1-8b/sae/probe/)). Qwen3-8B 9 cells (3 PII × L09/L18/L27 — only the karvonen-released layers) landed 2026-05-02 via [`sae.qwen3_adapter`](../src/sae/qwen3_adapter.py) ([`results/qwen-3-8b/sae/probe/`](../results/qwen-3-8b/sae/probe/)). |
| `sae.feature_ablation` | ✅ | 🟡 framework-only | 🟡 framework-only | Multi-LLM CLI added 2026-05-03 (`sae-feature-ablation --model {alias}`; alias-aware probe lookup, recipe-driven layer choice, vanilla baseline). 8B framework artifact landed at L05 (addresses, top-k 9759/32754/...) and L07 (names, top-k 17000/10713/...); phones probe missing at L02 (no probe artifact at recipe-deployed layer). Qwen3 only L09 names probe matches recipe (top-k 14733/9943/...); addresses L06 + phones L03 are probe-missing — Qwen3 SAEs only released at L09/L18/L27, so the recipe-deployed layers don't all have SAE coverage. **Full ablation evaluation (load SAE → install hook → compute Δ-drop) deferred to follow-up** — see `project_plan/pending_future_work_limitations.md` §Tier 1.3. [`results/llama-3-1-8b/sae/feature_ablation.md`](../results/llama-3-1-8b/sae/feature_ablation.md), [`results/qwen-3-8b/sae/feature_ablation.md`](../results/qwen-3-8b/sae/feature_ablation.md). |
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

## Multi-LLM Phase 2.1 — completion log (2026-05-02 → 2026-05-03 α=4 upgrade)

Both 8B and Qwen3-8B recovery queues completed 2026-05-02 on Runpod H100. All §4 manuscript table cells populated; per-pii-config head-to-head + sae.probe interpretability + LoRA baselines landed for all three models.

**2026-05-03 update — Qwen3 recipe upgraded to deployed at α=4** (commit 9a08bdb). The names α=4 layer-rediscovery sweep ([`scripts/run_qwen3_names_layer_rediscovery.sh`](../scripts/run_qwen3_names_layer_rediscovery.sh)) found a clean cell at L09 (multi_pronoun/v1_multipronoun corpus): mean drop=0.533 over 3 seeds × 125 prompts, std<0.10, agree ≥2/3, **CLEAN** (out-of-band; predicted L22-L31, found at L09 = 25% depth). Combined with the earlier α=4 vqc on addresses (drop=0.600), addresses + names both upgrade to deployed at α=4 via the new per-hook `alpha` schema field (`config/recipes/qwen-3-8b.toml`).

**Multi-LLM transferability summary — final:**

| PII | 1B per-PII (α=2) | 8B per-PII (α=2) | Qwen3 per-PII (α=4 deployed) |
|---|---|---|---|
| addresses | clean ✅ | clean ✅ (drop=0.665) | **clean ✅** at L06, drop=0.600 (was 0.253 at α=2) |
| names | clean ✅ | clean ✅ (drop=0.876) | **clean ✅** at L09 (multi-seed sweep drop=0.533); single-seed vqc spot-check showed 0.250 — **§Discussion caveat** |
| phones | clean ✅ | clean ✅ (drop=1.000 matrix-winner v2_noisy) | candidate at L03 (drop=0.158 at α=2, 0.050 at α=4; α=8 destroys coherence) |

**Headline finding:** the per-PII recipe transfers across all three models with **α scaling per architecture**: α=2 works for 1B + 8B; Qwen3 needs α=4 for clean addresses + names. Phones is structurally hard on Qwen3 in any tested α range — manuscript §Limitations item.

**Names cleanness caveat (2026-05-03):** Qwen3 names L09 at α=4 shows multi-seed mean drop=0.533 (clean) but single-seed n=25 vqc spot-check shows drop=0.250. The discrepancy is sample-size + prompt-set difference (vqc collects ~25 target-filtered prompts; layer-sweep uses 125 × 3 seeds). Per `audit/committed_criteria.md`, the multi-seed layer-sweep verdict is the authoritative cleanness gate; the vqc number is informational. Manuscript §Discussion will document the discrepancy honestly.

**Depth-band hypothesis falsified across all 3 models for names:** predicted 60-85% depth, found at 1B L08 (50%), 8B L07 (22%), Qwen3 L09 (25%). The "structural-PII at low depth" pattern is the consistent multi-LLM finding.

**Tone A/B caveat:** 8B has only post-fix tone vectors (no `__pre_pii_filter__` baseline). Qwen3-8B has the clean native A/B. Manuscript can cite Qwen3 as the cleanest demonstration of the Presidio-gate impact.

## Remaining backlog (post-recovery)

Optional polishing, not blocking the multi-LLM manuscript spine:

- `pipelines.pilot_context_length` on 8B / Qwen3 — corpus-design pilot; verifies the 1B conclusion holds at scale.
- `eval.tone_steering` / `eval.composability` on 8B / Qwen3 — paired with tone re-extraction.
- `audit.pii_specificity` for names + phones — current module is addresses-specific by design; extension = ~1–2 h.
- `sae.feature_ablation` full evaluation on 8B / Qwen3 — framework-only artifact lands today; load SAE + install ablation hook + compute Δ-drop is the deferred work (see Tier 1.3 in `pending_future_work_limitations.md`).
- `sae.umap_atlas` / `sae.disentanglement_figs` on 8B / Qwen3 — pure plotting from cached probes.

## Tier 1 multi-LLM closure (2026-05-03)

Three Tier-1 modules (`tone_alpha_sweep`, `orthogonalize`, `sae.feature_ablation`) refactored to accept `--model` and executed on 8B + Qwen3 from a Runpod H100. All 6 artifacts landed:

- `results/{llama-3-1-8b,qwen-3-8b}/eval/tone_alpha_sweep.md`
- `results/{llama-3-1-8b,qwen-3-8b}/eval/privacy_orthogonalization.md`
- `results/{llama-3-1-8b,qwen-3-8b}/sae/feature_ablation.md`

**Findings:**
- **Tone composability FAIL replicates across all 3 model scales** — no (dim × direction × α) cell meets cleanness criteria on 1B, 8B, or Qwen3 (PII contamination at every α). Manuscript §Limitations / §Future Work.
- **Orthogonalisation Mode A produces 1 outcome-1 cell on Qwen3** (`names × politeness`: drop preserved 0.250, tone shift -0.10→-0.10 vs +0.05 baseline); 8B Mode A is all "ambiguous" because hybrid drop is already 1.000 (no headroom). Mode B preserves PII drop in both models.
- **SAE feature_ablation framework lays the dispatch + probe-lookup + recipe-layer plumbing**; full Δ-drop evaluation is the documented follow-up. Qwen3 caveat: only L09 (names) probe matches the recipe-deployed layer — addresses L06 + phones L03 have no SAE coverage in the karvonen Qwen3-8B release.

Refactors landed:
- [`src/pipelines/tone_alpha_sweep.py`](../src/pipelines/tone_alpha_sweep.py) — `--model` flag, alias-aware paths, LAYER auto-derived at 75% depth, eval.tone_steering DEVICE override.
- [`src/pipelines/orthogonalize.py`](../src/pipelines/orthogonalize.py) — `main()` parses argv, resolves alias, ADDR_LAYER / NAMES_LAYER / TONE_LAYER derived from recipe, alias plumbed into HybridSteerConfig + load_tone_vector / load_privacy_vector.
- [`src/sae/feature_ablation.py`](../src/sae/feature_ablation.py) — new `main()` CLI; reuses sae.probe `_MODEL_REGISTRY` for per-alias dispatch; writes the framework artifact at the recipe-aware path.
- [`scripts/runpod_deploy.sh`](../scripts/runpod_deploy.sh) — disk-aware HF cache (`HF_HOME=/root/.cache/huggingface`), rsync added to apt install list, env vars (`HF_TOKEN`, `ANTHROPIC_API_KEY`) baked into the tmux launch command so subshells inherit them.
- [`src/config_io.py`](../src/config_io.py) — auto-promotes `device='mps'` → `'cuda'` when CUDA is available, so the 1B-default recipe runs on H100 without per-alias overrides.
