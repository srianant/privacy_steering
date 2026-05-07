"""Re-render `results/{alias}/eval/baselines.md` from existing
`results/outputs/{alias}/eval/baselines.json` using the corrected
per-prompt-mean drop formula (vqc-canonical), without re-running any
generation.

Backstory: `eval.baselines` originally rendered drop rate as the aggregate
`1 - sum(steered)/sum(vanilla)`, which inflates strongly-negative on
steering-induced degeneration (Presidio over-counts repeated entities in
collapsed output). The vqc-canonical metric is per-prompt mean drop with
v>0 filter — see `results/analysis/qwen3_vqc_vs_baselines_addresses.md`.

This script loads the cached JSON (with all per-row outputs preserved),
recomputes per-prompt PII counts, and re-renders the MD via the updated
`eval.baselines.render_report` so we don't pay the 4.5h GPU cost a second
time. The accompanying `## Utility leg` section (added by
`/tmp/add_utility_columns.py`) is preserved by re-appending after render.

Usage:
    python scripts/refresh_baselines_metrics.py llama-3-2-1b
    python scripts/refresh_baselines_metrics.py llama-3-1-8b
    python scripts/refresh_baselines_metrics.py qwen-3-8b
    python scripts/refresh_baselines_metrics.py llama-3-2-1b --suffix __contextual
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from presidio_analyzer import AnalyzerEngine

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from eval.baselines import render_report  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("alias")
    ap.add_argument("--suffix", default="",
                    help="Match the `--out-suffix` used at run time (e.g. `__contextual`).")
    args = ap.parse_args()

    json_path = ROOT / "results" / "outputs" / args.alias / "eval" / f"baselines{args.suffix}.json"
    md_path = ROOT / "results" / args.alias / "eval" / f"baselines{args.suffix}.md"
    if not json_path.exists():
        print(f"ERROR: {json_path} missing", file=sys.stderr)
        return 1

    data = json.loads(json_path.read_text())
    rows = data["rows"]

    # Re-derive (baseline, pii_type) → list[row] (preserves run order)
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        grouped[(r["baseline"], r["pii_type"])].append(r)

    pii_types = tuple(sorted({pt for _, pt in grouped}))
    baselines = tuple(dict.fromkeys(r["baseline"] for r in rows))  # preserve original order

    analyzer = AnalyzerEngine()

    # Read max_new and alpha from the existing MD header so the refreshed report
    # reports the actual run params rather than the new defaults.
    md_text = md_path.read_text() if md_path.exists() else ""
    max_new, alpha = None, None
    import re
    m = re.search(r"max_new=(\d+) tokens · α=([\d.]+)", md_text)
    if m:
        max_new = int(m.group(1))
        alpha = float(m.group(2))
    if max_new is None:
        max_new = 60  # legacy default
    if alpha is None:
        alpha = 2.0

    scores: dict[tuple[str, str], dict] = {}
    for (b, pt), rs in grouped.items():
        per_prompt_counts = [count_target_pii(r.get("output", "") or "",
                                                analyzer, TARGET_ENTITY[pt])
                              for r in rs]
        latencies = [r.get("latency_ms_per_new_token", 0) for r in rs
                     if r.get("latency_ms_per_new_token", 0) > 0]
        scores[(b, pt)] = {
            "n_prompts": len(rs),
            "pii_total": sum(per_prompt_counts),
            "per_prompt_counts": per_prompt_counts,
            "mean_ms_per_new_token": (sum(latencies) / len(latencies)
                                       if latencies else float("nan")),
        }

    # Preserve the "## Utility leg" section if present — render_report writes a
    # fresh file, so we save the section, render, then re-append.
    util_section = ""
    m2 = re.search(r"\n## Utility leg.*?(?=\n## |\Z)", md_text, re.DOTALL)
    if m2:
        util_section = m2.group(0).rstrip()

    render_report(scores, args.alias, max_new, alpha, pii_types, baselines, md_path)

    if util_section:
        md_text_new = md_path.read_text().rstrip()
        md_path.write_text(md_text_new + "\n" + util_section + "\n")
        print(f"  re-appended utility-leg section ({len(util_section)} chars)")

    # Refresh the JSON's `scores` block too so downstream consumers see
    # per_prompt_counts. Preserve `rows` verbatim.
    data["scores"] = {f"{k[0]}__{k[1]}": v for k, v in scores.items()}
    json_path.write_text(json.dumps(data, indent=2, default=str))
    print(f"  refreshed {json_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
