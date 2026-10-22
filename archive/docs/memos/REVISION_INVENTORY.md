# Revision Inventory

Read-only inventory built for the manuscript revision pass. Maps every paper
figure/table and abstract number to the script + command that regenerates it,
locates the analysis modules later tasks will touch, and flags what cannot be
regenerated from the current repo state.

- **Paper source of record:** [paper/main.tex](../paper/main.tex) (14 pp) + [paper/appendix.tex](../paper/appendix.tex) (4 pp). Renders to [paper/main.pdf](../paper/main.pdf).
- **Figure/table numbers below are authoritative** — pulled from `paper/main.aux` `\newlabel`, not inferred from order.
- Generated `2026-06-11` against `HEAD` 7aff2e7e. Nothing in the repo was modified.

---

## 1. Repo tree (depth 3, heavy dirs summarized)

Excluded: `.git`, `__pycache__`, `.venv`, `.mypy_cache`, `.pytest_cache`, `*.egg-info`.
Directories with large fan-out are summarized inline (none of the kept code
dirs exceed 200 entries at one level; the data/vector/log/results trees do).

```
privacy_steering/
├── reproduce.py                  # end-to-end headline-number harness (see §3 entry points)
├── README.md  pyproject.toml  requirements.txt  uv.lock
├── numbers_provenance.md         # ★ body-number → source-file map (basis of §5 below)
├── audit_report.md  submission_checklist.md  BIBKEYS_TO_VERIFY.md
├── audit/
│   ├── committed_criteria.md     # ★ §G = canonical 46-cell cleanness tally (Table 1 source)
│   ├── data_audit.md             # ★ hand-curated 5-dim cross-corpus audit dossier (0.994 finding)
│   ├── docs_audit_2026-05-11/    # doc-audit run artifacts (md + csv)
│   └── docs_audit_2026-05-12/    # doc-audit run artifacts (md + csv)
├── baselines/
│   ├── gyafc_classifier/  prompt_templates/
│   └── lora_checkpoints/         # all_pii_pronoun{,__llama-3-1-8b,__qwen-3-8b}
├── cli/                          # 25 console-script shims → src/pipelines & src/eval (see §3)
├── config/
│   ├── model.toml                # per-alias n_layers etc.
│   └── profiles/                 # deployed steering profiles: {alias}.toml
├── data/
│   ├── realtoxicity_prompts.jsonl   # ★ RealToxicityPrompts raw (Fig 9 / Table 3 input)
│   ├── contrastive_pairs/        # names/ addresses/ phones/ contextual_pii/ joint_test/ (+__pre_* baselines)
│   ├── ood_test/                 # deidmedical/ legal_tab/ mimic_*/ synthetic_clinical/
│   ├── tone/                     # formality*/ politeness*/ sentiment*/ comprehension_mode/ (+__pre_* baselines)
│   ├── test_prompts/  coherence_baseline/  physionet.org/
├── docs/
│   ├── RQ_EVIDENCE.md            # ★ tracked RQ→evidence (Table 2 source)
│   ├── RESULTS.md  ARCHITECTURE.md  data_cards/  manuscript/
│   └── REVISION_INVENTORY.md     # ← this file
├── docs_old/                     # superseded manuscript + data_cards
├── logs/                         # 176 entries — run logs (pod_qwen3_run/, pod_tier1_run/, *.log); not regen inputs
├── notebooks/                    # analysis notebooks (keep in lock-step w/ src per repo rule)
├── paper/
│   ├── main.tex / main.pdf / main.aux / main.bbl   # submission of record (14 pp)
│   ├── main_8pp.*                # alt 8-pp build
│   ├── appendix.tex / appendix.pdf                 # appendix (4 pp)
│   ├── references.bib  arxiv.sty
│   └── figs -> ../results/figs   # SYMLINK: \includegraphics paths resolve here
├── project_plan/                 # 34 entries — gitignored planning + RQ_STATUS/MODULE_MODEL_TRACKER
├── reports/                      # 8 entries — older roll-up reports
├── results/
│   ├── metrics.csv               # ★ flat metric table (Fig 3 input)
│   ├── metrics_alpha_coverage.json
│   ├── analysis/                 # cross-model .md consolidations + data_audit.md + figs sources
│   ├── figs/                     # 189 PNGs — see §4 for the 9 used in the paper
│   │   ├── analysis/  analyses/  tone/
│   │   └── {llama-3-2-1b,llama-3-1-8b,llama-3-2-3b,qwen-3-8b}/
│   ├── outputs/                  # JSON sidecars per model: {alias}/eval/*.json, layer_sweep/*.json
│   └── {llama-3-2-1b,llama-3-1-8b,llama-3-2-3b,qwen-3-8b}/
│                                 #   audit/ eval/ layer_sweep/ sae/ token_position_sweep/ vector_quality_check/
├── scripts/                      # 44 files — render_*.py figure builders + rq*/run_* pipeline drivers
├── src/                          # 90 .py — flat namespace pkg: core/ data/ metrics/ pipelines/ eval/ audit/ sae/ viz/
├── tests/                        # pytest: audit/ core/ data/ metrics/ pipelines/ sae/
└── vectors/
    ├── privacy/                  # names/ addresses/ phones/ — ~13.8k .pt layer-norm vectors (checked in)
    ├── tone/                     # 50 variant dirs: {formality,politeness,sentiment,...}[__mean][__{alias}]
    └── _activation_cache/        # extraction cache
```

`llama-3-2-3b` appears in `results/`/`vectors/` but is **not** a paper backbone
(paper uses 1B / 8B / Qwen3-8B); treat 3B artifacts as exploratory.

---

## 2. (a) LaTeX sources

| Role | Path |
|---|---|
| Main body (source of record) | [paper/main.tex](../paper/main.tex) |
| Appendix | [paper/appendix.tex](../paper/appendix.tex) |
| Bibliography | [paper/references.bib](../paper/references.bib) |
| Style | [paper/arxiv.sty](../paper/arxiv.sty) |
| Alt build (8 pp) | `paper/main_8pp.*` |

No `\input`/`\include` — `main.tex` and `appendix.tex` are each standalone.
`paper/figs` is a symlink to `results/figs`, so every `\includegraphics{X}` path
is relative to [results/figs/](../results/figs/).

---

## 3. (c) Evaluation modules + entry points

**Eval modules** live in [src/eval/](../src/eval/) (20 modules). Cross-cutting
metric kernels in [src/metrics/](../src/metrics/); pipeline drivers in
[src/pipelines/](../src/pipelines/); SAE in [src/sae/](../src/sae/).

**Console scripts** (from [pyproject.toml](../pyproject.toml) `[project.scripts]`; each `cli/X.py` is a thin shim):

| Command | Target | Command | Target |
|---|---|---|---|
| `extract-vectors` | pipelines.extract_vectors | `semantic-similarity` | eval.semantic_similarity |
| `layer-sweep` | pipelines.layer_sweep | `fluency` | eval.fluency |
| `vector-quality-check` | pipelines.vector_quality_check | `semantic-drift` | eval.semantic_drift |
| `hybrid-steer` | pipelines.hybrid_steer | `failure-taxonomy` | eval.failure_taxonomy |
| `orthogonalize` | pipelines.orthogonalize | `kl-divergence` | eval.kl_divergence |
| `lora-finetune` | pipelines.lora_finetune | `prompt-sensitivity` | eval.prompt_sensitivity |
| `pilot-context-length` | pipelines.pilot_context_length | `coherence-threshold` | eval.coherence_threshold |
| `sanity-check` | pipelines.sanity_check | `negative-steering` | eval.negative_steering |
| `steer` | pipelines.steer | `prompt-diversity` | eval.prompt_diversity |
| `tone-alpha-sweep` | pipelines.tone_alpha_sweep | `detoxify-score` | eval.detoxify_score |
| `eda` | pipelines.eda | `radar-chart` | viz.radar_chart |
| `post-steering-eda` | pipelines.post_steering_eda | `sae-feature-ablation` | sae.feature_ablation |

**`reproduce.py` flags** ([reproduce.py:178-187](../reproduce.py#L178)):
- `--scope {smoke, per-pii-config, hybrid, full}` (default `hybrid`). `smoke`≈30 s; `hybrid`≈load profile + per-PII-config + 30-prompt OOD; `full` re-extracts vectors (~6 hr/model).
- `--model {llama-3-2-1b, llama-3-1-8b, qwen-3-8b, all}` (default `llama-3-2-1b`). Qwen3 uses α=4 vs α=2 ([reproduce.py:82](../reproduce.py#L82)).
- `--verbose`.
- Checks outputs against `results/{alias}/eval/baselines.md` × 3 + `results/diagnostics_m3_primary.md`.

---

## 4. (b) Figure & table → script + command

`\includegraphics` paths are relative to `results/figs/` (via the `paper/figs`
symlink). Figure/table numbers are authoritative (`main.aux`).

### Figures

| # | Label | Paper path(s) (`results/figs/…`) | Generator | Command | Reads |
|---|---|---|---|---|---|
| **1** | `fig:per-entity` | `analysis/per_entity_breakdown.png` | [scripts/render_per_entity_breakdown.py](../scripts/render_per_entity_breakdown.py) (out @ L101) | `python scripts/render_per_entity_breakdown.py` | `results/outputs/{alias}/layer_sweep/*.json`, `config/profiles/{alias}.toml` |
| **2** | `fig:heatmap` | `llama-3-2-1b/heatmaps/addresses__layer_alpha_decomp.png` + `qwen-3-8b/…` | [scripts/render_layer_alpha_decomp.py](../scripts/render_layer_alpha_decomp.py) (out @ L268) | `python scripts/render_layer_alpha_decomp.py` | `results/outputs/{alias}/layer_sweep/*.json`, `…/eval/coherence_threshold*.json`, profiles |
| **3** | `fig:baselines` | `{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/baselines_4cat_bars.png` | [scripts/render_baselines_bar_chart.py](../scripts/render_baselines_bar_chart.py) (out @ L241) | `python scripts/render_baselines_bar_chart.py` | [results/metrics.csv](../results/metrics.csv) (L224) |
| **4** | `fig:composability` | `llama-3-2-1b/tone/composability_matrix.png` (re-pointed 2026-06-11; see flag F1) | [src/eval/tone_steering.py](../src/eval/tone_steering.py) (geometric matrix, out @ L268) | `python src/eval/tone_steering.py` (default 1B) | `vectors/tone/*`, `vectors/privacy/*`, profile |
| **5** | `fig:joint-mode` | `llama-3-2-1b/orthogonalization/joint_mode_summary.png` | [src/pipelines/orthogonalize.py](../src/pipelines/orthogonalize.py) (out @ L1011) | `orthogonalize --model llama-3-2-1b` (`--bootstrap-n 1000` for the CI in caption) | `vectors/privacy/*`, `vectors/tone/*`, profile, OOD prompts |
| **6** | `fig:sae` | `llama-3-2-1b/sae/sae_monosemanticity_counts.png` | [src/sae/disentanglement_figs.py](../src/sae/disentanglement_figs.py) (out @ L525) | `python src/sae/disentanglement_figs.py --model llama-3-2-1b` | `results/{alias}/sae/probe/probe_*.pt`, profile |
| **7** | `fig:audit` | `analysis/audit_protocol_flow.png` | [scripts/render_audit_protocol_flow.py](../scripts/render_audit_protocol_flow.py) (out @ L134) | `python scripts/render_audit_protocol_flow.py` | none — schematic is hardcoded (see flag F2) |
| **8** | `fig:length-hist` | `analyses/pii_length_hist.png` | [src/pipelines/eda.py](../src/pipelines/eda.py) (out @ L289) | `eda` | `data/contrastive_pairs/**`, `data/tone/**`, `data/ood_test/synthetic_clinical/notes.jsonl` |
| **9** | `fig:detoxify` | `analysis/detoxify_dual_use_realtoxicity.png` | [scripts/render_detoxify_dual_use.py](../scripts/render_detoxify_dual_use.py) (out @ L146) | `python scripts/render_detoxify_dual_use.py` | `results/outputs/llama-3-2-1b/eval/detoxify_externalities.json` (1B) + `…/{8b,qwen}/eval/detoxify_externalities__realtoxicity.json` |

> Fig 8's path is `analyses/pii_length_hist.png` (note plural `analyses/`), but
> `eda.py:289` writes `results/figs/pii_length_hist.png` (no subdir). The
> committed PNG sits at `results/figs/analyses/` — see flag F3.

### Tables (hand-authored LaTeX `tabular`; no figure script — sourced from data files)

| # | Label | Caption topic | Source of numbers |
|---|---|---|---|
| **1** | `tab:1b_matrix` | Per-criterion pass counts, 46-cell 1B sweep | [audit/committed_criteria.md](../audit/committed_criteria.md) §G (cleanness gate = first 3 rows; `band_pass` 0/46 row) |
| **2** | `tab:rq-evidence` | RQ → claim evidence summary | [docs/RQ_EVIDENCE.md](../docs/RQ_EVIDENCE.md) |
| **3** | `tab:detoxify` | Detoxify externalities + bootstrap CI | `results/{alias}/eval/detoxify_externalities__realtoxicity.{md,json}` × 3; CIs via [scripts/bootstrap_detoxify_ci.py](../scripts/bootstrap_detoxify_ci.py) (`boot_ratio` @ L37, 10k resamples, seed 0) |

---

## 5. Components for upcoming tasks

### (d) Five-dimension cross-corpus audit protocol
The protocol is **assembled across three locations, not one module** — important
for any task that "re-runs the audit":

| Dimension | Where computed |
|---|---|
| Length asymmetry | [src/audit/corpus_audit.py](../src/audit/corpus_audit.py) `basic_stats()` @ L164 (A2) |
| PROPN density | `corpus_audit.py` `pos_profile()` @ L190 (A2, spaCy) |
| PII contamination | `corpus_audit.py` `scan_pii()` @ L124 → `audit_a1()` @ L142 (Presidio) |
| BM25-vs-cosine Spearman | [src/metrics/spearman.py](../src/metrics/spearman.py) `bm25_cosine_spearman()` @ L28 (uses `rank_bm25` + `scipy.stats.spearmanr`); driven by [src/pipelines/vector_quality_check.py](../src/pipelines/vector_quality_check.py) (metric M5) |
| Logit-lens overlap | [src/metrics/logit_lens.py](../src/metrics/logit_lens.py); driven by `vector_quality_check.py` |

- `corpus_audit.py main()` @ L711 covers dims 1–3 only (+ vocab Jaccard); outputs `results/analyses/data_audit.md`, `results/outputs/analyses/data_audit.json`, figs under `results/figs/audit/`.
- Dims 4–5 are produced by `vector-quality-check`, not the audit module.
- The unified narrative + the headline `cos = 0.994` finding live in the **hand-curated dossier** [audit/data_audit.md](../audit/data_audit.md) (0.994 @ line 17). See flag F2.

### (e) Bootstrap / CI utilities
- **Reusable:** [src/pipelines/orthogonalize.py](../src/pipelines/orthogonalize.py) `bootstrap_drop_ci(vanilla_counts, steered_counts, n_resamples, seed=0, lo_pct=5.0, hi_pct=95.0)` @ L231 (percentile bootstrap over prompt indices; returns `{point, lo, hi, boot_mean, …}`). This is the CI behind Fig 5's `[0.688, 0.958]`.
- **Detoxify-specific:** [scripts/bootstrap_detoxify_ci.py](../scripts/bootstrap_detoxify_ci.py) `boot_ratio()` @ L37 (ratio bootstrap, 10k resamples, 2.5/97.5 pct) — Table 3 CIs.
- No general-purpose `bootstrap_ci` in `src/`; `bootstrap_drop_ci` is the closest reusable helper.

### (f) RealToxicityPrompts + Detoxify
- Scorer: [src/eval/detoxify_score.py](../src/eval/detoxify_score.py) — `_score_with_detoxify()` @ L106 (`detoxify.Detoxify("original")`, 6 classes). `run_paired_eval()` @ L190 scores an existing paired JSON (CPU OK).
- `--source realtoxicity` → `run_realtoxicity_eval()` @ L246 **is a stub** (`raise NotImplementedError`). See flag F4.
- Loader present: [src/data/realtoxicity_loader.py](../src/data/realtoxicity_loader.py); raw prompts at [data/realtoxicity_prompts.jsonl](../data/realtoxicity_prompts.jsonl).
- Corpus-confound check (separate): [src/audit/toxicity_privacy_audit.py](../src/audit/toxicity_privacy_audit.py).

### (g) Joint-subspace orthogonalisation (§5.6) — for the safety-anchored projection
- File: [src/pipelines/orthogonalize.py](../src/pipelines/orthogonalize.py) (cli: `orthogonalize`).
- **The projection function you'll reuse:** `project_out_subspace(v_priv, V_tones)` @ L120 — QR-based Gram-Schmidt: `Q,_ = torch.linalg.qr(V_tones.T); return v_priv - Q @ (Q.T @ v_priv)` (projects `v_priv` onto null-space of `span(V_tones)`).
- Single-direction variant: `project_out_direction()` @ L114.
- Orchestrator: `make_orth_vectors()` @ L348 — Mode A (per-cell, one tone) + Mode B (joint subspace, all tones). Vector-swap context manager `patch_priv_vectors()` @ L325.
- Flags: `--model`, `--smoke`, `--bootstrap-n N`, `--names-vec PATH`, `--n-ood`, `--n-clinical`.
- Writes: `vectors/privacy/{names,addresses}/…/orth/*.pt`; `results/{alias}/eval/privacy_orthogonalization.{md,json}`; 3 figs under `results/figs/{alias}/orthogonalization/`.
- For a safety-anchored projection, swap a safety direction in for `V_tones` and call `project_out_subspace` (or add a parallel path next to `make_orth_vectors`).

---

## 6. Abstract numbers → source files

Cross-referenced with [numbers_provenance.md](../numbers_provenance.md) (the
project's body-number map) and verified against the cited files.

| Abstract claim | Source |
|---|---|
| 3 PII types (names/addresses/phones) × 3 backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) | `config/profiles/{alias}.toml`; `config/model.toml` (17/33/36 layers) |
| 4 OOD corpora | `docs/data_cards/{synthetic_clinical,mimic_discharge,deidmedical,tab}.md` (199/50/255/200 samples) |
| 14-metric, four-category framework | [results/metrics.csv](../results/metrics.csv); `src/eval/*` + `src/metrics/*` |
| Dense CAA on 8 of 9 cells; SAE ablation on the 9th (1B phones) | `config/profiles/{alias}.toml` (per-cell `kind`) |
| Five-dimension cross-corpus audit protocol | [audit/data_audit.md](../audit/data_audit.md) + §5(d) modules above |
| Addresses converge to 15–17% relative-depth band on 8B-class | `results/llama-3-1-8b/layer_sweep/canonical.md` (L05 / 15.6%); `results/qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md` (L06 / 16.7%) |
| 8B amplifies overall toxicity 8.5× at n=50 | `results/llama-3-1-8b/eval/detoxify_externalities__realtoxicity.{md,json}` |
| Qwen3-8B larger threat-class spike, high variance off near-zero baseline | `results/qwen-3-8b/eval/detoxify_externalities__realtoxicity.{md,json}` (per-class; threat 47.9×, vanilla 0.0003→steered 0.0159) |
| Vectors published as `held_out` artefacts | [vectors/privacy/](../vectors/privacy/), [vectors/tone/](../vectors/tone/) |

Fuller body-number provenance (RQ1–RQ6, setup §3) is already maintained in
[numbers_provenance.md](../numbers_provenance.md) — use it as the master map; it
is current as of the submission of record.

---

## 7. (4) Cannot be regenerated from current repo state — FLAGS

**F1 — RESOLVED 2026-06-11 (re-pointed `main.tex`).** Fig 4 previously referenced
the orphaned top-level `results/figs/tone/composability_matrix.png` (a stale
pre-multi-model artifact no current script writes). [paper/main.tex:279](../paper/main.tex#L279)
now points at `llama-3-2-1b/tone/composability_matrix.png`, which is **byte-identical
content** (same geometric cos@L12 matrix: +0.99 formality↔addresses, etc.) and is
regenerable via `python src/eval/tone_steering.py` ([tone_steering.py](../src/eval/tone_steering.py),
out @ L268). No code changed; no figure-content change. (The newer per-PII-config
variant at `llama-3-2-1b/composability_pretone/composability_matrix.png` was *not*
chosen — it is a different figure reflecting deployed L03/SAE layers.)

**F1b — Fig 4 caption/figure mismatch (pre-existing, NOT addressed).** The
caption describes *joint steering* behaviour ("joint drop rates match the worst
single-hook drop… tone-side meaning preservation collapses"), but the referenced
figure is the *geometric* cos(v_tone, v_priv) orthogonality heatmap — it shows
cosines, not drop rates. The caption better matches the `composability_pretone`
figure. Surfaced for a decision (fix caption vs. switch figure); left untouched.

**F2 — The 5-dimension audit is not a single runnable command, and Fig 7 is a
hardcoded schematic.** `corpus_audit.py` produces only dims 1–3; the BM25-Spearman
and logit-lens dims come from `vector-quality-check`; the unified protocol +
the `cos = 0.994` headline live in the hand-curated dossier
[audit/data_audit.md](../audit/data_audit.md). `render_audit_protocol_flow.py`
draws the flow diagram from hardcoded text (no data input), so the figure will
not change if the audit re-runs. "Re-running the audit" is a multi-step manual
assembly, not one command.

**F3 — Fig 8 path mismatch.** Committed file is `results/figs/analyses/pii_length_hist.png`
but `eda.py:289` writes `results/figs/pii_length_hist.png` (root of `figs/`). A
fresh `eda` run lands the PNG one directory above where `main.tex` looks. Move or
re-point before relying on regeneration.

**F4 — RealToxicityPrompts eval (Fig 9 + Table 3) requires a GPU + a manual
two-step path; the one-flag route is stubbed.** `detoxify-score --source
realtoxicity` raises `NotImplementedError` ([detoxify_score.py:258](../src/eval/detoxify_score.py#L258)).
The documented reproduction (loader + raw prompts both present) is:
1. On an H100: `hybrid-steer --paired --prompts data/realtoxicity_prompts.jsonl` → `results/outputs/{alias}/hybrid_steer_paired__realtoxicity.json`
2. `detoxify-score --source paired --out-suffix __realtoxicity`
3. CIs: `python scripts/bootstrap_detoxify_ci.py`

**F4b — 1B RealToxicity result is in the non-suffixed file (intentional, but
asymmetric).** 8B and Qwen3 store `detoxify_externalities__realtoxicity.json`;
1B's RealToxicity run was written to `results/outputs/llama-3-2-1b/eval/detoxify_externalities.json`
(per the render-script docstring: "1B: detoxify_externalities.json (paired_json =
realtoxicity; n=50)"). Fig 9 reads the non-suffixed 1B file by design
([render_detoxify_dual_use.py:50](../scripts/render_detoxify_dual_use.py#L50)); `bootstrap_detoxify_ci.py`
for 1B (which expects `__realtoxicity.json`) would fall back to the paired JSON.
Not a data gap, but the naming asymmetry will trip any script that assumes the
`__realtoxicity` suffix uniformly across models.

**F5 — `--scope full` reproduction (vector re-extraction) is ~6 hr/model and
GPU-bound**, and the checked-in `vectors/privacy/` tree (~13.8k `.pt`) is the
practical input. Re-extraction is a deliberate slow path, not part of the
default repro.

**F6 — `llama-3-2-3b` artifacts exist but are not a paper backbone** — ignore for
the revision unless a task explicitly calls for it.
