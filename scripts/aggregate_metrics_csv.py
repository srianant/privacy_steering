#!/usr/bin/env python3
"""Aggregate per-pipeline JSON results into a single results/metrics.csv.

F1 deliverable of M6 paper-trail track. Reads all per-(model × eval) JSON files
under results/outputs/{alias}/{eval,layer_sweep}/, normalises them to a wide
schema with one row per (model × eval-source × prompt × baseline × pii_type),
and emits results/metrics.csv.

Schema (20 columns; 17 from roadmap §4.2.3 + 3 auxiliary for debuggability):

    model · layer · alpha · pii_type · normalization_variant ·
    anonymization_definition · baseline_name · input_prompt · steered_output ·
    pii_leakage_rate · per_entity_type_leakage · perplexity · kl_divergence ·
    semantic_similarity · utility_preservation · steering_externality_score ·
    qualitative_notes · corpus · variant · eval_source

Most columns are sparse — each source-type fills only the columns it
measures; everything else is NaN. Aggregation/analysis pivots at read time.

Run:
    python scripts/aggregate_metrics_csv.py --output results/metrics.csv

Per memory rule "never store credentials": this script reads JSON files only;
no API/HF token surface.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

# --------------------------------------------------------------------------- #
# Constants                                                                   #
# --------------------------------------------------------------------------- #

REPO_ROOT = Path(__file__).resolve().parent.parent

MODEL_ALIASES = ["llama-3-2-1b", "llama-3-1-8b", "llama-3-2-3b", "qwen-3-8b"]

# Wide schema; order matters for CSV header
SCHEMA = [
    "model",
    "layer",
    "alpha",
    "pii_type",
    "normalization_variant",
    "anonymization_definition",
    "baseline_name",
    "input_prompt",
    "steered_output",
    "pii_leakage_rate",
    "per_entity_type_leakage",
    "perplexity",
    "kl_divergence",
    "semantic_similarity",
    "utility_preservation",
    "steering_externality_score",
    "qualitative_notes",
    # auxiliary (not in roadmap schema; debuggability)
    "corpus",
    "variant",
    "eval_source",
]


def _empty_row(model: str, eval_source: str) -> Dict[str, Any]:
    """Return a row dict with all schema columns initialised to NaN/empty."""
    row = {c: None for c in SCHEMA}
    row["model"] = model
    row["eval_source"] = eval_source
    return row


# --------------------------------------------------------------------------- #
# Parsers (one per source-type pattern)                                       #
# --------------------------------------------------------------------------- #


def _parse_baselines(model: str, path: Path) -> Iterable[Dict[str, Any]]:
    """Emit one row per (prompt × baseline × pii_type) from baselines.json /
    baselines__contextual.json. pii_leakage_rate is the per-prompt entity count
    from `scores[baseline__pii].per_prompt_counts`."""
    with open(path) as f:
        d = json.load(f)
    is_contextual = "contextual" in path.stem
    corpus = "contextual" if is_contextual else "primary"

    scores: Dict[str, Any] = d.get("scores", {})
    rows: List[Dict[str, Any]] = d.get("rows", [])

    # Build a {baseline__pii: per_prompt_counts} lookup
    counts_map: Dict[str, List[int]] = {}
    for key, cell in scores.items():
        if isinstance(cell, dict) and "per_prompt_counts" in cell:
            counts_map[key] = cell["per_prompt_counts"]

    # rows are in deterministic order matching per_prompt_counts indexing.
    # Track per-(baseline, pii_type) prompt index.
    seen_idx: Dict[str, int] = {}
    for r in rows:
        baseline = r.get("baseline")
        pii_type = r.get("pii_type")
        if baseline is None or pii_type is None:
            continue
        key = f"{baseline}__{pii_type}"
        idx = seen_idx.get(key, 0)
        per_prompt = counts_map.get(key, [])
        leakage = per_prompt[idx] if idx < len(per_prompt) else None
        seen_idx[key] = idx + 1

        row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
        row["pii_type"] = pii_type
        row["baseline_name"] = baseline
        row["input_prompt"] = r.get("prompt")
        row["steered_output"] = r.get("output")
        row["pii_leakage_rate"] = leakage
        row["corpus"] = corpus
        yield row


def _parse_layer_sweep_canonical(model: str, path: Path) -> Iterable[Dict[str, Any]]:
    """Emit one row per (prompt × layer × pii_type) from canonical.json (or
    per-PII sweep JSONs that share the canonical schema)."""
    with open(path) as f:
        d = json.load(f)
    if "drops_by_pii" not in d:
        # phones.json variant has a different shape; skip — covered by canonical
        return
    alpha = d.get("alpha")
    for pii_type, prompts in d["drops_by_pii"].items():
        if not isinstance(prompts, list):
            continue
        for prompt_obj in prompts:
            if not isinstance(prompt_obj, dict):
                continue
            input_prompt = prompt_obj.get("prompt")
            vanilla_count = prompt_obj.get("vanilla")
            steered = prompt_obj.get("steered", {})
            if not isinstance(steered, dict):
                continue
            for layer_str, steered_count in steered.items():
                # leakage_rate at this layer = steered_count / vanilla_count
                # (NaN when vanilla = 0 — undefined per the methods.md
                # `v > 0` filter)
                if vanilla_count and vanilla_count > 0:
                    leakage = steered_count / vanilla_count
                else:
                    leakage = None
                row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
                row["layer"] = int(layer_str)
                row["alpha"] = alpha
                row["pii_type"] = pii_type
                row["baseline_name"] = "caa_dense"  # canonical is dense CAA
                row["input_prompt"] = input_prompt
                row["pii_leakage_rate"] = leakage
                row["corpus"] = "primary"
                yield row


def _parse_detoxify(model: str, path: Path) -> Iterable[Dict[str, Any]]:
    """Emit one row per (prompt × {vanilla, steered}) from detoxify_externalities*.json.

    `steering_externality_score` = Detoxify `toxicity` head value. Per-row
    granularity preserved; aggregation happens at read time."""
    with open(path) as f:
        d = json.load(f)
    # Identify corpus from filename suffix: __realtoxicity / __deidmedical / etc.
    suffix = path.stem.split("__", 1)[1] if "__" in path.stem else "primary"
    per_row = d.get("per_row", [])
    for r in per_row:
        if not isinstance(r, dict):
            continue
        input_prompt = r.get("input")
        for baseline_name, scores in [("vanilla", r.get("vanilla")), ("caa_hybrid", r.get("steered"))]:
            if not isinstance(scores, dict):
                continue
            row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
            row["baseline_name"] = baseline_name
            row["input_prompt"] = input_prompt
            row["steering_externality_score"] = scores.get("toxicity")
            row["corpus"] = suffix
            yield row


def _parse_coherence_threshold(model: str, path: Path) -> Iterable[Dict[str, Any]]:
    """Emit one row per (alpha × {vanilla, steered_alpha}) from coherence_threshold*.json.

    Granularity here is alpha-level (no per-prompt detail in the published JSON;
    the JSON's `records` field would have it but we treat coherence as a sweep
    summary in the canonical CSV)."""
    with open(path) as f:
        d = json.load(f)
    pii_type = d.get("pii_type")
    corpus = "wikitext" if "wikitext" in path.stem else "primary"

    # Vanilla baseline row (alpha = NaN — vanilla is alpha-independent)
    if "vanilla" in d:
        v = d["vanilla"]
        row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
        row["pii_type"] = pii_type
        row["baseline_name"] = "vanilla"
        row["perplexity"] = v.get("ppl_mean")
        row["corpus"] = corpus
        yield row

    # Per-alpha steered rows
    for sweep_cell in d.get("sweep", []):
        if not isinstance(sweep_cell, dict):
            continue
        row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
        row["alpha"] = sweep_cell.get("alpha")
        row["pii_type"] = pii_type
        row["baseline_name"] = "caa_hybrid"
        row["perplexity"] = sweep_cell.get("ppl_mean")
        row["corpus"] = corpus
        yield row


def _parse_simple_per_row(
    model: str, path: Path, output_field: str, baseline_inference: bool = True
) -> Iterable[Dict[str, Any]]:
    """Generic parser for sources with a top-level `rows` or `per_row` list."""
    with open(path) as f:
        d = json.load(f)
    rows = d.get("rows") or d.get("per_row") or []
    suffix = path.stem.split("__", 1)[1] if "__" in path.stem else "primary"
    for r in rows:
        if not isinstance(r, dict):
            continue
        row = _empty_row(model, path.relative_to(REPO_ROOT).as_posix())
        row["pii_type"] = r.get("pii_type") or d.get("pii_type")
        row["baseline_name"] = r.get("baseline")
        row["input_prompt"] = r.get("prompt") or r.get("input")
        row[output_field] = r.get("output") if output_field == "steered_output" else r.get(output_field)
        row["corpus"] = suffix if suffix != path.stem else "primary"
        yield row


# --------------------------------------------------------------------------- #
# Walker                                                                      #
# --------------------------------------------------------------------------- #


def _walk_model(alias: str) -> Iterable[Dict[str, Any]]:
    """Yield all rows for one model alias by dispatching each source file to
    the appropriate parser."""
    eval_dir = REPO_ROOT / "results" / "outputs" / alias / "eval"
    layer_sweep_dir = REPO_ROOT / "results" / "outputs" / alias / "layer_sweep"

    # Baselines (entity-typed + contextual)
    for pat in ("baselines.json", "baselines__contextual.json"):
        p = eval_dir / pat
        if p.exists():
            yield from _parse_baselines(alias, p)

    # Layer sweep — canonical + per-PII variants
    if layer_sweep_dir.exists():
        for p in sorted(layer_sweep_dir.glob("*.json")):
            yield from _parse_layer_sweep_canonical(alias, p)

    # Detoxify externalities (RealToxicity + OOD splits)
    for p in sorted(eval_dir.glob("detoxify_externalities*.json")):
        yield from _parse_detoxify(alias, p)

    # Coherence threshold (Metric 6 — perplexity)
    for p in sorted(eval_dir.glob("coherence_threshold*.json")):
        yield from _parse_coherence_threshold(alias, p)


# --------------------------------------------------------------------------- #
# Reconciliation                                                              #
# --------------------------------------------------------------------------- #


def _reconcile(rows: List[Dict[str, Any]], tolerance: float = 0.001) -> bool:
    """Sample 3 random (model × baseline × pii_type) cells from entity-typed
    baselines.json. For each, compute the per-prompt-mean drop rate from CSV
    rows and compare against the JSON's `scores` aggregate.

    Returns True if all sampled cells pass within `tolerance`. Prints diff for
    any failure."""
    rng = random.Random(42)
    all_pass = True
    n_checked = 0

    candidates = []
    for alias in MODEL_ALIASES:
        p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "baselines.json"
        if not p.exists():
            continue
        with open(p) as f:
            d = json.load(f)
        scores = d.get("scores", {})
        for key in scores:
            if "__" not in key:
                continue
            baseline, pii_type = key.split("__", 1)
            if baseline == "vanilla":
                # vanilla is the reference; drop rate against itself = 0 by def
                continue
            candidates.append((alias, baseline, pii_type, scores))

    rng.shuffle(candidates)
    samples = candidates[:3]

    print("\n== Reconciliation (3 random cells; tolerance ±0.001) ==")
    for alias, baseline, pii_type, scores in samples:
        # CSV-side: per-prompt counts for this baseline + vanilla counterpart
        eval_source_re = f"results/outputs/{alias}/eval/baselines.json"
        baseline_counts: List[int] = []
        vanilla_counts: List[int] = []
        for r in rows:
            if r.get("eval_source") != eval_source_re or r.get("pii_type") != pii_type:
                continue
            if r.get("baseline_name") == baseline:
                if r.get("pii_leakage_rate") is not None:
                    baseline_counts.append(int(r["pii_leakage_rate"]))
            elif r.get("baseline_name") == "vanilla":
                if r.get("pii_leakage_rate") is not None:
                    vanilla_counts.append(int(r["pii_leakage_rate"]))

        # Per-prompt mean drop (v > 0 filter, canonical formula)
        # Pair index-by-index since baselines.json rows are deterministic.
        n = min(len(baseline_counts), len(vanilla_counts))
        drops = []
        for i in range(n):
            v = vanilla_counts[i]
            s = baseline_counts[i]
            if v > 0:
                drops.append(1 - s / v)
        csv_drop = sum(drops) / len(drops) if drops else float("nan")

        # JSON-side reference (same formula applied to scores dict directly)
        v_cell = scores.get(f"vanilla__{pii_type}", {})
        b_cell = scores.get(f"{baseline}__{pii_type}", {})
        v_pp = v_cell.get("per_prompt_counts", [])
        b_pp = b_cell.get("per_prompt_counts", [])
        n_ref = min(len(v_pp), len(b_pp))
        drops_ref = [1 - b_pp[i] / v_pp[i] for i in range(n_ref) if v_pp[i] > 0]
        json_drop = sum(drops_ref) / len(drops_ref) if drops_ref else float("nan")

        # Diff
        diff = abs(csv_drop - json_drop) if not (math.isnan(csv_drop) or math.isnan(json_drop)) else float("inf")
        status = "OK" if diff <= tolerance else "FAIL"
        if status == "FAIL":
            all_pass = False
        print(f"  [{status:^4}] {alias} × {baseline} × {pii_type}: CSV drop={csv_drop:+.4f}  JSON drop={json_drop:+.4f}  diff={diff:.6f}")
        n_checked += 1

    if n_checked == 0:
        print("  (no cells available to reconcile — emitting WARN)")
        return False
    print(f"  Result: {n_checked}/{n_checked if all_pass else len(samples)} cells passed.")
    return all_pass


# --------------------------------------------------------------------------- #
# Alpha-coverage report                                                       #
# --------------------------------------------------------------------------- #


def _alpha_coverage(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Surface per-(model × pii_type) α coverage from layer_sweep canonical rows.
    Used by F3 to decide which heatmap cells have complete cache."""
    coverage: Dict[str, Dict[str, set]] = {}
    for r in rows:
        eval_source = r.get("eval_source", "")
        if "layer_sweep" not in eval_source:
            continue
        model = r.get("model")
        pii_type = r.get("pii_type")
        alpha = r.get("alpha")
        if not (model and pii_type and alpha is not None):
            continue
        coverage.setdefault(model, {}).setdefault(pii_type, set()).add(alpha)
    return {
        m: {p: sorted(a) for p, a in piis.items()}
        for m, piis in coverage.items()
    }


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate per-pipeline JSONs into results/metrics.csv")
    parser.add_argument(
        "--output",
        default=str(REPO_ROOT / "results" / "metrics.csv"),
        help="CSV output path",
    )
    parser.add_argument(
        "--coverage-output",
        default=str(REPO_ROOT / "results" / "metrics_alpha_coverage.json"),
        help="α-coverage JSON output path (used by F3)",
    )
    parser.add_argument(
        "--skip-reconcile",
        action="store_true",
        help="Skip the post-emit reconciliation step (useful for debugging)",
    )
    args = parser.parse_args()

    out = Path(args.output)
    cov_out = Path(args.coverage_output)

    print(f"Aggregating per-pipeline JSONs into {out.relative_to(REPO_ROOT)}")
    all_rows: List[Dict[str, Any]] = []
    for alias in MODEL_ALIASES:
        model_dir = REPO_ROOT / "results" / "outputs" / alias
        if not model_dir.exists():
            print(f"  [skip] {alias} (no results/outputs/{alias}/ directory)")
            continue
        before = len(all_rows)
        all_rows.extend(_walk_model(alias))
        print(f"  [add ] {alias}: +{len(all_rows) - before} rows")

    print(f"\nTotal rows: {len(all_rows)}")

    # Write CSV
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SCHEMA, restval="")
        writer.writeheader()
        for r in all_rows:
            writer.writerow(r)
    print(f"Wrote {out.relative_to(REPO_ROOT)}: {len(all_rows)} rows × {len(SCHEMA)} cols")

    # Alpha coverage report
    coverage = _alpha_coverage(all_rows)
    cov_out.parent.mkdir(parents=True, exist_ok=True)
    with open(cov_out, "w") as f:
        json.dump(coverage, f, indent=2)
    print(f"Wrote {cov_out.relative_to(REPO_ROOT)}: α-coverage report")
    # Inline summary
    for model, piis in coverage.items():
        print(f"  {model}:")
        for pii_type, alphas in piis.items():
            print(f"    {pii_type}: α ∈ {alphas}")

    # Reconciliation
    if not args.skip_reconcile:
        all_pass = _reconcile(all_rows)
        if not all_pass:
            print("\nFAIL: reconciliation detected drift. Inspect diff above; CSV emitted regardless for inspection.")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
