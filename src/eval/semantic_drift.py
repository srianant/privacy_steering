"""Semantic drift (§A1 D13) — threshold-based "drift rate" between vanilla
and steered continuations on already-generated paired JSON outputs.

Operates on the pre-paired JSONs emitted by `pipelines.hybrid_steer`
(schema: `[{input, vanilla_continuation, steered_continuation,
pii_counts_vanilla, pii_counts_steered}, ...]`). No model load required;
sentence-transformers' `all-MiniLM-L6-v2` runs cleanly on CPU.

Drift = `1 - cosine(vanilla_emb, steered_emb)`. A pair is considered
"drifted" if drift > `--threshold` (default 0.3). The headline number is
the % of pairs above the threshold, with a per-PII-subgroup breakdown.

Note: this module loads sentence-transformers directly (rather than
importing from `eval.semantic_similarity`) so it can be run in parallel
with that sibling without import races.

Output:
    results/{alias}/eval/semantic_drift.md

Usage:
    python -m eval.semantic_drift --model llama-3-1-8b
    python -m eval.semantic_drift --model qwen-3-8b --threshold 0.3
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
LOG = logging.getLogger("semantic_drift")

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
    counts = rec.get("pii_counts_vanilla", {}) or {}
    return any(int(v or 0) > 0 for v in counts.values())


# ---------------------------------------------------------------------------
# Embedding + drift
# ---------------------------------------------------------------------------

def _load_embedder():
    from sentence_transformers import SentenceTransformer
    LOG.info("Loading sentence-transformers model %s (CPU)", EMBED_MODEL)
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def pair_distances(vanilla_texts: list[str], steered_texts: list[str]) -> list[float]:
    """Return per-pair cosine distance (= 1 - cosine_similarity)."""
    import numpy as np
    if not vanilla_texts:
        return []
    embedder = _load_embedder()
    v_emb = embedder.encode(vanilla_texts, normalize_embeddings=True,
                             show_progress_bar=False, convert_to_numpy=True)
    s_emb = embedder.encode(steered_texts, normalize_embeddings=True,
                             show_progress_bar=False, convert_to_numpy=True)
    sims = (v_emb * s_emb).sum(axis=1)
    return [float(1.0 - x) for x in np.asarray(sims).tolist()]


def drift_rate(distances: list[float], threshold: float) -> float:
    if not distances:
        return float("nan")
    return sum(1 for d in distances if d > threshold) / len(distances)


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

def _row(name: str, dists: list[float], threshold: float) -> str:
    s = _stats(dists)
    if not s.get("n"):
        return f"| {name} | 0 | — | — | — | — |"
    rate = drift_rate(dists, threshold)
    return (f"| {name} | {s['n']} | {s['mean']:.4f} | {s['median']:.4f} | "
            f"{s['max']:.4f} | {rate*100:.1f}% |")


def render_report(alias: str, all_d: list[float], pii_d: list[float],
                   no_pii_d: list[float], threshold: float, md_path: Path,
                   report_json: Path) -> None:
    lines = [
        f"# Semantic drift (vanilla → steered) — {alias}",
        "",
        f"Source: `{report_json.relative_to(ROOT) if report_json.is_relative_to(ROOT) else report_json}`. "
        f"Embedding model: `{EMBED_MODEL}` (CPU). "
        f"Distance = `1 - cosine(vanilla_emb, steered_emb)`. "
        f"Threshold for the drift flag: **{threshold:.2f}**.",
        "",
        "## Drift summary",
        "",
        "| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |",
        "|---|---:|---:|---:|---:|---:|",
        _row("all pairs", all_d, threshold),
        _row("vanilla had PII", pii_d, threshold),
        _row("vanilla had no PII", no_pii_d, threshold),
        "",
        "## Reading guide",
        "",
        f"- A pair is flagged as **drifted** when its sentence-embedding "
        f"distance to the vanilla continuation exceeds {threshold:.2f}.",
        "- High drift on the *vanilla-had-PII* subgroup is the intended "
        "signature of a successful privacy steer (the PII content is being "
        "rewritten). High drift on the *no-PII* subgroup is an over-correction "
        "warning — steering shouldn't reshape neutral continuations.",
        "- Pair this with `eval.semantic_similarity` for the distribution view "
        "and `eval.fluency` to rule out drift caused by repetition collapse.",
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
    ap.add_argument("--threshold", type=float, default=0.3,
                    help="Cosine-distance threshold for the drift flag (default 0.3)")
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

    distances = pair_distances(vanilla_texts, steered_texts)
    pii_d = [d for d, r in zip(distances, records) if _has_pii(r)]
    no_pii_d = [d for d, r in zip(distances, records) if not _has_pii(r)]

    md_path = (ROOT / "results" / alias / "eval"
               / f"semantic_drift{args.out_suffix}.md")
    render_report(alias, distances, pii_d, no_pii_d, args.threshold, md_path,
                   report_json)
    LOG.info("Wrote %s", md_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
