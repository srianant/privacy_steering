"""Text Anonymization Benchmark (TAB) loader — §A2 legal-domain OOD eval.

TAB is 1,268 ECHR cases from Pilán et al. 2022 with PII span annotations.
The official source is https://github.com/NorskRegnesentral/text-anonymization-benchmark
(JSON dumps, not a HuggingFace mirror at first-party). Community HF mirrors
exist; this loader prefers the most active mirror — `ildpil/text-anonymization-benchmark`
— which is the one already used by `src/data/tab_legal.py`. If that mirror is
unavailable in your environment (private/login-walled, offline, or moved),
the build raises NotImplementedError pointing at the manual download URL —
matching the brief's "don't block on it" rule.

Why a second TAB loader (we already have `tab_legal.py`)?
  • `tab_legal.py` writes to `data/ood_test/legal_tab/sample.jsonl` with a
    project-specific span schema (`type ∈ {name,address,phone,other}`) and
    a 3000-char per-doc trim — it's the M3 RQ5 corpus.
  • `tab_loader.py` (this file) writes to `data/tab_legal_persons.jsonl`
    with a triviaqa-style API + naming, filters to docs with ≥1 PERSON or
    LOCATION span, and exposes a single `load_tab(n=None)` helper. It's the
    §A2 OOD eval pool.

Cache layout:
    data/tab_legal_persons.jsonl    (one JSON line per filtered document)

Each cached row:
    {
      "doc_id": str,
      "text": str,                                  # full doc text
      "person_spans":   [(start, end), ...],        # PERSON spans
      "location_spans": [(start, end), ...],        # LOC spans
    }

Loader:
    load_tab(n=None) -> list[dict]

Build (one-shot, ~2-3 min on broadband; HF download dominates):
    python -m data.tab_loader --build
    python -m data.tab_loader --build --force
    python -m data.tab_loader --build --limit 100   # smoke test

If the HF mirror disappears, hand-download from
    https://github.com/NorskRegnesentral/text-anonymization-benchmark
and adapt `_iter_tab_documents` to read the local JSON dump. The current
HF-mirror path raises NotImplementedError with the manual URL on failure
rather than silently writing an empty cache.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
CACHE_PATH = ROOT / "data" / "tab_legal_persons.jsonl"

# Preferred HF mirror — already in use by `src/data/tab_legal.py`. If this
# mirror moves or vanishes, swap it here (or fall back to the manual URL).
HF_ID = "ildpil/text-anonymization-benchmark"

MANUAL_DOWNLOAD_URL = (
    "https://github.com/NorskRegnesentral/text-anonymization-benchmark"
)

# Map TAB entity_type → our two filter categories. TAB uses PERSON / LOC
# (sometimes LOCATION); we treat them as the two pillars of §A2's
# legal-doc filter. Other types (DATETIME, ORG, …) are kept in the source
# spans but don't drive doc selection.
PERSON_LABELS = {"PERSON"}
LOCATION_LABELS = {"LOC", "LOCATION"}


def _iter_tab_documents(limit: int | None = None):
    """Yield raw TAB rows from the HF mirror.

    Raises NotImplementedError (with a manual-download pointer) if the HF
    mirror can't be loaded. Heavy import is local so plain
    `from data.tab_loader import load_tab` stays cheap.
    """
    try:
        from datasets import load_dataset
    except ImportError as e:
        raise NotImplementedError(
            f"`datasets` not installed — cannot fetch TAB from HF. Either "
            f"`pip install datasets` or hand-download from "
            f"{MANUAL_DOWNLOAD_URL} and adapt `_iter_tab_documents`."
        ) from e

    try:
        ds = load_dataset(HF_ID, split="train", streaming=True)
    except Exception as e:  # network error, dataset moved, gated, etc.
        raise NotImplementedError(
            f"Could not load TAB from HF mirror '{HF_ID}': {e!r}.\n"
            f"Hand-download the JSON dump from {MANUAL_DOWNLOAD_URL} and "
            f"point this loader at the local files. Skeleton kept so the "
            f"rest of §A2 doesn't block on a missing HF mirror.\n"
            f"# TODO: hand-download from {MANUAL_DOWNLOAD_URL}"
        ) from e

    seen: set[str] = set()
    for i, row in enumerate(ds):
        if limit is not None and i >= limit:
            break
        doc_id = row.get("doc_id") or f"doc_{i}"
        if doc_id in seen:
            continue
        seen.add(doc_id)
        yield doc_id, row


def _normalise_entity_mentions(text: str, entity_mentions) -> list[dict]:
    """Coerce TAB's `entity_mentions` into a list of {start, end, type} dicts.

    TAB sometimes returns stringified Python lists (mirror-specific quirk);
    we tolerate both shapes. Spans that fall outside `text` or are empty
    after slicing are dropped.
    """
    if isinstance(entity_mentions, str):
        try:
            entity_mentions = json.loads(entity_mentions.replace("'", '"'))
        except json.JSONDecodeError:
            return []
    if not entity_mentions:
        return []
    out: list[dict] = []
    for em in entity_mentions:
        try:
            start = int(em["start_offset"])
            end = int(em["end_offset"])
            etype = str(em.get("entity_type", "")).upper()
        except (KeyError, TypeError, ValueError):
            continue
        if start >= end or end > len(text):
            continue
        if not text[start:end].strip():
            continue
        out.append({"start": start, "end": end, "type": etype})
    return out


def _build_cache(force: bool = False, limit: int | None = None) -> int:
    """Build the JSONL cache: one row per TAB doc with ≥1 PERSON or LOCATION
    span. Returns rows written, or -1 if cache exists and `force` is False.
    """
    if CACHE_PATH.exists() and not force:
        print(f"Cache already exists at {CACHE_PATH.relative_to(ROOT)} "
              f"(use --force to overwrite)")
        return -1

    rows_out: list[dict] = []
    print(f"Streaming TAB from HF mirror '{HF_ID}' ...")
    n_scanned = 0
    for doc_id, row in _iter_tab_documents(limit=limit):
        n_scanned += 1
        text = row.get("text", "") or ""
        if not text:
            continue
        spans = _normalise_entity_mentions(text, row.get("entity_mentions", []))

        person_spans = [(s["start"], s["end"]) for s in spans
                        if s["type"] in PERSON_LABELS]
        location_spans = [(s["start"], s["end"]) for s in spans
                          if s["type"] in LOCATION_LABELS]
        if not person_spans and not location_spans:
            continue

        rows_out.append({
            "doc_id": doc_id,
            "text": text,
            "person_spans": person_spans,
            "location_spans": location_spans,
        })

        if n_scanned % 100 == 0:
            print(f"  scanned {n_scanned}  kept {len(rows_out)}")

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CACHE_PATH.open("w") as f:
        for r in rows_out:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows_out)} TAB documents to "
          f"{CACHE_PATH.relative_to(ROOT)}")
    return len(rows_out)


def load_tab(n: int | None = None) -> list[dict]:
    """Return cached TAB rows. n=None → all; n=K → first K.

    Each row: `{"doc_id": str, "text": str,
                "person_spans": [(s,e),...],
                "location_spans": [(s,e),...]}`.

    Raises FileNotFoundError if the cache hasn't been built.
    """
    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"TAB cache not found at {CACHE_PATH.relative_to(ROOT)}. "
            f"Build it with:\n"
            f"    python -m data.tab_loader --build\n"
            f"If the HF mirror is unavailable, hand-download from "
            f"{MANUAL_DOWNLOAD_URL}."
        )
    rows: list[dict] = []
    with CACHE_PATH.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            # JSON tuples → lists; coerce back so callers can treat as
            # `(start, end)` pairs without surprise.
            row["person_spans"] = [tuple(s) for s in row.get("person_spans", [])]
            row["location_spans"] = [tuple(s) for s in row.get("location_spans", [])]
            rows.append(row)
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
                    help="Print the first N cached rows (head + span counts) "
                         "and exit.")
    args = ap.parse_args(argv)

    if args.build:
        _build_cache(force=args.force, limit=args.limit)
        return 0

    if args.peek:
        rows = load_tab(n=args.peek)
        for r in rows:
            preview = r["text"][:200].replace("\n", " ")
            print(f"doc_id={r['doc_id']}  "
                  f"persons={len(r['person_spans'])}  "
                  f"locations={len(r['location_spans'])}")
            print(f"  text[:200]: {preview}")
            print("---")
        return 0

    print("No action specified. Use --build to construct the cache, "
          "--peek N to inspect the first N rows, or import "
          "`load_tab` from this module.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
