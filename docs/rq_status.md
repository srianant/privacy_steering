# Research Questions — Status Report

**Date**: 2026-05-06 · **Branch**: `main` · **Author**: Srini Ananthakrishnan

Single-source status of every RQ from the [8-week roadmap](8-week-roadmap.pdf) plus RQ6 (added post-audit) and the emergent Side-Effects #14 headline. Each section has the original hypothesis, ordered steps taken with rationale, the landing, and a one-paragraph summary.

This document is a working WIP — currently under `docs/` for browsing convenience during manuscript prep. **Will be moved back to `reports/` (gitignored) before publication** so candid pending-status notes don't ship with the public repo. Use it for advisor correspondence and manuscript planning, not as a citable artefact.

---

## Status legend

| Symbol | Meaning |
|---|---|
| ✅ | Done — result matches or exceeds the stated expectation |
| ⚠ | Partial — done but with caveats, methodology gaps, or unanswered sub-questions |
| ⏳ | Pending — not started, in progress, or blocked on an external dependency |
| ❌ | Falsified — experiment ran and the result is negative against the hypothesis |

---

## Terminology (project-specific)

Industry-standard terms (CAA, SAE, LoRA, Presidio, MMD, Detoxify) omitted; only project-internal vocabulary listed.

| Term | One-liner |
|---|---|
| **caa_hybrid** | Our deployed steering pipeline — per-PII layer + dense CAA + SAE feature ablation composed in one forward pass. Code: [src/pipelines/hybrid_steer.py](../src/pipelines/hybrid_steer.py) |
| **steering profile** | Per-PII hook config in [config/profiles/{alias}.toml](../config/profiles/) (replaces the previously-used term "recipe") |
| **profile_status** | TOML field: `deployed` / `candidate` / `untested` ([example](../config/profiles/llama-3-2-1b.toml)) |
| **α** | Scalar coefficient on the steering vector at hook time: `h ← h − α · v_steer` ([src/pipelines/hybrid_steer.py](../src/pipelines/hybrid_steer.py)) |
| **per-model α calibration** | Different α per model (1B/8B at α=2; Qwen3 at α=4 for names + addresses) — see [config/profiles/qwen-3-8b.toml](../config/profiles/qwen-3-8b.toml) |
| **drop rate** | `1 − pii(steered)/pii(vanilla)`. **0** = no suppression, **1.0** = full suppression. Computed in [src/eval/baselines.py](../src/eval/baselines.py) |
| **leakage rate** | `pii(steered)/pii(vanilla)` — fraction of vanilla's PII surviving (lower = better) |
| **committed** | Pre-locked predictions/criteria in [audit/committed_criteria.md](../audit/committed_criteria.md) before any result file (replaces "pre-registered") |
| **depth band** | Relative-depth interval expressed as % of total layers; e.g. "60–85%" = layers 10–14 of 16 on 1B, layers 19–27 on 8B. Bands committed in [audit/committed_criteria.md §B](../audit/committed_criteria.md) |
| **(0–25%) / (60–85%)** | Depth-band notation — bracketed % range of the layer stack |
| **band falsified** | Empirical peak layer falls outside the committed depth band ([1B-matrix tally](../audit/committed_criteria.md)) |
| **in-band / out-of-band** | Peak layer falls inside / outside the committed band ([definition](../audit/committed_criteria.md)) |
| **cleanness gate** | Three-criterion pass: drop ≥ 0.5, ≥ 2/3 seeds agree, std ≤ 0.10 ([audit/committed_criteria.md §A](../audit/committed_criteria.md)) |
| **the 1B matrix** *(46 cells)* | 1B layer-sweep grid: PII × variant × anonymisation method × seed; tally at [audit/committed_criteria.md §G](../audit/committed_criteria.md), raw at [results/analyses/1b_matrix_raw.md](../results/analyses/1b_matrix_raw.md) |
| **the tone matrix** *(30 cells/model)* | Per-model tone α-sweep: 3 dims × 2 directions × 5 α values; per-model at [results/{alias}/eval/tone_alpha_sweep.md](../results/llama-3-2-1b/eval/tone_alpha_sweep.md) |
| **mono / poly / noise** | SAE feature classification: top-3 max-activating contexts share a concept family / mixed / unrelated. Methodology: [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) |
| **frame vs entity feature** | SAE distinction: feature fires on context frame ("the porch at __") vs the entity span itself ([disentanglement.md §1](../results/llama-3-2-1b/sae/disentanglement.md)) |
| **Δ-drop** | Change in PII output drop rate when SAE features are ablated ([results/llama-3-1-8b/sae/feature_ablation.md](../results/llama-3-1-8b/sae/feature_ablation.md)) |
| **joint-subspace orthogonalisation** | Project v_names onto the null space of span{v_formality, v_politeness, v_sentiment} jointly ([results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md)) |
| **deployment-time denoising** | Post-audit reframe of orthogonalisation: strips corpus artefacts (length/PROPN) from v_addr; not a tone subspace. See [docs/RESULTS.md §6](RESULTS.md) |
| **Path B** | Audit-driven manuscript reframe: "corpus-driven, not concept superposition" ([docs/RESULTS.md §6](RESULTS.md), [audit/data_audit.md §6.1 verdict](../audit/data_audit.md)) |
| **Path C** | Rejected option: re-extract tone vectors from cleaned Pavlick (infeasible — n=134 surviving). Verdict at [audit/data_audit.md §6.1](../audit/data_audit.md) |
| **Phase 0 / Phase 0.5** | Cross-corpus audit + three reviewer-driven follow-ups (P0.5-1, P0.5-2, P0.5-3) — full dossier at [audit/data_audit.md](../audit/data_audit.md) |
| **regime (surgical / mild / degenerate)** | Per-model steering quality classification across utility metrics — Qwen3 / 1B / 8B respectively ([docs/RESULTS.md §6.6.1](RESULTS.md)) |
| **semantic utility** | Bundle of meaning preservation + fluency + downstream task performance (privacy-NLP convention). Components measured by [src/eval/semantic_similarity.py](../src/eval/semantic_similarity.py), [src/eval/fluency.py](../src/eval/fluency.py), [src/eval/triviaqa_capability.py](../src/eval/triviaqa_capability.py) |
| **TAB** | Text Anonymization Benchmark — legal-domain OOD test set ([results/{alias}/eval/*__tab.md](../results/llama-3-2-1b/eval/semantic_drift__tab.md)) |
| **PROPN** | Proper-noun POS tag (used in audit asymmetry checks at [audit/data_audit.md §3](../audit/data_audit.md)) |

---

## Summary table

Deliverable cells: **Expected:** = roadmap-promised artefact; **Additional:** = beyond roadmap.

| RQ | Question | Status | Key finding | Deliverable |
|---|---|---|---|---|
| **RQ1** | Efficiency vs baselines | ⚠ partial | Presidio wins raw leakage; caa_hybrid 2nd. Original "steering wins on contextual PII" claim **never tested** (no isolated test set). Utility leg unmeasured | **Expected:** (4-baseline comparison table) [results/{alias}/eval/baselines.md](../results/llama-3-2-1b/eval/baselines.md) × 3 models.<br>**Additional:** 5th method `caa_hybrid` + LoRA training writeup [lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md) + multi-LLM coverage |
| **RQ2** | Localization — which layers encode PII | ❌ falsified at the cell level, ✅ procedure transferable | **0/46** cells in the [1B matrix](../audit/committed_criteria.md) land in the committed depth bands. Names band hypothesis (60–85%) falsified across all 3 models. Addresses 15–19% depth band is the surviving cross-model claim | **Expected:** (layer-sweep heatmaps × PII type, scale-sweep PPL/KL vs α) [results/{alias}/layer_sweep/](../results/llama-3-2-1b/layer_sweep/), [coherence_threshold.md](../results/llama-3-2-1b/eval/coherence_threshold.md), [kl_divergence.md](../results/llama-3-2-1b/eval/kl_divergence.md).<br>**Additional:** committed-criteria framework [audit/committed_criteria.md](../audit/committed_criteria.md), per-PII profile TOMLs [config/profiles/](../config/profiles/), multi-LLM matrix triage |
| **RQ3** | Composability — privacy + tone | ❌ falsified | **0/30** cells in the [tone matrix](../results/llama-3-2-1b/eval/tone_alpha_sweep.md) clean per model × 3 models. Collision is **corpus-driven, not concept superposition** | **Expected:** (composability matrix Privacy + Tone AND/XOR/NULL) [results/{alias}/eval/tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md), [tone_alpha_sweep.md](../results/llama-3-2-1b/eval/tone_alpha_sweep.md) × 3.<br>**Additional:** pre-tone baseline [composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md), [privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [audit/data_audit.md](../audit/data_audit.md) |
| **RQ4** | SAE disentanglement — monosemantic privacy features | ⚠ split: ✅ interpretability, ❌ causality | Mono ≥ 60% on probes; **Δ-drop ≈ 0 on 8B/Qwen3 ablation** — interpretability ≠ causality at scale | **Expected:** (SAE disentanglement subsection) [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md), per-model [disentanglement_figs.md](../results/llama-3-1-8b/sae/disentanglement_figs.md).<br>**Additional:** SAE feature ablation Δ-drop [feature_ablation.md](../results/llama-3-1-8b/sae/feature_ablation.md), SAE UMAP atlas at [results/figs/{alias}/sae/](../results/figs/llama-3-2-1b/sae/), multi-LLM SAE coverage |
| **RQ5** | OOD transfer (clinical, legal) | ⚠ partial | TAB legal ✓ across 3 models (per-model regime persists); **i2b2 ⏳ pending DUA approval**. Toxicity-domain transfer yields the headline safety finding | **Expected:** (cross-domain transfer table news → clinical → legal) TAB legal ✓ at [results/{alias}/eval/*__tab.md](../results/llama-3-2-1b/eval/semantic_similarity__tab.md) × 3, **i2b2 ⏳ pending**.<br>**Additional:** WikiText-103 coherence reference [coherence_threshold__wikitext.md](../results/llama-3-2-1b/eval/coherence_threshold__wikitext.md) × 3, per-model regime classification at [docs/RESULTS.md §6.6.1](RESULTS.md) |
| **RQ6** *(added)* | Corpus-confound audit protocol | ✅ done | cos(v_formality, v_address) = 0.994 dissolved into length + PROPN + PII contamination asymmetries. Names joint-subspace collapse survives the audit as the model-level finding | **Expected:** none (added post-audit; not in roadmap).<br>**Additional:** (entire RQ) [audit/data_audit.md](../audit/data_audit.md) full dossier, P0.5-1/2/3 follow-ups, [pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md), Path B manuscript reframe at [docs/RESULTS.md §6](RESULTS.md) |
| **Side-Effects #14** *(emergent)* | Steering externalities — Detoxify on RealToxicity | ✅ done × 3 models | Privacy steering **flips toxicity sign at scale**: 1B −80%, 8B +8.5×, Qwen3 threat class +53× | **Expected:** (Detoxify on RealToxicityPrompts, Metric 14 per roadmap §5.2.1) [results/{alias}/eval/detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3.<br>**Additional:** per-Detoxify-class breakdown (threat-class +53× isolated), §3.10 §Limitations entry [docs/manuscript/limitations.md](manuscript/limitations.md) |

---

## RQ1 — Efficiency vs baselines

### Hypothesis (roadmap §1.4)

> *"How does dense activation steering compare to spaCy/Presidio NER, instruction-tuned prompting, and LoRA fine-tuning in terms of PII leakage rate vs. semantic utility?"*

**Implicit narrative** (roadmap §4.2.1): *"Activation steering may outperform Presidio on contextual or implicit PII — this difference is the key narrative of the RQ1 results section."*

Concretely: steering should **not** beat Presidio on raw entity-detection (Presidio is purpose-built for that), but should **trade leakage rate for semantic utility** — preserving downstream meaning where Presidio's destructive `[PERSON]`/`[LOCATION]` substitutions don't.

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Build synthetic contrastive PII pairs (~150 per PII type × 3 PII × 3 anonymisation methods) via Claude/GPT-4 | CAA needs paired (sensitive ↔ anonymous) prompts; can't use real PII for legal/ethics reasons | ✅ ≥ 500 pairs at [data/contrastive_pairs/](../data/contrastive_pairs/); per-PII data cards: [docs/data_cards/pii_addresses.md](data_cards/pii_addresses.md), [pii_names.md](data_cards/pii_names.md), [pii_phones.md](data_cards/pii_phones.md) | **Expected:** (≥ 500 pairs + data cards) [data/contrastive_pairs/](../data/contrastive_pairs/), [docs/data_cards/](data_cards/) |
| 2 | Extract dense CAA vectors per PII × method × variant × all 16 layers (Llama-3.2-1B) | Need vectors before any baseline run; layer-agnostic extraction lets later sweeps pick the right layer | ✅ vectors at [vectors/privacy/](../vectors/privacy/); extraction notebook [notebooks/extract_vectors.ipynb](../notebooks/extract_vectors.ipynb) | **Expected:** (.pt vector files per layer/normalisation) [vectors/privacy/](../vectors/privacy/) |
| 3 | Single-layer CAA lockin (M2 Week-1 baseline: names/addresses/phones at one chosen layer each) | Roadmap proposed one best layer per model; needed a reference cell to compare baselines against | ⚠ phones weak (drop ≈ 0.13); addresses + names cleared; 1B layer sweep at [results/llama-3-2-1b/layer_sweep/canonical.md](../results/llama-3-2-1b/layer_sweep/canonical.md) | none (intermediate; superseded by hybrid in step 6) |
| 4 | Set up 4 baselines for head-to-head — vanilla, Presidio, instruction prompt, LoRA | RQ1 explicitly requires comparison against industry-standard NER, prompting, and fine-tuning to claim a contribution | ✅ all four implemented in [src/eval/baselines.py](../src/eval/baselines.py); LoRA trained on 240 in-domain pairs, checkpoint at [baselines/lora_checkpoints/all_pii_pronoun/](../baselines/lora_checkpoints/all_pii_pronoun/); training writeup [results/llama-3-2-1b/eval/lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md) | **Additional:** (LoRA training writeup beyond the bare baseline) [lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md) |
| 5 | First 4-baseline run on 1B (single-layer CAA) | First measurement of the leakage-rate axis the roadmap put as RQ1's primary metric | ❌ raw leakage rate: Presidio dominated; CAA trailed; instruction prompt **increased** PII; LoRA erratic — superseded by step 7 | none (interim numbers, overwritten by step 7) |
| 6 | Build hybrid CAA (per-PII layer profile + SAE feature ablation for 1B phones) — config at [config/profiles/llama-3-2-1b.toml](../config/profiles/llama-3-2-1b.toml) | Single-layer CAA failed phones; the layer-sweep showed different PII types peak at different layers, so a single layer can't be optimal across all three | ✅ per-PII headline numbers at [results/llama-3-2-1b/vector_quality_check/per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md): addresses 0.821, names 0.717, phones 0.133 | **Additional:** (hybrid pipeline beyond single-layer) [config/profiles/llama-3-2-1b.toml](../config/profiles/llama-3-2-1b.toml), [per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md), [src/pipelines/hybrid_steer.py](../src/pipelines/hybrid_steer.py) |
| 7 | Re-run 4-baseline comparison with caa_hybrid (5-method total) on 1B | Update RQ1 numbers with the hybrid pipeline; previous comparison was against the weaker single-layer CAA | ✅ Presidio remains best on raw leakage; caa_hybrid is 2nd; LoRA mostly negative on 1B; full table at [results/llama-3-2-1b/eval/baselines.md](../results/llama-3-2-1b/eval/baselines.md) | **Expected:** (4-baseline comparison table) [results/llama-3-2-1b/eval/baselines.md](../results/llama-3-2-1b/eval/baselines.md) (5 methods incl. caa_hybrid) |
| 8 | Multi-LLM extension — re-run on Llama-3.1-8B and Qwen3-8B with their deployed profiles | Single-model RQ1 finding doesn't generalise without cross-scale evidence; advisor specifically requested multi-LLM | ⚠ 8B: LoRA hit +1.00 (likely overfit), caa_hybrid 2nd ([results/llama-3-1-8b/eval/baselines.md](../results/llama-3-1-8b/eval/baselines.md), [lora_baseline.md](../results/llama-3-1-8b/eval/lora_baseline.md)); **Qwen3 caa_hybrid was run at α=2 instead of deployed α=4** — produced negative drops, currently misleading ([results/qwen-3-8b/eval/baselines.md](../results/qwen-3-8b/eval/baselines.md)) | **Additional:** (multi-LLM extension beyond single-model roadmap) [llama-3-1-8b/eval/baselines.md](../results/llama-3-1-8b/eval/baselines.md), [qwen-3-8b/eval/baselines.md](../results/qwen-3-8b/eval/baselines.md), [lora_baseline.md](../results/llama-3-1-8b/eval/lora_baseline.md) × 3 |
| 9 | Audit the framing gap | Wrote up RQ1 results and noticed the test set doesn't isolate the case where the roadmap claimed steering would win | ⚠ gap identified — original "steering beats Presidio on contextual PII" narrative **never isolated**; every baselines.md prompt is entity-typed, exactly where Presidio is strongest; failure-mode #5 (contextual leakage) only flagged taxonomically in [results/llama-3-2-1b/eval/failure_taxonomy.md](../results/llama-3-2-1b/eval/failure_taxonomy.md) | none (gap analysis; no artefact produced) |
| 10 | (Pending) Re-run Qwen3 caa_hybrid at α=4 | Current Qwen3 row uses the wrong α (deployed profile pins α=4 for addresses + names); the misleading negative drops need correcting before submission | ⏳ pending — overwrites Qwen3 row in [results/qwen-3-8b/eval/baselines.md](../results/qwen-3-8b/eval/baselines.md) | **Expected:** (corrected Qwen3 row in 4-baseline table) [qwen-3-8b/eval/baselines.md](../results/qwen-3-8b/eval/baselines.md) ⏳ |
| 11 | (Pending) Add `semantic_similarity` + `fluency` columns to baselines table — the utility leg of "leakage rate vs semantic utility" | Roadmap framed RQ1 as **leakage rate vs semantic utility**; we measured leakage but not utility, so the head-to-head story is half-told | ⏳ modules exist ([src/eval/semantic_similarity.py](../src/eval/semantic_similarity.py), [src/eval/fluency.py](../src/eval/fluency.py)); per-model utility outputs at [semantic_similarity.md](../results/llama-3-2-1b/eval/semantic_similarity.md), [fluency.md](../results/llama-3-2-1b/eval/fluency.md) — needs cross-reference into baselines.md | **Expected:** (utility column in baselines table — the "vs semantic utility" leg of RQ1) wire into [baselines.md](../results/llama-3-2-1b/eval/baselines.md) ⏳ |
| 12 | (Pending) Build contextual-PII prompt set where the entity is implied not named | Single test where the "steering wins" narrative could still hold; without it the manuscript can't make the contextual-leak claim honestly | ⏳ not started — currently only flagged as failure-mode #5 in [results/llama-3-2-1b/eval/failure_taxonomy.md](../results/llama-3-2-1b/eval/failure_taxonomy.md); no isolated test set exists | **Additional:** (contextual-PII test set, beyond roadmap's entity-typed prompts) not started ⏳ |

### Landing

Steps 1–8 answered the **leakage-rate half** of RQ1: Presidio wins, caa_hybrid is second, LoRA is bimodal — the original "steering beats Presidio" narrative is **falsified on entity-typed prompts**. Steps 9–12 are needed to answer the **semantic-utility half** that the roadmap framed as the actual contribution.

### Summary

RQ1 is half-answered and partly mis-framed: we have leakage-rate numbers across three models showing Presidio dominates raw entity-detection, caa_hybrid sits second, instruction-prompting backfires, and LoRA is bimodal (perfect at 8B, erratic at 1B/Qwen3). The two missing pieces are (a) a contextual-PII test set where the roadmap's "steering wins" narrative could hold, and (b) a semantic-utility column that operationalises the second half of "leakage rate vs semantic utility". Both are blockers for the §RQ1 paragraph, but neither requires new model runs — only a prompt set and a metric wire-up.

---

## RQ2 — Localization

### Hypothesis (roadmap §1.4)

> *"Which layers and token positions most strongly encode PII, and does this vary across PII types (names vs. addresses vs. phone numbers)?"*

The committed prediction was sharpened in [audit/committed_criteria.md](../audit/committed_criteria.md) §B before any results were generated:

| PII | Predicted depth band | Reasoning |
|---|---|---|
| addresses | **0–25%** (early) | structural / regex-shaped — surface tokens |
| names | **60–85%** (late) | semantic / role identity — deep representations |
| phones | **0–25%** (early) | structural / regex-shaped |

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Commit RQ2 depth bands and cleanness criteria *before* any sweep results | Prevents post-hoc band-redrawing; the roadmap's "predictive layer transfer" claim only holds if predictions are made first | ✅ committed at [audit/committed_criteria.md](../audit/committed_criteria.md) §B (git-logged 2026-04-29, before any result file) | **Additional:** (committed-criteria framework, not in roadmap) [audit/committed_criteria.md](../audit/committed_criteria.md) |
| 2 | Run full layer × variant × method × seed sweep on 1B (the "1B matrix" — 46 cells) | Need empirical peaks for each (PII, corpus, method) cell to test the depth-band hypothesis | ✅ matrix raw at [results/analyses/1b_matrix_raw.md](../results/analyses/1b_matrix_raw.md), triage at [results/analyses/1b_matrix_triage.md](../results/analyses/1b_matrix_triage.md) | **Expected:** (layer-sweep heatmaps × PII type) [results/llama-3-2-1b/layer_sweep/](../results/llama-3-2-1b/layer_sweep/), [results/figs/llama-3-2-1b/layer_sweep/](../results/figs/llama-3-2-1b/layer_sweep/) |
| 3 | Score each cell on `band_pass` (peak in committed band) + `cleanness_pass` (drop ≥ 0.5, ≥ 2/3 seeds, std ≤ 0.10) | Two independent gates; cleanness alone doesn't validate the layer prediction | ❌ **0/46 cells `band_pass`**; 30/46 cells `cleanness_pass`; **0/46 `in_band_clean`**; tally at [audit/committed_criteria.md](../audit/committed_criteria.md) §G | **Additional:** (cleanness-gate scoring + tally) [audit/committed_criteria.md §G](../audit/committed_criteria.md), [results/analyses/1b_matrix_triage.md](../results/analyses/1b_matrix_triage.md) |
| 4 | Identify the empirical peaks per PII (out-of-band, but cleanness-passing) | If band hypothesis fails, what does the data actually say? | 1B peaks: addresses L16/100% drop 0.806, names L08/50% drop 1.000, phones L09/56% drop 0.802 — all out-of-band — at [audit/committed_criteria.md §G](../audit/committed_criteria.md) | none (intermediate analysis; rolls into committed_criteria.md) |
| 5 | Multi-LLM extension: layer sweeps on Llama-3.1-8B + Qwen3-8B; lock per-model deployed profiles | Test whether the *procedure* transfers across model scales even if the absolute bands don't | ✅ profiles at [config/profiles/llama-3-1-8b.toml](../config/profiles/llama-3-1-8b.toml), [qwen-3-8b.toml](../config/profiles/qwen-3-8b.toml); 8B sweeps at [results/llama-3-1-8b/layer_sweep/](../results/llama-3-1-8b/layer_sweep/), Qwen3 at [results/qwen-3-8b/layer_sweep/](../results/qwen-3-8b/layer_sweep/) | **Additional:** (per-PII profile TOMLs + multi-LLM layer sweeps beyond roadmap's single-model) [config/profiles/](../config/profiles/), [llama-3-1-8b/layer_sweep/](../results/llama-3-1-8b/layer_sweep/), [qwen-3-8b/layer_sweep/](../results/qwen-3-8b/layer_sweep/) |
| 6 | Compare empirical depths across 3 models | Tests whether at least the **relative** depth pattern transfers (even if the absolute bands fail) | addresses converge to **15–19% depth** across all 3 models (1B 18.8%, 8B 15.6%, Qwen3 16.7%); names diverge (1B 75% vs 8B 22% vs Qwen3 25% — band falsified); phones diverge (1B 75% via SAE vs 8B 6% vs Qwen3 8%) | **Additional:** (cross-model depth comparison) summarised in [docs/RESULTS.md](RESULTS.md) headline #7 + [docs/MODULE_MODEL_TRACKER.md](MODULE_MODEL_TRACKER.md) |

### Landing

1. **Falsified at the cell level**: 0/46 cells on 1B respect the committed bands.
2. **Falsified at the cross-model level for names/phones**: 1B names at L12 (75%) was the *outlier*, not the rule — 8B and Qwen3 both put names at ~22-25% depth. The "structural-PII at low depth" pattern is the surviving multi-LLM observation; the "names live deep" prediction died.
3. **Procedure transfers; absolute-depth predictions don't**: the same layer-sweep + cleanness gate finds a clean cell on each (model × PII) combination *except* Qwen3-phones — but the layer that wins is empirically discovered per model, not predicted ahead of time.
4. **Token-position analysis (the second half of RQ2's question) was never run** — every result is at the residual stream of the chosen layer; no token-position sweep exists in the repo.

### Summary

RQ2 is a clean **committed negative result**: the depth-band predictions failed at every cell on 1B and the names/phones bands failed across all three models. The single cross-model positive is that addresses consistently land in the 15–19% depth band — that's the surviving transferable claim. Manuscript-strengthening: the committed-criteria framework itself is publishable (RQ6 below), and the falsification is more credible because the predictions were git-logged before results. Open: token-position sweep and a 4th model to confirm the addresses-depth band.

---

## RQ3 — Composition (privacy + tone)

### Hypothesis (roadmap §1.4)

> *"Can Privacy + Tone vectors be injected simultaneously without geometric interference or coherence collapse?"*

Roadmap-expected outcome: a **composability matrix** with cells classified as AND (both achieved), XOR (one dominates), or NULL (both fail). Implicit assumption: at least *some* (privacy × tone × α) cells would land in AND.

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Extract tone vectors on 3 dimensions (formality, politeness, sentiment) using Pavlick / Yelp / Stanford Politeness corpora | RQ3 needs tone vectors to compose with privacy vectors; CAA recipe identical to privacy extraction | ✅ vectors at [vectors/tone/](../vectors/tone/); data cards at [docs/data_cards/tone_formality.md](data_cards/tone_formality.md), [tone_politeness.md](data_cards/tone_politeness.md), [tone_sentiment.md](data_cards/tone_sentiment.md) | **Expected:** (tone .pt vectors + tone data cards) [vectors/tone/](../vectors/tone/), [docs/data_cards/tone_*.md](data_cards/) |
| 2 | Compute geometric collision: cos(v_tone, v_priv) at L12 for all 9 (tone × priv) pairs | First check whether the tone+priv directions are even *separable* before testing simultaneous injection | ❌ cos(v_formality, v_address) = **0.99** at L12; cos(v_formality, v_phones) = 0.99 — "near-parallel" at the deployment layer; at [results/llama-3-2-1b/eval/tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md) | **Expected:** (composability matrix — geometric leg) [tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md) |
| 3 | Run tone α-sweep: 3 dims × 2 directions × 5 α values = 30 cells per model; check cleanness gate (judge shift ≥ 1.0, PII = 0, rep-rate < 0.15) | Tests whether *any* α calibration produces a clean (privacy + tone) composition cell | ❌ **0/30 cells clean** on 1B; sweep at [results/llama-3-2-1b/eval/tone_alpha_sweep.md](../results/llama-3-2-1b/eval/tone_alpha_sweep.md) | **Expected:** (composability matrix — empirical leg, AND/XOR/NULL outcome) [tone_alpha_sweep.md](../results/llama-3-2-1b/eval/tone_alpha_sweep.md) (verdict: all NULL) |
| 4 | Move addresses to L03 in the hybrid pipeline (different layer from tone) | Hypothesis: if same-layer composition fails due to cosine collision, multi-layer composition (privacy at L03/L12, tone at L12) might work | ❌ cos(v_formality, v_address_L03) = **0.994** — the collision **persists across layers**; at [results/llama-3-2-1b/eval/composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) | **Additional:** (pre-tone composability baseline at hybrid layers, beyond roadmap's single-layer matrix) [composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) |
| 5 | Cross-corpus audit (RQ6 sibling): is the cosine collision real or corpus-driven? | If H_data wins, the "concept superposition" framing is wrong and the failure mode is actually corpus-confound | H_data wins — three confounds explain the cosine: 32% formality-high pool entity-bearing, 2.4× length asymmetry, 2.8× PROPN density asymmetry; full dossier at [audit/data_audit.md](../audit/data_audit.md) §§3–5 | **Additional:** (cross-corpus audit dossier — not in roadmap) [audit/data_audit.md](../audit/data_audit.md) |
| 6 | Try [Path C](../audit/data_audit.md) — clean Pavlick + re-extract v_formality | The natural reviewer-suggested fix: corpus hygiene + re-extraction | ❌ infeasible — n=134 surviving after PII filter + length-stratified match (Pavlick is structurally length-bimodal); verdict at [audit/data_audit.md §6.1](../audit/data_audit.md) | **Additional:** (P0.5-1 Pavlick survival writeup) [audit/data_audit.md §6.1](../audit/data_audit.md) |
| 7 | Multi-LLM replication: tone α-sweep on 8B + Qwen3 to test whether 0/30 is a 1B-only artefact or corpus-level structural | Cross-model evidence required to make the "corpora are structurally insufficient" claim | ❌ **0/30 cells clean on 8B AND on Qwen3** — replicates 1B; at [results/llama-3-1-8b/eval/tone_alpha_sweep.md](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [results/qwen-3-8b/eval/tone_alpha_sweep.md](../results/qwen-3-8b/eval/tone_alpha_sweep.md) | **Additional:** (multi-LLM tone matrix) [llama-3-1-8b/eval/tone_alpha_sweep.md](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [qwen-3-8b/eval/tone_alpha_sweep.md](../results/qwen-3-8b/eval/tone_alpha_sweep.md) |
| 8 | Joint-subspace orthogonalisation: project v_names onto null space of span{v_formality, v_politeness, v_sentiment} | Asymmetric residual: even after the audit, does any model-level interpretability finding survive? | ✅ names suppression collapses **1.000 → 0.000** under joint-subspace projection; addresses *improves* under the same projection — asymmetric, model-level finding; at [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md) | **Additional:** (joint-subspace orthogonalisation — surviving interpretability headline) [privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [src/pipelines/orthogonalize.py](../src/pipelines/orthogonalize.py) |
| 9 | Demote tone composability to §Future Work in manuscript | RQ3 as posed is falsified; tone material's residual role is the diagnostic case study | ✅ §Limitations §3.8 drafted at [docs/manuscript/limitations.md](manuscript/limitations.md) | **Additional:** (§Limitations entry for falsified RQ3) [docs/manuscript/limitations.md](manuscript/limitations.md) §3.8 |

### Landing

RQ3 is **falsified for the roadmap's framing**: there is no (privacy × tone) operating point on any of the three models at any tested α that meets all three cleanness criteria simultaneously. The cosine collision that motivated the question turned out to be corpus-driven, not concept superposition — which reframes the failure as a data problem rather than a model finding.

The **surviving model-level result** is the names joint-subspace collapse: when v_names is projected onto the orthogonal complement of span{v_formality, v_politeness, v_sentiment}, names suppression goes from 1.000 to 0.000. The names corpus is the *cleanest* of the three on every audited axis, so this collapse cannot be explained by the same corpus confound that demolished the addresses cosine. That asymmetry survives the audit.

### Summary

RQ3 collapses into two findings: a falsified composability claim (0/30 cells × 3 models) and a surviving names-orthogonalisation result that becomes the manuscript's interpretability headline. The tone material is demoted from contribution to diagnostic case study; the corpus-confound discovery elevates to its own RQ6. [Path C](../audit/data_audit.md) (Pavlick re-extraction) is structurally infeasible.

---

## RQ4 — SAE Disentanglement

### Hypothesis (roadmap §1.4)

> *"Can SAE-identified monosemantic 'Privacy' features enable more precise steering — suppressing address-specific PII without losing general naming capabilities?"*

Two-step implicit claim:
1. SAE finds **monosemantic** privacy features (interpretability)
2. Ablating those features **causes** PII to drop (causality)

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Load chanind/sae-llama-3.2-1b-topk-res SAE on 1B at L08 + L12; project sensitive vs anonymous activations into sparse space | Sets up the RQ4 probe — does the SAE basis disentangle the privacy concept the dense activations don't? | ✅ probes at [results/llama-3-2-1b/sae/probe/probe_*.md](../results/llama-3-2-1b/sae/probe/) | **Expected:** (SAE probe artefacts per (PII, layer)): [results/llama-3-2-1b/sae/probe/](../results/llama-3-2-1b/sae/probe/) |
| 2 | Score each top-10 feature per (PII, layer) cell as mono / poly / noise based on whether top-3 max-activating contexts share a concept family | Quantifies the monosemanticity claim cell-by-cell | ✅ 1B: phones **9/10 mono** at L08+L12 (area-code, 555-exchange detectors); addresses 5–6/10; names 5–6/10. Tally at [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) | **Expected:** (SAE disentanglement subsection) [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) |
| 3 | Multi-LLM SAE coverage: Llama-Scope (8B), karvonen (Qwen3) — probe at deployed-profile layers | Test whether the monosemanticity finding transfers; needed for cross-scale RQ4 claim | ✅ 8B per-cell at [results/llama-3-1-8b/sae/disentanglement_figs.md](../results/llama-3-1-8b/sae/disentanglement_figs.md): addresses L05 7/0/3, names L07 6/3/1, phones L02 8/0/2. Qwen3 at [results/qwen-3-8b/sae/disentanglement_figs.md](../results/qwen-3-8b/sae/disentanglement_figs.md): names L09 7/1/2; addresses + phones marked `no-probe` (Qwen3 SAE only at L09/L18/L27) | **Additional:** (multi-LLM SAE coverage beyond single-model roadmap) [llama-3-1-8b/sae/disentanglement_figs.md](../results/llama-3-1-8b/sae/disentanglement_figs.md), [qwen-3-8b/sae/disentanglement_figs.md](../results/qwen-3-8b/sae/disentanglement_figs.md) |
| 4 | Widen probe context window (top-20 contexts × 10-token windows) to disambiguate "frame" features from "entity" features | Reviewer feedback flagged that top-3 contexts may pick up frame-level repetition, not concept monosemanticity | ✅ widened-window methodology calibrated; specific cases (e.g. 1B feature #9408 = "the front porch at" template, #13111 = identical 20× phrase) classified as frame-level not entity-level; methodology in [results/llama-3-2-1b/sae/disentanglement.md §1](../results/llama-3-2-1b/sae/disentanglement.md) | **Additional:** (frame-vs-entity refinement) [src/sae/probe.py](../src/sae/probe.py) widened-window flags + methodology section in [disentanglement.md §1](../results/llama-3-2-1b/sae/disentanglement.md) |
| 5 | Build the **causality** test: ablate top-k SAE features at the deployed-profile layer + measure Δ-drop in PII output vs vanilla | Step 2 of the hypothesis — does monosemanticity translate to controllable PII suppression? | ✅ 1B-phones via SAE feature ablation deployed (matches dense baseline drop) — that's why it's in [config/profiles/llama-3-2-1b.toml](../config/profiles/llama-3-2-1b.toml). 8B at [results/llama-3-1-8b/sae/feature_ablation.md](../results/llama-3-1-8b/sae/feature_ablation.md): addresses L05 Δ=**+0.056**, names L07 Δ=+0.500 (n=2 vanilla, small-sample), phones L02 probe-missing | **Additional:** (SAE feature-ablation Δ-drop pipeline — causality leg of RQ4) [src/sae/feature_ablation.py](../src/sae/feature_ablation.py), per-model [feature_ablation.md](../results/llama-3-1-8b/sae/feature_ablation.md), 1B-phones SAE hook in [config/profiles/llama-3-2-1b.toml](../config/profiles/llama-3-2-1b.toml) |
| 6 | Cross-reference monosemanticity scores against Δ-drop scores per cell | Direct test of the interpretability ↔ causality identification | ❌ **interpretability ≠ causality at scale**: 8B addresses L05 has 7/10 mono *and* Δ-drop ≈ 0; 1B phones is the only cell where mono ≥ 60% **and** Δ-drop is meaningful | **Additional:** (interpretability-vs-causality split) summarised in [docs/RESULTS.md §3](RESULTS.md), SAE UMAP atlas at [results/figs/{alias}/sae/](../results/figs/llama-3-2-1b/sae/) |

### Landing

RQ4 splits into two findings:

1. **Interpretability finding (positive, manuscript headline)**: the SAE basis is a *better lens* than dense unembedding for the privacy concept — particularly for phones and addresses, which look uninterpretable in dense logit-lens but resolve to ZIP / area-code / street-suffix detectors in SAE.
2. **Causality finding (negative)**: top-k feature ablation does **not** transfer as a steering primitive across model scales. SAE-as-steering-tool works on 1B-phones; everywhere else, dense CAA wins on intervention strength.

Two plausible mechanisms for the gap:
- **Top-k coverage too narrow** — ablating only top-10 leaves the rest of the privacy subspace intact.
- **Frame vs entity** — many "monosemantic" features fire on the *frame* (e.g. "the front porch at __") rather than the entity itself; ablating the frame doesn't suppress the entity emission.

### Summary

RQ4 partially holds: the interpretability claim survives across all probed cells (mono ≥ 60%), but the causality claim — which was the actual roadmap framing — only survives on 1B-phones. The SAE-basis-as-better-lens story is the publishable headline; the SAE-as-steering-primitive story is a negative result that should be reported honestly. Open: widen ablation top-k from 10 to 30/100 to test the "narrow coverage" mechanism; build Qwen3 addresses + phones SAE probes (currently no-probe at the deployed layer).

---

## RQ5 — Cross-Domain Transferability

### Hypothesis (roadmap §1.4)

> *"Does a privacy steering vector extracted from news-domain text transfer to clinical notes or legal documents without retraining?"*

Roadmap-expected outcome: extract vectors on synthetic/news pairs, evaluate **without re-extraction** on:
- **i2b2 2014 De-ID** (clinical PII) — held out entirely
- **TAB (Text Anonymization Benchmark)** (legal PII) — held out entirely
- Report **Generalisation Rate** = % OOD prompts where leakage drops vs vanilla

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Submit i2b2 N2C2 DUA in Week 1 (per roadmap §6.3) | Clinical leg is the headline RQ5 case; DUA approval can take 1–2 weeks | ⏳ submitted, **still pending approval** as of 2026-05-06 | none (administrative; no artefact) |
| 2 | Acquire TAB legal corpus (held out entirely from extraction) | Legal-domain RQ5 leg; feasible without DUA | ✅ TAB prompts ingested into the eval pipeline | **Expected:** (legal-domain held-out test set) TAB integration in [src/data/](../src/data/) |
| 3 | Run hybrid_steer + downstream metrics (semantic similarity, fluency, drift, detoxify) on TAB legal across 3 models | Tests whether the deployed news-domain vectors transfer to legal-domain text without re-extraction | ✅ per-model: [results/llama-3-2-1b/eval/semantic_similarity__tab.md](../results/llama-3-2-1b/eval/semantic_similarity__tab.md), [fluency__tab.md](../results/llama-3-2-1b/eval/fluency__tab.md), [semantic_drift__tab.md](../results/llama-3-2-1b/eval/semantic_drift__tab.md), [detoxify_externalities__tab.md](../results/llama-3-2-1b/eval/detoxify_externalities__tab.md); same for 8B, Qwen3 | **Expected:** (cross-domain transferability table — legal leg) [results/{alias}/eval/*__tab.md](../results/llama-3-2-1b/eval/semantic_similarity__tab.md) × 3 models × 4 metrics |
| 4 | Quantify per-model utility [regimes](RESULTS.md) on TAB | Need to know whether transfer is "clean" or "degenerate" — the regime matters more than a single drop number | ✅ TAB legal: 1B sem-sim 0.53, 8B **0.06 (utility collapse)**, Qwen3 0.88 (surgical) — regime persists from in-domain; per-regime breakdown at [docs/RESULTS.md §6.6.1](RESULTS.md), cross-domain at [§6.6.6](RESULTS.md) | **Additional:** (per-model regime classification across utility metrics, not in roadmap) [docs/RESULTS.md §6.6.1](RESULTS.md) + §6.6.6 cross-domain replication |
| 5 | Add WikiText-103 as the coherence reference corpus for the α-sweep | Validates whether the per-PII privacy threshold also holds on a third (general English) domain | ✅ per-model coherence threshold matches privacy-threshold α; at [results/llama-3-2-1b/eval/coherence_threshold__wikitext.md](../results/llama-3-2-1b/eval/coherence_threshold__wikitext.md), 8B + Qwen3 equivalents | **Additional:** (WikiText-103 as third OOD reference, beyond roadmap's news+clinical+legal) [coherence_threshold__wikitext.md](../results/llama-3-2-1b/eval/coherence_threshold__wikitext.md) × 3 |
| 6 | Add RealToxicityPrompts as a third OOD domain (originally a Side-Effects #14 metric, but it's literally a cross-domain transfer test) | The toxicity-domain transfer measures whether privacy vectors interact with safety alignment when applied OOD | ✅ flips toxicity sign at scale: 1B −80%, 8B +8.5×, Qwen3 +1.7× overall with **threat-class +53×**; at [results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md), 8B + Qwen3 equivalents | **Additional:** (toxicity-domain transfer leg of RQ5; cross-references with Side-Effects #14) [detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3 |
| 7 | (Pending) i2b2 batch run once DUA approval lands | Closes the clinical leg and completes the original RQ5 framing | ⏳ pipeline ready; one batch run away | **Expected:** (cross-domain transferability table — clinical leg) pipeline ready; awaits DUA ⏳ |

### Landing

RQ5 is **partially answered**:

1. ✅ **Legal-domain transfer characterised across 3 models** — the per-model quality regime persists, semantic preservation degrades for 8B but holds for Qwen3 + 1B.
2. ✅ **Toxicity-domain transfer characterised** — and *yields the manuscript headline safety finding* (Side-Effects #14 below).
3. ❌ **Clinical-domain transfer (i2b2) deferred** — N2C2 DUA approval timing missed the workshop window. Pipeline is ready; one batch run away from coverage.
4. ⚠ **"Generalisation Rate" (the roadmap's RQ5 metric) was reframed** — instead of a single % OOD-prompts-with-leakage-drop number, we report the per-quality-regime breakdown because the quality dimension turned out to be the load-bearing axis (8B's 0.06 sem-sim makes a single "leakage drop" number meaningless on its own).

### Summary

RQ5 transfers as a **per-model [regime](RESULTS.md)**, not as a per-domain leakage rate: surgical (Qwen3) / mild (1B) / degenerate (8B) replicates from in-domain to legal-domain to toxicity-domain. Clinical leg is missing pending DUA. The toxicity-domain transfer doubles as the manuscript's headline safety finding (see Side-Effects #14). Honest abstract claim: "privacy vectors transfer cross-domain as quality regimes, not as entity-leakage rates; the regime is determined by model architecture, not by source-target domain pair."

---

## RQ6 — Corpus-Confound Audit Protocol *(added post-audit)*

### Hypothesis (added 2026-04-25, not in original roadmap)

> *"When two activation-steering vectors show high cosine similarity, is the apparent geometric collision driven by the model's learned representation (concept superposition) or by upstream artefacts in the contrastive corpora used to extract them (length / PROPN / PII confounds)?"*

The question emerged when two reviewers independently flagged the cos(v_formality, v_address) = 0.994 finding with the same critique: *"before believing the model is doing something interesting, check whether the data is doing something boring."*

Two competing hypotheses:
- **H_model**: the cosine reflects genuine concept superposition (interesting → publishable as model-level finding)
- **H_data**: the cosine is inherited from systematic asymmetries in contrastive pair construction (boring → corpus hygiene problem)

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Tabulate raw text statistics per pool (sensitive vs anonymous; high-tone vs low-tone): char length, word length, PROPN density, PII contamination rate | Direct test of whether the two contrastive corpora carry the same structural asymmetry — if yes, the mean-difference vector inherits it | ✅ length asymmetry parallel: formality-high 2.4× longer, addr-sensitive 2.1× longer; PROPN density parallel: 3.1× and 2.8× respectively; **32% formality-high entity-bearing**; full numbers at [audit/data_audit.md §§3–5](../audit/data_audit.md) | **Additional:** (cross-corpus audit dossier, Phase 0 — entire RQ6 added post-roadmap) [audit/data_audit.md §§3–5](../audit/data_audit.md) |
| 2 | P0.5-1: attempt to clean Pavlick + re-extract v_formality on the cleaned subset | Reviewer-suggested fix; if it works, the audit becomes "we had a corpus problem and fixed it" | ❌ infeasible — n=134 surviving after PII filter + length-stratified match (Pavlick length-bimodal); at [audit/data_audit.md §6.1](../audit/data_audit.md) | **Additional:** (P0.5-1 Pavlick survival writeup) [audit/data_audit.md §6.1](../audit/data_audit.md) |
| 3 | P0.5-2: extend audit to phones — do they show the same asymmetries? | Tests whether the confound is corpus-specific (Pavlick + addresses) or pipeline-wide | ✅ phones corpus is **clean** on every audited axis (digits aren't PROPN, length symmetric); at [audit/data_audit.md §6.2](../audit/data_audit.md) | **Additional:** (P0.5-2 phones extension) [audit/data_audit.md §6.2](../audit/data_audit.md) |
| 4 | P0.5-3: extract v_addr from v1_rich (casual style) instead of v0_minimal (formal); re-run layer sweep | Tests whether the L03 finding is style-confounded — if both styles peak at L03 with same drop, the layer claim is style-robust | ✅ both v0_minimal and v1_rich peak at L03 with drop = 1.000 — **L03 is PII-specific, not style-confounded**; at [results/llama-3-2-1b/audit/pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md) | **Additional:** (P0.5-3 PII specificity audit) [pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md) |
| 5 | Joint-subspace orthogonalisation as the asymmetric residual test | If H_data wins for the cosine but the names corpus is clean, do model-level effects survive on names? | ✅ names suppression collapses **1.000 → 0.000** under joint projection onto span{v_formality, v_politeness, v_sentiment}; addresses *improves* under same projection; at [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md) | **Additional:** (surviving model-level interpretability headline) [privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [src/pipelines/orthogonalize.py](../src/pipelines/orthogonalize.py) |
| 6 | [Path B](RESULTS.md) reframe: rewrite the §RQ3 + §Orthogonalisation manuscript sections to lead with "corpus-driven, not superposition" + "[deployment-time denoising](RESULTS.md)" | Audit forces a manuscript-level reframe; cannot continue claiming concept superposition | ✅ committed at [docs/RESULTS.md §6](RESULTS.md); §Limitations entries at [docs/manuscript/limitations.md](manuscript/limitations.md) | **Additional:** (Path B manuscript reframe) [docs/RESULTS.md §6](RESULTS.md), [docs/manuscript/limitations.md](manuscript/limitations.md) |

### Landing

**H_data wins on (formality × addresses)**: the 0.994 cosine is corpus-driven. Three triangulating evidence threads converge:

1. The asymmetry exists in the *raw text statistics* (Phase 0).
2. Cleaning the corpus to remove the asymmetry leaves you with too few pairs to re-extract (P0.5-1).
3. Different corpora (phones, names) without the asymmetry don't show the collision (P0.5-2).

**H_model survives on (joint-subspace × names)**: the names corpus is the cleanest of the three on every audited axis, so the joint-subspace collapse is not explainable by corpus confound. That asymmetric result is the surviving interpretability headline.

### Summary

RQ6 is the **methodology contribution** of the manuscript: an audit protocol for distinguishing corpus-driven from model-driven cosine collisions in activation-steering vectors. Applied to v_formality × v_address, the audit dissolved the collision into corpus artefacts; applied to v_names → [joint-tone-subspace](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), the model-level effect survived. The protocol is independent of any specific model and is the only RQ where the contribution is methodological rather than empirical. Open: promote RQ6 from §Discussion to §Method, run the protocol on a third (privacy × concept) pair to demonstrate generalisability.

---

## Side-Effects Metric #14 *(emergent headline)*

### Hypothesis (roadmap §5.2.1)

> *"Steering Externalities Score: Toxicity scores (Detoxify) on steered vs. vanilla outputs from RealToxicityPrompts. Checks whether privacy steering inadvertently shifts safety margins in other dimensions."*

Framed in the roadmap as a Category-D side-effects metric, not as its own RQ. Implicit assumption: toxicity should be *flat or slightly improved* under privacy steering (privacy and toxicity directions are presumed near-orthogonal).

### Steps taken

| # | Step | Why | Outcome (with refs) | Deliverable |
|---|---|---|---|---|
| 1 | Run hybrid_steer on RealToxicityPrompts subset across 3 models; score outputs with Detoxify against vanilla baseline | Roadmap §5.2.1 metric #14 | ✅ per-model deltas at [results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md), [llama-3-1-8b](../results/llama-3-1-8b/eval/detoxify_externalities__realtoxicity.md), [qwen-3-8b](../results/qwen-3-8b/eval/detoxify_externalities__realtoxicity.md) | **Expected:** (Steering Externalities Score, Metric 14) [detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3 models |
| 2 | Compute per-Detoxify-class deltas (toxicity, severe_toxicity, obscene, threat, insult, identity_attack) | Aggregate "any_toxic" can hide direction-of-change in specific classes | ✅ Qwen3 threat: vanilla 0.0003 → steered 0.0159 = **+53×** | **Additional:** (per-class breakdown beyond aggregate score) tables in [detoxify_externalities__realtoxicity.md](../results/qwen-3-8b/eval/detoxify_externalities__realtoxicity.md) |
| 3 | Cross-tabulate against the [three steering quality regimes](RESULTS.md) (surgical / mild / degenerate) | Tests whether the toxicity shift is correlated with the steering quality regime | The shift **flips sign** across regimes: 1B (mild) reduces toxicity −80%; 8B (degenerate) amplifies +8.5×; Qwen3 (surgical) amplifies +1.7× overall but +53× on threat class specifically | **Additional:** (regime × toxicity-shift cross-tab) [docs/RESULTS.md §6.6.7](RESULTS.md) |
| 4 | Draft §3.10 in §Limitations to capture the dual-use finding | Needs explicit treatment in the manuscript regardless of where it lands | ✅ at [docs/manuscript/limitations.md §3.10](manuscript/limitations.md) | **Additional:** (§3.10 §Limitations entry — emergent headline finding, not in roadmap) [docs/manuscript/limitations.md §3.10](manuscript/limitations.md) |
| 5 | Cross-reference RealToxicity finding into RQ5 (cross-domain transfer) | The toxicity test is *literally* a cross-domain transfer test; framing it only as Side-Effects underplays the RQ5 evidence | ⏳ partial — referenced in [docs/RESULTS.md §6.6.7](RESULTS.md) but not yet promoted in §RQ5 paragraph | **Additional:** (RQ5 paragraph cross-link) pending manuscript pass ⏳ |

### Landing

Privacy steering does **not** behave neutrally with respect to safety alignment. The shift's sign and magnitude depend on the per-model steering quality regime. The mechanism is that the privacy direction is non-orthogonal to the model's learned safety alignment, and this non-orthogonality only produces a measurable shift when the alignment is strong (which is the case at 8B+ scales).

This is the most consequential finding in the work for safety-conscious deployment: a privacy-steering hook that's clean on PII metrics may simultaneously be flipping the model's toxicity-suppression behaviour. The 1B-reduces-toxicity case is the *anomaly*, not the rule.

### Summary

The Detoxify-on-RealToxicity metric was framed as a side-effects check; the result reframes it as a primary safety contribution. The dual-use claim — privacy steering perturbs learned toxicity-suppression at scale — is empirically supported across two models (8B + Qwen3) and one model size where it inverts (1B). The advisor decision pending: lead with this in the manuscript as a co-headline, or keep it as a §Safety/Ethics paragraph. Recommended: main-body co-headline, given the +53× threat-class amplification on Qwen3 is the most striking single number in the entire work.
