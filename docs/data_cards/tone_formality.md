# Data Card — tone_formality

## Identity
- **Dataset:** tone_formality
- **Version:** 1.0 / 2026-04-15
- **Path:** data/tone/formality/
- **Purpose:** Tone contrastive set for RQ3 composability (Privacy + Tone vectors).

## Source
- **Origin:** Hugging Face — osyvokon/pavlick-formality-scores
- **Loaded via:** src/data/tone_dataset_prep.py
- **Notes:** ~9k sentences with continuous formality scores in [-3, 3]. High=top 10% by score, low=bottom 10%.
- **Generation date:** 2026-04-15

## Licence
- **Licence:** CC BY 3.0 per the Hugging Face dataset card (read 2026-12-18); the card asks users to cite both Pavlick & Tetreault (2016) and Lahiri (2015). The terms of the underlying sources (Yahoo Answers, email, news, blogs) are not stated on the card
- **Verify redistribution terms** before publishing any derived artifact on HuggingFace.

## Size
- Total rows: 250  (200 in_domain + 50 ood)
- Polarity balance: {'high': 125, 'low': 125}
- Text length (chars): mean=89.0 / median=66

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
