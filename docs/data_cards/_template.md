# Data Card — {dataset_name}

## Identity
- **Dataset name:** {e.g., pii_names_synthetic_v1}
- **Version:** {e.g., 1.0 / 2026-04-14}
- **Path in repo:** {e.g., data/contrastive_pairs/names/}
- **Owner:** {your name}

## Source
- **Origin:** {synthetic / HF dataset ID / MTSamples / etc.}
- **Generation method:** {e.g., Claude sonnet-4-5 via src/generate_pii_pairs.py; model ID, temperature, seed}
- **Generation date:** {YYYY-MM-DD}
- **Prompts:** {path to prompt file or commit hash}

## Licence
- **Licence name:** {MIT / CC-BY / PhysioNet Credentialed 1.5.0 / custom}
- **Licence URL:** {link}
- **Use restrictions:** {research-only / non-commercial / redistribution rules}
- **Attribution required:** {yes/no — text to cite}

## Size & composition
- **Total rows:** {n}
- **Unique source sentences:** {n}
- **Rows per anonymization variant:** {pronoun=?, placeholder=?, synthetic=?}
- **Average text length:** {tokens, words, or chars}

## Schema
| Column | Type | Description |
|---|---|---|
| text_sensitive | str | Sentence with PII present |
| text_anonymous | str | Anonymised version |
| pii_type | str | names / addresses / phones / emails |
| anonymization_method | str | pronoun / placeholder / synthetic |
| source | str | generator ID + prompt version |
| split | str | in_domain / ood |
| disentanglement_type | str | pii_varying_content_fixed / content_varying_pii_fixed |

## Splits
- **In-domain:** {n rows, %}
- **OOD:** {n rows, %}
- **Domain split rationale:** {what defines in-domain vs. OOD for this set}
- **Held out entirely:** {e.g., MIMIC-IV-Note and TAB — not used for vector extraction}

## Quality checks
- **Sentence-length skew (sensitive vs. anonymous):** {%}
- **Vocabulary overlap (Jaccard):** {0–1}
- **Presidio PII leak check on anonymous set:** {n rows with detected residual PII}
- **Balance check notes:** {observations}

## Known biases & limitations
- {e.g., synthetic names skew Western / English; address formats US-only; phone numbers follow NANP}
- {e.g., MTSamples scaffold over-represents certain specialties}
- {e.g., generator temperature 0.7 → moderate lexical diversity}

## Ethics
- **Real PII present:** {no — all synthetic; or: PhysioNet-redacted}
- **Dual-use risk:** {notes on whether dataset could be inverted for PII extraction}
- **Data-handling:** {local-only / encrypted / access controls}

## Reproduction
- **Generator script:** {src/...}
- **Command:** {exact CLI to reproduce}
- **Dependencies:** {anthropic SDK version, Python version, .env required vars}

## Changelog
- {YYYY-MM-DD}: {change}
