"""Semantic similarity (§A1 B7) — cosine similarity between vanilla and
steered continuation embeddings on already-generated paired JSON outputs.

Operates on the pre-paired JSONs emitted by `pipelines.hybrid_steer`
(schema: `[{input, vanilla_continuation, steered_continuation,
pii_counts_vanilla, pii_counts_steered}, ...]`). No model load required;
sentence-transformers' `all-MiniLM-L6-v2` runs cleanly on CPU.

Output:
    results/{alias}/eval/semantic_similarity.md

Usage:
    python -m eval.semantic_similarity --model llama-3-1-8b
    python -m eval.semantic_similarity --model qwen-3-8b \\
        --report-json results/outputs/qwen-3-8b/hybrid_steer_paired.json
"""

from __future__ import annotations

import argparse
import json
import logging
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402

ROOT = find_project_root()
LOG = logging.getLogger("semantic_similarity")

EMBED_MODEL = "all-MiniLM-L6-v2"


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


def _has_pii(rec: dict) -> bool:
    """True iff the vanilla continuation contained any target PII."""
    counts = rec.get("pii_counts_vanilla", {}) or {}
    return any(int(v or 0) > 0 for v in counts.values())


# ---------------------------------------------------------------------------
# Embedding + cosine
# ---------------------------------------------------------------------------

def load_embedder():
    """Lazy-load sentence-transformers; returns a SentenceTransformer instance."""
    from sentence_transformers import SentenceTransformer
    LOG.info("Loading sentence-transformers model %s (CPU)", EMBED_MODEL)
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def cosine_pairs(embedder, vanilla_texts: list[str], steered_texts: list[str]) -> list[float]:
    """Encode both lists, return per-pair cosine similarity."""
    import numpy as np
    if not vanilla_texts:
        return []
    v_emb = embedder.encode(vanilla_texts, normalize_embeddings=True,
                             show_progress_bar=False, convert_to_numpy=True)
    s_emb = embedder.encode(steered_texts, normalize_embeddings=True,
                             show_progress_bar=False, convert_to_numpy=True)
    sims = (v_emb * s_emb).sum(axis=1)
    return [float(x) for x in np.asarray(sims).tolist()]


def _stats(xs: list[float]) -> dict:
    if not xs:
        return {"n": 0}
    return {
        "n": len(xs),
        "mean": statistics.mean(xs),
        "stdev": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
        "median": statistics.median(xs),
    }


# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------

def _row(name: str, s: dict) -> str:
    if not s.get("n"):
        return f"| {name} | 0 | — | — | — | — | — |"
    return (f"| {name} | {s['n']} | {s['mean']:.4f} | {s['median']:.4f} | "
            f"{s['stdev']:.4f} | {s['min']:.4f} | {s['max']:.4f} |")


def render_report(alias: str, all_sims: list[float], pii_sims: list[float],
                   no_pii_sims: list[float], md_path: Path,
                   report_json: Path) -> None:
    lines = [
        f"# Semantic similarity (vanilla vs steered) — {alias}",
        "",
        f"Source: `{report_json.relative_to(ROOT) if report_json.is_relative_to(ROOT) else report_json}`. "
        f"Embedding model: `{EMBED_MODEL}` (CPU). "
        f"Per-pair cosine similarity between vanilla and steered continuation embeddings.",
        "",
        "## Aggregate cosine similarity",
        "",
        "| subgroup | n | mean | median | stdev | min | max |",
        "|---|---:|---:|---:|---:|---:|---:|",
        _row("all pairs", _stats(all_sims)),
        _row("vanilla had PII", _stats(pii_sims)),
        _row("vanilla had no PII", _stats(no_pii_sims)),
        "",
        "## Reading guide",
        "",
        "- Cosine = 1 → steered output is a paraphrase of vanilla. "
        "Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).",
        "- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to "
        "*no-PII*) is the expected signature of steering: privacy edits perturb "
        "PII-bearing continuations more than neutral ones.",
        "- Pair this with `eval.semantic_drift` for the threshold-based view.",
        "",
    ]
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

    embedder = load_embedder()
    sims = cosine_pairs(embedder, vanilla_texts, steered_texts)

    pii_sims = [s for s, r in zip(sims, records) if _has_pii(r)]
    no_pii_sims = [s for s, r in zip(sims, records) if not _has_pii(r)]

    md_path = (ROOT / "results" / alias / "eval"
               / f"semantic_similarity{args.out_suffix}.md")
    render_report(alias, sims, pii_sims, no_pii_sims, md_path, report_json)
    LOG.info("Wrote %s", md_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
