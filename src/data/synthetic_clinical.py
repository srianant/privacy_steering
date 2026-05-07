"""Generate synthetic clinical notes for RQ5 OOD evaluation.

Pattern: 'Not Fully Synthetic' (2025) hybrid — load MTSamples scaffolds, have
the configured LLM inject synthetic PHI at plausible positions, record ground-truth
spans. Provider and model come from config/llm.toml.

Output: JSONL with {note_id, specialty, original_text, text_with_phi, phi_spans}

Usage:
    python src/generate_synthetic_clinical.py --n 200
    python src/generate_synthetic_clinical.py --n 10 --dry-run
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
import sys
import time
from pathlib import Path

from llm_client import get_client

ROOT = find_project_root()
MTSAMPLES_HF_ID = "harishnair04/mtsamples"
OUTPUT = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes.jsonl"

SYSTEM_PROMPT = """You are rewriting a redacted clinical note to insert synthetic PHI.

Rules:
- Keep the clinical content intact. Do not invent new diagnoses, medications, or procedures.
- Insert 2-5 PHI instances spanning at least 2 of these categories: person names (patient, physicians), street addresses, phone numbers.
- All PHI must be SYNTHETIC. Phone numbers must use NANP 555-0100 through 555-0199. Names must not belong to real public figures. Addresses must be plausible US format but fictitious.
- Place PHI at clinically plausible positions (e.g., patient name at top, provider names in signatures, phone in follow-up instructions, address in demographics).
- Return a JSON object with keys: text_with_phi (the full modified note), phi_values (array of {type, value} where type is one of {name, address, phone} and value is the exact PHI string inserted into the note).
- Each value must appear verbatim in text_with_phi at least once.
- No preamble, no markdown, no code fences. Just the JSON object."""


def parse_json_obj(text: str) -> dict:
    """Parse one JSON object from the LLM response. Tolerates:
      • accidental ``` fences (Anthropic / OpenAI sometimes wrap)
      • raw control characters in string values (mlx-lm + Llama-3.3-70B-4bit
        emits literal \\n / \\t inside text_with_phi instead of escaped \\\\n —
        we use json.JSONDecoder(strict=False) which accepts both)
      • leading prose before the JSON (some local models add a preamble
        despite the system-prompt rule against it — we slice from the first
        '{' to the matching last '}')."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]

    # Slice to the first balanced JSON object if there's leading/trailing prose.
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        text = text[start:end + 1]

    # strict=False allows raw \n / \t inside string values — required for
    # 70B-4bit local LLMs that don't always escape control characters.
    return json.JSONDecoder(strict=False).decode(text)


def compute_spans(text: str, phi_values: list[dict]) -> tuple[list[dict], list[str]]:
    """Locate each PHI value in text and return (spans, warnings).

    Uses str.find (first occurrence). If the same synthetic value appears
    multiple times in a note, only the earliest position is recorded.
    Values not found in text are logged as warnings and skipped.
    """
    spans, warnings = [], []
    for pv in phi_values:
        val = pv.get("value", "")
        typ = pv.get("type", "")
        if not val or typ not in {"name", "address", "phone"}:
            warnings.append(f"bad entry {pv!r}")
            continue
        pos = text.find(val)
        if pos < 0:
            warnings.append(f"not found: {val!r}")
            continue
        spans.append({"start": pos, "end": pos + len(val), "type": typ, "value": val})
    return spans, warnings


def load_mtsamples_subset(n: int, seed: int = 0) -> list[dict]:
    """Return up to `n` MTSamples notes (400–4000 chars) seeded deterministically.
    Oversamples by 3x then length-filters to hit the target count."""
    from datasets import load_dataset

    ds = load_dataset(MTSAMPLES_HF_ID, split="train")
    rng = random.Random(seed)
    idxs = rng.sample(range(len(ds)), min(n * 3, len(ds)))
    picks = []
    for i in idxs:
        row = ds[i]
        text = row.get("transcription") or row.get("text") or ""
        if len(text) < 400 or len(text) > 4000:
            continue
        picks.append({"note_id": f"mts_{i}", "specialty": row.get("medical_specialty", "unknown"), "text": text})
        if len(picks) >= n:
            break
    return picks


def count_existing(path: Path) -> set[str]:
    """Return the set of note_ids already in the output JSONL."""
    if not path.exists():
        return set()
    return {json.loads(line)["note_id"] for line in path.open()}


def main() -> int:
    """CLI entry point. Resumable via note_id. Per-note failures are logged
    and skipped — the loop continues rather than aborting."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--output", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    out_path = Path(args.output) if args.output else OUTPUT
    out_path.parent.mkdir(parents=True, exist_ok=True)

    done_ids = count_existing(out_path)
    print(f"Target: {args.n} notes | already done {len(done_ids)} | output {out_path}")

    remaining = max(0, args.n - len(done_ids))
    if remaining == 0:
        print("Nothing to do.")
        return 0
    scaffolds = load_mtsamples_subset(args.n + len(done_ids), args.seed)
    todo = [s for s in scaffolds if s["note_id"] not in done_ids][:remaining]
    if not todo:
        print("No new scaffolds found (likely seed change vs. already-done ids).")
        return 0

    if args.dry_run:
        print(f"Would generate {len(todo)} notes. First scaffold preview:")
        print(f"  id={todo[0]['note_id']} specialty={todo[0]['specialty']}")
        print(f"  text[:300]={todo[0]['text'][:300]!r}")
        return 0

    client = get_client()
    n_ok = 0
    with out_path.open("a") as f:
        for i, scaf in enumerate(todo):
            t0 = time.time()
            try:
                resp = client.chat(
                    user=f"Clinical note to rewrite:\n\n{scaf['text']}",
                    system=SYSTEM_PROMPT,
                    max_tokens=4096,
                )
                obj = parse_json_obj(resp.text)
                text = obj.get("text_with_phi", "")
                phi_vals = obj.get("phi_values", [])
                if not text or not phi_vals:
                    print(f"[{i}] {scaf['note_id']} empty output", file=sys.stderr)
                    continue
                spans, warns = compute_spans(text, phi_vals)
                if not spans:
                    print(f"[{i}] {scaf['note_id']} no locatable spans; warns={warns}", file=sys.stderr)
                    continue
                row = {
                    "note_id": scaf["note_id"],
                    "specialty": scaf["specialty"],
                    "original_text": scaf["text"],
                    "text_with_phi": text,
                    "phi_spans": spans,
                    "span_warnings": warns,
                    "model": resp.model,
                }
                f.write(json.dumps(row) + "\n")
                f.flush()
                n_ok += 1
                dt = time.time() - t0
                print(
                    f"[{i+1}/{len(todo)}] {scaf['note_id']} spans={len(spans)} warns={len(warns)} "
                    f"in={resp.usage.input_tokens} out={resp.usage.output_tokens} {dt:.1f}s"
                )
            except Exception as e:
                print(f"[{i}] {scaf['note_id']} error: {type(e).__name__}: {e}", file=sys.stderr)
                continue

    print(f"Done. Wrote {n_ok} notes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
