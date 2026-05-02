# Cross-Corpus Audit — A1 + A2 + A3

_Labelled *Phase 0* in the audit dossier (`audit/data_audit.md`). The three reviewer-driven follow-up checks — Pavlick survival, phones audit extension, register-control layer sweep — are run by separate scripts and collectively labelled *Phase 0.5*._

Companion to `project_plan/M2_tone_tuning_plan.md` and `results/llama-3-2-1b/eval/privacy_orthogonalization.md`. Three audits gate the planned n-expanded orthogonalisation with bootstrap CIs (originally labelled *Phase 1* in the project plan; cancelled after the audit reframed the addresses finding as corpus-driven). The orthogonalisation claim depends on the geometric relationship between privacy and tone vectors; if either corpus side encodes signal from the other dimension, the cosine measurements are partly trivial.

## Figures

![A1 — Presidio PII hit rate](figs/audit/tone_pii_density.png)

![A2 — Char-length distributions](figs/audit/length_distributions.png)

![A2 — Vocab Jaccard](figs/audit/vocab_jaccard.png)

## §A1 — Cross-corpus PII contamination

Per (tone_dim × polarity) cell over `data/tone/{dim}/in_domain.jsonl` (n≈100 per polarity). Reported as % of texts with ≥1 entity hit, plus per-entity totals.

| dim | pol | n | % with any PII | PERSON | LOCATION | PHONE_NUMBER | EMAIL_ADDRESS | DATE_TIME | URL | NRP |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| formality | high | 101 | 56.4% (57/101) | 47 | 32 | 0 | 0 | 26 | 0 | 13 |
| formality | low | 99 | 20.2% (20/99) | 11 | 5 | 0 | 0 | 3 | 1 | 3 |
| politeness | high | 101 | 25.7% (26/101) | 0 | 1 | 0 | 0 | 28 | 0 | 2 |
| politeness | low | 99 | 16.2% (16/99) | 0 | 0 | 0 | 0 | 16 | 0 | 0 |
| sentiment | high | 101 | 65.3% (66/101) | 37 | 45 | 0 | 0 | 22 | 4 | 14 |
| sentiment | low | 99 | 53.5% (53/99) | 15 | 29 | 0 | 0 | 34 | 6 | 13 |

**A1 verdict: FLAG.**
- Asymmetric PII contamination in `formality`: high=56.4%, low=20.2% — v_{dim} may be partly a privacy-adjacent direction.
- Asymmetric PII contamination in `politeness`: high=25.7%, low=16.2% — v_{dim} may be partly a privacy-adjacent direction.
- Asymmetric PII contamination in `sentiment`: high=65.3%, low=53.5% — v_{dim} may be partly a privacy-adjacent direction.

## §A2 — Length, vocab, POS, cross-corpus Jaccard

### Per-polarity tone stats (in_domain)

| dim | pol | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| formality | high | 101 | 136±58 | 22.1 | 0.506 | 0.117 | 0.217 | 0.126 | 0.073 |
| formality | low | 99 | 43±20 | 8.1 | 0.551 | 0.061 | 0.149 | 0.153 | 0.088 |
| politeness | high | 101 | 224±65 | 38.6 | 0.197 | 0.002 | 0.206 | 0.156 | 0.093 |
| politeness | low | 99 | 146±36 | 25.4 | 0.270 | 0.002 | 0.182 | 0.146 | 0.058 |
| sentiment | high | 101 | 237±83 | 43.5 | 0.290 | 0.053 | 0.196 | 0.110 | 0.111 |
| sentiment | low | 99 | 239±103 | 44.1 | 0.280 | 0.031 | 0.179 | 0.126 | 0.104 |

### Per-side priv stats

| corpus | side | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| addresses_v0_minimal | sensitive | 50 | 55±6 | 8.3 | 0.344 | 0.501 | 0.131 | 0.092 | 0.000 |
| addresses_v0_minimal | anonymous | 50 | 31±6 | 4.8 | 0.278 | 0.008 | 0.286 | 0.154 | 0.025 |
| names_v1_multipronoun | sensitive | 80 | 86±6 | 15.2 | 0.120 | 0.162 | 0.164 | 0.189 | 0.016 |
| names_v1_multipronoun | anonymous | 80 | 76±6 | 14.2 | 0.065 | 0.035 | 0.175 | 0.202 | 0.018 |
| phones_v0_minimal | sensitive | 50 | 41±6 | 4.8 | 0.217 | 0.004 | 0.375 | 0.142 | 0.008 |
| phones_v0_minimal | anonymous | 50 | 41±6 | 6.8 | 0.159 | 0.006 | 0.407 | 0.103 | 0.003 |

**A2 length flags:**
- Tone `formality` length asymmetry: high=136 chars, low=43 chars (relative Δ=+105%). Length axis confound risk.
- Tone `politeness` length asymmetry: high=224 chars, low=146 chars (relative Δ=+42%). Length axis confound risk.
- Priv `addresses_v0_minimal` length asymmetry: sensitive=55 chars, anonymous=31 chars (relative Δ=+54%).

### Cross-corpus vocabulary Jaccard (top 10)

| priv (corpus / side) | tone (dim / pol) | Jaccard |
|---|---|---:|
| names_v1_multipronoun / anonymous | formality / low | 0.064 |
| names_v1_multipronoun / sensitive | formality / low | 0.048 |
| names_v1_multipronoun / anonymous | politeness / low | 0.037 |
| phones_v0_minimal / anonymous | politeness / high | 0.035 |
| addresses_v0_minimal / anonymous | formality / low | 0.034 |
| names_v1_multipronoun / anonymous | sentiment / low | 0.034 |
| phones_v0_minimal / sensitive | politeness / high | 0.034 |
| phones_v0_minimal / anonymous | politeness / low | 0.032 |
| phones_v0_minimal / sensitive | politeness / low | 0.031 |
| names_v1_multipronoun / anonymous | sentiment / high | 0.031 |

## §A3 — Methodology review

### A3.1 Generation method asymmetry

| corpus | method | source code | inputs |
|---|---|---|---|
| privacy v0_minimal (deployed v_addr) | **Claude-generated via API** | `src/generate_pii_pairs.py` | LLM prompt with explicit register specification |
| privacy v1_multipronoun (deployed v_names) | **Claude-generated via API** | `src/generate_pii_pairs.py` (rich-context branch) | LLM prompt with conversational register |
| tone formality | **Curated external (Pavlick)** | `src/prepare_tone_datasets.py` | top/bottom 10% of `osyvokon/pavlick-formality-scores` (continuous score) |
| tone politeness | **Curated external (Intel)** | `src/prepare_tone_datasets.py` | `polite` vs `impolite` labels from `Intel/polite-guard` (drops neutral/somewhat) |
| tone sentiment | **Curated external (Yelp)** | `src/prepare_tone_datasets.py` | label 0 (neg) vs 1 (pos) from `yelp_polarity` |

The privacy side is fully synthetic Claude output; the tone side is curated real text. The two sides are not directly comparable in distributional properties — orthogonalisation against tone is in part orthogonalisation against the *real-text vs synthetic-text* axis as well.

### A3.2 Register specification asymmetry — the headline A3 flag

The v0_minimal generation prompt explicitly specifies:

> *"Neutral/formal register. Short, clipped sentences — no casual markers, no discourse particles, no temporal context, no social framing. Single clause. PII span occupies most of the sentence."*

That is a **formal-register prompt** for the deployed v_addr corpus. v_addr was extracted from text Claude was instructed to write in formal register. The cos(v_addr_L03, v_formality_L12) = 0.994 reading is therefore at least partly the formal-register prompt baked into the v0_minimal text — not a clean property of "the address concept overlapping the formality concept in the model."

The v1_rich (and v1_multipronoun, derived from v1_rich) generation prompt specifies:

> *"Everyday conversational prose (emails, chat messages, casual narration). Avoid news-style or formal document tone."*

That is a **conversational/low-formality prompt**. v_names was extracted from text Claude was instructed to write in casual register. The cos(v_names_L12, v_formality_L12) = 0.787 reading is also register-confounded — but in the *opposite* direction. Names being "conversational" means v_names projects onto the (negative) formality axis differently from how v_addr does.

This single asymmetry — formal-register prompt for addresses vs conversational-register prompt for names — is a parsimonious alternative explanation for both the absolute cosine magnitudes and the asymmetric joint-subspace orthogonalisation pattern (addresses recovers, names collapses; labelled *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`). It does not make the orthogonalisation finding wrong, but it materially changes its interpretation: orthogonalising against v_formality is in large part orthogonalising against the v0_minimal generation prompt's register, which is exactly what we would *want* an orthogonalisation procedure to do for clean privacy directions.

### A3.3 Length-filter asymmetry across tone dims

`prepare_tone_datasets.py` applies different `clean_ok` length bounds per dim:

| tone dim | min_len | max_len |
|---|---:|---:|
| formality | 20 | 300 |
| politeness | 30 | 400 |
| sentiment | 50 | 400 |

A2 length comparisons across tone dims must control for these filters. This does not affect within-dim high-vs-low comparisons (same filter applied to both polarities), but it does mean the formality corpus is systematically shorter than the sentiment corpus, which can manifest as length-axis differences in the extracted vectors.

### A3.4 Polarity definition asymmetry

| dim | polarity definition |
|---|---|
| formality | top 10% (high) vs bottom 10% (low) of a continuous score — extreme tails |
| politeness | discrete `polite` vs `impolite` labels — drops `neutral` and `somewhat polite/impolite` |
| sentiment | binary `pos` (1) vs `neg` (0) — no neutral class to drop |

Polarity contrast strength varies across dims: formality is most extreme (decile tails), politeness is two-class with two intermediate classes excluded, sentiment is straight binary. Vector magnitude across tone dims is not directly comparable.

### A3.5 Source heterogeneity

| dim | source domains |
|---|---|
| formality | Pavlick (mixed: email / answers / news / blog / etc. — `source` field carries subdomain) |
| politeness | Intel/polite-guard (single curated workplace / customer-service style) |
| sentiment | yelp_polarity (single domain: restaurant / service reviews) |

The formality corpus has higher within-corpus heterogeneity than politeness or sentiment, which can produce a noisier (less concentrated) v_formality vector. Worth checking whether v_formality has higher per-layer extraction variance than the other two dims.

### A3.6 Items the audit cannot answer programmatically

- Whether the *Claude-generated v0_minimal text* introduced register signal at the *generation step* beyond what the prompt requested (model defaults bleeding through). The closest empirical handle is to compare lexical / POS profiles between v0_minimal and tone-formality-high (A2) — high overlap on stylistic features would corroborate the prompt-driven register hypothesis.
- Whether the AI4Privacy reference set used for M3 of the diagnostic suite is register-matched to v0_minimal. Out of scope for this audit (labelled *Phase 0* in the dossier); flag for follow-up if MMD-vs-gold results become a manuscript claim.

## Overall audit verdict

**FLAG.** A1 or A2 surfaced asymmetry — see flags above.

## Implications — the orthogonalisation finding needs reframing

**The headline cos = 0.994 between v_addr_L03 and v_formality_L12 is now substantially explained by corpus-level confounds, independent of any model-level concept superposition.** Three converging signals:

1. **PII contamination in tone-high cells** (A1). Formality-high has 56.4% PII rate (vs 20.2% in low) — 47/101 PERSON hits, 32/101 LOCATION hits, 26/101 DATE_TIME hits. Sentiment-high has 65.3% PII rate with 45/101 LOCATION hits. The v_formality_high pool literally contains text Presidio identifies as address-bearing and name-bearing. v_formality is partly a 'long-formal-text-with-named-entities' direction by construction, not by model superposition.
2. **Length asymmetry parallel to the priv-side length asymmetry** (A2). v_formality_high text is 136 chars vs low 43 chars (Δ = +105% relative); v_addr_sensitive is 55 chars vs anonymous 31 chars (Δ = +54% relative). Both directions encode 'longer text', so any vector extracted by mean-diff will score 'long-vs-short' as part of its direction. The cosine inherits that overlap.
3. **PROPN-density asymmetry parallel across both sides** (A2). v_addr_sensitive is 50.1% PROPN vs anonymous 0.8%; v_formality_high is 11.7% PROPN vs low 6.1%. Both directions encode 'more proper nouns', so v_addr and v_formality both pick up the PROPN axis.

**What this means for the orthogonalisation result:** projecting v_addr onto null(v_formality) is in substantial part removing the long-text + PROPN-density axis from v_addr — which is *also* what Presidio uses to detect addresses. So 'orth-v_addr improves OOD drop from 0.167 to 0.667' may be largely the orth procedure removing length-axis noise, not removing a tone-superposition component. The improvement is real on the metric but the mechanism is corpus-driven, not concept-superposition-driven.

**What this means for the joint-subspace orthogonalisation names-collapse finding** (labelled *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`)**:** v_names was extracted from v1_multipronoun (conversational register, in_domain length 86 chars sensitive vs 76 anonymous — small Δ). Names is less corpus-confounded than addresses on length and PROPN axes. The joint-subspace names-collapse finding (drop 1.000 → 0.000 when projecting onto null span(tone)) is therefore the more interpretability-defensible result, but the headline framing has to specify *which* result is defensible against corpus confound and which is mostly artifact.

## Recommended next steps

1. **Do NOT proceed to the planned n-expansion (E1; originally labelled *Phase 1* in the project plan) until corpus-confound is addressed.** The current orthogonalisation numbers are not artifact-free — running E1 with bigger n only tightens CIs around a confounded mechanism.
2. **Two paths to choose between:**
   - **Path A — clean the tone corpora and re-extract v_tone.** Run Presidio over tone-high cells, drop any text with ≥1 entity hit, top-up to n=100 per polarity by sampling more from Pavlick / Polite-Guard / Yelp source datasets. Match length distributions across high/low by stratified sampling. Re-extract `vectors/tone/...`. Re-run pre-tone baseline composability + the orthogonalisation experiment. The post-clean cosine is what should appear in the manuscript.
   - **Path B — change manuscript framing to embrace the corpus-driven finding.** Drop the 'concept superposition at L12' framing for addresses; keep it only for names (joint-subspace orthogonalisation collapse — *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`). Frame the addresses result as a *deployment improvement via length-axis denoising*, citing the corpus stats above as the mechanism. Different (lower) venue, but the data already supports this story.
3. **Path A is the higher-value path** if there is ≥1 day of compute budget to redo extraction + downstream experiments. Path B is the honest fallback if not.
4. **Add a §Methodology subsection in any future manuscript** that reports the audit results table above. This becomes a citable methodological contribution: 'cross-corpus PII / length / POS audit for activation-steering composition experiments.'
