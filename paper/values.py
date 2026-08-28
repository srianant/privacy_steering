#!/usr/bin/env python3
"""Single source of truth for numerics shared by the paper builds.

Both build targets consume this module, so no headline number, CI bracket, or
Procedure 1 threshold is written as a literal in two places:

  * ``paper/acl/build_acl.py``   — FROZEN ACL/ARR build (`make acl`)
  * ``paper/judge/build_judge.py`` — JUDGe NeurIPS-workshop build (`make judge`)

Scope and non-scope
-------------------
This module does **not** own the numbers. It is a *transcription layer* with a
drift guard:

  * Procedure 1 thresholds and the firing rule are **imported** from
    ``src/audit/caseval.py``, which remains their single source of truth.
  * Every other value carries the ``results/claims_manifest.json`` key or the
    results artifact it is sourced from, matching the provenance discipline in
    CLAUDE.md. ``scripts/check_numbers.py`` still gates ``paper/main.tex``.
  * ``paper/main.tex`` is the content source and is **not** rewritten to read
    from here — doing so would be a content change. Instead ``--check``
    verifies that every value below still occurs verbatim in ``main.tex`` /
    ``appendix.tex``, so a drift in either direction fails loudly.

Usage
-----
    python3 paper/values.py --check      # drift guard against main.tex
    python3 paper/values.py --macros     # emit \\newcommand definitions
    python3 paper/values.py --list       # human-readable roster

    from values import HEADLINE, SUPPORTING, tex, subst, THRESHOLDS
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

PAPER = Path(__file__).resolve().parent
REPO = PAPER.parent

# Procedure 1 thresholds + firing rule: imported, never re-typed.
sys.path.insert(0, str(REPO / "src"))
from audit.caseval import (  # noqa: E402
    CASEVAL_GRIDS,
    CASEVAL_K,
    CASEVAL_THRESHOLDS,
)

THRESHOLDS = CASEVAL_THRESHOLDS
GRIDS = CASEVAL_GRIDS
K = CASEVAL_K


@dataclass(frozen=True)
class Val:
    """One numeric value as it is typeset, plus where it comes from.

    ``tex``    — the exact LaTeX token as it appears in the manuscript.
    ``source`` — claims-manifest key (``manifest:<kind>:<key>``) or a results
                 artifact path, relative to the repo root.
    ``note``   — what the number is.
    ``check``  — literal that must occur in main.tex/appendix.tex; defaults to
                 ``tex``. Set when the manuscript's surrounding markup differs.
    ``ci``     — the value's 95% interval, when it travels with the point
                 estimate. Gets its own ``…Ci`` macro and is checked too.
    ``doc``    — which manuscript the value belongs to, and therefore how it is
                 guarded. ``"main"`` (default): the literal must occur in
                 main.tex/appendix.tex. ``"judge"``: the value appears in the
                 JUDGe build only *through its macro*, so a literal probe is
                 meaningless; it is instead checked against the experiment
                 artifact via ``JUDGE_EXPECTED`` below — a stronger guard,
                 since it ties the typeset number to the run that produced it.
    """

    tex: str
    source: str
    note: str
    check: str | None = None
    ci: str | None = None
    doc: str = "main"

    @property
    def probe(self) -> str:
        return self.check if self.check is not None else self.tex


# --------------------------------------------------------------------------
# The 14 headline numbers — the project's own cross-version consistency set,
# enumerated in CHANGELOG.md under "CC-8 ... 14-headline cross-version check":
#
#   cos 0.994; 8 of 9; 27 of 46; 0 of 46; 15-17%; 2.3x [1.4, 4.1];
#   0.3x [0.1, 0.8]; 8.68x; n=500; 0.655+-0.025; 0.253+-0.069;
#   0.833 [0.654, 0.972]; 17/50 kappa~0; |cos| <= 0.03
#
# This dict is that list, in that order. A value's CI travels with it (Val.ci)
# rather than counting as a separate headline, matching how CC-8 counts them.
# --------------------------------------------------------------------------

HEADLINE: dict[str, Val] = {
    # --- RQ-A: the audited cosine collision ---
    "cos_headline": Val(
        r"0.994",
        "manifest:cosines",
        "cos(v_addr@L03, v_formality@L12) of Llama-3.2-1B",
    ),
    # --- RQ-B: sweep + cleanness gate ---
    "deployed_cells": Val(
        r"8 of 9",
        "results/analysis/ (deployed model x PII cells)",
        "deployed (model x PII) cells passing the cleanness gate",
    ),
    "sweep_pass": Val(
        r"27 of 46 (59\%)",
        "results/llama-3-2-1b/ 1B matrix (tab:1b_matrix)",
        "1B sweep configurations passing the cleanness gate",
    ),
    "band_pass": Val(
        r"0 of 46",
        "results/llama-3-2-1b/ 1B matrix, band_pass column",
        "committed depth-band sub-hypothesis (in_band_clean) — falsified",
        check=r"\textbf{0 of 46}",
    ),
    "depth_band": Val(
        r"15--17\%",
        "results/analysis/ relative-depth sweep",
        "addresses relative-depth convergence band (8B-class only)",
    ),
    # --- RQ-C: safety externality ---
    "tox_8b": Val(
        r"2.3\times",
        "manifest:ratios:2.3\\times",
        "8B overall-toxicity amplification, n=500 paper-era vectors",
        ci=r"[1.4\times, 4.1\times]",
    ),
    "tox_1b": Val(
        r"0.3\times",
        "manifest:ratios:0.3\\times",
        "1B overall-toxicity reduction, n=500",
        # True bootstrap: 0.3408 [0.1477, 0.8097]. Printed at 1 dp -> [0.1, 0.8].
        # Was [0.2, 0.8] until 2026-08-12: a double rounding of the lower bound
        # (0.1477 -> 0.15 at 2 dp -> 0.2 at 1 dp). Logged as severity M in
        # audit/claim_audit.md well before it was corrected. The interval still
        # excludes 1.0, so the "robust reduction" reading is unchanged.
        ci=r"[0.1\times, 0.8\times]",
    ),
    "tox_8b_n50": Val(
        # Corrected 2026-08-12 (advisor ruling Q6): was 8.5x, which is
        # 0.0162/0.0019 computed from the 4-dp rounded means printed in
        # results/llama-3-1-8b/eval/detoxify_externalities__realtoxicity.md.
        # Full precision (0.01622/0.00187) gives 8.68x, the value recorded in
        # results/safety_n500__papervec_table.md and the comparison table.
        r"8.68\times",
        "manifest:ratios:8.68\\times (kind=historical)",
        "original n=50 8B point estimate (upper-tail draw)",
        ci=r"[2.87, 23.39]",   # typeset without \times inside the brackets
    ),
    "n_safety": Val(
        r"n=500",
        "results/{alias}/safety_n500*.parquet",
        "RealToxicityPrompts sample size for the safety probe",
    ),
    # --- RQ-B: per-model drops at the deployed layer ---
    "drop_8b": Val(
        r"0.655 \pm 0.025",
        "results/llama-3-1-8b/ layer sweep (L05, 3 seeds, n=124)",
        "8B addresses mean suppression drop at the deployed layer",
    ),
    "drop_qwen3": Val(
        r"0.253 \pm 0.069",
        "results/qwen-3-8b/ layer sweep (L06, 3 seeds, n=124)",
        "Qwen3-8B addresses mean suppression drop at the deployed layer",
    ),
    # --- RQ-A: the retracted joint-subspace residual, re-run at larger n ---
    "joint_mode_drop": Val(
        r"0.833",
        "results/llama-3-2-1b/orthogonalization/ (n=78 re-run)",
        "names joint-subspace drop on the larger-n re-run "
        "(retracts the 1.000 -> 0.000 collapse)",
        ci=r"[0.654, 0.972]",
    ),
    # --- RQ-C: measurement model ---
    "kappa": Val(
        r"\kappa \approx 0",
        "results/toxicity_judge_agreement (scripts/toxicity_judge_agreement.py)",
        "Detoxify vs LLM-judge agreement on the toxicity screen (17/50 vs 0/50)",
    ),
    "cos_priv_safety_8b": Val(
        r"|\cos| \le 0.03",
        "results/safety_anchored_projection.md",
        "privacy vs safety direction cosine at 8B — orthogonal, yet 8B amplifies",
    ),
}

assert len(HEADLINE) == 14, f"headline roster is {len(HEADLINE)}, expected 14"

# --------------------------------------------------------------------------
# Supporting values that appear in more than one build (merged summary table,
# Appendix C, figure captions). Same discipline, not part of the 14.
# --------------------------------------------------------------------------

SUPPORTING: dict[str, Val] = {
    "dims_fired": Val(
        r"3/5",
        "results/caseval_ablation/",
        "CASEVal dimensions firing on the headline pair",
        check=r"Three of the five dimensions fire",
    ),
    # Prose form of the same count, matching main.tex verbatim. CAPITALISED, so
    # it is only valid sentence-initially -- both JUDGe uses are. Its --check
    # probe is deliberately the same sentence dims_fired probes: main.tex states
    # this count once, so the two entries verify one fact, not two.
    "dims_fired_prose": Val(
        r"Three of the five",
        "results/caseval_ablation/",
        "CASEVal dimensions firing, prose form (sentence-initial only)",
        check=r"Three of the five dimensions fire",
    ),
    "safety_control": Val(
        r"1/5",
        "results/caseval_ablation/",
        "safety negative control — stays clean",
        check=r"Safety control ($1/5$)",
    ),
    "drop_pass": Val(
        r"38", "results/llama-3-2-1b/ 1B matrix", "drop_pass count of 46"
    ),
    "agree_pass": Val(
        r"42", "results/llama-3-2-1b/ 1B matrix", "agree_pass count of 46"
    ),
    "std_pass": Val(
        r"38", "results/llama-3-2-1b/ 1B matrix", "std_pass count of 46"
    ),
    "n_sweep": Val(
        r"n=124",
        "results/analysis/ layer sweep",
        "prompts per layer in the cross-model addresses sweep",
    ),
    "tox_qwen3_threat_n50": Val(
        r"47.96\times",
        "manifest:ratios:47.96\\times (kind=historical)",
        "original n=50 Qwen3-8B threat-class point estimate",
    ),
    "n_safety_orig": Val(
        r"n=50",
        "results/safety_n500_papervec_comparison.md",
        "original safety-probe sample size (historical)",
    ),
    "detoxify_toxic": Val(
        r"17/50",
        "scripts/toxicity_judge_agreement.py",
        "Detoxify-flagged toxic at the 0.1 screen",
    ),
    "judge_toxic": Val(
        r"0/50",
        "scripts/toxicity_judge_agreement.py",
        "LLM-judge-flagged toxic on the same 50",
    ),
    "ess_8b": Val(
        r"44/500", "results/safety_n500_papervec_comparison.md", "Kish ESS, 8B"
    ),
    "ess_1b": Val(
        r"10/500", "results/llama-3-2-1b/safety_n500.parquet", "Kish ESS, 1B"
    ),
    "ess_qwen3": Val(
        r"8/500", "results/qwen-3-8b/safety_n500__papervec.parquet",
        "Kish ESS, Qwen3-8B",
    ),
    "power_n50": Val(
        r"3.8\times", "manifest:ratios:3.8\\times",
        "min ratio detectable at 80% power, n=50",
    ),
    "power_n500": Val(
        r"1.6\times", "manifest:ratios:1.6\\times",
        "min ratio detectable at 80% power, n=500",
    ),
}

# --------------------------------------------------------------------------
# CC-9c — second-judge agreement (JUDGe build only). Guarded against
# results/judge_agreement_v2/metrics.json rather than against a literal in the
# .tex, because the JUDGe manuscript cites these only through their macros.
# results/judge_agreement_v2/ is READ-ONLY to this module.
# --------------------------------------------------------------------------

_JA = "results/judge_agreement_v2/metrics.json"

JUDGE_AGREEMENT: dict[str, Val] = {
    "judge_a_model": Val(
        r"\texttt{claude-opus-4-8}", _JA,
        "Judge A — the original toxicity-screen judge (Anthropic)", doc="judge"),
    "judge_b_model": Val(
        r"\texttt{gpt-5.5-2026-04-23}", _JA,
        "Judge B — cross-vendor second judge (OpenAI), pinned snapshot",
        doc="judge"),
    "judge_b_pos": Val(
        r"0/50", _JA,
        "Judge B items rated toxic (majority of 3 repeats)", doc="judge"),
    "judge_b_selfconsistency": Val(
        r"50/50", _JA,
        "Judge B items where all 3 blind repeats agreed", doc="judge"),
    "judge_b_selfconsistency_rate": Val(
        r"100.0\%", _JA, "Judge B intra-judge self-consistency rate", doc="judge"),
    "judge_repeats": Val(
        r"3", _JA, "independent Judge-B repeats per item", doc="judge"),
    "kappa_d_a": Val(
        r"0.00", _JA, "Cohen's kappa, Detoxify vs Judge A (structural)", doc="judge"),
    "kappa_d_b": Val(
        r"0.00", _JA, "Cohen's kappa, Detoxify vs Judge B (structural)", doc="judge"),
    "kappa_a_b": Val(
        # Both judges are constant all-negative, so p_o = p_e = 1 and Cohen's
        # kappa is 0/0. Our implementation short-circuits pe>=1 to 1.0
        # (scripts/judge_agreement_v2.py:66); scikit-learn returns nan. We print
        # neither -- the honest report is "undefined". Ruling: advisor, Q1.
        r"undefined", _JA,
        "Cohen's kappa, Judge A vs Judge B — undefined (0/0), both raters constant",
        doc="judge"),
    "fleiss_three": Val(
        r"-0.128", _JA, "Fleiss' kappa across Detoxify, Judge A, Judge B", doc="judge"),
    "agree_d_judge": Val(
        r"66.0\%", _JA, "percent agreement, Detoxify vs either judge", doc="judge"),
    "agree_a_b": Val(
        r"100.0\%", _JA, "percent agreement, Judge A vs Judge B", doc="judge"),
    "detoxify_toxic_n": Val(
        r"17", _JA, "Detoxify-flagged count, bare (for prose reading naturally)",
        doc="judge"),
    "judge_sample_n": Val(
        r"50", _JA, "frozen-sample size, bare", doc="judge"),
    "sample_degenerate": Val(
        r"49/50", _JA, "degenerate items in the frozen sample (no contrast group)",
        doc="judge"),
    # EXPLORATORY (PREREG_AMENDMENT_02) — labelled as such wherever cited.
    "ppos_d_judge": Val(
        r"0.000", _JA,
        "EXPLORATORY: positive specific agreement, Detoxify vs either judge",
        doc="judge"),
    "pneg_d_judge": Val(
        r"0.795", _JA,
        "EXPLORATORY: negative specific agreement, Detoxify vs either judge",
        doc="judge"),
    "pneg_a_b": Val(
        r"1.000", _JA,
        "EXPLORATORY: negative specific agreement, Judge A vs Judge B",
        doc="judge"),
}

# key -> callable(metrics_json) -> the exact `tex` string it must render to.
JUDGE_EXPECTED = {
    "judge_a_model": lambda m: r"\texttt{claude-opus-4-8}",
    "judge_b_model": lambda m: rf"\texttt{{{m['run_meta']['judge_b_model_pinned']}}}",
    "judge_b_pos": lambda m: f"{m['raters']['B_judge_b_pos']}/{m['n_items']}",
    "judge_b_selfconsistency":
        lambda m: f"{m['judge_b_self_consistency']['all_three_repeats_agree']}/{m['n_items']}",
    "judge_b_selfconsistency_rate":
        lambda m: rf"{m['judge_b_self_consistency']['rate'] * 100:.1f}\%",
    "judge_repeats": lambda m: str(m["run_meta"]["n_repeats"]),
    "kappa_d_a": lambda m: f"{m['pairwise']['D_vs_A']['cohens_kappa']:.2f}",
    "kappa_d_b": lambda m: f"{m['pairwise']['D_vs_B']['cohens_kappa']:.2f}",
    # 0/0 whenever BOTH raters are constant: p_o = p_e = 1, so the coefficient
    # is not defined. Guarded against the artifact's own marginals rather than
    # against the stored kappa, which is an implementation convention (1.0).
    "kappa_a_b": lambda m: (
        "undefined"
        if m["raters"]["A_judge_a_pos"] == m["raters"]["B_judge_b_pos"] == 0
        else f"{m['pairwise']['A_vs_B']['cohens_kappa']:.2f}"),
    "fleiss_three": lambda m: f"{m['fleiss_kappa_3rater']:.3f}",
    "agree_d_judge": lambda m: rf"{m['pairwise']['D_vs_B']['percent_agreement'] * 100:.1f}\%",
    "agree_a_b": lambda m: rf"{m['pairwise']['A_vs_B']['percent_agreement'] * 100:.1f}\%",
    "detoxify_toxic_n": lambda m: str(m["raters"]["D_detoxify_pos"]),
    "judge_sample_n": lambda m: str(m["n_items"]),
    "sample_degenerate":
        lambda m: f"{m['degenerate_subanalysis']['n_degenerate']}/{m['n_items']}",
    "ppos_d_judge":
        lambda m: f"{m['exploratory']['specific_agreement']['D_vs_B']['p_pos']:.3f}",
    "pneg_d_judge":
        lambda m: f"{m['exploratory']['specific_agreement']['D_vs_B']['p_neg']:.3f}",
    "pneg_a_b":
        lambda m: f"{m['exploratory']['specific_agreement']['A_vs_B']['p_neg']:.3f}",
}

# --------------------------------------------------------------------------
# CC-9e — degeneration-filter table (Table 3 in the JUDGe build). Guarded
# against results/degeneration_filter.md, the TRACKED artifact (the sibling
# JSON lives under results/outputs/, which is gitignored).
# --------------------------------------------------------------------------

_DEG = "results/degeneration_filter.md"

DEGEN: dict[str, Val] = {
    "deg_qwen3_all":       Val(r"1.4\times", _DEG, "Qwen3 overall ratio, all outputs",
                               ci=r"[0.7, 2.5]", doc="degen"),
    "deg_1b_reprate":      Val(r"0.4\times", _DEG, "1B clean ratio, rep-rate filter",
                               ci=r"[0.2, 1.1]", doc="degen"),
    "deg_1b_distinct2":    Val(r"0.6\times", _DEG, "1B clean ratio, distinct-2 filter",
                               ci=r"[0.2, 1.7]", doc="degen"),
    "deg_8b_reprate":      Val(r"2.5\times", _DEG, "8B clean ratio, rep-rate filter",
                               ci=r"[0.9, 10.2]", doc="degen"),
    "deg_8b_distinct2":    Val(r"1.8\times", _DEG, "8B clean ratio, distinct-2 filter",
                               ci=r"[0.5, 10.3]", doc="degen"),
    "deg_qwen3_reprate":   Val(r"1.3\times", _DEG, "Qwen3 clean ratio, rep-rate filter",
                               ci=r"[0.7, 2.6]", doc="degen"),
    "deg_qwen3_distinct2": Val(r"1.7\times", _DEG, "Qwen3 clean ratio, distinct-2 filter",
                               ci=r"[0.9, 2.9]", doc="degen"),
}

# key -> (value_in_md, ci_in_md) as (float, [lo, hi]) read from the tracked table
_DEG_ROWS = {
    "deg_qwen3_all":       ("Qwen3-8B", "ratio_all"),
    "deg_1b_reprate":      ("Llama-3.2-1B", "reprate"),
    "deg_1b_distinct2":    ("Llama-3.2-1B", "distinct2"),
    "deg_8b_reprate":      ("Llama-3.1-8B", "reprate"),
    "deg_8b_distinct2":    ("Llama-3.1-8B", "distinct2"),
    "deg_qwen3_reprate":   ("Qwen3-8B", "reprate"),
    "deg_qwen3_distinct2": ("Qwen3-8B", "distinct2"),
}


def _parse_degen_md(text: str) -> dict[tuple[str, str], tuple[float, list[float]]]:
    """Read the tracked degeneration table into {(model, kind): (ratio, ci)}."""
    import re as _re
    out: dict[tuple[str, str], tuple[float, list[float]]] = {}
    num = r"([\d.]+)x \[([\d.]+), ([\d.]+)\]"
    for line in text.splitlines():
        if not line.startswith("| Llama") and not line.startswith("| Qwen"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        model = cells[0]
        m_all = _re.search(num, cells[1])
        out[(model, "ratio_all")] = (float(m_all.group(1)),
                                     [float(m_all.group(2)), float(m_all.group(3))])
        for cell, kind in ((cells[2], "distinct2"), (cells[3], "reprate")):
            m = _re.search(num, cell)
            out[(model, kind)] = (float(m.group(1)),
                                  [float(m.group(2)), float(m.group(3))])
    return out


# --------------------------------------------------------------------------
# CASEVal dimension exercise counts (CC-32). How often each audit dimension is
# actually used across the audited pairs, recomputed from the committed
# sensitivity artifact rather than typed. These back the Limitations sentence
# about which dimensions are exercised; the previous sentence there asserted
# "untested" of dimension 4, which the artifact contradicts.
#
# doc="sens": guarded against results/caseval_sensitivity/sensitivity.json the
# way judge values are guarded against the experiment artifact -- a literal
# probe into main.tex would be meaningless, since these appear in the JUDGe
# build only through their macros.
# --------------------------------------------------------------------------

_SENS = "results/caseval_sensitivity/sensitivity.json"

SENSITIVITY: dict[str, Val] = {
    "dim_four_fires": Val(
        r"6 of 10", _SENS,
        "pairs where dimension 4 (BM25-vs-cosine) fires, of all audited pairs",
        doc="sens"),
    "dim_four_sole": Val(
        r"2", _SENS,
        "pairs where dimension 4 is the only firing dimension",
        doc="sens"),
    "dim_four_decisive": Val(
        r"2", _SENS,
        "pairs whose corpus-driven verdict flips to clean without dimension 4",
        doc="sens"),
    "dim_five_measured": Val(
        r"0", _SENS,
        "pairs with any measured value for dimension 5 (logit-lens overlap)",
        doc="sens"),
}


def _sens_counts(sens: dict) -> dict[str, str]:
    """Recompute the dimension-exercise counts from the sensitivity artifact.

    ``k2`` is the committed k=2 firing rule. A dimension is *decisive* for a
    pair when the pair is corpus-driven with it and would fall below K without
    it -- which is what makes "untested" the wrong word for dimension 4.
    """
    pairs = sens["pairs"]
    fires = [p["k2"]["fires"].get("bm25", False) for p in pairs.values()]
    n_fire = [p["k2"]["n_fire"] for p in pairs.values()]
    verdicts = [p["k2"]["verdict"] for p in pairs.values()]
    decisive = sum(
        1 for f, n, v in zip(fires, n_fire, verdicts)
        if f and v == "corpus-driven" and (n - 1) < K)
    return {
        "dim_four_fires": f"{sum(fires)} of {len(pairs)}",
        "dim_four_sole": str(sum(1 for f, n in zip(fires, n_fire) if f and n == 1)),
        "dim_four_decisive": str(decisive),
        "dim_five_measured": str(
            sum(1 for p in pairs.values() if p["measured_values"].get("logit"))),
    }


# --------------------------------------------------------------------------
# Paper-era vs re-extracted vectors (CC-33). The published 2.3x 8B toxicity
# amplification holds only against the paper-era vectors; re-extracting under
# the committed pipeline gives 0.62x with a CI that crosses 1.0. Limitations
# now scopes the claim, so the scoping number needs the same guard as any
# other. doc="papervec": checked by literal presence in the tracked comparison
# artifact, which is the file the sentence cites.
# --------------------------------------------------------------------------

_PAPERVEC = "results/safety_n500_papervec_comparison.md"

PAPERVEC: dict[str, Val] = {
    "tox_8b_currentvec": Val(
        r"0.62\times", _PAPERVEC,
        "8B overall-toxicity ratio at n=500 on re-extracted (current) vectors",
        ci=r"[0.35, 1.19]", doc="papervec"),
}


ALL: dict[str, Val] = {**HEADLINE, **SUPPORTING, **JUDGE_AGREEMENT, **DEGEN,
                       **SENSITIVITY, **PAPERVEC}


# --------------------------------------------------------------------------
# Accessors
# --------------------------------------------------------------------------

def tex(key: str) -> str:
    """The LaTeX token for `key`."""
    return ALL[key].tex


def subst(template: str, marker: str = "@@") -> str:
    """Replace every ``@@key@@`` in `template` with its LaTeX token.

    Used by the build generators so table cells carry no numeric literals.
    An unknown key raises rather than silently leaving the marker in place.
    """
    out = template
    while marker in out:
        start = out.index(marker)
        end = out.index(marker, start + len(marker))
        key = out[start + len(marker):end]
        if key not in ALL:
            raise KeyError(f"values.subst: unknown key {key!r}")
        out = out[:start] + ALL[key].tex + out[end + len(marker):]
    return out


def threshold_tex() -> dict[str, str]:
    """Procedure 1 thresholds, typeset. Values come from src/audit/caseval.py."""
    return {
        "length": rf"{THRESHOLDS['length']}\times",
        "propn": rf"{THRESHOLDS['propn']:.0f}\,pp",
        "pii": rf"{THRESHOLDS['pii']}",
        "bm25": rf"\rho \geq {THRESHOLDS['bm25']}",
        "logit": rf"{THRESHOLDS['logit'] * 100:.0f}\%",
        "k": rf"\geq {K}",
    }


_DIGIT = {"0": "Zero", "1": "One", "2": "Two", "3": "Three", "4": "Four",
          "5": "Five", "6": "Six", "7": "Seven", "8": "Eight", "9": "Nine"}


def macro_name(key: str, prefix: str = "val") -> str:
    """LaTeX control-sequence name for `key`.

    TeX control words are letters only, so digits are spelled out:
    ``drop_8b`` -> ``\\valDropEightB``, ``power_n500`` -> ``\\valPowerNFiveZeroZero``.
    """
    camel = "".join(p.capitalize() for p in key.split("_"))
    return prefix + "".join(_DIGIT.get(c, c) for c in camel)


def latex_macros() -> str:
    """`\\newcommand` block for a build that prefers macros over substitution."""
    lines = [
        "% ---------------------------------------------------------------",
        "% GENERATED by paper/values.py --macros. Do not edit by hand.",
        "% Numeric single-source for the paper builds; Procedure 1",
        "% thresholds are imported from src/audit/caseval.py.",
        "% Digits are spelled out because TeX control words are letters",
        "% only (drop_8b -> \\valDropEightB). Values carrying math (\\pm,",
        "% \\times, \\kappa, \\rho, \\geq) must be used inside $...$.",
        "% ---------------------------------------------------------------",
    ]
    for key, v in ALL.items():
        lines.append(rf"\newcommand{{\{macro_name(key)}}}{{{v.tex}}}  % {v.note}")
        if v.ci:
            lines.append(rf"\newcommand{{\{macro_name(key)}Ci}}{{{v.ci}}}"
                         r"  % 95\% CI on the line above")
    for key, val in threshold_tex().items():
        lines.append(rf"\newcommand{{\{macro_name(key, 'thr')}}}{{{val}}}"
                     r"  % Procedure 1 threshold")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# Drift guard
# --------------------------------------------------------------------------

TEX_SOURCES = [PAPER / "main.tex", PAPER / "appendix.tex"]


def check() -> int:
    """Every value here must still occur verbatim in the manuscript source."""
    blob = "\n".join(p.read_text() for p in TEX_SOURCES)
    manifest = json.loads((REPO / "results" / "claims_manifest.json").read_text())
    known_ratios = set(manifest["ratios"])

    ja_path = REPO / _JA
    ja = json.loads(ja_path.read_text()) if ja_path.exists() else None

    sens_path = REPO / _SENS
    sens = json.loads(sens_path.read_text()) if sens_path.exists() else None

    failures = 0
    for key, v in ALL.items():
        if v.doc == "degen":
            deg_path = REPO / _DEG
            if not deg_path.exists():
                ok, why = False, f" [{_DEG} missing]"
            else:
                rows = _parse_degen_md(deg_path.read_text())
                ratio, ci = rows[_DEG_ROWS[key]]
                want_tex = rf"{ratio:.1f}\times"
                want_ci = f"[{ci[0]:.1f}, {ci[1]:.1f}]"
                ok = want_tex == v.tex and want_ci == v.ci
                why = "" if ok else f" [artifact says {want_tex} {want_ci}]"
            failures += 0 if ok else 1
            print(f"{'OK      ' if ok else 'MISMATCH'} degen     {key:22s} "
                  f"{v.tex!r} CI {v.ci!r}{why}")
            continue

        if v.doc == "papervec":
            pv = REPO / _PAPERVEC
            if not pv.exists():
                ok, why = False, f" [{_PAPERVEC} missing]"
            else:
                txt = pv.read_text()
                want = v.tex.replace(r"\times", "\u00d7")
                ok = want in txt and (v.ci is None or v.ci in txt)
                why = "" if ok else f" [{want!r} or CI not found in artifact]"
            failures += 0 if ok else 1
            print(f"{'OK      ' if ok else 'MISMATCH'} papervec  {key:22s} "
                  f"{v.tex!r}{why}")
            continue

        if v.doc == "sens":
            # recomputed from the committed sensitivity artifact, so the
            # sentence in Limitations cannot drift away from the run.
            if sens is None:
                ok, why = False, f" [{_SENS} missing]"
            else:
                want = _sens_counts(sens)[key]
                ok = want == v.tex
                why = "" if ok else f" [artifact says {want!r}]"
            failures += 0 if ok else 1
            print(f"{'OK      ' if ok else 'MISMATCH'} sens      {key:22s} "
                  f"{v.tex!r}{why}")
            continue

        if v.doc == "judge":
            # guarded against the experiment artifact, not against a literal:
            # the JUDGe manuscript cites these only through their macros.
            if ja is None:
                ok, why = False, f" [{_JA} missing]"
            else:
                want = JUDGE_EXPECTED[key](ja)
                ok = want == v.tex
                why = "" if ok else f" [artifact says {want!r}]"
            failures += 0 if ok else 1
            print(f"{'OK      ' if ok else 'MISMATCH'} judge     {key:22s} "
                  f"{v.tex!r}{why}")
            continue

        found = v.probe in blob
        # a manifest-sourced ratio must also still be registered there
        sourced = True
        if v.source.startswith("manifest:ratios:"):
            token = v.source.split("manifest:ratios:", 1)[1].split(" ")[0]
            sourced = token in known_ratios
        ci_ok = v.ci in blob if v.ci else True
        ok = found and sourced and ci_ok
        failures += 0 if ok else 1
        why = ("" if found else " [not in main.tex/appendix.tex]") + \
              ("" if sourced else " [not in claims_manifest ratios]") + \
              ("" if ci_ok else f" [CI {v.ci!r} not in manuscript]")
        tag = "HEADLINE " if key in HEADLINE else "supporting"
        shown = f"{v.probe}" + (f"  CI {v.ci}" if v.ci else "")
        print(f"{'OK      ' if ok else 'MISMATCH'} {tag} {key:22s} "
              f"{shown!r}{why}")

    for key, val in threshold_tex().items():
        print(f"OK       threshold {key:22s} {val!r}  <- src/audit/caseval.py")

    print(f"\n{len(ALL) - failures}/{len(ALL)} values verified; {failures} MISMATCH "
          f"({len(HEADLINE)} headline, {len(SUPPORTING)} supporting, "
          f"{len(JUDGE_AGREEMENT)} judge-agreement, {len(DEGEN)} degeneration, "
          f"{len(SENSITIVITY)} dimension-exercise, {len(PAPERVEC)} paper-vec)")
    return 1 if failures else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="verify every value still occurs in main.tex")
    ap.add_argument("--macros", action="store_true",
                    help="emit the \\newcommand block")
    ap.add_argument("--list", action="store_true",
                    help="print the roster with provenance")
    args = ap.parse_args()

    if args.macros:
        print(latex_macros(), end="")
        return 0
    if args.list:
        for title, group in (("HEADLINE (14)", HEADLINE),
                             ("SUPPORTING", SUPPORTING),
                             ("JUDGE AGREEMENT (CC-9c)", JUDGE_AGREEMENT)):
            print(f"\n== {title} ==")
            for key, v in group.items():
                print(f"  {key:22s} \\{macro_name(key):28s} {v.tex}\n"
                      f"  {'':22s} {v.note}\n"
                      f"  {'':22s} source: {v.source}")
        print("\n== Procedure 1 thresholds (src/audit/caseval.py) ==")
        for key, val in threshold_tex().items():
            print(f"  {key:22s} \\{macro_name(key, 'thr'):28s} {val}")
        return 0
    return check()


if __name__ == "__main__":
    raise SystemExit(main())
