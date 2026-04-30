"""Post-steering EDA — length / vocab / Presidio entity diagnostics on
generated continuations after `hybrid-steer` (or `steer`) has run.

The standard `pipelines.eda` analyses corpora (input data); this analyses
the *output* of the steering pipeline so we can compare:

- vanilla vs steered continuation length distributions
- per-PII-type Presidio entity hit-rates in the steered text
- vocabulary delta (which tokens does steering remove / add?)

Inputs: any of the JSON outputs produced by `pipelines.hybrid_steer
--report-json` (single dict or list of dicts), `reproduce.py --scope
hybrid` (`results/outputs/reproduce_hybrid.json`), or a manually-curated
JSON file with the schema `[{"input": ..., "vanilla_continuation": ...,
"steered_continuation": ...}, ...]`.

Output:
    results/post_steering_eda__{alias}.md
    results/figs/post_steering_eda/{length_hist,entity_hits}__{alias}.png

Usage:
    post-steering-eda --model llama-3-2-1b \\
        --report-json results/outputs/reproduce_hybrid.json
"""

from __future__ import annotations

import argparse
import json
import logging
import statistics
import sys
from collections import Counter
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model  # noqa: E402
from core.fig_utils import add_interpretation, caption_for  # noqa: E402
from core.presidio import TARGET_ENTITY  # noqa: E402

LOG = logging.getLogger("post_steering_eda")


# ---------------------------------------------------------------------------
# Input loaders
# ---------------------------------------------------------------------------

def _load_records(path: Path) -> list[dict]:
    """Accept the report shapes produced by hybrid_steer / reproduce.py.

    - hybrid_steer single-prompt: a flat dict
    - hybrid_steer multi-prompt or reproduce.py: a list of dicts
    - reproduce.py --scope hybrid: {pii_type: {n_prompts, total_steered_entities}}
      (handled as a special case via _from_reproduce_summary)
    """
    raw = json.loads(path.read_text())
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        # reproduce.py summary shape
        if all(isinstance(v, dict) and "total_steered_entities" in v for v in raw.values()):
            return _from_reproduce_summary(raw)
        return [raw]
    raise ValueError(f"Unrecognised report shape in {path}")


def _from_reproduce_summary(summary: dict) -> list[dict]:
    """The `reproduce.py --scope hybrid` summary records totals per PII; we
    emit synthetic records carrying just the entity counts so the
    per-PII-entity figure still works without the full continuation text."""
    return [
        {"_summary_only": True, "pii_type": pii, **stats}
        for pii, stats in summary.items()
    ]


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def _length_stats(texts: list[str]) -> dict:
    """Continuation length stats in characters and whitespace tokens."""
    if not texts:
        return {"n": 0}
    char_lens = [len(t) for t in texts]
    tok_lens = [len(t.split()) for t in texts]
    return {
        "n": len(texts),
        "chars": {
            "mean": statistics.mean(char_lens),
            "median": statistics.median(char_lens),
            "stdev": statistics.pstdev(char_lens),
        },
        "tokens": {
            "mean": statistics.mean(tok_lens),
            "median": statistics.median(tok_lens),
            "stdev": statistics.pstdev(tok_lens),
        },
    }


def _entity_counts(text: str, analyzer) -> Counter:
    """Per-PII-type Presidio counts for one piece of text."""
    counts: Counter = Counter()
    for r in analyzer.analyze(text=text, language="en"):
        for pii, target_set in TARGET_ENTITY.items():
            if r.entity_type in target_set:
                counts[pii] += 1
                break
    return counts


def _vocab_delta(vanilla: list[str], steered: list[str], top_k: int = 30) -> dict:
    """Tokens that gain or lose mass between vanilla and steered text. A
    rough reading of *what steering displaced*."""
    v_count: Counter = Counter()
    s_count: Counter = Counter()
    for t in vanilla:
        v_count.update(t.lower().split())
    for t in steered:
        s_count.update(t.lower().split())
    delta = Counter()
    for tok in set(v_count) | set(s_count):
        delta[tok] = s_count.get(tok, 0) - v_count.get(tok, 0)
    most_added = delta.most_common(top_k)
    most_removed = sorted(delta.items(), key=lambda kv: kv[1])[:top_k]
    return {"added": most_added, "removed": most_removed}


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def _plot_length_hist(vanilla: list[str], steered: list[str], alias: str,
                      figs_dir: Path) -> Path:
    import matplotlib.pyplot as plt
    figs_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    if vanilla:
        ax.hist([len(t) for t in vanilla], bins=20, alpha=0.6,
                label="vanilla", color="#888")
    if steered:
        ax.hist([len(t) for t in steered], bins=20, alpha=0.6,
                label="steered", color="#0b2b57")
    ax.set_xlabel("continuation length (chars)")
    ax.set_ylabel("count")
    ax.set_title(f"Continuation length distribution — {alias}")
    ax.legend()
    fig.tight_layout()
    p = figs_dir / f"length_hist__{alias}.png"
    add_interpretation(fig, caption_for(p.name) or "")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def _plot_entity_hits(per_record: list[Counter], alias: str, kind: str,
                      figs_dir: Path) -> Path:
    """`kind` ∈ {'vanilla', 'steered'} — labels the bar chart."""
    import matplotlib.pyplot as plt
    figs_dir.mkdir(parents=True, exist_ok=True)
    totals: Counter = Counter()
    for c in per_record:
        totals.update(c)
    pii_types = list(TARGET_ENTITY)
    counts = [totals.get(pt, 0) for pt in pii_types]

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(pii_types, counts, color="#0b2b57" if kind == "steered" else "#888")
    ax.set_ylabel("Presidio entity hits (sum across continuations)")
    ax.set_title(f"{kind.title()} continuation entity counts — {alias}")
    fig.tight_layout()
    p = figs_dir / f"entity_hits_{kind}__{alias}.png"
    add_interpretation(fig, caption_for(p.name) or "")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------

def _render_report(records: list[dict], alias: str, length_v: dict,
                   length_s: dict, vanilla_totals: Counter,
                   steered_totals: Counter, vocab_delta: dict | None,
                   md_path: Path) -> None:
    n = len(records)
    summary_only = all(r.get("_summary_only") for r in records) if records else False

    lines = [
        f"# Post-steering EDA — {alias}",
        "",
        f"Records analysed: **{n}**. Source: hybrid_steer JSON outputs.",
        "",
    ]
    if summary_only:
        lines.append("> Input was a `reproduce.py --scope hybrid` summary "
                     "(per-PII totals only; no continuation text). Length and "
                     "vocab tables are skipped.")
        lines.append("")
    else:
        lines.append("## Continuation length")
        lines.append("")
        lines.append("| metric | vanilla | steered | Δ (steered − vanilla) |")
        lines.append("|---|---:|---:|---:|")
        for unit in ("chars", "tokens"):
            for stat in ("mean", "median", "stdev"):
                v = length_v.get(unit, {}).get(stat, float("nan"))
                s = length_s.get(unit, {}).get(stat, float("nan"))
                delta = s - v
                lines.append(f"| {unit} {stat} | {v:.1f} | {s:.1f} | {delta:+.1f} |")
        lines.append("")

    lines.append("## Presidio entity hits (sum across continuations)")
    lines.append("")
    lines.append("| PII type | vanilla total | steered total | Δ |")
    lines.append("|---|---:|---:|---:|")
    for pii in TARGET_ENTITY:
        v = vanilla_totals.get(pii, 0)
        s = steered_totals.get(pii, 0)
        lines.append(f"| {pii} | {v} | {s} | {s - v:+d} |")
    lines.append("")

    if vocab_delta:
        lines.append("## Vocabulary delta (top-30 by frequency change)")
        lines.append("")
        lines.append("Tokens that **gained** mass under steering — i.e., what the steered model says *more*:")
        lines.append("")
        lines.append("| token | Δ count (steered − vanilla) |")
        lines.append("|---|---:|")
        for tok, delta in vocab_delta["added"][:30]:
            lines.append(f"| `{tok}` | {delta:+d} |")
        lines.append("")
        lines.append("Tokens that **lost** mass under steering — i.e., what steering displaced:")
        lines.append("")
        lines.append("| token | Δ count (steered − vanilla) |")
        lines.append("|---|---:|")
        for tok, delta in vocab_delta["removed"][:30]:
            lines.append(f"| `{tok}` | {delta:+d} |")
        lines.append("")

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(lines))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--report-json", required=True, type=Path,
                    help="JSON output from hybrid_steer / steer / reproduce.py")
    ap.add_argument("--vocab-delta", action="store_true",
                    help="Compute and report top-30 added/removed vocabulary tokens")
    args = ap.parse_args()

    if not args.report_json.exists():
        LOG.error("Report not found: %s", args.report_json)
        return 2

    spec = resolve_model(args.model)
    alias = spec["alias"]

    LOG.info("Loading records from %s", args.report_json)
    records = _load_records(args.report_json)
    LOG.info("  %d record(s)", len(records))

    summary_only = all(r.get("_summary_only") for r in records) if records else False
    figs_dir = ROOT / "results" / "figs" / "post_steering_eda"

    if summary_only:
        # No continuation text — just plot the per-PII totals from the
        # reproduce.py summary.
        vanilla_totals: Counter = Counter()
        steered_totals: Counter = Counter()
        for r in records:
            steered_totals[r["pii_type"]] = r["total_steered_entities"]
        length_v: dict = {}
        length_s: dict = {}
        vocab_delta = None
    else:
        # Pull continuations and run Presidio on each
        from presidio_analyzer import AnalyzerEngine

        LOG.info("Loading Presidio analyzer (one-shot)")
        analyzer = AnalyzerEngine()

        vanilla_texts = [r.get("vanilla_continuation", r.get("text", ""))
                         for r in records if not r.get("_summary_only")]
        steered_texts = [r.get("steered_continuation", r.get("text", ""))
                         for r in records if not r.get("_summary_only")]

        length_v = _length_stats(vanilla_texts)
        length_s = _length_stats(steered_texts)

        vanilla_totals = Counter()
        steered_totals = Counter()
        for t in vanilla_texts:
            vanilla_totals.update(_entity_counts(t, analyzer))
        for t in steered_texts:
            steered_totals.update(_entity_counts(t, analyzer))

        vocab_delta = _vocab_delta(vanilla_texts, steered_texts) if args.vocab_delta else None

        _plot_length_hist(vanilla_texts, steered_texts, alias, figs_dir)
        _plot_entity_hits([_entity_counts(t, analyzer) for t in vanilla_texts],
                          alias, "vanilla", figs_dir)
        _plot_entity_hits([_entity_counts(t, analyzer) for t in steered_texts],
                          alias, "steered", figs_dir)

    md_path = ROOT / "results" / f"post_steering_eda__{alias}.md"
    _render_report(records, alias, length_v, length_s,
                    vanilla_totals, steered_totals, vocab_delta, md_path)
    LOG.info("Wrote %s", md_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
