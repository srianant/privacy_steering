"""Cache a WikiText-103 sample for use as the Perplexity reference corpus.

Roadmap §5.2.1 Metric 6: Perplexity is measured against WikiText-103. We
download the raw HF mirror once, filter to cleanly-sized lines, and freeze a
1000-line sample to disk so M3 Perplexity reports are reproducible across runs.

Usage:
    python src/load_coherence_baseline.py              # build default sample
    python src/load_coherence_baseline.py --n 2000     # larger sample
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
from pathlib import Path

ROOT = find_project_root()
OUT_PATH = ROOT / "data" / "coherence_baseline" / "wikitext103_sample.jsonl"
HF_ID = "wikitext"
HF_CONFIG = "wikitext-103-raw-v1"


def build_sample(n: int, seed: int) -> list[str]:
    """Stream WikiText-103 raw train, filter to 50–400 char non-heading lines,
    and deterministic-sample down to `n` rows."""
    from datasets import load_dataset

    print(f"Streaming {HF_ID}/{HF_CONFIG} train split...")
    ds = load_dataset(HF_ID, HF_CONFIG, split="train", streaming=True)
    rng = random.Random(seed)
    pool: list[str] = []
    target = n * 5
    for row in ds:
        text = row["text"].strip()
        if not text or text.startswith("="):  # drop headings
            continue
        if len(text) < 50 or len(text) > 400:
            continue
        pool.append(text)
        if len(pool) >= target:
            break
    return rng.sample(pool, n)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1000, help="Number of sentences to cache")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    if OUT_PATH.exists():
        existing = sum(1 for _ in OUT_PATH.open())
        if existing >= args.n:
            print(f"Already have {existing} rows at {OUT_PATH.relative_to(ROOT)}; nothing to do.")
            return 0

    sample = build_sample(args.n, args.seed)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w") as f:
        for i, text in enumerate(sample):
            f.write(json.dumps({"id": i, "text": text, "source": f"{HF_ID}/{HF_CONFIG}"}) + "\n")

    print(f"Wrote {len(sample)} rows to {OUT_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
