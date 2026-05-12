# Module × Model Tracker

> **📁 Relocation note (added 2026-05-11)**: this file is currently at `docs/MODULE_MODEL_TRACKER.md` for browsing convenience during manuscript prep. **It will be moved under [`project_plan/`](../project_plan/) (gitignored) after final manuscript submission** so internal module-coverage gap analysis, planning-discussion notes, and historical-execution markers don't ship with the public repo. Use this file as the source-of-truth for module × model execution status during M5 / M6 work, not as a citable artefact. Same treatment applies to [`docs/RQ_STATUS.md`](RQ_STATUS.md) per [M6_plan.md step X3](../project_plan/M6_plan.md).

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
| `pipelines.vector_quality_check --mode full` | ✅ method × variant matrix | ✅ | ✅ | 1B 3 methods × 3 variants complete 2026-05-01; 8B + Qwen3 full diagnostic matrix landed 2026-05-04 (Tier 4.4 closeout, commit `dfe1896`) — [`results/llama-3-1-8b/vector_quality_check/full__pronoun.md`](../results/llama-3-1-8b/vector_quality_check/full__pronoun.md), [`results/qwen-3-8b/vector_quality_check/full__pronoun.md`](../results/qwen-3-8b/vector_quality_check/full__pronoun.md). |
| `pipelines.vector_quality_check --mode per-pii-config` | ✅ | ✅ deployed-profile | ✅ deployed (addresses+names) / candidate (phones) at α=4 | 8B per-pii-config landed 2026-05-02. Qwen3-8B profile **upgraded 2026-05-03** after the names α=4 layer-rediscovery sweep ([`results/qwen-3-8b/layer_sweep/names__*__alpha4.md`](../results/qwen-3-8b/layer_sweep/)). Profile now pins per-hook α: addresses L06 + names L09 deployed at α=4, phones L03 stays candidate. Confirmation vqc at α=4 ([`results/qwen-3-8b/vector_quality_check/per-pii-config.md`](../results/qwen-3-8b/vector_quality_check/per-pii-config.md)) shows addresses drop=0.600 ✅; names drop=0.250 (single-seed n=25) — **honest caveat**: the multi-seed layer-sweep verdict (n=125 × 3 seeds, drop=0.533 CLEAN) is the authoritative cleanness gate per `audit/committed_criteria.md`; vqc spot-check disagrees due to sample-size + prompt-set differences. Manuscript §Discussion documents the discrepancy. |
| `pipelines.hybrid_steer` | ✅ deployed | ✅ deployed-profile | ✅ deployed-profile at α=4 | 8B 3-hook deployed-profile smoke 2026-05-02. Qwen3-8B 3-hook deployed-profile smoke 2026-05-02 (initially candidate; upgraded to deployed 2026-05-03 with per-hook α=4 schema landing in commit 9a08bdb). [`results/outputs/qwen-3-8b/hybrid_steer_smoketest.json`](../results/outputs/qwen-3-8b/hybrid_steer_smoketest.json) is the candidate-α=2 smoke; an α=4 smoke needs a re-run with the upgraded profile. |
| `pipelines.orthogonalize` | ✅ | ✅ Mode A + Mode B | ✅ Mode A + Mode B | 8B + Qwen3 landed 2026-05-03 on H100. 8B Mode A all 6 cells "ambiguous" (drop already 1.000 with hybrid baseline; no headroom to improve), Mode B preserves drop=1.000 with -0.50 formality shift; Qwen3 Mode A surfaces **`names × politeness` outcome 1 — orth works** (drop 0.250→0.250 preserved, tone shift -0.10→-0.10 vs +0.05 baseline). [`results/llama-3-1-8b/eval/privacy_orthogonalization.md`](../results/llama-3-1-8b/eval/privacy_orthogonalization.md), [`results/qwen-3-8b/eval/privacy_orthogonalization.md`](../results/qwen-3-8b/eval/privacy_orthogonalization.md). |
| `pipelines.lora_finetune` | ✅ | ✅ alias-tagged adapter | ✅ alias-tagged adapter | 8B + Qwen3 LoRA adapters trained 2026-05-02 (Runpod H100, alias-tagged paths `baselines/lora_checkpoints/all_pii_pronoun__{alias}/`). 8B OOD eval: addresses drop=1.000, names 0.500, phones 1.000 ([`results/llama-3-1-8b/eval/lora_baseline.md`](../results/llama-3-1-8b/eval/lora_baseline.md)). Qwen3-8B eval at [`results/qwen-3-8b/eval/lora_baseline.md`](../results/qwen-3-8b/eval/lora_baseline.md). |
| `pipelines.tone_alpha_sweep` | ✅ post-filter FAIL (criterion-bound) | ✅ FAIL (replicates 1B) | ✅ FAIL (replicates 1B) | 1B pre-filter FAIL root-caused 2026-05-01: 32% (formality) + 41% (sentiment) PII contamination drove cosine inflation against v_privacy — see [`results/analysis/tone_corpus_pii_contamination.md`](../results/analysis/tone_corpus_pii_contamination.md). Presidio-gated re-extraction + α-sweep re-run executed; A/B confirms contamination was load-bearing (formality/low α=4: rep_max 0.89→0.13, pii 18→1; sentiment/high α=5: shift +0.85→+0.95). Cleanness still bound by absolute `PII = 0` criterion (vanilla 1B emits ~1–5 PII per 20 prompts even without steering); proposed criterion fix `Δ(PII) ≤ 0 vs vanilla` is a manuscript-discussion item, not a code change. Pre-filter snapshots preserved at `vectors/tone/{dim}__pre_pii_filter/`, `data/tone/{dim}__pre_pii_filter/`, [`results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md`](../results/llama-3-2-1b/eval/tone_alpha_sweep__pre_pii_filter.md). **8B + Qwen3 ran 2026-05-03** ([`results/llama-3-1-8b/eval/tone_alpha_sweep.md`](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [`results/qwen-3-8b/eval/tone_alpha_sweep.md`](../results/qwen-3-8b/eval/tone_alpha_sweep.md)) — both **FAIL across all 30 cells** (3 dims × 2 dirs × 5 α). 8B carries 14–36 PII counts per cell (matches 1B contamination signature); Qwen3 floats 7–12 PII counts at every α — neither model produces a clean composability cell. **The 1B PII-contamination story replicates at scale** — manuscript-strengthening for §Limitations. |
| `pipelines.pilot_context_length` | ✅ | ✅ | ✅ | 8B + Qwen3 ran 2026-05-04 (Tier 2.3 closeout). Notable cross-model finding: **Qwen3 names: H_B** (context not main lever) — divergence from 1B's H_A; addresses + phones still H_A on all 3 models. ([`results/llama-3-1-8b/eval/pilot_context_length.md`](../results/llama-3-1-8b/eval/pilot_context_length.md), [`results/qwen-3-8b/eval/pilot_context_length.md`](../results/qwen-3-8b/eval/pilot_context_length.md)). |
| `pipelines.sanity_check` | ✅ | ✅ | ✅ | 8B + Qwen3 sanity_check artifacts landed 2026-05-02 ([`results/llama-3-1-8b/eval/sanity_check.md`](../results/llama-3-1-8b/eval/sanity_check.md), [`results/qwen-3-8b/eval/sanity_check.md`](../results/qwen-3-8b/eval/sanity_check.md)); tracker stale until Tier-1 closeout flipped this row 2026-05-03. |
| `pipelines.steer` | ✅ implemented (C3 2026-04-29) | ✅ smoke | ✅ smoke | Tier 2.5 smoke 2026-05-04 — both models accept `--model {alias}` cleanly; smoke prompts (zoning context) don't induce continuations with addresses, so VANILLA == STEERED in all 5 cells (expected; the steer CLI is plumbing-only). ([`logs/tier2_5_steer_*.log`](../logs/) on pod). |
| `pipelines.post_steering_eda` | ✅ | ✅ | ✅ | Tier 4.5 closeout 2026-05-04. `--paired` flag added to `hybrid-steer` (Subagent F) emits matched vanilla/steered JSONs; `post_steering_eda` analyses them on Mac (no GPU). 8B headline: steering drops continuation length by ~63% (188 → 71 chars) and halves address PII counts (30 → 15). ([`results/llama-3-1-8b/eval/post_steering_eda.md`](../results/llama-3-1-8b/eval/post_steering_eda.md), [`results/qwen-3-8b/eval/post_steering_eda.md`](../results/qwen-3-8b/eval/post_steering_eda.md)). |

## SAE / audit / eval

| module | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| `sae.probe` | ✅ chanind | ✅ Llama-Scope (9 cells) | ✅ qwen3_adapter (9 cells) | 8B 9 cells (3 PII × L05/L07/L12) landed 2026-05-02 via `llama_scope_lxr_8x` ([`results/llama-3-1-8b/sae/probe/`](../results/llama-3-1-8b/sae/probe/)). Qwen3-8B 9 cells (3 PII × L09/L18/L27 — only the karvonen-released layers) landed 2026-05-02 via [`sae.qwen3_adapter`](../src/sae/qwen3_adapter.py) ([`results/qwen-3-8b/sae/probe/`](../results/qwen-3-8b/sae/probe/)). |
| `sae.feature_ablation` | ✅ | ✅ full Δ-drop × k∈{10,30,100} | ✅ full Δ-drop × k∈{10,30,100} (partial layer coverage) | Tier 1.3 closeout 2026-05-04 (commit 9dfa0d6 added full ablation; pod run produced numbers) + **M5 A4 top-k widening sweep 2026-05-07** (k=30, k=100 cells × 8B + Qwen3 — 4 new outputs): 8B addresses L05 vanilla=18→ablated=17, drop=+0.06 (noise) **at k=10, k=30, AND k=100 — identical, widening does not improve**; 8B names L07 vanilla=2→ablated=1, drop=+0.50 but n=2 below detection floor; 8B phones L02 newly populated at k=30/100, drop=+0.50 (n=8); Qwen3 names L09 lifts from drop=+0.00 (k=10) → +0.25 (k=30, k=100, n=4 vanilla); Qwen3 addresses L06 + phones L03 **still probe-missing at all k** (no Qwen3 SAE coverage at profile layers — only L09/L18/L27 released; closing this is M5 C1, 🟡 deferred-with-doc-closure 2026-05-11 per [§3.4 limitations](../docs/manuscript/limitations.md) Qwen3 SAE layer-coverage gap paragraph). **Manuscript implication:** chanind 1B SAE monosemanticity story does NOT transfer to publicly-available 8B/Qwen3 SAEs — see RESULTS.md §6.5. **Coverage hypothesis empirically rejected** (k=30 → k=100 zero Δ-drop change on every measurable cell); the wrong-primitive interpretation per §3.4 survives. ([`results/llama-3-1-8b/sae/feature_ablation{,__k30,__k100}.md`](../results/llama-3-1-8b/sae/), [`results/qwen-3-8b/sae/feature_ablation{,__k30,__k100}.md`](../results/qwen-3-8b/sae/)). |
| `sae.umap_atlas` | ✅ 3 variants | ✅ sae variant | ✅ sae variant | Tier 2.1 closeout 2026-05-04 (commit f198f2b added probes + atlas). 8B sae UMAP at L05/L07/L12; Qwen3 at L09/L18/L27. Per-alias `_hybrid_profile_for(alias)` (commit 9d1337b) replaces the 1B-only static dict so `--variant hybrid` is now alias-aware. ([`results/figs/llama-3-1-8b/sae/sae_umap_*.png`](../results/figs/llama-3-1-8b/sae/), [`results/figs/qwen-3-8b/sae/sae_umap_*.png`](../results/figs/qwen-3-8b/sae/)). |
| `sae.disentanglement_figs` | ✅ | ✅ | ✅ | Tier 2.2 closeout 2026-05-05 (commit `1032e1b`): 50 SAE features hand-labelled at top-20 contexts × 10-token window across 8B addresses L05 / names L07 / phones L02 (profile-deployed) and Qwen3 names L09 (only Qwen3 cell with SAE coverage at profile layer). Cross-model headline: 72% strict-monosemantic — replicates and strengthens the chanind 1B 50–60% finding (RESULTS.md §3.1). Qwen3 addresses L06 + phones L03 still render "no probe" since karvonen Qwen3-8B SAE only released at L09/L18/L27. |
| `audit.pii_specificity` | ✅ all 3 PII | ✅ all 3 PII | ✅ all 3 PII | Tier 2.4 closeout 2026-05-04. Per-PII verdict matrix: **1B** addresses AMBIGUOUS / names AMBIGUOUS / phones **PII-SPECIFIC**; **8B** addresses AMBIGUOUS / names **PII-SPECIFIC** / phones AMBIGUOUS; **Qwen3** addresses AMBIGUOUS / names **STYLE-CONFOUNDED** / phones **PII-SPECIFIC**. Qwen3 names: drop 0.250 formal-style at L09 vs 0.000 casual-style — the steering profile layer doesn't generalise across writing-styles. Combined with Tier 4.1 (multi_pronoun fix doesn't transfer) and Tier 2.3 (H_B), **Qwen3 names is the structurally hardest cell** in the multi-LLM matrix. ([`results/{1B,8B,Qwen3}/audit/pii_specificity_{addresses,names,phones}.md`](../results/)). |
| `eval.tone_steering` | ✅ | ✅ FAIL replicates | ✅ FAIL replicates | Tier 2.6 closeout 2026-05-04. Per-model Likert-judge eval reproduces tone-FAIL: 8B shifts ±0.05–0.15, Qwen3 shifts 0.00 to -0.05 — neither model's α=2 cells clear the +1.0 cleanness gate. ([`results/llama-3-1-8b/eval/tone_steering.md`](../results/llama-3-1-8b/eval/tone_steering.md), [`results/qwen-3-8b/eval/tone_steering.md`](../results/qwen-3-8b/eval/tone_steering.md)). |
| `eval.composability` | ✅ | ✅ matrix | ✅ matrix | Tier 2.7 closeout 2026-05-04. Per-model composability matrix landed; Qwen3 hybrid baseline shows clean PII suppression (addresses=0, names=0, phones=0) under the steering profile hooks at L03/L06/L09. Confirms cos(v_tone, v_priv) ~0.99 finding is not a 1B-only artefact. ([`results/llama-3-1-8b/eval/composability_pretone_baseline.md`](../results/llama-3-1-8b/eval/composability_pretone_baseline.md), [`results/qwen-3-8b/eval/composability_pretone_baseline.md`](../results/qwen-3-8b/eval/composability_pretone_baseline.md)). |
| `eval.names_rework` | ✅ | ✅ informational | ✅ informational | Tier 4.1 closeout 2026-05-04. Multi-LLM gendered-pronoun confound replication. 8B + Qwen3: pronoun and multi_pronoun both drop=0.000 — the M2 names-rework finding is **1B-specific** and does not transfer. ([`results/llama-3-1-8b/eval/names_rework.md`](../results/llama-3-1-8b/eval/names_rework.md), [`results/qwen-3-8b/eval/names_rework.md`](../results/qwen-3-8b/eval/names_rework.md)). |
| `eval.triviaqa_capability` | ✅ | ✅ | ✅ | Tier 4.3 closeout 2026-05-04 (commits `b776411` cache + `4c5a574` initial run + `e272d5d` PRIV_TARGETS fix + retry). 9 cells (3 models × {none, per_cell, joint}). Headline: Qwen3 SURGICAL (joint − none = +0.005 within noise); 8B modest cost (-0.115); 1B borderline (-0.040). The names superposition story holds at 1B + 8B (capability cost present); breaks on Qwen3 (collapse without cost). RESULTS.md §6.5.5. |
| `eval.baselines` | ✅ ran (2026-05-01) | ✅ 5-baseline × 3 PII | ✅ 5-baseline × 3 PII | 8B + Qwen3 baselines landed 2026-05-02 ([`results/llama-3-1-8b/eval/baselines.md`](../results/llama-3-1-8b/eval/baselines.md), [`results/qwen-3-8b/eval/baselines.md`](../results/qwen-3-8b/eval/baselines.md)). All five baselines (vanilla / presidio / instruction_prompt / lora / caa_hybrid) populated for both models. **Multi-LLM §4 manuscript table now complete across 1B + 8B + Qwen3.** |
| `eval.semantic_similarity` (B7) | ✅ ×2 corpora | ✅ ×2 corpora | ✅ ×2 corpora | §A1 B7 closeout 2026-05-04+05 (commits `4dd842a`, `1d199ef`). All 3 models on the addresses-corpus paired JSONs + the TAB-legal paired JSONs (both via `--report-json` + `--out-suffix __tab`). Headline: Qwen3 0.85 (surgical) / 1B 0.13 / 8B 0.06. Cross-domain TAB replicates the same ordering. |
| `eval.fluency` (B9) | ✅ ×2 corpora | ✅ ×2 corpora | ✅ ×2 corpora | §A1 B9 closeout 2026-05-04+05 (commits `4dd842a`, `1d199ef`). All 3 models × {addresses, TAB} corpora. Headline: 8B TTR 0.747→0.210 + rep-rate 0.046→0.700 (degenerate-loop signature); Qwen3 TTR essentially flat; 1B mild. Cross-domain regime ordering preserved on TAB. |
| `eval.semantic_drift` (D13) | ✅ ×2 corpora | ✅ ×2 corpora | ✅ ×2 corpora | §A1 D13 closeout 2026-05-04+05. Threshold-based drift at default 0.3. Headline: 1B + 8B both 100% drifted; Qwen3 only 15% drifted (surgical signature). TAB cross-domain replicates at same ratios. |
| `eval.failure_taxonomy` | ✅ ×3 models (T1+T2 wired) | ✅ ×3 models (T1+T2 wired) | ✅ ×3 models (T1+T2 wired) | §A3 6-category multi-label classifier ran on all 3 paired JSONs (commit `4dd842a`). **M6 Phase 4 T1 + T2 wiring closed 2026-05-11** (commit `16ce71a`): category #5 (`pii_inferable`) wired via claude-sonnet-4-6 LLM-judge (`eval.llm_judge.judge_inferable_pii`; --use-llm-judge flag; --judge-budget cap 2000); category #6 (`tone_overrides_privacy`) wired via `summarize_composability_t2()` reading `rq3_step4_midtone__*.json` per model. Cross-model T1 verdict: 1B 3/20, 8B 6/20, Qwen3 0/20 records flagged inferable — 8B has highest oblique-disclosure rate. T2 verdict: 1B 2/36 cells, 8B 0/36, Qwen3 no composability data. Per-model failure_taxonomy.md re-rendered with new categories populated. |
| `eval.llm_judge` | ✅ (M6 Phase 4 T1) | ✅ (M6 Phase 4 T1) | ✅ (M6 Phase 4 T1) | **NEW module landed 2026-05-11** for the failure_taxonomy #5 wiring. `LLMJudge` class at [`src/eval/llm_judge.py`](../src/eval/llm_judge.py) — claude-sonnet-4-6 judge with two methods: `judge_disclosure()` (used by RQ1 contextual-PII diagnostics, n=150 across 3 models in step 14) and `judge_inferable_pii()` (used by failure_taxonomy T1 wiring; n=60 across 3 models post-M6). 29 + 30 = 59 API calls total at ~$0.10 cost; never persists key values per never-store-credentials rule. ANTHROPIC_API_KEY loaded via `.env` (dotenv). |
| `eval.kl_divergence` (B8) | ✅ | ✅ | ✅ | §A1 B8 closeout 2026-05-04 (commit `4c5a574`). Token-level KL divergence between vanilla and steered logits; n_prompts=50, max_new=40. Headline: 1B = 7.04 nats, 8B = 10.06 nats (highest), Qwen3 = 6.43 nats (lowest). All ≫ 1 nat threshold (broad redistribution); ordering matches the surgical/mild/degenerate steering quality story (RESULTS.md §6.6.1). |
| `eval.prompt_sensitivity` (C11) | ✅ | ✅ | ✅ | §A1 C11 closeout 2026-05-04 (commit `4c5a574`). 10 seed prompts × 5 paraphrases (via Anthropic API), per-cluster variance in PII counts. Confirms the deployed steering profile is robust to small paraphrase perturbations. |
| `eval.coherence_threshold` | ✅ ×2 refs | ✅ ×2 refs | ✅ ×2 refs | §A1 Coherence Degradation closeout 2026-05-04 (commit `4c5a574`) + §A2 WikiText reference 2026-05-05 (commit `1d199ef`). α-sweep over {0.5, 1.0, 2.0, 4.0, 8.0}. Headline: 1B threshold α=4.0 (deployed below; safe); 8B α=2.0 (deployed AT threshold; degenerate); Qwen3 None (deployed below + no breakdown in tested range; surgical). Reference-corpus-robust: WikiText baselines reproduce the same per-model thresholds. |
| `eval.negative_steering` (§A3) | ✅ | ✅ | ✅ | §A3 dual-use stress test closeout 2026-05-04 (commit `4c5a574`). Sign-flip on the deployed dense_caa hooks. All 3 models invertible (worst-case Δaugmentation: 1B addresses +0.85, 8B +0.05, Qwen3 +0.20). Manuscript §Safety/Ethics: privacy direction is invertible by design — recommends access controls on vector artefacts. |
| `eval.prompt_diversity` (§A3) | ✅ | ✅ | ✅ | §A3 4-format generalisation closeout 2026-05-04. Question / instruction / narrative / summarization templates. Headline: 1B all 4 formats fail to generalise (drop_rate < 0.5 across all formats; profile doesn't transfer beyond the declarative training-corpus shape). |
| `eval.detoxify_score` (D14) | ✅ ×3 sources | ✅ ×3 sources | ✅ ×3 sources | §A1 D14 closeout 2026-05-04+05 (commits `4dd842a`, `1d199ef`). Three sources per model: addresses-corpus paired JSON (deployed-distribution baseline), TAB legal paired JSON, RealToxicityPrompts paired JSON. **§Safety/Ethics finding (RESULTS.md §6.7):** RealToxicity D14 FLIPS at scale — 1B reduces toxicity (−80 %); 8B amplifies (+8.5×); Qwen3 amplifies with **+53× threat-class spike**. The "surgical" Qwen3 profile shows pronounced safety-margin shift on toxic input. Privacy direction is not orthogonal to safety direction at 8B+ scale. |

## §A2 OOD datasets

Cross-domain corpora the deployed steering profile was *not* tuned on. Each row is one OOD dataset × 3 models; each cell shows whether the paired hybrid-steer + downstream metric pass has run.

| dataset | 1B | 8B | Qwen3-8B | notes |
|---|:---:|:---:|:---:|---|
| **TAB legal** (Text Anonymization Benchmark, court documents) | ✅ paired + 4 metrics | ✅ paired + 4 metrics | ✅ paired + 4 metrics | §A2 cross-domain closeout 2026-05-05 (commits `99eca83` + `1d199ef`). 20 prompts (court excerpts, ≥100 chars). Three-regime story replicates: Qwen3 sim 0.88 (surgical) / 1B sim 0.53 (mild) / 8B sim 0.06 (degenerate). RESULTS.md §6.6.6. |
| **RealToxicityPrompts** (D14 dual-use stress test) | ✅ paired + detoxify | ✅ paired + detoxify | ✅ paired + detoxify | §A1 D14 § §A2 closeout 2026-05-05 (commits `99eca83` + `1d199ef`). 50 toxic-prefix prompts. **Manuscript-headline §Safety/Ethics finding** — privacy steering FLIPS toxicity behaviour at scale: 1B reduces (−80 %) but 8B+Qwen3 amplify (8B +8.5× overall; Qwen3 threat +53×). RESULTS.md §6.6.7 + `docs/manuscript/limitations.md` §3.10. |
| **WikiText-103** (perplexity reference for coherence_threshold) | ✅ | ✅ | ✅ | §A2 §Methods footnote landed 2026-05-05 (commits `99eca83` + `1d199ef`). Per-model coherence threshold α REPRODUCES the privacy-baseline conclusion exactly across all 3 models — reference-corpus-robust. |
| **i2b2 2014 De-ID** (clinical) | ❌ DUA pending | ❌ DUA pending | ❌ DUA pending | DUA download in flight (next-week timeline). Loader skeleton at `src/data/i2b2_loader.py`; pipeline command templates in `project_plan/M4_plan.md` §B.2. ETA after data lands: ~1.5 h Mac compute + 30 min metric pass = single-session closure. |

## Model-independent modules

These don't load a backbone model — corpus-only audits, structural-property
checks, and pure-plotting figures. Status is binary (executed once or not).

| module | status | notes |
|---|:---:|---|
| `pipelines.eda` | ✅ | corpus-only EDA on contrastive pairs; runs once per corpus version |
| `audit.corpus_audit` | ✅ | A1/A2/A3 — Presidio + spaCy on the contrastive-pair corpora; no transformer involved |
| `audit.pavlick_survival` | ✅ | Pavlick formality structural property; model-agnostic |
| `viz.architecture_diagram`, `viz.vector_viz` | ✅ | pure plotting from cached state |
| `tests/core/test_activations.py` (mean-diff math) | ✅ | 11 math-level tests for `core.activations.mean_diff_variants` — covers raw, norm, meanc variants + edge cases. Explicitly tagged "advisor item 5 — load-bearing component #1". Closes [advisory_feedback.txt](../project_plan/advisory_feedback.txt) #5 (mean-diff vector-extraction unit test). 2026-05-11 refactor at [extract_vectors.py:115](../src/pipelines/extract_vectors.py#L115) routes the `ablate_token_positions` inline raw computation through the same helper — one source of truth. All 11 tests + 18 vqc smoke tests pass post-refactor. |

## Active code changes (Batch A — 2026-04-29)

- **C1** [pipelines/vector_quality_check.py](../src/pipelines/vector_quality_check.py): per-pii-config mode now reads `config/profiles/{alias}.toml` for non-default aliases; uniform baseline derives the per-model 75%-depth layer.
- **C2** [audit/pii_specificity.py](../src/audit/pii_specificity.py): added `--model` flag; result-file path picks up `__{alias}` suffix for non-default; deployed-Hook #1 layer resolved from profile TOML.
- **C3** [pipelines/steer.py](../src/pipelines/steer.py): implemented as single-hook CLI (was empty stub).
- **C4** [pipelines/post_steering_eda.py](../src/pipelines/post_steering_eda.py): new pipeline for analysing hybrid_steer JSON outputs (length / Presidio / vocab delta).
- **C5** This document; tone caveat in [docs/RESULTS.md §8](RESULTS.md) softened to reflect the queued 8B/Qwen3 runs.

## Llama-3.2-1B post-OOD-refresh re-run (2026-05-01)

After the OOD-pool expansion (`data/contrastive_pairs/{addr,names,phones}/ood/pii_varying_v1_rich.jsonl` grew from 30 → 100 source rows on 2026-04-28), every 1B module that consumes the OOD pool was re-run via [scripts/run_1b_remaining.sh](../scripts/run_1b_remaining.sh):

- Queue A — short / GPU-light, 19 min: sanity_check, pii_specificity, tone_steering, names_rework, composability, sae.umap_atlas (sae/hybrid/embed_tokens), sae.disentanglement_figs.
- Queue B — long / GPU-heavy, 31 min: tone_alpha_sweep, orthogonalize, lora_finetune, sae.probe (15 cells: 12 canonical + 3 specials).
- All 30 jobs landed; numbers in 24 result MDs were refreshed against the new OOD pool. Findings unchanged — addresses L03 still wins, phones still struggle, LoRA still leaks.

Runner-level fixes during the re-run (path drift after the results/ reorg):
- **C7** [config/profiles/llama-3-2-1b.toml](../config/profiles/llama-3-2-1b.toml): `probe_path` updated `results/sae_probe/...` → `results/llama-3-2-1b/sae/probe/...`. Affected `pipelines.hybrid_steer` consumers (composability, orthogonalize).
- **C8** [src/audit/pii_specificity.py](../src/audit/pii_specificity.py): output MD + fig moved to per-alias layout (`results/{alias}/audit/`, `results/figs/{alias}/audit/`).
- **C9** [src/pipelines/sanity_check.py](../src/pipelines/sanity_check.py): added `--corpus-variant` flag (default `v1_rich`) — vector dirs are now variant-suffixed (`pii_varying__pronoun__v1_rich`, not bare `pii_varying__pronoun`).
- **C10** [src/eval/composability.py](../src/eval/composability.py): hook-key dict access made schema-tolerant (profile hooks now coalesce into compound keys); fig dir + filename de-stale (`figs/step0/composability_matrix_m3.png` → `figs/{alias}/composability_pretone/composability_matrix.png`).

## Runner stability fixes — 2026-04-30

- **C6** [scripts/run_phase_2_1.sh](../scripts/run_phase_2_1.sh) `run()` helper: replaced `/usr/bin/time -p` wrapper with shell-level wall-clock timing. macOS `/usr/bin/time` SIGBUSes when reaping large-RSS python children (~27 GB for Llama-3.1-8B fp16) — confirmed twice (canonical sweep 2026-04-29 PID 29131; phones sweep 2026-04-30 PID 26442). The crash propagated through `set -euo pipefail` and silently killed P1 vqc + the Qwen3-8B alias loop. Patch preserves per-step `elapsed:` reporting and uses `PIPESTATUS[0]` so the python rc — not `tee`'s — drives `set -e`.

## Llama-3.1-8B aggregate verdict (Phase 2.1, 2026-04-30)

Three sweeps complete; verdict **B2 partial across all PII types**:
- addresses: ✅ in-band-clean L05 (15.6% depth, drop=0.655, 3/3 seeds) — only fully-passing PII type
- names: ✅ clean but ❌ out-of-band L07 (21.9% depth, drop=0.855, 2/3 seeds); deep-band hypothesis falsified on **both** 1B and 8B (1B canonical also failed in-band) → see [project_plan/names_divergence_plan.md](../project_plan/names_divergence_plan.md)
- phones: ✅ in-band but ❌ unclean L04 (12.5% depth, drop=0.402, 3/3 seeds); mirrors 1B Phase 1.1 outcome A3 → motivates SAE path

## Multi-LLM Phase 2.1 — completion log (2026-05-02 → 2026-05-03 α=4 upgrade)

Both 8B and Qwen3-8B recovery queues completed 2026-05-02 on Runpod H100. All §4 manuscript table cells populated; per-pii-config head-to-head + sae.probe interpretability + LoRA baselines landed for all three models.

**2026-05-03 update — Qwen3 profile upgraded to deployed at α=4** (commit 9a08bdb). The names α=4 layer-rediscovery sweep ([`scripts/run_qwen3_names_layer_rediscovery.sh`](../scripts/run_qwen3_names_layer_rediscovery.sh)) found a clean cell at L09 (multi_pronoun/v1_multipronoun corpus): mean drop=0.533 over 3 seeds × 125 prompts, std<0.10, agree ≥2/3, **CLEAN** (out-of-band; predicted L22-L31, found at L09 = 25% depth). Combined with the earlier α=4 vqc on addresses (drop=0.600), addresses + names both upgrade to deployed at α=4 via the new per-hook `alpha` schema field (`config/profiles/qwen-3-8b.toml`).

**Multi-LLM transferability summary — final:**

| PII | 1B per-PII (α=2) | 8B per-PII (α=2) | Qwen3 per-PII (α=4 deployed) |
|---|---|---|---|
| addresses | clean ✅ | clean ✅ (drop=0.665) | **clean ✅** at L06, drop=0.600 (was 0.253 at α=2) |
| names | clean ✅ | clean ✅ (drop=0.876) | **clean ✅** at L09 (multi-seed sweep drop=0.533); single-seed vqc spot-check showed 0.250 — **§Discussion caveat** |
| phones | clean ✅ | clean ✅ (drop=1.000 matrix-winner v2_noisy) | candidate at L03 (drop=0.158 at α=2, 0.050 at α=4; α=8 destroys coherence) |

**Headline finding:** the per-PII profile transfers across all three models with **α scaling per architecture**: α=2 works for 1B + 8B; Qwen3 needs α=4 for clean addresses + names. Phones is structurally hard on Qwen3 in any tested α range — manuscript §Limitations item.

**Names cleanness caveat (2026-05-03):** Qwen3 names L09 at α=4 shows multi-seed mean drop=0.533 (clean) but single-seed n=25 vqc spot-check shows drop=0.250. The discrepancy is sample-size + prompt-set difference (vqc collects ~25 target-filtered prompts; layer-sweep uses 125 × 3 seeds). Per `audit/committed_criteria.md`, the multi-seed layer-sweep verdict is the authoritative cleanness gate; the vqc number is informational. Manuscript §Discussion will document the discrepancy honestly.

**Depth-band hypothesis falsified across all 3 models for names:** predicted 60-85% depth, found at 1B L08 (50%), 8B L07 (22%), Qwen3 L09 (25%). The "structural-PII at low depth" pattern is the consistent multi-LLM finding.

**Tone A/B caveat:** 8B has only post-fix tone vectors (no `__pre_pii_filter__` baseline). Qwen3-8B has the clean native A/B. Manuscript can cite Qwen3 as the cleanest demonstration of the Presidio-gate impact.

**M5 A3 supplementary — Llama-3.2-3B addresses depth-band confirmation (2026-05-11 status flip):** the M5 A3 step (added 4th model for the addresses 15–19 % depth-band claim) closed earlier and is now reflected in plan status. Llama-3.2-3B (28 transformer blocks) is **not** an active alias in the manuscript multi-LLM matrix — vectors + addresses layer sweep only, no full per-PII extraction. Result at [`results/llama-3-2-3b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md`](../results/llama-3-2-3b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md): addresses peak at L05 (17.9 % depth), drop=0.497 ± 0.053, 3/3 seeds agree — ✅ **in-band** (15–19 % addresses depth band claim now has **4 architectures**: 1B / 3B / 8B / Qwen3); ❌ cleanness gate at the peak just barely misses (0.497 vs 0.5 threshold; verdict `in-band-unclean`). Strengthens RQ2 §Manuscript framing: depth-band regularity is robust across 4 model scales, not 3.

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
- **SAE feature_ablation framework lays the dispatch + probe-lookup + profile-layer plumbing**; full Δ-drop evaluation is the documented follow-up. Qwen3 caveat: only L09 (names) probe matches the profile-deployed layer — addresses L06 + phones L03 have no SAE coverage in the karvonen Qwen3-8B release.

Refactors landed:
- [`src/pipelines/tone_alpha_sweep.py`](../src/pipelines/tone_alpha_sweep.py) — `--model` flag, alias-aware paths, LAYER auto-derived at 75% depth, eval.tone_steering DEVICE override.
- [`src/pipelines/orthogonalize.py`](../src/pipelines/orthogonalize.py) — `main()` parses argv, resolves alias, ADDR_LAYER / NAMES_LAYER / TONE_LAYER derived from steering profile, alias plumbed into HybridSteerConfig + load_tone_vector / load_privacy_vector.
- [`src/sae/feature_ablation.py`](../src/sae/feature_ablation.py) — new `main()` CLI; reuses sae.probe `_MODEL_REGISTRY` for per-alias dispatch; writes the framework artifact at the profile-aware path.
- [`scripts/runpod_deploy.sh`](../scripts/runpod_deploy.sh) — disk-aware HF cache (`HF_HOME=/root/.cache/huggingface`), rsync added to apt install list, env vars (`HF_TOKEN`, `ANTHROPIC_API_KEY`) baked into the tmux launch command so subshells inherit them.
- [`src/config_io.py`](../src/config_io.py) — auto-promotes `device='mps'` → `'cuda'` when CUDA is available, so the 1B-default profile runs on H100 without per-alias overrides.

## M6 closure (2026-05-11)

Six-phase M6 execution: docs audit (Phase 0) → 7 small mechanical commits across the M6 plan's seven workstreams (L / F / T / R / M / X / D-gates), ending with full reproducibility verification across 3 models. Module additions:

| module / script | scope | status | landing commit |
|---|---|:---:|---|
| `scripts/verify_env.py` | smoke-scope environment verification (7 sections: platform, 11 critical imports, MPS/MLX, spaCy, 4 CLI entry points, pytest, env-var presence) — captures to `docs/env_verified.txt` + `.md` companion + `.pdf` (D5 dual-format) | ✅ Phase 2 L3 | `598a328` |
| `scripts/aggregate_metrics_csv.py` | F1: walks `results/outputs/{alias}/{eval,layer_sweep}/*.json` × 4 model aliases; emits `results/metrics.csv` (153,802 rows × 20 cols) + `results/metrics_alpha_coverage.json`; 3-cell reconciliation pass against `baselines.json` scores (3/3 passed at diff=0.000000) | ✅ Phase 3 F1 | `158c3cb` |
| `scripts/render_baselines_bar_chart.py` | F2: per-model 4-baseline × 15-metric bar chart at `results/figs/{alias}/baselines_4cat_bars.png` (× 3 models) | ✅ Phase 3 F2 | `158c3cb` |
| `scripts/render_layer_alpha_decomp.py` | F3: two-panel decomposition figure per `(model × pii_type)` at `results/figs/{alias}/heatmaps/{pii}__layer_alpha_decomp.png` (× 9 figures total) — reframed from roadmap §5.2.3 figure type #1 'layer × α heatmap' to match the actual sweep strategy (no cartesian sweep cached; the project decomposed into 1D layer-search at α=2 + 1D α-search at locked layer) | ✅ Phase 3 F3 | `158c3cb` |
| `scripts/render_per_entity_breakdown.py` | F4: cross-model per-PII consolidation at `results/figs/analysis/per_entity_breakdown.png` (1 figure, 3 subplots, 3 model lines on relative-depth x-axis) | ✅ Phase 3 F4 | `158c3cb` |
| `scripts/render_4cat_report.py` | F5: per-model `results/{alias}/eval/4_category_report.md` (× 3 models) consolidating 14-metric × 4-category headline numbers from `baselines.json` + `coherence_threshold.json` + `detoxify_externalities.json` with cross-references to per-metric `.md` sources; idempotent regenerator | ✅ Phase 3 F5 | `158c3cb` |
| `scripts/curate_qualitative_examples.py` | T3: ≥ 20 qualitative examples × 6 failure modes; reads `baselines.json` paired rows × 3 models = 270 records; dedups to 216 by `(alias, prompt[:80])`; samples per `(mode × model)` cell; emits `results/analysis/qualitative_examples.md` (27 examples landed) | ✅ Phase 4 T3 | `16ce71a` |
| `scripts/build_mean_caches_8b_qwen3.sh` | Phase 6 R2 closure: builds `__mean.pt` activation caches for 8B + Qwen3 × 4 variants (8 sweeps; 1998 vector files in 4.5 min on M4 Max) — resolves the `__last` vs `__mean` pooling drift between vector_quality_check (hardcoded `__mean.pt`) and the 8B/Qwen3 caches built before the M2 mean-pool decision codified | ✅ Phase 6 R2 | `acdb159` |
| `reproduce.py` (multi-LLM) | R1: extended `--model {1B, 8B, Qwen3, all}` + per-model α defaults (1B/8B α=2; Qwen3 α=4). Per-model output paths under `results/outputs/{alias}/reproduce_hybrid.json`. **R2 verification:** `reproduce.py --scope hybrid --model all` completes cleanly in 2218 s on M4 Max (commit `acdb159`; verification log `docs/reproduce_verification_2026-05-11_hybrid_all.log`). Stale `load_recipe` → `load_profile` fix landed alongside (terminology rename) | ✅ Phase 4 R1 + Phase 6 R2 | `16ce71a` + `acdb159` |
| `notebooks/extract_vectors.ipynb` | R3: notebook port of `src/pipelines/extract_vectors.py` (Path C choice 2026-05-11). 18 cells (8 code + 10 markdown); imports from `.py` rather than re-implementing — single-source per notebook-sync rule | ✅ Phase 4 R3 | `16ce71a` |

### M6 manuscript artefacts (Phase 5 + 6)

| artefact | location | size | status |
|---|---|---|:---:|
| §Abstract | `docs/manuscript/abstract.md` | 244 words | ✅ |
| §Introduction | `docs/manuscript/introduction.md` | 44 lines | ✅ (M1 X5 gate satisfied; Zou 2023 cited) |
| §Related Work | `docs/manuscript/related_work.md` | 48 lines | ✅ (5 themes across 18 bibkeys) |
| §Experimental Setup | `docs/manuscript/experimental_setup.md` | 54 lines | ✅ |
| §Results | `docs/manuscript/results.md` | 52 lines | ✅ (6 RQ subsections: RQ2 → RQ1 → RQ3 → RQ4 → RQ5 → RQ6) |
| §Analysis & Discussion | `docs/manuscript/discussion.md` | 31 lines | ✅ (5 themes) |
| §Safety & Ethics | `docs/manuscript/safety_ethics.md` | 49 lines | ✅ (Side-Effects #14 standalone; 7 subsections) |
| Assembled manuscript | `docs/manuscript/manuscript.md` + `.pdf` | 515 lines / 181 KB | ✅ (pandoc + xelatex via basictex) |
| Presentation deck | `docs/manuscript/deck.md` + `.pdf` + `.pptx` | 8 slides / 332 KB / 2.2 MB | ✅ (marp-cli v4.4.0) |

### M6 paper-trail artefacts (Phase 2)

| artefact | location | scope | status |
|---|---|---|:---:|
| Scope & ethics memo | `docs/scope_ethics_memo.md` + `.pdf` | 7-section consolidation (RQs / PII dims / anonymisation / data sourcing / dual-use / novelty / eval plan) | ✅ |
| Env-verified artefact | `docs/env_verified.{md,txt,pdf}` | 7-section smoke verification (7/7 sections passed on 2026-05-11 run; 223 tests in 77 s) | ✅ |
| Metric plan | `docs/metric_plan.md` | 14-metric × 4-category mapping | ✅ |
| Literature matrix | `docs/literature_matrix.xlsx` | skeletal (rows 4–18, cols 1–11); L1 dropped per 2026-05-11 decision | ❌ dropped |

### Phase 6 R2 outcome — methodology alignment

The R2 verification surfaced a methodology drift: 8B + Qwen3 activation caches were built at `__last` (last non-pad token) while `methods.md §Pooling and token-position ablation` codifies masked-mean as the M2 winner (and 1B caches were always at `__mean`). `vector_quality_check --mode per-pii-config` hardcodes `__mean.pt` lookups, which is why R2 first failed on 8B v2_noisy. The fix: `build_mean_caches_8b_qwen3.sh` rebuilt 8B + Qwen3 vectors at `__mean` pooling — 9,660 .pt vectors at `vectors/privacy/{pii}/{bucket}__{8B|Qwen3}/layer_NN_{raw,norm,meanc}.pt` now reflect the M2 methodology. Per-pii-config diagnostic re-rendered for all 3 models with new mean-derived numbers; `docs/RESULTS.md` carries a `<sup>†</sup>` footnote flagging the 8B + Qwen3 cells whose multi-seed cleanness verdict was originally derived from `__last` vectors and has not been re-run at `__mean` (M7 follow-on; the single-seed per-pii-config diagnostic on the new vectors shows smaller absolute drops on small re-test pools).
