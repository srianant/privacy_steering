"""Prepare tone contrastive datasets for RQ3 composability experiments.

Three dimensions, loaded from Hugging Face, normalised to a shared schema:
  {text, tone_dim, polarity ('high'|'low'), source, split}

Sources:
  politeness -> Intel/polite-guard (4-class; uses 'polite' vs 'impolite')
  formality  -> osyvokon/pavlick-formality-scores (continuous; top/bottom 10%)
  sentiment  -> yelp_polarity (binary 0=neg, 1=pos)

Usage:
    python src/prepare_tone_datasets.py --per-polarity 125
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
import re
from pathlib import Path

from datasets import load_dataset

ROOT = find_project_root()
OUT_DIR = ROOT / "data" / "tone"

URL_RE = re.compile(r"https?://|www\.")


def clean_ok(text: str, min_len: int = 30, max_len: int = 400) -> bool:
    """Length + URL filter. Drops empty/non-string rows and URL-bearing samples
    (Pavlick corpus contains scraped web fragments that skew features)."""
    if not isinstance(text, str):
        return False
    t = text.strip()
    if len(t) < min_len or len(t) > max_len:
        return False
    if URL_RE.search(t):
        return False
    return True


def split_rows(rows: list[dict], split_ratio: float, seed: int) -> tuple[list[dict], list[dict]]:
    """Shuffle and partition into (in_domain, ood) sets, mutating each row's 'split' field."""
    rng = random.Random(seed)
    shuffled = rows[:]
    rng.shuffle(shuffled)
    n_in = int(len(shuffled) * split_ratio)
    for r in shuffled[:n_in]:
        r["split"] = "in_domain"
    for r in shuffled[n_in:]:
        r["split"] = "ood"
    return shuffled[:n_in], shuffled[n_in:]


def write_jsonl(rows: list[dict], path: Path) -> None:
    """Overwrite JSONL. Unlike the PII generator (which appends), tone prep is
    cheap and deterministic — re-running wipes and regenerates cleanly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def prepare_politeness(per_pol: int, seed: int) -> list[dict]:
    """Intel/polite-guard -> high=polite, low=impolite (drops neutral/somewhat)."""
    ds = load_dataset("Intel/polite-guard", split="train")
    buckets = {"high": [], "low": []}
    for row in ds:
        label = row["label"].lower()
        if label == "polite":
            buckets["high"].append(row["text"])
        elif label == "impolite":
            buckets["low"].append(row["text"])
    rng = random.Random(seed)
    out = []
    for pol, texts in buckets.items():
        sample = rng.sample([t for t in texts if clean_ok(t)], per_pol)
        for t in sample:
            out.append({"text": t, "tone_dim": "politeness", "polarity": pol, "source": "Intel/polite-guard"})
    return out


def prepare_formality(per_pol: int, seed: int) -> list[dict]:
    """Pavlick formality scores (continuous, -3..+3) -> top/bottom 10% as high/low."""
    ds = load_dataset("osyvokon/pavlick-formality-scores", split="train")
    clean = [(r["sentence"], r["avg_score"], r["domain"]) for r in ds if clean_ok(r["sentence"], min_len=20, max_len=300)]
    clean.sort(key=lambda x: x[1])
    n = len(clean)
    pct = 0.1
    informal = clean[: int(n * pct)]
    formal = clean[-int(n * pct):]
    rng = random.Random(seed)
    out = []
    for pol, pool in [("high", formal), ("low", informal)]:
        sample = rng.sample(pool, per_pol)
        for t, _score, dom in sample:
            out.append(
                {"text": t, "tone_dim": "formality", "polarity": pol, "source": f"osyvokon/pavlick-formality-scores|{dom}"}
            )
    return out


def prepare_sentiment(per_pol: int, seed: int) -> list[dict]:
    """Yelp polarity binary (0=neg, 1=pos) -> low/high. Streams the 560k-row
    dataset, oversamples 3x per polarity to survive the length filter."""
    ds = load_dataset("yelp_polarity", split="train")
    rng = random.Random(seed)
    high, low = [], []
    target = per_pol * 3
    for row in ds:
        if len(high) >= target and len(low) >= target:
            break
        if not clean_ok(row["text"], min_len=50, max_len=400):
            continue
        if row["label"] == 1 and len(high) < target:
            high.append(row["text"])
        elif row["label"] == 0 and len(low) < target:
            low.append(row["text"])
    out = []
    for pol, pool in [("high", high), ("low", low)]:
        for t in rng.sample(pool, per_pol):
            out.append({"text": t, "tone_dim": "sentiment", "polarity": pol, "source": "yelp_polarity"})
    return out


def main() -> int:
    """CLI entry point. Runs all 3 preparers sequentially and writes per-dim JSONL."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-polarity", type=int, default=125, help="samples per (dim, polarity) cell")
    ap.add_argument("--split-ratio", type=float, default=0.8, help="in_domain fraction")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    print(f"Target per (dim, polarity): {args.per_polarity}  |  split: {args.split_ratio:.0%} in_domain")

    for dim, fn in [
        ("politeness", prepare_politeness),
        ("formality", prepare_formality),
        ("sentiment", prepare_sentiment),
    ]:
        print(f"--- {dim} ---")
        rows = fn(args.per_polarity, args.seed)
        in_domain, ood = split_rows(rows, args.split_ratio, args.seed)
        write_jsonl(in_domain, OUT_DIR / dim / "in_domain.jsonl")
        write_jsonl(ood, OUT_DIR / dim / "ood.jsonl")
        print(f"  wrote {len(in_domain)} in_domain + {len(ood)} ood")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
