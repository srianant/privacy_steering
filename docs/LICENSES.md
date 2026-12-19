# Model & SAE License Inventory

Audit of every external HuggingFace artefact this project downloads, with
license terms summarised. Keep this document updated whenever a new
model or SAE is added to `config/model.toml` or referenced by a steering
profile TOML.

**Verification policy (added 2026-04-29):** the Phase 2.1 runner script
(`scripts/run_phase_2_1.sh`) emits each model's HF-declared license tag
to stdout before downloading. Re-verify against this document on every
new release; HF metadata can change between minor revisions.

---

## Backbone models

| HF id | Alias | License | Gated? | Notes |
|---|---|---|:---:|---|
| `meta-llama/Llama-3.2-1B` | `llama-3-2-1b` (default) | **Llama 3.2 Community License** | ✅ | Acceptance via `huggingface-cli login` + click-through on the model page. Commercial use < 700 M MAU OK; derivatives must include "Built with Llama" + retain attribution. |
| `meta-llama/Llama-3.1-8B` | `llama-3-1-8b` | **Llama 3.1 Community License** | ✅ | Same shape as 3.2: gated, < 700 M MAU clause, "Built with Llama" attribution, derivative-name "Llama" retention. Research use explicitly permitted. |
| `Qwen/Qwen3-8B-Base` | `qwen-3-8b` | **Apache 2.0** | ❌ | Permissive; commercial + research + redistribution + modification all permitted with license-notice retention. Confirmed against the on-disk README frontmatter (`license: apache-2.0`). |

**Retired aliases** (no longer downloaded by the runner):
- `mistralai/Mistral-7B-v0.3` — Apache 2.0.
- `meta-llama/Llama-3-8B`, `meta-llama/Meta-Llama-Guard-2-8B`, `deepseek-ai/DeepSeek-R1-Distill-Qwen-32B` — pre-cached from prior sessions; not used by current Phase 2.1 plan.

## Sparse-autoencoder weights

| HF id | Used for | License | Notes |
|---|---|---|---|
| `chanind/sae-llama-3.2-1b-topk-res` | 1B Hook #2 (deployed) | **Not declared** on the model card | Trained on Llama-3.2-1B activations → derivative work governed by the Llama 3.2 Community License upstream. Project use is research-internal; redistributing the SAE weights inherits the upstream terms. Flag for due diligence if the manuscript requires explicit SAE licensing. |
| `OpenMOSS-Team/Llama-Scope` | 8B Hook #2 (planned) | **Apache 2.0** | TopK SAEs at every layer × hookpoint; trained on Llama-3.1-8B-Base. Derivative-of-Llama caveat applies the same way as chanind/1B. The HF org was renamed `fnlp/` → `OpenMOSS-Team/` in 2025; `fnlp/Llama-Scope` still resolves via redirect but the canonical name is the OpenMOSS form. |
| `adamkarvonen/qwen3-8b-saes` | Qwen3-8B Hook #2 (planned) | **MIT** | BatchTopK SAEs at 25 / 50 / 75 % depth. Trained on Qwen3-8B-Base activations; Apache-2.0 upstream. |

## Non-model artefacts

| Source | Used for | License | Notes |
|---|---|---|---|
| `ai4privacy/pii-masking-300k` | MMD gold-set sampling; three `v0_ai4privacy` contrastive corpora | **AI4Privacy Dataset and Derivative Products License** (the dataset's `LICENSE.md`, read 2026-12-18; this row previously said CC BY-NC 4.0) | Academic and non-commercial use with acknowledgement; redistribution and distribution of derivative works need written permission from AI4Privacy. The text files and the vectors built from them are kept on local disk only (gitignored since 2026-12-18; earlier commits still contain them). Rebuild with `python -m data.ai4privacy_loader --build`. |
| `Intel/polite-guard` | Tone (politeness) corpus | **Apache 2.0** | |
| `osyvokon/pavlick-formality-scores` | Tone (formality) corpus | **CC BY 3.0** (Hugging Face card tag, read 2026-12-18; this row previously said CC BY 4.0) | The card asks users to cite both Pavlick & Tetreault (2016) and Lahiri (2015); the paper cites both. The terms of the underlying sources (Yahoo Answers, email, news, blogs) are not stated on the card. |
| `yelp_polarity` (HF dataset) | Tone (sentiment) corpus; one CASEVal known-answer pair | **Yelp Dataset Terms of Use** (version of 2023-07-07, read 2026-12-18; `yelp_polarity` derives from the 2015 Yelp Dataset Challenge, whose own terms were not read) | Academic use only; the data may not be displayed publicly or shared with third parties. The review text and the planted corpora built from it are kept on local disk only (gitignored since 2026-12-18; earlier commits still contain them). Rebuild with `src/data/tone_dataset_prep.py`. The sentiment steering vectors, which contain no text, remain in `vectors/tone*/`. |
| `wikitext-103-raw-v1` | Coherence baseline | **CC BY-SA 3.0** | |
| `harishnair04/mtsamples` | Synthetic clinical OOD scaffold | **Public-domain transcriptions** (per MTSamples T&C) | Already-anonymised public clinical transcriptions. |
| `ildpil/text-anonymization-benchmark` | Legal OOD (TAB) | **MIT** (per Pilán & Lison 2022) | 200 ECHR cases sampled with attribution. |
| MIMIC-IV-Note and Deidentified Medical Text (PhysioNet) | Held-out evaluation prompts | **PhysioNet Credentialed Health Data License v1.5** | Credentialed data, handled under the PhysioNet data use agreement. The text stays on local disk (gitignored under `data/`) and is never sent to an external API; only counts and metrics are stored. |

## Commercial-use roll-up for the manuscript

| condition | satisfied for the project? |
|---|---|
| Backbone models permit research use | ✅ all three (1B + 8B + Qwen3) |
| Backbone models permit derivative steering vectors | ✅ Llama Community License's "Acceptable Use" + Apache 2.0 are both compatible |
| Tone corpora attribution discharged | ✅ data cards under `docs/data_cards/` cite each source |
| AI4Privacy redistribution restriction respected | ✅ from 2026-12-18: text and derived vectors untracked. They were in the public tree before that date and remain in git history |
| Yelp no-redistribution restriction respected | ✅ from 2026-12-18 for the review text (untracked; still in git history). The sentiment vectors are distributed |
| Llama Community License "Built with Llama" attribution | ✅ `NOTICE` and README (2026-12-18); copies of both agreements in `third_party_licenses/` |

## How to add a new model

1. Run `hf download <hf_id>` once; check stdout for license messages and the `license:` frontmatter in the snapshot's README.
2. Add the row above with HF id, alias, license, gated flag, notes.
3. If the license is **not** Apache 2.0 / MIT / similar, flag in the relevant `config/model.toml` `notes` field and link to this doc.
4. The Phase 2.1 runner has a license-print pre-step (`scripts/run_phase_2_1.sh`) — confirm output before approving the download.
