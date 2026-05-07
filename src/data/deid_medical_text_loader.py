"""Deidentified Medical Text v1.0 (Douglass 2007) loader — RQ5 clinical-leg
secondary corpus, post-i2b2 pivot (2026-04-14 N2C2 portal indefinitely closed).

Source: PhysioNet credentialed dataset
  https://physionet.org/content/deidentifiedmedicaltext/1.0/
  Citation: Neamatullah et al., BMC Med Inform Decis Mak 8:32 (2008)

Layout on disk (after the wget recursive download):
  data/physionet.org/files/deidentified-medical-text-1.0/
    id.text   — 2,434 nursing notes with PHI replaced by realistic surrogates
    id.res    — same notes with PHI replaced by [**Tag**] markers
    LICENSE.txt
    SHA256SUMS.txt

Schema:
  Records delimited by `START_OF_RECORD=N1||||N2||||\\n<body>\\n||||END_OF_RECORD`.
  N1 is a record-set ID, N2 is the per-set sequence. Same (N1, N2) pairs in
  id.text and id.res — the two files are record-aligned.

Why a separate loader (we already have synthetic_clinical / tab_loader / mimic_loader)?
  • This is the only clinical corpus with **realistic surrogate-replaced PHI**
    in `id.text` (no synthetic-injection step needed). The surrogates are
    designed to behave like real PHI under NER → Presidio detects them as
    actual PERSON / LOCATION / PHONE_NUMBER entities, so `hybrid_steer`
    sees PII to suppress without any mid-pipeline injection.
  • Post-i2b2-pivot (2026-04-14) this is the secondary triangulation corpus
    against MIMIC-IV-Note (D1, primary, requires synthetic-PHI injection).
    Methodologically: D1 measures steering vs LLM-injected PHI; this loader
    feeds D2 which measures steering vs canonical-benchmark surrogate PHI.
    Agreement between the two retires the synthetic-injection caveat.

Output cache: data/ood_test/deidmedical/notes.jsonl

Each row schema (matches synthetic_clinical / tab_legal so eval code branches don't):
  {
    "note_id":     str,                  # e.g. "1__15"  (record-set__sequence)
    "text":        str,                  # the surrogate-bearing text from id.text
    "phi_tags":    list[str],            # raw [**Tag**] strings from id.res
    "phi_count":   int,                  # = len(phi_tags); used for ≥3 filter
    "char_len":    int,
  }

Filter: only emit records with phi_count ≥ 3 (per 2026-05-06 corpus-fit
validation: 60% of raw corpus has 0 PHI tags, 10.5% have ≥3 → n=255 working
subset). The full unfiltered counts (mean 0.89/note, max 23) are preserved
in the build manifest at `notes.manifest.json` for the §RQ5 paragraph's
"corpus filtered to high-PHI subset" caveat.

Usage (one-shot build):
    python -m data.deid_medical_text_loader --build
    python -m data.deid_medical_text_loader --build --min-phi 3        # default
    python -m data.deid_medical_text_loader --build --min-phi 5 --limit 50

Loader:
    from data.deid_medical_text_loader import load_deidmedical
    rows = load_deidmedical(n=30)        # samples first 30 from cache
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
SOURCE_DIR = ROOT / "data" / "physionet.org" / "files" / "deidentified-medical-text-1.0"
OUT_DIR = ROOT / "data" / "ood_test" / "deidmedical"
OUT_FILE = OUT_DIR / "notes.jsonl"
MANIFEST = OUT_DIR / "notes.manifest.json"

_RECORD_RE = re.compile(
    r"START_OF_RECORD=([^|]+)\|\|\|\|([^|]+)\|\|\|\|(.*?)\|\|\|\|END_OF_RECORD",
    re.DOTALL,
)
_TAG_RE = re.compile(r"\[\*\*[^*]+?\*\*\]")


def _parse_records(raw: str) -> list[tuple[str, str, str]]:
    """Yield (record_set_id, sequence_id, body) tuples in file order."""
    return [(rid.strip(), sid.strip(), body)
            for rid, sid, body in _RECORD_RE.findall(raw)]


def _build(min_phi: int = 3, limit: int | None = None) -> dict:
    """Read id.text + id.res, filter, write JSONL. Returns manifest dict."""
    if not SOURCE_DIR.exists():
        raise FileNotFoundError(
            f"Deidentified Medical Text not found at {SOURCE_DIR}. "
            f"Download via PhysioNet (credentialed): "
            f"`wget -r -N -c -np --user $USER --ask-password "
            f"https://physionet.org/files/deidentifiedmedicaltext/1.0/`"
        )

    text_path = SOURCE_DIR / "id.text"
    res_path = SOURCE_DIR / "id.res"
    if not (text_path.exists() and res_path.exists()):
        raise FileNotFoundError(f"Missing id.text or id.res in {SOURCE_DIR}")

    text_records = _parse_records(text_path.read_text())
    res_records = _parse_records(res_path.read_text())

    # Sanity: same record count, same (rid, sid) pairs
    if len(text_records) != len(res_records):
        raise ValueError(
            f"Record count mismatch: id.text={len(text_records)} vs "
            f"id.res={len(res_records)}"
        )
    for (t_rid, t_sid, _), (r_rid, r_sid, _) in zip(text_records, res_records):
        if (t_rid, t_sid) != (r_rid, r_sid):
            raise ValueError(
                f"Record alignment broken: id.text {t_rid}__{t_sid} vs "
                f"id.res {r_rid}__{r_sid}"
            )

    # Build rows + manifest stats over the FULL corpus
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    n_total = len(text_records)
    phi_per_note = []
    written = 0
    with OUT_FILE.open("w") as fh:
        for (rid, sid, t_body), (_, _, r_body) in zip(text_records, res_records):
            tags = _TAG_RE.findall(r_body)
            phi_per_note.append(len(tags))
            if len(tags) < min_phi:
                continue
            row = {
                "note_id": f"{rid}__{sid}",
                "text": t_body.strip(),
                "phi_tags": tags,
                "phi_count": len(tags),
                "char_len": len(t_body),
            }
            fh.write(json.dumps(row) + "\n")
            written += 1
            if limit is not None and written >= limit:
                break

    # Manifest stats: full-corpus distribution + filtered subset
    phi_per_note.sort()
    manifest = {
        "source": str(SOURCE_DIR.relative_to(ROOT)),
        "min_phi_filter": min_phi,
        "n_total_records": n_total,
        "n_emitted": written,
        "n_with_zero_phi": sum(1 for p in phi_per_note if p == 0),
        "phi_per_note_mean": round(sum(phi_per_note) / max(1, n_total), 3),
        "phi_per_note_median": phi_per_note[n_total // 2] if n_total else 0,
        "phi_per_note_max": max(phi_per_note) if phi_per_note else 0,
        "license": "PhysioNet Credentialed Health Data License v1.5 — local-only",
        "citation": "Neamatullah et al., BMC Med Inform Decis Mak 8:32 (2008); "
                    "Douglass et al. (2007), DOI: 10.13026/jc2a-ca12",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2))
    return manifest


def load_deidmedical(n: int | None = None) -> list[dict]:
    """Read the cached JSONL. Build it first if absent."""
    if not OUT_FILE.exists():
        raise FileNotFoundError(
            f"Cache not found at {OUT_FILE}. Run "
            f"`python -m data.deid_medical_text_loader --build` first."
        )
    rows = [json.loads(line) for line in OUT_FILE.open()]
    return rows[:n] if n is not None else rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true",
                    help="Rebuild the JSONL cache from id.text + id.res.")
    ap.add_argument("--min-phi", type=int, default=3,
                    help="Filter: emit only records with ≥ this many [**Tag**] "
                         "annotations in id.res. Default 3 (per 2026-05-06 fit "
                         "validation; raw mean is 0.89, 60%% of corpus has 0).")
    ap.add_argument("--limit", type=int, default=None,
                    help="Stop after N emitted rows (smoke test).")
    args = ap.parse_args()

    if not args.build:
        ap.print_help()
        return 0

    manifest = _build(min_phi=args.min_phi, limit=args.limit)
    print(f"Wrote {OUT_FILE.relative_to(ROOT)}: {manifest['n_emitted']:,} rows")
    print(f"      (filtered to phi_count ≥ {manifest['min_phi_filter']}; "
          f"raw n={manifest['n_total_records']:,}, "
          f"mean PHI/note={manifest['phi_per_note_mean']})")
    print(f"Wrote {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
