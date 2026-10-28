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
