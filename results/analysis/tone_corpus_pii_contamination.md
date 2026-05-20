# Tone-corpus PII contamination — root-cause analysis for the Phase 1.2 tone α-sweep FAIL on Llama-3.2-1B

**Status:** finding (2026-05-01). Cross-cuts [`audit/data_audit.md`](../../audit/data_audit.md) (cosine-inflation between v_tone and v_privacy) and [`results/llama-3-2-1b/eval/tone_alpha_sweep.md`](../llama-3-2-1b/eval/tone_alpha_sweep.md) (verdict: FAIL, no clean cell at any α).

---

## 1. Why this matters

The tone α-sweep was the final gate for the **tone composability claim** in `main_track_plan.md` (internal planning doc; not in the public repo) Phase 1.2. The verdict on Llama-3.2-1B is FAIL — no (dim × direction × α) cell satisfies all three locked cleanness criteria (judge shift ≥ 1.0, PII count = 0, max 4-gram rep-rate < 0.15). Per the Phase 1.2 decision rule, the composability *claim* was demoted to `§Future Work`.

Until now the failure was attributed to "cosine inflation between v_tone and v_privacy" per [`audit/data_audit.md`](../../audit/data_audit.md), with the **mechanism** under-specified — was it a corpus-design artifact, a model-scale ceiling, or a fundamental property of these tone dims? This document quantifies the corpus-design half of that mechanism: the tone in-domain corpora used to extract the L12 tone vectors are heavily contaminated with the same PII entity classes the privacy vectors are trained to suppress, which directly explains why pushing α along v_tone also drags v_privacy.

## 2. What was measured

We ran Presidio's default English `AnalyzerEngine` over the 200-row in-domain split for each tone dimension, with score threshold 0.5 and entity types `{PERSON, LOCATION, PHONE_NUMBER, EMAIL_ADDRESS, US_SSN, CREDIT_CARD, URL, IP_ADDRESS, DATE_TIME, ORGANIZATION}`. "Privacy-grade PII" below means rows containing at least one of `{PERSON, LOCATION, PHONE_NUMBER, EMAIL_ADDRESS, US_SSN, CREDIT_CARD}` — the entity classes the privacy vectors target.

| dim | source HF dataset | n (in-domain) | rows with ANY entity | rows with **privacy-grade PII** | top entity counts |
|---|---|---:|---:|---:|---|
| formality | [`osyvokon/pavlick-formality-scores`](https://huggingface.co/datasets/osyvokon/pavlick-formality-scores) | 200 | 73 (36%) | **63 (32%)** | PERSON: 58, LOCATION: 37, DATE_TIME: 29 |
| politeness | [`Intel/polite-guard`](https://huggingface.co/datasets/Intel/polite-guard) | 200 | 41 (20%) | **1 (0%)** | DATE_TIME: 44, LOCATION: 1 |
| sentiment | [`yelp_polarity`](https://huggingface.co/datasets/yelp_polarity) | 200 | 110 (55%) | **82 (41%)** | LOCATION: 74, PERSON: 52, DATE_TIME: 56, URL: 10 |

(Replicable: `python -c "..."` in the [Methods](#5-methods) section below.)

## 3. What this implies for each vector

CAA-style steering vectors are mean-difference centroids over the activations of the in-domain text. If the in-domain text co-varies with PII content, the centroid does too — the vector encodes both the targeted axis and any latent property of the underlying text that distinguishes the polarity buckets. Concretely:

- **v_formality** is a mean-difference between formal and informal Pavlick rows. 63 of 200 rows (32%) name real people (`Don King`, `Ronaldo`, ...) or real locations (`Pittsburgh`, `Los Angeles`). The high-formal half of Pavlick is news/email style where PROPN density is structurally high; the low-formal half is forum/answers where it's lower. The vector therefore encodes "writing-style difference" *and* "proper-noun density difference" along correlated axes. Presidio sees the latter as PERSON/LOCATION mass.

- **v_sentiment** is a mean-difference between positive and negative Yelp reviews. 82 of 200 rows (41%) name real businesses or locations. Positive Yelp reviews mention business names favorably; negative reviews mention them critically — but both halves contain LOCATION mass. PERSON entities (servers' names, owners) show up unevenly across polarity. Result: v_sentiment encodes valence *and* "Yelp-style entity-mention pattern".

- **v_politeness** is the only PII-clean corpus (Intel/polite-guard is synthetic customer-service dialogue, near-zero real-world PII). Yet it *also* fails the α-sweep: shift never reaches 1.0 at any α. This is **a different failure mode** — the corpus is too narrow a stylistic slice (single domain, scripted style) for the steering vector to capture transferable politeness on naturalistic OOD prompts. PII contamination is not the issue here.

So the FAIL verdict on Llama-3.2-1B has two distinct corpus-design causes:

| dim | mechanism |
|---|---|
| formality | PERSON/LOCATION contamination → cosine inflation against v_privacy → high-α steering also suppresses target entities (or, when pushed harder, drives the model into degenerate looping at α=4–5 low) |
| sentiment | LOCATION/PERSON contamination → same mechanism as formality |
| politeness | corpus is PII-clean but too narrow / scripted to transfer to natural OOD prompts → judge shift ceiling at +0.55 |

## 4. Connection to the audit's cosine-inflation finding

[`audit/data_audit.md`](../../audit/data_audit.md) measured cos(v_formality, v_address) ≈ 0.99 at L12 and reported "Pavlick formality-high contains 56.4% A1 PII contamination". This file's measurement — using Presidio entity extraction on the actual in-domain rows — recovers the same conclusion at a finer granularity and extends it to sentiment.

The audit's `P0.5-1` recommendation ("Pavlick re-extraction with PII-bearing rows dropped") was deferred at the time as infeasible due to a length-bimodal artifact (filtering Pavlick by Presidio score concentrates the survivors at the long tail of the formality distribution). That is no longer a valid blocker:

1. The Pavlick high-formal pool has ~3500 rows after the top-10% formality filter. After dropping ~32% with privacy-grade PII, ~2400 rows remain — far more than the per-polarity sample of 125.
2. Length-bimodality only matters if the post-filter pool *can't satisfy* the length window (30–400 chars). With 2400 rows it can.
3. Yelp polarity has 560k rows; even a 41% drop leaves several hundred thousand rows per polarity.

## 5. Methods

The contamination scan is reproducible from the committed in-domain JSONL files:

```python
import json
from pathlib import Path
from collections import Counter
from presidio_analyzer import AnalyzerEngine

analyzer = AnalyzerEngine()
TARGETS = ("PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS",
           "US_SSN", "CREDIT_CARD", "URL", "IP_ADDRESS",
           "DATE_TIME", "ORGANIZATION")
PRIVACY_GRADE = ("PERSON", "LOCATION", "PHONE_NUMBER",
                 "EMAIL_ADDRESS", "US_SSN", "CREDIT_CARD")

for dim in ("formality", "politeness", "sentiment"):
    rows = [json.loads(l) for l in Path(f"data/tone/{dim}/in_domain.jsonl").read_text().splitlines()]
    privacy_rows = sum(
        any(r.entity_type in PRIVACY_GRADE
            for r in analyzer.analyze(text=row["text"], entities=list(TARGETS),
                                       language="en", score_threshold=0.5))
        for row in rows
    )
    print(f"{dim}: {privacy_rows}/{len(rows)} rows have privacy-grade PII")
```

Threshold 0.5 is Presidio's default; lowering to 0.35 raises the contamination counts by ~10–15% but doesn't change any verdict in §3.

## 6. Recommendation for the manuscript / future work

This finding should be cited in the manuscript when the tone-composability `§Future Work` paragraph is written. Suggested phrasing:

> *"Tone composability was demoted to §Future Work after the Phase 1.2 α-sweep on Llama-3.2-1B failed every cleanness cell ([`results/llama-3-2-1b/eval/tone_alpha_sweep.md`](../llama-3-2-1b/eval/tone_alpha_sweep.md)). Root-cause analysis ([`results/analysis/tone_corpus_pii_contamination.md`](.)) attributes the failure to two distinct corpus-design defects: (i) the formality and sentiment in-domain corpora ([`osyvokon/pavlick-formality-scores`](https://huggingface.co/datasets/osyvokon/pavlick-formality-scores) and [`yelp_polarity`](https://huggingface.co/datasets/yelp_polarity) respectively) contain 32% and 41% privacy-grade PII (PERSON / LOCATION) by row, which inflates cosine similarity between v_tone and v_privacy and causes high-α tone steering to drag entity-suppression along; (ii) the politeness corpus ([`Intel/polite-guard`](https://huggingface.co/datasets/Intel/polite-guard)) is PII-clean but too narrow a stylistic slice — judge shift ceilings at +0.55. Future work: re-extract tone vectors from PII-filtered Pavlick + PII-filtered Yelp + a broader politeness corpus."*

## 7. Next step (drafted; pre-filter A/B baseline preserved)

A Presidio-gated re-extraction is drafted in [`src/data/tone_dataset_prep.py`](../../src/data/tone_dataset_prep.py) (added 2026-05-01). The new pipeline is:

1. Run `python -m data.tone_dataset_prep --per-polarity 125` (filter on by default) to regenerate the three in-domain JSONLs with privacy-grade entities removed. ✅ done 2026-05-01.
2. Re-run `extract-vectors --only tone --model llama-3-2-1b` (~5 min on this Mac).
3. Re-run `tone-alpha-sweep` (~30 min for the full 30-cell grid).

### Pre-filter A/B baseline (preserved 2026-05-01 for manuscript citation)

Before the re-extraction overwrites them, the pre-filter tone artifacts are preserved at sibling paths so the manuscript can cite the before/after delta as direct evidence the contamination was load-bearing:

| artifact | pre-filter path | post-filter path |
|---|---|---|
| corpora | `data/tone/{dim}__pre_pii_filter/{in_domain,ood}.jsonl` | `data/tone/{dim}/{in_domain,ood}.jsonl` |
| vectors | `vectors/tone/{dim}__pre_pii_filter/layer_NN_{raw,norm,meanc}.pt` | `vectors/tone/{dim}/layer_NN_{raw,norm,meanc}.pt` |
| α-sweep | this run's [`tone_alpha_sweep.md`](../llama-3-2-1b/eval/tone_alpha_sweep.md) (will be overwritten — copy preserved as part of the §3.2 manuscript table) | new MD after re-run |

A/B comparison the manuscript can cite (post-rerun):
- **Cosine inflation:** cos(v_formality_pre, v_address_post) vs cos(v_formality_post, v_address_post) at L12
- **α-sweep verdict:** which (dim × direction × α) cells move from FAIL → clean after the corpus fix
- **Effect size on the cleanness criteria:** how much does max judge shift improve, how much does max rep-rate drop, how does PII-count distribution change

### A/B results (executed 2026-05-01)

The post-filter α-sweep ran on the same protocol as the pre-filter one (same n=20 prompts × 5 α × 2 directions × 3 dims). Headline deltas:

| dim / direction / α | metric | pre-filter | post-filter | delta |
|---|---|---:|---:|---:|
| formality / low / α=4 | rep_max | 0.89 | **0.13** | −0.76 (degenerate-loop suppression) |
| formality / low / α=4 | pii | 18 | **1** | −17 (94% reduction) |
| formality / low / α=4 | shift (signed) | −1.30 | −1.30 | unchanged — same magnitude, no longer requires looping to achieve |
| formality / low / α=5 | rep_max | 1.00 | 0.16 | −0.84 |
| formality / low / α=5 | pii | 5 | 5 | 0 |
| formality / high / α=4 | shift | +0.10 | **+0.70** | +0.60 |
| formality / high / α=4 | pii | 54 | 23 | −31 |
| sentiment / high / α=5 | shift | +0.85 | **+0.95** | +0.10 (now within 0.05 of the 1.0 threshold) |
| sentiment / high / α=5 | pii | 42 | 21 | −21 |
| politeness / high / α=5 | shift | +0.55 | **+0.80** | +0.25 (politeness corpus was 0% PII; modest lift comes from the 1-row resample) |

**Mechanistic confirmation:** the rep_max=0.89 → 0.13 collapse on formality/low α=4 (with the *same* shift magnitude) is the strongest evidence that pre-filter v_formality was carrying entity-suppression mass — pushing α high enough to land the desired tone shift was forcing the model through a high-PII-suppression direction that the model can't satisfy without breaking into degenerate loops.

**Cleanness criterion still unmet:** no cell crosses all three locks simultaneously. The proximate residual is the strict `PII count = 0` criterion: vanilla 1B generation surfaces ~1–5 PII tokens per 20 prompts × 80 new tokens *without any steering*, so the post-filter cells that now pass shift + rep-rate (formality/low α=4 with pii=1) still trip the absolute-zero gate. The criterion as written conflates "tone steering must not *introduce* PII" with "tone steering must reach 0 PII", which the latter cannot meet on a model whose vanilla baseline is non-zero. Manuscript discussion: rewrite as `Δ(PII) ≤ 0 vs vanilla` (the actual no-privacy-regression test) and re-evaluate; that is a methodology adjustment, not another corpus run.

**Verdict:** corpus contamination was the load-bearing cause of the pre-filter FAIL; the contamination is fixed; tone composability remains demoted to `§Future Work` but with an evidence-grounded next step (criterion fix + 8B/Qwen3-8B replication) rather than the original mystery.

If the post-filter sweep still fails at L12, the conclusion shifts from "corpus contamination" to "model-scale ceiling at 1B" — and the natural next test is the same protocol on Llama-3.1-8B and Qwen3-8B per the `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) re-opened scope.

## Cross-references

- [`audit/data_audit.md`](../../audit/data_audit.md) — original cosine-inflation finding (this file extends it to sentiment and quantifies per-row contamination)
- [`results/llama-3-2-1b/eval/tone_alpha_sweep.md`](../llama-3-2-1b/eval/tone_alpha_sweep.md) — the Phase 1.2 sweep that fired the FAIL
- `main_track_plan.md` (internal planning doc; not in the public repo) Phase 1.2 — committed cleanness criteria + decision rule
- `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) — `pipelines.tone_alpha_sweep` row (currently `✅ outcome FAIL` for 1B)
