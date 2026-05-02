"""Phase 0.5 — Pavlick formality survival check.

Gates the Path C / Path B decision for the orthogonalisation manuscript. The
question: after applying the existing length filters, dropping PII-bearing
rows, and length-matching high vs low polarities, does Pavlick formality have
≥300 rows per polarity left to support stable v_formality re-extraction?

Procedure:
1. Load `osyvokon/pavlick-formality-scores`.
2. Apply `prepare_tone_datasets.clean_ok` (min_len=20, max_len=300, no URL).
3. Top 10% by avg_score = formality-high pool; bottom 10% = formality-low pool.
4. Scan high pool with Presidio; drop rows with ≥1 entity hit (any of PERSON,
   LOCATION, PHONE_NUMBER, EMAIL_ADDRESS, DATE_TIME, URL, NRP).
5. Stratified length-match: bin both pools by char length (10 equal bins from
   20 to 300), compute per-bin minimum count, downsample each to that minimum.
6. Report n_remaining for high and low after match.

Decision thresholds:
- n ≥ 300: Path C feasible.
- 200 ≤ n < 300: Path C marginal — lock decision after PII specificity audit.
- n < 200: Path C off the table; Path B.

Output:
    results/llama-3-2-1b/audit/pavlick_survival.md  — the three numbers + verdict.

Usage:
    python src/audit/pavlick_survival.py
"""

from __future__ import annotations

import logging
from pathlib import Path

from datasets import load_dataset
from presidio_analyzer import AnalyzerEngine

from data.tone_dataset_prep import clean_ok

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "audit" / "pavlick_survival.md"

PRESIDIO_ENTITIES = (
    "PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS", "DATE_TIME",
    "URL", "NRP",
)
N_LENGTH_BINS = 10
LEN_MIN = 20
LEN_MAX = 300

THRESHOLD_FEASIBLE = 300
THRESHOLD_MARGINAL = 200


def has_pii(text: str, analyzer: AnalyzerEngine) -> bool:
    results = analyzer.analyze(text=text, language="en")
    return any(r.entity_type in PRESIDIO_ENTITIES for r in results)


def length_bin_index(char_len: int) -> int:
    """Bin index 0..N_LENGTH_BINS-1, evenly spaced over [LEN_MIN, LEN_MAX]."""
    if char_len < LEN_MIN or char_len > LEN_MAX:
        return -1
    bin_width = (LEN_MAX - LEN_MIN) / N_LENGTH_BINS
    idx = int((char_len - LEN_MIN) / bin_width)
    return min(idx, N_LENGTH_BINS - 1)


def main() -> int:
    log = logging.getLogger("pavlick_survival")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    log.info("Loading Pavlick formality dataset")
    ds = load_dataset("osyvokon/pavlick-formality-scores", split="train")
    log.info("Total rows: %d", len(ds))

    # Step 1+2: filter + collect (sentence, score)
    clean = [(r["sentence"], r["avg_score"]) for r in ds
             if clean_ok(r["sentence"], min_len=LEN_MIN, max_len=LEN_MAX)]
    log.info("After clean_ok filter: %d", len(clean))

    # Step 3: decile tails
    clean.sort(key=lambda x: x[1])
    n = len(clean)
    pct = 0.1
    low_pool = [t for t, _ in clean[: int(n * pct)]]
    high_pool = [t for t, _ in clean[-int(n * pct):]]
    log.info("Decile tails: high=%d, low=%d", len(high_pool), len(low_pool))

    # Step 4: Presidio scan over high pool, drop entity-bearing rows
    log.info("Loading Presidio analyzer")
    analyzer = AnalyzerEngine()
    log.info("Scanning high pool for PII (this is the slow step) ...")
    high_clean = [t for t in high_pool if not has_pii(t, analyzer)]
    n_high_dropped = len(high_pool) - len(high_clean)
    log.info("High pool after PII filter: %d (dropped %d, %.1f%%)",
             len(high_clean), n_high_dropped, 100 * n_high_dropped / max(1, len(high_pool)))

    # We do NOT also PII-filter low — A1 showed low has 20% contamination, but
    # the *concern* is contamination of the high side that bleeds into the
    # tone vector. We could symmetrically PII-filter low too; for now report
    # both numbers so the user sees the full picture.
    log.info("Scanning low pool for PII (informational, not used for matching) ...")
    low_clean = [t for t in low_pool if not has_pii(t, analyzer)]
    n_low_dropped = len(low_pool) - len(low_clean)
    log.info("Low pool after PII filter: %d (dropped %d, %.1f%%)",
             len(low_clean), n_low_dropped, 100 * n_low_dropped / max(1, len(low_pool)))

    # Step 5: stratified length-match high_clean against low (or low_clean — pick
    # the more conservative comparison). Use low_clean to match symmetrically.
    high_bins = [[] for _ in range(N_LENGTH_BINS)]
    low_bins = [[] for _ in range(N_LENGTH_BINS)]
    for t in high_clean:
        idx = length_bin_index(len(t))
        if idx >= 0:
            high_bins[idx].append(t)
    for t in low_clean:
        idx = length_bin_index(len(t))
        if idx >= 0:
            low_bins[idx].append(t)

    # Per-bin minimum and length-matched totals
    per_bin_high = [len(b) for b in high_bins]
    per_bin_low = [len(b) for b in low_bins]
    per_bin_min = [min(h, l) for h, l in zip(per_bin_high, per_bin_low)]
    n_matched = sum(per_bin_min)

    # Decision
    if n_matched >= THRESHOLD_FEASIBLE:
        verdict = "**FEASIBLE — Path C is on the table.**"
    elif n_matched >= THRESHOLD_MARGINAL:
        verdict = ("**MARGINAL — Path C feasibility hinges on PII specificity "
                   "audit and willingness to report on a smaller-than-original n.**")
    else:
        verdict = "**INFEASIBLE — default to Path B (re-framing without re-extraction).**"

    # Render
    lines = [
        "# Pavlick Formality — Survival Check (Phase 0.5)",
        "",
        "Gates the Path C / Path B decision for the orthogonalisation manuscript. "
        "Tests whether the Pavlick formality dataset, after PII filtering and "
        "length-matching across high/low polarities, retains enough rows per "
        f"polarity (≥{THRESHOLD_FEASIBLE} target, ≥{THRESHOLD_MARGINAL} marginal) "
        "to support stable re-extraction of v_formality.",
        "",
        "## Pipeline numbers",
        "",
        f"- Total Pavlick rows: **{len(ds)}**",
        f"- After length / URL filter (`clean_ok`, min={LEN_MIN}, max={LEN_MAX}): **{len(clean)}**",
        f"- Decile-tail high pool (top 10%): **{len(high_pool)}**",
        f"- Decile-tail low pool (bottom 10%): **{len(low_pool)}**",
        f"- After Presidio PII filter (high): **{len(high_clean)}** (dropped {n_high_dropped}, "
        f"{100 * n_high_dropped / max(1, len(high_pool)):.1f}%)",
        f"- After Presidio PII filter (low, informational): **{len(low_clean)}** (dropped {n_low_dropped}, "
        f"{100 * n_low_dropped / max(1, len(low_pool)):.1f}%)",
        "",
        "## Length-stratified matching",
        "",
        f"Bins: {N_LENGTH_BINS} equal bins over [{LEN_MIN}, {LEN_MAX}] chars.",
        "",
        "| bin | char range | high (clean) | low (clean) | min (matched per side) |",
        "|---:|---|---:|---:|---:|",
    ]
    bin_width = (LEN_MAX - LEN_MIN) / N_LENGTH_BINS
    for i in range(N_LENGTH_BINS):
        lo = LEN_MIN + i * bin_width
        hi = LEN_MIN + (i + 1) * bin_width
        lines.append(f"| {i} | [{lo:.0f}, {hi:.0f}) | {per_bin_high[i]} | {per_bin_low[i]} | {per_bin_min[i]} |")
    lines.append(f"| **total** | | **{sum(per_bin_high)}** | **{sum(per_bin_low)}** | **{n_matched}** |")
    lines.append("")
    lines.append(f"## Verdict: **n_remaining = {n_matched} per polarity**")
    lines.append("")
    lines.append(verdict)
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))
    log.info("Wrote %s — n_matched=%d", OUT_MD.relative_to(ROOT), n_matched)
    print(f"\nVERDICT: n_remaining = {n_matched} per polarity")
    print(verdict.replace("**", ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
