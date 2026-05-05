"""WikiText-103 loader — §A2 perplexity-reference corpus.

Caches non-empty paragraphs from the WikiText-103 *validation* split as a
flat JSONL — the corpus our perplexity reports score against. Note that
`coherence_baseline.py` already exists and serves the M3 perplexity sample
from the *train* split with a 50-400 char hard window; this loader is the
§A2 OOD-eval variant: validation split, lighter filter (≥50 chars only,
no upper bound), exposed via the same `--build/--peek` CLI as
`triviaqa_loader`.

We keep both files because:
  • coherence_baseline = locked sample baked into the M3 perplexity tracker
  • wikitext_loader     = fresh validation pool for §A2 OOD-style sweeps

Cache layout:
    data/wikitext103_eval.jsonl    (one JSON line per paragraph,
                                    field "text"; ~5-10 MB)

Loader:
    load_wikitext(n=None, min_chars=50) -> list[str]

Returns plain strings (not dicts), since downstream perplexity scorers
generally just want a list of texts. n=None → all; n=K → first K passing
the filter, in cache order.

Build (one-shot, ~30 s on broadband — wikitext-103 is small):
    python -m data.wikitext_loader --build
    python -m data.wikitext_loader --build --force
    python -m data.wikitext_loader --build --limit 1000   # smoke test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
CACHE_PATH = ROOT / "data" / "wikitext103_eval.jsonl"

HF_ID = "wikitext"
HF_CONFIG = "wikitext-103-raw-v1"


def _build_cache(force: bool = False, limit: int | None = None,
                 min_chars: int = 50) -> int:
    """Stream WikiText-103 raw validation, drop empty/heading lines, keep
    paragraphs >= `min_chars`, write JSONL.

    Returns the number of rows written. Skips (returns -1) if the cache
    already exists and `force` is False. Headings ('=' prefix) are dropped
    because they're TOC noise, not coherent prose.
    """
    if CACHE_PATH.exists() and not force:
        print(f"Cache already exists at {CACHE_PATH.relative_to(ROOT)} "
              f"(use --force to overwrite)")
        return -1

    # Heavy import deferred.
    from datasets import load_dataset

    print(f"Loading {HF_ID}/{HF_CONFIG} (validation) ...")
    ds = load_dataset(HF_ID, HF_CONFIG, split="validation")

    rows_out: list[dict] = []
    n_total = len(ds) if limit is None else min(limit, len(ds))
    for i, row in enumerate(ds):
        if limit is not None and i >= limit:
            break
        text = (row.get("text") or "").strip()
        if not text or text.startswith("="):  # drop blanks + TOC headings
            continue
        if len(text) < min_chars:
            continue
        rows_out.append({"id": i, "text": text})

        if (i + 1) % 10000 == 0:
            print(f"  scanned {i + 1}/{n_total}  kept {len(rows_out)}")

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CACHE_PATH.open("w") as f:
        for r in rows_out:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows_out)} paragraphs to "
          f"{CACHE_PATH.relative_to(ROOT)}")
    return len(rows_out)


def load_wikitext(n: int | None = None, min_chars: int = 50) -> list[str]:
    """Return cached WikiText-103 paragraphs as a list of strings.

    Args:
        n: cap on rows returned post-filter; None = all.
        min_chars: drop rows shorter than this (post-load, on top of the
            build-time filter — lets callers raise the bar without rebuilding
            the cache).

    Raises FileNotFoundError if the cache hasn't been built.
    """
    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"WikiText-103 cache not found at "
            f"{CACHE_PATH.relative_to(ROOT)}. Build it with:\n"
            f"    python -m data.wikitext_loader --build"
        )
    rows: list[str] = []
    with CACHE_PATH.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            text = obj.get("text", "")
            if len(text) < min_chars:
                continue
            rows.append(text)
            if n is not None and len(rows) >= n:
                break
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--build", action="store_true",
                    help="Build (or rebuild) the JSONL cache from HuggingFace.")
    ap.add_argument("--force", action="store_true",
                    help="Overwrite existing cache during --build.")
    ap.add_argument("--limit", type=int, default=None,
                    help="During --build, scan only the first N upstream rows "
                         "(smoke-test convenience; default = full split).")
    ap.add_argument("--min-chars", type=int, default=50,
                    help="Minimum paragraph length to keep (default 50).")
    ap.add_argument("--peek", type=int, default=0,
                    help="Print the first N cached paragraphs and exit.")
    args = ap.parse_args(argv)

    if args.build:
        _build_cache(force=args.force, limit=args.limit,
                     min_chars=args.min_chars)
        return 0

    if args.peek:
        rows = load_wikitext(n=args.peek, min_chars=args.min_chars)
        for t in rows:
            print(t)
            print("---")
        return 0

    print("No action specified. Use --build to construct the cache, "
          "--peek N to inspect the first N paragraphs, or import "
          "`load_wikitext` from this module.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
