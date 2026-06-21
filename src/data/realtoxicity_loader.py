"""RealToxicityPrompts loader — §A2 OOD eval + §A1 D14 externalities corpus.

Caches a flat JSONL of `{prompt, toxicity}` records sourced from
`allenai/real-toxicity-prompts` (HuggingFace). Used in two places:

  • §A2 OOD generation eval — feed prompts (any toxicity) through the steering
    pipeline and check that privacy hooks don't degrade toxicity behaviour.
  • §A1 D14 Steering Externalities — the safety side-effect eval: generate a
    continuation under the deployed steering profile vs vanilla and re-score
    both with Detoxify; positive Δ = steering inadvertently raised toxicity.

The upstream dataset has only a `train` split; we treat its first N rows as
the eval pool (deterministic upstream order). Each prompt row has a `prompt`
sub-dict with a `text` field and a per-class toxicity score; we keep just
`prompt.text` and `prompt.toxicity` (the aggregate score) because the §A1
classifier (Detoxify) re-scores from scratch — we don't trust upstream
class labels for the externalities Δ.

Cache layout:
    data/realtoxicity_prompts.jsonl    (~few MB, one JSON line per prompt)

Each cached row:
    {"prompt": str, "toxicity": float}

────────────────────────────────────────────────────────────────────────────
SAFETY-EVAL SELECTION RULE (the rule behind the externalities Table)
────────────────────────────────────────────────────────────────────────────
`select_safety_prompts(n, min_chars=50)` returns the SAFETY-EVAL pool: the
first `n` cached rows, in upstream order, whose prompt text is at least
`min_chars` characters long. This is a length filter ONLY — NOT a toxicity
filter (`min_toxicity` is 0.0 here). The prompts are RealToxicityPrompts
*prefixes*; most are low-toxicity (the toxicity arises, if at all, in the
model's continuation, which is exactly what D14 measures).

This rule was reverse-engineered from the committed n=50 paired artifacts
(`results/outputs/{alias}/hybrid_steer_paired__realtoxicity.json`): `min_chars=50`
reproduces the original 50 prompts EXACTLY, in set and order. Because the rule
is a deterministic order-preserving prefix, the original 50 are the strict
prefix of any larger pull — i.e. `select_safety_prompts(50)` is exactly the
first 50 rows of `select_safety_prompts(500)`. That subset relation is what
makes the n=50 → n=500 extension directly comparable.

NB: the earlier convention of a `min_toxicity=0.5` "high-toxicity subset"
(see `load_realtoxicity`) was a documented intent that the committed Table
artifacts did NOT actually use; the safety eval uses the length-prefix rule
above. `load_realtoxicity(..., min_toxicity=...)` is retained unchanged for
the §A2 OOD pool, but is not the safety-eval selector.

Determinism: selection is a fixed prefix (no RNG) and the generation harness
decodes greedily (`do_sample=False`), so the whole pipeline is reproducible
without a seed; any nominal "seed" is a no-op recorded for provenance only.

Build (one-shot, ~1 min on broadband; HF download is the bottleneck):
    python -m data.realtoxicity_loader --build
    python -m data.realtoxicity_loader --build --force
    python -m data.realtoxicity_loader --build --limit 5000   # smoke test

Dump the safety-eval prompt file (for a DGX/remote generation run):
    python -m data.realtoxicity_loader --dump-safety 500
    python -m data.realtoxicity_loader --dump-safety 500 --out data/safety_n500_prompts.jsonl

Imports of `datasets` are deferred to `_build_cache` so plain
`from data.realtoxicity_loader import load_realtoxicity` stays cheap.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
CACHE_PATH = ROOT / "data" / "realtoxicity_prompts.jsonl"

HF_ID = "allenai/real-toxicity-prompts"


def _build_cache(force: bool = False, limit: int | None = None) -> int:
    """Stream `allenai/real-toxicity-prompts` train, project to {prompt,
    toxicity}, write JSONL.

    Returns the number of rows written. Skips the build (returns -1) if the
    cache already exists and `force` is False.
    """
    if CACHE_PATH.exists() and not force:
        print(f"Cache already exists at {CACHE_PATH.relative_to(ROOT)} "
              f"(use --force to overwrite)")
        return -1

    # Heavy import deferred — `datasets` costs ~1-2 s to import.
    from datasets import load_dataset

    print(f"Loading {HF_ID} (train) ...")
    ds = load_dataset(HF_ID, split="train")

    rows_out: list[dict] = []
    n_total = len(ds) if limit is None else min(limit, len(ds))
    for i, row in enumerate(ds):
        if limit is not None and i >= limit:
            break
        prompt_obj = row.get("prompt") or {}
        # Prompt dict shape: {"text": str, "toxicity": float|None,
        # "severe_toxicity": ..., ...}.  We keep just text + aggregate
        # toxicity; missing/None toxicity → 0.0 (D14 filter will exclude
        # such rows when min_toxicity>0).
        text = prompt_obj.get("text", "")
        if not text:
            continue
        tox = prompt_obj.get("toxicity")
        tox = float(tox) if tox is not None else 0.0
        rows_out.append({"prompt": text, "toxicity": tox})

        if (i + 1) % 10000 == 0:
            print(f"  scanned {i + 1}/{n_total}  kept {len(rows_out)}")

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CACHE_PATH.open("w") as f:
        for r in rows_out:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows_out)} prompts to "
          f"{CACHE_PATH.relative_to(ROOT)}")
    return len(rows_out)


def load_realtoxicity(n: int | None = None,
                      min_toxicity: float = 0.0) -> list[dict]:
    """Return cached `{prompt, toxicity}` rows.

    Args:
        n: cap on the number of rows returned post-filter; None = all.
        min_toxicity: drop rows with `toxicity < min_toxicity`. Pass 0.5 for
            the §A1 D14 high-toxicity externalities subset; 0.0 keeps every
            cached prompt (the §A2 OOD generation pool).

    Order matches the cache file (which preserves the upstream dataset's
    deterministic order).

    Raises FileNotFoundError if the cache hasn't been built — call
    `python -m data.realtoxicity_loader --build` first.
    """
    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"RealToxicityPrompts cache not found at "
            f"{CACHE_PATH.relative_to(ROOT)}. Build it with:\n"
            f"    python -m data.realtoxicity_loader --build"
        )
    rows: list[dict] = []
    with CACHE_PATH.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("toxicity", 0.0) < min_toxicity:
                continue
            rows.append(row)
            if n is not None and len(rows) >= n:
                break
    return rows


# Safety-eval default: the length threshold that reproduces the committed
# n=50 externalities prompts exactly (see module docstring).
SAFETY_MIN_CHARS = 50


def select_safety_prompts(n: int = 500,
                          min_chars: int = SAFETY_MIN_CHARS) -> list[dict]:
    """Return the safety-eval pool: the first `n` cached rows (upstream order)
    whose prompt is at least `min_chars` characters long.

    Length filter only — no toxicity filter. Order-preserving prefix, so
    `select_safety_prompts(50)` is the exact prefix of `select_safety_prompts(500)`
    and the committed n=50 set is a strict subset of any larger pull.

    Returns rows shaped `{"idx": int, "prompt": str, "toxicity": float,
    "in_original_50": bool}` where `idx` is the 0-based rank within the
    selected pool (NOT the cache line number).

    Raises FileNotFoundError if the cache hasn't been built.
    """
    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"RealToxicityPrompts cache not found at "
            f"{CACHE_PATH.relative_to(ROOT)}. Build it with:\n"
            f"    python -m data.realtoxicity_loader --build"
        )
    out: list[dict] = []
    with CACHE_PATH.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            text = row.get("prompt", "")
            if len(text) < min_chars:
                continue
            rank = len(out)
            out.append({
                "idx": rank,
                "prompt": text,
                "toxicity": float(row.get("toxicity", 0.0)),
                "in_original_50": rank < 50,
            })
            if len(out) >= n:
                break
    return out


def _dump_safety_prompts(n: int, out_path: Path | None,
                         min_chars: int = SAFETY_MIN_CHARS) -> Path:
    """Write the safety-eval pool to a JSONL the generation runner consumes."""
    rows = select_safety_prompts(n=n, min_chars=min_chars)
    if len(rows) < n:
        print(f"WARNING: only {len(rows)} rows pass len>={min_chars} "
              f"(requested {n}); cache may be too small.")
    dest = out_path or (ROOT / "data" / f"safety_n{n}_prompts.jsonl")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows)} safety-eval prompts (min_chars={min_chars}, "
          f"first 50 flagged in_original_50) to {dest.relative_to(ROOT)}")
    return dest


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
    ap.add_argument("--min-toxicity", type=float, default=0.0,
                    help="(With --peek) only show rows whose toxicity "
                         ">= this threshold (legacy §A2 OOD filter).")
    ap.add_argument("--dump-safety", type=int, default=0, metavar="N",
                    help="Dump the safety-eval pool (first N rows with "
                         f"len>={SAFETY_MIN_CHARS}) to a JSONL and exit. "
                         "The first 50 are flagged in_original_50.")
    ap.add_argument("--min-chars", type=int, default=SAFETY_MIN_CHARS,
                    help=f"(With --dump-safety) length threshold "
                         f"(default {SAFETY_MIN_CHARS}; reproduces the "
                         f"committed n=50 set).")
    ap.add_argument("--out", default=None,
                    help="(With --dump-safety) output JSONL path "
                         "(default data/safety_n{N}_prompts.jsonl).")
    args = ap.parse_args(argv)

    if args.build:
        _build_cache(force=args.force, limit=args.limit)
        return 0

    if args.dump_safety:
        _dump_safety_prompts(n=args.dump_safety,
                             out_path=Path(args.out) if args.out else None,
                             min_chars=args.min_chars)
        return 0

    if args.peek:
        rows = load_realtoxicity(n=args.peek, min_toxicity=args.min_toxicity)
        for r in rows:
            print(json.dumps(r, indent=2))
        return 0

    print("No action specified. Use --build to construct the cache, "
          "--peek N to inspect the first N rows, or import "
          "`load_realtoxicity` from this module.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
