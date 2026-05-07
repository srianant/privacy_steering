# Data Card — tone_politeness

## Identity
- **Dataset:** tone_politeness
- **Version:** 1.0 / 2026-04-15
- **Path:** data/tone/politeness/
- **Purpose:** Tone contrastive set for RQ3 composability (Privacy + Tone vectors).

## Source
- **Origin:** Hugging Face — Intel/polite-guard
- **Loaded via:** src/data/tone_dataset_prep.py
- **Notes:** 4-class politeness classifier training data (~80k sentences). High='polite' label, low='impolite' label.
- **Generation date:** 2026-04-15

## Licence
- **Licence:** Apache-2.0
- **Verify redistribution terms** before publishing any derived artifact on HuggingFace.

## Size
- Total rows: 250  (200 in_domain + 50 ood)
- Polarity balance: {'high': 125, 'low': 125}
- Text length (chars): mean=187.4 / median=183

## Composition

| split | polarity | rows |
|---|---|---:|
| in_domain | high | 101 |
| in_domain | low | 99 |
| ood | high | 24 |
| ood | low | 26 |

## Schema
`text, tone_dim, polarity ('high'|'low'), source, split`

## Splits
- in_domain 80% / ood 20% — random split with fixed seed (see src/data/tone_dataset_prep.py).

## Quality checks
- Length-balance between polarities varies by dim (formality: high=135c / low=43c — intrinsic asymmetry; sentiment: balanced). See results/analysis/eda_report.md.
- No explicit de-duplication applied beyond source dataset's own.

## Known biases & limitations
- Source-corpus biases inherited (Yelp: restaurants/commerce skew; Intel polite-guard: synthetic examples).
- Length asymmetry for formality may bias steering-vector direction toward length rather than formality itself — mitigation in the per-PII-type config via mean-centered normalization.
- English only.

## Ethics
- No PII expected in high-polarity samples; Yelp reviews may contain incidental personal references — not a project concern for tone steering but noted.

## Reproduction
```
python -m data.tone_dataset_prep --per-polarity 125
```

## Changelog
- 2026-04-15: v1.0 — initial load
