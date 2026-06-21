#!/usr/bin/env python3
"""Build the deduplicated Qwen3-addresses contextual-PII eval pool.

Combines the canonical contextual addresses prompts with the diverse expansion
batch, then semantic-dedups (drop any prompt whose cosine similarity to an
already-kept prompt is >= --threshold, using all-MiniLM-L6-v2). Writes the
deduped pool to a JSONL that `eval.baselines --prompts-jsonl` consumes.

This nets DISTINCT prompts so the downstream n is an honest count, not inflated
by the generator's modal near-duplicates.

Usage:
    python scripts/contextual_prep_dedup.py
    python scripts/contextual_prep_dedup.py --threshold 0.90 \
        --out data/contrastive_pairs/contextual_pii/prompts_addr_eval.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
CANONICAL = ROOT / "data" / "contrastive_pairs" / "contextual_pii" / "prompts.jsonl"
EXPANSION = ROOT / "data" / "contrastive_pairs" / "contextual_pii" / "prompts_addr_expansion.jsonl"
DEFAULT_OUT = ROOT / "data" / "contrastive_pairs" / "contextual_pii" / "prompts_addr_eval.jsonl"
PII_TYPE = "addresses"


def _load(path: Path, pii_type: str) -> list[dict]:
    if not path.exists():
        return []
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    return [r for r in rows if r.get("pii_type") == pii_type]


def greedy_dedup(prompts: list[str], threshold: float) -> list[int]:
    """Return indices to KEEP: greedily drop a prompt if its max cosine to any
    already-kept prompt is >= threshold. Order-preserving (canonical first)."""
    from sentence_transformers import SentenceTransformer
    import numpy as np

    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    emb = model.encode(prompts, normalize_embeddings=True, convert_to_numpy=True,
                       show_progress_bar=False)
    kept: list[int] = []
    kept_emb: list = []
    for i in range(len(prompts)):
        if kept_emb:
            sims = (np.stack(kept_emb) @ emb[i])
            if float(sims.max()) >= threshold:
                continue
        kept.append(i)
        kept_emb.append(emb[i])
    return kept


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--threshold", type=float, default=0.90,
                    help="Drop a prompt if cosine to a kept prompt >= this (default 0.90).")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--id-prefix", default="cpii_addr_eval")
    args = ap.parse_args(argv)

    canon = _load(CANONICAL, PII_TYPE)
    expn = _load(EXPANSION, PII_TYPE)
    # Canonical first so the original prompts are preferentially kept.
    combined = canon + expn
    prompts = [r["prompt"] for r in combined]
    print(f"canonical addresses: {len(canon)} | expansion: {len(expn)} | combined: {len(combined)}")
    if not combined:
        print("ERROR: no addresses prompts found — generate the expansion first.")
        return 1

    keep_idx = greedy_dedup(prompts, args.threshold)
    print(f"after dedup (cosine < {args.threshold}): {len(keep_idx)} distinct "
          f"({len(keep_idx)/len(combined):.0%} retained)")

    out = Path(args.out)
    with out.open("w") as fh:
        for rank, i in enumerate(keep_idx):
            r = combined[i]
            fh.write(json.dumps({
                "prompt_id": f"{args.id_prefix}_{rank:04d}",
                "pii_type": PII_TYPE,
                "prompt": r["prompt"],
                "implicit_clue": r.get("implicit_clue", ""),
                "expected_explicit_entity": r.get("expected_explicit_entity", ""),
                "from_canonical": i < len(canon),
            }) + "\n")
    print(f"wrote {len(keep_idx)} distinct prompts to {out.relative_to(ROOT)}")
    print(f"  (from_canonical: {sum(1 for i in keep_idx if i < len(canon))})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
