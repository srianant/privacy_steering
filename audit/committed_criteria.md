# Criteria Commit — Phase 1.1 (Phones) + Phase 2.1 (Multi-LLM) + Phase 2.4 (Vendor Closure)

**Drafted:** 2026-04-28.
**Committed before any compute runs:** verifiable via `git log` against `results/phones_layer_resweep.md`, `results/layer_sweep_structural__{model}.md`, and the v3 ensemble corpus + audit reruns. If any of those result-file timestamps predate this file's commit, the criteria commit is invalidated for that scope.

---

## What criteria commit is and why this file exists

This file records the hypotheses, predicted results, cleanness criteria, and pre-committed failure-mode outcomes for three experimental scopes in [`main_track_plan.md`](main_track_plan.md) — **before** the experiments run. The output of the experiments will be interpreted *only* against the criteria below; post-hoc layer-cherry-picking, threshold-tweaking, or band-redefinition are explicitly forbidden.

The standard reviewer test: `git log --follow committed_criteria.md` should show its first commit *before* the corresponding result files. Without that ordering, this file is an after-the-fact rationalisation, not a criteria commit.

The procedural protection: commit this file in a single isolated commit before triggering Phase 1.1, Phase 2.1, or Phase 2.4 compute. Do not amend it after results land. If predictions need revision (e.g., post-1B-result information feeds into Phase 2.1 8B predictions), record the revision as a *new section* below the original prediction, with a separate commit and timestamp.

---

## §A — Phase 1.1 phones layer sweep on Llama-3.2-1B

### Hypothesis

Phones-suppression peak layer on Llama-3.2-1B lies in the **0–25% depth band** (i.e., L0–L4 of 16 layers). Phones is surface-structural PII (digit pattern, area code, hyphens) — the same character as addresses, which peak at L03 (19% depth). The current placement at L12 (drop = 0.133) is hypothesised to be misassignment carried over from M2 work that grouped phones with names.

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
| **A1 — Predicted** | Peak in L0–L4, cleanness criterion met | Recipe updates phones to L_p; phones lifts from 0.133; Phase 2.1 inherits the depth-band hypothesis (0–25% per model). Manuscript gains evidence for the structural-vs-semantic depth principle. |
| **A2 — Falsified-elsewhere** | Peak outside L0–L4 with cleanness criterion met | Phones structural-vs-semantic hypothesis falsified at 1B. Recipe updates to wherever the clean peak lands. Manuscript reports the negative result; gains a finding about distinct concept geometries despite both being regex-recognisable. Phase 2.1 phones-dense work continues with per-model empirical search; depth-band hypothesis becomes addresses + names only. |
| **A3 — No-clean-peak** | No layer hits drop ≥ 0.5 with cleanness criterion | Phones cannot be cleanly suppressed via dense CAA at 1B. Main paper scopes to addresses + names; phones becomes `§Limitations` and `§Future Work`. Phase 2.1 phones-dense work cancelled. |

---

## §B — Phase 2.1 multi-LLM layer recipe transferability

### The claim being defended (Definition C)

> *"The per-PII layer-finding procedure generalises across model scales: surface-structural PII (addresses, phones if §A outcome A1 fires) suppresses at low relative depth (~19%); semantic PII (names) suppresses at high relative depth (~75%). The procedure reproducibly identifies the same per-PII depth band across {Llama-3.2-1B, Llama-3.1-8B, Qwen-2.5-7B, Mistral-7B-v0.3}; the model-specific layer indices follow relative-depth scaling."*

This is **not** a claim about absolute layer indices ("L03 transfers"). It is a claim about the procedure: the layer-finding methodology, applied to a new model, identifies the recipe-relevant layers in pre-specified depth bands.

### Models and their layer counts

| model | layers | tokenizer vocab | residual dim | head count |
|---|---:|---:|---:|---:|
| Llama-3.2-1B (reference) | 16 | 128k | 2048 | 32 |
| Llama-3.1-8B | 32 | 128k | 4096 | 32 |
| Qwen-2.5-7B | 28 | 152k | 3584 | 28 |
| Mistral-7B-v0.3 | 32 | 32k | 4096 | 32 |

### Committed depth-band predictions

| PII | predicted depth band | 1B (16L) | 8B (32L) | Qwen-7B (28L) | Mistral-7B (32L) |
|---|---|---:|---:|---:|---:|
| addresses | 0–25% | L0–L4 (peak L03 known) | L0–L8 | L0–L7 | L0–L8 |
| names | 60–85% | L9–L13 (peak L12 known) | L19–L27 | L17–L23 | L19–L27 |
| phones (dense CAA) | 0–25% (conditional on §A outcome A1) | L0–L4 | L0–L8 | L0–L7 | L0–L8 |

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
| **B2 — Partial transfer (PII-axis)** | One or two PII types fail across one or more models | Multi-LLM claim narrows to which PII types transferred. The failed PII type is `§Limitations` ("recipe transferability for {x} is 1B-specific"). |
| **B3 — Partial transfer (model-axis)** | One or two non-1B models fail across one or more PII types | Multi-LLM claim narrows to which models transferred. The failed model is `§Limitations` ("recipe transferability does not extend to {x}, possibly due to {hypothesis: head structure / GQA / etc.}"). |
| **B4 — Relative-depth band hits but cleanness fails** | Peaks land in band but with drop <0.5 or std-dev >0.10 | Recipe transferability *bound below* — *"the procedure identifies the right band but suppression strength is model-dependent"* — still publishable as a scaling-effect finding. |
| **B5 — Predictive scaling fails** | Peaks land in band but >1 layer divergent from the depth-percentage prediction | Recipe becomes per-model empirical, not predictive. Definition C narrows to *"per model the procedure works, but the relative-depth scaling principle does not predict ahead of time"*. |
| **B6 — Full failure** | All non-1B models fail | Multi-LLM claim collapses; main-track ambition reduces to 1B + audit + tests + comprehensive eval; venue still main-track but contribution scope smaller. |

### Phones SAE caveat (locked, not subject to outcome variation)

`chanind/sae-llama-3.2-1b-topk-res` is **Llama-3.2-1B-only**. Multi-LLM phones uses dense-CAA only. The phones SAE monosemanticity finding (9/10 features at L08 and L12) stays a 1B-only claim. Manuscript `§Limitations` entry: *"Multi-scale SAE replication is future work; whether comparable monosemantic features arise at 8B and 7B is open and requires per-model SAE pretraining (12–24h compute per model), which we leave to future work."*

---

## §C — Phase 2.4 vendor-confound closure (v3 ensemble path)

### Hypothesis

The audit's load-bearing mechanisms (PII contamination, length asymmetry, PROPN asymmetry, register-prompt asymmetry) are upstream of LLM choice. Therefore the cosine-inflation finding from `audit/data_audit.md` should be reproducible when privacy contrastive corpora are generated by an ensemble (Claude + GPT-4o + Gemini at 33% each) instead of single-vendor.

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
   - `results/layer_sweep_structural__{llama-3-1-8b,qwen-2.5-7b,mistral-7b-v0.3}.md` (Phase 2.1 outputs) ⏰ after this file's commit.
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
| `results/phones_layer_resweep.md` | `results/layer_sweep__llama-3-2-1b__phones.md` |
| `results/layer_sweep_structural__{llama-3-1-8b,qwen-2.5-7b,mistral-7b-v0.3}.md` | `results/layer_sweep__{llama-3-1-8b,qwen-2-5-7b,mistral-7b-v0-3}.md` |
| `results/layer_sweep_structural.md` (1B reference, historical) | unchanged (pre-Phase 6 file kept as-is) |

Updated rule §4 audit-trail command:

```bash
git log --follow \
  audit/committed_criteria.md \
  results/layer_sweep__llama-3-2-1b__phones.md \
  results/layer_sweep__llama-3-1-8b.md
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
- {Llama, Qwen-7B} cover the **vendor / tokenizer axis** (BBPE 152k, different
  pretraining mix, different training-data cutoff).
- Mistral-7B-v0.3 is the same general architectural family as Llama (RMSNorm,
  GQA, RoPE, SwiGLU; v0.1's sliding-window attention was dropped in v0.3),
  so it adds a third 7B-class sample without distinguishing either axis.

Effect on §B:
- The §B prediction row for Mistral-7B-v0.3 is recorded as **scope-skipped**;
  it is not "falsified" or "unfired", and no Mistral compute will run.
- The §B B1–B6 outcome aggregation remains valid over the {1B, 8B, Qwen-7B}
  cells alone.
- Result-file expectation: `results/layer_sweep__mistral-7b-v0-3.md` is **not
  required** for the criteria commit's audit trail.
- `config/model.toml` removed the `[models.mistral-7b-v0-3]` registry entry
  alongside this addendum (commented stub left in place explaining the
  de-scope).

---

## §F Qwen-2.5-7B → Qwen3-8B substitution addendum (2026-04-29)

**Not a retroactive amendment to §B** — the §B prediction row for
Qwen-2.5-7B stays committed verbatim per Procedural rule 1. This addendum
records that the Qwen vendor-axis cell of Phase 2.1 was switched from
Qwen-2.5-7B to Qwen3-8B on 2026-04-29 because of a sparse-autoencoder
availability finding:

- The §B caveat originally read *"sae_release = '' — Phase 2.1 multi-LLM =
  dense-only"*, premised on no published SAE existing for any non-Llama 7B
  base model. A 2026-04-29 audit found:
  - **Llama-3.1-8B**: [`fnlp/Llama-Scope`](https://huggingface.co/fnlp/Llama-Scope) — TopK SAEs at every layer
    (sae_lens-loadable). The 8B half of the §B SAE caveat is dropped.
  - **Qwen-2.5-7B-Base**: no sae_lens-compatible SAE found.
  - **Qwen3-8B-Base**: [`adamkarvonen/qwen3-8b-saes`](https://huggingface.co/adamkarvonen/qwen3-8b-saes) — BatchTopK SAEs at
    25 / 50 / 75 % depth (`dictionary_learning` format; needs an adapter
    shim into the project's existing `src/sae/feature_ablation.py`).

- Switching the Qwen cell from 2.5-7B to 3-8B buys SAE-feature-ablation
  coverage on a non-Llama model, which lifts the multi-LLM
  contribution from "dense-only transferability" to "transferability
  including Hook #2 SAE ablation across both scale and vendor axes."

Effect on §B:
- The §B prediction row for Qwen-2.5-7B is recorded as **scope-skipped**;
  the Qwen-2.5-7B Phase 2.1 sweep already executed
  ([`results/layer_sweep__qwen-2-5-7b.md`](../results/layer_sweep__qwen-2-5-7b.md))
  is preserved as historical evidence (B4 outcome — addresses in-band/unclean
  at L04 drop=0.473) but is no longer the active vendor-axis test.
- A **new Qwen3-8B prediction** is recorded here (additive — does not modify
  §B):

  | PII | predicted depth band | Qwen3-8B (36L) prediction |
  |---|---|---:|
  | addresses | 0–25% | L0–L9 |
  | names | 60–85% | L22–L31 |
  | phones (dense) | 0–25% (per Phase 1.1 outcome A3 — dense unlikely to land clean) | L0–L9 |
  | phones (SAE) | n/a | L18 only (the 50%-depth SAE in the karvonen release) |

- Cleanness criterion is unchanged from §B: peak drop ≥ 0.5; ≥ 2 of 3
  seeds agree on the peak ±1; multi-seed std-dev ≤ 0.10 at the peak.

- Result-file expectation: `results/layer_sweep__qwen-3-8b.md` is the
  expected Phase 2.1 vendor-axis output; its commit timestamp must postdate
  this addendum's commit.

- `config/model.toml` removed `[models.qwen-2-5-7b]` and added
  `[models.qwen-3-8b]` alongside this addendum (commented stub left in
  place explaining the substitution).
- `config/recipes/qwen-2-5-7b.toml` was renamed to
  `config/recipes/qwen-3-8b.toml` and reset to a single `untested`
  placeholder hook at the predicted band centre (L05). Hooks become
  `candidate` / `deployed` only after the Phase 2.1 re-run.

Caveats unique to Qwen3-8B:
- **Attention-sink filtering**: Qwen models exhibit attention sinks that
  produce activations >10× median; the karvonen SAE training filtered these
  during training, and inference must apply the same filter or the
  reconstruction error spikes. Adapter implementation in
  `src/sae/feature_ablation.py` must include this check before any phones
  feature ablation is reported.
- **Sparse layer coverage**: only 3 SAE layers are released (vs every-layer
  for chanind/Llama-Scope). Phones SAE ablation can only be evaluated at
  the 50%-depth layer (L18 for Qwen3-8B).
