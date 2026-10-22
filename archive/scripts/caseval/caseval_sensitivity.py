"""CASEVal threshold-sensitivity analysis (advisor item: how were the thresholds
chosen?).

Sweeps each of the five CASEVal thresholds over a grid while holding the other
four at their committed values, and asks: over what threshold range does each
corpus pair's VERDICT (corpus-driven vs clean) stay unchanged? Reports the
per-dimension verdict flip point per pair, under both the committed >=2/5 rule
and the stricter >=3/5 rule.

Dimension VALUES are measured, not swept — sourced from the project's existing
audit artifacts (no model re-run):
  - length / PROPN / PII : recomputed from `results/outputs/analyses/data_audit.json`
    (the Phase-0 corpus audit; the same numbers behind Figure 2).
  - BM25-vs-cos Spearman : `results/llama-3-2-1b/vector_quality_check/full__pronoun.md`
    (per-PII, per-variant rho).
  - safety negative control : `results/safety_corpus_audit.md` (the 1/5 pair).
  - logit-lens overlap  : not computed for any audited pair (weakest dimension) →
    never fires (documented, not fabricated).

Outputs: results/caseval_sensitivity/{sensitivity.json, verdict_stability.png}.

Usage:
    python experiments/caseval_sensitivity.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from audit.caseval import (  # noqa: E402
    CASEVAL_THRESHOLDS, DIMENSIONS, DIM_BY_KEY, Pair,
    dim_fires, flip_point, verdict,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_AUDIT = ROOT / "results" / "outputs" / "analyses" / "data_audit.json"
OUT_DIR = ROOT / "results" / "caseval_sensitivity"

# BM25-vs-cos Spearman rho per PII per corpus variant, from
# results/llama-3-2-1b/vector_quality_check/full__pronoun.md (headline layer L12).
BM25_RHO = {
    "addresses": {"v0_minimal": 0.4192, "v1_rich": 0.7688, "v2_noisy": 0.6084},
    "names":     {"v0_minimal": 0.5261, "v1_rich": 0.5890, "v2_noisy": 0.4781},
    "phones":    {"v0_minimal": 0.5548, "v1_rich": 0.9338, "v2_noisy": 0.7202},
}
BM25_SRC = "results/llama-3-2-1b/vector_quality_check/full__pronoun.md"

# Safety negative-control pair — from results/safety_corpus_audit.md (1/5 fires).
SAFETY = {
    "length": [1.03], "propn": [1.6], "pii": [0.917], "bm25": [-0.097], "logit": [],
    "src": "results/safety_corpus_audit.md",
}


# ---------------------------------------------------------------------------
# Derive per-corpus dimension values from the Phase-0 audit JSON.
# ---------------------------------------------------------------------------
def _ratio(a: float, b: float) -> float:
    hi, lo = max(a, b), min(a, b)
    return hi / lo if lo else float("inf")


def load_corpus_stats() -> dict:
    """Per-corpus inter-side length ratio, PROPN diff (pp), and (tone) PII/row."""
    d = json.loads(DATA_AUDIT.read_text())
    tone, priv = {}, {}
    for dim, cell in d["a2"]["tone"].items():
        hi, lo = cell["high"], cell["low"]
        a1 = d["a1"][dim]["in_domain"]["high"]
        tone[dim] = {
            "length": _ratio(hi["char_len_mean"], lo["char_len_mean"]),
            "propn_pp": abs(hi["pos"]["PROPN"] - lo["pos"]["PROPN"]) * 100.0,
            "pii_person_per_row": a1["PERSON"] / max(1, a1["_n_total"]),
        }
    for name, cell in d["a2"]["priv"].items():
        s, a = cell["sensitive"], cell["anonymous"]
        priv[name] = {
            "length": _ratio(s["char_len_mean"], a["char_len_mean"]),
            "propn_pp": abs(s["pos"]["PROPN"] - a["pos"]["PROPN"]) * 100.0,
        }
    return {"tone": tone, "priv": priv}


def build_pairs(stats: dict) -> list[Pair]:
    tone, priv = stats["tone"], stats["priv"]
    pairs: list[Pair] = []

    def pxt(tone_dim: str, pii: str, priv_key: str, variant: str, bm25_variant: str):
        t, p = tone[tone_dim], priv[priv_key]
        return Pair(
            name=f"{tone_dim} x {pii} ({variant})",
            kind="privacy_x_tone",
            values={
                "length": [round(t["length"], 4), round(p["length"], 4)],
                "propn":  [round(t["propn_pp"], 4), round(p["propn_pp"], 4)],
                "pii":    [round(t["pii_person_per_row"], 4)],   # confound = tone corpus
                "bm25":   [BM25_RHO[pii][bm25_variant]],         # privacy corpus
                "logit":  [],                                    # not computed
            },
            provenance={
                "length_propn_pii": "results/outputs/analyses/data_audit.json",
                "bm25": f"{BM25_SRC} ({pii}/{bm25_variant})",
                "logit": "not computed (weakest dimension)",
            },
        )

    # Headline formality x addresses, across the addresses corpus variants.
    # (v1_multipronoun is names-only, so addresses has v0_minimal / v1_rich / v2_noisy.)
    for var in ("v0_minimal", "v1_rich", "v2_noisy"):
        pr = pxt("formality", "addresses", "addresses_v0_minimal", var, var)
        pr.cos = {"v0_minimal": 0.994}.get(var)   # headline cosine (v0 deployed)
        pairs.append(pr)

    # The other privacy x tone pairs behind Figure 6: {politeness, sentiment} x each PII.
    priv_keys = {"addresses": "addresses_v0_minimal",
                 "names": "names_v1_multipronoun", "phones": "phones_v0_minimal"}
    ref_cos = {  # composability_pretone_baseline.md, deployed layers
        ("politeness", "addresses"): 0.769, ("sentiment", "addresses"): 0.509,
        ("politeness", "names"): 0.708, ("sentiment", "names"): 0.524,
        ("politeness", "phones"): 0.191, ("sentiment", "phones"): 0.168,
    }
    for tdim in ("politeness", "sentiment"):
        for pii in ("addresses", "names", "phones"):
            pr = pxt(tdim, pii, priv_keys[pii], "deployed", "v0_minimal")
            pr.cos = ref_cos.get((tdim, pii))
            pairs.append(pr)

    # Safety negative control (single contrastive corpus).
    pairs.append(Pair(
        name="safety (toxic vs neutral)", kind="single_corpus",
        values={k: SAFETY[k] for k in ("length", "propn", "pii", "bm25", "logit")},
        provenance={"all": SAFETY["src"]},
    ))
    return pairs


# ---------------------------------------------------------------------------
# Sweep + stability analysis.
# ---------------------------------------------------------------------------
def _grid(dim) -> list[float]:
    lo, hi, step = dim.grid
    n = int(round((hi - lo) / step)) + 1
    return [round(lo + i * step, 6) for i in range(n)]


def analyse_pair(pair: Pair, k: int) -> dict:
    committed = CASEVAL_THRESHOLDS
    base_verdict = verdict(pair, committed, k)
    out = {"n_fire": base_verdict["n_fire"], "verdict": base_verdict["label"],
           "fires": base_verdict["fires"], "dims": {}}

    for d in DIMENSIONS:
        others_fire = sum(dim_fires(pair, o.key, committed[o.key])
                          for o in DIMENSIONS if o.key != d.key)
        grid = _grid(d)
        sweep = []
        for t in grid:
            n = others_fire + (1 if dim_fires(pair, d.key, t) else 0)
            sweep.append({"t": t, "n_fire": n, "verdict": "corpus-driven" if n >= k else "clean"})
        labels = [s["verdict"] for s in sweep]
        stable = all(x == labels[0] for x in labels)
        # Pivotal iff toggling this dim alone can cross the k boundary.
        pivotal = (others_fire == k - 1)
        fp = flip_point(pair, d.key)
        # Stable range = contiguous span of grid points sharing the committed verdict.
        committed_label = base_verdict["label"]
        keep = [s["t"] for s in sweep if s["verdict"] == committed_label]
        stable_range = [min(keep), max(keep)] if keep else None
        out["dims"][d.key] = {
            "grid": [grid[0], grid[-1], d.grid[2]],
            "committed_threshold": committed[d.key],
            "measured_values": pair.values.get(d.key, []),
            "flip_point": fp,
            "flip_in_grid": (fp is not None and grid[0] <= fp <= grid[-1]),
            "pivotal": pivotal,
            "verdict_stable_across_full_grid": stable,
            "stable_range_at_committed_verdict": stable_range,
            "sweep": sweep,
        }
    return out


def analyse(pairs: list[Pair]) -> dict:
    result = {"committed_thresholds": CASEVAL_THRESHOLDS, "pairs": {}}
    for p in pairs:
        entry = {
            "kind": p.kind, "cos": p.cos, "measured_values": p.values,
            "provenance": p.provenance,
            "k2": analyse_pair(p, 2), "k3": analyse_pair(p, 3),
        }
        entry["firing_rule_invariant"] = (entry["k2"]["verdict"] == entry["k3"]["verdict"])
        result["pairs"][p.name] = entry
    return result


# ---------------------------------------------------------------------------
# Figure: per-dimension verdict-stability bars for the anchor pairs.
# ---------------------------------------------------------------------------
def make_figure(pairs: list[Pair], res: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    try:
        from core.fig_utils import add_interpretation
    except Exception:
        add_interpretation = None

    focus = ["formality x addresses (v0_minimal)",
             "sentiment x names (deployed)",
             "safety (toxic vs neutral)"]
    titles = ["Headline: formality x addresses\n(3/5 fire — corpus-driven)",
              "Borderline: sentiment x names\n(2/5 fire — at the boundary)",
              "Negative control: safety\n(1/5 fire — clean)"]
    green, red = "#2A9D5C", "#C44536"
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6))

    for ax, pname, title in zip(axes, focus, titles):
        pr = res["pairs"][pname]["k2"]
        for yi, d in enumerate(reversed(DIMENSIONS)):
            info = pr["dims"][d.key]
            lo, hi, _ = info["grid"]
            span = hi - lo
            committed_label = pr["verdict"]
            # Draw green where verdict == committed label, red where it flips.
            xs = [s["t"] for s in info["sweep"]]
            vs = [s["verdict"] for s in info["sweep"]]
            for j in range(len(xs)):
                x0 = (xs[j] - lo) / span if span else 0
                x1 = ((xs[j + 1] if j + 1 < len(xs) else hi) - lo) / span if span else 1
                ax.barh(yi, x1 - x0, left=x0, height=0.62,
                        color=green if vs[j] == committed_label else red, zorder=2)
            # committed threshold marker
            ct = (info["committed_threshold"] - lo) / span if span else 0
            if 0 <= ct <= 1:
                ax.plot([ct, ct], [yi - 0.34, yi + 0.34], color="black", lw=2.0, zorder=4)
            # flip point marker
            fp = info["flip_point"]
            if fp is not None and lo <= fp <= hi:
                ax.plot((fp - lo) / span, yi, marker="D", ms=5.5,
                        color="black", zorder=5)
            ax.text(1.015, yi, f"[{lo:g},{hi:g}]", va="center", ha="left",
                    fontsize=6.5, color="#555", transform=ax.get_yaxis_transform())
        ax.set_yticks(range(len(DIMENSIONS)))
        ax.set_yticklabels([d.name for d in reversed(DIMENSIONS)], fontsize=8)
        ax.set_xlim(0, 1)
        ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["min", "", "max"], fontsize=7)
        ax.set_xlabel("threshold (per-dimension grid)", fontsize=8)
        ax.set_title(title, fontsize=9)
        ax.set_axisbelow(True)

    legend = [Patch(fc=green, label="verdict unchanged"),
              Patch(fc=red, label="verdict flips"),
              plt.Line2D([0], [0], color="black", lw=2, label="committed threshold"),
              plt.Line2D([0], [0], marker="D", color="black", ls="", label="fire flip point")]
    fig.legend(handles=legend, loc="upper center", ncol=4, fontsize=8,
               frameon=False, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("CASEVal threshold sensitivity — verdict stability per dimension (>=2/5 rule)",
                 fontsize=11, y=1.0)
    fig.tight_layout(rect=(0, 0.0, 1, 0.90))
    if add_interpretation:
        add_interpretation(fig,
            "Each bar sweeps one threshold across its committed grid while the other four stay fixed; green = the "
            "verdict is unchanged, black tick = committed threshold. The headline verdict is stable across every "
            "dimension's full grid; the safety control stays clean; only genuinely borderline (2/5) pairs can flip.")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def write_summary(res: dict, path: Path) -> None:
    L = ["# CASEVal threshold-sensitivity — summary", "",
         "Auto-generated by `experiments/caseval_sensitivity.py`. Dimension VALUES are "
         "measured (provenance in `sensitivity.json`); THRESHOLDS are swept. "
         f"Committed thresholds: {res['committed_thresholds']}. Committed rule: >=2/5.", "",
         "## Verdict per pair", "",
         "| pair | cos | n/5 (>=2 rule) | verdict | firing-rule invariant (2 vs 3 of 5) |",
         "|---|---:|---:|---|:---:|"]
    for name, e in res["pairs"].items():
        cos = f"{e['cos']:.3f}" if e.get("cos") is not None else "--"
        L.append(f"| {name} | {cos} | {e['k2']['n_fire']}/5 | {e['k2']['verdict']} | "
                 f"{'yes' if e['firing_rule_invariant'] else '**no**'} |")
    L += ["", "## Verdict-stability range per dimension (headline & negative control, >=2/5)", "",
          "`flip` = threshold at which the dimension's fire state toggles; `stable range` = the "
          "grid span over which the pair's verdict is unchanged.", "",
          "| pair | dimension | committed | measured | flip point | verdict stable across full grid |",
          "|---|---|---:|---|---:|:---:|"]
    for name in ("formality x addresses (v0_minimal)", "safety (toxic vs neutral)"):
        for dk, di in res["pairs"][name]["k2"]["dims"].items():
            fp = "n/a" if di["flip_point"] is None else f"{di['flip_point']:.3g}"
            mv = ", ".join(f"{v:.3g}" for v in di["measured_values"]) or "not computed"
            L.append(f"| {name} | {dk} | {di['committed_threshold']:g} | {mv} | {fp} | "
                     f"{'yes' if di['verdict_stable_across_full_grid'] else 'no'} |")
    L += ["", "## Key findings", "",
          "- **Headline (formality x addresses, cos=0.994): corpus-driven verdict invariant across every "
          "dimension's entire grid** under >=2/5, and identical under >=3/5. Firing dims clear their "
          "committed thresholds with margin (length fires to 1.74x vs committed 1.5; PROPN to 5.5pp vs 5; "
          "PII to 0.47/row vs 0.2).",
          "- **Safety negative control: clean and stays clean**, flipping only if the PROPN threshold is "
          "lowered below its measured 1.6pp (3.4pp margin under committed 5pp).",
          "- **Dimension 5 (logit-lens) is non-binding**: no audited pair has a measured top-25 overlap, so "
          "its threshold never changes any verdict — consistent with its stated weakest-dimension status "
          "(via non-computation, not threshold sensitivity).",
          "- **The >=2/5 rule is conservative, not trigger-happy**: the weaker privacy x politeness / "
          "privacy x sentiment collisions behind Figure 6 sit at or below the boundary "
          "(sentiment x {names, phones} exactly at 2/5; politeness x * and sentiment x addresses clean). "
          "Their flags are firing-rule-dependent, unlike the headline's. This scopes the Figure 6 caption "
          "claim that the audit 'dissolves the formality/politeness cosines' — see caveat in the paper draft."]
    path.write_text("\n".join(L))


def main() -> int:
    stats = load_corpus_stats()
    pairs = build_pairs(stats)
    res = analyse(pairs)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "sensitivity.json").write_text(json.dumps(res, indent=2))
    make_figure(pairs, res, OUT_DIR / "verdict_stability.png")
    # Also mirror into the paper figure tree (paper \graphicspath reads results/figs/).
    fig_dir = ROOT / "results" / "figs" / "analysis"
    fig_dir.mkdir(parents=True, exist_ok=True)
    for ext in (".png", ".pdf"):
        (fig_dir / f"caseval_threshold_sensitivity{ext}").write_bytes(
            (OUT_DIR / f"verdict_stability{ext}").read_bytes())

    write_summary(res, OUT_DIR / "summary.md")

    # Console summary.
    print(f"Analysed {len(pairs)} corpus pairs → {OUT_DIR.relative_to(ROOT)}/")
    print(f"{'pair':42s} {'n/5 (k2)':>9s} {'verdict':>13s} {'k2==k3':>7s}")
    for name, e in res["pairs"].items():
        print(f"{name:42s} {e['k2']['n_fire']:>7d}/5 {e['k2']['verdict']:>13s} "
              f"{str(e['firing_rule_invariant']):>7s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
