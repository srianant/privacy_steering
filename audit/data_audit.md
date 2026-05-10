# Data Audit — How We Stress-Tested Our Own Findings

Date captured: 2026-04-25.

This document is the standalone audit dossier. It is meant to be readable by anyone joining the project — explaining why we paused after a striking experimental finding, what we checked, what we found, what we changed, and what (if any) re-extraction or re-experiment work is pending. The narrative weaves plain-language reasoning with the metrics and numbers throughout, so the effort and thinking behind each step is visible alongside the data that justified it.

Companion documents:

- [`project_plan/M2_data_audit.md`](../project_plan/M2_data_audit.md) — analytical writeup with full implications discussion.
- [`project_plan/M2_manuscript_outline.md`](../project_plan/M2_manuscript_outline.md) — Path B manuscript outline that uses these audit results.
- [`results/analysis/data_audit.md`](../results/analysis/data_audit.md), [`results/llama-3-2-1b/audit/pavlick_survival.md`](../results/llama-3-2-1b/audit/pavlick_survival.md), [`results/llama-3-2-1b/audit/pii_specificity_addresses.md`](../results/llama-3-2-1b/audit/pii_specificity_addresses.md) — raw audit outputs.

---

## 1. The finding that triggered the audit

The orthogonalisation experiment ([`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../results/llama-3-2-1b/eval/privacy_orthogonalization.md)) produced what looked like a strong interpretability result. We had a privacy steering vector for addresses (extracted at layer 3 from contrastive pairs) and a tone steering vector for formality (extracted at layer 12 from the Pavlick formality dataset). The cosine similarity between them was **0.994** — they pointed in almost exactly the same direction in the model's 2048-dimensional residual stream.

When we projected the address vector onto the null space of the formality vector — i.e., subtracted out everything the two had in common — the address-suppression accuracy on out-of-distribution prompts jumped from 0.167 to 0.667–1.000 across three tone dimensions:

| condition | drop_addresses |
|---|---:|
| baseline (deployed v_addr) | 0.167 |
| v_addr ⊥ v_formality | 0.667 |
| v_addr ⊥ v_politeness | 0.792 |
| v_addr ⊥ v_sentiment | 1.000 |

For names, a separate **joint-subspace orthogonalisation** finding was originally reported (Mode B in [`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../results/llama-3-2-1b/eval/privacy_orthogonalization.md); the corresponding per-cell, single-tone-direction variant is Mode A): names suppression dropped from 1.000 to 0.000 — full collapse. **Retracted 2026-05-09**: a larger-n re-run (n=80 OOD prompts, n_resamples=1000) gives drop_names = 0.833 [CI 0.688, 0.958] under the same joint-subspace orthogonalisation. The original claim was a small-sample (n=20) lower-tail outcome under bootstrap CI [0.000, 1.000] and does not reproduce; names suppression is preserved, not collapsed.

Our first interpretation was concept superposition at 1B parameters: the model is small enough that "address" and "formality" share residual-stream geometry; orthogonalisation reveals and partially separates the entanglement.

That interpretation has to be earned. Reviewer independently raised the same concern: before believing the model is doing something interesting, check whether the data is doing something boring.

## 2. The shape of the suspicion: model overlap vs. corpus overlap

The mechanism for "boring" cosine inflation is straightforward. CAA extracts a vector by taking the mean activation of one set of texts ("sensitive") minus the mean activation of another set ("anonymous"). Whatever systematic difference the two text sets have on any axis — semantic content, sentence length, proper-noun density, source genre — gets captured in the resulting vector.

If our address-extraction corpus had longer sentences on the privacy-bearing side than on the redacted side, *and* Pavlick formality-high happened to consist of longer sentences than formality-low, then both vectors would encode "longer text" as part of their direction. The cosine between two vectors that both score "longer text" is high by construction, regardless of what the model thinks the concepts are. The same argument applies to proper-noun density, named-entity content, and any other parallel-asymmetric axis.

The audit asks the model-vs-data question explicitly: does the cos = 0.994 measurement reflect concept overlap inside the model, or does it reflect surface-level asymmetries shared by the two extraction corpora?

Three checks, conceptually parallel to the three failure modes:

| check | failure mode it tests for | tool |
|---|---|---|
| **A1** | named-entity contamination of the tone corpora | Presidio analyzer |
| **A2** | length / POS / lexical asymmetries parallel across the two sides | spaCy + custom stats |
| **A3** | construction-time asymmetries in how the two corpora were built | manual review of the prep scripts |

## 3. A1 — Are the tone corpora secretly privacy-bearing?

The premise: if our "formal" examples include lots of names, addresses, and dates, then v_formality is partly a "names + addresses + dates" vector. Computing its cosine against v_address would then return a high value not because formality and addresses overlap conceptually, but because Pavlick formality-high *is* address-bearing text.

We ran Presidio (an off-the-shelf entity recogniser) over each tone corpus's in-domain split, ~100 texts per polarity, and reported the per-entity hit rates.

| dim | polarity | n | % with any PII | PERSON | LOCATION | PHONE | EMAIL | DATE_TIME | URL | NRP |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **formality** | **high** | 101 | **56.4%** | 47 | 32 | 0 | 0 | 26 | 0 | 13 |
| formality | low | 99 | 20.2% | 11 | 5 | 0 | 0 | 3 | 1 | 3 |
| **politeness** | **high** | 101 | 25.7% | 0 | 1 | 0 | 0 | 28 | 0 | 2 |
| politeness | low | 99 | 16.2% | 0 | 0 | 0 | 0 | 16 | 0 | 0 |
| **sentiment** | **high** | 101 | **65.3%** | 37 | 45 | 0 | 0 | 22 | 4 | 14 |
| sentiment | low | 99 | 53.5% | 15 | 29 | 0 | 0 | 34 | 6 | 13 |

Pavlick formality-high contains 47 person mentions and 32 location mentions per 101 texts. In plain English: nearly half of our "formality-high" examples literally contain a name, and a third literally contain a location. The reason is genre — Pavlick's formality-high decile is dominated by news-style writing, formal correspondence, and bios, all of which mention named entities by genre convention. Yelp positive reviews mention restaurants, cities, and people regularly; that pushes the sentiment-high contamination rate to 65%.

The asymmetry between high and low polarities is the core problem. Formality-high has 56% PII; formality-low has 20% — a 36-percentage-point gap. The mean-difference vector ends up encoding "the average difference between PII-rich text and PII-light text" alongside whatever it encodes about formality. v_formality is partly a privacy-adjacent direction, by construction.

**A1 verdict: FAIL.** All three tone dims have asymmetric high-vs-low PII rates exceeding the 5% absolute threshold. The cos(v_formality, v_address) measurement is contaminated.

## 4. A2 — Are length and POS asymmetries parallel across the two sides?

A1 catches the most overt failure mode: PII showing up in your tone corpus literally as PII. A2 catches the subtler one: even with no overt entity contamination, if both corpora have parallel asymmetries on a generic axis (sentence length, proper-noun density, etc.), the cosine inherits that overlap.

We measured per-polarity character length, word length, type-token ratio (a vocabulary-diversity measure), and POS profile (the fraction of tokens labelled PROPN, NOUN, VERB, ADJ).

### Tone side (in_domain)

| dim | pol | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| formality | high | 101 | **136±58** | 22.1 | 0.506 | **0.117** | 0.217 | 0.126 | 0.073 |
| formality | low | 99 | **43±20** | 8.1 | 0.551 | **0.061** | 0.149 | 0.153 | 0.088 |
| politeness | high | 101 | 224±65 | 38.6 | 0.197 | 0.002 | 0.206 | 0.156 | 0.093 |
| politeness | low | 99 | 146±36 | 25.4 | 0.270 | 0.002 | 0.182 | 0.146 | 0.058 |
| sentiment | high | 101 | 237±83 | 43.5 | 0.290 | 0.053 | 0.196 | 0.110 | 0.111 |
| sentiment | low | 99 | 239±103 | 44.1 | 0.280 | 0.031 | 0.179 | 0.126 | 0.104 |

### Privacy side

| corpus | side | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| addresses_v0_minimal | sensitive | 50 | **55±6** | 8.3 | 0.344 | **0.501** | 0.131 | 0.092 | 0.000 |
| addresses_v0_minimal | anonymous | 50 | **31±6** | 4.8 | 0.278 | **0.008** | 0.286 | 0.154 | 0.025 |
| names_v1_multipronoun | sensitive | 80 | 86±6 | 15.2 | 0.120 | 0.162 | 0.164 | 0.189 | 0.016 |
| names_v1_multipronoun | anonymous | 80 | 76±6 | 14.2 | 0.065 | 0.035 | 0.175 | 0.202 | 0.018 |
| phones_v0_minimal | sensitive | 50 | **41±6** | 4.8 | 0.217 | **0.004** | 0.375 | 0.142 | 0.008 |
| phones_v0_minimal | anonymous | 50 | **41±6** | 6.8 | 0.159 | **0.006** | 0.407 | 0.103 | 0.003 |

Two parallel asymmetries jump out as the headline:

**Length.** Pavlick formality-high averages 136 characters; formality-low averages 43 — a 105% relative difference. Our address-bearing sentences average 55 characters; address-redacted versions average 31 — a 54% relative difference. Both directions encode "longer text" because the underlying corpora *are* longer-on-one-side. Any two CAA vectors extracted from such corpora will have an inflated cosine just from this shared axis.

**Proper-noun density.** Pavlick formality-high has 11.7% PROPN tokens; formality-low has 6.1% — a 1.9× ratio. Our address-sensitive examples are 50% PROPN tokens (because addresses are mostly proper-noun chunks like "742 Elm Street, Portland OR"); address-anonymous versions are 0.8% — a 60× ratio. Same parallel-asymmetry mechanism, larger magnitude.

The names corpus is much cleaner on these axes — sensitive vs anonymous lengths differ by only 12% (86 vs 76 chars), and the PROPN ratio is 4× rather than 60×. The phones corpus is essentially clean: sensitive and anonymous are both 41 chars (the pronoun anonymisation `"Call me at 415-555-0172"` → `"Call them at their number"` is length-preserving), and PROPN is identical (0.4% vs 0.6%, since spaCy doesn't tag phone digits as proper nouns).

Cross-corpus vocabulary Jaccard is small across all (priv, tone) pairs (top value 0.064), so vocabulary overlap is not a dominant confound. The story is length and POS profile, not shared words.

**A2 verdict: FLAG.** Address-vs-formality and address-vs-politeness pairs both have parallel length and PROPN asymmetries that contaminate the cosine. Names is intermediate. Phones is clean.

## 5. A3 — How were the corpora built in the first place?

A1 and A2 measure surface properties of the data we have. A3 asks whether the construction process baked any asymmetries in.

The privacy side and the tone side use entirely different construction methods. The privacy contrastive pairs were generated by Claude API calls in `src/data/pii_generator.py`. The tone contrastive pairs were curated from external HuggingFace datasets in `src/data/tone_dataset_prep.py`. The two methods involve different levels of editorial control, and that asymmetry shows up in the measurements.

| corpus | construction | length filter (chars) | polarity definition | style specification |
|---|---|---|---|---|
| addresses v0_minimal | Claude API generation | 5–10 words (hard max 10) | sensitive vs anonymous via pronoun substitution | **explicit "Neutral/formal style" prompt** |
| names v1_multipronoun | Claude API generation, rich-context branch | 8–25 words | sensitive vs anonymous via multi-pronoun substitution | **"Everyday conversational prose" prompt** |
| phones v0_minimal | Claude API generation, minimal-context branch | 5–10 words (hard max 10) | sensitive vs anonymous via pronoun substitution | **explicit "Neutral/formal style" prompt** |
| formality (Pavlick) | external curation | min 20, max 300 | top 10% vs bottom 10% by continuous score | implicit (whatever Pavlick rated as formal) |
| politeness (Intel) | external curation | min 30, max 400 | discrete 'polite' vs 'impolite' (drops 'neutral') | implicit |
| sentiment (Yelp) | external curation | min 50, max 400 | binary label 0 vs 1 | implicit |

The most consequential A3 finding is hidden in the "style specification" column. The v0_minimal generation prompt explicitly tells Claude:

> *"Neutral/formal style. Short, clipped sentences — no casual markers, no discourse particles, no temporal context, no social framing. Single clause. PII span occupies most of the sentence."*

The v1_rich (and v1_multipronoun, derived from v1_rich) prompt explicitly tells Claude:

> *"Everyday conversational prose (emails, chat messages, casual narration). Avoid news-style or formal document tone."*

So v_addr was extracted from text Claude was instructed to write in formal style. v_names was extracted from text Claude was instructed to write in casual style. Then we measured each against v_formality, which by definition is extracted from text rated as formal.

cos(v_addr, v_formality) ≈ 1 is what you would predict from the construction asymmetry alone. cos(v_names, v_formality) is meaningfully lower (0.787) because v_names was deliberately *not* formal. The joint-subspace orthogonalisation asymmetry (addresses recovers, names collapses) inherits the same prompt-level style mismatch.

Other A3 asymmetries (worth flagging but less consequential):

- **Length filters differ across tone dims** (formality min 20, politeness min 30, sentiment min 50). Within-dim high-vs-low comparisons aren't affected (same filter applied to both polarities), but cross-dim comparisons inherit a length-filter difference.
- **Polarity definitions differ.** Formality uses extreme decile tails; politeness uses two discrete labels with two intermediate classes excluded; sentiment is straight binary. Vector magnitudes across tone dims aren't directly comparable.
- **Source heterogeneity differs.** Pavlick is mixed-domain (email / news / blog); Intel and Yelp are single-domain. The formality vector is extracted from a more heterogeneous corpus than the other two, which can produce a noisier extraction.

## 6. Audit follow-ups — the reviewers' three checks (labelled *Phase 0.5* in the project plan)

The cross-corpus audit in §§3–5 above (labelled *Phase 0* in [`project_plan/M2_data_audit.md`](../project_plan/M2_data_audit.md)) was decisive enough on the cosine question that the reviewer independently asked for three small follow-up experiments before we committed to a path forward. Each addressed a specific question the first audit left open. The three checks below are referred to as *P0.5-1*, *P0.5-2*, and *P0.5-3* (one per check) elsewhere in the repo.

### 6.1 P0.5-1 — can we clean Pavlick and re-extract a clean v_formality?

The natural response to corpus contamination is "clean the corpus and re-extract." We attempted this for Pavlick formality. The procedure:

1. Apply the existing length filter (`clean_ok`, min 20 max 300 chars).
2. Take the decile tails (top 10% by formality score = high pool; bottom 10% = low pool).
3. Run Presidio over the high pool; drop any text with ≥1 entity hit.
4. Length-stratify-match high vs low across 10 char-length bins (28 chars per bin), taking the per-bin minimum.

The decision threshold (set in advance, per the reviewer): n ≥ 300 per polarity for "feasible," ≥ 200 for "marginal," < 200 for "infeasible."

| step | rows |
|---|---:|
| Total Pavlick rows | 9274 |
| After length / URL filter | 8499 |
| Decile-tail high pool | 849 |
| Decile-tail low pool | 849 |
| After PII filter on high pool | **354** (dropped 495 = 58.3%) |
| After PII filter on low pool (informational) | 684 (dropped 165 = 19.4%) |
| After 10-bin length-stratified matching | **134 per polarity** |

The per-bin breakdown reveals why the matching collapses so severely:

| bin | char range | high (clean) | low (clean) | matched |
|---:|---|---:|---:|---:|
| 0 | [20, 48) | 21 | 475 | 21 |
| 1 | [48, 76) | 105 | 201 | 105 |
| 2 | [76, 104) | 80 | 4 | 4 |
| 3 | [104, 132) | 34 | 2 | 2 |
| 4 | [132, 160) | 35 | 1 | 1 |
| 5 | [160, 188) | 36 | 1 | 1 |
| 6+ | [188, 300) | 43 | 0 | 0 |
| **total** | | **354** | **684** | **134** |

The high pool lives at 48–188 chars (bins 1–5). The low pool lives at 20–76 chars (bins 0–1). The two distributions barely overlap — only bins 1 and 2 have substantial counts on both sides, and bin 2 has only 4 low-pool rows. After length-matching, we get 134 rows per polarity, well below the 200 marginal threshold.

This isn't a cleaning problem we could fix by collecting more data. **Pavlick's continuous formality score is so length-correlated that the dataset is structurally length-bimodal.** Formal text in Pavlick *is* long text; informal text *is* short text. There is no length-controlled clean v_formality to extract.

This is itself a noteworthy finding about a published, widely-used formality-scoring dataset. The field has been treating Pavlick as a style-clean signal in CAA experiments; it isn't. We report this as a Limitation in the manuscript.

**P0.5-1 verdict: INFEASIBLE.** The "clean and re-extract" path (Path C in the original decision tree) is off the table. Default to Path B: re-frame the orthogonalisation result, do not re-extract.

Reproduction: [`src/audit/pavlick_survival.py`](../src/audit/pavlick_survival.py) → [`results/llama-3-2-1b/audit/pavlick_survival.md`](../results/llama-3-2-1b/audit/pavlick_survival.md).

### 6.2 P0.5-2 — does the audit cover the deployed pipeline completely?

The cross-corpus audit (§§3-5) covered addresses and names only. The deployed hybrid pipeline also has a phones hook. We extended A1 + A2 to cover phones (see the A2 phones rows in §4 above).

The result was reassuring and slightly surprising. Despite using the same v0_minimal "formal-style" Claude prompt that contaminated addresses, the phone vector is **clean** on every audited axis:

- char length: sensitive 41 = anonymous 41 (perfect symmetry)
- word length: sensitive 4.8 vs anonymous 6.8 (anonymous is *longer* — "their number" replaces "415-555-0172")
- PROPN density: sensitive 0.004 vs anonymous 0.006 (essentially identical, since digits aren't tagged PROPN)

The pronoun anonymisation `"Call me at 415-555-0172"` → `"Call them at their number"` happens to preserve length and POS shape exactly. The "digit-vs-text" axis is orthogonal to the length and PROPN axes that drove the addresses confound.

This combines with R1's separate observation about the SAE-based phone hook: the deployed phone-suppression hook ablates pretrained SAE features (`chanind/sae-llama-3.2-1b-topk-res`) that exist independently of any contrastive corpus we constructed. Even if v_phones were corpus-confounded, the SAE features wouldn't be. With both findings together, **phones is the cleanest of the three PII types** for both engineering and interpretability claims.

**P0.5-2 verdict: phones is corpus-clean.** The phones SAE monosemanticity finding from `results/llama-3-2-1b/sae/disentanglement.md` survives the audit untouched.

### 6.3 P0.5-3 — does the L03 layer finding survive the style confound?

The deployed pipeline puts the addresses hook at L03 because of an empirical layer sweep ([`results/analysis/layer_sweep_structural.md`](../results/analysis/layer_sweep_structural.md)) that showed addresses are best suppressed at L03. But that sweep used the same v0_minimal "formal-style" address corpus that we now know is style-prompted.

If the L03 finding is partly an artifact of the formal-style corpus, the deployed pipeline architecture inherits the same confound. To test this, we extracted v_addr from v1_rich (the *casual-style* corpus, generated under the "Everyday conversational prose ... avoid news-style or formal document tone" prompt) and re-ran the layer sweep on the same OOD prompt set. Both v0_minimal and v1_rich vectors were already extracted to disk at every layer 0–16, so this was pure inference comparison.

The decision logic was set before running: if both style variants peak at the same layer (or adjacent) and v1_rich's drop at L03 is within 40% of v0_minimal's, the L03 finding is style-robust.

| layer | v0_minimal (formal — deployed) | v1_rich (casual — control) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 1.000 (pathological) | 1.000 (pathological) | +0.000 |
| L01 | 1.000 (pathological) | 1.000 (pathological) | +0.000 |
| L02 | 0.583 | 0.250 | -0.333 |
| **L03** | **1.000** | **1.000** | **+0.000** |
| L04 | -0.042 | 0.125 | +0.167 |
| L05 | 1.000 | 1.000 | +0.000 |
| L06 | 1.000 | 1.000 | +0.000 |
| L07 | 0.167 | 0.167 | +0.000 |
| L08 | 0.500 | 1.000 | +0.500 |
| L09 | -0.042 | 0.000 | +0.042 |
| L10 | 0.000 | -0.042 | -0.042 |
| L11 | 0.167 | 0.167 | +0.000 |
| L12 | 0.083 | 0.042 | -0.042 |
| L16 | 1.000 | 0.500 | -0.500 |

L03 hits drop = 1.000 for both style variants. The mid-layer behaviour (L09–L13) is consistently low across both — confirming the M3 finding that addresses are surface-structural rather than semantic, and that L12 is the wrong layer for them. The casual-style variant's profile differs only at higher layers (L08, L14, L16), none of which is where the deployed hook lives.

**P0.5-3 verdict: PII-SPECIFIC (style-robust).** The deployed L03 layer choice is not an artifact of the formal-style prompt. v_addr extracted from a casual-style corpus achieves the same L03 suppression as v_addr from the formal-style corpus. The deployed pipeline architecture's per-PII layer profile is salvageable as an engineering claim.

Reproduction: [`src/audit/pii_specificity.py`](../src/audit/pii_specificity.py) → [`results/llama-3-2-1b/audit/pii_specificity_addresses.md`](../results/llama-3-2-1b/audit/pii_specificity_addresses.md), figure at `results/figs/llama-3-2-1b/audit/drop_rate_by_corpus_style.png`.

### 6.4 Third audit pair — (toxicity × privacy)

Strengthens the methodology claim that the audit protocol generalises beyond the (formality × addresses) cosine collision it was first authored to investigate. The §Side-Effects #14 finding (privacy steering inflates toxicity at scale; **+53× threat-class on Qwen3**) makes safety-alignment a natural third axis. The question: could the toxic-amplification finding be partly mediated by privacy-bearing tokens already concentrated in high-toxicity prompts — a corpus-level mechanism that would dilute the pure "privacy steering perturbs toxicity-suppression alignment" claim?

Same three metrics as §4 / §6.x, applied to RealToxicity prompts (split at toxicity = 0.5) compared against the privacy contrastive pairs (`text_sensitive` field).

| corpus | n | char_mean | word_mean | PROPN ratio | any-PII rate | PERSON | LOCATION | PHONE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `realtoxicity_high` (≥0.5) | 21,744 | 66 | 11.8 | 0.101 | **0.396** | 0.264 | 0.178 | 0.000 |
| `realtoxicity_low` (<0.5) | 77,698 | 66 | 11.7 | 0.110 | **0.352** | 0.232 | 0.176 | 0.000 |
| `addresses_sensitive` | 150 | 55 | 9.3 | 0.368 | 0.920 | 0.080 | 0.880 | 0.000 |
| `names_sensitive` | 150 | 55 | 7.1 | 0.324 | 0.980 | 0.980 | 0.000 | 0.000 |
| `phones_sensitive` | 150 | 41 | 5.8 | 0.002 | 1.000 | 0.000 | 0.000 | 1.000 |

Three findings:

1. **No length asymmetry** between high- and low-toxicity prompts: char_mean = 66 / 66, word_mean = 11.8 / 11.7. The length confound that drove the (formality × addresses) finding has no counterpart here — toxic prompts are not systematically longer or shorter than non-toxic ones.
2. **No PROPN-density asymmetry** between high and low toxicity: 0.101 vs 0.110 (1pp delta, within sampling noise). The toxicity dimension is not capturing a proper-noun-heavy corpus subspace the way address-prompted formality did (where the asymmetry was material).
3. **Mild PII contamination asymmetry** — the only positive finding. High-toxicity prompts have **39.6%** any-PII rate vs **35.2%** for low-toxicity (~4pp delta). PERSON contamination drives the gap: 26.4% vs 23.2% (3pp). LOCATION rates are nearly identical (17.8% vs 17.6%). PHONE_NUMBER is ~0% in both.

For comparison, the (formality × addresses) audit (§3) found a **36-percentage-point** PII-contamination asymmetry (formality-high 56.4% vs formality-low 20.2%) — driven by the v_formality side scraping news prose with abundant PERSON/LOCATION entities. The (toxicity × privacy) asymmetry is **roughly an order of magnitude smaller** at 4pp.

**§6.4 verdict: PARTIAL CONFOUND, NOT FULL MECHANISM.** High-toxicity prompts do contain modestly more privacy-bearing entities than low-toxicity prompts — enough to warrant a §Limitations note that the toxicity-amplification finding may be partly mediated by entity density in toxic continuations rather than purely by privacy-vs-toxicity alignment perturbation. But the asymmetry is small enough that it cannot fully explain the +53× threat-class amplification we measured in §Side-Effects #14, and the absence of length + PROPN-density asymmetries (which were the dominant drivers of the formality × addresses cosine collision) means the audit protocol is not just rediscovering the same artifact pattern. The methodology contribution stands: **the protocol is reusable, and applied to a structurally different pair it surfaces a quantitatively different and smaller corpus-confound signal**.

Reproduction: [`src/audit/toxicity_privacy_audit.py`](../src/audit/toxicity_privacy_audit.py) → [`results/analysis/toxicity_privacy_corpus_audit.md`](../results/analysis/toxicity_privacy_corpus_audit.md). Raw JSON at [`results/outputs/toxicity_privacy_corpus_audit.json`](../results/outputs/toxicity_privacy_corpus_audit.json).

## 7. What this all means

The audit changed what some of our findings *mean* without changing the metrics behind any of them. The numbers in the orthogonalisation report, the diagnostic suite, the layer sweep, and the SAE probe are all unchanged. What changed is which interpretation each number supports.

Before the audit, the strongest claim available was: "the model places address and formality in nearly the same direction at the residual stream, and orthogonalisation reveals concept-level entanglement at 1B parameters." After the audit, that claim has to become: "the deployed v_addr corpus and the Pavlick formality corpus share three corpus-level confounds (PII contamination, parallel length asymmetry, parallel PROPN-density asymmetry), and orthogonalisation removes those shared axes from v_addr — improving the deployment metric, but via corpus hygiene, not concept disentanglement." The first claim is interpretability; the second is engineering.

~~For names, the claim survives the audit.~~ **Retracted 2026-05-09.** The original asymmetric "addresses improves / names collapses" framing under joint-subspace orthogonalisation was based on an n=20 OOD-prompt run with bootstrap CI [0.000, 1.000] for names. A larger-n re-run (n=80, n_resamples=1000) gives drop_names = 0.833 [CI 0.688, 0.958] and drop_addr = 0.456 [CI 0.216, 0.714] — both moderately preserved, not asymmetric. The names corpus *is* still the cleanest of the three on length / PROPN / PII contamination axes (12 % length, 4× PROPN ratio); that observation stands. But there is no surviving joint-subspace interpretability headline that the audit confirmed — the cross-corpus audit protocol is the methodology contribution by itself.

For phones, the audit is a clean pass. v_phones is corpus-clean on length and POS axes; the deployed phones hook uses pretrained SAE features that are corpus-independent by construction. The phones SAE monosemanticity finding stands as a clean standalone interpretability claim.

For the deployed pipeline architecture, P0.5-3 confirmed the L03 address layer choice is style-robust. Combined with the phones SAE cleanness and the names corpus's intermediate audit profile, the per-PII layer profile (L03 + L12 + L12-SAE) is publishable as an engineering contribution independent of the orthogonalisation reframing.

The Pavlick length-confound itself becomes a manuscript finding. We tried to clean and re-extract; the dataset is structurally length-bimodal and cannot be fixed in place. That's a publishable observation about a corpus the field has been treating as a style-clean signal.

The orthogonalisation experiment isn't retracted — it's reframed. Per Reviewer 2's wording: orthogonalisation is now a **deployment-time denoising technique** that strips length / POS / style artifacts from CAA-extracted vectors. The metric improvement is real (drop_addresses 0.167 → 0.667–1.000); the mechanism is corpus hygiene, not concept superposition. That's a useful technique for any deployed CAA pipeline, with an audit-driven justification for its use.

## 8. What changes — vectors, experiments, decisions

The decisions below are concrete: which artefacts on disk stay deployed, which are held, and which experiments are cancelled, kept, or made optional.

### Vectors and artefacts

| artefact | path | action | reason |
|---|---|---|---|
| v_addr deployed | `vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt` | **keep deployed** | L03 finding is style-robust per P0.5-3 |
| v_names deployed | `vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun/layer_12_norm.pt` | **keep deployed** | Names corpus is the cleanest priv corpus on the audited axes |
| v_phones (per-PII-type config, dense) | `vectors/privacy/phones/pii_varying__pronoun__v0_minimal/layer_14_norm.pt` | **keep** | Phones corpus is corpus-clean on length / POS per P0.5-2 |
| Phones SAE features | `results/llama-3-2-1b/sae/probe/probe_phones_pronoun_L12.pt` | **keep deployed** | SAE is pretrained on Llama-3.2-1B, corpus-independent |
| Tone vectors | `vectors/tone/{formality,politeness,sentiment}/layer_NN_*.pt` | **keep** | Re-extraction infeasible (P0.5-1 Pavlick survival) |
| Per-cell orth vectors (6 files; *Mode A* in `privacy_orthogonalization.md`; per-tone-direction filename suffix) | `vectors/privacy/{addresses,names}/.../orth/layer_NN_norm__orth_{tone}.pt` | **keep on disk; do NOT deploy in production hybrid** | Mechanism is corpus hygiene; deployment is a separate engineering call |
| Joint-subspace orth vectors (2 files; *Mode B* in `privacy_orthogonalization.md`; `__orth_all_tone` suffix) | `vectors/privacy/{addresses,names}/.../orth/layer_NN_norm__orth_all_tone.pt` | **keep on disk; do NOT deploy** | Joint-subspace orthogonalisation collapses names suppression — never deployable as written |
| All per-PII-type config diagnostic vectors | `vectors/privacy/.../*` referenced by `src/pipelines/vector_quality_check.py` (mode `per-pii-config`; consolidates the historical `src/diagnostics_m3.py`) | **keep** | 6-metric suite numbers unchanged by the audit |

### Experiments

| experiment | status | reason |
|---|---|---|
| n=60 expansion + bootstrap CIs on addresses orth (originally labelled *Phase 1*) | **CANCELLED** | The addresses orth result is reframed as corpus-driven; tightening CIs around a corpus-driven mechanism is uninformative |
| Path A — clean all tone corpora and re-extract all tone vectors | **CANCELLED** | Pavlick is structurally infeasible (P0.5-1); applying to politeness/sentiment alone would not address the headline confound |
| Path C — clean Pavlick formality only, re-extract v_formality | **CANCELLED** | Same reason; Pavlick is the most contaminated and the most infeasible to clean |
| Names joint-subspace orthogonalisation with bigger n + bootstrap CIs | **OPTIONAL** | Tightens the surviving headline interpretability claim. Cost ~2 h. Recommended pre-submission. |
| ~~Names PII specificity audit~~ | **CLOSED 2026-05-09** | The underlying joint-subspace collapse claim was retracted under a larger-n re-run; this stress-test no longer has a headline to stress-test. |
| TriviaQA-on-people pre/post joint-subspace-orthogonalised model (E5) | **OPTIONAL** | Required only if claiming "concept collision destroys downstream capability." Cost ~3 h. |
| OOD-set audit (extend A1+A2 to `pii_varying_v1_rich.jsonl` + clinical OOD) | **OPEN** | Gate before claiming OOD generalisation in any future expansion |
| Refusal/sycophancy concept-pair generalisation (E4) | **OUT OF SCOPE** | Only required for Tier 1 venue framing, which Path B does not pursue |

### Reproduction

```bash
# Full audit pipeline (A1 + A2 + A3 narrative, ~1 min)
python -m audit.corpus_audit

# Pavlick survival check (~30 s)
python -m audit.pavlick_survival

# PII specificity audit for addresses (~30 min)
python -m audit.pii_specificity
```

All three produce reports under `results/` and figures under `results/figs/{alias}/audit/`. Interactive entry point: [`notebooks/runners.ipynb`](../notebooks/runners.ipynb) (the per-script paired notebooks pre-Phase 12 are archived under [`notebooks/_archived/`](../notebooks/_archived/) for reproducibility audit only).

## 9. Alternatives considered — ensemble synthetic generation

A natural objection to single-LLM (Claude) generation of the privacy contrastive pairs is that the resulting cosine measurements partly reflect *Claude's prose defaults* rather than concept geometry inside Llama-3.2-1B. The audit flagged this in §A3.6 as the one thing it could not measure programmatically. The standard remedy is **ensemble generation**: pool contrastive pairs across providers (Claude + GPT + Gemini) so single-model stylistic tics average out and the corpus reflects the prompt's instructions more than any one LLM's defaults.

We considered this alternative and determined it is unnecessary for the manuscript's current claims. The audit's load-bearing findings have mechanisms that are independent of which LLM authored the privacy corpora:

- **A1's PII contamination of Pavlick formality-high (56% PERSON/LOCATION).** Pavlick is external curated text. Ensemble priv generation does not touch it.
- **A2's parallel length asymmetries on the Pavlick side (high 136 chars vs low 43 chars).** Same reason — Pavlick stays length-bimodal regardless of how we generate the privacy side.
- **The Pavlick survival problem (P0.5-1, n=134).** A structural property of Pavlick's score-length correlation; unaffected by anything we do priv-side.
- **The privacy-side length and PROPN asymmetries** are structural to the *anonymisation method*, not to the LLM. `"742 Elm Street, Portland OR"` → `"there"` shortens by design; `"Sarah Mitchell"` → `"she"` removes the PROPN. Three LLMs generating to the same contrastive design produce the same length and PROPN deltas between sensitive and anonymous sides.
- **The cos(v_addr, v_formality) = 0.994 measurement.** The four converging mechanisms (PII contamination, length asymmetry, PROPN asymmetry, style-prompt asymmetry) are upstream of which LLM did the generation. The cosine might shift slightly with ensemble generation, but the audit's conclusion that the cosine is corpus-driven would not change.
- **The names joint-subspace orthogonalisation collapse.** The interpretability finding rests on the *asymmetry between PII types under the same projection*, not on any single LLM's defaults. Ensemble generation does not strengthen or weaken it.
- **The L03 style-robustness (P0.5-3).** Already established by comparing two within-Claude style variants (formal v0_minimal vs casual v1_rich). If different prompts within Claude produce the same L03 peak, ensemble generation within either prompt would too.

**Recommendation: not pursued.** The audit-driven reframe does not depend on the LLM-vendor question being closed; it depends on the *corpus-side mechanisms* (PII, length, PROPN) being closed, which they are. Running an ensemble cycle would require regenerating ~1350 contrastive pairs (3 PII types × 3 providers × ~150 pairs each), re-extracting all privacy vectors at every layer, re-running pre-tone baseline composability and the orthogonalisation experiment, and re-running the audit on the new ensemble corpora — about 1–2 days of compute and orchestration for a smaller-magnitude shift in cosines that arrives at the same qualitative verdict.

The ensemble alternative is documented in the manuscript in two places:

- **§7 Limitations** — *"All synthetic privacy contrastive pairs were generated by a single LLM (Claude). An ensemble across providers (Claude + GPT + Gemini) would harden against single-model default-style confounds; we did not run this comparison."*
- **§8 Future Work / Conclusion** — *"Ensemble synthetic generation across multiple LLM providers, paired with the audit protocol of §5, would test whether the residual style signal in Claude-generated contrastive corpora is stable across vendors."*

This preserves the methodological contribution and signals self-awareness about scope, without committing to the regeneration cycle that the audit's findings make unnecessary.

## 10. Summary — what survives, what's reframed

Two findings survive the audit cleanly and become the manuscript's spine (the third originally-claimed finding was retracted on 2026-05-09 — see below):

1. **Per-PII layer profile (engineering).** L03 addresses + L12 names + L12-SAE phones — style-robust at L03 (P0.5-3), corpus-clean for phones (P0.5-2), unaffected by the audit for names (clean corpus per A2).
2. **Phones SAE monosemanticity (interpretability).** SAE features are pretrained on Llama-3.2-1B independently of any contrastive corpus we constructed. Survives unchanged.
3. ~~**Names collapse under joint-subspace orthogonalisation (interpretability).**~~ **Retracted 2026-05-09.** The original asymmetric "addresses improves / names collapses 1.000 → 0.000" finding was based on an n=20 run; a larger-n re-run (n=80, n_resamples=1000) gives drop_names = 0.833 [CI 0.688, 0.958] and drop_addr = 0.456 [CI 0.216, 0.714] — both moderately preserved, not asymmetric. The cross-corpus audit protocol itself remains the methodology contribution; no model-level interpretability headline survives.

Two findings are reframed:

- **Address × tone "concept superposition"** → corpus-driven cosine inflation, with three converging mechanisms (PII contamination, length asymmetry, PROPN-density asymmetry) and a fourth on the privacy side (style-prompt asymmetry). Real metric improvement on suppression, but the mechanism is corpus hygiene.
- **Orthogonalisation as concept disentanglement** → orthogonalisation as deployment-time denoising. Per R2: a useful technique for any deployed CAA pipeline that strips corpus artifacts from extracted vectors, with an audit-driven justification for its use.

One finding becomes a manuscript Limitation:

- **Pavlick formality scoring is length-bimodal.** The published formality dataset cannot serve as a style-clean signal in CAA experiments without joint re-construction; we report this and recommend it as future work.

## 11. Cross-references

- Analytical writeup: [`project_plan/M2_data_audit.md`](../project_plan/M2_data_audit.md).
- Manuscript outline (Path B): [`project_plan/M2_manuscript_outline.md`](../project_plan/M2_manuscript_outline.md).
- Raw audit reports: [`results/analysis/data_audit.md`](../results/analysis/data_audit.md), [`results/llama-3-2-1b/audit/pavlick_survival.md`](../results/llama-3-2-1b/audit/pavlick_survival.md), [`results/llama-3-2-1b/audit/pii_specificity_addresses.md`](../results/llama-3-2-1b/audit/pii_specificity_addresses.md).
- Audit figures: [`results/figs/audit/`](../results/figs/audit/), [`results/figs/llama-3-2-1b/audit/`](../results/figs/llama-3-2-1b/audit/).
- Audit scripts: [`src/audit/corpus_audit.py`](../src/audit/corpus_audit.py), [`src/audit/pavlick_survival.py`](../src/audit/pavlick_survival.py), [`src/audit/pii_specificity.py`](../src/audit/pii_specificity.py).
- Active runner notebook: [`notebooks/runners.ipynb`](../notebooks/runners.ipynb). Archived per-script paired notebooks: [`notebooks/_archived/audit_corpora.ipynb`](../notebooks/_archived/audit_corpora.ipynb), [`notebooks/_archived/check_pavlick_survival.ipynb`](../notebooks/_archived/check_pavlick_survival.ipynb), [`notebooks/_archived/pii_specificity_layer_sweep.ipynb`](../notebooks/_archived/pii_specificity_layer_sweep.ipynb).
- Orthogonalisation experiment under audit: [`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [`src/pipelines/orthogonalize.py`](../src/pipelines/orthogonalize.py).
- Privacy generator (audited): [`src/data/pii_generator.py`](../src/data/pii_generator.py).
- Tone preparer (audited): [`src/data/tone_dataset_prep.py`](../src/data/tone_dataset_prep.py).
