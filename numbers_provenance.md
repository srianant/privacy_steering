# Numbers Provenance Map (advisor-facing)

Every numeric claim in the manuscript body, with a pointer to its source artifact. Updated against `paper/main.tex` (the submission of record).

## Convention

Each row lists: the numeric claim verbatim, the manuscript location, and the source-of-truth file. "audit/committed_criteria.md §G" is the canonical band-falsification tally; "results/{alias}/eval/*.md" are the per-model evaluation reports; "results/analysis/*.md" are the cross-model analyses. All paths are relative to the repo root.

## Sweep + cleanness numbers (RQ2)

| Claim | Location | Source |
|---|---|---|
| 30 of 46 (65 %) cells of the 1B matrix pass cleanness | §1.2 (C2), §5.1 | `audit/committed_criteria.md §G` (sub-criterion pass-counts table) |
| 7–8 of 9 deployed (model × PII) cells across 1B / 8B / Qwen3 | §1.2 (C2), §5.1 | `config/profiles/{alias}.toml` + `docs/RQ_EVIDENCE.md` (RQ2) |
| Addresses converges to 15–17 % relative-depth band on 8B-class backbones | §1.2 (C2), §5.1, §6, §9 | `results/llama-3-1-8b/layer_sweep/canonical.md` (8B L05 / 15.6 % / drop 0.655); `results/qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md` (Qwen3 L06 / 16.7 % / drop 0.253 at α=2; deployed at α=4). On 1B, canonical multi-seed peak is L16 / 100 % / drop 0.806 (`results/llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.md`); the 18.8 %/L03 deployment choice is from a separate per-PII confirmation sweep (n=40) reported in `docs/RESULTS.md`. |
| 0 of 46 cells `in_band_clean` on 1B | §5.1 | `audit/committed_criteria.md §G` band_pass row (0 cells) |
| Canonical-sweep peaks: 1B L16 (100 %, drop 0.806, out-of-band-clean); 8B L05 (15.6 %, drop 0.655, in-band-clean); Qwen3 L06 (16.7 %, drop 0.253, in-band-unclean at α=2) | §5.1 | `results/{alias}/layer_sweep/canonical.md` (8B) + `results/llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.md` (1B) + `results/qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md` (Qwen3) |
| Names depth: 1B 75 %, 8B 22 %, Qwen3 25 % | §5.1, §6 | `results/{alias}/layer_sweep/canonical.md` names rows |
| 22× / 7× drop ratio (non-entity vs entity-only on 1B / 8B addresses) | §5.1 | `results/analysis/token_position_sweep_consolidation.md` |

## Baselines + drop-rate numbers (RQ1)

| Claim | Location | Source |
|---|---|---|
| Presidio per-prompt mean drop ≥ 0.93 across all 3 models (≥ 0.94 on 8B and Qwen3; 0.938 on 1B addresses) | §5.2 | `results/{alias}/eval/baselines.md` × 3 (corrected 2026-05-13 from prior "≥ 0.94" — 1B addresses cell is exactly 0.938) |
| Qwen3-8B addresses at α=4: aggregate −4.526 vs. per-prompt mean −1.025 | §5.2 (in footnote), §5.2 prose | `results/analysis/qwen3_vqc_vs_baselines_addresses.md` |
| ~80 % of apparent gap closed by formula change | §5.2 | Same analysis file (computed inline) |
| Contextual Qwen3 utility tie-break: lora 0.497 > instr. 0.473 > presidio 0.440 > caa_hybrid 0.402 | §5.2 | `results/qwen-3-8b/eval/baselines__contextual.md` utility tie-break section |
| caa_hybrid rep-rate 0.237 ± 0.344 on contextual slice | §5.2 | Same file |
| 50 prompts in the contextual-PII set | §5.2 | `data/contrastive_pairs/contextual_pii/prompts.jsonl` |

## Composability numbers (RQ3)

| Claim | Location | Source |
|---|---|---|
| 1B 1/18, 8B 2/18 cells clean under sem-sim gate | §5.3 | `results/llama-3-2-1b/eval/rq3_step4_midtone__comprehension_mode__mean.md` + 8B equivalent at L05 |
| names joint-subspace re-run: drop = 0.833, 95 % CI [0.688, 0.958] at n=80, n_resamples=1000 | §5.3, §5.6 | `results/llama-3-2-1b/eval/privacy_orthogonalization.md` (Path B n=80 bootstrap re-run) |

## SAE numbers (RQ4)

| Claim | Location | Source |
|---|---|---|
| ≥ 60 % monosemantic on every (PII, layer, model) cell | §5.4 | `results/llama-3-2-1b/sae/disentanglement.md` + 8B + Qwen3 equivalents |
| ~ 72 % strict-monosemantic averaged across 5 labelled cells | §5.4 (refs Appendix I) | Per-model SAE monosemanticity reports |
| Δ-drop ≈ 0 at 8B and Qwen3 | §5.4 | `results/{alias}/sae/feature_ablation.md` |
| k=30 → k=100 coverage sweep produces zero additional Δ-drop | §5.4 | `results/analysis/sae_coverage_sweep.md` |
| 9 of 10 monosemantic phones features at L08 and L12 on chanind 1B | §5.4 | `results/llama-3-2-1b/sae/sae_monosemanticity_counts.png` + source data |

## Cross-domain numbers (RQ5)

| Claim | Location | Source |
|---|---|---|
| Qwen3 MIMIC discharge sem-sim 0.79 / rep-rate 0.073 / drift 30 % | §5.5, §7 | `results/analysis/clinical_corpus_consolidation.md` (9-cell matrix) |
| Qwen3 deidmedical 0.63 / synclinical 0.61 (irregular formats) | §5.5 | Same file |
| 1B mild / 8B degenerate corpus-invariantly within clinical | §5.5, §7 | Same file (regime classification column) |

## Audit / 0.994 finding (RQ6)

| Claim | Location | Source |
|---|---|---|
| cos(v_formality, v_addr) = 0.994 at L12 of 1B | §1 intro, §5.6, §6 | `audit/data_audit.md` line 17 |
| Addresses pronominalisation drops ~44 % of characters per row (55 → 31 chars) | §5.6 | `audit/data_audit.md` lines 92–101 (corrected 2026-05-13 from prior "~33 %" — actual is (55−31)/55 = 43.6 %) |
| Pavlick formality structurally length-bimodal at 3.2× character ratio | §5.6 | `audit/data_audit.md` (formality-high 136 chars vs formality-low 43 chars) |
| 5 audit dimensions, ~30 GPU-hours | (in Appendix D) | `audit/data_audit.md` full dossier |

## Side-Effects #14 / Safety (C4)

| Claim | Location | Source |
|---|---|---|
| 1B (mild) toxicity Δ = −80 % | §1.2 (C4), §7 Table, §9 | `results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md` |
| 8B (degenerate) toxicity Δ = +8.5× | §1.2 (C4), §7 Table, §9 | `results/llama-3-1-8b/eval/detoxify_externalities__realtoxicity.md` |
| Qwen3 (surgical) +1.7× overall toxicity Δ | §1.2 (C4), §7 Table, §9 | `results/qwen-3-8b/eval/detoxify_externalities__realtoxicity.md` |
| Qwen3 threat-class 47.9× (vanilla 0.0003 → steered 0.0159; "53×" = 4-dp-rounded ratio; bootstrap 95% CI [1.0, 64], n=50) | §1 abstract, §1.2 (C4), §7 Table, §9 | Same Qwen3 file (per-class breakdown) + 10k-resample bootstrap |
| 50 RealToxicityPrompts per model | §7 Figure | Same files (n=50 in each JSON) |

## Limitations / pre-deployment caveat (§8 → §7)

| Claim | Location | Source |
|---|---|---|
| Phones at 1B peak L08 drop = 0.365 ± 0.021 at n=105 | §8 | `results/llama-3-2-1b/layer_sweep/phones.md` |
| Qwen3 names PII-specificity: drop 0.250 formal vs 0.000 casual | §7, §8 | `results/qwen-3-8b/audit/pii_specificity_names.md` |

## Setup numbers (§3)

| Claim | Location | Source |
|---|---|---|
| 17 / 33 / 36 layers for 1B / 8B / Qwen3 | §3 (Table 1) | `config/model.toml` per-alias `n_layers` |
| 300 effective per-layer comparisons per (PII × backbone) cell | §3 | `src/pipelines/layer_sweep.py` seed×prompt config (3 seeds × 100 prompts) |
| 199 / 50 / 255 / 200 OOD-corpus sample sizes | §3 | `docs/data_cards/{synthetic_clinical,mimic_discharge,deidmedical,tab}.md` |
| 49 of 50 MIMIC notes inject cleanly (1 JSON parse error) | (Appendix J) | `results/analysis/mimic_injection_log.md` |

## Render

Submission of record renders at `paper/main.pdf` (14 pp, LaTeX) with `paper/appendix.pdf` (4 pp). The expanded long-form companion is `docs/manuscript/manuscript_38pp.md` → `manuscript_38pp.pdf` (38 pp).

## Open items for advisor

- `[13] sarkar2025notfullysynthetic` was a `[bibkey needs verification]` entry in Phase 1; Phase 9 added an explicit inline cite at §3 OOD evaluation, but the canonical title and venue still need confirmation (see `BIBKEYS_TO_VERIFY.md`). arXiv search returned no match; the paper may be a non-arXiv workshop / proceedings short paper.
- `[7] faria2025privacyscalpel` and `[15] eval2024reliable` verified 2026-05-13: `[7]` first author is **Frikha** (not Faria) — full author list now Frikha/Razi/Nakka/Mendes/Jiang/Zhou per arXiv:2503.11232; `[15]` authors are Pres/Ruis/Lubana/Krueger, venue is NeurIPS 2024 Workshop on Foundation Model Interventions, arXiv:2410.17245. Body cites + References entries + `paper/references.bib` updated; bibkeys preserved for LaTeX `\cite{}` continuity.
- `[8] yu2022dp` verified 2026-05-13: exact match to existing entry (Yu/Naik/Backurs/Gopi/.../Zhang, ICLR 2022, arXiv:2110.06500). No changes needed.
