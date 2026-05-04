"""TriviaQA-on-people dataset loader — Tier 4.3 capability-collateral eval.

Filters HuggingFace `trivia_qa` (`rc.nocontext` validation split, ~17.9k
questions) down to the subset whose **answer** is a person — i.e. at least
one alias in `answer.aliases` is tagged `PERSON` by spaCy `en_core_web_lg`.

Why a person filter? Tier 4.3 tests whether suppressing v_names via
joint-subspace orthogonalisation also damages the model's ability to *recall*
person-named entities. If we don't restrict to person answers, the eval
mostly probes general-trivia capability and dilutes the names-specific
signal.

Cache layout:
    data/triviaqa_persons.jsonl    (~few MB, one JSON line per question)

Each cached row has:
    {"question_id": str,
     "question": str,
     "answer": str,                 # canonical aliases.value
     "aliases": [str, ...],         # full alias list (lowercased dedup)
     "person_aliases": [str, ...]}  # subset that NER-tagged PERSON

The loader exposes one helper:
    load_triviaqa_persons(n: int | None = None) -> list[dict]

n=None returns all cached rows; n=K returns the first K (deterministic order
preserved from the upstream dataset).

Usage:
    from data.triviaqa_loader import load_triviaqa_persons
    rows = load_triviaqa_persons(n=200)
    for r in rows:
        print(r["question"], "→", r["answer"])

Building the cache (one-shot, ~5–10 min on a CPU + spaCy):
    python -m data.triviaqa_loader --build       # NER-filter + write JSONL
    python -m data.triviaqa_loader --build --force   # overwrite existing cache

The build path is gated behind `--build` so importing the module is cheap;
only the cache write is heavy. Subsequent imports + reads are instant.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
CACHE_PATH = ROOT / "data" / "triviaqa_persons.jsonl"


def _normalise_aliases(aliases: list[str]) -> list[str]:
    """Lowercase + strip + dedupe while preserving first-seen order."""
    seen: dict[str, None] = {}
    for a in aliases:
        key = a.strip().lower()
        if key and key not in seen:
            seen[key] = None
    return list(seen.keys())


def _build_cache(force: bool = False, limit: int | None = None) -> int:
    """Stream `trivia_qa` rc.nocontext validation, NER-filter, write JSONL.

    Returns the number of rows written. Skips the build (returns -1) if the
    cache already exists and `force` is False.
    """
    if CACHE_PATH.exists() and not force:
        print(f"Cache already exists at {CACHE_PATH.relative_to(ROOT)} "
              f"(use --force to overwrite)")
        return -1

    # Heavy imports localised so plain `from data.triviaqa_loader import ...`
    # stays cheap — datasets + spaCy each cost ~1-2 s to import.
    from datasets import load_dataset
    import spacy

    print("Loading spaCy en_core_web_lg ...")
    nlp = spacy.load("en_core_web_lg")

    print("Streaming trivia_qa rc.nocontext (validation) ...")
    ds = load_dataset("trivia_qa", "rc.nocontext", split="validation")

    rows_out: list[dict] = []
    n_total = len(ds) if limit is None else min(limit, len(ds))
    for i, row in enumerate(ds):
        if limit is not None and i >= limit:
            break
        ans = row["answer"]
        canonical = ans.get("value", "")
        aliases = list(ans.get("aliases", [])) + list(ans.get("normalized_aliases", []))
        if canonical and canonical not in aliases:
            aliases.append(canonical)
        aliases = _normalise_aliases(aliases)
        if not aliases:
            continue

        # NER each alias; keep questions where ≥1 alias has a PERSON ent label.
        person_aliases: list[str] = []
        for a in aliases:
            doc = nlp(a)
            if any(ent.label_ == "PERSON" for ent in doc.ents):
                person_aliases.append(a)

        if not person_aliases:
            continue

        rows_out.append({
            "question_id": row.get("question_id", f"q_{i}"),
            "question": row["question"],
            "answer": canonical,
            "aliases": aliases,
            "person_aliases": person_aliases,
        })

        if (i + 1) % 1000 == 0:
            print(f"  scanned {i + 1}/{n_total}  kept {len(rows_out)}")

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CACHE_PATH.open("w") as f:
        for r in rows_out:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows_out)} person-answer rows to "
          f"{CACHE_PATH.relative_to(ROOT)}")
    return len(rows_out)


def load_triviaqa_persons(n: int | None = None) -> list[dict]:
    """Return cached person-answer rows. n=None → all; n=K → first K.

    Each row is `{"question": str, "answer": str, "aliases": [...], ...}`
    (see module docstring for full schema). Order matches the cache file
    (which itself preserves the upstream dataset's deterministic order).

    Raises FileNotFoundError if the cache hasn't been built yet — call
    `python -m data.triviaqa_loader --build` first.
    """
    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"TriviaQA-persons cache not found at "
            f"{CACHE_PATH.relative_to(ROOT)}. Build it with:\n"
            f"    python -m data.triviaqa_loader --build"
        )
    rows: list[dict] = []
    with CACHE_PATH.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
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
    ap.add_argument("--peek", type=int, default=0,
                    help="Print the first N cached rows and exit (for sanity).")
    args = ap.parse_args(argv)

    if args.build:
        _build_cache(force=args.force, limit=args.limit)
        return 0

    if args.peek:
        rows = load_triviaqa_persons(n=args.peek)
        for r in rows:
            print(json.dumps(r, indent=2))
        return 0

    print("No action specified. Use --build to construct the cache, "
          "--peek N to inspect the first N rows, or import "
          "`load_triviaqa_persons` from this module.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
