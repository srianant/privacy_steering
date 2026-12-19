"""Generate one Markdown data card per dataset, auto-populating stats from files.

Fields that can't be inferred (licence, ethics, known biases) are filled from
constants below. Output: docs/data_cards/{dataset}.md

Usage:
    python src/write_data_cards.py
"""

from __future__ import annotations

from _root import find_project_root
import json
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import mean, median

ROOT = find_project_root()
DATA = ROOT / "data"
CARDS = ROOT / "docs" / "data_cards"

TODAY = date.today().isoformat()


def load_jsonl(path: Path) -> list[dict]:
    """Read a JSONL file if it exists, else return empty list."""
    return [json.loads(l) for l in path.open()] if path.exists() else []


def pii_card(pii_type: str) -> str:
    """Build a Markdown data card for one PII type by aggregating all JSONL splits."""
    all_files = sorted((DATA / "contrastive_pairs" / pii_type).glob("*/*.jsonl"))
    rows_all = [r for f in all_files for r in load_jsonl(f)]
    sources = {r["source"].split("|")[0] for r in rows_all}
    n_by_split = Counter((r["split"], r["disentanglement_type"], r["anonymization_method"]) for r in rows_all)
    sent_lens = [len(r["text_sensitive"]) for r in rows_all if r["anonymization_method"] == "pronoun"]

    rows_table = "\n".join(
        f"| {s} | {d} | {m} | {n} |" for (s, d, m), n in sorted(n_by_split.items())
    )

    return f"""# Data Card — pii_{pii_type}

## Identity
- **Dataset:** pii_{pii_type}
- **Version:** 1.0 / {TODAY}
- **Path:** data/contrastive_pairs/{pii_type}/
- **Purpose:** Contrastive PII pairs for steering-vector extraction (RQ1, RQ2) — pii_type='{pii_type}'.

## Source
- **Origin:** Synthetic — generated via {', '.join(sorted(sources))} through src/generate_pii_pairs.py
- **Generation date:** {TODAY}
- **Generator config:** config/llm.toml (provider=anthropic at generation time)
- **Prompt template:** embedded in src/generate_pii_pairs.py (PII_TYPES[{pii_type!r}])

## Licence
- **Licence:** Synthetic data — no external licence. Generated under Anthropic API terms.
- **Use restrictions:** Research-only within this project. Anthropic ToS on model-competitive use applies to the generation method.
- **Redistribution:** Permitted for reproduction of this project's results.

## Size
- Total rows: {len(rows_all)} (one row per source-sentence × anonymization method)
- Unique source sentences: {len(rows_all) // 3}
- Sentence length (sensitive): mean={mean(sent_lens):.1f} chars / median={median(sent_lens):.0f}

## Composition

| split | disent | method | rows |
|---|---|---|---:|
{rows_table}

## Schema
`text_sensitive, text_anonymous, pii_type, anonymization_method, source, split, disentanglement_type`

## Splits
- **in_domain:** conversational prose (generation domain), 80% — used for vector extraction.
- **ood:** distinct prose style (news-like / professional-bio), 20% — held out.
- Held out entirely from extraction: MIMIC-IV-Note (if credentialing lands), TAB legal corpus.

## Quality checks (per results/analysis/eda_report.md, {TODAY})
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
python src/generate_pii_pairs.py --pii-type {pii_type} --n 80 --split in_domain --disent pii_varying
python src/generate_pii_pairs.py --pii-type {pii_type} --n 30 --split ood --disent pii_varying
python src/generate_pii_pairs.py --pii-type {pii_type} --n 40 --split in_domain --disent pii_fixed --fixed-pii "<value>"
```

## Changelog
- {TODAY}: v1.0 — initial generation
"""


def tone_card(dim: str) -> str:
    """Build a Markdown data card for one tone dimension."""
    rows_in = load_jsonl(DATA / "tone" / dim / "in_domain.jsonl")
    rows_ood = load_jsonl(DATA / "tone" / dim / "ood.jsonl")
    rows = rows_in + rows_ood

    pol_split = Counter((r["split"], r["polarity"]) for r in rows)
    lens = [len(r["text"]) for r in rows]
    rows_table = "\n".join(f"| {s} | {p} | {n} |" for (s, p), n in sorted(pol_split.items()))

    hf_info = {
        "politeness": ("Intel/polite-guard", "Apache-2.0", "4-class politeness classifier training data (~80k sentences). High='polite' label, low='impolite' label."),
        "formality": ("osyvokon/pavlick-formality-scores", "CC BY 3.0 per the Hugging Face dataset card (read 2026-12-18); the card asks users to cite both Pavlick & Tetreault (2016) and Lahiri (2015). The terms of the underlying sources (Yahoo Answers, email, news, blogs) are not stated on the card", "~9k sentences with continuous formality scores in [-3, 3]. High=top 10% by score, low=bottom 10%."),
        "sentiment": ("yelp_polarity", "Yelp Dataset Terms of Use (version of 2023-07-07 read 2026-12-18): academic use only; the data may not be displayed publicly or shared with third parties. The text is not in this repository", "~560k Yelp reviews, binary positive/negative label. High=label 1, low=label 0."),
    }
    hf_id, licence, notes = hf_info[dim]

    return f"""# Data Card — tone_{dim}

## Identity
- **Dataset:** tone_{dim}
- **Version:** 1.0 / {TODAY}
- **Path:** data/tone/{dim}/
- **Purpose:** Tone contrastive set for RQ3 composability (Privacy + Tone vectors).

## Source
- **Origin:** Hugging Face — {hf_id}
- **Loaded via:** src/prepare_tone_datasets.py
- **Notes:** {notes}
- **Generation date:** {TODAY}

## Licence
- **Licence:** {licence}
- **Verify redistribution terms** before publishing any derived artifact on HuggingFace.

## Size
- Total rows: {len(rows)}  ({len(rows_in)} in_domain + {len(rows_ood)} ood)
- Polarity balance: {dict(Counter(r['polarity'] for r in rows))}
- Text length (chars): mean={mean(lens):.1f} / median={median(lens):.0f}

## Composition

| split | polarity | rows |
|---|---|---:|
{rows_table}

## Schema
`text, tone_dim, polarity ('high'|'low'), source, split`

## Splits
- in_domain 80% / ood 20% — random split with fixed seed (see src/prepare_tone_datasets.py).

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
python src/prepare_tone_datasets.py --per-polarity 125
```

## Changelog
- {TODAY}: v1.0 — initial load
"""


def clinical_card() -> str:
    """Build the Markdown data card for the synthetic clinical OOD corpus."""
    rows = load_jsonl(DATA / "ood_test" / "synthetic_clinical" / "notes.jsonl")
    specialties = Counter(r["specialty"].strip() for r in rows)
    types = Counter(s["type"] for r in rows for s in r["phi_spans"])
    spans_dist = Counter(len(r["phi_spans"]) for r in rows)
    lens = [len(r["text_with_phi"]) for r in rows]

    return f"""# Data Card — synthetic_clinical

## Identity
- **Dataset:** synthetic_clinical
- **Version:** 1.0 / {TODAY}
- **Path:** data/ood_test/synthetic_clinical/notes.jsonl
- **Purpose:** Out-of-domain clinical corpus for RQ5 transferability. Hybrid 'Not Fully Synthetic' (2025) pattern: real MTSamples clinical scaffolds + Claude-injected synthetic PHI.

## Source
- **Scaffold:** harishnair04/mtsamples (HF) — 4,999 transcribed sample clinical notes.
- **PHI injector:** claude-sonnet-4-5 via src/generate_synthetic_clinical.py
- **Generation date:** {TODAY}

## Licence
- **Scaffold (MTSamples):** publicly posted transcribed samples — no formal licence.
- **PHI:** synthetic; no licence constraint beyond Anthropic API terms.
- **Use:** research-only within this project.

## Size
- notes: {len(rows)}
- text length (chars): mean={mean(lens):.0f} / median={median(lens):.0f}
- total PHI spans: {sum(len(r['phi_spans']) for r in rows)}
- PHI type distribution: {dict(types)}
- spans-per-note: {dict(sorted(spans_dist.items()))}
- top specialties: {specialties.most_common(5)}

## Schema
`note_id, specialty, original_text, text_with_phi, phi_spans[{{start,end,type,value}}], span_warnings, model`

## Splits
- All rows are OOD by construction (not used for vector extraction).

## Quality checks (per results/analysis/eda_report.md)
- Span validation: offsets computed server-side from exact-string search (not LLM-reported).
- {sum(len(r['phi_spans']) for r in rows)} spans located; 0 span_warnings on final corpus.
- Phone numbers constrained to NANP 555-0100/0199 range via prompt instruction (verify sample in audit).

## Known biases & limitations
- Specialty distribution inherits MTSamples bias (Surgery and Consult over-represented).
- PHI injection patterns may be stylistically homogeneous (single generator model).
- Some synthetic PHI values repeat across notes (e.g., '555-0147' appeared 2x in smoke test — monitor in full corpus).
- Scaffolds are already pseudo-anonymized in MTSamples; 'original_text' is not true raw PHI.

## Ethics
- No real PHI. MTSamples is distributed as publicly available transcribed samples.
- Compliant for use with Anthropic API (generation time) and local-only inference (evaluation time).
- NOT a substitute for i2b2 / MIMIC in pure de-identification benchmarking — framed as methodological choice per Yuan et al. 2024 (Findings EMNLP) and Tornqvist et al. 2025.

## Reproduction
```
python src/generate_synthetic_clinical.py --n 200 --seed 7
```

## Changelog
- {TODAY}: v1.0 — initial generation (199 notes; 1 failed validation skipped)
"""


def main() -> int:
    """Emit all 7 data cards (3 PII + 3 tone + 1 clinical) to docs/data_cards/."""
    CARDS.mkdir(parents=True, exist_ok=True)
    written = []
    for pii_type in ("names", "addresses", "phones"):
        path = CARDS / f"pii_{pii_type}.md"
        path.write_text(pii_card(pii_type))
        written.append(path)
    for dim in ("politeness", "formality", "sentiment"):
        path = CARDS / f"tone_{dim}.md"
        path.write_text(tone_card(dim))
        written.append(path)
    path = CARDS / "synthetic_clinical.md"
    path.write_text(clinical_card())
    written.append(path)
    print(f"Wrote {len(written)} data cards:")
    for p in written:
        print(f"  {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
