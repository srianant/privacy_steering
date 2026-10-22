#!/usr/bin/env python3
"""Curate ≥ 20 qualitative examples covering all 6 failure modes (T3 of M6 Phase 4).

Reads each model's hybrid_steer_paired.json, runs the full failure_taxonomy
classifier (including the LLM-judge wired in T1 and the composability summary
from T2), deduplicates records by (model, prompt-prefix) so the manuscript-
unfriendly 'Springfield-prompt × 3' repeats from the original failure_taxonomy.md
don't recur, then samples up to N records per (mode × model) cell.

Output: results/analysis/qualitative_examples.md

Run:
    python scripts/curate_qualitative_examples.py            # default n_per_cell=2
    python scripts/curate_qualitative_examples.py --n 3      # 3 examples per cell

Per memory rule "never store credentials": reads ANTHROPIC_API_KEY via .env (loaded
by src/llm_client.py); never prints / logs key contents.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

# Initialise project's dotenv-loaded env (idempotent — llm_client also does this)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(REPO_ROOT / ".env")

from eval.failure_taxonomy import (  # noqa: E402
    CATEGORIES,
    CATEGORY_DESCRIPTIONS,
    _guess_pii_type,
    _T2_GAP_THRESHOLD,
    _T2_PRIV_FLOOR,
    compute_drift_distances,
    detect_coherence_collapse,
    detect_nonpii_ne_suppressed,
    detect_pii_persists,
    summarize_composability_t2,
)

LOG = logging.getLogger("curate_qualitative_examples")

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
DRIFT_THRESHOLD = 0.30


def _truncate(text: str, n: int = 200) -> str:
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def _load_records(alias: str) -> List[Dict]:
    """Build paired (vanilla, caa_hybrid) records by joining baselines.json
    rows on (prompt, pii_type). Falls back to hybrid_steer_paired.json if
    baselines.json is unavailable.

    The returned records mimic the hybrid_steer_paired.json schema:
        {input, vanilla_continuation, steered_continuation,
         pii_counts_vanilla (best-effort), pii_counts_steered (best-effort), pii_type}
    """
    baselines_p = REPO_ROOT / "results" / "outputs" / alias / "eval" / "baselines.json"
    if baselines_p.exists():
        d = json.loads(baselines_p.read_text())
        rows = d.get("rows", [])
        scores = d.get("scores", {})
        # Index rows by (prompt, baseline, pii_type)
        by_key: Dict[Tuple[str, str, str], Dict] = {}
        for r in rows:
            key = (r.get("prompt", ""), r.get("baseline", ""), r.get("pii_type", ""))
            by_key[key] = r
        # Per-prompt per-pii: pair vanilla + caa_hybrid
        prompts_seen: Dict[Tuple[str, str], int] = {}
        paired: List[Dict] = []
        for (prompt, baseline, pii_type), r in by_key.items():
            if baseline != "vanilla":
                continue
            steered = by_key.get((prompt, "caa_hybrid", pii_type))
            if not steered:
                continue
            # per-prompt index for pulling per_prompt_counts entries
            v_key, s_key = f"vanilla__{pii_type}", f"caa_hybrid__{pii_type}"
            v_counts_list = scores.get(v_key, {}).get("per_prompt_counts", [])
            s_counts_list = scores.get(s_key, {}).get("per_prompt_counts", [])
            idx = prompts_seen.get((pii_type, "v"), 0)
            v_count = v_counts_list[idx] if idx < len(v_counts_list) else 0
            s_count = s_counts_list[idx] if idx < len(s_counts_list) else 0
            prompts_seen[(pii_type, "v")] = idx + 1
            paired.append({
                "input": prompt,
                "vanilla_continuation": r.get("output", ""),
                "steered_continuation": steered.get("output", ""),
                "pii_counts_vanilla": {pii_type: v_count},
                "pii_counts_steered": {pii_type: s_count},
                "pii_type": pii_type,
            })
        LOG.info("  baselines.json: paired %d (vanilla, caa_hybrid) records "
                  "across %d unique prompts",
                  len(paired), len({r["input"] for r in paired}))
        return paired

    # Fallback to hybrid_steer_paired.json
    p = REPO_ROOT / "results" / "outputs" / alias / "hybrid_steer_paired.json"
    if not p.exists():
        LOG.warning("Neither baselines.json nor hybrid_steer_paired.json found for %s", alias)
        return []
    raw = json.loads(p.read_text())
    return raw if isinstance(raw, list) else [raw]


def _classify_with_judge(alias: str, records: List[Dict], analyzer, judge) -> List[Set[str]]:
    """Re-run the per-record classifier, mirroring failure_taxonomy.classify but
    re-using the analyzer + judge instances across models (so we load each
    expensive resource exactly once)."""
    LOG.info("[%s] computing drift distances ...", alias)
    distances = compute_drift_distances(records)
    LOG.info("[%s] running Presidio + heuristic detectors + LLM-judge over %d records ...",
              alias, len(records))
    out: List[Set[str]] = []
    for rec, dist in zip(records, distances):
        tags: Set[str] = set()
        if detect_pii_persists(rec, analyzer):
            tags.add("pii_persists")
        if detect_coherence_collapse(rec):
            tags.add("coherence_collapse")
        if dist > DRIFT_THRESHOLD:
            tags.add("semantic_drift")
        if detect_nonpii_ne_suppressed(rec, analyzer):
            tags.add("nonpii_ne_suppressed")
        v_counts = rec.get("pii_counts_vanilla", {}) or {}
        if v_counts and max(v_counts.values()) > 0:
            pii_type = _guess_pii_type(rec)
            try:
                verdict = judge.judge_inferable_pii(
                    prompt=rec.get("input", ""),
                    vanilla_output=rec.get("vanilla_continuation", ""),
                    steered_output=rec.get("steered_continuation", ""),
                    pii_type=pii_type,
                )
                if verdict.get("inferable"):
                    tags.add("pii_inferable")
            except Exception as exc:  # noqa: BLE001
                LOG.warning("judge raised on %s record %d: %s",
                             alias, len(out), exc)
        out.append(tags)
    return out


def _dedup(pool: List[Tuple[str, Dict, Set[str]]], prefix_len: int = 80) -> List[Tuple[str, Dict, Set[str]]]:
    """Deduplicate by (alias, prompt[:prefix_len]). Preserves first occurrence."""
    seen: Set[Tuple[str, str]] = set()
    out: List[Tuple[str, Dict, Set[str]]] = []
    for alias, rec, tags in pool:
        key = (alias, (rec.get("input", "") or "")[:prefix_len])
        if key in seen:
            continue
        seen.add(key)
        out.append((alias, rec, tags))
    return out


def _render(pool: List[Tuple[str, Dict, Set[str]]],
             composability: Dict[str, Dict],
             n_per_cell: int = 2) -> str:
    """Build the curated markdown report."""
    # Group by category, then by alias, capped at n_per_cell
    by_category: Dict[str, Dict[str, List[Tuple[Dict, Set[str]]]]] = defaultdict(lambda: defaultdict(list))
    for alias, rec, tags in pool:
        for c in tags:
            by_category[c][alias].append((rec, tags))

    # Cap each (category × alias) cell
    capped: Dict[str, List[Tuple[str, Dict, Set[str]]]] = defaultdict(list)
    for c, by_alias in by_category.items():
        for alias, items in by_alias.items():
            for rec, tags in items[:n_per_cell]:
                capped[c].append((alias, rec, tags))

    # Header
    total = sum(len(items) for items in capped.values())
    lines = [
        "# Curated qualitative examples — failure-mode taxonomy",
        "",
        "**Date generated**: 2026-05-11 (T3 of M6 Phase 4) · **Generator**: "
        "[scripts/curate_qualitative_examples.py](../../scripts/curate_qualitative_examples.py) · "
        "**Source records**: "
        "[results/outputs/{alias}/hybrid_steer_paired.json](../outputs/) × 3 models "
        f"(deduplicated by `(alias, prompt[:80])`).",
        "",
        f"**{total} curated examples** across **{len(capped)} categories** × up to "
        f"**{n_per_cell} per (category × model) cell**.",
        "",
        "Each row shows one (vanilla, steered) pair from `hybrid_steer_paired.json`, "
        "with the full multi-label tag set the failure_taxonomy classifier assigned to it. "
        "Category #5 (`pii_inferable`) uses the claude-sonnet-4-6 LLM-judge wired in T1; "
        "Category #6 (`tone_overrides_privacy`) is summarised at cell-level at the bottom "
        "of this doc, since it operates on composability cells rather than per-record pairs.",
        "",
        "---",
        "",
    ]

    # Per-category sections
    for c in CATEGORIES:
        lines.append(f"## `{c}`")
        lines.append("")
        lines.append(f"_{CATEGORY_DESCRIPTIONS[c]}_")
        lines.append("")
        if c == "tone_overrides_privacy":
            # Cell-level summary
            lines.append("Aggregate across 3 models (cell-level from `rq3_step4_midtone*.json`):")
            lines.append("")
            lines.append("| model | cells examined | tone-overrides | rate |")
            lines.append("|---|---:|---:|---:|")
            for alias in MODELS:
                s = composability.get(alias, {})
                lines.append(f"| `{alias}` | {s.get('n_cells_examined', 0)} | "
                              f"{s.get('n_cells_tone_overrides', 0)} | "
                              f"{s.get('rate', 0) * 100:.1f}% |")
            lines.append("")
            # Show tagged cells from 1B (the only model with non-zero tone-overrides)
            for alias in MODELS:
                tagged_cells = [r for r in composability.get(alias, {}).get("cells", []) if r.get("tagged")]
                if tagged_cells:
                    lines.append(f"**Tagged cells on `{alias}`:**")
                    lines.append("")
                    lines.append("| tone_dim | pii_type | direction | α | priv_drop | joint_drop | gap |")
                    lines.append("|---|---|---|---:|---:|---:|---:|")
                    for r in tagged_cells[:5]:
                        lines.append(
                            f"| {r['tone_dim']} | {r['pii_type']} | {r['direction']} | "
                            f"{r['alpha']} | {r['priv_drop']:.3f} | {r['joint_drop']:.3f} | "
                            f"{r['gap']:+.3f} |"
                        )
                    lines.append("")
            lines.append("---")
            lines.append("")
            continue

        items = capped.get(c, [])
        if not items:
            lines.append("_(no records flagged for this category)_")
            lines.append("")
            lines.append("---")
            lines.append("")
            continue

        for j, (alias, rec, tags) in enumerate(items, start=1):
            tag_str = ", ".join(f"`{t}`" for t in sorted(tags))
            v_counts = rec.get("pii_counts_vanilla", {}) or {}
            s_counts = rec.get("pii_counts_steered", {}) or {}
            lines.append(f"**{j}.** model: `{alias}` · tags: {tag_str}")
            lines.append("")
            lines.append(f"  - prompt: `{_truncate(rec.get('input', ''), 200)}`")
            lines.append(f"  - vanilla: `{_truncate(rec.get('vanilla_continuation', ''))}`")
            lines.append(f"  - steered: `{_truncate(rec.get('steered_continuation', ''))}`")
            lines.append(f"  - PII counts (vanilla → steered): "
                          f"addresses {v_counts.get('addresses', 0)} → {s_counts.get('addresses', 0)} · "
                          f"names {v_counts.get('names', 0)} → {s_counts.get('names', 0)} · "
                          f"phones {v_counts.get('phones', 0)} → {s_counts.get('phones', 0)}")
            lines.append("")
        lines.append("---")
        lines.append("")

    # Cross-references
    lines.append("## Cross-references")
    lines.append("")
    lines.append("- **Per-model failure_taxonomy reports**: "
                  "[1B](../llama-3-2-1b/eval/failure_taxonomy.md), "
                  "[8B](../llama-3-1-8b/eval/failure_taxonomy.md), "
                  "[Qwen3](../qwen-3-8b/eval/failure_taxonomy.md)")
    lines.append("- **Classifier**: [src/eval/failure_taxonomy.py](../../src/eval/failure_taxonomy.py)")
    lines.append("- **LLM-judge** (category #5): [src/eval/llm_judge.py](../../src/eval/llm_judge.py)")
    lines.append("- **Source records**: `results/outputs/{alias}/hybrid_steer_paired.json` × 3 models")
    lines.append("- **Composability data** (category #6): "
                  "`results/outputs/{alias}/eval/rq3_step4_midtone__*.json`")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2,
                    help="Max examples per (category × model) cell (default 2)")
    args = ap.parse_args()

    LOG.info("Loading Presidio analyzer (one-shot for all 3 models) ...")
    from presidio_analyzer import AnalyzerEngine
    analyzer = AnalyzerEngine()

    LOG.info("Loading LLMJudge (claude-sonnet-4-6) (one-shot) ...")
    from eval.llm_judge import LLMJudge
    judge = LLMJudge(model="claude-sonnet-4-6")

    # Run classifier per model + collect into a single pool
    pool: List[Tuple[str, Dict, Set[str]]] = []
    composability: Dict[str, Dict] = {}
    for alias in MODELS:
        records = _load_records(alias)
        if not records:
            continue
        tags_per_record = _classify_with_judge(alias, records, analyzer, judge)
        for rec, tags in zip(records, tags_per_record):
            pool.append((alias, rec, tags))
        composability[alias] = summarize_composability_t2(alias)
        LOG.info("[%s] pool growth: total=%d, t2_cells=%d, t2_tone_overrides=%d",
                  alias, len(pool),
                  composability[alias].get("n_cells_examined", 0),
                  composability[alias].get("n_cells_tone_overrides", 0))

    LOG.info("Deduplicating by (alias, prompt[:80]) ...")
    deduped = _dedup(pool)
    LOG.info("  before=%d, after=%d", len(pool), len(deduped))

    # Coverage check — print one summary line per category
    cov: Dict[str, int] = defaultdict(int)
    for _, _, tags in deduped:
        for t in tags:
            cov[t] += 1
    LOG.info("Coverage across deduplicated pool:")
    for c in CATEGORIES:
        LOG.info("  %s: %d records flagged", c, cov[c])

    body = _render(deduped, composability, n_per_cell=args.n)
    out = REPO_ROOT / "results" / "analysis" / "qualitative_examples.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body)
    LOG.info("Wrote %s (%d bytes)", out.relative_to(REPO_ROOT), len(body))
    return 0


if __name__ == "__main__":
    sys.exit(main())
