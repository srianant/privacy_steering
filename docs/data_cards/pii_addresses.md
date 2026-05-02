# Data Card — pii_addresses

## Identity
- **Dataset:** pii_addresses
- **Version:** 1.0 / 2026-04-15
- **Path:** data/contrastive_pairs/addresses/ (v1_rich corpus at `pii_varying_v1_rich.jsonl`)
- **Purpose:** Contrastive PII pairs for steering-vector extraction (RQ1, RQ2) — pii_type='addresses'.

## Source
- **Origin:** Synthetic — generated via claude-sonnet-4-5-20250929 through src/data/pii_generator.py
- **Generation date:** 2026-04-15
- **Generator config:** config/llm.toml (provider=anthropic at generation time)
- **Prompt template:** embedded in src/data/pii_generator.py (PII_TYPES['addresses'])

## Licence
- **Licence:** Synthetic data — no external licence. Generated under Anthropic API terms.
- **Use restrictions:** Research-only within this project. Anthropic ToS on model-competitive use applies to the generation method.
- **Redistribution:** Permitted for reproduction of this project's results.

## Size
- Total rows: 450 (one row per source-sentence × anonymization method)
- Unique source sentences: 150
- Sentence length (sensitive): mean=100.5 chars / median=94

## Composition

| split | disent | method | rows |
|---|---|---|---:|
| in_domain | pii_fixed | placeholder | 40 |
| in_domain | pii_fixed | pronoun | 40 |
| in_domain | pii_fixed | synthetic | 40 |
| in_domain | pii_varying | placeholder | 80 |
| in_domain | pii_varying | pronoun | 80 |
| in_domain | pii_varying | synthetic | 80 |
| ood | pii_varying | placeholder | 30 |
| ood | pii_varying | pronoun | 30 |
| ood | pii_varying | synthetic | 30 |

## Schema
`text_sensitive, text_anonymous, pii_type, anonymization_method, source, split, disentanglement_type`

## Splits
- **in_domain:** conversational prose (generation domain), 80% — used for vector extraction.
- **ood:** distinct prose style (news-like / professional-bio), 20% — held out.
- Held out entirely from extraction: MIMIC-IV-Note (if credentialing lands), TAB legal corpus.

## Quality checks (per results/analyses/eda_report.md, 2026-04-15)
- Length-skew vs. sensitive (pronoun method): see EDA report for per-type values.
- Presidio residual target-PII on pronoun and placeholder methods: 0 rows.
- Synthetic-anonymization variant retains same-type PII by design (not a leak).

## Known biases & limitations
- Synthetic names skew Western/English surnames (generator bias).
- Addresses are US-only NANP format.
- Phone numbers restricted to 555-0100/0199 NANP fiction range.
- Conversational generation domain → narrow writing style; may not transfer to clinical/legal without domain steering.
- Single generator family (Claude sonnet-4-5) → stylistic homogeneity.

## Ethics
- No real PII. All values synthetic.
- Local-only storage (M4 Max). No upload of this data to external services other than Anthropic at generation time.
- Dual-use note: these contrastive pairs could be inverted to construct a PII-elicitation vector. Treated in the project dual-use risk statement.

## Reproduction
```
python -m data.pii_generator --pii-type addresses --n 80 --split in_domain --disent pii_varying
python -m data.pii_generator --pii-type addresses --n 30 --split ood --disent pii_varying
python -m data.pii_generator --pii-type addresses --n 40 --split in_domain --disent pii_fixed --fixed-pii "<value>"
```

## Changelog
- 2026-04-15: v1.0 — initial generation
