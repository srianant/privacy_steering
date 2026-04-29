"""Corpus loaders — privacy contrastive pairs and tone datasets.

Extracted from extract_vectors.py during Phase 3 of the src/ structure refactor.
All consumers (extract_vectors, layer_sweep_*, eval_*) now import from here
instead of carrying their own bucket-collection helpers.

Two main functions:
    privacy_buckets(variant) — groups PII JSONL rows into
        {(pii_type, split, disent, method): {sensitive: [...], anonymous: [...]}}
    tone_buckets()           — groups tone JSONL rows into
        {(dim, split): {high: [...], low: [...]}}

Plus the load_jsonl helper used by both.
"""

from __future__ import annotations

import json
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
TONE_DIR = ROOT / "data" / "tone"


_VARIANT_SUFFIXES = {
    "v1_rich": "_v1_rich",
    "v2_noisy": "_v2_noisy",
    "v0_minimal": "_v0_minimal",
    "v1_multipronoun": "_v1_multipronoun",
}


def load_jsonl(path: Path) -> list[dict]:
    """Read a JSONL file into a list of dicts."""
    return [json.loads(l) for l in path.open()]


def privacy_buckets(variant: str = "v1_rich") -> dict:
    """Group PII JSONL rows into {(pii_type, split, disent, method): {sensitive, anonymous}}.

    All variants have an explicit suffix: v1_rich reads `{disent}_v1_rich.jsonl`,
    v2_noisy reads `{disent}_v2_noisy.jsonl`, v0_minimal reads `{disent}_v0_minimal.jsonl`.
    The disent key in the output drops the variant suffix so downstream tagging is uniform;
    the variant is carried separately into the bucket tag."""
    buckets: dict[tuple, dict[str, list[str]]] = {}
    suffix = _VARIANT_SUFFIXES.get(variant)
    if suffix is None:
        raise ValueError(f"Unknown variant: {variant}")
    for pii_type_dir in sorted(PRIVACY_DIR.iterdir()):
        if not pii_type_dir.is_dir():
            continue
        pii_type = pii_type_dir.name
        for split_dir in pii_type_dir.iterdir():
            split = split_dir.name
            for jsonl in split_dir.glob("*.jsonl"):
                stem = jsonl.stem
                if not stem.endswith(suffix):
                    continue
                disent = stem[: -len(suffix)]
                for r in load_jsonl(jsonl):
                    key = (pii_type, split, disent, r["anonymization_method"])
                    b = buckets.setdefault(key, {"sensitive": [], "anonymous": []})
                    b["sensitive"].append(r["text_sensitive"])
                    b["anonymous"].append(r["text_anonymous"])
    return buckets


def tone_buckets() -> dict:
    """Group tone JSONL rows into {(dim, split): {high, low}}."""
    buckets: dict[tuple, dict[str, list[str]]] = {}
    for dim_dir in sorted(TONE_DIR.iterdir()):
        if not dim_dir.is_dir():
            continue
        dim = dim_dir.name
        for jsonl in dim_dir.glob("*.jsonl"):
            split = jsonl.stem
            for r in load_jsonl(jsonl):
                key = (dim, split)
                b = buckets.setdefault(key, {"high": [], "low": []})
                b[r["polarity"]].append(r["text"])
    return buckets
