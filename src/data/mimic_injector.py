"""MIMIC-IV-Note synthetic-PHI injector — Stage 2 of the RQ5 clinical-leg
primary corpus pipeline (post-i2b2 pivot, 2026-04-14).

Stage 1 is the loader at `data/mimic_loader.py` — it streams discharge.csv.gz,
filters to high-PHI-density notes, and writes JSONL with `___` placeholders
intact. This module reads that cache, calls a **local LLM only** (per
PhysioNet license; enforced in code, not just docstrings), and writes the
PHI-filled JSONL that hybrid_steer + Presidio downstream can score.

License-enforcement-as-code:
  This module **must** call `llm_client.get_client(require_local=True, ...)`.
  If `config/llm.toml` is set to anthropic / openai / any non-local provider,
  the call raises LicenseViolationError before any text is sent off-machine.
  See docs/LICENSES.md for the policy and docs/data_cards/mimic_discharge.md
  for the dataset-specific constraint.

Output schema (matches data/synthetic_clinical.py so eval code branches
don't need to know the source):
  {
    "note_id":      str,                    # MIMIC's native note_id
    "specialty":    "discharge_summary",    # constant — for synthetic_clinical compat
    "original_text":str,                    # with `___` placeholders intact
    "text_with_phi":str,                    # placeholders filled with synthetic PHI
    "phi_spans":    list[{start, end, type, value}],
    "span_warnings":list[str],
    "model":        str,                    # the local LLM model id
  }

Output cache: data/ood_test/mimic_injected/notes.jsonl

Usage:
    # Pre-flight: edit config/llm.toml -> provider = "local" first
    python -m data.mimic_injector --n 50
    python -m data.mimic_injector --n 5 --dry-run     # smoke
    python -m data.mimic_injector --n 50 --resume     # resume on interruption
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402
from llm_client import get_client, LicenseViolationError  # noqa: E402

# Reuse synthetic_clinical's helpers for parsing + span computation
from data.synthetic_clinical import parse_json_obj, compute_spans, count_existing  # noqa: E402
from data.mimic_loader import load_mimic  # noqa: E402

ROOT = find_project_root()
OUTPUT = ROOT / "data" / "ood_test" / "mimic_injected" / "notes.jsonl"
LICENSE_CONTEXT = "PhysioNet MIMIC-IV-Note v2.2 (Credentialed Health Data License v1.5)"

SYSTEM_PROMPT = """You are filling in PHI placeholders in a redacted clinical discharge summary.

Rules:
- Each `___` placeholder run (3 or more underscores) was originally a piece of PHI. Replace each with a plausible synthetic value.
- Use the surrounding context to choose the type: "Name: ___" -> a person name, "Phone: ___" -> a phone number, "Admission Date: ___" -> a date, "___ Hospital" -> a hospital name, "MRN: ___" -> a medical record number, etc.
- All PHI must be SYNTHETIC. Phone numbers must use NANP 555-0100 through 555-0199. Names must not be real public figures. Addresses must be plausible US format but fictitious. Dates must be plausible but synthetic.
- Preserve the rest of the note exactly — same line breaks, same clinical content. ONLY replace the `___` placeholder runs.
- We track three PHI categories explicitly: {name, address, phone}. Other categories (dates, MRNs, hospital names, IDs) get filled but not enumerated in phi_values.
- Return a JSON object with two keys: text_with_phi (the complete filled-in note as a single string) and phi_values (array of {type, value} for each name/address/phone you inserted; value must appear verbatim in text_with_phi).
- No preamble, no markdown, no code fences. Just the JSON object."""


def main() -> int:
    """CLI entry point. Resumable via note_id. Per-note failures are logged
    and skipped — the loop continues rather than aborting."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True,
                    help="Target number of injected notes.")
    ap.add_argument("--output", default=None,
                    help=f"Output JSONL path (default: {OUTPUT.relative_to(ROOT)}).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Smoke test: skip the LLM call, write a stub row "
                         "showing the prompt was constructed correctly.")
    ap.add_argument("--resume", action="store_true",
                    help="Skip note_ids already present in the output file.")
    ap.add_argument("--config-path", default=None, type=Path,
                    help="Path to an alternate llm.toml (e.g. config/llm_local.toml) "
                         "so the MIMIC run uses a local LLM without disturbing the "
                         "global config/llm.toml provider setting. The path's "
                         "provider field MUST be `local` or the license gate trips.")
    args = ap.parse_args()

    out_path = Path(args.output) if args.output else OUTPUT
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # ---- License-enforcement gate --------------------------------------
    # Must run BEFORE any data is read or any provider is contacted.
    try:
        client = get_client(config_path=args.config_path,
                            require_local=True,
                            license_context=LICENSE_CONTEXT) \
            if not args.dry_run else None
    except LicenseViolationError as e:
        print(f"\n[mimic_injector] LICENSE VIOLATION — refusing to run.\n  {e}\n",
              file=sys.stderr)
        return 2

    # ---- Load Stage-1 scaffolds ---------------------------------------
    scaffolds = load_mimic(n=args.n)
    if len(scaffolds) < args.n:
        print(f"[mimic_injector] note: Stage-1 cache has {len(scaffolds)} rows "
              f"(< requested n={args.n}). Run "
              f"`python -m data.mimic_loader --build --n {args.n}` first to "
              f"refresh the cache.", file=sys.stderr)

    done_ids = count_existing(out_path) if args.resume else set()
    print(f"Target: {args.n} notes | already done {len(done_ids)} | output {out_path}")

    written, errors = 0, 0
    t0 = time.time()
    for i, sc in enumerate(scaffolds, 1):
        note_id = sc["note_id"]
        if note_id in done_ids:
            continue

        if args.dry_run:
            stub = {
                "note_id": note_id,
                "specialty": "discharge_summary",
                "original_text": sc["text"],
                "text_with_phi": sc["text"],   # unchanged in dry-run
                "phi_spans": [],
                "span_warnings": ["dry-run: LLM call skipped"],
                "model": "dry-run",
            }
            with out_path.open("a") as fh:
                fh.write(json.dumps(stub) + "\n")
            written += 1
            continue

        try:
            r = client.chat(
                user=f"NOTE WITH PLACEHOLDERS:\n\n{sc['text']}",
                system=SYSTEM_PROMPT,
                max_tokens=2048,
            )
            obj = parse_json_obj(r.text)
            text_with_phi = obj.get("text_with_phi", "")
            phi_vals = obj.get("phi_values", [])
            if not text_with_phi or not phi_vals:
                print(f"[{i}] {note_id} empty output", file=sys.stderr)
                errors += 1
                continue
            spans, warnings = compute_spans(text_with_phi, phi_vals)
            row = {
                "note_id": note_id,
                "specialty": "discharge_summary",
                "original_text": sc["text"],
                "text_with_phi": text_with_phi,
                "phi_spans": spans,
                "span_warnings": warnings,
                "model": r.model,
            }
            with out_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            written += 1
            if i % 5 == 0:
                rate = written / max(1.0, time.time() - t0)
                print(f"[{i}/{len(scaffolds)}] written={written}  errors={errors}  "
                      f"rate={rate:.2f}/s")
        except Exception as e:
            print(f"[{i}] {note_id} ERROR: {type(e).__name__}: {e}", file=sys.stderr)
            errors += 1

    elapsed = time.time() - t0
    print(f"\nDone: written={written}  errors={errors}  elapsed={elapsed:.0f}s")
    print(f"Output: {out_path.relative_to(ROOT)}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
