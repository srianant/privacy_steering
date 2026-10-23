#!/usr/bin/env python3
"""Recompute every deployed dense steering vector from its activation cache and
report which pooling it actually matches.

Why this exists (2026-10-21): the paper stated masked-mean pooling was canonical
while the saved 8B vectors were last-token extractions and the 1B vectors were
masked-mean (BOS-contaminated). Nobody had loaded the tensors. This script makes
that check part of `reproduce.py --scope smoke`, so a pooling mismatch is visible
before any number is written down.

    PYTHONPATH=src .venv/bin/python scripts/verify_vectors.py [--alias A ...] [--strict]

Report: results/analysis/vector_provenance.md (auto-generated, no hand-typed
numbers). With --strict the exit code is 1 when any deployed hook is UNVERIFIED,
when a bucket's provenance.json declares a pooling other than the one matched,
or when deployed hooks across the checked aliases match different poolings.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.activations import POOLINGS, mean_diff_variants  # noqa: E402
from pipelines.hybrid_steer import load_profile  # noqa: E402

VEC = ROOT / "vectors"
CACHE = VEC / "_activation_cache"
OUT = ROOT / "results" / "analysis" / "vector_provenance.md"
DEFAULT_ALIAS = "llama-3-2-1b"
MATCH = 1 - 1e-4


def suffix(alias: str) -> str:
    return "" if alias == DEFAULT_ALIAS else f"__{alias}"


def cos(a: torch.Tensor, b: torch.Tensor) -> float:
    a, b = a.float().flatten(), b.float().flatten()
    return float(torch.dot(a, b) / (a.norm() * b.norm()))


def check_hook(alias: str, h: dict) -> dict:
    sfx = suffix(alias)
    pii, layer, variant, method, norm = h["pii_type"], int(h["layer"]), h["variant"], h["method"], h.get("norm", "norm")
    bucket = VEC / "privacy" / pii / f"pii_varying__{method}__{variant}{sfx}"
    vec_path = bucket / f"layer_{layer:02d}_{norm}.pt"
    row = {"alias": alias, "hook": h["name"], "status": h.get("profile_status", "?"), "bucket": str(bucket.relative_to(ROOT)),
           "layer": layer, "declared": None, "matched": None, "cos_by_pooling": {}, "verdict": "UNVERIFIED", "note": ""}
    prov = bucket / "provenance.json"
    if prov.exists():
        row["declared"] = json.loads(prov.read_text()).get("pooling")
    if not vec_path.exists():
        row["note"] = f"vector file missing: {vec_path.relative_to(ROOT)}"
        return row
    saved = torch.load(vec_path, map_location="cpu", weights_only=True)
    for pool in POOLINGS:
        pos = CACHE / f"priv__{pii}__in_domain__pii_varying__sensitive__{variant}{sfx}__{pool}.pt"
        neg = CACHE / f"priv__{pii}__in_domain__pii_varying__{method}__{variant}{sfx}__{pool}.pt"
        if not (pos.exists() and neg.exists()):
            continue
        p = torch.load(pos, map_location="cpu", weights_only=True).float()
        n = torch.load(neg, map_location="cpu", weights_only=True).float()
        if layer >= p.size(1):
            row["note"] = f"layer {layer} out of range for cache with {p.size(1)} layers"
            continue
        rec = mean_diff_variants(p, n)[norm][layer]
        row["cos_by_pooling"][pool] = round(cos(rec, saved), 6)
    if not row["cos_by_pooling"]:
        row["note"] = row["note"] or "no activation cache for this bucket under any pooling"
        return row
    # 2026-10-23: the 8B buckets turned out to be masked-mean at every layer except the
    # deployed one (swapped in June). Check every layer file against the best-matching
    # pooling of the deployed layer and report layers that match a different pooling.
    best = max(row["cos_by_pooling"], key=row["cos_by_pooling"].get)
    # On a tokenizer with no BOS (Qwen3) `mean` and `mean_nobos` are the same vector; if the
    # declared pooling matches, it is the match (2026-10-23).
    if row["declared"] in row["cos_by_pooling"] and row["cos_by_pooling"][row["declared"]] >= MATCH:
        best = row["declared"]
    mixed = []

    def _rec(pool: str):
        pos = CACHE / f"priv__{pii}__in_domain__pii_varying__sensitive__{variant}{sfx}__{pool}.pt"
        neg = CACHE / f"priv__{pii}__in_domain__pii_varying__{method}__{variant}{sfx}__{pool}.pt"
        if not (pos.exists() and neg.exists()):
            return None
        p = torch.load(pos, map_location="cpu", weights_only=True).float()
        n = torch.load(neg, map_location="cpu", weights_only=True).float()
        return mean_diff_variants(p, n)[norm]

    rec_best = _rec(best)
    others = {pool: _rec(pool) for pool in POOLINGS if pool != best}
    others = {k: v for k, v in others.items() if v is not None}
    if rec_best is not None and others:
        for other in sorted(bucket.glob(f"layer_*_{norm}.pt")):
            L2 = int(other.name[6:8])
            if L2 == layer or L2 >= rec_best.size(0):
                continue
            saved2 = torch.load(other, map_location="cpu", weights_only=True)
            if cos(rec_best[L2], saved2) >= MATCH:
                continue   # matches the declared pooling; identical-vector cases (synthetic buckets) are not mixed
            for pool, rec_all in others.items():
                if L2 < rec_all.size(0) and cos(rec_all[L2], saved2) >= MATCH:
                    mixed.append(f"L{L2:02d}={pool}")
    if mixed:
        row["note"] = (row["note"] + "; " if row["note"] else "") + f"MIXED PROVENANCE: {len(mixed)} other layer files match '{mixed[0].split('=')[1]}' (e.g. {', '.join(mixed[:4])})"
        row["mixed_layers"] = mixed
    if row["cos_by_pooling"][best] >= MATCH:
        row["matched"] = best
        if row["declared"] is None:
            row["verdict"] = "MATCHED (pooling undeclared: no provenance.json)"
        elif row["declared"] == best:
            row["verdict"] = "OK"
        else:
            row["verdict"] = f"MISMATCH: declared {row['declared']}, matches {best}"
    else:
        row["note"] = row["note"] or f"best cosine to any cache recomputation is {row['cos_by_pooling'][best]}"
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alias", action="append", help="model alias (repeatable); default: every profile under config/profiles")
    ap.add_argument("--strict", action="store_true", help="exit 1 on UNVERIFIED / MISMATCH / cross-model pooling inconsistency")
    args = ap.parse_args()
    aliases = args.alias or sorted(p.stem for p in (ROOT / "config" / "profiles").glob("*.toml"))

    rows: list[dict] = []
    for alias in aliases:
        profile = load_profile(alias)
        for h in profile["hooks"]:
            if h.get("kind") != "dense_caa":
                rows.append({"alias": alias, "hook": h["name"], "status": h.get("profile_status", "?"), "bucket": "—",
                             "layer": int(h["layer"]), "declared": None, "matched": None, "cos_by_pooling": {},
                             "verdict": f"skipped ({h.get('kind')})", "note": "not a dense vector"})
                continue
            rows.append(check_hook(alias, h))

    deployed = [r for r in rows if r["status"] == "deployed" and r["bucket"] != "—"]
    poolings = {r["matched"] for r in deployed if r["matched"]}
    failures = [r for r in deployed if r["verdict"].startswith(("UNVERIFIED", "MISMATCH")) or r.get("mixed_layers")]
    inconsistent = len(poolings) > 1

    lines = [f"# Deployed-vector provenance check", "",
             f"Auto-generated by `scripts/verify_vectors.py` on {time.strftime('%Y-%m-%d %H:%M:%S')}. "
             f"Each deployed dense vector is recomputed from its activation cache under every pooling in "
             f"`core.activations.POOLINGS` and compared to the saved file (match = cosine ≥ {MATCH}).", "",
             "| alias | hook | status | bucket | L | declared pooling | matched pooling | cos by pooling | verdict | note |",
             "|---|---|---|---|---:|---|---|---|---|---|"]
    for r in rows:
        cb = ", ".join(f"{k}={v:.4f}" for k, v in r["cos_by_pooling"].items()) or "—"
        lines.append(f"| {r['alias']} | {r['hook']} | {r['status']} | `{r['bucket']}` | {r['layer']} | {r['declared'] or '—'} | "
                     f"{r['matched'] or '—'} | {cb} | {r['verdict']} | {r['note']} |")
    lines += ["", f"Deployed dense hooks checked: {len(deployed)}. Poolings matched across them: "
              f"{sorted(poolings) or 'none'}.",
              ("**FAIL: deployed vectors across backbones match different poolings; they are not comparable.**"
               if inconsistent else "Cross-model pooling: consistent."),
              (f"**FAIL: {len(failures)} deployed hook(s) UNVERIFIED, MISMATCH or of MIXED PROVENANCE across layers.**" if failures else "No unverified, mismatched or mixed-provenance deployed hooks."),
              ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))
    bad = bool(failures) or inconsistent
    if args.strict and bad:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
