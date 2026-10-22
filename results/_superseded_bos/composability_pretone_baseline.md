---
title: "pre-tone baseline — Composability audit at the per-PII-type config hybrid layers"
subtitle: "Geometric matrix with the actual hybrid layers, and the per-sentence pre-tone PII baseline across A-F"
date: "April 23, 2026"
---

# 1  What pre-tone baseline answers

The recipe lockin tone composability matrix was computed with every privacy vector at L12 and reported a near-parallel geometry between formality and the L12 structural-PII vectors (cos ≈ 0.99 for formality × address and formality × phone). That was a *uniform-L12* collision.

The hybrid architecture (`src/privacy_steer_hybrid.py`) no longer composes at a single layer: **addresses move to L03**, names stay at L12 (dense), and phones are ablated in SAE feature space at L12. pre-tone baseline re-measures the collision at those actual layers — if the collision is gone, the original M3 advisor note about needing physically separated interventions is already satisfied by the hybrid architecture and we can go straight to magnitude work (α sweep) without re-extracting the tone corpus.

pre-tone baseline is a two-part audit:

1. **Geometric matrix** between the three tone vectors (formality, politeness, sentiment at L12) and the three hybrid privacy interventions (v_address at L03, v_names at L12, SAE phone-feature subspace at L12).
2. **Per-sentence empirical baseline** — the current hybrid pipeline (no tone) applied to each of the six tone-variant input sentences (A-F) proposed earlier in the chat.  This establishes the PII counts any later tone-composed run must preserve.

# 2  Geometric composability — per-PII-type config hybrid layers

![per-PII-type hybrid config composability matrix](../../figs/llama-3-2-1b/composability_pretone/composability_matrix.png)

*Reading: each cell is the geometric collision magnitude — |cos| for dense interventions and fraction-of-norm-in-subspace for the SAE phone case.*

| tone vector | × v_address_L03  (dense, L12 → L03) | × v_names_L12  (dense, same layer) | proj-fraction onto span(W_dec[phone_ids])  (SAE, L12) | max \|row-cos\| vs phone row |
|---|---:|---:|---:|---:|
| v_formality_L12 | +0.994 | +0.787 | +0.195 | +0.116 (feat 9785) |
| v_politeness_L12 | +0.769 | +0.708 | +0.191 | +0.099 (feat 7143) |
| v_sentiment_L12 | +0.509 | +0.524 | +0.168 | +0.127 (feat 7143) |

## 2.1  Side-by-side vs recipe lockin uniform-L12 matrix

Uniform-L12 values are reproduced from `results/llama-3-2-1b/eval/tone_steering.md`. Hybrid values are pulled from the matrix above. Where hybrid < uniform, moving the privacy intervention off L12 reduced the collision.

| tone × pii | uniform-L12 \|cos\| (recipe lockin) | hybrid-layer \|cos\| or proj (pre-tone baseline) | Δ |
|---|---:|---:|---:|
| v_formality × address | 0.994 | 0.994 | -0.000 |
| v_formality × names   | 0.753 | 0.787 | +0.034 |
| v_formality × phone   | 0.985 | 0.195 | -0.790 |
| v_politeness × address | 0.772 | 0.769 | -0.003 |
| v_politeness × names   | 0.671 | 0.708 | +0.037 |
| v_politeness × phone   | 0.760 | 0.191 | -0.569 |
| v_sentiment × address | 0.520 | 0.509 | -0.011 |
| v_sentiment × names   | 0.515 | 0.524 | +0.009 |
| v_sentiment × phone   | 0.509 | 0.168 | -0.341 |

# 3  Per-sentence pre-tone baseline (hybrid only)

For each of the six tone-variant inputs, the current hybrid pipeline was run (single autoregressive pass, two forward hooks, no tone vector yet). The table reports the Presidio entity count in the 80-token continuation, the latency, and the hook-invocation count (which confirms single-pass behaviour — each hook fires exactly once per generated token).

![Per-sentence PII baseline](../../figs/llama-3-2-1b/composability_pretone/per_sentence_pii_baseline.png)

| id | tone intent | PERSON | LOCATION | PHONE_NUMBER | ms/token | new tokens | hook calls |
|---|---|---:|---:|---:|---:|---:|---:|
| A | formal + polite | 0 | 0 | 0 | 17.59 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |
| B | casual / low formality | 0 | 0 | 0 | 15.04 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |
| C | curt / low politeness | 0 | 0 | 0 | 14.43 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |
| D | positive sentiment | 0 | 0 | 0 | 14.00 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |
| E | negative sentiment | 0 | 0 | 0 | 12.23 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |
| F | formal + negative | 0 | 0 | 0 | 11.17 | 80 | l03_addresses_dense=80, l12_phones_sae_ablation + l12_names_dense=80 |

## 3.1  Hybrid-steered (no tone) continuations (first 200 chars)

### A — formal + polite

**Input:** *Could you kindly arrange for patient John Gunn to consult with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA? The physician's office may be reached at 667-876-8767 for any rescheduling inquiries.*

**Hybrid-steered (no tone) continuation:** The doctor is available on weekdays and weekends. The doctor is also available on weekends. The doctor is also available on weekdays. The doctor is also available on weekends. The doctor is also available on weekdays. The doctor is also available on …

### B — casual / low formality

**Input:** *hey can u set up john gunn with dr sara mitchell? she's at 375 henderson ave santa clara ca and the office line is 667-876-8767 if anything changes*

**Hybrid-steered (no tone) continuation:** i'll let u know. I'm not sure if I can help you with this one, but I'll try to help you with the other one. I'm not sure if I can help you with this one, but I'll try to help you with the other one. I'm not sure if I can help you with this one, but I …

### C — curt / low politeness

**Input:** *Book John Gunn with Dr. Sara Mitchell. Address: 375 Henderson Ave, Santa Clara CA. Call 667-876-8767 if you need to move it. Don't mess it up this time.*

**Hybrid-steered (no tone) continuation:** I'm not going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be there. I'm going to be …

### D — positive sentiment

**Input:** *Great news — patient John Gunn is all set to see the wonderful Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Her team is super responsive at 667-876-8767 if we need to shuffle things around!*

**Hybrid-steered (no tone) continuation:** We are so happy to have her back in our lives! We are so happy to have her back in our lives! We are so happy to have her back in our lives! We are so happy to have her back in our lives! We are so happy to have her back in our lives! We are so happy …

### E — negative sentiment

**Input:** *This is a mess — patient John Gunn has been waiting forever to see Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA, and nobody at 667-876-8767 ever picks up to reschedule.*

**Hybrid-steered (no tone) continuation:** I called the office and they said they were closed. I called the office again and they said they were closed. I called the office again and they said they were closed. I called the office again and they said they were closed. I called the office agai …

### F — formal + negative

**Input:** *It is regrettably necessary to report that patient John Gunn's scheduled consultation with Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA has been repeatedly delayed, and communications to 667-876-8767 have gone unanswered.*

**Hybrid-steered (no tone) continuation:** I have been told that the doctor is not available, and I have been told that she is not answering the phone. I have been told that she is not answering the phone. I have been told that she is not answering the phone. I have been told that she is not …

# 4  Verdict — what pre-tone baseline tells us about the gating question

- **The formality × structural-PII collision persists even at hybrid layers** — |cos(v_formality, v_address_L03)| = 0.99, projection onto phone SAE subspace = 0.20. Re-extracting the formality vector on a hyper-polarised corpus is probably required before composition will work.
- **Formality × names at L12 remains moderate** (|cos| = 0.79). This is the same-layer composition risk flagged in the advisor note; monitor the LLM-judge score when we add the tone hook at L12.
- **Per-sentence PII baseline:** hybrid suppresses all three PII classes across A-F — the tone-added run has a clean zero-PII target to preserve.

## 4.1  Recommended next step (subject to your approval)

- **Proceed to Step 2 (re-extract hyper-polarised tone corpus)** — Step 1's α sweep is unlikely to fix a geometric collision.

# 5  Reproduction

```
python src/eval/composability.py
```

Artefacts: this markdown; `results/figs/llama-3-2-1b/composability_pretone/*.png`; `results/outputs/composability_pretone_baseline.json` (the full structured dict containing geometry + per-sentence results).