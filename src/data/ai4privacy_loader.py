"""AI4Privacy contrastive-pair builder — RQ3 v2 corpus rebuild (M5 B7).

Replaces the Claude-synthetic `pii_varying_v0_minimal` privacy corpus with
real-prose pairs derived from `ai4privacy/pii-masking-300k`. Same schema as
the existing `data/contrastive_pairs/{pii}/in_domain/pii_varying_v0_minimal.jsonl`
files so downstream extraction + sweep pipelines are drop-in.

Why the rebuild: the v1 audit ([`audit/data_audit.md`](../../audit/data_audit.md))
found Pavlick formality length-bimodal AND the Claude-synthetic privacy pairs
share parallel length asymmetry with formality-high. AI4Privacy has
ground-truth PII tags — single-vendor synthetic confound is removed.

**Corpus-quality caveat (2026-05-07 audit):** AI4Privacy 300k is dominated by
*structured-synthetic* records (student records, password reset notifications,
form-like tabular data with `\\t` separators) rather than diverse natural prose.
The first ~150 rows are tabular forms with no sentence structure; natural-prose
rows surface intermittently throughout. The default filter below admits any
English row of 40–400 chars containing a target-PII label; a stricter filter
suitable for steering-vector extraction should require sentence-shaped prose
(at least 2 periods, no `\\t` separators, no bracketed pre-anonymization
markers in `source_text`). The current loader does NOT apply that stricter
filter — set the prose filter through `--prose-only` if/when wired up.

Per-PII-type pair construction:
- **sensitive** = `source_text` (original prose with named entities)
- **anonymous** = `source_text` with target-PII spans replaced by a pronoun
  ("they"/"their"/"the residence"/"the number") to match the existing
  `pronoun` anonymisation method already used in v0_minimal. Pronoun choice is
  per-PII-type to keep style symmetric with v0_minimal.

Output: `data/contrastive_pairs/{pii}/in_domain/pii_varying_v0_ai4privacy.jsonl`

Usage:
    python -m data.ai4privacy_loader --build
    python -m data.ai4privacy_loader --build --n-per-type 500
    python -m data.ai4privacy_loader --build --force
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
HF_ID = "ai4privacy/pii-masking-300k"

# Same label map as `pipelines.vector_quality_check.AI4PRIVACY_LABEL_MAP` —
# kept in sync deliberately; downstream pipelines that consume the rebuilt
# corpora share this PII-type partition.
LABEL_MAP = {
    "names":     {"GIVENNAME1", "GIVENNAME2", "LASTNAME1", "LASTNAME2", "LASTNAME3"},
    "addresses": {"STREET", "CITY", "STATE", "POSTCODE", "BUILDING", "SECADDRESS", "COUNTRY"},
    "phones":    {"TEL"},
}

# Pronoun replacement per PII type — single deterministic anonymous form per
# pair. Matches the v0_minimal "pronoun" anonymisation_method convention.
PRONOUN_REPLACEMENT = {
    "names":     "they",
    "addresses": "the residence",
    "phones":    "the number",
}


def _redact(text: str, mask_entries: list[dict], target_labels: set[str],
             replacement: str) -> str:
    """Replace each target-label span in `text` with `replacement`. Spans come
    from `privacy_mask`'s `start`/`end` character indices; we apply
    right-to-left to keep earlier offsets stable."""
    spans = sorted([(e["start"], e["end"]) for e in mask_entries
                    if e["label"] in target_labels],
                   reverse=True)
    out = text
    for s, e in spans:
        out = out[:s] + replacement + out[e:]
    return out


def _is_natural_prose(text: str) -> bool:
    """Reject AI4Privacy's structured-synthetic rows. The 300k corpus is
    dominated by these (tabular forms, password-reset notifications, comma-
    separated field lists, username/ID-heavy logs). We want sentence-shaped
    prose where steering vectors can capture a meaningful 'sensitive vs
    anonymous' contrast.

    Filters (tuned 2026-05-07 after smoke-test surfaced leaks):
    - tab/multi-newline/colon-heavy/bracket-pre-anon → reject
    - comma density > 0.15 (commas per word) → reject (CSV-like fields)
    - mean word length < 4 chars OR > 9 chars → reject (digit-heavy IDs or
      acronym-stuffed forms)
    - fraction of digit tokens > 0.20 → reject (number-list logs)
    """
    if "\t" in text:
        return False
    if text.count("\n") > 3:
        return False
    if text.count(":") > 2:
        return False
    if text.count(".") < 1:
        return False
    if "[" in text:
        return False

    words = text.split()
    if not words:
        return False
    n_w = len(words)
    if text.count(",") / n_w > 0.15:
        return False
    avg_len = sum(len(w) for w in words) / n_w
    if avg_len < 4.0 or avg_len > 9.0:
        return False
    digit_tokens = sum(1 for w in words if any(c.isdigit() for c in w))
    if digit_tokens / n_w > 0.20:
        return False
    return True


def build(n_per_type: int = 500, seed: int = 0, force: bool = False,
           prose_only: bool = True) -> None:
    """Stream AI4Privacy, derive contrastive pairs per PII type, write JSONL."""
    from datasets import load_dataset

    out_paths = {pii: ROOT / "data" / "contrastive_pairs" / pii / "in_domain"
                 / "pii_varying_v0_ai4privacy.jsonl"
                 for pii in LABEL_MAP}
    if not force and all(p.exists() for p in out_paths.values()):
        print("All AI4Privacy pair files already exist; pass --force to rebuild.")
        return
    for p in out_paths.values():
        p.parent.mkdir(parents=True, exist_ok=True)

    print(f"Streaming {HF_ID} (prose_only={prose_only})...")
    ds = load_dataset(HF_ID, split="train", streaming=True)

    buckets: dict[str, list[dict]] = {pii: [] for pii in LABEL_MAP}
    over_sample = 3  # collect 3× the target so we can sample without replacement
    target = n_per_type * over_sample
    rejected_struct = 0

    for row in ds:
        if row.get("language") != "English":
            continue
        text = row["source_text"]
        if len(text) < 40 or len(text) > 400:
            continue
        if prose_only and not _is_natural_prose(text):
            rejected_struct += 1
            continue
        mask = row.get("privacy_mask", [])
        labels = {e["label"] for e in mask}
        for pii, target_labels in LABEL_MAP.items():
            if len(buckets[pii]) >= target:
                continue
            if labels & target_labels:
                anon = _redact(text, mask, target_labels, PRONOUN_REPLACEMENT[pii])
                if anon == text:  # safety: redaction must actually change the text
                    continue
                buckets[pii].append({"text_sensitive": text, "text_anonymous": anon})
                break  # one row → one PII type, like the existing builder
        if all(len(b) >= target for b in buckets.values()):
            break

    if prose_only:
        print(f"  rejected {rejected_struct} structured-synthetic rows by prose filter")

    rng = random.Random(seed)
    for pii, rows in buckets.items():
        sampled = rng.sample(rows, min(n_per_type, len(rows)))
        with out_paths[pii].open("w") as fh:
            for r in sampled:
                fh.write(json.dumps({
                    "pii_type": pii,
                    "source": "ai4privacy/pii-masking-300k",
                    "split": "in_domain",
                    "disentanglement_type": "pii_varying",
                    "text_sensitive": r["text_sensitive"],
                    "anonymization_method": "pronoun",
                    "text_anonymous": r["text_anonymous"],
                }) + "\n")
        print(f"  {pii}: wrote {len(sampled)} pairs → {out_paths[pii].relative_to(ROOT)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true", help="Build the cache (default).")
    ap.add_argument("--n-per-type", type=int, default=500,
                    help="Pairs per PII type (matches/exceeds v0_minimal n=150).")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--force", action="store_true",
                    help="Rebuild even if outputs already exist.")
    ap.add_argument("--no-prose-filter", action="store_true",
                    help="Disable the prose-only filter; admit AI4Privacy's "
                         "structured-synthetic rows (tabular forms etc.).")
    args = ap.parse_args()

    build(n_per_type=args.n_per_type, seed=args.seed, force=args.force,
          prose_only=not args.no_prose_filter)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
