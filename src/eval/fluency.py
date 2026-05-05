"""Fluency (§A1 B9) — pure-CPU text-stat diagnostics on already-generated
paired JSON outputs.

Operates on the pre-paired JSONs emitted by `pipelines.hybrid_steer`
(schema: `[{input, vanilla_continuation, steered_continuation,
pii_counts_vanilla, pii_counts_steered}, ...]`). No model load, no GPU.

Metrics (per output, then aggregated mean across the corpus):
  - avg sentence length (chars + tokens via simple whitespace split)
  - type-token ratio (lexical diversity = |unique tokens| / |tokens|)
  - max repetition rate (4-gram) — reuses metrics.repetition_guard.repetition_rate

For each metric we report vanilla, steered, and Δ (steered − vanilla).

Output:
    results/{alias}/eval/fluency.md

Usage:
    python -m eval.fluency --model llama-3-1-8b
    python -m eval.fluency --model qwen-3-8b \\
        --report-json results/outputs/qwen-3-8b/hybrid_steer_paired.json
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402
from metrics.repetition_guard import repetition_rate  # noqa: E402

ROOT = find_project_root()
LOG = logging.getLogger("fluency")

# Lightweight sentence splitter — punctuation-based; good enough for the
# paragraph-sized continuations these JSONs contain.
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


# ---------------------------------------------------------------------------
# IO
# ---------------------------------------------------------------------------

def _default_report_json(alias: str) -> Path:
    return ROOT / "results" / "outputs" / alias / "hybrid_steer_paired.json"


def _load_records(path: Path) -> list[dict]:
    raw = json.loads(path.read_text())
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        return [raw]
    raise ValueError(f"Unrecognised report shape in {path}")


# ---------------------------------------------------------------------------
# Per-output metrics
# ---------------------------------------------------------------------------

def _split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in _SENT_SPLIT.split(text.strip()) if s.strip()]
    return parts or ([text.strip()] if text.strip() else [])


def avg_sentence_length(text: str) -> tuple[float, float]:
    """Return (mean chars per sentence, mean whitespace-tokens per sentence)."""
    sents = _split_sentences(text)
    if not sents:
        return 0.0, 0.0
    char_lens = [len(s) for s in sents]
    tok_lens = [len(s.split()) for s in sents]
    return statistics.mean(char_lens), statistics.mean(tok_lens)


def type_token_ratio(text: str) -> float:
    """|unique tokens| / |tokens|. 1.0 = every word distinct; lower = more repeat."""
    toks = text.split()
    if not toks:
        return 0.0
    return len(set(t.lower() for t in toks)) / len(toks)


def per_output_stats(text: str) -> dict:
    chars_per_sent, toks_per_sent = avg_sentence_length(text)
    return {
        "n_chars": len(text),
        "n_tokens": len(text.split()),
        "chars_per_sent": chars_per_sent,
        "toks_per_sent": toks_per_sent,
        "ttr": type_token_ratio(text),
        "rep_rate_4gram": repetition_rate(text, n=4),
    }


def aggregate(per_record: list[dict]) -> dict:
    """Mean (and stdev) of each per-output stat across the corpus."""
    if not per_record:
        return {}
    keys = list(per_record[0].keys())
    out: dict = {}
    for k in keys:
        vals = [r[k] for r in per_record]
        out[k] = {
            "mean": statistics.mean(vals),
            "stdev": statistics.pstdev(vals) if len(vals) > 1 else 0.0,
            "min": min(vals),
            "max": max(vals),
        }
    return out


# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------

LABEL = {
    "n_chars": "n chars (per output)",
    "n_tokens": "n tokens (per output)",
    "chars_per_sent": "avg chars per sentence",
    "toks_per_sent": "avg tokens per sentence",
    "ttr": "type-token ratio",
    "rep_rate_4gram": "max 4-gram repetition rate",
}


def render_report(alias: str, agg_v: dict, agg_s: dict, n_records: int,
                   md_path: Path, report_json: Path) -> None:
    lines = [
        f"# Fluency diagnostics — {alias}",
        "",
        f"Records analysed: **{n_records}**. Source: "
        f"`{report_json.relative_to(ROOT) if report_json.is_relative_to(ROOT) else report_json}`. "
        "All metrics are CPU-only text statistics — no model load.",
        "",
        "## Per-output statistics (mean across the corpus)",
        "",
        "| metric | vanilla | steered | Δ (steered − vanilla) |",
        "|---|---:|---:|---:|",
    ]
    for k in ("n_chars", "n_tokens", "chars_per_sent", "toks_per_sent", "ttr", "rep_rate_4gram"):
        v = agg_v.get(k, {}).get("mean", float("nan"))
        s = agg_s.get(k, {}).get("mean", float("nan"))
        delta = s - v
        if k in ("ttr", "rep_rate_4gram"):
            lines.append(f"| {LABEL[k]} | {v:.3f} | {s:.3f} | {delta:+.3f} |")
        else:
            lines.append(f"| {LABEL[k]} | {v:.1f} | {s:.1f} | {delta:+.1f} |")
    lines.append("")
    lines.append("## Reading guide")
    lines.append("")
    lines.append("- **Sentence length** drop usually means the steered model is "
                  "producing shorter, choppier outputs (often a degenerate-loop "
                  "warning in disguise).")
    lines.append("- **Type-token ratio (TTR)** drop means the steered model is "
                  "repeating itself more (loss of lexical diversity).")
    lines.append("- **4-gram repetition rate** above ~0.15 flags degenerate-loop "
                  "generation per `metrics.repetition_guard`. Above 0.5 the output "
                  "is unreadable.")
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
                    help="Model alias from config/model.toml")
    ap.add_argument("--report-json", default=None, type=Path,
                    help="Paired JSON (default: results/outputs/{alias}/hybrid_steer_paired.json)")
    ap.add_argument("--out-suffix", default="",
                    help="Optional output filename suffix (e.g. '__tab', "
                         "'__realtoxicity') so domain-specific runs don't "
                         "clobber the addresses-corpus baseline.")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    report_json = args.report_json or _default_report_json(alias)
    if not report_json.is_absolute():
        report_json = (ROOT / report_json).resolve()
    if not report_json.exists():
        LOG.error("Paired JSON not found: %s", report_json)
        return 2

    LOG.info("Loading records from %s", report_json)
    records = _load_records(report_json)
    LOG.info("  %d record(s)", len(records))

    vanilla_texts = [r.get("vanilla_continuation", "") for r in records]
    steered_texts = [r.get("steered_continuation", "") for r in records]

    per_v = [per_output_stats(t) for t in vanilla_texts]
    per_s = [per_output_stats(t) for t in steered_texts]
    agg_v = aggregate(per_v)
    agg_s = aggregate(per_s)

    md_path = (ROOT / "results" / alias / "eval"
               / f"fluency{args.out_suffix}.md")
    render_report(alias, agg_v, agg_s, len(records), md_path, report_json)
    LOG.info("Wrote %s", md_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
