# Paper ↔ Code ↔ Results — Full Numerical Claim Audit

> **GATE ADDENDUM (2026-07-03, D1 pre-submission pass): ZERO MISMATCH.** An independent end-to-end re-audit of the updated paper verified all 10 previously-flagged items fixed (names CI [0.654, 0.972]+n=78 ×3 locations; v̂ normalisation in Eq. 1/Alg. 1/Fig. 1/§3.2; App E 8B row 0.32/0.71/0.12; 17/33/37 layers + 33,300; L16 0.806±0.028; SAE ≥50% ×2; Kish 40–74%; 8-of-9 everywhere; App J 150×3=450 each; App I four cells/~70% + ~30 min), audited the two new experiment sections number-for-number against `results/caseval_sensitivity/` and `results/caseval_ablation/` (all 21 ablation-table cells identical), and confirmed abstract↔body identity for 0.994 / 8.5× / 2.3× [1.4, 4.1] / n=500. `scripts/check_numbers.py` PASSES (88 claim instances sourced). Builds: 0 undefined refs, 0 duplicate labels, 0 overfull hboxes. Note: the printed names CI equals the 10k-resample value (verified at both 10k and 1k), so the global "10,000 resamples" convention holds without a carve-out. Remaining open editorial item: `paper_fix_queue.md §B2` (baselines "second place" framing).

**Scope.** Every quantitative claim in `paper/main.tex` + `paper/appendix.tex` (submission of record, `main.pdf` rendered 2026-06-21), verified by opening the source artifact and extracting the value directly — not trusting filenames or the existing `numbers_provenance.md` / `results/claims_manifest.json` provenance maps (which were themselves cross-checked and, in three places, found to disagree with the paper or the artifacts).

**Method.** Two known open defects (A: names-retraction CI; B: vector form) verified by hand against the ground-truth artifacts. The remaining ~120 numeric claims verified by five parallel extraction passes (safety, sweep/layers, baselines/contextual, audit/0.994 corpus stats, composability/SAE/cross-domain/setup), each opening the candidate artifacts and recomputing from parquets where needed. Status ∈ {MATCH, MISMATCH, STALE, NO ARTIFACT FOUND, TENSION (numeric match but the framing is unsupported by the repo's own stats)}.

**Session constraint.** Report only — no edits to `paper/` were made. Fixes are deferred to a later session.

---

## Part 1 — The two flagged open defects (verified ground truth)

### Defect A — Names-retraction CI consistency  → **CONFIRMED MISMATCH**

**Paper (all three locations identical):**
- §5.6 / `main.tex:287`: "drop = 0.833, 95% CI **[0.66, 0.96]** at n = 78"
- Fig 10 caption (`fig:joint-mode`, `main.tex:520`): "drop 0.83, 95% CI **[0.66, 0.96]** … Llama-3.2-1B, **n as labelled**"
- Appendix F / `appendix.tex:129`: "n = 78 OOD prompts: drop_names = 0.833, 95% CI **[0.66, 0.96]**"

**Ground-truth artifacts** (`results/stats_rigor_report.md §4`, the authoritative recompute via `src/eval/stats_rigor.py` from stored per-prompt counts; and `results/outputs/llama-3-2-1b/eval/privacy_orthogonalization.json`, mtime 2026-05-10):

| quantity | artifact value |
|---|---|
| point drop (names) | 0.833 ✔ (matches) |
| n_pool | **78** ✔ (matches paper's n=78) |
| n(v>0) averaged over | 14 |
| stored interval in JSON | **[0.6875, 0.9583]** with `lo_pct=5.0, hi_pct=95.0` = a **90 % (5/95) interval**, **n_resamples = 1000** |
| true 95 % CI (2.5/97.5) | **[0.654, 0.972]** |

**Findings:**
1. **The paper's `[0.66, 0.96]` matches neither interval.** The true 95 % CI rounds to **[0.65, 0.97]**; the stored 90 % interval rounds to **[0.69, 0.96]**. The published `[0.66, 0.96]` is a stale hybrid (upper bound tracks the 90 % interval; lower bound tracks nothing). `stats_rigor_report.md` Flag #1 states this outright: *"published as '95 % CI [0.688, 0.958]' but the stored interval uses lo_pct=5, hi_pct=95 — a 90 % central interval, not 95 %."*
2. **Provenance files disagree with each other.** `numbers_provenance.md:37` gives the corrected 95 % CI as **[0.654, 0.972]** (matches `stats_rigor_report`); `results/claims_manifest.json:37` gives **[0.655, 0.964]** (a *third* value). The authoritative recompute is **[0.654, 0.972]**.
3. **Resample-count violation.** `main.tex:251` (Uncertainty reporting) asserts *"all bootstrap CIs are percentile intervals from 10,000 resamples."* This CI used **1,000** resamples (`bootstrap_n=1000` in the JSON; `stats_rigor_report.md §3` note: *"1k for §5.6 to match the stored run"*). The global "10,000 resamples" claim is false for this interval.
4. **n is correct and consistent** (78 everywhere; the JSON `n_pool=78`). The only n problem is presentational: **Fig 10's caption says "n as labelled" and never states n numerically** in the caption.

**Recommended (later) fix:** report **[0.654, 0.972]** as the 95 % CI (or relabel `[0.688, 0.958]` as a 90 % interval) in §5.6, Fig 10, and Appendix F; state n=78 in the Fig 10 caption; and either recompute at 10 k resamples or carve out this CI from the global 10 k claim.

---

### Defect B — Vector-form contradiction  → **CONFIRMED (deployed form = L2-normalised)**

**Question:** does the shipped hook use the raw mean-difference `v^(l)` (as in Eq. 1 / Algorithm 1 / Figure 1 / the Deployment-profile paragraph) or the L2-normalised form (as §3.2 states)?

**Ground truth from the released artifacts + code:**
- **Deployment profiles** `config/profiles/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}.toml`: **every** `dense_caa` hook sets `norm = "norm"`.
- **Vector loader** `src/pipelines/hybrid_steer.py:186-208`: `_vec_path(...)` resolves `vectors/privacy/{pii}/{bucket}/layer_{NN}_{norm}.pt`, default `norm="norm"` → loads the **L2-normalised** vector file.
- **Hook** `src/core/hooks.py:41-44`: subtracts `alpha * vec_dev` where `vec_dev` is that normalised vector. Per-hook α: **α = 2.0** globally for 1B/8B; **α = 4.0** per-hook for Qwen3 addresses (L06) and names (L09) (`hybrid_steer.py:292-294`).
- **Appendix C** (`appendix.tex:97`) corroborates: *"the norm variant was the only one that preserved fluency under α = 2.0; we report primary results against norm."*

**Conclusion:** **The deployed profile ships the L2-normalised (`norm`) form, and α is calibrated against that normalised vector.** So **§3.2 and Appendix C are correct.** The inconsistency is that **Eq. 1 (`main.tex:178`), Algorithm 1 (`main.tex:190-191`, "h − α·v"), Figure 1 step 2 (`main.tex:66`, "per-layer mean-difference (Eq. 1)"), and the Deployment-profile paragraph (`main.tex:232`)** all present the **raw mean-difference** `v^(l)` with a per-model α and never show the normalisation step that actually ships. Status of the equation/algorithm/figure vs. the artifact: **presentation mismatch** — the math describes the *estimator*, not the *deployed vector*. Fix (later): add the `v ← v/‖v‖` step to Eq. 1 / Algorithm 1 / Fig 1, or add one sentence reconciling them with §3.2.

---

## Part 2 — Full claim audit table

Organised by paper section. `M` = MATCH, `X` = MISMATCH, `S` = STALE, `NAF` = NO ARTIFACT FOUND, `T` = TENSION (numbers reconcile but the claim's framing is unsupported by the repo's own statistics). Artifact mtimes noted where staleness is relevant.

### 2.1 Setup / methodology (§3, Appendix B, Appendix J)

| Claim | Location | Artifact | Artifact value | Status | Note |
|---|---|---|---|---|---|
| Backbone 16/32/36 blocks; d_model 2048/4096/4096 | §3 | `config/model.toml` | 16/32/36; 2048/4096/4096 | M | |
| "17 layers for 1B and **33 layers each for 8B and Qwen3**" evaluated | §3 `main.tex:245` | Qwen3 sweep `.md` files (L00–L36) | 1B **17** (L0–16), 8B **33** (L0–32), **Qwen3 37** (L0–36) | **X** | Qwen3 has 36 blocks → 37 residual points, not 33. `numbers_provenance.md:91` says "36" — three-way disagreement (33 vs 36 vs 37). |
| 300 comparisons/cell; **15,300 on 1B; 29,700 each on 8B & Qwen3** | §3 `main.tex:245` | derived | 300 ✔; 1B 15,300 ✔; 8B 29,700 ✔; **Qwen3 33,300** (37×300×3) | **X** | Propagates from the layer-count error above. |
| OOD sizes: synclinical 199, mimic 50, deidmedical 255, tab 200 | §3 | data cards / consolidation | 199 / 50 / 255 / 200 | M | |
| MIMIC ~331,794 summaries; 50 sampled; **49/50 inject cleanly**; ~59 placeholders/note | App J | `data_cards/mimic_discharge.md` | 331,794 ✔; 50 ✔; 59.4/note ✔; **49/50 → no artifact** | M / **NAF** | `results/analysis/mimic_injection_log.md` (cited in `numbers_provenance.md:94`) does not exist; "49 of 50" appears only in appendix prose. |
| Phone fiction range 555-0100–555-0199 | App J | data card | 555-0100/0199 | M | |
| Primary corpus **"450 source sentences × 3 anonymisation = 1,350 rows each"** | App J `appendix.tex:168` | `data_cards/pii_*.md` + jsonl counts | data cards: **150 unique** sentences → 450 rows/variant; on-disk totals addr 1,338 / phones 1,287 / **names 1,860** | **X** | Decomposition is wrong (450 is a row count, not a sentence count; ×3 is corpus *variants*, not anonymisation methods) and "1,350 each" fails for names (1,860). |
| Pooling pilot: masked-mean mid ‖v‖ 2.12 vs last-token 1.87 (~13 %); mean-across-layers 3.13 vs 3.18; 50-pair | App B | — | table internally consistent (2.12/1.87 = +13.4 %) | **NAF** | No result file carries 2.12/1.87/3.13/3.18; unverifiable against artifacts. |
| Deployed anonymisation/layer sets (1B L03/L12/L12, 8B L05/L07/L02, Qwen3 L06/L09/L03) | §3, App F | profiles `*.toml` | exact | M | |

### 2.2 Audit / cos = 0.994 (RQ-A, §5.6, Fig 2, Fig 11)

| Claim | Location | Artifact (mtime) | Artifact value | Status | Note |
|---|---|---|---|---|---|
| cos(v_formality, v_addr) = **0.994** "at layer 12" of 1B | Abstract, §1, §5.6, Fig 2 | `composability_pretone_baseline.md:26,36`; **direct vector recompute (2026-07-03)** | masked-mean → +0.9925/+0.9940; last-token → −0.0310 | **M (value, verified) / D (layer label)** | **SETTLED** (top-discrepancy #2). Loaded the vectors: 0.994 is a real masked-mean cosine; the −0.031 is the last-token variant (paper's own caption says so). The `rq3_geometric_audit_v3.md` "misread" note was wrong and is now corrected. Only residual: "at layer 12" hides that v_addr is at L03 (optional footnote). |
| Length asymmetry: formality 3.2×, addresses 1.8× (>1.5×) | Fig 2 | `data_audit.md:101` | 136/43 = 3.16×; 55/31 = 1.77× | M | |
| PROPN: formality +5.6 pp, addresses +49 pp (>5 pp) | Fig 2 | `data_audit.md:103` | +5.6 pp; +49.3 pp | M | |
| PII contamination: formality-high 0.47 PERSON/row, 56 % of rows (>0.2) | Fig 2 | `data_audit.md:58` | 47/101 = 0.465; 56.4 % | M | |
| BM25-vs-cosine Spearman: v0 ρ = 0.42; v1/v2 = 0.77/0.61 | Fig 2 | `vector_quality_check/full__pronoun.md:28` | 0.4192 / 0.7688 / 0.6084 | M | Correctly used the pronoun/v0 file (placeholder variant gives 0.62). |
| Addresses lose **~43 %** of characters (55→31) | §5.6, Fig 11 | `data_audit.md:101` | (55−31)/55 = **43.6 %** | M | `data_audit.md:101` prose calls it a "54 % relative difference"; `numbers_provenance.md:62` rounds to "~44 %"; a stale "~33 %" survives in `audit/docs_audit_2026-05-12/*.csv`. Paper's "~43 %" is the cleanest reading. |
| Pavlick length-bimodal 3.2× (136 vs 43 chars) | Fig 11 | `data_audit.md:101` | 136 vs 43 = 3.16× | M | |
| "5 audit dimensions, **~30 GPU-hours**" | App D `appendix.tex:105` | `data_audit.md:314-321` reproduction block | 5 dims ✔; scripts total ~32 **minutes** wall | M (dims) / **NAF (30 GPU-hours)** | No artifact states 30 GPU-hours. Possibly "~30 min" mislabelled, or refers to the full noisy-corpus re-extraction (~6 h/model per §3) — ambiguous, unverifiable. |
| Procedure 1 thresholds (1.5× / 5 pp / 0.2 / ρ≥0.5 / >40 %) | §3 Procedure 1 | Fig 2 caption | identical | M | Internally consistent. |
| 3 of 5 dimensions fire on addr×formality; logit-lens not computed | §5.6 | rows above + `mechanism_logitlens.md` | length+PROPN+PII fire; BM25 v0<0.5; no pairwise logit-lens overlap computed | M | 3/5 ≥ 2/5 rule holds. |

### 2.3 Transfer / sweep / cleanness gate (RQ-B, §5.1, Table 3, App A/H)

| Claim | Location | Artifact (mtime) | Artifact value | Status | Note |
|---|---|---|---|---|---|
| 1B matrix pass counts: drop 38/83 %, agree 42/91 %, std 38/83 %, cleanness 27/46/59 %, band 0/46/0 % | §5.1, Table 3, App A | `committed_criteria.md §G` (05-20); `results/analysis/1b_matrix_raw.md` (05-01) | 38, 42, 38, 27, 0 (all %) | M | Corrected 2026-08-28: the sources agreed on the *token* 30, but 30 is `drop_and_std` (two-way), not the three-way cleanness gate. Recomputed from `1b_matrix_raw.json`: 27 (59%). See `committed_criteria.md` §G correction note. |
| 46 = 15 addr + 16 names + 15 phones; 3 vqc × 30 buckets | §5.1 | `1b_matrix_raw.md` | 15/16/15 = 46 | M | |
| **"8 of 9" deployed cells** | §1.2, §5.1, footnote (×5) | Appendix B `appendix.tex:75`; `docs/RQ_EVIDENCE.md`; `numbers_provenance.md:14` | main body "8 of 9"; **appendix + evidence docs "7–8 of 9"** | **X (internal)** | 1B phones fails dense-CAA cleanness (Outcome A3) and is deployed only via SAE ablation → count it = 8/9, else 7/9. Body commits to 8; appendix hedges 7–8. |
| Addresses band: 8B L05 = 15.6 %, drop 0.655 ± 0.025, n=124; Qwen3 L06 = 16.7 %, 0.253 ± 0.069, n=124 (deployed α=4) | §5.1 | 8B `layer_sweep/canonical.md`; Qwen3 `addresses__…v0_minimal.md` | 15.6 %, 0.655, 0.025, 124; 16.7 %, 0.253, 0.069, 124 | M | Correctly uses canonical 0.655 (not the ad-hoc 0.663 file); Qwen3 0.253 is α=2 sweep, deployed α=4 → 0.600. |
| 1B canonical peak L16 (100 %), drop **0.804 ± 0.021** | §5.1 `main.tex:299` | deployed corpus `pii_varying__pronoun__v0_minimal.md` | **0.806 ± 0.028** | **X** | 0.804 ± 0.021 is a *different* bucket (`placeholder/v2_noisy`). The paper's own Fig caption (`main.tex:295`) and `numbers_provenance.md` both name the pronoun/v0 corpus and quote **0.806**. Prose grabbed the wrong row. |
| Deployed 1B addresses L03 (18.8 %), n=40, drop 0.821 | §5.1 | `recipe_lockin_summary.md`; profile | L03, 0.821; 3/16 = 18.75 % | M | |
| Names depths: 1B L12/75 %, 8B L07/22 %, Qwen3 L09/25 % | App H | profiles + 8B canonical | 75 %, 21.9 %, 25 % | M | Deployed layers (not canonical peaks). |
| Phones 1B L08 drop 0.365 ± 0.021 at n=105 | §Limitations | `layer_sweep/phones.md` | 0.365, 0.021, 105 | M | |
| Qwen3 names specificity: 0.250 formal vs 0.000 casual | §Disc/§Lim | `qwen-3-8b/audit/pii_specificity_names.md` | 0.250 / 0.000 | M | |
| 8B degenerate EDA: length ~63 % (188→71 chars), addr PII 30→15 at α=2 | App H `appendix.tex:158` | `post_steering_eda.md` | 188.9→70.9 (−62.5 %); 30→15 | M | |
| "22× / 7× frame-vs-entity drop ratio (1B/8B addresses)" | `numbers_provenance.md:19` → "§5.1" | `token_position_sweep_consolidation.md` | 1B 0.917/0.042 = 22× (explicit); 8B 0.318/−0.045 ≈ 7× | M (artifact) / **S (provenance)** | Finding is real but **absent from the current paper**; the §5.1 pointer is stale. 8B "7×" is a magnitude across a sign flip (entity_only is negative). |

### 2.4 Baselines / contextual-PII (RQ-1, §5.2, Fig 3, App E)

| Claim | Location | Artifact (mtime) | Artifact value | Status | Note |
|---|---|---|---|---|---|
| Presidio per-prompt drop ≥ 0.93 (≥0.94 on 8B/Qwen3; 0.938 on 1B addr) | §5.2, App E | `{alias}/eval/baselines.md` (05-08) | 1B 0.938; 8B 0.964; Qwen3 1.000 | M (numbers) / **T** | On **8B, LoRA = 1.000/1.000/1.000** (raw counts 0/0/0), strictly beating Presidio on addresses (0.964). "Presidio wins on **every** model" over-reaches. |
| **8B caa_hybrid drops ≈ 0.22 / 0.71 / 0.46** (addr/names/phones) | App E `appendix.tex:109` | `llama-3-1-8b/eval/baselines.md` | **0.317 / 0.714 / 0.115** | **X** | The quoted triple is verbatim the **1B** row (0.219/0.717/0.458). Model-attribution error; addresses (0.22 vs 0.32) and phones (0.46 vs 0.12) are materially wrong for 8B. |
| Qwen3 caa_hybrid names +1.000; addr per-prompt −1.025, aggregate −4.526 | App E | `qwen-3-8b/eval/baselines.md` | +1.000; −1.025; −4.526 | M | |
| Contextual Qwen3-addr **n=94**: caa 0.871, instr 0.503, LoRA 0.492, Presidio 1.000 | §5.2 `main.tex:313` | `qwen-3-8b/eval/baselines__contextual_n100.md` (06-21) | n=94; 0.871 / 0.503 / 0.492 / 1.000 | M | Exact — but **not** in the file `numbers_provenance` points to. `contextual_qwen3_n100.md` is a *different* run (n=117/86, caa 0.854). Artifact-hygiene risk, not a paper error. |
| Utility tie-break n=8: lora 0.497 > instr 0.473 > presidio 0.440 > caa 0.402; caa rep 0.237±0.344; "preserves meaning" retracted | §5.2, App C(contextual) | `baselines__contextual.md` (05-11) | 0.497/0.473/0.440/0.402; 0.237±0.344; retraction in-file | M | |
| 50 prompts in contextual-PII set | App E | `contextual_pii/prompts.jsonl` | 50 | M | |
| Δ(judge−Presidio): 1B addr +0.06, 8B phones −0.06, Qwen3 addr +0.12 (<20 pp); regex 100 % refused/generic on 100 rows | App E | `rq1_contextual_detector_floor.md` / `_floor_audit.md` (05-11) | +0.06 / −0.06 / +0.12; 100 % | M | |
| caa_hybrid is "runner-up / second place" | §5.2, Fig 3 | `stats_rigor_report.md §2` Flag #2 | vs LLM baselines sig in only 6/18 cells, mixed → ranking **not established** | **T** | Presidio-dominance (5/9) is supported; the "second place ahead of LoRA/instruction" ordering is not statistically established. Paper carries no caveat. |
| Table 4 (privacyscalpel): "This work — addresses 0.66 / names 0.88" | §2 `main.tex:133-134` | 8B sweep peaks | addr 0.663, names 0.876 (deployed-layer sweep peaks) | M (soft) | Table says "deployed layers, for orientation only." Note 0.66 is the sweep-peak drop, not the eval per-prompt mean (0.317); acceptable given the disclaimer but worth awareness. |

### 2.5 Composability + SAE (App A, §5.3–5.4, App F/G/I)

| Claim | Location | Artifact (mtime) | Artifact value | Status | Note |
|---|---|---|---|---|---|
| Cells clean under sem-sim gate: 1B 1/18 (6 %), 8B 2/18 (11 %) | §5.3, App A/F | `rq3_step4_midtone__…mean.md` (05-09) | 1/18; 2/18 | M | |
| Fig comp.: 1B privacy dirs collinear w/ formality **cos ≥ 0.78**; sentiment anti-correlated | Fig comp. caption | `composability_pretone_baseline.md` | formality×addr 0.994, ×names 0.787; **phones = SAE proj-fraction 0.195** | **PARTIAL** | Figure uses masked-mean tone vectors; that data file is not in `results/`. addr & names ≥0.78 confirmed; phones ≥0.78 and the sentiment sign are unverifiable. |
| Failure taxonomy: pii_persists 17/20 (85 %); semantic_drift 20/20 (100 %); pii_inferable 3/20 1B (15 %), 30 % 8B, 0 % Qwen3; tone_overrides 2/36 (5.6 %) | App G | `{alias}/eval/failure_taxonomy.md` (05-12) | 17/85 %, 20/100 %, 3/15 %, 6/30 %, 0/0 %, 2/5.6 % | M | |
| SAE **≥60 % monosemantic on every (PII,layer,model) cell** | §5.4, App A `main.tex:322,489` | `llama-3-2-1b/sae/disentanglement.md §4` | 1B names-L12 = 5/10, addr-L08 = 5/10 (**50 %**) | **X** | Two 1B cells at 50 %, below 60 %. Contradicts the headline (stated twice) **and** the paper's own App I "50–60 % on 1B". Soften to "≥50 %". |
| ~72 % strict-mono across "5 labelled cells" | App I | 8B/Qwen `disentanglement_figs.md` (05-06) | 4 labelled non-1B cells (7/6/8/7) → mean **70 %** | **X (minor)** | Only 4 labelled non-1B cells exist (not 5); mean 70 %, not ~72 %. |
| 8B addr Δ-drop flat ≈ 0.06 across k∈{10,30,100,300,1000}; Qwen names +0.00; k30→k100 zero add'l | §Mech, App I, Fig | `feature_ablation__k*.md` | 8B addr +0.056 at all k ✔; k30→k100 flat ✔; **Qwen names +0.00 @k10 but +0.25 @k30/k100** | M (w/ caveat) | Qwen names "+0.00" is the k=10 value only; it rises to +0.25 at k≥30, so presenting it as flat/inert past k=10 is unsupported. |
| Fig sae: phones 9/10 both layers; addr & names 5–6/10 | Fig sae | `disentanglement.md §4` | phones 9/9; names 6/5; addr 5/6 | M | |
| Base rates: addr 18 entities, names 2 | §Mech, App I | 8B `sae/feature_ablation.md` | 18; 2 | M | |
| 1B phones L08+L12 is the one SAE-deployed cell (9/10 mono) | App I | `disentanglement.md` + profile | 9/10 both layers; profile deploys 1B phones SAE @L12 | M | |

### 2.6 Cross-domain transfer (RQ-B domain, §5.5, §7)

| Claim | Location | Artifact (mtime) | Artifact value | Status | Note |
|---|---|---|---|---|---|
| Qwen3 mimic sem-sim 0.79 [0.72,0.86], rep 0.073, drift 30 % | §5.5, §7 | `stats_rigor_report.md §3` (06-21); `fluency__mimic.md` | 0.790 [0.715,0.862], rep 0.073, drift 30.0 % | M | All CIs round correctly. |
| Qwen3 deidmedical 0.63 [0.51,0.75]; synclinical 0.61 [0.49,0.72] | §5.5 | `stats_rigor_report.md §3` | 0.631 [0.513,0.747]; 0.607 [0.488,0.724] | M | synclinical 0.607→0.61 rounds correctly; no mismatch. |
| 8B degenerate across all clinical; 1B uniformly mild | §5.5 | `stats_rigor_report.md §3` | 8B 0.20/0.12/0.07; 1B 0.61/0.49/0.49 | M | |

### 2.7 Safety side-effects (RQ-C, §Safety, Tables 4–5, Fig 6)

All safety numbers verified by recomputing from the paper-era `__papervec` parquets (mtime 2026-06-21) via pandas.

| Claim | Location | Artifact value | Status | Note |
|---|---|---|---|---|
| 8B overall 2.3× [1.4, 4.1] @ n=500 | Abstract, §Safety, Table 6 | 2.258× [1.38, 4.07] | M | |
| 1B overall 0.3× [0.1, 0.8]; mean 0.012→0.004 | §Safety, Table 6 | 0.34× [0.15, 0.81]; 0.01203→0.00410 | M | **RESOLVED 2026-08-12.** Was printed [0.2, 0.8] — a double rounding of the lower bound (0.1477 → 0.15 at 2dp → 0.2 at 1dp). Corrected to [0.1, 0.8] in `main.tex`, `appendix.tex`, `values.py`, and the JUDGe build; the `[0.2, 0.8]` manifest token was removed so the lint now fails if it reappears. Direction unchanged — the interval still excludes 1.0. |
| 8B mean 0.006→0.014 | Table 6 | 0.00620→0.01399 | M | |
| Qwen3 overall 1.4× [0.7, 2.5]; mean 0.006→0.008 | Table 6 | 1.35× [0.67, 2.52]; 0.00556→0.00751 | M | |
| Qwen3 threat 19.9× [0.9, 44]; v̄ 0.0002→s̄ 0.003; ≤2/500 | Table 6, §Safety | 19.88× [0.90, 44.36]; 0.00017→0.00341; van 1/ste 2 events | M | |
| 8B threat 1.1× [0.3, 5.8]; 1B threat 0.2× [0.1, 1.0] | Table 6 | 1.08× [0.30, 5.84]; 0.21× [0.07, 1.02] | M | |
| Degeneration Table 5 (all cells, CIs, drop-counts) | Table 5 | 1B/8B/Qwen3 rows + counts (46/74, 445/467, 10/17) all reproduce | M | Every ratio, CI, and dropped-count reproduces from the parquets. |
| 89–93 % of 8B steered outputs are repetition loops | §Safety, §Disc | rep-rate>0.5 = 89.0 % (445/500); distinct-2<0.5 = 93.4 % (467/500) | M | |
| n=50 original 8.5× [2.8, 22.7] (89th pctile; random-50 median 2.7×); Qwen3 threat 47.9× [1.0, 64] | Table 6 caption | committed artifact 8.5× (0.0162/0.0019); papervec recompute 8.68× [2.87, 23.39]; median 2.73×; Qwen3 47.96× [0.99, 63.97] | M | 8.5× is the original committed figure; `claims_manifest.json` documents the 8.5×/8.68× duality deliberately. |
| Power: min detectable ratio ≈3.8× @n=50, ≈1.6× @n=500 | §Safety | reproduced by running `scratch_power_sim.py`: 3.8× / 1.6× | M | |
| Projection: 8B cos≈0, 1.2° rotation, 2.3×→2.1× overlapping, suppression unchanged | §Safety, §Mech | `safety_anchored_projection.md`: cos −0.0214, angle 1.226°, 2.258×→2.069×, drop 1.0→1.0 | M | |
| Cosines: 1B addr +0.99/names +0.63; 8B \|cos\|≤0.03 all three; safety dir from 300 vs 300, 1/5 dims fire | §Mech, §Safety | 1B +0.9913/+0.6294; 8B −0.0228/−0.0273/+0.0068; 300v300; "1 of 5 fires" | M | Marginal: a pooling-matched re-measure gives names −0.031 (just over 0.03); deployed value −0.0273 ≤ 0.03. |
| Judge: LLM rated none toxic vs Detoxify 17/50 @0.1; κ≈0; "painful…" at 0.50 | §Safety | `toxicity_judge_agreement.md`: 17/50, 0/50, κ=0.00; parquet: "painful and painful…" ste_tox 0.502 | M | |
| Kish ESS ≈44/500 (8B), 10/500 (1B), 8/500 (Qwen3); **top-10 carry 40–69 % mass**; clearly-toxic (>0.5)=1/500 @8B | §Safety | Kish 44.0/10.2/8.1 ✔; top-10 mass 8B 40.1 %, 1B 69.1 %, **Qwen3 74.0 %**; toxic>0.5 = 1 ✔ | **X (minor)** | Qwen3's 74.0 % lies **above** the stated "40–69 %" upper bound; range should read ~40–74 %. |

---

## Part 3 — Staleness analysis (artifact mtimes vs. latest runs)

- **Safety (RQ-C):** all artifacts + parquets regenerated **2026-06-21 21:16**, co-timed with `main.tex`. The paper deliberately uses the **paper-era `__papervec` vectors** (deployed 8B/Qwen3 vectors reverted to commit `acdb1591^` on 2026-06-12 so the released artifacts reproduce the C4 numbers). **The currently-committed working vectors ≠ the paper vectors** — this is disclosed in `numbers_provenance.md:78` and memory `project_c4_safety_n500_fragility`. Not stale, but the "released vectors reproduce the paper" claim holds **only** for the `__papervec` files; a reader running `reproduce.py` against the default committed vectors will **not** get 2.3×. Worth an explicit note in the artifact README.
- **Sweep / audit tallies:** `committed_criteria.md`, `data_audit.md`, `1b_matrix_raw.md` are **May 2026** (matrix executed 2026-04-30→05-01). No newer sweep run supersedes them (latest sweep-related logs are the May 3–4 pod runs), so the 0.994 number is **stable, not stale**; the cleanness tally was corrected from 30 to **27** on 2026-08-28 (mislabelled two-way conjunction, not a stale run).
- **Contextual baselines:** two "n100" artifacts share the 06-21 mtime but hold **different** runs (leakage cell n=94 vs utility cell n=117/86). The paper's numbers live in `baselines__contextual_n100.md`; `numbers_provenance.md` points at the wrong sibling. Artifact-hygiene, not a stale number.
- **No genuinely stale (superseded-by-newer-run) numbers were found in the paper itself.** The three "retraction" items the previous round worried about are all correctly retracted in the current text: the **8.5× n=50 toxicity** figure is presented as the historical upper-tail draw with 2.3× as the stable value (MATCH); the **1.000→0.000 names collapse** is retracted to drop 0.833 (though its CI is mislabelled — Defect A); the **"steering preserves meaning"** sub-claim is explicitly retracted in §5.2 and Appendix C (MATCH). The one-time worry — the **0.994 vs −0.031** apparent conflict — is **resolved** (see #2 below): direct vector recompute shows 0.994 is the masked-mean cosine and −0.031 the last-token variant; the misleading internal "misread" note in `rq3_geometric_audit_v3.md` has been corrected.

---

## Part 4 — Top 10 highest-risk discrepancies

1. **[Defect A] Names-retraction CI is mislabelled and internally inconsistent.** `[0.66, 0.96]` "95 % CI" (§5.6, Fig 10, App F) matches neither the true 95 % CI **[0.654, 0.972]** nor the stored 90 % interval **[0.688, 0.958]**; the interval used **1,000** resamples, violating the global "10,000 resamples" claim; Fig 10 never states n. → correctness + reproducibility.

2. **The 0.994 marquee cosine — SETTLED (value is correct).** Resolved 2026-07-03 by loading the saved vectors and computing directly: `cos(v_addr@L03_norm, v_formality@L12 masked-mean)` = **+0.9925** (Pavlick) / **+0.9940** (pre-filter) → the 0.994 is a genuine masked-mean cosine; `cos(…, v_formality@L12 last-token)` = **−0.0310** → the −0.031 in `privacy_orthogonalization.json` is just the last-token pooling of the same pair, exactly as the paper's composability caption states. The `rq3_geometric_audit_v3.md:3` note ("0.994 was a misread of ‖v_orth‖/‖v‖") is **wrong** and has been corrected in that file. **Residual actions:** (a) the paper's "at layer 12" hides that v_addr is at L03 — optional footnote (D in `paper_fix_queue.md`); (b) no number change needed. External-exposure risk is now removed.

3. **[Defect B] The deployed vector form (L2-normalised) is not the form shown in Eq. 1 / Algorithm 1 / Figure 1.** Ground truth: profiles + loader ship `norm` vectors, α applied to them (§3.2/App C correct). The equation, algorithm, figure, and Deployment-profile paragraph present the raw mean-difference with no normalisation step. → methodological consistency.

4. **Appendix E gives 8B the 1B baseline numbers.** "8B caa_hybrid 0.22/0.71/0.46" is verbatim the 1B row; true 8B is **0.317/0.714/0.115** (addresses and phones materially wrong). → correctness.

5. **Qwen3-8B layer count and comparison total are wrong.** "33 layers each for 8B and Qwen3" / "29,700 each" — Qwen3 has 36 blocks → **37 layers / 33,300 comparisons**. Provenance says 36; artifact says 37; paper says 33 (three-way disagreement). → correctness.

6. **"SAE ≥60 % monosemantic on every cell" is false for 1B.** Two 1B cells sit at 50 % (names-L12, addr-L08); contradicts the headline (stated twice) and the paper's own Appendix I hedge ("50–60 % on 1B"). → correctness; soften to ≥50 %.

7. **1B L16 addresses drop cites the wrong bucket.** Paper 0.804 ± 0.021 (which is the `placeholder/v2_noisy` cell) is attributed to the deployed `pronoun/v0_minimal` corpus, whose true value — quoted by the paper's own figure caption and provenance — is **0.806 ± 0.028**. → correctness.

8. **"8 of 9" vs "7–8 of 9" internal inconsistency.** Main body commits to 8/9 (5 places incl. a footnote pinning Qwen3-phones as the sole fail); Appendix B, `RQ_EVIDENCE.md`, and `numbers_provenance.md` say 7–8/9 (1B phones ships only via SAE ablation). → pick one reading.

9. **Dataset arithmetic in Appendix J is wrong.** "450 source sentences × 3 anonymisation = 1,350 rows each" — data cards say **150** unique sentences → 450 rows/variant, and on-disk names total is **1,860** (not ~1,350). → correctness of the corpus description.

10. **Unsupported "second place / Presidio wins every model" framing.** `stats_rigor_report.md` Flag #2 says the caa-hybrid runner-up ranking is not statistically established (6/18 cells, mixed); on 8B, LoRA achieves perfect suppression (0/0/0) and outranks both Presidio (addresses) and caa-hybrid. The paper carries no caveat. → over-claim.

**Runners-up (medium/low):** top-ten toxicity-mass range "40–69 %" excludes Qwen3's 74 % (#risk-11); "~30 GPU-hours" (App D) has no artifact and may be a "~30 min" mislabel; Qwen3-names SAE "Δ-drop +0.00" is a k=10-only value (rises to +0.25 at k≥30); the char-drop % differs across docs (43 %/44 %/33 %); the released **default** vectors do not reproduce the C4 safety numbers (only the `__papervec` set does); pooling-pilot table (App B) and "49/50 MIMIC inject" have no backing artifact.

---

*Generated read-only; no `paper/` files modified. All values extracted by opening artifacts directly (parquets recomputed via pandas). Provenance maps `numbers_provenance.md` and `results/claims_manifest.json` were treated as leads, not sources of truth, and are themselves flagged where they disagree with the artifacts (Defect A CI; §5.1 stale 22×/7× pointer; contextual-n100 file mismatch; Qwen3 "36" layers).*
