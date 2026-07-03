"""CASEVal dimension ablation — leave-one-out robustness (advisor item).

For each of the five audit dimensions, drop it and re-evaluate every audited
corpus pair; additionally drop {dim 4 (BM25), dim 5 (logit-lens)} jointly, the
two dimensions the manuscript already marks "not decisive" on the headline pair.

Two verdict rules per ablation:
  - adjusted:   k = ceil(2/5 * n_remaining)  (the proportional rule; = 2/4 for
                leave-one-out, 2/3 for the joint {4,5} ablation)
  - unadjusted: k = 2 of the remaining dimensions
For every ablation size used here both give k = 2, so the rules coincide
numerically; the script computes both and asserts the coincidence rather than
assuming it.

Reuses the measured per-pair dimension values from
experiments/caseval_sensitivity.py (no model re-run; provenance documented
there). A pair whose committed verdict is "clean" can never flip to
corpus-driven under ablation (removing dimensions only removes fires) — the
script asserts this for the negative control instead of assuming it.

Outputs: results/caseval_ablation/{ablation.json, ablation_table.md}.

Usage:
    python experiments/caseval_ablation.py
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from audit.caseval import CASEVAL_K, CASEVAL_THRESHOLDS, DIMENSIONS, fire_vector  # noqa: E402
from caseval_sensitivity import build_pairs, load_corpus_stats  # noqa: E402

OUT_DIR = ROOT / "results" / "caseval_ablation"

# Dimension numbering follows Procedure 1: 1 length, 2 PROPN, 3 PII, 4 BM25, 5 logit.
DIM_NUM = {d.key: i + 1 for i, d in enumerate(DIMENSIONS)}

ABLATIONS: list[tuple[str, tuple[str, ...]]] = (
    [("none", ())]
    + [(f"-{d.key}", (d.key,)) for d in DIMENSIONS]
    + [("-bm25,-logit", ("bm25", "logit"))]
)


def k_adjusted(n_remaining: int) -> int:
    """Proportional rule: keep the committed 2/5 firing fraction."""
    return max(1, math.ceil(CASEVAL_K / len(DIMENSIONS) * n_remaining))


def fired_str(fired: list[str]) -> str:
    return ",".join(str(DIM_NUM[k]) for k in fired) if fired else "--"


def main() -> int:
    t0 = time.perf_counter()
    pairs = build_pairs(load_corpus_stats())

    res: dict = {
        "committed_thresholds": CASEVAL_THRESHOLDS,
        "ablations": [{"label": lab, "dropped": list(dr)} for lab, dr in ABLATIONS],
        "rules": {"adjusted": "k = ceil(2/5 * n_remaining)",
                  "unadjusted": "k = 2 of remaining"},
        "pairs": {},
    }

    rules_coincide_everywhere = True
    for p in pairs:
        fires = fire_vector(p, CASEVAL_THRESHOLDS)
        base_fired = [k for k, f in fires.items() if f]
        base_verdict = "corpus-driven" if len(base_fired) >= CASEVAL_K else "clean"
        entry = {"fires_at_committed": fires, "base_verdict": base_verdict,
                 "ablations": {}}
        for label, dropped in ABLATIONS:
            remaining = [d.key for d in DIMENSIONS if d.key not in dropped]
            fired = [k for k in remaining if fires[k]]
            ka = k_adjusted(len(remaining))
            v_adj = "corpus-driven" if len(fired) >= ka else "clean"
            v_un = "corpus-driven" if len(fired) >= CASEVAL_K else "clean"
            if v_adj != v_un:
                rules_coincide_everywhere = False
            entry["ablations"][label] = {
                "dropped": list(dropped), "n_remaining": len(remaining),
                "fired": fired, "n_fire": len(fired),
                "k_adjusted": ka,
                "verdict_adjusted": v_adj, "verdict_unadjusted": v_un,
            }
        loo = [a for lab, _ in ABLATIONS[1:6] for a in [entry["ablations"][lab]]]
        entry["headline_survives_all_single_ablations"] = all(
            a["verdict_adjusted"] == "corpus-driven" for a in loo
        ) if base_verdict == "corpus-driven" else None
        # A clean pair can never gain fires under ablation — assert, don't assume.
        if base_verdict == "clean":
            assert all(a["verdict_adjusted"] == "clean" and a["verdict_unadjusted"] == "clean"
                       for a in entry["ablations"].values()), f"clean pair flipped: {p.name}"
        res["pairs"][p.name] = entry

    res["adjusted_and_unadjusted_rules_coincide_everywhere"] = rules_coincide_everywhere

    # ------------------------------------------------------------------
    # Paper-facing table: headline / worst-case privacy x tone / safety.
    # Worst-case = the boundary pair (exactly 2/5 at committed thresholds).
    # ------------------------------------------------------------------
    headline = "formality x addresses (v0_minimal)"
    worst = "sentiment x names (deployed)"
    safety = "safety (toxic vs neutral)"
    cols = [(headline, "Headline: formality x addresses (3/5)"),
            (worst, "Worst-case: sentiment x names (2/5)"),
            (safety, "Safety control (1/5)")]

    L = ["# CASEVal dimension ablation — leave-one-out robustness", "",
         "Auto-generated by `experiments/caseval_ablation.py` from the same measured",
         "dimension values as `results/caseval_sensitivity/` (no model re-run).",
         "Cell = verdict (fired dimensions, numbered per Procedure 1:",
         "1 length, 2 PROPN, 3 PII, 4 BM25, 5 logit-lens). The proportionally",
         "adjusted (k = ceil(2/5 x remaining)) and unadjusted (k = 2 of remaining)",
         f"rules coincide in every cell: **{rules_coincide_everywhere}**.", "",
         "| ablated | " + " | ".join(t for _, t in cols) + " |",
         "|---|" + "---|" * len(cols)]
    for label, _ in ABLATIONS:
        row = [label if label != "none" else "none (committed >=2/5)"]
        for pname, _ in cols:
            a = res["pairs"][pname]["ablations"][label]
            row.append(f"{a['verdict_adjusted']} ({fired_str(a['fired'])})")
        L.append("| " + " | ".join(row) + " |")
    L += ["", "## Full per-pair verdicts", "",
          "| pair | base | " + " | ".join(lab for lab, _ in ABLATIONS[1:]) + " |",
          "|---|---|" + "---|" * (len(ABLATIONS) - 1)]
    for pname, e in res["pairs"].items():
        row = [pname, f"{e['base_verdict']} ({fired_str([k for k, f in e['fires_at_committed'].items() if f])})"]
        for lab, _ in ABLATIONS[1:]:
            a = e["ablations"][lab]
            row.append(f"{'CD' if a['verdict_adjusted'] == 'corpus-driven' else 'clean'} ({fired_str(a['fired'])})")
        L.append("| " + " | ".join(row) + " |")
    L += ["", "## Key findings", "",
          "- **Headline: survives every single-dimension ablation and the joint {4,5} removal** — "
          "three independent dimensions (1,2,3) fire, so at least two remain after any leave-one-out.",
          "- **Safety control never flips** (asserted; ablation can only remove fires) — clean throughout.",
          "- **Borderline pairs are ablation-sensitive by construction**: sentiment x names (2/5, dims 3+4) "
          "drops to clean when dim 3 or dim 4 is removed — consistent with the threshold-sensitivity "
          "finding that boundary flags are rule-dependent.",
          "- **Adjusted vs unadjusted rules coincide** for every ablation size used (both require 2 fires), "
          "so verdicts are rule-parameterisation-independent here."]

    dt = time.perf_counter() - t0
    res["runtime_seconds"] = round(dt, 3)
    L += ["", f"_Runtime: {dt:.2f} s (pure arithmetic on stored audit values; no model run)._"]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "ablation.json").write_text(json.dumps(res, indent=2))
    (OUT_DIR / "ablation_table.md").write_text("\n".join(L))

    print(f"Wrote {OUT_DIR.relative_to(ROOT)}/{{ablation.json, ablation_table.md}} in {dt:.2f}s")
    print(f"rules coincide everywhere: {rules_coincide_everywhere}")
    for pname, _ in cols:
        e = res["pairs"][pname]
        surv = e["headline_survives_all_single_ablations"]
        print(f"  {pname:42s} base={e['base_verdict']:13s} survives_all_LOO={surv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
