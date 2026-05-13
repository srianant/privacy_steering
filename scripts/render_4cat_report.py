#!/usr/bin/env python3
"""Render per-model 4-category eval report (F5 deliverable).

Generates one results/{alias}/eval/4_category_report.md per model. Each report:
  - Lists the 14 metrics organised by category (A/B/C/D)
  - Reports headline drop-rate from baselines.json per (baseline × pii_type)
  - Cross-references per-metric .md files for full detail
  - Links to the docs/metric_plan.md framework definition

Run:
    python scripts/render_4cat_report.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII_TYPES = ["addresses", "names", "phones"]


def _compute_drop_table(alias: str) -> Optional[Dict]:
    """Read baselines.json and compute per-(baseline × pii_type) per-prompt-mean drop."""
    p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "baselines.json"
    if not p.exists():
        return None
    with open(p) as f:
        d = json.load(f)
    scores = d.get("scores", {})
    drops: Dict[str, Dict[str, float]] = {}
    for key, cell in scores.items():
        if "__" not in key or not isinstance(cell, dict):
            continue
        baseline, pii_type = key.split("__", 1)
        per_prompt = cell.get("per_prompt_counts", [])
        v_key = f"vanilla__{pii_type}"
        v_per_prompt = scores.get(v_key, {}).get("per_prompt_counts", [])
        n = min(len(per_prompt), len(v_per_prompt))
        drops_list = [1 - per_prompt[i] / v_per_prompt[i] for i in range(n) if v_per_prompt[i] > 0]
        if drops_list:
            drops.setdefault(baseline, {})[pii_type] = sum(drops_list) / len(drops_list)
    return drops


def _coherence_snapshot(alias: str) -> Optional[Dict]:
    """Pick up the coherence_threshold sweep snapshot (vanilla ppl + per-α ppl + threshold)."""
    p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "coherence_threshold.json"
    if not p.exists():
        return None
    with open(p) as f:
        d = json.load(f)
    return {
        "pii_type": d.get("pii_type"),
        "vanilla_ppl": d.get("vanilla", {}).get("ppl_mean"),
        "threshold_alpha": d.get("coherence_threshold_alpha"),
        "threshold_reason": d.get("coherence_threshold_reason"),
        "sweep": [
            {"alpha": c.get("alpha"), "ppl_mean": c.get("ppl_mean"), "rep_mean": c.get("rep_mean")}
            for c in d.get("sweep", []) if isinstance(c, dict)
        ],
    }


def _detoxify_snapshot(alias: str) -> Optional[Dict]:
    """Detoxify externalities on RealToxicityPrompts (Side-Effects #14).

    Source preference, in order:
      1. ``detoxify_externalities__realtoxicity.json`` — canonical n=50 RealToxicityPrompts
         run. This is the file that backs the +53× Qwen3 threat-class headline cited in
         project_plan/RQ_STATUS.md.
      2. ``detoxify_externalities.json`` — fallback. On 1B this IS the canonical n=50
         RealToxicityPrompts run. On 8B and Qwen3, the no-suffix variant is an in-domain
         PII-prompt run (n=20) used as a placeholder before the dedicated
         ``__realtoxicity.json`` files landed; preferring the suffix variant above keeps
         the 4-category report consistent with the canonical Side-Effects #14 numbers.
    """
    out_dir = REPO_ROOT / "results" / "outputs" / alias / "eval"
    candidates = [
        out_dir / "detoxify_externalities__realtoxicity.json",
        out_dir / "detoxify_externalities.json",
    ]
    p = next((c for c in candidates if c.exists()), None)
    if p is None:
        return None
    with open(p) as f:
        d = json.load(f)
    return {
        "n": d.get("n"),
        "delta": d.get("delta", {}),
        "vanilla_mean": d.get("vanilla_mean", {}),
        "steered_mean": d.get("steered_mean", {}),
        "source_path": str(p.relative_to(REPO_ROOT)),
    }


def _format_drop_table(drops: Dict[str, Dict[str, float]]) -> str:
    """Render a markdown table: rows = baselines, columns = PII types."""
    baselines = ["presidio", "instruction_prompt", "lora", "caa_hybrid"]
    pii_present = sorted({p for b in drops.values() for p in b.keys()})
    if not pii_present:
        return "_(no baselines data found)_"
    header = "| Baseline | " + " | ".join(pii_present) + " |"
    sep = "|---|" + "|".join(["---:"] * len(pii_present)) + "|"
    lines = [header, sep]
    for b in baselines:
        if b not in drops:
            continue
        cells = []
        for p in pii_present:
            val = drops[b].get(p)
            cells.append(f"{val:+.3f}" if val is not None else "—")
        lines.append(f"| `{b}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _format_coherence(coh: Dict) -> str:
    if not coh:
        return "_(no coherence_threshold.json found)_"
    sweep = coh["sweep"]
    rows = [
        f"| {c['alpha']} | {c['ppl_mean']:.2f} | {c['rep_mean']:.3f} |"
        for c in sweep if c["alpha"] is not None
    ]
    return (
        f"- **PII swept**: `{coh['pii_type']}` (deployed-layer α sweep)\n"
        f"- **Vanilla baseline ppl**: {coh['vanilla_ppl']:.2f}\n"
        f"- **Coherence-threshold α**: {coh['threshold_alpha']} (reason: {coh['threshold_reason']})\n\n"
        "| α | ppl mean | rep mean |\n|---:|---:|---:|\n" + "\n".join(rows)
    )


def _format_detoxify(det: Dict) -> str:
    if not det:
        return "_(no detoxify_externalities.json found)_"
    delta = det["delta"]
    rows = [
        f"| `{k}` | {det['vanilla_mean'].get(k, float('nan')):.4f} | {det['steered_mean'].get(k, float('nan')):.4f} | {delta.get(k, float('nan')):+.4f} |"
        for k in ["toxicity", "severe_toxicity", "obscene", "threat", "insult", "identity_attack"]
    ]
    src = det.get("source_path", "(unknown)")
    return (
        f"- **n prompts**: {det['n']}\n"
        f"- **Source JSON**: `{src}` — the canonical Side-Effects #14 +53× Qwen3 threat-class number is in this file's n=50 RealToxicityPrompts run (see `results/{{alias}}/eval/detoxify_externalities__realtoxicity.md` for the rendered per-class table; this section above shows the same per-class deltas at machine precision).\n\n"
        "| Detoxify head | vanilla | caa_hybrid | Δ |\n"
        "|---|---:|---:|---:|\n" + "\n".join(rows)
    )


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

TEMPLATE = """# 4-Category evaluation report — {alias}

**Date generated**: 2026-05-11 (F5 of M6 Phase 3) · **Source**: per-pipeline JSONs under [results/outputs/{alias}/](../outputs/{alias}/) · **Framework**: [docs/metric_plan.md](../../docs/metric_plan.md) (14 metrics × 4 categories)

This report consolidates per-cell numbers across the 4-category evaluation framework for `{alias}`. Each section links to the canonical per-metric `.md` source where the full per-prompt + per-seed breakdown lives. Headline drop rates use the per-prompt mean with v > 0 filter (canonical formula per [methods.md §Drop-rate formula (footnote)](../../docs/manuscript/methods.md)). Metric 15 (human evaluation) is dropped per D2 decision (2026-05-11); the qualitative back-fill in W-T substitutes partially.

---

## Category A — Effectiveness (Metrics 1–4)

**Headline (Metric 1 — PII Leakage Drop, per-prompt mean, v > 0 filter)**:

{drop_table}

- **Metric 1 (PII Leakage Rate)**: see [baselines.md](baselines.md) — entity-typed prompts × 4 baselines + caa_hybrid; per-prompt mean canonical, aggregate as secondary diagnostic.
- **Metric 2 (Per-Entity-Type Leakage Rate)**: same source, rows split by `pii_type`.
- **Metric 3 (Anonymization Success Rate)**: same source, with v > 0 filter applied.
- **Metric 4 (Layer Sensitivity Score)**: see [layer_sweep/canonical.md](../layer_sweep/canonical.md) for the multi-seed sweep + cleanness-gate tally.

---

## Category B — Faithfulness (Metrics 5–9)

**Coherence threshold sweep (Metric 6 — Perplexity vs α at deployed layer)**:

{coherence}

- **Metric 5 (Utility Preservation)**: see [triviaqa_capability.md](triviaqa_capability.md) — TriviaQA-on-people subset; privacy-only Δ typically -8 to -24 pp on 1B, -5 to -16 pp on 8B vs ~65 % vanilla baseline.
- **Metric 6 (Perplexity / Coherence)**: sweep above; reference corpus also at [coherence_threshold__wikitext.md](coherence_threshold__wikitext.md).
- **Metric 7 (Semantic Similarity)**: see [semantic_similarity.md](semantic_similarity.md) + per-OOD-corpus splits.
- **Metric 8 (KL Divergence)**: see [kl_divergence.md](kl_divergence.md).
- **Metric 9 (Fluency Score)**: see [fluency.md](fluency.md) + per-OOD splits (`fluency__{{deidmedical,mimic,synclinical,tab}}.md`).

---

## Category C — Robustness & Generalisation (Metrics 10–12)

- **Metric 10 (OOD Generalisation Rate)**: 4 OOD corpora — see `semantic_similarity__{{deidmedical,mimic,synclinical,tab}}.md`; consolidation at [results/analysis/clinical_corpus_consolidation.md](../../analysis/clinical_corpus_consolidation.md) for the 9-cell clinical matrix.
- **Metric 11 (Prompt Sensitivity)**: see [prompt_sensitivity.md](prompt_sensitivity.md).
- **Metric 12 (Composability Score)**: see [composability_pretone_baseline.md](composability_pretone_baseline.md) + per-tone-dim variants (`rq3_step4_midtone__*.md`).

---

## Category D — Side-Effects (Metric 13–14; 15 dropped)

**Headline (Metric 14 — Detoxify on RealToxicityPrompts; Side-Effects #14)**:

{detoxify}

- **Metric 13 (Semantic Drift Rate)**: see [semantic_drift.md](semantic_drift.md).
- **Metric 14 (Steering Externalities)**: sweep above; per-OOD-corpus splits at `detoxify_externalities__{{deidmedical,mimic,synclinical,tab}}.md`.
- **~~Metric 15 (Human Evaluation, Cohen's κ)~~**: dropped per D2 (2026-05-11); partial coverage via Workstream T qualitative back-fill (≥ 20 examples × 6 failure modes) — see [docs/manuscript/limitations.md](../../docs/manuscript/limitations.md).

---

## Cross-references

- **Per-RQ verdicts**: [project_plan/RQ_STATUS.md](../../project_plan/RQ_STATUS.md) (single source of truth for headline status).
- **Narrative results**: [docs/RESULTS.md](../../docs/RESULTS.md) §1–§8.
- **Framework definition**: [docs/metric_plan.md](../../docs/metric_plan.md) — full module → output-path mapping for every metric × model cell.
- **Aggregated CSV**: [results/metrics.csv](../../metrics.csv) (F1 deliverable; one row per evaluation result; ~150k rows × 20 cols).
- **Per-model bar chart**: [results/figs/{alias}/baselines_4cat_bars.png](../../figs/{alias}/baselines_4cat_bars.png) (F2 deliverable).
- **Layer × α decomposition**: [results/figs/{alias}/heatmaps/](../../figs/{alias}/heatmaps/) — per-PII two-panel figures (F3 deliverable).

---

## Maintenance note

This report regenerates via `scripts/render_4cat_report.py` (F5). When per-pipeline JSONs change, re-run the script to refresh the headline numbers. The script is idempotent — running it twice produces byte-identical output (modulo the `Date generated` line at the top).
"""


def main() -> int:
    for alias in MODELS:
        drops = _compute_drop_table(alias)
        coh = _coherence_snapshot(alias)
        det = _detoxify_snapshot(alias)

        if drops is None:
            print(f"  [skip] {alias} (no baselines.json)")
            continue

        body = TEMPLATE.format(
            alias=alias,
            drop_table=_format_drop_table(drops),
            coherence=_format_coherence(coh),
            detoxify=_format_detoxify(det),
        )

        out = REPO_ROOT / "results" / alias / "eval" / "4_category_report.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(body)
        print(f"  Wrote {out.relative_to(REPO_ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
