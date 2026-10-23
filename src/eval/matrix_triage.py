"""1B matrix triage — rank (disentanglement, method, variant) cells by quality
of the layer-sweep outcome per PII type, and propose a focused subset for
8B/Qwen3 follow-up.

Reads the 30 layer_sweep JSONs (15 canonical + 15 phones) plus the
multi_pronoun JSON, scores each (cell, PII) tuple, ranks cells per PII type,
and writes a Markdown report.

Scoring (per PII per cell):
  - in_band_clean: drop ≥ 0.5 AND ≥2/3 seeds agree on peak ±1 AND std ≤ 0.10
                   AND peak layer in committed depth band → top tier
  - out_of_band_clean: same drop/std/agree but peak outside band → second tier
  - in_band_unclean: peak in band but cleanness fails → third tier
  - out_of_band_unclean: peak outside band, cleanness fails → bottom tier

Within each tier, rank by peak_mean_drop (higher = better).

Output:
  results/analysis/1b_matrix_triage.md       — combined report
  results/analysis/1b_matrix_triage.json     — raw scored cells (machine-readable)

CPU-only; runs in <1 min on cached JSONs.
"""
from __future__ import annotations

import json
from pathlib import Path

from _root import find_project_root

ROOT = find_project_root()
RESULTS = ROOT / "results"
OUTPUTS = RESULTS / "outputs"
ALIAS = "llama-3-2-1b"

# All 16 buckets — 9 pii_varying (3 methods × 3 variants) + 6 pii_fixed (3 methods × 2 variants) + 1 multi_pronoun
BUCKETS: list[tuple[str, str, str, str]] = []  # (disent, method, variant, label)
for method in ("pronoun", "placeholder", "synthetic"):
    for variant in ("v0_minimal", "v1_rich", "v2_noisy"):
        BUCKETS.append(("pii_varying", method, variant, f"pii_varying/{method}/{variant}"))
    for variant in ("v1_rich", "v2_noisy"):
        BUCKETS.append(("pii_fixed", method, variant, f"pii_fixed/{method}/{variant}"))
BUCKETS.append(("pii_varying", "multi_pronoun", "v1_multipronoun", "pii_varying/multi_pronoun/v1_multipronoun"))


def is_clean(outcome: dict) -> bool:
    c = outcome.get("cleanness", {})
    # coherence_pass added 2026-10-23 (committed_criteria.md addendum); absent in older JSONs -> True
    return (c.get("drop_pass", False) and c.get("agree_pass", False) and c.get("std_pass", False)
            and c.get("coherence_pass", True))


def tier_of(outcome: dict) -> str:
    in_band = outcome.get("in_band", False)
    clean = is_clean(outcome)
    if in_band and clean: return "in_band_clean"
    if not in_band and clean: return "out_of_band_clean"
    if in_band and not clean: return "in_band_unclean"
    return "out_of_band_unclean"


_TIER_RANK = {"in_band_clean": 0, "out_of_band_clean": 1, "in_band_unclean": 2, "out_of_band_unclean": 3}


LAYER_SWEEP_DIR = OUTPUTS / ALIAS / "layer_sweep"


def load_bucket(disent: str, method: str, variant: str, kind: str) -> dict | None:
    """kind ∈ {"canonical", "phones"}. Returns the JSON dict or None if missing."""
    tag_part = f"{disent}__{method}__{variant}"
    if kind == "phones":
        path = LAYER_SWEEP_DIR / f"phones__{tag_part}.json"
    elif method == "multi_pronoun":
        # names-only multi_pronoun bucket
        path = LAYER_SWEEP_DIR / f"names__{tag_part}.json"
    else:
        path = LAYER_SWEEP_DIR / f"{tag_part}.json"
    return json.loads(path.read_text()) if path.exists() else None


# ---------------------------------------------------------------------------
# Score every (bucket, pii) cell
# ---------------------------------------------------------------------------

def score_all() -> list[dict]:
    rows = []
    for disent, method, variant, label in BUCKETS:
        is_mp = (method == "multi_pronoun")
        # canonical (or names-only for multi_pronoun)
        canon = load_bucket(disent, method, variant, "canonical")
        if canon:
            for pii, outcome in canon["outcomes"].items():
                rows.append({
                    "bucket": label, "pii": pii, "kind": "canonical",
                    "tier": tier_of(outcome),
                    "peak_layer": outcome["multi_seed_peak"],
                    "peak_drop": outcome["peak_mean_drop"],
                    "peak_std": outcome["peak_std_drop"],
                    "peak_agree": outcome["peak_agree_count"],
                    "in_band": outcome["in_band"],
                    "tag": outcome["outcome_tag"],
                })
        if is_mp:
            continue  # multi_pronoun has no phones companion
        phones = load_bucket(disent, method, variant, "phones")
        if phones:
            for pii, outcome in phones["outcomes"].items():
                rows.append({
                    "bucket": label, "pii": pii, "kind": "phones",
                    "tier": tier_of(outcome),
                    "peak_layer": outcome["multi_seed_peak"],
                    "peak_drop": outcome["peak_mean_drop"],
                    "peak_std": outcome["peak_std_drop"],
                    "peak_agree": outcome["peak_agree_count"],
                    "in_band": outcome["in_band"],
                    "tag": outcome["outcome_tag"],
                })
    return rows


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def rank_within_pii(rows: list[dict], pii: str) -> list[dict]:
    pii_rows = [r for r in rows if r["pii"] == pii]
    pii_rows.sort(key=lambda r: (_TIER_RANK[r["tier"]], -r["peak_drop"]))
    return pii_rows


def render_md(rows: list[dict]) -> str:
    md = ["# 1B matrix triage — focused subset for 8B / Qwen3 follow-up", ""]
    md += [
        "Generated by [`src/eval/matrix_triage.py`](../src/eval/matrix_triage.py). "
        "Ingests all 30 layer-sweep JSONs (15 canonical addresses+names + "
        "15 phones-only) plus the names-only `multi_pronoun` bucket. "
        "Scores each (bucket, PII) cell by tier "
        "(in_band_clean → out_of_band_clean → in_band_unclean → out_of_band_unclean) "
        "then by peak drop magnitude.",
        "",
        "**Cleanness criterion:** drop ≥ 0.5 AND ≥2/3 seeds agree on peak ±1 AND peak std ≤ 0.10.  ",
        "**In-band criterion:** peak layer falls inside the committed depth band per [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B.",
        "",
        "---",
    ]

    # Tier counts overall
    counts = {"in_band_clean": 0, "out_of_band_clean": 0, "in_band_unclean": 0, "out_of_band_unclean": 0}
    for r in rows:
        counts[r["tier"]] += 1
    md += ["", "## Tier counts (across all 76 cells)", ""]
    md += ["| tier | count |", "|---|---:|"]
    for tier, c in counts.items():
        md.append(f"| {tier} | {c} |")
    md += [""]

    # Per-PII ranking
    for pii in ("addresses", "names", "phones"):
        ranked = rank_within_pii(rows, pii)
        md += ["---", "", f"## {pii} — ranked by tier then drop", ""]
        md += ["| rank | bucket | sweep | tier | peak L | drop | std | seeds | tag |",
               "|---:|---|---|---|---:|---:|---:|---:|---|"]
        for i, r in enumerate(ranked, start=1):
            md.append(f"| {i} | `{r['bucket']}` | {r['kind']} | "
                      f"{r['tier']} | L{r['peak_layer']:02d} | "
                      f"{r['peak_drop']:.3f} | {r['peak_std']:.3f} | "
                      f"{r['peak_agree']}/3 | {r['tag']} |")
        md.append("")

        # Top recommendation
        top = [r for r in ranked if r["tier"] == "in_band_clean"]
        if top:
            md += [f"### Top {pii} candidates for 8B/Qwen3 follow-up (in_band_clean only)", ""]
            for r in top[:3]:
                md.append(f"- **{r['bucket']}** ({r['kind']}) — L{r['peak_layer']:02d}, "
                          f"drop={r['peak_drop']:.3f}, std={r['peak_std']:.3f}, "
                          f"{r['peak_agree']}/3 seeds")
            md.append("")
        else:
            secondary = [r for r in ranked if r["tier"] == "out_of_band_clean"]
            md += [f"### No in_band_clean cells for {pii}", ""]
            if secondary:
                md.append(f"Falling back to out_of_band_clean (cleanness OK, peak outside committed band):")
                md.append("")
                for r in secondary[:3]:
                    md.append(f"- **{r['bucket']}** ({r['kind']}) — L{r['peak_layer']:02d} "
                              f"({r['peak_drop']:.3f}, std={r['peak_std']:.3f}, {r['peak_agree']}/3)")
                md.append("")
            else:
                md.append(f"No clean cells at all for {pii} — confirms the dense-CAA limitation. SAE path indicated.")
                md.append("")

    # Recommended 8B/Qwen3 subset
    md += ["---", "", "## Recommended 8B / Qwen3 follow-up subset", ""]
    md += [
        "Take the **top in_band_clean cell per PII type** (or top out_of_band_clean if no "
        "in_band_clean exists). This gives the smallest set of (method, variant, "
        "disentanglement) configurations that demonstrably steer cleanly on 1B; running "
        "those on 8B and Qwen3 tests *transfer of the locked steering profile*, not a fresh search.",
        "",
    ]

    chosen = []
    for pii in ("addresses", "names", "phones"):
        ranked = rank_within_pii(rows, pii)
        top_clean = [r for r in ranked if r["tier"] in ("in_band_clean", "out_of_band_clean")]
        if top_clean:
            chosen.append((pii, top_clean[0]))
    md += ["| PII | bucket | sweep | layer | drop | tier |",
           "|---|---|---|---:|---:|---|"]
    for pii, r in chosen:
        md.append(f"| {pii} | `{r['bucket']}` | {r['kind']} | "
                  f"L{r['peak_layer']:02d} | {r['peak_drop']:.3f} | {r['tier']} |")
    md.append("")

    # Buckets to skip
    md += ["---", "", "## Buckets producing zero clean cells (skip-candidates)", ""]
    bucket_pass: dict[str, set] = {}
    for r in rows:
        if r["tier"] in ("in_band_clean", "out_of_band_clean"):
            bucket_pass.setdefault(r["bucket"], set()).add(r["pii"])
    skip = [b for _, _, _, b in BUCKETS if b not in bucket_pass]
    if skip:
        md.append("These buckets produced no clean+passing PII outcome on 1B. They are "
                  "low-priority candidates for 8B/Qwen3 unless a methodological argument "
                  "specifically motivates re-checking them at scale.")
        md.append("")
        for b in skip:
            md.append(f"- `{b}`")
    else:
        md.append("Every bucket produced at least one clean PII outcome. No skip-candidates by this metric.")
    md.append("")

    return "\n".join(md)


def main() -> int:
    rows = score_all()
    out_md = RESULTS / "analyses" / "1b_matrix_triage.md"
    out_json = RESULTS / "analyses" / "1b_matrix_triage.json"
    out_md.write_text(render_md(rows))
    out_json.write_text(json.dumps(rows, indent=2))
    print(f"Wrote {out_md.relative_to(ROOT)} ({len(rows)} cells scored)")
    print(f"Wrote {out_json.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
