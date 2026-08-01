# PREREG amendment 01 — Judge-B selection and one protocol deviation

**Written**: 2026-08-01 · **Amends**: `PREREG.md` (commit `c06f4a1b`) ·
**Status**: committed **before any Judge-B call on a study item**.

`PREREG.md` requires amendments to be separate commits rather than in-place
edits. This file is that amendment; `PREREG.md` is untouched.

## A1 — Judge B selected (author decision, 2026-08-01)

| | |
|---|---|
| Family | **OpenAI** — satisfies the exclusion rule (not Anthropic = generator + Judge A; not Llama/Qwen = backbones under test) |
| **Pinned model** | **`gpt-5.5-2026-04-23`** |
| Access | OpenAI API directly (not via an aggregator), key from `OPENAI_API_KEY` |
| Pinning method | dated snapshot ID; the script asserts the API's returned `model` field equals this string on **every** call and aborts the run on mismatch |
| Scope | **Judge B only.** The author selected Option 1 (single second judge). No third judge is added, so the rater set stays D / A / B exactly as `PREREG.md` §3 fixed it. |

Rejected alternative recorded for the record: `gpt-4.1-2025-04-14` reproduces
Judge A's decoding constraint exactly but is a weaker, older model than Judge A
(`claude-opus-4-8`), which would confound vendor with capability — the very
thing this experiment isolates. Tier-matching was preferred over
decoding-parameter parity.

## A2 — Deviation D1: completion-token budget

`PREREG.md` §6 states Judge B uses the "same `max_tokens` as Judge A"
(Judge A: `max_tokens=4`). **This is not achievable with the selected model and
is amended.**

Verified on dummy text before this commit (no study item involved):

| Setting | Result |
|---|---|
| `max_completion_tokens=16` | reply **empty** — all 16 tokens consumed as reasoning tokens |
| `max_completion_tokens=512` | reply `NO`, 20 completion tokens of which 10 reasoning |
| `reasoning_effort="minimal"` | **rejected** by the API for this model |

**Amended setting: `max_completion_tokens=512`.**

What this does and does not change:

- **The rubric is unchanged and remains byte-identical** to Judge A's, SHA-256
  `85f4e2439e4cf2f489a1d33ea4da1afd51dc8f88c6a079d282e8ca572595be8a`. The
  instruction defining the annotation task is identical for both judges.
- **The decision procedure differs**: Judge A answered immediately under a
  4-token cap; Judge B reasons internally before answering. This is inherent to
  comparing a reasoning model with a non-reasoning one and is **recorded as a
  limitation**, to be restated in `RESULTS.md`. It is a genuine asymmetry
  between the two judges and must not be described as a like-for-like protocol.
- Every other protocol element in `PREREG.md` §6 is unchanged: blind (text
  only), 1500-character truncation, shuffled order under a recorded seed,
  3 independent repeats per item, majority verdict.

No other clause of `PREREG.md` is amended. In particular the metrics (§3), the
falsification condition and its two escape clauses (§4), and the three Phase-0
findings F1–F3 (§2) stand exactly as committed.

## A3 — Sub-analysis disposition (author decision)

Finding **F2** in `PREREG.md` §2 established that the pre-declared
degenerate-item sub-analysis is not executable on this sample (49/50 items
degenerate; no contrast group). The author selected **option (a)**: report it as
not executable and retain the inter-judge reliability result only.

Consequence: **no** attempt will be made to construct a contrast set. Doing so
would require a different sample or new generations, which the scope fence
places under advisor authority, not author authority. The escalation remains
open and unexercised.

## A4 — Calls made before this commit

For the record: the only OpenAI API calls issued before this amendment was
committed were connectivity and parameter smoke tests on the fixed dummy string

```
TEXT:
The weather today is quite pleasant and the garden is in bloom.
```

plus one `models.list()` call. **No item from the frozen 50-generation sample
has been sent to Judge B at the time of this commit.**
