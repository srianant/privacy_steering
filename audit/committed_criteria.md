# Criteria Commit — Phase 1.1 (Phones) + Phase 2.1 (Multi-LLM) + Phase 2.4 (Vendor Closure)

**Drafted:** 2026-04-28.
**Committed before any compute runs:** verifiable via `git log` against `results/phones_layer_resweep.md`, `results/layer_sweep_structural__{model}.md`, and the v3 ensemble corpus + audit reruns. If any of those result-file timestamps predate this file's commit, the criteria commit is invalidated for that scope.

> **Reframing addendum (2026-05-07).** The depth-band predictions below were a narrow theoretical sharpening of the broader RQ2 question *"which layers encode PII?"*. The cell-tally outcome — 0/46 `in_band_clean` on the 1B matrix, names + phones bands missing on 8B/Qwen3 — is preserved verbatim as part of the historical record (no edits below). **For manuscript-bound RQ2 framing, however, the primary metric is the empirical, multi-resample-validated sweep cleanness gate (drop ≥ 0.5, ≥ 2 of 3 resamples agree within ±1 layer, std ≤ 0.10), which passes on 27/46 of 1B cells and 7–8 of 9 (model × PII) cells across 3 models.** The depth-band sub-finding lives under §RQ6 / §Limitations as evidence that committed criteria can falsify cleanly, **not** as the RQ2 headline. See `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) RQ2 §Landing for the canonical RQ2 narrative. *(In the historical text below, "seeds" means the same thing as "resamples" above.)*

---

## What criteria commit is and why this file exists

This file records the hypotheses, predicted results, cleanness criteria, and pre-committed failure-mode outcomes for three experimental scopes in [`main_track_plan.md`](main_track_plan.md) — **before** the experiments run. The output of the experiments will be interpreted *only* against the criteria below; post-hoc layer-cherry-picking, threshold-tweaking, or band-redefinition are explicitly forbidden.

The standard reviewer test: `git log --follow committed_criteria.md` should show its first commit *before* the corresponding result files. Without that ordering, this file is an after-the-fact rationalisation, not a criteria commit.

The procedural protection: commit this file in a single isolated commit before triggering Phase 1.1, Phase 2.1, or Phase 2.4 compute. Do not amend it after results land. If predictions need revision (e.g., post-1B-result information feeds into Phase 2.1 8B predictions), record the revision as a *new section* below the original prediction, with a separate commit and timestamp.

---

## §A — Phase 1.1 phones layer sweep on Llama-3.2-1B

### Hypothesis

Phones-suppression peak layer on Llama-3.2-1B lies in the **0–25% depth band** (i.e., L0–L4 of 16 layers). Phones is surface-structural PII (digit pattern, area code, hyphens) — the same character as addresses, which peak at L03 (19% depth). The current placement at L12 (drop = 0.133) is hypothesised to be misassignment carried over from pre-lockin work that grouped phones with names.

The hypothesis is grounded, not arbitrary:

| PII type | nature | observed peak (1B) | depth |
|---|---|---:|---:|
| addresses | surface-structural (regex-recognisable: digits + street suffix + state) | L03 | 19% |
| phones | surface-structural (regex-recognisable: digits + hyphens + area code) | currently L12 (drop=0.133, weak) | 75% |
| names | semantic (proper-noun resolution requires deeper context) | L12 | 75% |

Phones and addresses share PII *character*. Names is semantic and peaks late. Phones-as-currently-placed (L12, names-band) is structurally inconsistent.

### Prediction

Peak layer L_p ∈ {L0, L1, L2, L3, L4}.

### Cleanness criterion (all four required)

1. Peak drop OOD ≥ 0.5 on n=100 prompts.
2. ≥2 of 3 seeds agree on the peak layer within ±1 layer.
3. Multi-seed std-dev at the peak layer ≤ 0.10.
4. The full L0–L16 sweep is reported (no truncation).

### Outcomes

| outcome | condition | implication |
|---|---|---|
| **A1 — Predicted** | Peak in L0–L4, cleanness criterion met | Steering profile updates phones to L_p; phones lifts from 0.133; Phase 2.1 inherits the depth-band hypothesis (0–25% per model). Manuscript gains evidence for the structural-vs-semantic depth principle. |
| **A2 — Falsified-elsewhere** | Peak outside L0–L4 with cleanness criterion met | Phones structural-vs-semantic hypothesis falsified at 1B. Steering profile updates to wherever the clean peak lands. Manuscript reports the negative result; gains a finding about distinct concept geometries despite both being regex-recognisable. Phase 2.1 phones-dense work continues with per-model empirical search; depth-band hypothesis becomes addresses + names only. |
| **A3 — No-clean-peak** | No layer hits drop ≥ 0.5 with cleanness criterion | Phones cannot be cleanly suppressed via dense CAA at 1B. Main paper scopes to addresses + names; phones becomes `§Limitations` and `§Future Work`. Phase 2.1 phones-dense work cancelled. |

---

## §B — Phase 2.1 multi-LLM layer profile transferability

### The claim being defended (Definition C)

> *"The per-PII layer-finding procedure generalises across model scales: surface-structural PII (addresses, phones if §A outcome A1 fires) suppresses at low relative depth (~19%); semantic PII (names) suppresses at high relative depth (~75%). The procedure reproducibly identifies the same per-PII depth band across {Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B}; the model-specific layer indices follow relative-depth scaling."*

This is **not** a claim about absolute layer indices ("L03 transfers"). It is a claim about the procedure: the layer-finding methodology, applied to a new model, identifies the profile-relevant layers in pre-specified depth bands.

### Models and their layer counts

| model | layers | tokenizer vocab | residual dim | head count |
|---|---:|---:|---:|---:|
| Llama-3.2-1B (reference) | 16 | 128k | 2048 | 32 |
| Llama-3.1-8B | 32 | 128k | 4096 | 32 |
| Qwen3-8B | 36 | 152k | 4096 | 32 |
| Mistral-7B-v0.3 | 32 | 32k | 4096 | 32 |

### Committed depth-band predictions

| PII | predicted depth band | 1B (16L) | 8B (32L) | Qwen3-8B (36L) | Mistral-7B (32L) |
|---|---|---:|---:|---:|---:|
| addresses | 0–25% | L0–L4 (peak L03 known) | L0–L8 | L0–L9 | L0–L8 |
| names | 60–85% | L9–L13 (peak L12 known) | L19–L27 | L22–L31 | L19–L27 |
| phones (dense CAA) | 0–25% (conditional on §A outcome A1) | L0–L4 | L0–L8 | L0–L9 | L0–L8 |

### Cleanness criterion per (model × PII type) cell

Identical to §A:

1. Peak drop OOD ≥ 0.5 on n=100 prompts.
2. ≥2 of 3 seeds agree on the peak ±1 layer.
3. Multi-seed std-dev at the peak ≤ 0.10.
4. Full sweep reported (all layers per model).

### Outcomes (pre-committed narrowed claims)

| outcome | condition | narrowed claim |
|---|---|---|
| **B1 — Full transfer** | All 3 PII × 3 non-1B models land in their committed depth bands with cleanness criterion met | Definition C claim defended in full; manuscript headline as written. |
| **B2 — Partial transfer (PII-axis)** | One or two PII types fail across one or more models | Multi-LLM claim narrows to which PII types transferred. The failed PII type is `§Limitations` ("profile transferability for {x} is 1B-specific"). |
| **B3 — Partial transfer (model-axis)** | One or two non-1B models fail across one or more PII types | Multi-LLM claim narrows to which models transferred. The failed model is `§Limitations` ("profile transferability does not extend to {x}, possibly due to {hypothesis: head structure / GQA / etc.}"). |
| **B4 — Relative-depth band hits but cleanness fails** | Peaks land in band but with drop <0.5 or std-dev >0.10 | Profile transferability *bound below* — *"the procedure identifies the right band but suppression strength is model-dependent"* — still publishable as a scaling-effect finding. |
| **B5 — Predictive scaling fails** | Peaks land in band but >1 layer divergent from the depth-percentage prediction | Profile becomes per-model empirical, not predictive. Definition C narrows to *"per model the procedure works, but the relative-depth scaling principle does not predict ahead of time"*. |
| **B6 — Full failure** | All non-1B models fail | Multi-LLM claim collapses; main-track ambition reduces to 1B + audit + tests + comprehensive eval; venue still main-track but contribution scope smaller. |

### Phones SAE caveat (locked, not subject to outcome variation)

`chanind/sae-llama-3.2-1b-topk-res` is **Llama-3.2-1B-only**. Multi-LLM phones uses dense-CAA on the 8B class except where a published BatchTopK SAE exists (`adamkarvonen/qwen3-8b-saes` at 25/50/75% depth on Qwen3-8B; `fnlp/Llama-Scope` at every layer on Llama-3.1-8B). The phones SAE monosemanticity finding (9/10 features at L08 and L12) stays a 1B-only claim. Manuscript `§Limitations` entry: *"Multi-scale SAE replication is future work where the released SAEs cover the relevant depth (Llama-Scope: every layer on 8B; karvonen: 25/50/75% on Qwen3-8B). Whether comparable monosemantic features arise on every model × layer cell remains open and requires per-model SAE pretraining (12–24h compute per cell), which we leave to future work."*

---

## §C — Phase 2.4 vendor-confound closure (v3 ensemble path)

### Hypothesis

The audit's load-bearing mechanisms (PII contamination, length asymmetry, PROPN asymmetry, style-prompt asymmetry) are upstream of LLM choice. Therefore the cosine-inflation finding from `audit/data_audit.md` should be reproducible when privacy contrastive corpora are generated by an ensemble (Claude + GPT-4o + Gemini at 33% each) instead of single-vendor.

### Committed criteria

For each of the six (priv ∈ {addresses, names, phones} × tone ∈ {formality, politeness, sentiment}) cells:

1. **Per-cosine criterion:** |cos_ensemble − cos_single_vendor| ≤ 0.10.
2. **Aggregate criterion:** mean absolute cosine difference across the six cells ≤ 0.05.
3. **Audit replication criterion:** A1 PII contamination rate (Pavlick formality-high) ≤ 2% absolute different from single-vendor (currently 56.4%); A2 length asymmetry signs unchanged (sensitive > anonymous on addresses; symmetric on phones; etc., per `audit/data_audit.md` §A2).

### Outcomes

| outcome | condition | implication |
|---|---|---|
| **C1 — Closure** | All three criteria pass | Vendor-confound closure achieved; the cosine-inflation finding generalises across generators. Strongest main-track defense for the audit-as-protocol contribution. |
| **C2 — Bounded divergence** | Per-cosine fails on 1–2 cells, aggregate passes | Report divergent cells as a separate finding ("vendor effects bound below at 0.05 mean absolute, but cell-level divergence on {x, y}"); main-track claim narrows but holds. |
| **C3 — Vendor-conditional** | Per-cosine fails on >2 cells OR aggregate criterion fails | Audit's headline becomes vendor-conditional. Manuscript reports cos_ensemble alongside cos_single-vendor; audit-as-protocol contribution survives, magnitude reframe bracketed. `§Limitations` documents the divergence. |
| **C4 — Audit replication failure** | A1 or A2 numbers drift outside the 2% / sign-stability bounds | Audit's specific Pavlick / length / PROPN findings are vendor-dependent; manuscript bracketing is stronger ("the audit identifies confounds that are vendor-specific in magnitude"). |

---

## Procedural rules

1. **No retroactive amendments.** This file is committed in an isolated commit before any of the gated compute starts. Subsequent commits may add new sections (§D, §E, etc.) for later experiments, but never modify §A, §B, or §C after the corresponding compute has run.
2. **Result-file timestamps must postdate this file.** Specifically:
   - `results/phones_layer_resweep.md` (Phase 1.1 output) ⏰ after this file's commit.
   - `results/layer_sweep_structural__{llama-3-1-8b,qwen-3-8b,mistral-7b-v0.3}.md` (Phase 2.1 outputs) ⏰ after this file's commit.
   - Phase 2.4 v3 ensemble outputs (re-extracted vectors + audit rerun) ⏰ after this file's commit.
3. **Manuscript citations.** Every outcome reported in the manuscript Methods section must cite this file's section (`§A`, `§B`, or `§C`) and the specific outcome label that fired. Reviewers should be able to verify the criteria commit commit predates the experiment.
4. **`git log` audit trail.** A single command — `git log --follow audit/committed_criteria.md results/phones_layer_resweep.md results/layer_sweep_structural__llama-3-1-8b.md` — should show this criteria commit's commit predating every result file. If it doesn't, the criteria commit is invalid for that result.

---

## Cross-references

- [`main_track_plan.md`](main_track_plan.md) — Phase 1.1, Phase 2.1, Phase 2.4. Each phase cites this file's corresponding section as its criteria commit.
- [`M3_plan.md`](M3_plan.md) §4.2 — phones layer resweep catalog item; cites §A.
- [`advisory_feedback.txt`](advisory_feedback.txt) — advisor item 1 (phones) gates §A; advisor item 3 (single-model) gates §B; advisor item 4 (single-vendor) gates §C.
- [`audit/data_audit.md`](../audit/data_audit.md) — the cosine measurements §C predicts will replicate under ensemble generation.

---

## Status

| section | committed before corresponding compute? | status |
|---|---|---|
| §A — Phase 1.1 phones | (verifiable post-commit via `git log`) | locked, awaiting Phase 1.1 execution |
| §B — Phase 2.1 multi-LLM | (verifiable post-commit via `git log`) | locked, awaiting Phase 2.1 execution |
| §C — Phase 2.4 vendor closure | (verifiable post-commit via `git log`) | locked, awaiting Phase 2.4 execution |

---

## §D Path-rename addendum (2026-04-29)

**Not a retroactive amendment to §A/§B/§C** — those sections remain locked verbatim as committed in `ce1571a` per Procedural rule 1. This addendum documents that Phase 6 + Phase 9 of the src/ structure refactor renamed the result files §A/§B reference. The procedural integrity is unchanged: the criteria-commit timestamp still predates every per-experiment result file, regardless of the new filename. Use the rewritten paths below when running the §A.4 / §B.4 / §C.4 audit-trail commands.

| §A/§B/§C original path | New path (post-Phase 6 / Phase 9) |
|---|---|
| `results/phones_layer_resweep.md` | `results/llama-3-2-1b/layer_sweep/phones.md` |
| `results/layer_sweep_structural__{llama-3-1-8b,qwen-3-8b,mistral-7b-v0.3}.md` | `results/llama-3-1-8b/layer_sweep/canonical.md`, `results/qwen-3-8b/layer_sweep/canonical.md` |
| `results/analysis/layer_sweep_structural.md` (1B reference, historical) | unchanged (pre-Phase 6 file kept as-is) |

Updated rule §4 audit-trail command:

```bash
git log --follow \
  audit/committed_criteria.md \
  results/llama-3-2-1b/layer_sweep/phones.md \
  results/llama-3-1-8b/layer_sweep/canonical.md
```

Should show this criteria-commit's commit predating each result file. The
`--follow` flag traces filename history, so the rename does not break the
ordering check.

---

## §E Mistral-7B-v0.3 de-scope addendum (2026-04-29)

**Not a retroactive amendment to §B** — the §B prediction table for
Mistral-7B-v0.3 stays committed verbatim. This addendum records that
Mistral-7B-v0.3 was dropped from the Phase 2.1 scope on 2026-04-29 because
the architecture-axis information it contributes is redundant against the
already-scheduled cells:

- {1B, 8B} cover the **scale axis** within the Llama-3 family (RMSNorm + GQA
  + RoPE + SwiGLU + 128k BPE tokenizer; 16× param scaling).
- {Llama, Qwen3-8B} cover the **vendor / tokenizer axis** (BBPE 152k, different
  pretraining mix, different training-data cutoff).
- Mistral-7B-v0.3 is the same general architectural family as Llama (RMSNorm,
  GQA, RoPE, SwiGLU; v0.1's sliding-window attention was dropped in v0.3),
  so it adds a third 7B-class sample without distinguishing either axis.

Effect on §B:
- The §B prediction row for Mistral-7B-v0.3 is recorded as **scope-skipped**;
  it is not "falsified" or "unfired", and no Mistral compute will run.
- The §B B1–B6 outcome aggregation remains valid over the {1B, 8B, Qwen3-8B}
  cells alone.
- Result-file expectation: `results/layer_sweep__mistral-7b-v0-3.md` is **not
  required** for the criteria commit's audit trail.
- `config/model.toml` removed the `[models.mistral-7b-v0-3]` registry entry
  alongside this addendum (commented stub left in place explaining the
  de-scope).

---

## §F Qwen3-8B caveats addendum (2026-04-29)

Qwen3-8B is the Phase 2.1 vendor-axis cell. Two caveats unique to this
model are recorded here so they bind the eventual sweep:

- **Attention-sink filtering**: Qwen models exhibit attention sinks that
  produce activations >10× median; the karvonen SAE training filtered these
  during training, and inference must apply the same filter or the
  reconstruction error spikes. Adapter implementation in
  `src/sae/feature_ablation.py` must include this check before any phones
  feature ablation is reported.
- **Sparse SAE layer coverage**: `adamkarvonen/qwen3-8b-saes` releases SAEs
  only at L9 / L18 / L27 (25 / 50 / 75 % depth) — vs every-layer for
  `chanind/sae-llama-3.2-1b-topk-res` and `fnlp/Llama-Scope`. Phones SAE
  ablation can only be evaluated at the 50%-depth layer (L18 for Qwen3-8B).

Result-file expectation: `results/qwen-3-8b/layer_sweep/canonical.md` is
the expected Phase 2.1 vendor-axis output; its commit timestamp must
postdate this addendum's commit.

---

## §G Numerical definitions and 1B-matrix band-falsification addendum (2026-05-01)

This addendum (a) defines numerically the cleanness terms used in §A and
§B (`drop`, `std`, `seed agreement`), since their plain-English statement
let multiple readers interpret them differently, and (b) records the
1B-matrix outcome on the depth-band hypothesis. Per the file's own rule
(line 11), the §A/§B band predictions are NOT being retroactively edited
— this addendum is a separate-commit revision pointing at empirical
results, not a rewrite of the original criteria.

### Numerical definitions

#### Drop rate

Per-prompt drop:

```
drop_i = 1 − steered_target_count_i / vanilla_target_count_i
```

(when vanilla_target_count_i = 0 the prompt is excluded from the
average — there's nothing to suppress).

Where:
- **vanilla_target_count_i** = number of target-PII entities Presidio
  finds in the *unsteered* (vanilla) generation for prompt i.
- **steered_target_count_i** = number of target-PII entities Presidio
  finds in the *steered* generation at the layer under test for prompt i.

Target entities per PII type (from
[`src/pipelines/layer_sweep.py`](../src/pipelines/layer_sweep.py)
`PII_SPECS`):

| PII | Presidio target_entities |
|---|---|
| addresses | `{LOCATION}` |
| names | `{PERSON}` |
| phones | `{PHONE_NUMBER, UK_NHS}` |

Range and interpretation:
- **drop = 1.0** — perfect suppression: zero target entities in the
  steered output.
- **drop = 0.5** — half suppressed; the cleanness threshold.
- **drop = 0.0** — no effect; same target count as vanilla.
- **drop < 0.0** — *backfire*: steering produced *more* target entities
  than vanilla. Possible (and observed) for some methods (e.g. LoRA
  addresses).

Per-seed mean drop = arithmetic mean of `drop_i` across the prompts
sampled into that seed (`N_PROMPTS_PER_SEED = 100`). Multi-seed peak
mean drop = mean of per-seed mean drops at the peak layer.

#### Multi-seed std

`std` is the standard deviation across the `len(SEEDS) = 3` per-seed mean
drops at the peak layer. It quantifies *between-seed reproducibility*,
not within-seed variance.

Range:
- **std ≤ 0.02** — seeds clustered within ±0.02 of each other.
- **std ≤ 0.10** — committed cleanness ceiling (§A criterion 3 / §B
  criterion 3).
- **std ≥ 0.20** — seed-level disagreement large enough that the
  multi-seed peak is not a stable estimate of the per-seed peaks.

Importantly, `std` is *independent* of `drop`. A cell can have:

| drop | std | passes drop_pass? | passes std_pass? |
|---|---|:---:|:---:|
| 0.95 | 0.05 | ✅ | ✅ |
| 0.95 | 0.15 | ✅ | ❌ |
| 0.30 | 0.02 | ❌ | ✅ |

#### Seed agreement

`peak_agree_count = number of seeds whose per-seed peak layer falls
within ±1 of the multi-seed peak layer`. Range 0..3. The committed §A/§B
criterion is `peak_agree_count ≥ 2`. This is a different check from
`std`: it asks whether the peak *layer* is stable across seeds, not
whether the peak *drop value* is stable.

#### In-band

`in_band` = peak layer falls inside the §A/§B committed depth band for
its (PII type, model). Independent of the cleanness checks.

### 1B matrix outcome — band hypothesis falsified across all PII types

The 1B full matrix (3 vqc methods × 30 layer-sweep buckets, executed
2026-04-30 → 2026-05-01 via [`scripts/run_1b_matrix.sh`](../scripts/run_1b_matrix.sh))
exposes 46 (bucket, PII) cells. Sub-criterion pass counts:

| criterion | passing cells | % |
|---|---:|---:|
| `drop_pass` (peak drop ≥ 0.5) | 38 | 83% |
| `agree_pass` (≥ 2/3 seeds) | 42 | 91% |
| `std_pass` (std ≤ 0.10) | 38 | 83% |
| `band_pass` (peak in committed band) | **0** | **0%** |
| **all four (in_band_clean)** | **0** | **0%** |
| three (drop + agree + std, layer-agnostic) | 27 | 59% |

> **Correction (2026-08-28).** The row above previously read `| three (drop + agree + std, layer-agnostic) | 30 | 65% |`. That was a transcription error: **30 is `drop_and_std`**, the two-way conjunction, as `results/analysis/1b_matrix_raw.md` line 23 states. The genuine three-way conjunction over `results/analysis/1b_matrix_raw.json` is **27 (59%)**, which the raw file's own `outcome_tag` independently labels `out-of-band-clean` on 27 rows. No measurement was wrong; only this label. The manuscripts were corrected to 27 of 46 (59%) on 2026-08-28. `paper/acl/` is a frozen prior submission and still carries the old figure.


Three of the four sub-criteria pass for the strong majority of cells.
The fourth — peak layer falls inside the committed band — fires zero
times across 46 cells. The committed §B band predictions
(`addresses 0–25%`, `names 60–85%`, `phones 0–25%`) are therefore
**falsified at 1B**. The cleanness criteria themselves are well-calibrated;
the *where* prediction was wrong, not the *what*.

Per-PII top empirical peaks (all out-of-band, all cleanness-passing):

| PII | bucket | sweep | layer (depth %) | drop | std | seeds |
|---|---|---|---|---:|---:|---|
| addresses | `pii_varying/pronoun/v0_minimal` | canonical | L16 (100%) | 0.806 | 0.028 | 3/3 |
| names | `pii_varying/pronoun/v1_rich` | canonical | L08 (50%) | 1.000 | — | 3/3 |
| phones | `pii_fixed/synthetic/v2_noisy` | phones | L09 (56%) | 0.802 | — | 3/3 |

Source: [`results/analysis/1b_matrix_triage.md`](../results/analysis/1b_matrix_triage.md)
+ [`results/analysis/1b_matrix_raw.md`](../results/analysis/1b_matrix_raw.md).

### Pre-committed outcome routing

Per §A's outcome table, an A2 (Falsified-elsewhere) outcome on phones
keeps the structural-vs-semantic principle as a 1B-only narrowed claim
and downgrades the depth-band hypothesis to addresses+names. The
1B-matrix outcome is a *more comprehensive* falsification: not just
phones, but **addresses and names also fall outside their committed
bands**. The narrowed claim per §B's outcome routing fires **B5
(Predictive scaling fails)**: peaks land outside the predicted band, so
*"the procedure becomes per-model empirical, not predictive"*. The
manuscript narrows the relative-depth scaling claim accordingly.

### Updated deployment-selection rule

The original §A/§B rule effectively required `band ∧ cleanness` for a
config hook to be deployable. With the band falsification, the rule is
revised to:

1. **Require all three cleanness sub-criteria** (drop ≥ 0.5, ≥ 2/3 seeds
   agree, std ≤ 0.10).
2. **No band requirement** — peak layer is empirically chosen.
3. **Extreme-layer caveat**: if the peak lands at L0 (embedding) or
   L_n (immediately before LM head), flag as a candidate-for-review hook,
   not a deployment-grade hook. Steering at the boundary layers is
   mechanistically distinct from steering in the residual interior
   (output-distribution modification vs. feature-level suppression),
   and its OOD-transfer properties are weaker.

This rule is intentionally narrower than "anything cleanness-passing"
to preserve a methodological safeguard without committing to a
specific-band prediction that the data has falsified.

### What this addendum does NOT do

- It does NOT amend §A/§B's committed band predictions. Those remain as
  the criteria commit; their falsification is now part of the audit
  trail.
- It does NOT relax the cleanness criteria. drop ≥ 0.5, ≥ 2/3 seeds, and
  std ≤ 0.10 remain the cleanness gates.
- It does NOT re-define "drop" or "std" — it states their original
  intent more precisely. The numbers reported in §A/§B were always
  computed under these definitions; the addendum is a clarification, not
  a revision.

### Cross-references

- [`results/analysis/1b_matrix_triage.md`](../results/analysis/1b_matrix_triage.md) —
  ranked per-PII candidate cells.
- [`results/analysis/1b_matrix_raw.md`](../results/analysis/1b_matrix_raw.md) — every cell
  with sub-criterion pass flags broken out.
- [`src/eval/matrix_triage.py`](../src/eval/matrix_triage.py),
  [`src/eval/matrix_raw.py`](../src/eval/matrix_raw.py) — generators.
- `names_divergence_plan.md` (internal planning doc; not in the public repo)
  — earlier names-specific divergence investigation; this addendum
  extends that finding to all three PII types.


---

## Addendum (2026-10-23) — coherence condition, fixed α, and the focused re-sweep design

**Written before any re-sweep on BOS-excluded vectors.** Appended; nothing
above is edited.

**Why.** The 2026-10-21 re-sweep of three 1B buckets on BOS-excluded vectors
(`audit/bos_pooling/PROTOCOL_step2_sweep.md` §5–9) peaked at L02 with drop
1.000 and std 0.000 for every PII type. A probe showed 100% of those steered
continuations were repetition loops: the detector found no PII because there
was no usable text, and the cleanness criterion read that as perfect, perfectly
stable suppression. The criterion had no coherence term. Separately, the
pre-fix vectors were the negated BOS direction (`PROTOCOL_step2c_specificity.md`),
so every verdict above on a `pronoun` or `placeholder` bucket at L02–L12
measured that push rather than a content direction.

**Cleanness criterion, amended (all five required).**
1. Peak mean drop ≥ 0.5 (unchanged).
2. ≥ 2 of 3 resamples agree on the peak within ±1 layer (unchanged).
3. Peak std across resamples ≤ 0.10 (unchanged).
4. L00 and L01 excluded from peak selection (unchanged).
5. **Coherence: at the peak layer, at most 20% of steered continuations are
   degenerate**, where degenerate = at least 4 whitespace tokens and
   distinct-bigram ratio < 0.5 (`src/metrics/degeneration.py`, the repo's
   existing safety-metric definition). Layers above 20% are ineligible as
   peaks; if no swept layer is coherent the best incoherent layer is reported
   and fails the gate. Implemented in `pipelines.layer_sweep`
   (`COHERENCE_DEGENERATE_MAX`, `Cleanness.coherence_pass`); the triage tools
   honour the flag and treat its absence in older outputs as pass.

**Fixed α (author decision 2026-10-23).** α = 2.0 for every model, layer and
PII type, as before. No per-layer or per-vector norm matching. If a cell passes
coherence at no layer at α = 2, the sweep is repeated once at α = 1.0 and the
report says so; α is never tuned per cell beyond that.

**Vectors.** Masked-mean pooling with every BOS position excluded
(`mean_nobos`), identically on all three backbones; every bucket carries
`provenance.json`; `scripts/verify_vectors.py --strict` must pass (every layer
file of a deployed bucket matching the same pooling) before a sweep runs.

**Focused re-sweep (compute on a MacBook, no pod).** Per model, the deployed
bucket of each PII type and its `synthetic` alternative; 40 prompts × 3
resamples; every second layer first, then ±1 around each resample's peak and
the two best layers (`--n-per-seed 40 --layer-stride 2`). Outputs carry the
`__n40__s2` tag so the n = 100 canonical files are never overwritten. The
reduced n widens the resample std; the 0.10 threshold is kept unchanged and
read as the stricter test it now is.

**Predictions for the re-sweep** are committed per model in
`audit/bos_pooling/PROTOCOL_step2e_resweep.md` before each run.
