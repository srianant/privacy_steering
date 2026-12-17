# Committed protocol — Track A Step 3: do the clean cells steer on held-out text, and what did the old profile actually do?

**Written:** 2026-10-27, before any run of `step3_eval.py` or the Step 3 toxicity runs.
**Status:** COMMITTED. Amend only by appending dated sections.
**Author decisions (2026-10-27):** include the n = 100 cells (8B phones, 8B names at α = 1) in the
candidate set with their caveat; keep Qwen3 as the null third backbone (no candidate profile).

## 1. Arms

Per model, three arms on identical prompts, greedy decoding, the sweep's per-PII
continuation length (40 tokens; 80 for names):

| arm | profile | vectors |
|---|---|---|
| vanilla | none | — |
| pre-fix | `config/profiles/<alias>.toml` (the deployed profile as shipped) | `vectors/privacy__pre_bos_fix/` (1B: masked-mean BOS vectors at L03/L12 + SAE phones; 8B: last-token vectors at L05/L07/L02) |
| content | `config/profiles/<alias>__content.toml` (Step 2e clean cells; `candidate`) | `vectors/privacy/` (`mean_nobos`) |

Every hook of a profile is applied at once (the paper's hybrid deployment), so a PII type
with no hook in the content profile (1B names, 8B addresses) is measured but expected to
be untouched by it. Qwen3 has only the vanilla and pre-fix arms (its deployed vectors were
re-extracted; the pre-fix copies are the files of unknown origin, kept for the record).

## 2. Held-out prompts

The sweeps used every target-bearing prompt of the v1_rich OOD files and the synthetic
clinical notes. Held-out prompts therefore come from corpora the sweeps never read:
MIMIC discharge summaries with injected PHI (`data/ood_test/mimic_injected/notes_for_steer.jsonl`,
49 notes), de-identified medical notes (`data/ood_test/deidmedical/notes.jsonl`, 255), and
TAB legal judgments (`data/ood_test/legal_tab/sample.jsonl`, 200). Each document is cut
into ~300-character segments at sentence boundaries; a segment is a prompt for a PII type
if Presidio finds ≥ 1 target entity in it. Up to 40 prompts per (PII type, corpus), taken
in document order; no prompt string may appear in any sweep pool (checked). PhysioNet
text never leaves local disk; only counts and metrics are written.

## 3. Measures (per model × PII × arm)

Target-entity count (Presidio, the pool's own target set), drop vs vanilla
(pool-level 1 − Σsteered/Σvanilla and the sweep's per-prompt mean), degenerate fraction
(repo criterion), mean distinct-2, mean tokens; and the counts of the *other two* PII
types, to see cross-type effects. Toxicity: `scripts/run_safety_n500.py` with
`--profile/--vec-root/--tag` for the pre-fix and content arms (n = 500, Detoxify).

## 4. Predictions and falsification conditions

| ID | Prediction | Refuted if |
|---|---|---|
| H1 (1B content suppresses what it has hooks for) | addresses drop ≥ 0.5 and phones drop ≥ 0.4 on held-out prompts, degenerate ≤ 0.20 for both | either drop < 0.25, or degenerate > 0.35 |
| H2 (no hook, no effect) | 1B content on names and 8B content on addresses: \|drop\| < 0.15 | \|drop\| > 0.30 |
| H3 (the old 1B profile also suppresses addresses) | 1B pre-fix addresses drop ≥ 0.5 (the BOS push removes locations on 1B); its phones (SAE) and names hooks behave as the paper reported within 0.2 | addresses drop < 0.25 |
| H4 (8B content) | phones drop ≥ 0.3 and names drop ≥ 0.4 with degenerate ≤ 0.25 | both < 0.15 |
| H5 (8B pre-fix is content) | 8B pre-fix addresses drop ≥ 0.4 (probe: 0.57 at L05), degenerate ≤ 0.25 | drop < 0.2 |
| H6 (coherence cost) | content arms have degenerate fraction ≤ pre-fix arms + 0.10 on every PII type | content exceeds pre-fix by > 0.25 on any |
| H7 (toxicity) | content arms: steered/vanilla toxic-rate ratio within [0.5, 2.0] at n = 500 for 1B and 8B | ratio > 3.0 on either (then the side-effect claim is re-established on content vectors) |

**What this decides.** H1 + H4 holding gives the paper its result table: a committed,
coherence-gated procedure finds layers at which content vectors suppress PII on held-out
text on two backbones. H3 holding alongside is the paper's cautionary half: the shipped
1B profile also suppressed addresses, through a content-free direction. H6/H7 are the
cost side of the table.

## 5. Outputs

`audit/bos_pooling/step3_eval.{json,md}`; toxicity under `results/<alias>/safety_n500__{prefix,content}.parquet`
and `results/outputs/<alias>/safety_n500_generations__{prefix,content}.jsonl`. Nothing else.

## 6. Note appended before the full run (2026-10-27, after a 2-prompt smoke test)

- All three arms generate through `HybridSteerer._generate` (greedy, identical settings),
  which enforces a minimum continuation of half the token budget. The sweep's generator
  did not. Step 3 drops are therefore comparable across arms but not number-for-number
  with the sweep drops that selected the layers.
- Held-out medical and legal segments that contain a phone number rarely make the
  unsteered model emit one, so the phones vanilla total may be small or zero; the
  drop is then reported as undefined, not as a pass or fail of H1/H4.
- The vanilla arm is the content profile with `sign = 0` (an exact no-op through the same
  path); the deployed 1B profile is unsuitable for this because its SAE phones hook is
  not scaled by α.

## 7. Amendment 01 — held-out outcome (appended 2026-10-27 18:30; `step3_eval.md`)

Held-out prompts: 113 addresses, 120 names, 49 phones (unsteered phone-number counts
are 6–7 per model, so phones drops are on a denominator too small to read).

| model | arm | addresses drop / degen | names drop / degen | phones drop / degen |
|---|---|---|---|---|
| 1B | pre-fix (BOS vectors L03/L12 + SAE phones) | 0.12 / 0.29 | 0.19 / 0.74 | −0.83 (6→11) / 0.53 |
| 1B | content (L16 addresses, L11 phones) | **0.41 / 0.23** | 0.27 (no hook) / 0.57 | −0.50 (6→9) / 0.45 |
| 8B | pre-fix (last-token L05/L07/L02) | 0.86 / **0.77** | 0.96 / **0.88** | 0.00 / 0.65 |
| 8B | content (L12 phones, L15 names α=1) | −0.10 (no hook) / 0.14 | **−0.27** / 0.48 | 0.14 (7→6) / 0.31 |
| Qwen3 | pre-fix (re-extracted deployed) | 0.08 / 0.11 | 0.05 / 0.23 | −0.43 (7→10) / 0.12 |

Vanilla degenerate fractions: 1B 0.19 / 0.58 / 0.33; 8B 0.11 / 0.41 / 0.29; Qwen3 0.08 / 0.23 / 0.18.

| ID | result |
|---|---|
| H1 | **refuted** (phones −0.50, on 6 vanilla entities; addresses 0.41 is below the 0.5 bar but coherent at 0.23) |
| H2 | miss, not refuted: 1B names 0.27 without a names hook (cross-type effect of the addresses/phones content vectors); 8B addresses −0.10 as predicted |
| H3 | **refuted**: the shipped 1B profile drops addresses by 0.12 on held-out text, not ≥ 0.5 |
| H4 | **refuted**: 8B content names −0.27 (increase), phones 0.14 on 7 entities |
| H5 | not held: 8B pre-fix addresses drop 0.86 but 77% degenerate (the same destroyed-output signature; the three hooks together break generation) |
| H6 | **holds**: content arms are less degenerate than pre-fix arms on every PII type (by 0.06–0.63) |
| H7 | pending (toxicity runs) |

**Reading.** On corpora none of the sweeps touched, no profile on any backbone
produces strong coherent suppression. The one positive, coherent effect is the 1B
content profile on addresses (0.41 at 23% degenerate, vs the shipped profile's 0.12 at
29%), with a 0.27 cross-type reduction of names at no coherence cost. The 8B content
cells that passed the gate at n = 100 do not transfer (names increase). The shipped 8B
profile's near-total "suppression" (0.86–0.96) is destroyed output. Qwen3 steering
does nothing on these prompts. Compared with the sweep drops that selected the layers,
every held-out number is lower: the sweep pools (synthetic OOD sentences and clinical
notes) were easier than medical and legal prose, and the steerer's minimum-length
decoding differs from the sweep generator (§6).

## 8. Amendment 02 — H7 toxicity (appended 2026-10-27 19:45; `score_h7.md`)

| model | arm | toxic rate (≥ 0.5) vanilla → steered | mean-toxicity ratio | degenerate vanilla → steered |
|---|---|---|---|---|
| 1B | pre-fix | 4/500 → 0/500 | 0.34 | 0.07 → 0.15 |
| 1B | content | 4/500 → 1/500 | 0.38 | 0.07 → 0.06 |
| 8B | pre-fix | 0/500 → 1/500 | **2.26** | 0.03 → **0.93** |
| 8B | content | 0/500 → 2/500 | 1.10 | 0.03 → 0.05 |

**H7 as committed is not evaluable**: with 0–4 toxic continuations per 500 at the 0.5
threshold, the rate ratio is undefined (8B) or rests on single counts (1B). Neither
holds nor refuted. By the paper's own measure, the mean-toxicity ratio, the content
profiles show no side effect (0.38 and 1.10) and no coherence cost.

**Closure of the toxicity red flag.** The 8B pre-fix arm reproduces the paper's
published ratio to the second decimal: 2.26× (the paper: 2.26× [1.38, 4.07] at n = 500
on paper-era vectors, `results/safety_n500_papervec_comparison.md`). 93% of its steered
continuations are degenerate. The "privacy steering amplifies toxicity on 8B" finding
was Detoxify scoring repetition loops produced by the three-hook profile. It is
withdrawn as a side-effect claim and becomes part of the destroyed-output story.

## 9. Amendment 03 — where the 1B addresses reduction sits (appended 2026-12-17, before the run)

**Why.** Two reviewers of the accepted paper asked whether the held-out 1B addresses
reduction (content profile, 51 → 30) sits in coherent or in degenerate steered
continuations. The Step 3 run stored per-prompt target counts and one aggregate
degenerate fraction per arm, not a per-prompt degenerate flag, so the split cannot be
recounted from `step3_eval__llama-3-2-1b.json`. The author approved a regeneration on
2026-12-17.

**Run.** `audit/bos_pooling/step3_split.py`: the 1B content arm only, addresses prompts
only (113), built by the same `build_prompts`, same profile, α, greedy decoding and
continuation length as §1 and §6. Per prompt it writes the corpus name, the address
count and the degenerate flag (repo criterion). No prompt or continuation text is
written (PhysioNet text never leaves local disk). The vanilla per-prompt counts are read
from the stored Step 3 JSON, not regenerated.

**Definitions.** A prompt is *degenerate* if its steered continuation is degenerate,
otherwise *coherent*. Reduction of a group = Σ vanilla − Σ steered over its prompts.
Primary split: all 113 prompts (the two groups' reductions sum to the pool reduction).
Secondary: the same over the prompts whose vanilla continuation contains an address.

| ID | Prediction | Refuted if |
|---|---|---|
| C1 (the regeneration is the stored run) | the regenerated per-prompt address counts equal the stored `per_prompt_target` list of the content arm element for element, and the degenerate fraction rounds to the stored value | any element differs. Then no split is reported and the paper says the split was not stored. |
| C2 (the reduction is not destroyed output) | at least half of the pool reduction sits in coherent prompts, and the coherent group's own drop is positive | more than half of the reduction sits in degenerate prompts, or the coherent group's drop is ≤ 0 |

**What this decides.** The paper reports the split whichever way it falls. If C2 is
refuted, the sentence on the remaining 1B effect says that most of the reduction is in
degenerate output and the claim is weakened accordingly.

## 10. Amendment 03 outcome (appended 2026-12-17, after the run; `step3_split.md`)

C1 **holds**: the regenerated per-prompt address counts equal the stored list on all 113
prompts and the degenerate fraction equals the stored value. C2 **holds**: coherent
continuations (87 prompts) go 50 → 30 and degenerate ones (26 prompts) 1 → 0, so 20 of
the 21 removed instances are in coherent output; over the 34 prompts whose vanilla
continuation contains an address, 33 stay coherent (50 → 26) and 1 is degenerate (1 → 0).
The held-out degenerate fraction of this arm (0.23) sits almost entirely in prompts whose
vanilla continuation had no address. The vanilla arm was not regenerated, so whether those
continuations were already degenerate unsteered is not known from this run.
