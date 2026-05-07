"""MIMIC-IV-Note discharge-summary loader — RQ5 clinical-leg primary corpus,
post-i2b2 pivot (2026-04-14 N2C2 portal indefinitely closed).

Source: PhysioNet credentialed dataset
  https://physionet.org/content/mimic-iv-note/2.2/
  Citation: Johnson, Pollard, Mark, Berkowitz, Horng (2023). MIMIC-IV-Note.

Layout on disk:
  data/physionet.org/files/mimic-iv-note/2.2/note/discharge.csv.gz   (~5.5 GB)

Schema (CSV columns per MIMIC-IV-Note datasheet):
  note_id, subject_id, hadm_id, note_type, note_seq, charttime, storetime, text

Pipeline (two stages):
  Stage 1 — extract  : stream discharge.csv.gz → filter to high-PHI-density
                       notes → sample N → write JSONL with `___` placeholders
                       intact. This module.
  Stage 2 — inject   : separate step (extends `data.synthetic_clinical` pattern)
                       that fills the placeholders with synthetic PHI via a
                       LOCAL LLM only. **MIMIC license forbids sending
                       credentialed text to external API providers** — the
                       injector must use mlx-lm or another local provider.
                       See docs/LICENSES.md for the policy.

Output cache (this module): data/ood_test/mimic_discharge/notes.jsonl

Each row schema (with-placeholders, pre-injection):
  {
    "note_id":        str,                 # MIMIC's native note_id
    "subject_id":     str,
    "hadm_id":        str,
    "note_type":      str,                 # always "DS" for discharge summary
    "text":           str,                 # raw discharge prose with `___` placeholders
    "placeholder_count": int,              # = number of `___` runs
    "char_len":       int,
  }

Filter: only emit notes with placeholder_count ≥ --min-phi (default 10).
Per 2026-05-06 fit validation, MIMIC discharges have mean 59.4 placeholders /
note (range 16-192) → 100% of notes have ≥10, so this filter is generous
and just guards against pathological partial-download artifacts.

Usage (one-shot extraction):
    python -m data.mimic_loader --build
    python -m data.mimic_loader --build --n 50               # default
    python -m data.mimic_loader --build --n 200 --min-phi 30 # stricter
    python -m data.mimic_loader --build --n 5 --max-chars 4000  # smoke

Loader API (post-build):
    from data.mimic_loader import load_mimic
    rows = load_mimic(n=30)
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
SOURCE = ROOT / "data" / "physionet.org" / "files" / "mimic-iv-note" / "2.2" / "note" / "discharge.csv.gz"
OUT_DIR = ROOT / "data" / "ood_test" / "mimic_discharge"
OUT_FILE = OUT_DIR / "notes.jsonl"
MANIFEST = OUT_DIR / "notes.manifest.json"

# MIMIC's de-identifier replaces PHI with runs of underscores (3+ chars).
# Some PHI categories use longer runs (e.g. dates often `_______`).
_PLACEHOLDER_RE = re.compile(r"_{3,}")


def _stream_high_phi_notes(min_phi: int, max_chars: int | None,
                           cap: int = 5000):
    """Yield (header, row) dicts from discharge.csv.gz, filtered to
    placeholder_count ≥ min_phi. Stops after `cap` notes scanned to keep
    memory bounded — MIMIC's distribution is uniform enough that the first
    few thousand rows give us plenty of high-density notes.

    Tolerates partial gzip files (download in progress) — the iterator
    yields up to the EOF / corrupt-block point and stops cleanly."""
    csv.field_size_limit(sys.maxsize)
    scanned = 0
    try:
        with gzip.open(SOURCE, "rt", errors="ignore") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                if scanned >= cap:
                    break
                scanned += 1
                text = row.get("text", "") or ""
                if max_chars is not None and len(text) > max_chars:
                    text = text[:max_chars]
                    row["text"] = text
                placeholders = len(_PLACEHOLDER_RE.findall(text))
                if placeholders >= min_phi:
                    row["_placeholder_count"] = placeholders
                    yield row
    except (EOFError, gzip.BadGzipFile, csv.Error) as e:
        # Partial file: return what we have so far. Not an error.
        sys.stderr.write(
            f"[mimic_loader] partial gzip stop at row {scanned}: "
            f"{type(e).__name__} (expected if download in progress)\n"
        )


def _build(n: int, min_phi: int, max_chars: int | None, seed: int,
           cap: int) -> dict:
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"MIMIC-IV-Note not found at {SOURCE}. Download via PhysioNet:\n"
            f"  cd data && wget -r -N -c -np --user $USER --ask-password "
            f"https://physionet.org/files/mimic-iv-note/2.2/"
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Collect candidates first (cheap iteration over header-aligned rows),
    # then deterministic-sample n of them.
    candidates = list(_stream_high_phi_notes(min_phi=min_phi, max_chars=max_chars, cap=cap))
    if not candidates:
        raise RuntimeError(
            f"No notes with ≥{min_phi} placeholders in first {cap} rows of "
            f"{SOURCE.name}. File may be too small / partially downloaded."
        )

    rng = random.Random(seed)
    sample = rng.sample(candidates, k=min(n, len(candidates)))

    written = 0
    placeholder_counts = []
    char_lens = []
    with OUT_FILE.open("w") as fh:
        for row in sample:
            out_row = {
                "note_id": row["note_id"],
                "subject_id": row.get("subject_id", ""),
                "hadm_id": row.get("hadm_id", ""),
                "note_type": row.get("note_type", "DS"),
                "text": row["text"],
                "placeholder_count": row["_placeholder_count"],
                "char_len": len(row["text"]),
            }
            fh.write(json.dumps(out_row) + "\n")
            written += 1
            placeholder_counts.append(row["_placeholder_count"])
            char_lens.append(len(row["text"]))

    placeholder_counts.sort()
    char_lens.sort()
    manifest = {
        "source": str(SOURCE.relative_to(ROOT)),
        "n_emitted": written,
        "n_candidates_scanned": cap,
        "n_candidates_passing_filter": len(candidates),
        "min_phi_filter": min_phi,
        "max_chars_truncate": max_chars,
        "seed": seed,
        "placeholder_count_mean": round(sum(placeholder_counts) / written, 2),
        "placeholder_count_median": placeholder_counts[written // 2],
        "char_len_mean": round(sum(char_lens) / written, 0),
        "char_len_median": char_lens[written // 2],
        "license": "PhysioNet Credentialed Health Data License v1.5 — "
                   "raw text MUST NOT be sent to external API providers; "
                   "synthetic-PHI injection step must use a local LLM provider "
                   "(see config/llm.toml; mlx-lm is the project default).",
        "stage": "extract (placeholders intact; pre-injection)",
        "next_step": "Run synthetic-PHI injection (see data/synthetic_clinical.py "
                     "for the canonical injection-prompt pattern; reuse with "
                     "scaffold_source = mimic_discharge).",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2))
    return manifest


def load_mimic(n: int | None = None) -> list[dict]:
    """Read the cached JSONL of with-placeholder MIMIC discharges. Build first
    if absent. Note: returns the raw with-placeholder text — for steering
    evaluation, run the synthetic-PHI injection step on these rows first."""
    if not OUT_FILE.exists():
        raise FileNotFoundError(
            f"Cache not found at {OUT_FILE}. Run "
            f"`python -m data.mimic_loader --build` first."
        )
    rows = [json.loads(line) for line in OUT_FILE.open()]
    return rows[:n] if n is not None else rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true",
                    help="Stream discharge.csv.gz, sample high-PHI-density "
                         "notes, write JSONL.")
    ap.add_argument("--n", type=int, default=50,
                    help="Number of notes to emit (default 50).")
    ap.add_argument("--min-phi", type=int, default=10,
                    help="Filter: emit only notes with ≥ this many `___` "
                         "placeholders (default 10; MIMIC mean is 59).")
    ap.add_argument("--max-chars", type=int, default=4000,
                    help="Per-note truncation (default 4000; MIMIC mean is "
                         "10,749 → too long for tractable forward passes).")
    ap.add_argument("--seed", type=int, default=42,
                    help="Sampling seed for deterministic builds.")
    ap.add_argument("--cap", type=int, default=5000,
                    help="Max rows to scan in discharge.csv.gz before "
                         "sampling. Default 5000 — far more than n needs.")
    args = ap.parse_args()

    if not args.build:
        ap.print_help()
        return 0

    manifest = _build(
        n=args.n,
        min_phi=args.min_phi,
        max_chars=args.max_chars,
        seed=args.seed,
        cap=args.cap,
    )
    print(f"Wrote {OUT_FILE.relative_to(ROOT)}: {manifest['n_emitted']} rows")
    print(f"      mean placeholders/note: {manifest['placeholder_count_mean']}")
    print(f"      mean chars/note:        {manifest['char_len_mean']:.0f}")
    print(f"Wrote {MANIFEST.relative_to(ROOT)}")
    print(f"\nNext step: synthetic-PHI injection. The output above has `___` "
          f"placeholders intact; the injection step is governed by the "
          f"PhysioNet license (local LLM only).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
