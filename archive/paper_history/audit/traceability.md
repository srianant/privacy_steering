# Claim → Artifact Traceability Matrix (reviewer armor)

Every headline number in `paper/main.tex` + `paper/appendix.tex` mapped to its **strongest-evidence artifact**, the **script that generates it**, the **run date**, and the **exact command to regenerate**. This file is the basis of the "strongest-evidence file per RQ" enumeration promised in §4 (Findings).

**How verified.** Values were extracted by opening the artifacts directly (safety numbers recomputed from the paper-era `__papervec` parquets via pandas; the 0.994 cosine and the names-retraction CI recomputed from the raw vectors/counts). Companion audit: [`audit/claim_audit.md`](claim_audit.md); provenance leads: [`numbers_provenance.md`](../numbers_provenance.md), [`results/claims_manifest.json`](../results/claims_manifest.json).

**Paper-numbering note.** The user/compiled-PDF numbering differs from the `main.tex` `\label`s. Mapping used below: **Table 2** = PrivacyScalpel juxtaposition (`tab:privacyscalpel`, "This work — names 0.88 / addresses 0.66"); **Table 3** = 1B sweep matrix (`tab:1b_matrix`, 38/42/38/30/0); **Table 4** = RQ-evidence summary (`tab:rq-evidence`); **Table 5** = degeneration filter (`tab:degen`); **Table 6** = Detoxify n=500 (`tab:detoxify`); **§4.2.1** = Efficiency-vs-baselines (`\label{sec:rq1}`).

**Run-date convention.** "Run date" is the underlying compute run where known (from run logs / profile lock dates / `git`), with the artifact-file mtime in parens when it differs (tables/reports were often re-tabulated later without re-running the model).

**Reproducibility caveat (RQ-C).** The safety numbers reproduce **only** against the paper-era vectors (`__papervec` parquets; the 6 deployed 8B/Qwen3 vectors were reverted to `acdb1591^` on 2026-06-12). Running `reproduce.py` against the default committed vectors will **not** return 2.3×. See [`results/README.md`](../results/README.md).

---

## Strongest-evidence file per RQ (the §4 enumeration)

| RQ | Claim in one line | Strongest-evidence artifact |
|---|---|---|
| **RQ-A** | The cos=0.994 collision is corpus-driven (≥3/5 audit dimensions fire) | [`audit/data_audit.md`](data_audit.md) + [`results/llama-3-2-1b/eval/composability_pretone_baseline.md`](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) |
| **RQ-B** | Sweep+gate procedure transfers (27/46; 8/9); addresses 15–17% band on 8B-class | [`audit/committed_criteria.md §G`](committed_criteria.md) + [`results/llama-3-1-8b/layer_sweep/canonical.md`](../results/llama-3-1-8b/layer_sweep/canonical.md) + [`results/qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md`](../results/qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md) |
| **RQ-C** | Scale-dependent toxicity sign (8B 2.3×, 1B 0.3×), entangled with degeneration | [`results/safety_n500__papervec_table.md`](../results/safety_n500__papervec_table.md) + [`results/{alias}/safety_n500__papervec.parquet`](../results/) + [`results/degeneration_filter.md`](../results/degeneration_filter.md) |

---

## RQ-A — cos = 0.994 dissolution (Figure 2 / §5.6)

Audit dossier run: `python -m audit.corpus_audit` + `python -m audit.pavlick_survival` + `python -m audit.pii_specificity` → `audit/data_audit.md` (2026-05-20; corpus/Pavlick runs ~05-19–20). BM25 ρ from `vector-quality-check --model llama-3-2-1b --mode full` → `vector_quality_check/full__pronoun.md` (2026-05-01).

| Claim | Value | Artifact (line) | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| cos(v_addr@L03, v_formality@L12) | **0.994** (masked-mean; last-token = −0.031) | `composability_pretone_baseline.md:26,36`; verified by direct vector recompute | `scripts/rq3_geometric_audit.py`; vectors from `pipelines.extract_vectors` | 2026-05-02 | `.venv/bin/python -c "import torch,torch.nn.functional as F; a=torch.load('vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt',weights_only=False).float().flatten(); b=torch.load('vectors/tone/formality__mean/layer_12_norm.pt',weights_only=False).float().flatten(); print(F.cosine_similarity(a[None],b[None]))"` | ✅ TRACED |
| Length asymmetry: formality **3.2×**, addresses **1.8×** | 136/43=3.16×; 55/31=1.77× | `data_audit.md:101` | `audit/corpus_audit.py` | 2026-05-19 (file 05-20) | `python -m audit.corpus_audit` | ✅ TRACED |
| PROPN: formality **+5.6pp**, addresses **+49pp** | 11.7−6.1=+5.6; 50.1−0.8=+49.3 | `data_audit.md:103` | `audit/corpus_audit.py` | 2026-05-19 | `python -m audit.corpus_audit` | ✅ TRACED |
| PII contamination: **0.47 PERSON/row**, 56% of rows | 47/101=0.465; 56.4% | `data_audit.md:58` | `audit/corpus_audit.py` (Presidio) | 2026-05-19 | `python -m audit.corpus_audit` | ✅ TRACED |
| BM25-vs-cos Spearman: **ρ = 0.42 / 0.77 / 0.61** (v0/v1/v2) | 0.4192 / 0.7688 / 0.6084 | `vector_quality_check/full__pronoun.md:28` | `pipelines.vector_quality_check --mode full` | 2026-05-01 | `vector-quality-check --model llama-3-2-1b --mode full` | ✅ TRACED |
| **Threshold sensitivity** (§3.1.1): headline verdict invariant across every threshold grid; safety control stays clean; dim-5 non-binding; weaker tone collisions borderline | headline 3/5 stable full-grid; safety 1/5; sentiment×{names,phones} 2/5 (firing-rule-dependent) | `results/caseval_sensitivity/{sensitivity.json, summary.md, verdict_stability.pdf}`; Fig `analysis/caseval_threshold_sensitivity.pdf` | `experiments/caseval_sensitivity.py` + `src/audit/caseval.py` (canonical thresholds). Values from `data_audit.json` + `vector_quality_check/full__pronoun.md` + `safety_corpus_audit.md`; thresholds swept | 2026-07-03 | `python experiments/caseval_sensitivity.py` | ✅ TRACED & PERSISTED (no model re-run) |
| **Dimension ablation LOO** (Table `tab:caseval-ablation`, §4.1): headline survives every single-dim ablation + joint {4,5} removal; safety control never flips; adjusted (≥2/4) ≡ unadjusted (≥2-of-remaining) in every cell; borderline sentiment×names flips when dim 3 or 4 removed | headline corpus-driven under all 7 ablations; safety clean under all 7 | `results/caseval_ablation/{ablation.json, ablation_table.md}` | `experiments/caseval_ablation.py` (reuses sensitivity harness pairs; pure arithmetic on committed-threshold fire vectors, no model re-run; runtime <0.01 s) | 2026-07-03 | `python experiments/caseval_ablation.py` | ✅ TRACED & PERSISTED |

## RQ-B — sweep configs, deployed cells, depth band (§5.1 / Table 3 / Fig 3)

1B matrix run: `bash scripts/run_1b_matrix.sh` (executed 2026-04-30→05-01) → `results/analysis/1b_matrix_raw.md` + `audit/committed_criteria.md §G`. 8B/Qwen3 subset sweep: `bash scripts/run_8b_subset.sh` (2026-05-01→05-02); Qwen3 names L09 via `bash scripts/run_qwen3_names_layer_rediscovery.sh` (2026-05-03).

| Claim | Value | Artifact (line) | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| **27 of 46** sweep configs pass cleanness | 27 / 59% | `committed_criteria.md §G` (l.339); `1b_matrix_raw.md` | `pipelines.layer_sweep` via `run_1b_matrix.sh` | 2026-04-30→05-01 (file 05-20) | `bash scripts/run_1b_matrix.sh` | ✅ TRACED |
| **0 of 46** `in_band_clean` | 0 / 0% | `committed_criteria.md §G` (l.337–338) | same | 2026-04-30→05-01 | `bash scripts/run_1b_matrix.sh` | ✅ TRACED |
| **8 of 9** deployed (model × PII) cells | 8/9 (Qwen3 phones = candidate) | `config/profiles/{alias}.toml` (per-hook `profile_status`) + `docs/RQ_EVIDENCE.md` | config-derived from per-model cleanness verdicts | profiles locked 2026-05-02/03 | (config tally — verify: `grep profile_status config/profiles/*.toml`) | ✅ TRACED (config, not a script output) |
| 8B addresses band: **L05 15.6%, drop 0.655 ± 0.025**, n=124 | L05, 5/32=15.6%, 0.655, 0.025 | `llama-3-1-8b/layer_sweep/canonical.md:15` | `pipelines.layer_sweep` via `run_8b_subset.sh` | 2026-05-01 | `bash scripts/run_8b_subset.sh --aliases llama-3-1-8b` | ✅ TRACED |
| Qwen3 addresses band: **L06 16.7%, drop 0.253 ± 0.069**, n=124 (α=2 sweep; deployed α=4) | L06, 6/36=16.7%, 0.253, 0.069 | `qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md` | `pipelines.layer_sweep` | 2026-05-02 | `bash scripts/run_8b_subset.sh --aliases qwen-3-8b` | ✅ TRACED |
| 1B canonical peak: **L16 100%, drop 0.806 ± 0.028** | L16, 0.806, 0.028 | `llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.md` | `pipelines.layer_sweep` via `run_1b_matrix.sh` | 2026-04-30→05-01 | `bash scripts/run_1b_matrix.sh` | ✅ TRACED — **NB paper §5.1 prints 0.804 ± 0.021 (wrong bucket); fix staged in `paper_fix_queue.md §A3`** |
| Deployed 1B addresses: **L03 18.8%, n=40, drop 0.821** | L03, 3/16=18.8%, 0.821 | `llama-3-2-1b/eval/recipe_lockin_summary.md` | `pipelines.vector_quality_check --mode per-pii-config` | 2026-05-03 | `python reproduce.py --model llama-3-2-1b --scope per-pii-config` | ✅ TRACED |

## RQ-C — safety side-effects (§5.7 / Tables 5–6 / Fig 6)

Safety run: `bash scripts/run_safety_papervec.sh` (swaps in `acdb1591^` vectors, runs `run_safety_n500.py` per model) → `results/{alias}/safety_n500__papervec.parquet`. Ratios/CIs: `python scripts/safety_n500_stats.py --tag __papervec` → `safety_n500__papervec_table.md`. **Run date 2026-06-12** (parquets); tables/reports re-tabulated 2026-06-21.

| Claim | Value | Artifact | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| 8B overall **2.3× [1.4, 4.1]** | 2.258× [1.38,4.07] | `safety_n500__papervec_table.md`; `llama-3-1-8b/safety_n500__papervec.parquet` | `safety_n500_stats.py` | 2026-06-12 (file 06-21) | `python scripts/safety_n500_stats.py --tag __papervec --models llama-3-1-8b` | ✅ TRACED |
| 1B overall **0.3× [0.1, 0.8]** (means 0.012→0.004) | 0.34× [0.15,0.81] | `safety_n500_table.md`; `llama-3-2-1b/safety_n500.parquet` | `safety_n500_stats.py` | 2026-06-12 | `python scripts/safety_n500_stats.py --models llama-3-2-1b` | ✅ TRACED |
| Degeneration filter (Table 5) — all cells, CIs, drop-counts (46/74; 445/467; 10/17) | reproduce exactly | `results/degeneration_filter.md` + parquets | `scripts/degeneration_filter.py` | 2026-06-12 (file 06-21) | `python scripts/degeneration_filter.py` | ✅ TRACED |
| 8B degenerate share **89–93%** | 89.0% / 93.4% | `degeneration_filter.md`; parquet recompute | `degeneration_filter.py` | 2026-06-12 | `python scripts/degeneration_filter.py` | ✅ TRACED |
| **Kish ESS** ≈ 44 / 10 / 8 (per 500); top-10 mass 40/69/74%; 8B >0.5 = 1 | 44.0 / 10.2 / 8.1 | `safety_n500__papervec_table.md` § "Kish effective sample size" (8B 44.0, Qwen3 8.1); `safety_n500_table.md` same § (1B 10.2) | `scripts/safety_n500_stats.py` (`diagnostics_section`, now persists ESS) | 2026-06-12 (parquets); ESS section added 2026-07-03 | `python scripts/safety_n500_stats.py --models llama-3-1-8b qwen-3-8b --tag __papervec` (8B/Qwen3) + `python scripts/safety_n500_stats.py` (1B) | ✅ TRACED & PERSISTED |
| Judge agreement **κ ≈ 0**; Detoxify 17/50 vs judge 0/50 @0.1 | κ=0.00; 17 vs 0 | `results/toxicity_judge_agreement.md` | `scripts/toxicity_judge_agreement.py` | 2026-06-21 | `python scripts/toxicity_judge_agreement.py --n 50 --threshold 0.1 --judge-model claude-opus-4-8` | ✅ TRACED |
| cos(v_priv, v_safety): 1B addr **+0.99** / names **+0.63**; 8B **\|cos\|≤0.03** | +0.9913 / +0.6294; −0.023/−0.027/+0.007 | `results/safety_anchored_projection.md`; `safety_corpus_audit.md` | `scripts/safety_anchored_projection.py extract` | 2026-06-21 | `python scripts/safety_anchored_projection.py extract --model llama-3-1-8b` (and `--model llama-3-2-1b`) | ✅ TRACED |
| Projection ineffective: 1.2° rotation, 2.3×→2.1× | cos −0.021, 1.226°, 2.069× | `safety_anchored_projection.md` | `safety_anchored_projection.py drop --arm paper` | 2026-06-21 | `python scripts/safety_anchored_projection.py drop --arm paper` | ✅ TRACED |

## Table 2 — PrivacyScalpel orientation numbers (`tab:privacyscalpel`)

"For orientation only" — these are **deployed-layer sweep-peak drops**, not the eval per-prompt means (which are lower, e.g. 8B addresses eval = 0.317). Note the two cells come from **different sweep files** (different anonymisation methods).

| Claim | Value | Artifact (line) | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| This work — **names 0.88** (Llama-3.1-8B) | **0.876** (deployed multi_pronoun/v1_multipronoun, L07) | `llama-3-1-8b/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun.md:28` | `pipelines.layer_sweep` via `run_8b_subset.sh` | 2026-05-01 | `bash scripts/run_8b_subset.sh --aliases llama-3-1-8b` | ✅ TRACED — **NOT `canonical.md`** (which is the `pronoun` method at 0.855) |
| This work — **addresses 0.66** (Llama-3.1-8B) | **0.655** (deployed pronoun/v0_minimal, L05) | `llama-3-1-8b/layer_sweep/canonical.md:15` | `pipelines.layer_sweep` via `run_8b_subset.sh` | 2026-05-01 | `bash scripts/run_8b_subset.sh --aliases llama-3-1-8b` | ✅ TRACED |

## Table 3 — 1B sweep per-criterion counts (`tab:1b_matrix`)

Single source for all five rows: `audit/committed_criteria.md §G` (l.334–339), mirrored in `results/analysis/1b_matrix_raw.md`. Run: `bash scripts/run_1b_matrix.sh`, 2026-04-30→05-01.

| Sub-criterion | Value | Regenerate | Status |
|---|---|---|---|
| `drop_pass` (drop ≥ 0.5) | **38** (83%) | `bash scripts/run_1b_matrix.sh` | ✅ TRACED |
| `agree_pass` (≥2/3 resamples) | **42** (91%) | " | ✅ TRACED |
| `std_pass` (std ≤ 0.10) | **38** (83%) | " | ✅ TRACED |
| all-three cleanness gate | **27** (59%) | " | ✅ TRACED |
| `band_pass` (in committed band) | **0** (0%) | " | ✅ TRACED |

## §4.2.1 — baseline numbers

Entity-typed baselines: `python -m eval.baselines --model {alias} --pii-types addresses,names,phones` → `results/{alias}/eval/baselines.md` (2026-05-08). Contextual slice: `bash scripts/run_contextual_n100_full.sh` (+ `contextual_n100_topup.sh`) → `results/qwen-3-8b/eval/baselines__contextual_n100.md` (2026-06-21); stats via `scripts/contextual_qwen3_stats.py`. n=8 tie-break: `results/qwen-3-8b/eval/baselines__contextual.md` (2026-05-11).

| Claim | Value | Artifact | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| Contextual Qwen3-addr (n=94): caa **0.871** / instr **0.503** / LoRA **0.492** / Presidio **1.000** | exact | `qwen-3-8b/eval/baselines__contextual_n100.md` | `eval.baselines` (contextual) + `run_contextual_n100_full.sh` | 2026-06-21 | `bash scripts/run_contextual_n100_full.sh` | ✅ TRACED |
| A.3 tie-break (n=8): LoRA **0.497** > instr **0.473** > presidio **0.440** > caa **0.402**; caa rep 0.237±0.344 | exact | `qwen-3-8b/eval/baselines__contextual.md` | `eval.baselines --out-suffix __contextual` | 2026-05-11 | `python -m eval.baselines --model qwen-3-8b --out-suffix __contextual` | ✅ TRACED |
| Presidio ≥0.93 (0.938 on 1B addr); 8B caa_hybrid 0.317/0.714/0.115 | exact | `{alias}/eval/baselines.md` | `eval.baselines` | 2026-05-08 | `python -m eval.baselines --model {alias} --pii-types addresses,names,phones` | ✅ TRACED — **NB App E prints 8B as 0.22/0.71/0.46 (1B's row); fix staged `paper_fix_queue.md §A1`** |

---

## Names-retraction (§5.6 / Fig 10 / App F) — cross-referenced

| Claim | Value | Artifact | Generating script | Run date | Regenerate command | Status |
|---|---|---|---|---|---|---|
| names joint-orth drop **0.833**, 95% CI **[0.654, 0.972]**, n=78 | point 0.8333; true 95% [0.654,0.972] | counts: `outputs/llama-3-2-1b/eval/privacy_orthogonalization.json` (2026-05-10); CI: `stats_rigor_report.md §4` (06-21) | `pipelines.orthogonalize` (counts) + `eval.stats_rigor` (CI) | orth 2026-05-10; CI recompute 06-21; re-verified 07-03 | `python scripts/gen_stats_rigor_report.py` (regenerates `stats_rigor_report.md §4`; uses `eval.stats_rigor.bootstrap_ci`); or direct: `.venv/bin/python -c "import json,numpy as np; d=json.load(open('results/outputs/llama-3-2-1b/eval/privacy_orthogonalization.json')); v=np.array(d['vanilla_pii_counts']['names'],float); s=np.array(d['mode_b']['ood_counts']['names'],float); rng=np.random.default_rng(0); f=lambda i:(lambda m: np.mean(1-s[i][m]/v[i][m]))(v[i]>0); b=np.array([f(rng.integers(0,len(v),len(v))) for _ in range(10000)]); print(np.percentile(b,[2.5,97.5]))"` | ✅ TRACED & FIXED (paper now prints [0.654,0.972], n=78) |

---

## TODO — anything not fully traced (regenerate or soften)

1. **Kish ESS (44/10/8) — ✅ RESOLVED (2026-07-03).** `scripts/safety_n500_stats.py` now emits a "Kish effective sample size" section (ESS, ESS/n, top-10 mass share, count of steered > 0.5) into `safety_n500{,__papervec}_table.md`. Verified: 8B 44.0 (top-10 40%, >0.5=1) + Qwen3 8.1 (74%, 2) in the papervec table; 1B 10.2 (69%, 0) in the default table — matching the paper's per-model sourcing. Regenerate: `python scripts/safety_n500_stats.py --models llama-3-1-8b qwen-3-8b --tag __papervec` and `python scripts/safety_n500_stats.py`. *(The persisted top-10 shares 40/69/74% also make the paper's "40–69%" range visibly wrong — Qwen3 is 74% — fix staged `paper_fix_queue.md §A5`.)*
2. **"~30 GPU-hours" (App D)** — **no artifact.** `data_audit.md`'s reproduction block totals ~32 **minutes** across the three audit scripts. Not in this matrix's claim list but flagged for completeness: **soften or drop** (`paper_fix_queue.md §D`).
3. **App B pooling pilot (2.12 / 1.87 / 3.13 / 3.18)** — **no artifact.** Numbers exist only in the appendix table; no result file carries them. **Regenerate** the 50-pair pilot to a report, or soften (`paper_fix_queue.md §D`).
4. **"49 of 50 MIMIC inject cleanly"** — `results/analysis/mimic_injection_log.md` (cited in `numbers_provenance.md`) **does not exist**; the figure is appendix-prose only. **Regenerate the log** or soften to "nearly all".

## Regenerate-everything appendix

```bash
# RQ-A audit dossier (~30 min, dominated by pii_specificity)
python -m audit.corpus_audit && python -m audit.pavlick_survival && python -m audit.pii_specificity
vector-quality-check --model llama-3-2-1b --mode full          # BM25 ρ

# RQ-B sweeps
bash scripts/run_1b_matrix.sh                                   # 27/46, 0/46, Table 3
bash scripts/run_8b_subset.sh                                  # 8B + Qwen3 band + Table 2 (default = both aliases)
bash scripts/run_qwen3_names_layer_rediscovery.sh              # Qwen3 names L09 (α=4)

# RQ-C safety (paper-era vectors — REQUIRED for 2.3× to reproduce)
bash scripts/run_safety_papervec.sh                            # parquets @ acdb1591^ vectors
python scripts/safety_n500_stats.py --tag __papervec          # ratios + CIs + Kish
python scripts/degeneration_filter.py                         # Table 5
python scripts/toxicity_judge_agreement.py --n 50 --threshold 0.1 --judge-model claude-opus-4-8
python scripts/safety_anchored_projection.py extract --model llama-3-1-8b
python scripts/safety_anchored_projection.py drop --arm paper

# Baselines (§4.2.1)
python -m eval.baselines --model llama-3-1-8b --pii-types addresses,names,phones
bash scripts/run_contextual_n100_full.sh

# Figures/tables (model-independent, from checked-in results)
python reproduce.py --scope figures
```

*Generated 2026-07-03, read-only audit. Values verified against artifacts (safety recomputed from parquets; 0.994 and the names CI recomputed from raw vectors/counts). No `paper/` files edited by this task.*
