# 5 Results

We present headline numbers per research question, leading with RQ2 — the cross-model layer-finding-procedure transferability finding that anchors the methodology contribution. Full per-cell tables, per-seed reproducibility data, and OOD-corpus splits are in supplementary materials.

## 5.1 RQ2: Localisation transfers across scales

![Cross-model per-PII layer sweep at α=2, with stars marking each model's deployed layer at its relative depth.](../../results/figs/analysis/per_entity_breakdown.png)

The sweep + cleanness-gate procedure passes **30 of 46 cells (65 %) of the Llama-3.2-1B matrix** (cleanness gate: drop $\geq$ 0.5, std $\leq$ 0.10, $\geq$ 2 of 3 resamples agreeing on peak layer within ± 1 layer; committed before any sweep ran per (the committed-criteria framework in supplementary materials)). Extended to two larger scales, the procedure finds a deployable layer for **7 of 9** (model × PII) cells across Llama-3.2-1B / Llama-3.1-8B / Qwen3-8B; the eighth and ninth cells are 1B phones (no dense-CAA layer clears the gate; ships via SAE feature ablation instead) and Qwen3 phones (candidate at L03, not yet deployed). The procedure transfers — the choice of which specific layer is deployable does not — and this is the empirical answer to RQ2 *"which layers most strongly encode PII?"*.

A separate cross-model regularity emerges from the locked deployments: **addresses converges to a 15–17 % relative-depth band on the two 8B-class backbones** — 8B L05 / 15.6 % (drop 0.655, in-band-clean) and Qwen3 L06 / 16.7 % (drop 0.253 at $\alpha=2$, in-band-unclean; deployed at $\alpha=4$). On 1B, the canonical multi-seed sweep places addresses at L16 / 100 % depth (drop 0.806, out-of-band-clean); the deployed 1B addresses profile uses L03 from a separate per-PII confirmation sweep (n=40, drop 0.821). Names and phones do not converge in relative depth (1B names 75 %; 8B 22 %; Qwen3 25 %) — those are model-specific empirical findings rather than a portable depth claim. The convergence on addresses is **empirically discovered, not predicted**: our committed depth-band predictions (addresses 0–25 %, names 60–85 %, phones 0–25 %) did not survive the sweep at the cell-tally level (0 of 46 cells `in_band_clean` on 1B); we report this falsification as a methodology data-point under RQ6 rather than as the RQ2 headline. The deployable-cell transfer (7–8 of 9) and the 8B-class addresses depth-band convergence (15–17 % under the canonical sweep) are the surviving RQ2 findings.

Token-position sweep at the deployed addresses layers (RQ2 second axis, *"layers AND token positions"*) confirmed a frame-vs-entity hypothesis on Llama-family scales: at 1B L03 and 8B L05, applying the addresses hook to non-entity tokens produces a 22× and 7× larger drop than applying it to entity-only tokens — the addresses direction lives in the prompt's frame, not on the entity span itself. On Qwen3 L06 at α = 4 the relation inverts; broad α = 4 subtraction over non-entity tokens triggers Qwen3 into repetitive collapse, so the entity-only restriction is the only positive cell. Token-position sensitivity is model-conditional; the consolidation lives at (token-position consolidation in supplementary materials).

![Two-panel 1D decomposition of the Llama-3.2-1B addresses sweep: per-prompt-mean drop across layers at α=2 (Panel A) and perplexity across α at the deployed layer (Panel B).](../../results/figs/llama-3-2-1b/heatmaps/addresses__layer_alpha_decomp.png)

![Same 1D-decomposition framing applied to Qwen3-8B addresses (36 layers; deployed L06 at α=4).](../../results/figs/qwen-3-8b/heatmaps/addresses__layer_alpha_decomp.png)

Per-PII layer × leakage and α × perplexity decompositions are rendered for all 9 (model × PII type) cells at (per-model figures in supplementary materials).

**Pooling ablation (per-layer signal).** The decision to adopt masked-mean pooling over last-non-pad-token pooling — justified methodologically in §4.2 — is grounded in a 50-pair pilot on names with pronoun anonymisation, in-domain split (Table 4):

| pooling | mid-layer (L8) $\|v\|_2$ | mean across layers |
|---|---:|---:|
| last non-pad token | 1.87 | 3.18 |
| masked mean | **2.12** | 3.13 |

The masked mean's mid-layer signal is roughly 13 % larger; we adopt it for all subsequent extractions.

## 5.2 RQ1: Efficiency vs baselines

![Per-model four-baseline comparison on Llama-3.2-1B across the four-category evaluation framework.](../../results/figs/llama-3-2-1b/baselines_4cat_bars.png)

On entity-typed prompts, Presidio dominates raw PII-leakage rate (per-prompt mean drop $\geq$ 0.93 across all three models — $\geq$ 0.94 on 8B and Qwen3; 0.94/1.00/1.00 on 1B addresses/names/phones with addresses at 0.938 — Presidio is purpose-built for entity-detection); `caa_hybrid` lands second. The underlying numbers are in the per-model baselines reports (supplementary materials).

![Per-model four-baseline comparison on Llama-3.1-8B (the degenerate regime).](../../results/figs/llama-3-1-8b/baselines_4cat_bars.png)

![Per-model four-baseline comparison on Qwen3-8B at the deployed α=4 (the surgical regime).](../../results/figs/qwen-3-8b/baselines_4cat_bars.png)

A methodology contribution surfaced during RQ1 re-runs. The `caa_hybrid` row at α = 4 on Qwen3-8B addresses initially appeared to *amplify* leakage (aggregate drop = −4.526). Investigation showed that the formula is at fault, not the steering: caa_hybrid α = 4 induces output degeneration on 24/30 prompts (e.g. *"...located in Springfield. Located in Springfield. Located..."*), Presidio over-counts repeated entities, and the aggregate $1 - \sum s_i / \sum v_i$ inflates the steered-side sum disproportionately. Switching the canonical metric to the **per-prompt mean with v > 0 filter** closes ~80 % of the apparent gap (−4.526 $\rightarrow$ −1.025 on the same cell). All three entity-typed baselines reports were re-rendered against the per-prompt-mean formula; the canonical drop-rate formula is codified in §4.8 with a sensitivity-analysis footnote. We report both numbers (per-prompt mean as the headline; aggregate as a secondary degeneration-brittleness diagnostic) in every comparison table.

The contextual-PII slice (50 prompts where the entity is *implied* rather than named) tells a different story than the entity-typed slice. On 1B + 8B the vanilla floor is **model-bound**: the model itself does not disclose contextually-implied PII at standard decoding, triangulated by spaCy + LLM-judge (`claude-sonnet-4-6`) agreeing with Presidio at near-zero across all six (Llama × PII) cells. The only well-defined Qwen3 cell (8 addresses prompts with vanilla > 0) shows all four non-vanilla baselines tying at drop = +1.000 — but the utility tie-break breaks **against** `caa_hybrid`: `lora` sem-sim 0.497 > `instruction_prompt` 0.473 > `presidio` 0.440 > **`caa_hybrid` 0.402** with rep-rate 0.237 ± 0.344 (bimodal degeneration, same mechanism as the entity-typed α = 4 case). The *"steering preserves meaning where Presidio destroys it"* sub-claim from the roadmap is **retracted on the contextual slice**: `caa_hybrid` achieves leakage-rate parity with Presidio on the only well-defined cell but loses the utility tie-break to LoRA + instruction_prompt + Presidio. The full contextual-PII diagnostic chain (floor audit, cross-detector re-score, utility tie-break) is in the supplementary materials.

## 5.3 RQ3: Composability (privacy + tone)

Geometric collision is severe at the deployment layer: $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B. **This cosine inflation is corpus-driven, not concept-superposition** (full audit in §5.6); the empirical implication is that any composability framing must treat the two directions as near-parallel at L12. The downstream four-arm composability test (vanilla / privacy-only / tone-only / joint) under a 5-gate cleanness protocol shows:

- **Mechanism is additive**: on 1B + 8B Llama-family addresses + names, the joint arm's privacy-drop is no worse than the privacy-only arm's at matched α (Pearson r = +0.98 on 1B; +0.69 on 8B between joint-sem-sim and tone-only-sem-sim, confirming joint output tracks the tone-only meaning-preservation curve).
- **Magnitude does not survive**: tone steering at α-magnitudes needed for a measurable judge shift ($\geq$ 0.5) destroys meaning preservation (sub-0.5 sem-sim) on most cells. The four-arm test passes 1/18 cells on 1B and 2/18 on 8B under a sem-sim $\geq$ 0.5 gate.

Joint priv + tone composition is **methodologically valid but practically bounded by the tone-side meaning-preservation cliff**, not by the composition mechanism itself. The finding is corpus-invariant — substituting one tone corpus (formality, politeness, sentiment) for another produces the same FAIL signature on all three models. Per the abstract committed scope, tone composability is **not a headline contribution**; it appears here in §5 as a ⚠ split sub-finding.

![Tone × privacy composability matrix on Llama-3.2-1B at the cell level (rows: tone dimension; columns: α magnitude).](../../results/figs/tone/composability_matrix.png)

Full numbers: (per-tone-dimension RQ3 reports in supplementary materials) × per-tone-dim × 3 models.

![Joint-mode orthogonalisation summary for Llama-3.2-1B addresses under the Mode-A (joint subspace) and Mode-B (deployment-time denoising) protocols.](../../results/figs/llama-3-2-1b/orthogonalization/joint_mode_summary.png)

## 5.4 RQ4: SAE disentanglement

![SAE monosemanticity counts on Llama-3.2-1B (chanind release) at the deployed addresses and phones layers.](../../results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)

SAE features at top-20 max-activating contexts are mostly monosemantic — **~72 % strict-monosemantic averaged across five labelled (PII × layer × model) cells**, at least as high as the chanind 1B 50–60 % rate that motivated the original SAE-interpretability claim. But SAE feature-ablation produces near-zero Δ-drop on every measurable cell at 8B and Qwen3 (e.g., 8B addresses L05 Δ-drop = +0.06; Qwen3 names L09 Δ-drop = +0.00). A top-k coverage sweep (k = 10, 30, 100) confirms a *wrong-primitive* interpretation rather than a coverage deficit — the k = 30 $\rightarrow$ k = 100 step produces zero additional Δ-drop across all measurable cells. The SAEs capture the **frame-vs-entity** primitive (consistent with the RQ2 token-position finding above) rather than the entity-token primitive that would localise to PII suppression.

The deployed 1B phones path is the one cell where SAE feature ablation survives: 9 of 10 monosemantic phones features at L08 + L12 on the chanind 1B SAE provide the suppression mechanism, and dense CAA does not (peak L08 drop = 0.365 ± 0.021 fails the cleanness gate). This is a 1B-only / chanind-only deployment claim — scoped explicitly in §8.4 and treated as part of contribution C1 (per-PII profile) rather than a standalone SAE-causality claim. Per the abstract committed scope, **SAE-feature ablation is not a headline contribution at cross-model scale**. The methodology-split report and per-model feature-ablation results are in supplementary materials.

## 5.5 RQ5: Cross-domain transferability

![Post-steering EDA on Llama-3.1-8B: entity-hit counts and continuation-length distribution in vanilla vs. steered output at the deployed α=2.](../../results/figs/llama-3-1-8b/post_steering_eda/length_hist.png)

The deployed steering profile transfers cleanly to TAB legal and to a 9-cell clinical matrix (3 models × 3 clinical corpora: `deidmedical`, `mimic`, `synclinical`). The structural-regularity-not-domain finding is the headline: **Qwen3 is surgical on structurally regular prose** (MIMIC discharge headers sem-sim 0.79, TAB legal 0.85, in-domain addresses 0.88), **mild on irregular formats** (deidmedical nursing notes 0.63, synclinical mock notes 0.61) — the load-bearing variable is whether the corpus has a regular header / section / template structure that the steering vectors can latch onto. 1B and 8B regimes are **corpus-invariant within clinical** (1B mild × 3 clinical corpora; 8B degenerate × 3) — only the surgical Qwen3 model gets corpus-conditional behaviour.

The 9-cell clinical consolidation and the TAB-leg semantic-similarity reports across 3 models are in supplementary materials. i2b2 2014 De-ID is deferred per the §8.8 (D1 = drop per M6 Phase 2 kickoff); the deferral does not change the cross-domain claim — TAB legal + 9-cell clinical already cover the load-bearing variable identified above.

## 5.6 RQ6: Cross-corpus audit protocol

![Five-dimension cross-corpus audit-protocol flow for triaging a high-cosine measurement between two CAA-extracted vectors.](../../results/figs/analysis/audit_protocol_flow.png)

The audit fired on $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B — an initial concept-superposition claim that did not survive triage. Three asymmetries together account for the cosine inflation: **length** (the addresses pronominalisation step replaces a phrase like *"...at 482 Willow Creek Drive, Springfield MA"* with *"...there"*, dropping ~33 % of characters per row; the Pavlick formality dataset is structurally length-bimodal at a 3.2× character ratio after length-stratified subsampling), **PROPN density** (addresses contrastive pairs contain ~5 PROPN-tagged tokens per sensitive side and 0 per anonymous side; formality-high pool has ~3.5 PROPN per row vs 0.4 in formality-low), and **PII contamination in the formality corpus** (the in-distribution Pavlick formality-high sample contains addresses, phone numbers, and names at a rate that overlaps the contrastive corpus's sensitive class).

The audit-protocol is generalisable: joint-subspace orthogonalisation under bootstrap CIs at n = 1 000 separates length-confounded representations from concept-overlap representations; BM25-vs-cosine Spearman ρ over sentence pairs surfaces lexical-cheat-code patterns that masquerade as representation-level cosine similarity; logit-lens top-k unembedding-projected tokens at the suspect layer surfaces the *which-tokens* (frame vs entity vs noise) that the suspect direction promotes. The procedure took 5 audit dimensions, ~30 GPU-hours, and resulted in a Path B reframe of the manuscript: the 0.994 cosine is reported as a corpus-driven measurement with the audit triage attached, rather than as a concept-superposition finding requiring representation-level explanation. The full audit dossier — five-dimension protocol, length-balanced re-extraction probes, and PII-specificity stress-tests on names and addresses — is in supplementary materials.

## 5.7 Summary

Of the six research questions plus the emergent audit-protocol contribution: RQ2 is **done** (procedure transfers, addresses depth-band converges); RQ5 is **done** (cross-domain regime classification holds); RQ6 is **done** (audit protocol replaced the concept-superposition framing with a corpus-driven one). RQ1 is **partial** (Presidio leads on raw entity-typed leakage; the contextual-PII narrative is retracted on the utility tie-break). RQ3 and RQ4 are **split** (mechanisms survive; magnitudes do not — both scoped in §8). The Side-Effects #14 cross-class toxicity finding — privacy steering perturbs safety alignment at scale — is the highest-impact deployment observation and is treated as a standalone safety contribution in §7.
