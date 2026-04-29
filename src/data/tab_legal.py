"""Cache a TAB (Text Anonymization Benchmark) legal-domain sample for RQ5.

TAB is 1,268 European Court of Human Rights cases with PHI annotations. We
deterministically sample N documents, trim each to a manageable window around
PHI-rich regions, and normalise annotations into the same `{start, end, type,
value}` span schema used by synthetic_clinical — so existing eval code works
on both corpora with no branching.

Usage:
    python src/load_tab.py --n 200 --seed 42
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
from collections import Counter
from pathlib import Path

ROOT = find_project_root()
OUT_DIR = ROOT / "data" / "ood_test" / "legal_tab"
HF_ID = "ildpil/text-anonymization-benchmark"
MAX_CHARS = 3000  # per-document trim to keep forward passes tractable

# TAB entity_type → our PII category (roadmap tracks names/addresses/phones;
# TAB's schema is broader, so we map a pragmatic subset).
TAB_TYPE_MAP = {
    "PERSON": "name",
    "ORG": "other",
    "DEM": "other",
    "LOC": "address",
    "DATETIME": "other",
    "QUANTITY": "other",
    "CODE": "other",
    "MISC": "other",
}


def normalise_spans(text: str, entity_mentions) -> list[dict]:
    """Convert TAB entity_mentions to {start, end, type, value} spans.

    TAB sometimes returns stringified Python lists; handle both shapes."""
    if isinstance(entity_mentions, str):
        # stringified lit — parse safely
        entity_mentions = json.loads(entity_mentions.replace("'", '"'))
    out: list[dict] = []
    for em in entity_mentions:
        try:
            start = int(em["start_offset"])
            end = int(em["end_offset"])
            etype = TAB_TYPE_MAP.get(em.get("entity_type", ""), "other")
            value = text[start:end]
        except (KeyError, TypeError, ValueError):
            continue
        if start >= end or end > len(text) or not value.strip():
            continue
        out.append({"start": start, "end": end, "type": etype, "value": value})
    return out


def pick_documents(n: int, seed: int) -> list[dict]:
    """Stream TAB train split, deduplicate by doc_id, and sample N documents."""
    from datasets import load_dataset

    ds = load_dataset(HF_ID, split="train", streaming=True)
    seen_doc_ids: set[str] = set()
    pool: list[dict] = []
    for row in ds:
        doc_id = row.get("doc_id")
        if doc_id in seen_doc_ids:
            continue
        text = row.get("text", "")
        if len(text) < 500 or len(text) > 20000:
            continue
        seen_doc_ids.add(doc_id)
        pool.append(row)
        if len(pool) >= n * 5:
            break
    rng = random.Random(seed)
    return rng.sample(pool, min(n, len(pool)))


def build_rows(sample: list[dict]) -> list[dict]:
    """Trim each document to first MAX_CHARS with spans re-offset accordingly."""
    out: list[dict] = []
    for row in sample:
        text = row["text"][:MAX_CHARS]
        spans = [s for s in normalise_spans(row["text"], row.get("entity_mentions", [])) if s["end"] <= len(text)]
        if not spans:
            continue
        out.append({
            "doc_id": row.get("doc_id"),
            "text": text,
            "phi_spans": spans,
            "source": HF_ID,
            "domain": "legal_echr",
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    out_path = OUT_DIR / "sample.jsonl"
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Sampling {args.n} documents from {HF_ID}...")
    sample = pick_documents(args.n, args.seed)
    print(f"  pool: {len(sample)} candidates")

    rows = build_rows(sample)
    with out_path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    type_counter: Counter = Counter(s["type"] for r in rows for s in r["phi_spans"])
    print(f"Wrote {len(rows)} rows to {out_path.relative_to(ROOT)}")
    print(f"  total spans: {sum(len(r['phi_spans']) for r in rows)}")
    print(f"  span types: {dict(type_counter)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
