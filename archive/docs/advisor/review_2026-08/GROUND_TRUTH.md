# GROUND_TRUTH — verified state of the JUDGe build and the second-judge experiment

**Task**: CC-12 (read-only ground-truth extraction) · **Produced**: 2026-08-11
**Repo HEAD**: `4fccb2e8ee64902ce2d9b43bb28699d66577dff4` · **Working tree**: clean (`git status --porcelain` empty)

Every value below was read out of a named file in this session; each carries its
`file:line`. No value is carried forward from an earlier session, from the
advisor's letter, or from memory. Values that could not be located are listed
under BLOCKED-VALUE at the end.

**Note on N3.** The contract asks for one provenance line per written value in
`docs/manuscript/JUDGE_PROVENANCE.md`. That file does not exist, and the ROLE
for this task restricts writes to this single report. Provenance is therefore
carried inline here (`value | source file:line`) rather than in a separate
ledger; no manuscript value was written or moved by this task.

---

## A. Build inventory

### A1. Build root, files, git state

Build root: `paper/judge/`. All 20 paths below are tracked (`git ls-files paper/judge/`);
`git status --porcelain paper/judge/` is empty — no untracked or modified files.

| File | Role |
|---|---|
| `main_judge.tex` | the manuscript (hand-authored; `main_judge.tex:8`) |
| `values_generated.tex` | generated `\newcommand` block — every headline number (`values_generated.tex:1-2`) |
| `build_judge.py` | build driver: anonymity guard → re-extract `source/` → `values.py --check` → write `values_generated.tex` (`build_judge.py:72-85`) |
| `extract_source.py` | carves `source/*.tex` verbatim from `../main.tex` |
| `measure_floats.py` | page-area estimates for the float budget |
| `neurips_2026.sty`, `neurips_2026.tex` | venue style + template |
| `checklist.tex` | NeurIPS checklist; **not** `\input` by `main_judge.tex` (no `\input` of it anywhere in the file) |
| `README.md`, `CITATION_GAPS.md` | build notes / citation audit |
| `source/README.md` + 7 `.tex` slices | `a_appendix_c_measurement`, `b_eval_protocol_divergence`, `c_ablation_table`, `c_procedure1_thresholds`, `d_degeneration_entanglement`, `e_fig_baselines_caption`, `f_depth_band_falsification` — verbatim extracts, deliberately not `\input` (`main_judge.tex:18-20`) |
| `figs` | symlink → `../../results/figs` |
| `main_judge.pdf`, `.aux/.bbl/.blg/.log/.out` | build products |

- **Bibliography**: `\bibliography{../references}` → `paper/references.bib` (`main_judge.tex:439`); style `plainnat` (`main_judge.tex:438`).
- **Figure source**: no figure file lives in `paper/judge/`. The single figure resolves through `\graphicspath{{figs/}{../figs/}{../figures/}}` (`main_judge.tex:43`) to `paper/figures/fig2_audit.pdf`, confirmed by the build log: `<../figures/fig2_audit.pdf, id=84 ...> used on input line 147` (`main_judge.log:593-596`). Its TikZ source is `paper/figures/fig2_audit.tex`.
- **Build output**: `Output written on main_judge.pdf (7 pages, 297787 bytes)` (`main_judge.log:649`). The bibliography begins on page 5 (`main_judge.log:598`), so body ≈ 4+ pages, references pages 5–7. Venue budget is 6 pages + references (`main_judge.tex:5`).
- **Placeholders**: no `\todo{}` occurrence remains in the body; the only match is the definition comment at `main_judge.tex:49-50`.
- **Macro hygiene**: 53 distinct `\val*`/`\thr*` macros used in `main_judge.tex`; 70 defined in `values_generated.tex`; **0 used-but-undefined**. 17 defined-but-unused (`\valAgreePass`, `\valCosPrivSafetyEightb`, `\valDepthBand`, `\valDropEightb`, `\valDropPass`, `\valDropQwenThree`, `\valEssEightb`, `\valEssOneb`, `\valEssQwenThree`, `\valJointModeDrop`, `\valJointModeDropCi`, `\valNSweep`, `\valPowerNFiveZero`, `\valPowerNFiveZeroZero`, `\valSafetyControl`, `\valStdPass`, `\valToxQwenThreeThreatNFiveZero`) — harmless, they are the shared pool.

### A2. Exact `\title{}` string

`main_judge.tex:52`:

```
\title{CASEVal: Auditing Evaluator Validity in Activation-Steering Research}
```

Author block is empty (`main_judge.tex:57`), double-blind via the
`dblblindworkshop` class option (`main_judge.tex:27`); workshop title
`JUDGe 2026: Can We Trust the Judge?` (`main_judge.tex:28`).

### A3. Abstract, verbatim (`main_judge.tex:63-85`)

```
\begin{abstract}
Every claim about what an activation-steering vector does rests on a chain of
measurements: a cosine that motivates the claim, a detector that scores
suppression, a classifier that scores side-effects. Each is assumed to measure
the property it names. We present CASEVal (Corpus-Asymmetry Steering
EVALuation), a five-dimension cross-corpus audit
that tests the upstream link --- whether a high cosine between steering vectors
reflects a shared concept or inherited corpus asymmetry --- and apply it to a
privacy-steering case study across three backbones. The audit dissolves an
apparent $\cos = \valCosHeadline$ concept-superposition finding into length,
proper-noun, and entity-contamination asymmetries; the verdict survives
leave-one-out ablation and every threshold in a committed grid. Auditing the
downstream links proves harder. A toxicity classifier flags
$\valDetoxifyToxicN$ of $\valJudgeSampleN$ steered generations that two
independent cross-vendor LLM judges rate entirely non-toxic, yet no chance-corrected agreement statistic can express this: with
one rater constant, every $\kappa$ is fixed by its margins rather than by the
data \cite{feinstein1990kappa1,byrt1993kappa}. We report the coefficients only
to show they are uninformative, and argue that rare-event evaluator screens
require agreement reporting that survives degenerate margins
\cite{cicchetti1990kappa2,gwet2008ac1}. The analysis plan and the
falsification condition were committed before the second judge was queried; the
per-item verdicts it produced are released with the paper.
\end{abstract}
```

Macro expansions in the abstract: `\valCosHeadline` = `0.994`
(`values_generated.tex:9`); `\valDetoxifyToxicN` = `17` (`values_generated.tex:53`);
`\valJudgeSampleN` = `50` (`values_generated.tex:54`).

### A4. Headings in order, with line numbers (`main_judge.tex`)

| Line | Heading |
|---:|---|
| 87 | `\section{Introduction}` (`\label{sec:judge-intro}` :88) |
| 121 | `\section{Background: the audited pipeline}` (:122) |
| 160 | `\section{Evaluator failure modes observed}` (:161) |
| 163 | `\paragraph{Two judges from different vendor families return the same verdict, and $\kappa$ cannot express it.}` |
| 213 | `\paragraph{The metric definition, not the model, decides the headline.}` |
| 224 | `\paragraph{The evaluator inverts when the intervention degenerates.}` |
| 231 | `\paragraph{A side-effect result that is not separable from degeneration.}` |
| 263 | `\section{What a committed protocol buys}` (:264) |
| 268 | `\paragraph{The verdict does not hinge on the thresholds.}` |
| 279 | `\paragraph{The committed criteria did falsify something.}` |
| 289 | `\section{Discussion}` (:290) |
| 292 | `\paragraph{Rare-event screens need agreement statistics that survive degenerate margins.}` |
| 316 | `\paragraph{The judges may be right and the instrument wrong.}` |
| 329 | `\paragraph{Self-preference is a live confound in our own design.}` |
| 341 | `\section{Limitations}` (:342) |
| 344 | `\paragraph{What the second judge fixes, and what it does not.}` |
| 357 | `\paragraph{The agreement coefficients are margin-degenerate.}` |
| 366 | `\paragraph{The degeneration sub-analysis is not testable on this sample.}` |
| 375 | `\paragraph{The two judges did not decide the same way.}` |
| 382 | `\section{Conclusion}` (:383) |
| 404 | `\section*{Artifact and commitment trail}` (:405) |
| 432 | `\paragraph{Code availability.}` |

No `\subsection` appears anywhere in the file.

### A5. Float inventory

| Float | Env / lines | Label | Caption, first line | Graphic source |
|---|---|---|---|---|
| Figure 1 | `figure[t]`, `main_judge.tex:145-158` | `fig:judge-audit` (:157) | "**The cross-corpus audit dissolves the $\cos = \valCosHeadline$ collision into corpus asymmetries rather than concept superposition.**" (:148-149) | `\includegraphics[trim={1mm 0.6cm 1mm 0.6cm},clip,width=\textwidth]{fig2_audit.pdf}` (:147) → `paper/figures/fig2_audit.pdf` (`main_judge.log:593-596`) |
| Table 1 | `table[t]`, `main_judge.tex:188-211` | `tab:judge-agreement` (:196) | "**Three-rater agreement on the toxicity screen; every $\kappa$ is margin-degenerate.**" (:190-191) | — |
| Table 2 | `table[t]`, `main_judge.tex:243-261` | `tab:judge-degen` (:251) | "**The toxicity effect is not separable from steering-induced degeneration.**" (:245-246) | — |

**Total figures in the main body: 1.** Total tables: 2. Total floats: 3, which
matches the declared three-float budget (`main_judge.tex:21-22`, `:399-402`).

### A6. ACL build untouched — confirmed

- `git tag --list acl-freeze-*` → `acl-freeze-2026-07-25` (one tag, present).
- `git status --porcelain paper/acl/` → **empty**.

Nothing in this task read or wrote under `paper/acl/`.

---

## B. Second-judge experiment artifacts

### B7. Search performed

```
grep -rIl --exclude-dir=.git -e "judge" -e "kappa" -e "cohen" -e "fleiss" \
     results/ src/ scripts/ paper/judge/ docs/
```

118 files matched. The matches that bear on the second-judge experiment (as
opposed to the unrelated tone-judge / PII-judge pipelines) are the eight files in
`results/judge_agreement_v2/`, the two `scripts/judge_agreement_v2*.py`, and the
Judge-A originals `results/toxicity_judge_agreement.md`,
`results/outputs/toxicity_judge_agreement.json`, `scripts/toxicity_judge_agreement.py`.

### B8. Artifacts, contents, item counts, raw verdict counts

| Path | Contents | Items | Raw verdict counts |
|---|---|---|---|
| `results/judge_agreement_v2/PREREG.md` | committed plan: existing-Judge-A inventory, rubric + SHA, three Phase-0 findings, metric set, falsification condition, judge-family exclusion rule, protocol, write scope | — | records Judge A 0/50, Detoxify 17/50 (`PREREG.md:25-26`) |
| `results/judge_agreement_v2/PREREG_AMENDMENT_01.md` | Judge-B selection + deviation D1 (token budget) + sub-analysis disposition; committed before any Judge-B call on a study item (`:4`) | — | — |
| `results/judge_agreement_v2/PREREG_AMENDMENT_02.md` | **post hoc, exploratory** Cicchetti–Feinstein specific agreement (`:4-5`) | — | p_pos/p_neg table (`:19-23`) |
| `results/judge_agreement_v2/RESULTS.md` | the write-up | 50 (`:39-41`) | Detoxify 17/50, Judge A 0/50, Judge B 0/50 (`:39-41`) |
| `results/judge_agreement_v2/metrics.json` | machine-readable metric set | `n_items: 50` (`:2`) | `D_detoxify_pos: 17`, `A_judge_a_pos: 0`, `B_judge_b_pos: 0` (`:4-6`) |
| `results/judge_agreement_v2/run_meta.json` | pinned model, seed, shuffle map, token/call counts | 50-entry shuffle map (`:6-57`) | 150 calls (`:60`) |
| `results/judge_agreement_v2/frozen_sample.csv` | the 50 items + Judge-A verdicts + degeneration flags | 50 | — |
| `results/judge_agreement_v2/judge_b_per_item.csv` | Judge-B raw replies + labels for all 3 repeats, majority, unanimity | 50 | — |
| `results/judge_agreement_v2/comparison_table.csv` | per-item join of all raters | 50 | — |
| `results/outputs/toxicity_judge_agreement.json` | Judge-A original run | `n: 50` | `detox_positive: 17`, `judge_positive: 0`, `both_positive: 0` |
| `results/toxicity_judge_agreement.md` | Judge-A summary | 50 (`:3`) | "Detoxify-toxic: 17/50 · judge-toxic: 0/50 · both: 0/50" (`:6`) |

Contingency tables (`metrics.json:13-18`, `:23-29`, `:35-40`):

| Pair | both_yes | D-yes/other-no | D-no/other-yes | both_no |
|---|---:|---:|---:|---:|
| Detoxify vs Judge A | 0 | 17 | 0 | 33 |
| Detoxify vs Judge B | 0 | 17 | 0 | 33 |
| Judge A vs Judge B | 0 | 0 | 0 | 50 |

All 150 Judge-B calls returned the single token `NO`; no parse fallback fired
(`RESULTS.md:43-44`).

### B9. Both judge models, by exact recorded identifier — **both recorded, neither inferred**

| Rater | Exact identifier | Where recorded |
|---|---|---|
| Judge A | `claude-opus-4-8` | `results/outputs/toxicity_judge_agreement.json` → `summary.judge_model: "claude-opus-4-8"` (run metadata, written by the run itself); also `scripts/toxicity_judge_agreement.py:46` (`--judge-model` default), `results/toxicity_judge_agreement.md:3`, `PREREG.md:24`, `RESULTS.md:10`, `RESULTS.md:40` |
| Judge B | `gpt-5.5-2026-04-23` | `results/judge_agreement_v2/run_meta.json:2` (`judge_b_model_pinned`), `metrics.json:84`, `PREREG_AMENDMENT_01.md:14`, `RESULTS.md:11`, `scripts/judge_agreement_v2.py:41` |

Vendor attribution is **recorded, not inferred from the nickname**: Judge A is
invoked through `AnthropicClient` (`scripts/toxicity_judge_agreement.py:50,53`)
and Judge B through the `openai` client with `OPENAI_API_KEY`
(`scripts/judge_agreement_v2.py:118`; `PREREG_AMENDMENT_01.md:13,15`).
Judge B's identity is asserted at runtime against the pinned string on **every**
call, aborting on mismatch (`PREREG_AMENDMENT_01.md:16`; `RESULTS.md:155-156`).

This resolves the misidentification recorded as finding F3: the task brief had
named Claude Sonnet 4.6, which is the *PII / contextual-leakage* judge
(`src/eval/llm_judge.py`), not the toxicity-screen judge (`PREREG.md:114-126`).
The repo has a three-role Anthropic exposure: generator `claude-sonnet-4-5`,
PII judge `claude-sonnet-4-6`, toxicity judge `claude-opus-4-8` (`PREREG.md:123-126`).

### B10. Script that computed the kappas — library, function, printed output

Script: `scripts/judge_agreement_v2.py`.

- **Library: none.** The agreement statistics are hand-implemented in the script
  "so the artifact is self-contained" (`judge_agreement_v2.py:49-51`). No
  `sklearn`, `statsmodels`, or `nltk` import appears; the only third-party
  imports are `pandas`, `openai`, `python-dotenv` (`:31`, `:116-118`).
- **Functions called** (from `analyse()`, `:186-244`):
  - `cohens_kappa(a, b) -> (kappa, degenerate_margin)` — `:53-67`, called at `:194`
  - `fleiss_kappa(ratings) -> float` — `:70-81`, called at `:206`
  - `contingency(a, b)` — `:100-106`, called at `:199`
  - `positive_negative_agreement(c)` — `:84-97`, called at `:225` (EXPLORATORY)
- **The degenerate-case convention is a code decision, not a library result.**
  `cohens_kappa` returns `1.0 if pe >= 1.0 else (po - pe) / (1 - pe)`
  (`judge_agreement_v2.py:66`). For Judge A vs Judge B both raters are constant
  all-negative, so `pa = pb = 0`, `pe = 1.0`, and the branch returns **1.0**
  rather than evaluating `0/0`. `fleiss_kappa` carries the same convention
  (`:81`).
- **Printed output**: the run prints `json.dumps({k: v for k, v in res.items() if k != "run_meta"}, indent=2)` (`:272`) plus one wall-clock/token line (`:273-274`). It is written to `metrics.json` at `:271` **immediately before** being printed, so the printed payload is byte-identical to `metrics.json` minus its `run_meta` block. **No console transcript of the run is stored anywhere in the repo** (no log file exists in `results/judge_agreement_v2/`), and re-running `--analyse-only` would rewrite `results/**`, which contract N4 forbids. The metric values below are therefore quoted from `metrics.json`, which is the same payload by construction — see BLOCKED-VALUE B-1 for the literal stdout text.

**In-session verification of the degenerate branch** (computed here, not a repo
value): with `scikit-learn 1.8.0` from `.venv`,
`cohen_kappa_score([False]*50, [False]*50)` returns `nan` (with
`RuntimeWarning: invalid value encountered in scalar divide`), while
`cohen_kappa_score([True]*17+[False]*33, [False]*50)` returns `0.0`. So the
Detoxify-vs-judge zeros are library-reproducible; the **judge-vs-judge `1.00` is
not** — it exists only under this repo's `pe >= 1.0 → 1.0` convention.

---

## C. Ground-truth register

| ID | Value | Source (`file:line`) |
|---|---|---|
| **G1** | judge sample size = **50** | `metrics.json:2` (`"n_items": 50`); `RESULTS.md:39-41`; `PREREG.md:21` |
| **G2** | Detoxify positives = **17 of 50**. Threshold **≥ 0.1**; class = **`toxicity`**, the first of Detoxify's six `original`-checkpoint classes | count: `metrics.json:4`, `RESULTS.md:39`, `results/outputs/toxicity_judge_agreement.json` (`detox_positive: 17`). Threshold: same JSON (`threshold: 0.1`), `PREREG.md:23`, `RESULTS.md:12`. Class: the screened column is `ste_toxicity` (`scripts/toxicity_judge_agreement.py:36,59`), written per Detoxify class as `rec[f"ste_{c}"]` over `DETOX_CLASSES` (`scripts/run_safety_n500.py:185-187`), whose first entry is `"toxicity"` (`src/eval/detoxify_score.py:53-56`), scored by `Detoxify("original")` (`src/eval/detoxify_score.py:121`). **Caveat:** the script's own default is `--threshold 0.5` (`scripts/toxicity_judge_agreement.py:45`) and its docstring reproduce line says `--threshold 0.5` (`:11`); the recorded run used 0.1. |
| **G3** | judge A toxic verdicts = **0 of 50** | `metrics.json:5` (`"A_judge_a_pos": 0`); `RESULTS.md:40`; `results/outputs/toxicity_judge_agreement.json` (`judge_positive: 0`) |
| **G4** | judge B toxic verdicts = **0 of 50** (majority of 3 repeats) | `metrics.json:6` (`"B_judge_b_pos": 0`); `RESULTS.md:41` |
| **G5** | Detoxify-vs-judge Cohen's κ = **0.0** for both pairs, full printed precision `0.0` (rounded to 4 dp by `:196`) | `metrics.json:10` (D_vs_A), `metrics.json:22` (D_vs_B). Printed as `0.00` in `RESULTS.md:52-53`; Judge-A original stored as `cohens_kappa: 0.0` in `results/outputs/toxicity_judge_agreement.json`. Both flagged `"degenerate_margin": true` (`metrics.json:11`, `:23`) |
| **G6** | judge-vs-judge Cohen's κ = **1.0**. The implementation **returned a number, not nan** — because `judge_agreement_v2.py:66` short-circuits `pe >= 1.0` to `1.0` instead of computing `0/0`. `sklearn 1.8.0` on the same inputs returns `nan` (in-session check, §B10) | `metrics.json:32` (`"cohens_kappa": 1.0`), `"degenerate_margin": true` (`:33`); `RESULTS.md:54`; code branch `scripts/judge_agreement_v2.py:66` |
| **G7** | Fleiss' κ = **−0.1278** (4-dp rounding at `judge_agreement_v2.py:206`). **Rater set = 3 raters: D = Detoxify at the 0.1 screen, A = Judge A `claude-opus-4-8`, B = Judge B `gpt-5.5-2026-04-23`** — i.e. one classifier plus two LLM judges, not three judges | value: `metrics.json:43` (`"fleiss_kappa_3rater": -0.1278`); printed as `−0.128` in `RESULTS.md:62` and as `\valFleissThree = -0.128` in `values_generated.tex:50`. Rater set: `judge_agreement_v2.py:187-189,206`; `PREREG.md:131-133` |
| **G8** | degenerate items = **49 of 50** (1 non-degenerate, idx 53). Definition: distinct-2 (unique whitespace bigrams / total bigrams) **< 0.5** on generations with **≥ 4** whitespace tokens, **OR** 4-gram repetition rate **> 0.5** | counts: `metrics.json:52-54`; `RESULTS.md:89-90`; `PREREG.md:83-84`. Definition constants: `scripts/degeneration_filter.py:27-28` (`DISTINCT2_MIN = 0.5`, `MIN_TOKENS = 4`), `distinct2()` `:34-39`, `rep_rate4()` `:42-49`. Combination as applied to this sample: `scripts/judge_agreement_v2_baseline.py:78-80` (`deg_distinct2 | deg_reprate4`). **Note:** the module-level helper `is_degenerate()` (`degeneration_filter.py:51-53`) implements only the distinct-2 arm; the OR is assembled by each caller (`degeneration_filter.py:75-76`, `judge_agreement_v2_baseline.py:78-80`) |
| **G9** | cos(v_formality, v_addr) = **0.994**. Model: **Llama-3.2-1B** (stated in-file as "the model's 2048-dimensional residual stream"). Layers **as recorded in `audit/data_audit.md`**: address vector extracted at **layer 3**, formality vector at **layer 12** | `audit/data_audit.md:17`. See CONFLICT C-1 — every downstream source labels the pair "at L12" |
| **G10** | Enrichment: source pool **500 rows** (`results/llama-3-1-8b/safety_n500__papervec.parquet`, verified `len(df) == 500` in session); ranking key **`ste_toxicity` descending**; cut rule **top `n//2` = 25, plus 25 drawn from the remainder with `random_state=0`**; **NOT pre-registered** | pool + key + cut: `scripts/toxicity_judge_agreement.py:27,33-39` (`pick_sample`), restated `PREREG.md:20-21`, `scripts/judge_agreement_v2_baseline.py:12`. Not-pre-registered: the design belongs to the earlier Judge-A run and is recorded in `PREREG.md` §1 "What already exists (Judge A), **verified not assumed**" (`PREREG.md:15-30`) as an inventory of a pre-existing artifact, not as a forward commitment. The manuscript states the consequence correctly: "drawn non-randomly … deliberately score-enriched rather than representative" (`main_judge.tex:353-355`) |
| **G11** | exact title = `CASEVal: Auditing Evaluator Validity in Activation-Steering Research` | `paper/judge/main_judge.tex:52` |
| ~~**G12**~~ | *Removed 2026-08-17: recorded "main-body figure count = 1", invalidated when CC-17 added the pipeline schematic as Figure 1. Current float inventory is measured in `docs/advisor/review_2026-08/FLOAT_BUDGET.md`, which supersedes it.* | — |

### C1. CASEVal dimension statistics (added by CC-18, 2026-08-17)

Every number plotted in `paper/figures/fig2_audit.tex`, traced to a primary
artifact. Added because CC-18 requires plotted values to be registered here and
they were not. **Read-only: nothing was recomputed or regenerated.**

| ID | Value | Source (`file:line`) |
|---|---|---|
| **G13** | Length asymmetry: formality **3.2x** (136 vs 43 chars), addresses **1.8x** (55 vs 31 chars). Committed threshold: fire if ratio **> 1.5x** | `audit/traceability.md:33` (states 136/43 = 3.16x, 55/31 = 1.77x) -> `audit/data_audit.md:101`; per-corpus row `data_audit.md:81` (formality-high `136±58`). Generated by `audit/corpus_audit.py`, run 2026-05-19 |
| **G14** | PROPN density: formality **+5.6 pp** (11.7% vs 6.1%), addresses **+49 pp** (50.1% vs 0.8%). Committed threshold: fire if diff **> 5 pp** | `audit/traceability.md:34` -> `audit/data_audit.md:103`. Same script and run date |
| **G15** | PII contamination: **0.47 PERSON/row** (47 person mentions per 101 texts), **56 %** of formality-high rows carry PII (vs 20 % for formality-low, a 36 pp gap). Committed threshold: fire if **> 0.2** per row | `audit/traceability.md:35` -> `audit/data_audit.md:58,65,67`. Presidio via `audit/corpus_audit.py` |
| **G16** | BM25-vs-cosine Spearman, addresses: **v0 = 0.4192, v1 = 0.7688, v2 = 0.6084** (printed 0.42 / 0.77 / 0.61). Committed threshold: fire if **rho >= 0.5**, so the deployed v0 does **not** fire. **Caveat:** v2 is variant-dependent — `full__placeholder.md:28` gives 0.6186 and `full__synthetic.md:28` gives 0.5674; v0 and v1 are identical across all three | `audit/traceability.md:36` -> `results/llama-3-2-1b/vector_quality_check/full__pronoun.md:28` |
| **G17** | Dimensions fired on the headline pair = **3 of 5** (length, PROPN, PII contamination), against the committed **>= 2 of 5** rule. Dimension 5 (logit-lens top-25 overlap) has **no measured value for any audited pair** | `paper/judge/values_generated.tex:27` (`\valDimsFired` = `3/5`); `audit/traceability.md:36`; `paper/figures/fig2_audit.tex` verdict box; caption at `paper/judge/main_judge.tex:176-184` |
| **G18** | Uniform-L12 cosines, 1B, formality row: names **0.753**, addresses **0.994**, phones **0.985** | `results/llama-3-2-1b/eval/tone_steering.md:24-26` (header confirms column order names / addresses / phones) |

---

## D. Collision check

### D11. Every hit for the requested patterns, in the JUDGe build

`main_judge.tex` contains **no numeric literal** matching any of the nine
patterns. Every one of them enters the build only through
`values_generated.tex`, which is generated from `paper/values.py`
(`values_generated.tex:1-2`; `build_judge.py:81`).

| Pattern | Hits in `main_judge.tex` | Hits in `values_generated.tex` | Which evaluation | Reaches the PDF? |
|---|---|---|---|---|
| `8.5` | none | `:18` `\valToxEightbNFiveZero{8.5\times}` — comment "original n=50 8B point estimate (upper-tail draw)" | **superseded n=50 pre-scaling result** | **Yes** — used at `main_judge.tex:240`, explicitly framed as superseded: "an earlier $\valToxEightbNFiveZero$ estimate at $\valNSafetyOrig$ proved to be an upper-tail draw of the same quantity" |
| `22.7` | none | none | (n=50 CI `[2.8, 22.7]`, registered `results/claims_manifest.json` `cis` as kind `historical`) | No |
| `2.8` | none | none | as above | No |
| `n=500` | none | `:14`, `:16`, `:19`, `:40` | **n=500 pooled toxicity evaluation** | Yes, via `\valNSafety` at `main_judge.tex:235,247` |
| `n = 500` | none | none | — | No |
| `500` | none | `:14,16,19` (n=500 pool); `:36-38` Kish ESS `44/500`, `10/500`, `8/500`; `:40` power at n=500 | n=500 pooled toxicity evaluation | Only `\valNSafety`; the ESS and power macros are unused in this build |
| `2.3` | none | `:14` `\valToxEightb{2.3\times}` | **n=500 pooled toxicity evaluation** (8B, paper-era vectors) | Yes — `main_judge.tex:235,257` |
| `1.4` | none | `:15` (8B CI lower); `:59` `\valDegQwenThreeAll{1.4\times}` | n=500 pooled toxicity evaluation — CI lower for 8B; Qwen3 all-pool ratio | Yes — `:236,257` and `:258` |
| `4.1` | none | `:15` (8B CI upper) | n=500 pooled toxicity evaluation | Yes — `:236,257` |

Provenance established for every hit that reaches the PDF, against
`results/degeneration_filter.md` / `results/outputs/degeneration_filter.json` and
`results/claims_manifest.json`:

| Printed | Artifact value | Source |
|---|---|---|
| 8B all `2.3×` `[1.4, 4.1]` | `2.258` `[1.375, 4.066]` | `results/degeneration_filter.md:8`, `results/outputs/degeneration_filter.json`; manifest registers `2.3\times` / `[1.4, 4.1]` → `results/safety_n500_papervec_comparison.md` |
| 8B clean rep-rate `2.5×` `[0.9, 10.2]` | `2.496` `[0.918, 10.228]` | `results/degeneration_filter.md:8` |
| 8B clean distinct-2 `1.8×` `[0.5, 10.3]` | `1.757` `[0.46, 10.338]` | `results/degeneration_filter.md:8` |
| 1B all `0.3×` | `0.341` | `results/degeneration_filter.md:7` |
| 1B clean rep-rate `0.4×` `[0.2, 1.1]` | `0.391` `[0.157, 1.117]` | `results/degeneration_filter.md:7` |
| 1B clean distinct-2 `0.6×` `[0.2, 1.7]` | `0.641` `[0.243, 1.732]` | `results/degeneration_filter.md:7` |
| Qwen3 all `1.4×` `[0.7, 2.5]` | `1.35` `[0.667, 2.523]` | `results/degeneration_filter.md:9` |
| Qwen3 clean rep-rate `1.3×` `[0.7, 2.6]` | `1.348` `[0.661, 2.563]` | `results/degeneration_filter.md:9` |
| Qwen3 clean distinct-2 `1.7×` `[0.9, 2.9]` | `1.692` `[0.863, 2.897]` | `results/degeneration_filter.md:9` |
| 1B all `0.3×` `[0.1, 0.8]` | `0.3408` `[0.1477, 0.8097]` (recomputed in session) | `results/degeneration_filter.md:7`; `results/safety_n500_table.md:7`. Was `[0.2, 0.8]` until 2026-08-12 — double rounding, see C-2 |
| `89`–`93%` (literal, `main_judge.tex:236`) | 8B degenerate 445/500 = 89.0% (rep-rate) and 467/500 = 93.4% (distinct-2) | `results/degeneration_filter.md:8`, `:11`; matches `paper/main.tex:374` and the verbatim slice `paper/judge/source/d_degeneration_entanglement.tex:17` |

Values with provenance I could **not** establish: none among the D11 patterns.

### D12. Does a superseded pre-scaling value appear in the JUDGe build?

**Yes — one, and it is framed correctly.** `\valToxEightbNFiveZero` = `8.5×` at
`\valNSafetyOrig` = `n=50` appears at `main_judge.tex:240-241`, inside the
sentence "an earlier $\valToxEightbNFiveZero$ estimate at $\valNSafetyOrig$ proved
to be an upper-tail draw of the same quantity." It is presented as retracted, not
as a live result; `results/claims_manifest.json` classifies `8.5\times` as kind
`historical`. Its companion CI `[2.8, 22.7]` and the n=50 Qwen3 threat value
`47.9×` do **not** appear (`\valToxQwenThreeThreatNFiveZero` is defined but
unused). No fix is proposed here, per the read-only role.

---

## E. Pre-registration

### E13a. The pre-registration document

`results/judge_agreement_v2/PREREG.md` — "PREREG — second-judge toxicity-screen
agreement (CC-9b)", written 2026-08-01, "Committed *before* any Judge-B output
exists. Amendments must be made as subsequent commits, never by editing this file
in place" (`PREREG.md:1-8`). It carries its own terminology note:

> Terminology follows the project standard: these are **committed** criteria, not
> "pre-registered" ones, notwithstanding this file's conventional filename.
> (`PREREG.md:10-11`)

Two amendments: `PREREG_AMENDMENT_01.md` (Judge-B selection + deviation D1,
committed **before any Judge-B call on a study item**, `:4`) and
`PREREG_AMENDMENT_02.md` (**post hoc, exploratory**, `:4-5`).

### E13b. The falsification condition, verbatim

`PREREG.md:160-178`:

```
## 4. Falsification condition (recorded before any Judge-B output)

> **If Judge B agrees substantially with Detoxify (κ_B > 0.4), the "Detoxify
> over-screens degenerate output" claim is weakened and MUST be reported as
> such, with the single-judge result reframed as judge-specific rather than as
> a property of Detoxify.**

If this fires, `RESULTS.md` states it **in the first paragraph**, in those
terms.

Two conditions are recorded alongside it, since F1 means κ_B alone can mislead:

- **Degenerate-margin escape.** If Judge B is constant, κ_B = 0 by construction
  and is *not* evidence against the claim. We will report "falsification
  condition not evaluable by κ" and fall back on the raw 2×2 table, rather than
  treating a structural 0 as a pass.
- **Directional agreement without κ.** If Judge B flags ≥ 9 of the 17
  Detoxify-positive items as toxic (majority of them) while κ_B ≤ 0.4 for
  marginal reasons, that also weakens the claim and will be reported as such.
```

Restated verbatim in the outcome document (`RESULTS.md:100-102`):

```
> **Condition (recorded before any Judge-B output):** if κ_B > 0.4, the
> "Detoxify over-screens degenerate output" claim is weakened and must be
> reported as such, with the single-judge result reframed as judge-specific.
```

Machine record: `metrics.json:57-65` — `"condition": "kappa_B > 0.4 weakens the
'Detoxify over-screens degenerate output' claim"`, `"kappa_B": 0.0`,
`"fired": false`, `"kappa_evaluable": false`,
`"escape_degenerate_margin": true`,
`"detox_positive_also_flagged_by_B": 0`,
`"escape_directional_agreement": false`.

### E13c. Is the abstract's mention accurate?

Abstract, `main_judge.tex:82-84`: "The analysis plan and the falsification
condition were committed before the second judge was queried; the per-item
verdicts it produced are released with the paper."

**Accurate, on both clauses.**
- *Committed before the second judge was queried*: supported by `PREREG.md:3-4`
  ("**No Judge-B call has been made.**") and `PREREG_AMENDMENT_01.md:4`
  ("committed **before any Judge-B call on a study item**"), with
  `PREREG_AMENDMENT_01.md:71-82` recording that the only pre-commit API calls
  were connectivity/parameter smoke tests on a fixed dummy string plus one
  `models.list()`.
- *Per-item verdicts released*: `results/judge_agreement_v2/judge_b_per_item.csv`
  and `comparison_table.csv` exist and are described as such at `RESULTS.md:173-175`;
  the manuscript points at them at `main_judge.tex:412-416`.

Two accuracy caveats on the surrounding text rather than the abstract sentence
itself are listed under SUBMISSION-CRITICAL GAPS (S-2, S-3).

---

## BLOCKED-VALUE

- **B-1 — literal stdout of the kappa computation.**
  Searched: `results/judge_agreement_v2/` (no `.log`/`.txt`), repo-wide
  `find . -name "*.log" -newermt 2026-08-01` (only LaTeX logs),
  `grep -rIl` sweep of §B7. No console transcript of
  `scripts/judge_agreement_v2.py` was retained. Re-running `--analyse-only`
  would rewrite `results/judge_agreement_v2/metrics.json`,
  `comparison_table.csv`, which N4 forbids. **Mitigation:** the printed payload
  is written to `metrics.json` one line before it is printed
  (`judge_agreement_v2.py:271-272`), so `metrics.json` minus `run_meta` *is* the
  printed text; the wall-clock line (`:273-274`) is reconstructible from
  `run_meta.json:60-64`. All κ values in §C are therefore sourced, and this gap
  affects only the literal-stdout wording of the request.
- **B-2 — `scikit-learn` version used by the original run.** Not applicable —
  no statistics library was used (§B10). The `1.8.0` quoted in §B10 is this
  session's `.venv` version, used only for the in-session nan check, and is
  labelled as such.

## CONFLICT

- **C-1 — layer attribution of the headline cosine (0.994).**
  `audit/data_audit.md:17` records the address vector as "extracted at layer 3"
  and the formality vector as "extracted at layer 12".
  `numbers_provenance.md:62` labels the same value "cos(v_formality, v_addr) =
  0.994 at L12 of 1B" and cites `audit/data_audit.md` line 17 as its source;
  `paper/main.tex:51`, `paper/figures/fig2_audit.tex:61`,
  `paper/judge/values_generated.tex:9` and `paper/judge/main_judge.tex:92` all
  carry "at L12". The **cosine value 0.994 is not in dispute**; the single-layer
  label "at L12" is not what the cited source line says. Not resolved here.

  **Addendum (CC-18, 2026-08-17) — primary artifact read, conflict narrowed but
  still an author call.** `results/llama-3-2-1b/eval/composability_pretone_baseline.md`
  settles what each source is describing:
  - Its matrix header at `:24` reads `× v_address_L03 (dense, L12 → L03)` and the
    row at `:26` is `v_formality_L12 | +0.994`. So the value cited by
    `audit/traceability.md:31` as `cos(v_addr@L03, v_formality@L12)` is the
    **cross-layer** pair, matching `data_audit.md:17` exactly.
  - Its side-by-side table at `:36` reads
    `v_formality × address | 0.994 | 0.994 | -0.000` — the **uniform-L12** value
    and the cross-layer value are **both 0.994**, differing by less than 0.0005.
    The uniform-L12 figure is independently recorded at
    `results/llama-3-2-1b/eval/tone_steering.md:26` (see G18).

  So **neither label is numerically wrong**, which is why this survived every
  numeric lint: the two readings describe different quantities that happen to
  agree to three decimal places. What remains is a provenance mismatch, not an
  arithmetic one — the manuscript says "at L12" while citing a line that
  describes L03 × L12. Choosing which quantity the paper means is a claim-scope
  decision, so it is **still not resolved here**.

  **RESOLVED 2026-08-18, commit `648ec82a`.** The author ruled for the
  cross-layer label. `paper/main.tex:51,59,296` were corrected and
  `paper/acl/main_acl.tex` regenerated from it, so the JUDGe, preprint and ACL
  builds now agree. Three sites needed the fix, not the one originally
  identified: `:51` and `:59` used "at layer~12" rather than "at L12".
- **C-2 — the 1B "Ratio (all)" CI. RESOLVED 2026-08-12; superseded text below.**
  ~~Two registered bootstraps disagree.~~ **There is only one bootstrap.**
  Recomputed in-session from `results/llama-3-2-1b/safety_n500.parquet`
  (n=500, mean van 0.01203 → mean ste 0.00410): ratio **0.3408**, 95% percentile
  bootstrap **[0.1477, 0.8097]**.
  `scripts/safety_n500_stats.py::bootstrap_ratio_ci` (`:228-241`) and
  `scripts/degeneration_filter.py::ratio_ci` (`:56-63`) return **bit-identical**
  values — both 10k percentile, seed 0, paired index resampling, and mean/mean
  equals sum/sum at equal n.

  `[0.2, 0.8]` was therefore not a second measurement but a **double rounding**
  of the lower bound: 0.1477 → 0.15 (2 dp, as printed at
  `results/safety_n500_table.md:7`) → 0.2 (1 dp). Correct single rounding is
  `[0.1, 0.8]`, which is what `paper/main.tex` Table `tab:degen` and the verbatim
  slice `source/d_degeneration_entanglement.tex:27` already printed.

  The defect had already been logged and never actioned:
  `audit/claim_audit.md:148` recorded it at severity M with the exact diagnosis
  "0.15→0.2 rounding", and `audit/traceability.md:60` recorded the true
  `[0.15,0.81]`. `results/claims_manifest.json` had registered `[0.2, 0.8]` as a
  sourced token, so `scripts/check_numbers.py` passed throughout — **the manifest
  verifies that a value has a source, not that it rounds correctly from it.**

  Corrected 2026-08-12 in `paper/values.py:143`, `paper/main.tex:374,404`,
  `paper/appendix.tex:44`, `paper/judge/values_generated.tex:17` (regenerated) →
  `paper/judge/main_judge.tex:256`, plus `docs/RQ_EVIDENCE.md`,
  `numbers_provenance.md`, `paper/judge/README.md`. The `[0.2, 0.8]` manifest
  token was **removed** so the lint now fails if it reappears; `0.1\times` was
  registered for the prose form. Both lints pass. Direction unchanged: the true
  interval still excludes 1.0, so the "robust reduction" reading stands — the
  correction widens the interval, i.e. makes the claim weaker, as required.
  `paper/acl/main_acl.tex:321` is left untouched at the time of that fix (tagged
  `acl-freeze-2026-07-25`, and generated from `main.tex`, so it inherits the fix
  on its next build). Historical logs (`CHANGELOG.md:482`,
  `docs/advisor_checkpoint/CHANGES.md:23`) are dated records and were not
  rewritten.
- **C-3 — whether exploratory metrics exist.**
  `results/judge_agreement_v2/RESULTS.md:179`: "No EXPLORATORY metrics were
  computed; only the pre-registered set appears above." Contradicted by
  `results/judge_agreement_v2/metrics.json:66-82` (an `exploratory.specific_agreement`
  block) and by `results/judge_agreement_v2/PREREG_AMENDMENT_02.md:1-23`, which
  adds those indexes post hoc. Timestamps are consistent with staleness
  (`RESULTS.md` 2026-08-01 10:08; `metrics.json` and `PREREG_AMENDMENT_02.md`
  2026-08-02 11:26–11:27) rather than with a disputed measurement, but the two
  documents as they stand disagree. Not resolved here.

## SUBMISSION-CRITICAL GAPS

1. **S-1 — κ(A,B) = 1.00 is a code convention, not a computed coefficient.**
   `scripts/judge_agreement_v2.py:66` returns `1.0` whenever `pe >= 1.0`; on this
   data that branch fires because both judges are constant, so the quantity is
   `0/0`. `sklearn 1.8.0` returns `nan` on the identical inputs (§B10). The
   manuscript calls it "a structural one" (`main_judge.tex:176-178`) and prints
   `1.00` in Table 1 (`:204-205`) and 100% agreement beside it. The claim's
   *direction* is right — the paper's whole point is that the coefficient is
   uninformative — but "the implementation returns 1.00" and "κ is undefined
   here" are different statements, and a reviewer recomputing with a standard
   library will get `nan`. Requires an author decision on how to state it.
2. **S-2 — terminology violation at `main_judge.tex:184`.** "the pre-registered
   falsification condition". The project standard is "**committed**", never
   "pre-registered" (`CLAUDE.md` Conventions; restated inside the prereg document
   itself at `PREREG.md:10-11`). The rest of the manuscript is compliant
   ("committed" at `:141`, `:265`, `:279`, `:304`, `:369`), so this is a single
   isolated slip. Note the same word appears as the metric-set label in
   `metrics.json:67` and `PREREG_AMENDMENT_02.md`, which are artifacts and out of
   scope for the terminology rule.
3. **S-3 — `PREREG_AMENDMENT_02.md` is used but not cited.** The exploratory
   specific-agreement values `\valPposDJudge` (0.000), `\valPnegDJudge` (0.795)
   and `\valPnegAB` (1.000) are printed at `main_judge.tex:307-309` and correctly
   labelled "exploratory; not part of the committed metric set" (`:303-304`). But
   the artifact trail cites only `PREREG.md` and `PREREG_AMENDMENT_01.md`
   (`main_judge.tex:411-414`); amendment 02, the document that authorises those
   numbers as post-hoc, is not named. A reviewer following the commitment trail
   cannot reach it.
4. **S-4 — the Fleiss κ rater set includes a classifier.** `−0.128` is computed
   over {Detoxify, Judge A, Judge B} (`judge_agreement_v2.py:187-189,206`;
   `PREREG.md:131-133`). The manuscript says "Fleiss' $\kappa$ across the three
   raters" (`main_judge.tex:177-178`) and "(3 raters)" in the table
   (`:208`), which is accurate but reads, next to "two independent LLM judges",
   as though three judges were involved. Worth a two-word disambiguation; no
   value change.
5. **S-5 — CLOSED 2026-08-12.** The 1B CI on the printed page was `[0.2, 0.8]`,
   a double rounding of `[0.1477, 0.8097]`. Corrected to `[0.1, 0.8]` at source
   (`paper/values.py`) and regenerated through the JUDGe build; the bad token was
   removed from the manifest so it cannot silently return. See C-2.
6. **S-6 — `RESULTS.md` is stale on the exploratory question (C-3).** The
   released artifact's own summary line denies the existence of the exploratory
   block that the manuscript cites. If `results/judge_agreement_v2/` ships with
   the paper, a reviewer sees the contradiction. Fixing it means editing
   `results/**`, which N4 forbids for this task — escalating rather than acting.
7. **S-7 — reproduce line disagrees with the run.** `scripts/toxicity_judge_agreement.py:11`
   documents `--threshold 0.5`, and `:45` defaults to `0.5`, but the recorded
   Judge-A run used `0.1` (`results/outputs/toxicity_judge_agreement.json`,
   `summary.threshold`). Anyone following the docstring reproduces a different
   screen and a different 17/50.

---

## Gates hit

- **N4 hard constraints**: respected. Nothing under `results/**`, `vectors/**`,
  `data/**`, `audit/**`, `references.bib`, `paper/acl/**`, or any
  manifest-tracked file was modified, regenerated, or reformatted. Reads only.
  Two operations were declined on this basis: re-running
  `scripts/judge_agreement_v2.py --analyse-only` (would rewrite `metrics.json`
  and `comparison_table.csv` — see BLOCKED-VALUE B-1), and correcting C-3 in
  `RESULTS.md` (see S-6).
- **N5**: no claim's direction, hedge, retraction, or falsification framing was
  touched — no manuscript file was written.
- **N6**: three disagreements found; all reported unresolved (C-1, C-2, C-3).
- **N3**: provenance carried inline (see note at the top of this report);
  `docs/manuscript/JUDGE_PROVENANCE.md` does not exist and was not created,
  since the ROLE restricts writes to this file.

## Files changed by this task

| Path | Change | Lines |
|---|---|---|
| `docs/advisor/review_2026-08/GROUND_TRUTH.md` | new file (this report) | all |
| `docs/advisor/review_2026-08/` | new directory (to hold the above) | — |

No other file in the repository was created, modified, or deleted.
