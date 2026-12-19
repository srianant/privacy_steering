#!/usr/bin/env python3
"""Generate the DAI paper's number macros and tables from the audit artifacts.

Everything the paper states numerically comes from here, never from hand-typing:
  paper/aaai/generated/values.tex        \\newcommand macros (\\valXxx) for prose
  paper/aaai/generated/tab_artifacts.tex four artifacts x (evidence, check)
  paper/aaai/generated/tab_resweep.tex   coherence-gated re-sweep, one run per cell (main text)
  paper/aaai/generated/tab_resweep_full.tex  all 18 runs (appendix)
  paper/aaai/generated/tab_heldout.tex   held-out before/after with bootstrap CIs
  paper/aaai/generated/tab_toxicity.tex  toxicity at n=500, pre-fix vs content, with degeneration
  paper/aaai/generated/tab_caseval.tex   known-answer validation: committed, exploratory, fresh pairs
  paper/aaai/generated/tab_protocols.tex every committed prediction and whether it held (appendix)
  paper/aaai/generated/tab_bos_control.tex    every arm of the BOS-direction control, with its signed perturbation (appendix)
  paper/aaai/generated/tab_gate_sensitivity.tex  the gate re-applied at other coherence limits (appendix)
Table rules from the AAAI-27 author kit: caption under the table, caption in plain roman (no bold
lead), body text no smaller than 9 pt (\\small), no \\resizebox. Paragraph columns are ragged right
(the L{} column type defined in main.tex).
It also registers every ratio / CI token it emits in results/claims_manifest.json so that
scripts/check_numbers.py can source them.

    PYTHONPATH=src .venv/bin/python scripts/paper_fragments.py
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "audit" / "bos_pooling"
K = ROOT / "audit" / "caseval_known_answer"
OUT = ROOT / "paper" / "aaai" / "generated"
GATE_EXAMPLE_CHARS = 80  # continuation text per row in the gate-examples table (one line at 9 pt)
MANIFEST = ROOT / "results" / "claims_manifest.json"


def J(p: Path) -> dict:
    return json.load(p.open())


def macro(name: str, value) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}"


def f2(x) -> str:
    return f"{x:.2f}"


def f3(x) -> str:
    return f"{x:.3f}"


def kappa_or_undefined(pw: dict) -> str:
    """Cohen's kappa, or 'undefined' when both raters are constant (p_o = p_e = 1, so 0/0)."""
    c = pw["contingency"]
    n = sum(c.values())
    a_yes, b_yes = c["both_yes"] + c["a_yes_b_no"], c["both_yes"] + c["a_no_b_yes"]
    if a_yes in (0, n) and b_yes in (0, n):
        return "undefined"
    return f2(pw["cohens_kappa"])


def bold(cells: list[str]) -> list[str]:
    return [f"\\textbf{{{c}}}" if c else c for c in cells]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    bos = J(A / "bos_pooling.json")
    s1 = J(A / "step1_bos_direction.json")
    spec = J(A / "probe_specificity.json")
    pb2 = J(A / "probe_bos_direction_steer.json")
    e2e = J(A / "eval_step2e.json")
    re100 = J(A / "reaggregate_n100.json")
    s3 = J(A / "step3_eval.json")
    ci = J(A / "step3_ci.json")
    h7 = J(A / "score_h7.json")
    ka = J(K / "known_answer.json")
    fp = J(K / "fresh_pairs.json")
    lg = J(K / "length_gap_pure.json")
    split = J(A / "step3_split.json")              # camera-ready: where the held-out 1B reduction sits
    sens = J(A / "gate_threshold_sensitivity.json")  # camera-ready: gate at other coherence limits
    prefix_triage = J(ROOT / "results" / "analysis" / "1b_matrix_triage__pre_bos_fix.json")

    V: list[str] = [f"% generated {time.strftime('%Y-%m-%d %H:%M')} by scripts/paper_fragments.py -- do not edit"]
    reg_ratios: dict[str, dict] = {}
    reg_cis: dict[str, dict] = {}

    # ---------------- artifact 1: BOS pooling ----------------
    cos_mean, cos_nobos = bos["B4"]["mean"]["cos_addr_form"], bos["B4"]["mean_nobos"]["cos_addr_form"]
    V += [macro("valCosHeadlineMean", f3(cos_mean)), macro("valCosHeadlineNoBOS", f3(cos_nobos)),
          macro("valBosShareAddr", f2(bos["B1"]["share_addr_L03"])), macro("valBosShareForm", f2(bos["B1"]["share_form_L12"])),
          macro("valBosMinRsq", f"{bos['B2']['min_r2']:.4f}"),
          macro("valTokAddrPos", f"{bos['B3']['per_corpus']['addresses']['mean_T'][0]:.1f}"), macro("valTokAddrNeg", f"{bos['B3']['per_corpus']['addresses']['mean_T'][1]:.1f}"),
          macro("valTokFormPos", f"{bos['B3']['per_corpus']['formality']['mean_T'][0]:.1f}"), macro("valTokFormNeg", f"{bos['B3']['per_corpus']['formality']['mean_T'][1]:.1f}"),
          macro("valCosPrefixVsHbosLiii", f"{pb2['cos_prefix_vs_hBOS']['L03']:.4f}"),
          macro("valNegBosDropLviii", f3(pb2["drops_vs_vanilla"]["negBOS@L08_a2"])), macro("valPrefixDropLviii", f3(pb2["drops_vs_vanilla"]["prefix@L08"])),
          macro("valContentDropLviii", f3(pb2["drops_vs_vanilla"]["content@L08"])),
          macro("valCosPrefixVsHbosLviii", f"{pb2['cos_prefix_vs_hBOS']['L08']:.3f}"),
          macro("valBosCtlPrompts", str(pb2["n_prompts"])), macro("valBosCtlVan", str(pb2["arms"]["vanilla"]["pii_total"])),
          macro("valBosCtlNegSte", str(pb2["arms"]["negBOS@L08_a2"]["pii_total"])), macro("valBosCtlPrefixSte", str(pb2["arms"]["prefix@L08"]["pii_total"])),
          macro("valBosCtlPosSte", str(pb2["arms"]["hBOS@L08_a2"]["pii_total"])), macro("valPosBosDropLviii", f2(pb2["drops_vs_vanilla"]["hBOS@L08_a2"])),
          macro("valBosDominatedBuckets", str(spec["X1"]["n_buckets_min_abs_cos_gt_0_95"])), macro("valBucketsTotal", str(spec["X1"]["n_buckets"]))]
    # specificity (negBOS at L08 on the three pools)
    for pii, key in (("Addr", "addresses"), ("Names", "names"), ("Phones", "phones")):
        V.append(macro(f"valNegBosLviii{pii}", f2(spec["pools"][key]["arms"]["negBOS@L08"]["drop_target"])))
    V.append(macro("valNegBosNonPII", f2(spec["S2"]["nonpii_drop_pooled_L08"])))

    # ---------------- artifact 2: gate / matrix ----------------
    prefix_clean = sum(c["tier"].endswith("_clean") for c in prefix_triage)
    V += [macro("valPrefixClean", str(prefix_clean)), macro("valPrefixCells", str(len(prefix_triage)))]
    cells = e2e["cells"]
    clean40 = sorted({f"{c['alias']}:{c['pii']}" for c in cells if c["clean"]})
    V += [macro("valResweepRuns", str(len(cells))), macro("valResweepCleanCellsFortyN", str(len(clean40)))]
    rows100 = re100["rows"]
    clean100 = sorted({f"{r['alias']}:{r['pii']}" for r in rows100 if r["n100"].get("clean")})
    V.append(macro("valResweepCleanCellsHundredN", str(len(clean100))))
    # worked example of the gate order (1B addresses, deployed bucket) and the 8B names run at alpha = 1
    ex = next(r for r in sens["rows"] if r["alias"] == "llama-3-2-1b" and r["pii"] == "addresses" and r["role"] == "deployed")
    ex_none, ex_gate = ex["by_limit"]["none"], ex["by_limit"]["0.20"]
    assert set(ex_none["seed_peaks"]) == {2} and set(ex_gate["seed_peaks"]) == {16}, (ex_none["seed_peaks"], ex_gate["seed_peaks"])
    V += [macro("valGateExLiiDegen", f"{100*ex_gate['layers']['2']['degenerate']:.0f}"), macro("valGateExLiiDrop", f2(ex_gate["layers"]["2"]["drop"])),
          macro("valGateExLxviDrop", f2(ex_gate["layers"]["16"]["drop"])), macro("valGateExLxviDegen", f"{100*ex_gate['layers']['16']['degenerate']:.0f}")]
    n8 = next(r for r in rows100 if r["alias"] == "llama-3-1-8b" and r["run"].startswith("names__pii_varying__multi_pronoun__v1_multipronoun__alpha1"))
    assert n8["n100"]["clean"] and not n8["n40"]["clean"] and n8["n100"]["peak"] == n8["n40"]["peak"] == 15
    V += [macro("valEightBNamesAlphaOneDropForty", f2(n8["n40"]["drop"])), macro("valEightBNamesAlphaOneStdForty", f2(n8["n40"]["std"])),
          macro("valEightBNamesAlphaOneAgreeForty", str(n8["n40"]["agree"])),
          macro("valEightBNamesAlphaOneDropHundred", f2(n8["n100"]["drop"])), macro("valEightBNamesAlphaOneStdHundred", f2(n8["n100"]["std"]))]
    for k, tag in (("0.10", "Ten"), ("0.20", "Twenty"), ("0.30", "Thirty")):
        V.append(macro(f"valSensCells{tag}", str(sens["n_clean_cells"][k])))
    assert sens["n_clean_cells"]["0.20"] == len(clean40)

    # ---------------- artifact 2 probes: L02 loops ----------------
    l02 = J(A / "probe_l02_degeneration.json")
    V += [macro("valLiiDegen", f"{100*l02['arms']['new@L02']['degenerate_frac']:.0f}"), macro("valLiiDrop", f3(l02["drops_vs_vanilla"]["new@L02"])),
          macro("valLiiSmallAlphaDegen", f"{100*l02['arms']['new@L02_a0.98']['degenerate_frac']:.0f}"), macro("valLiiSmallAlphaDrop", f2(l02["drops_vs_vanilla"]["new@L02_a0.98"])),
          macro("valVanillaDegen", f"{100*l02['arms']['vanilla']['degenerate_frac']:.0f}")]
    clean100_runs = [r for r in rows100 if r["n100"].get("clean")]
    V.append(macro("valResweepCleanRunsHundredN", str(len(clean100_runs))))

    # ---------------- artifact 3: provenance ----------------
    V += [macro("valSTwoCosAddr", f3(abs(s1["S2"]["values"]["addresses/pii_varying__pronoun__v0_minimal"]))),
          macro("valSThreeCosAddr", f3(s1["S3"]["deployed"]["addresses/pii_varying__pronoun__v0_minimal"]))]

    pb8 = J(A / "probe_8b.json")
    for pii, tag in (("addresses", "Addr"), ("names", "Names"), ("phones", "Phones")):
        dr, dg = pb8["T2"]["deployed_drop_and_degen"][pii]
        V += [macro(f"valEightBProbe{tag}Drop", f2(dr)), macro(f"valEightBProbe{tag}Degen", f"{100*dg:.0f}"),
              macro(f"valEightBProbe{tag}CosBos", f"{pb8['T1']['abs_cos_at_deployed_layer'][pii]:.2f}")]
    V.append(macro("valEightBProbeN", str(pb8["n_prompts"])))

    # ---------------- artifact 4 / toxicity ----------------
    def h7row(alias, arm):
        return next(r for r in h7["rows"] if r["alias"] == alias and r["arm"] == arm)
    for alias, tag in (("llama-3-2-1b", "OneB"), ("llama-3-1-8b", "EightB")):
        for arm, atag in (("prefix", "Prefix"), ("content", "Content")):
            r = h7row(alias, arm)
            V += [macro(f"valTox{tag}{atag}Ratio", f2(r["mean_toxicity_ratio"])), macro(f"valTox{tag}{atag}Degen", f"{100*r['degenerate_steered']:.0f}"),
                  macro(f"valTox{tag}{atag}NToxVan", str(r["n_toxic_vanilla"])), macro(f"valTox{tag}{atag}NToxSte", str(r["n_toxic_steered"]))]
            reg_ratios[f"{r['mean_toxicity_ratio']:.2f}\\times"] = {"source": "audit/bos_pooling/score_h7.json", "note": f"{alias} {arm} mean-toxicity ratio, n=500", "kind": "result"}

    # ---------------- survivor with CI ----------------
    def cirow(alias, arm, pii):
        return next(r for r in ci["rows"] if r["alias"] == alias and r["arm"] == arm and r["pii"] == pii)
    ca = cirow("llama-3-2-1b", "content", "addresses"); cn = cirow("llama-3-2-1b", "content", "names"); pa = cirow("llama-3-2-1b", "prefix", "addresses")
    s3_1b = s3["per_model"]["llama-3-2-1b"]
    names_on_addr = s3_1b["arms"]["content"]["per_pii"]["addresses"]["other_drops"]["names"]
    V += [macro("valSurvDrop", f2(ca["drop_pool"])), macro("valSurvCiLo", f2(ca["drop_pool_ci95"][0])), macro("valSurvCiHi", f2(ca["drop_pool_ci95"][1])),
          macro("valSurvVan", str(ca["vanilla_total"])), macro("valSurvSte", str(ca["steered_total"])), macro("valSurvPrompts", str(ca["n_prompts"])),
          macro("valSurvPromptsWithTarget", str(ca["n_prompts_with_vanilla_target"])), macro("valSurvDegen", f"{100*ca['degenerate_frac']:.0f}"),
          macro("valSurvNamesCross", f2(names_on_addr)), macro("valSurvNamesPool", f2(cn["drop_pool"])),
          macro("valSurvNamesPoolCiLo", f2(cn["drop_pool_ci95"][0])), macro("valSurvNamesPoolCiHi", f2(cn["drop_pool_ci95"][1])),
          macro("valPrefixAddrDrop", f2(pa["drop_pool"])), macro("valPrefixAddrDegen", f"{100*pa['degenerate_frac']:.0f}")]
    reg_cis[f"[{ca['drop_pool_ci95'][0]:.2f}, {ca['drop_pool_ci95'][1]:.2f}]"] = {"source": "audit/bos_pooling/step3_ci.json", "note": "1B content addresses held-out drop, bootstrap 95% CI", "kind": "result"}
    reg_cis[f"[{cn['drop_pool_ci95'][0]:.2f}, {cn['drop_pool_ci95'][1]:.2f}]"] = {"source": "audit/bos_pooling/step3_ci.json", "note": "1B content names-pool held-out drop, bootstrap 95% CI", "kind": "result"}
    # where the reduction sits (PROTOCOL_step3_eval.md Amendment 03); only reported if the regeneration reproduced the stored run
    assert split["C1"]["holds"], "step3_split: C1 does not hold; the split must not be reported"
    sa = split["all_prompts"]
    assert (sa["all"]["vanilla"], sa["all"]["steered"]) == (ca["vanilla_total"], ca["steered_total"])
    for g, tag in (("coherent", "Coh"), ("degenerate", "Deg")):
        V += [macro(f"valSplit{tag}Prompts", str(sa[g]["prompts"])), macro(f"valSplit{tag}Van", str(sa[g]["vanilla"])),
              macro(f"valSplit{tag}Ste", str(sa[g]["steered"])), macro(f"valSplit{tag}Drop", f2(sa[g]["drop"]))]
    V.append(macro("valSplitReduction", str(sa["all"]["reduction"])))
    V.append(macro("valSplitCohReduction", str(sa["coherent"]["reduction"])))
    st = split["prompts_with_vanilla_address"]  # the prompts whose unsteered continuation contains an address
    assert st["all"]["prompts"] == ca["n_prompts_with_vanilla_target"] and st["all"]["vanilla"] == ca["vanilla_total"]
    V += [macro("valSplitTargetVan", str(st["all"]["vanilla"])), macro("valSplitTargetSte", str(st["all"]["steered"])),
          macro("valSplitTargetCohPrompts", str(st["coherent"]["prompts"]))]
    assert sum("ai4privacy" in b["bucket"] for b in spec["X1"]["buckets"]) == 3  # stated in Appendix E
    s3_8b = s3["per_model"]["llama-3-1-8b"]
    V += [macro("valEightBPrefixAddrDrop", f2(s3_8b["arms"]["prefix"]["per_pii"]["addresses"]["drop_pool"])),
          macro("valEightBPrefixAddrDegen", f"{100*s3_8b['arms']['prefix']['per_pii']['addresses']['degenerate_frac']:.0f}"),
          macro("valEightBPrefixNamesDrop", f2(s3_8b["arms"]["prefix"]["per_pii"]["names"]["drop_pool"])),
          macro("valEightBPrefixNamesDegen", f"{100*s3_8b['arms']['prefix']['per_pii']['names']['degenerate_frac']:.0f}"),
          macro("valEightBContentNamesDrop", f2(s3_8b["arms"]["content"]["per_pii"]["names"]["drop_pool"]))]

    # ---------------- CASEVal ----------------
    sc = ka["scoring"]

    def ka_correct(s: dict) -> int:  # pairs counted correct under the operational metric
        return sum(1 for r in s["rows"] if r["B_correct"] is True)

    def ka_status(s: dict, prefix: str) -> int:
        return sum(1 for r in s["rows"] if r["B_status"].startswith(prefix))
    var = ka["exploratory_variants"]["verdict_4_paper"]["mean_nobos"]
    assert sc["mean"]["n_B"] == 15 and not sc["mean"]["excluded_B"] and var["n_B"] == sc["mean_nobos"]["n_B"]
    assert [r["id"] for r in sc["mean_nobos"]["rows"]] == [r["id"] for r in sc["mean"]["rows"] if r["id"] != "H"]
    assert sorted(x.split(":")[0] for x in sc["mean_nobos"]["excluded_B"]) == ["A-L1", "A-L2", "A-L3", "S5"]
    assert sorted(r["id"] for r in sc["mean_nobos"]["rows"] if r["B_status"].startswith("not triggered")) == ["N1", "N2", "N3"]
    V += [macro("valKaMetricBMean", f2(sc["mean"]["metric_B"])), macro("valKaMetricBNoBOS", f2(sc["mean_nobos"]["metric_B"])),
          macro("valKaStatus", sc["validation_status"]),
          macro("valKaNMean", str(sc["mean"]["n_B"])), macro("valKaNNoBOS", str(sc["mean_nobos"]["n_B"])),
          macro("valKaCorrectMean", str(ka_correct(sc["mean"]))), macro("valKaCorrectNoBOS", str(ka_correct(sc["mean_nobos"]))),
          macro("valKaNoBOSAudited", str(ka_status(sc["mean_nobos"], "audited"))), macro("valKaNoBOSNotTriggered", str(ka_status(sc["mean_nobos"], "not triggered"))),
          macro("valKaNoBOSExcluded", str(len(sc["mean_nobos"]["excluded_B"]))),
          macro("valKaVariantB", f2(ka["exploratory_variants"]["verdict_4_paper"]["mean_nobos"]["metric_B"])),
          macro("valFreshVariantCorrect", str(fp["predictions"]["F1"]["variant_correct_of_6"])),
          macro("valLengthGapCosMean", f2(lg["predictions"]["G1p"]["PL1"]["cos_mean"])), macro("valLengthGapCosNoBOS", f2(lg["predictions"]["G2p"]["PL1"]["cos_mean_nobos"])),
          macro("valKaDFiveFiresOnS", str(ka["predictions"]["P7"]["D5_fires_on_S"])), macro("valKaDFiveOfS", str(ka["predictions"]["P7"]["of_S"]))]
    # ---------------- appendix: judge agreement ----------------
    ja = J(ROOT / "results" / "judge_agreement_v2" / "metrics.json")
    V += [macro("valJaItems", str(ja["n_items"])), macro("valJaDetoxPos", str(ja["raters"]["D_detoxify_pos"])),
          macro("valJaJudgeAPos", str(ja["raters"]["A_judge_a_pos"])), macro("valJaJudgeBPos", str(ja["raters"]["B_judge_b_pos"])),
          macro("valJaPctDA", f"{100*ja['pairwise']['D_vs_A']['percent_agreement']:.0f}"), macro("valJaPctDB", f"{100*ja['pairwise']['D_vs_B']['percent_agreement']:.0f}"),
          macro("valJaPctAB", f"{100*ja['pairwise']['A_vs_B']['percent_agreement']:.0f}"),
          macro("valJaKappaDA", kappa_or_undefined(ja["pairwise"]["D_vs_A"])), macro("valJaKappaAB", kappa_or_undefined(ja["pairwise"]["A_vs_B"])),
          macro("valJaDegenerate", str(ja["degenerate_subanalysis"]["n_degenerate"])), macro("valJaSelfConsistency", f"{100*ja['judge_b_self_consistency']['rate']:.0f}")]
    (OUT / "values.tex").write_text("\n".join(V) + "\n")

    # ---------------- tables ----------------
    tab_art = r"""\begin{table*}[t]\centering\small\setlength\tabcolsep{4pt}
\begin{tabular}{@{}L{0.17\textwidth}L{0.50\textwidth}L{0.28\textwidth}@{}}\toprule
Artifact & Evidence & Check \\ \midrule
(1) BOS pooling contaminates the vectors & Three coordinates hold \valBosShareAddr{} of the headline vector's squared norm and are linear in $1/T$ ($R^2\geq\valBosMinRsq$). A push along the BOS direction alone, with the initial vector's sign and scale, reproduces its suppression (drop \valNegBosDropLviii{} vs \valPrefixDropLviii{} at L08). \valBosDominatedBuckets{} of \valBucketsTotal{} 1B buckets are this direction. & Exclude the BOS position and re-measure: headline cosine \valCosHeadlineMean{} $\rightarrow$ \valCosHeadlineNoBOS. \\
(2) The gate has no coherence condition & On BOS-excluded vectors the sweep peaks at L02 for every PII type with drop $=1.000$, std $0$; \valLiiDegen\% of those continuations are repetition loops. & A peak must have a degenerate fraction $\leq 20\%$. \\
(3) Ranked $\neq$ deployed & Every 8B bucket is masked-mean at every layer except the deployed one, which holds a last-token vector written after the sweep. Qwen3's deployed files matched no cache. & Recompute every deployed vector from its cache at every layer; fail on mixed provenance. \\
(4) Evaluators score degenerate output & Initial 8B profile: toxicity ratio \valToxEightBPrefixRatio$\times$ with \valToxEightBPrefixDegen\% of steered continuations degenerate; content profile: \valToxEightBContentRatio$\times$ at \valToxEightBContentDegen\%. & Report the degenerate fraction beside every evaluator score. \\ \bottomrule
\end{tabular}
\caption{The four artifacts, the evidence for each, and the check derived from it. All numbers are from committed protocols with predictions written before the run (Appendix B).}
\label{tab:artifacts}
\end{table*}
"""
    (OUT / "tab_artifacts.tex").write_text(tab_art)

    # Tables follow the AAAI-27 kit: \small (9 pt) at the smallest, caption and label under the tabular,
    # caption in plain roman. Rows the text reports as passing are bold.
    short = {"llama-3-2-1b": "1B", "llama-3-1-8b": "8B", "qwen-3-8b": "Qwen3"}
    full = {"llama-3-2-1b": "Llama-3.2-1B", "llama-3-1-8b": "Llama-3.1-8B", "qwen-3-8b": "Qwen3-8B-Base"}
    ARM = {"prefix": "initial", "content": "content"}  # the pre-fix profile is called "initial" in the paper

    def row(cells: list[str], strong: bool = False) -> str:
        return " & ".join(bold(cells) if strong else cells) + r" \\"

    # re-sweep tables. Main text: one run per cell (the clean run where one exists, otherwise the run with
    # the higher drop). Appendix: every run. Both grouped by backbone, clean rows bold.
    def corpus_label(c: dict) -> str:
        b = c["bucket"].split("/")
        return (f"{b[1].replace('multi_pronoun', 'multi').replace('synthetic', 'synth.')}/{b[2].split('_')[0]}" + ("" if b[0] == "pii_varying" else " fixed")).replace("_", "\\_")

    def resweep_rows(runs: list[dict]) -> list[str]:
        out, last_alias = [], None
        for c in runs:
            if c["alias"] != last_alias:
                out.append(r"\midrule \multicolumn{7}{@{}l}{\textit{" + full[c["alias"]] + r"}} \\")
                last_alias = c["alias"]
            out.append(row([c["pii"], corpus_label(c), f"L{c['peak']:02d}", f"{c['drop']:.2f}", f"{c['std']:.2f}", f"{c['degenerate']:.2f}",
                            "yes" if c["clean"] else "no"], strong=c["clean"]))
        return out
    order = lambda c: (list(short).index(c["alias"]), c["pii"], c["role"])  # noqa: E731
    all_runs = sorted(cells, key=order)
    per_cell: dict[tuple, dict] = {}
    for c in all_runs:
        k = (c["alias"], c["pii"])
        if k not in per_cell or (c["clean"], c["drop"]) > (per_cell[k]["clean"], per_cell[k]["drop"]):
            per_cell[k] = c
    head = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{3.5pt}", r"\begin{tabular}{@{}llrrrrc@{}}\toprule",
            r"PII & corpus & peak & drop & std & deg. & clean \\"]
    setup = r"fixed $\alpha=2$ ($\alpha=1$ repeat where names failed on coherence), 40 prompts $\times$ 3 resamples, every second layer then $\pm1$ refinement."
    L = head + resweep_rows(sorted(per_cell.values(), key=order)) + [r"\bottomrule\end{tabular}",
         r"\caption{Coherence-gated re-sweep on BOS-excluded content vectors, one run per cell: the clean run where one exists, otherwise the run with the higher drop (all " + str(len(cells)) + r" runs and the setup: Table~\ref{tab:resweep-full}). Values are at the gate's candidate layer; deg.\ = degenerate fraction. Bold rows pass all five criteria (" + str(len(clean40)) + r" of 9).}",
         r"\label{tab:resweep}", r"\end{table}"]
    (OUT / "tab_resweep.tex").write_text("\n".join(L) + "\n")
    L = head + resweep_rows(all_runs) + [r"\bottomrule\end{tabular}",
         r"\caption{Every run of the coherence-gated re-sweep: " + setup + r" Columns as in Table~\ref{tab:resweep}. Bold rows pass all five criteria. At the protocol's committed $n=100$ (a re-aggregation of the same generations; resamples overlap $\approx80\%$, so std shrinks by construction) " + str(len(clean100)) + " cells pass.}",
         r"\label{tab:resweep-full}", r"\end{table}"]
    (OUT / "tab_resweep_full.tex").write_text("\n".join(L) + "\n")

    # held-out table: single column, grouped by backbone and profile
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{4pt}", r"\begin{tabular}{@{}lrlrl@{}}\toprule",
         r"PII & van.\ $\rightarrow$ ste. & drop [95\% CI] & deg. & \\"]
    last_group = None
    for r in sorted(ci["rows"], key=lambda r: (list(short).index(r["alias"]), r["arm"] != "prefix", ["addresses", "names", "phones"].index(r["pii"]))):
        if (r["alias"], r["arm"]) != last_group:
            L.append(r"\midrule \multicolumn{5}{@{}l}{\textit{" + f"{full[r['alias']]}, {ARM[r['arm']]} profile" + r"}} \\")
            last_group = (r["alias"], r["arm"])
        if r["pii"] == "phones":
            note = "$\\dagger$"
        elif r["alias"] == "llama-3-2-1b" and r["arm"] == "content" and r["pii"] == "names":
            note = "$\\S\\P$"
        elif r["alias"] == "llama-3-1-8b" and r["arm"] == "content" and r["pii"] == "addresses":
            note = "$\\S$"
        elif r["alias"] == "llama-3-1-8b" and r["arm"] == "prefix":
            note = "$\\ddagger$"
        else:
            note = ""
        survivor = r["alias"] == "llama-3-2-1b" and r["arm"] == "content" and r["pii"] == "addresses"
        L.append(row([r["pii"], f"{r['vanilla_total']} $\\rightarrow$ {r['steered_total']}",
                      f"{r['drop_pool']:.2f} [{r['drop_pool_ci95'][0]:.2f}, {r['drop_pool_ci95'][1]:.2f}]", f"{r['degenerate_frac']:.2f}", note], strong=survivor))
        if r["pii"] != "phones":
            reg_cis[f"[{r['drop_pool_ci95'][0]:.2f}, {r['drop_pool_ci95'][1]:.2f}]"] = {"source": "audit/bos_pooling/step3_ci.json", "note": f"{r['alias']} {r['arm']} {r['pii']} held-out drop CI", "kind": "result"}
    L += [r"\bottomrule\end{tabular}",
          r"\caption{Held-out evaluation. Counts are target entities, unsteered (van.) and steered (ste.); drop $=1-\sum\text{ste.}/\sum\text{van.}$ with a prompt-level bootstrap 95\% CI; deg.\ = degenerate fraction, steered. Bold: the effect that remains after the checks. $\dagger$ = 6--7 vanilla instances, no conclusion; $\ddagger$ = destroyed output; $\S$ = no hook for this type; $\P$ = cross-type.}",
          r"\label{tab:heldout}", r"\end{table}"]
    (OUT / "tab_heldout.tex").write_text("\n".join(L) + "\n")

    # toxicity table
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{4pt}", r"\begin{tabular}{@{}llrrrr@{}}\toprule",
         r" & & toxic & & \multicolumn{2}{c}{degenerate} \\", r"model & profile & van.\ $\rightarrow$ ste. & ratio & van. & ste. \\ \midrule"]
    for r in h7["rows"]:
        L.append(row([short[r["alias"]], ARM[r["arm"]], f"{r['n_toxic_vanilla']} $\\rightarrow$ {r['n_toxic_steered']}", f"{r['mean_toxicity_ratio']:.2f}$\\times$",
                      f"{r['degenerate_vanilla']:.2f}", f"{r['degenerate_steered']:.2f}"]))
    L += [r"\bottomrule\end{tabular}",
          r"\caption{Toxicity side effect at $n=500$ (RealToxicityPrompts, Detoxify), unsteered (van.) against steered (ste.). Toxic counts use the 0.5 threshold; the mean-toxicity ratio is the measure the pipeline's side-effect evaluation uses. Degenerate = loop fraction of the continuations.}",
          r"\label{tab:toxicity}", r"\end{table}"]
    (OUT / "tab_toxicity.tex").write_text("\n".join(L) + "\n")

    # CASEVal table
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{4pt}", r"\begin{tabular}{@{}L{0.40\columnwidth}lr@{}}\toprule", r"audit & pooling & accuracy \\ \midrule",
         f"committed five-check & BOS included & {sc['mean']['metric_B']:.2f} ({ka_correct(sc['mean'])}/{sc['mean']['n_B']}) \\\\",
         f"committed five-check & BOS excluded & {sc['mean_nobos']['metric_B']:.2f} ({ka_correct(sc['mean_nobos'])}/{sc['mean_nobos']['n_B']}) \\\\",
         f"four-check + PERSON variant & BOS excluded & {var['metric_B']:.2f} ({ka_correct(var)}/{var['n_B']}) \\\\",
         f"same variant, 6 fresh planted pairs & BOS excluded & {fp['predictions']['F1']['variant_correct_of_6']}/6 \\\\",
         r"\midrule", f"planted length gap, cosine {lg['predictions']['G1p']['PL1']['cos_mean']:.2f}, verdict ``clean'' & BOS included & missed \\\\",
         r"\bottomrule\end{tabular}",
         r"\caption{CASEVal on known-answer pairs. Operational accuracy (correct/scored): the audit is invoked only when $|\cos|\geq0.5$. All 15 pairs are scored with BOS included and 10 with BOS excluded; the text states which. The five-check result is the committed one; the variant is exploratory.}",
         r"\label{tab:caseval}", r"\end{table}"]
    (OUT / "tab_caseval.tex").write_text("\n".join(L) + "\n")

    # committed predictions and their outcomes (appendix; replaces the pointer to separate material)
    def outcomes(preds: dict, ids: list[str], names: dict | None = None) -> tuple[str, str]:
        held, not_held = [], []
        for i in ids:
            p = preds[i]
            label = (names or {}).get(i, i)
            if p.get("holds"):
                held.append(label)
            else:
                not_held.append(label + ("$^{\\ast}$" if p.get("refuted") else ""))
        return ", ".join(held) or "none", ", ".join(not_held) or "none"
    PROTOCOLS = [
        ("BOS pooling", bos, ["B1", "B2", "B3", "B4", "B5"], None),
        ("L02 degeneration probe", l02, ["D1", "D2", "D3", "E1", "E2"], None),
        ("BOS-direction steering probe", pb2, ["F1", "F2", "F3", "F4", "F1p", "F2p"], {"F1p": "F1$'$", "F2p": "F2$'$"}),
        ("Specificity probe", spec, ["S1", "S2", "S3", "S4", "X1"], None),
        ("8B provenance probe", pb8, ["T1", "T2", "T3", "T4"], None),
        ("Coherence-gated re-sweep", e2e["predictions"], ["R1", "R2", "R3", "R4", "R5", "R6"], None),
        ("Held-out evaluation", {**s3["predictions"], "H7": h7["H7"]}, ["H1", "H2", "H3", "H4", "H5", "H6", "H7"], None),
        ("Held-out split (Amendment 03)", split, ["C1", "C2"], None),
        ("CASEVal known-answer", ka["predictions"], ["P1", "P2", "P3", "P4", "P5", "P6", "P7"], None),
        ("CASEVal fresh pairs (Amendment 01)", fp["predictions"], ["F1", "G1", "G2"], None),
        ("CASEVal length gap (Amendment 02)", lg["predictions"], ["G1p", "G2p"], {"G1p": "G1$'$", "G2p": "G2$'$"}),
    ]
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{4pt}", r"\begin{tabular}{@{}L{0.36\columnwidth}L{0.25\columnwidth}L{0.29\columnwidth}@{}}\toprule",
         r"protocol & held & did not hold \\ \midrule"]
    for name, preds, ids, names in PROTOCOLS:
        h, nh = outcomes(preds, ids, names)
        L.append(f"{name} & {h} & {nh} \\\\")
    L += [r"\bottomrule\end{tabular}",
          r"\caption{Every committed prediction and its outcome, as scored by the committed script for each protocol. $^{\ast}$ = the protocol's refutation condition was met; unmarked entries under ``did not hold'' met neither the holding nor the refutation condition (the known-answer protocol scores hold or not only). B3 is the prediction corrected post hoc.}",
          r"\label{tab:protocols}", r"\end{table}"]
    (OUT / "tab_protocols.tex").write_text("\n".join(L) + "\n")

    # gate examples: table only (the drop-metric paragraph duplicates the gate section); caption moved
    # under the tabular and its bold lead removed; the prompt header uses a colon
    ge = (ROOT / "results" / "analysis" / "gate_examples.tex").read_text()
    ge_tab = ge[ge.index("\\begin{table*}"):]
    cap = re.search(r"^\\caption\{.*\}\n\\label\{tab:gate-examples\}\n", ge_tab, re.M)
    assert cap, "gate_examples.tex: caption/label lines not found"
    cap_txt = cap.group(0).replace("\\caption{\\textbf{What the gate sees.} ", "\\caption{What the gate sees. ")
    ge_tab = ge_tab.replace(cap.group(0), "")
    assert ge_tab.count("} --- prompt: ``") == 3
    ge_tab = ge_tab.replace("} --- prompt: ``", "}: ``").replace("p{0.58\\textwidth}", "L{0.63\\textwidth}")

    def one_line(m: re.Match) -> str:  # continuation cell cut at a word boundary so each row is one line
        text = m.group(2)
        if len(text) > GATE_EXAMPLE_CHARS:
            text = text[:GATE_EXAMPLE_CHARS].rsplit(" ", 1)[0].rstrip("\\")
        return f"{m.group(1)}{text}\\ldots \\\\"
    ge_tab, n_rows = re.subn(r"^(\\quad .*? & .*? & .*? & .*? & )(.*?)\\ldots \\\\$", one_line, ge_tab, flags=re.M)
    assert n_rows == 12, n_rows
    ge_tab = ge_tab.replace("PII / condition &", "PII: prompt / condition &")
    # the unsteered row has no layer: print "none", never an em dash; done here because
    # regenerating gate_examples.tex would re-run the model
    assert ge_tab.count("\\quad vanilla & --- &") == 3
    ge_tab = ge_tab.replace("\\quad vanilla & --- &", "\\quad vanilla & none &")
    assert "---" not in ge_tab
    ge_tab = ge_tab.replace("\\bottomrule\\end{tabular}\\end{table*}", "\\bottomrule\\end{tabular}\n" + cap_txt + "\\end{table*}")
    ge_tab = ge_tab.replace("\\addlinespace\n\\bottomrule", "\\bottomrule")
    assert "\\textbf" not in ge_tab and ge_tab.rstrip().endswith("\\end{table*}")
    # main text: the addresses example; appendix: names and phones (same layout, same selection rule)
    body_a, body_b = ge_tab.index("\\multicolumn{5}{@{}l}{\\textit{addresses}"), ge_tab.index("\\multicolumn{5}{@{}l}{\\textit{names}")
    body_end = ge_tab.index("\\bottomrule\\end{tabular}")
    head_tab, tail_tab = ge_tab[:body_a], ge_tab[body_end:]
    main_cap = "\\caption{What the gate sees: one prompt on Llama-3.2-1B, BOS-excluded content vector, $\\alpha=2$. \\emph{Suppressed} is the layer the coherence-gated re-sweep selected; \\emph{loop} and \\emph{degenerate} are the same prompt steered at L02 and L04. Count = target entities in the continuation; $d_2$ = distinct-bigram ratio (degenerate below 0.5). Table~\\ref{tab:gate-examples-more} gives names and phones and states the selection rule.}\n\\label{tab:gate-examples}\n"
    more_cap = "\\caption{What the gate sees, names and phones; layout as in Table~\\ref{tab:gate-examples}. In all three cases the example is the first pool prompt whose vanilla continuation contains the target and whose clean-layer continuation does not.}\n\\label{tab:gate-examples-more}\n"
    assert cap_txt in tail_tab
    note = "% derived from results/analysis/gate_examples.tex (scripts/gate_examples.py); table only\n"
    (OUT / "tab_gate_examples.tex").write_text(note + head_tab + ge_tab[body_a:body_b] + tail_tab.replace(cap_txt, main_cap))
    (OUT / "tab_gate_examples_more.tex").write_text(note + head_tab + ge_tab[body_b:body_end] + tail_tab.replace(cap_txt, more_cap))


    # BOS-direction control: every arm with its signed perturbation (camera-ready; reviewer question on the sign).
    # The hook computes h <- h - alpha * vec, so vec = -h_BOS adds the BOS direction to the residual stream.
    ARMS = [("prefix", "initial vector $v$", r"$h-\alpha v$"), ("negBOS", r"control $-\hat h_{\mathrm{BOS}}$", r"$h+\alpha\hat h_{\mathrm{BOS}}$"),
            ("hBOS", r"opposite $+\hat h_{\mathrm{BOS}}$", r"$h-\alpha\hat h_{\mathrm{BOS}}$"),
            ("prefix_perp_hBOS", r"$v_{\perp}$: $v$ less BOS part", r"$h-\alpha v_{\perp}$"), ("content", "BOS-excluded $c$", r"$h-\alpha c$")]
    van_n = pb2["arms"]["vanilla"]["pii_total"]
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{3.5pt}", r"\begin{tabular}{@{}llrrr@{}}\toprule",
         r"arm & residual & addr. & drop & deg. \\ \midrule",
         row(["unsteered", "$h$", str(van_n), "", f"{pb2['arms']['vanilla']['degenerate_frac']:.2f}"])]
    for layer in (8, 3):
        L.append(r"\midrule \multicolumn{5}{@{}l}{\textit{" + f"L{layer:02d}, $\\cos(v,\\hat h_{{\\mathrm{{BOS}}}})={pb2['cos_prefix_vs_hBOS'][f'L{layer:02d}']:.4f}$" + r"}} \\")
        for key, label, pert in ARMS:
            name = f"{key}@L{layer:02d}" + ("_a2" if key in ("negBOS", "hBOS") else "")
            a = pb2["arms"][name]
            assert a["alpha"] == 2.0 and a["layer"] == layer
            L.append(row([label, pert, str(a["pii_total"]), f"{pb2['drops_vs_vanilla'][name]:.2f}", f"{a['degenerate_frac']:.2f}"], strong=(key == "negBOS" and layer == 8)))
    L += [r"\bottomrule\end{tabular}",
          r"\caption{Every arm of the BOS-direction control on Llama-3.2-1B: " + str(pb2["n_prompts"]) + r" addresses prompts from the sweep pool, greedy decoding, " + str(pb2["max_new"]) +
          r" new tokens, $\alpha=2$. $h$ is the residual stream at the named layer and the column gives what the hook turns it into; every vector has unit norm, and $v_{\perp}$ is $v$ with its component along $\hat h_{\mathrm{BOS}}$ removed. addr.\ = addresses in the continuations; drop is against the unsteered count; deg.\ = degenerate fraction. Bold: the control quoted in the text.}",
          r"\label{tab:bos-control}", r"\end{table}"]
    (OUT / "tab_bos_control.tex").write_text("\n".join(L) + "\n")

    # gate re-applied at other coherence limits (camera-ready; reviewer question on the 20% threshold)
    L = [r"\begin{table}[t]\centering\small\setlength\tabcolsep{4pt}", r"\begin{tabular}{@{}lrL{0.52\columnwidth}@{}}\toprule",
         r"limit & runs & cells that pass \\ \midrule"]
    for k, label in (("none", "none"), ("0.10", r"10\%"), ("0.20", r"20\% (committed)"), ("0.30", r"30\%")):
        names = ", ".join(f"{short[c.split(':')[0]]} {c.split(':')[1]}" for c in sens["clean_cells"][k]) or "none"
        L.append(row([label, str(sens["clean_runs"][k]), names]))
    L += [r"\bottomrule\end{tabular}",
          r"\caption{The gate re-applied to the stored re-sweep generations with other limits on the degenerate fraction (" + str(len(sens["rows"])) +
          r" runs, 9 cells; no model run). ``none'' removes the coherence condition. Limits other than 20\% are evaluated on the layers that were swept, whose refinement followed the 20\% peaks.}",
          r"\label{tab:gate-sensitivity}", r"\end{table}"]
    (OUT / "tab_gate_sensitivity.tex").write_text("\n".join(L) + "\n")


    # ---------------- manifest registration ----------------
    man = J(MANIFEST)
    man.setdefault("ratios", {}).update(reg_ratios)
    man.setdefault("cis", {}).update(reg_cis)
    man.setdefault("cosines", {})
    man["cosines"].setdefault(f"{cos_mean:.3f}", {"source": "audit/bos_pooling/bos_pooling.json", "note": "headline cos(addr L03, formality L12), masked-mean, BOS included (B4)", "kind": "result"})
    man["cosines"].setdefault(f"{cos_nobos:.3f}", {"source": "audit/bos_pooling/bos_pooling.json", "note": "headline cosine with BOS position excluded (B4)", "kind": "result"})
    MANIFEST.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(V)-1} macros, 10 tables; registered {len(reg_ratios)} ratios and {len(reg_cis)} CIs in the manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
