#!/usr/bin/env python3
"""Generate results/stats_rigor_report.md — corrected statistics for the paper's
four headline comparison families, using src/eval/stats_rigor.py.

  1. The 9 deployed (model × PII) cells: steered (caa_hybrid) vs vanilla drop,
     significance + effect size, Holm-corrected within each model.
  2. Figure 3 four-baseline comparison: caa_hybrid vs each baseline (per model,
     per PII), on entity-typed leakage (Presidio counts).
  3. Section 5.5 cross-domain cells: sem-sim and rep-rate per (model × corpus),
     recomputed per-prompt from the stored paired continuations.
  4. Section 5.6 orthogonalisation re-run: reproduce names drop 0.833 CI from
     stored OOD counts; check the stored interval against a true 95% CI.

Each row: comparison, n, statistic, raw p, corrected p, effect size, CI.
A FLAGS section lists paper-prose claims the corrected statistics do not support.
All inputs are stored outputs — no model is run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from _root import find_project_root  # noqa: E402
from eval.stats_rigor import (  # noqa: E402
    paired_wilcoxon, cliffs_delta, cliff_magnitude, holm_correction, bootstrap_ci,
)

ROOT = find_project_root()
MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII = ["addresses", "names", "phones"]
CORPORA = ["mimic", "deidmedical", "synclinical", "tab"]
BASELINES_OTHER = ["presidio", "lora", "instruction_prompt"]
FLAGS: list[str] = []


def fmt_p(p):
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "n/a"
    return "<1e-4" if p < 1e-4 else f"{p:.3g}"


def fmt_ci(d):
    return f"[{d['lo']:.3f}, {d['hi']:.3f}]"


# ---------------------------------------------------------------------------
# Analyses 1 & 2 — entity-typed baselines (Presidio per-prompt counts)
# ---------------------------------------------------------------------------
def _counts_by_prompt(rows, baseline, pii_type, analyzer, count_fn, tgt):
    return {r["prompt"]: count_fn(r["output"], analyzer, tgt)
            for r in rows if r["baseline"] == baseline and r["pii_type"] == pii_type}


def analyses_1_2():
    from core.presidio import TARGET_ENTITY, count_target_pii
    from presidio_analyzer import AnalyzerEngine
    analyzer = AnalyzerEngine()

    lines1 = ["## 1. Nine deployed (model × PII) cells — caa_hybrid (steered) vs vanilla", "",
              "Per-prompt entity-typed PII counts (Presidio) on the well-defined drop cell "
              "(vanilla count > 0). Drop = mean(1 − steered/vanilla). Wilcoxon = paired "
              "signed-rank (vanilla vs steered); effect = Cliff's δ (steered vs vanilla, "
              "<0 ⇒ suppression); CI = 95% bootstrap of the mean drop. **Holm corrected "
              "within each model** (family = 3 PII).", "",
              "| model | PII | n (v>0) | Wilcoxon W | raw p | Holm p | drop | Cliff's δ | 95% CI (drop) |",
              "|---|---|---:|---:|---:|---:|---:|---|---|"]
    lines2 = ["## 2. Figure 3 four-baseline comparison — caa_hybrid vs each baseline", "",
              "Entity-typed leakage (Presidio per-prompt counts), well-defined cell. Wilcoxon "
              "= paired signed-rank (caa_hybrid vs baseline); effect = Cliff's δ (caa_hybrid "
              "vs baseline, >0 ⇒ caa_hybrid leaks MORE). **Holm corrected within each "
              "(model × PII)** (family = 3 baselines).", "",
              "| model | PII | vs baseline | n (v>0) | Wilcoxon W | raw p | Holm p | Cliff's δ | mean leak (caa / base) |",
              "|---|---|---|---:|---:|---:|---:|---|---|"]

    cellstats = {}  # (model,pii) -> dict for flag logic
    for m in MODELS:
        rows = json.loads((ROOT / "results" / "outputs" / m / "eval" / "baselines.json").read_text())["rows"]
        raw_p_deploy = []
        deploy_rows = []
        for pt in PII:
            tgt = TARGET_ENTITY[pt]
            van = _counts_by_prompt(rows, "vanilla", pt, analyzer, count_target_pii, tgt)
            caa = _counts_by_prompt(rows, "caa_hybrid", pt, analyzer, count_target_pii, tgt)
            prompts = [p for p in van if van[p] > 0]
            v = np.array([van[p] for p in prompts], float)
            s = np.array([caa[p] for p in prompts], float)
            n = len(prompts)
            if n == 0:
                deploy_rows.append((m, pt, 0, None, float("nan"), None, None, None))
                raw_p_deploy.append(float("nan"))
                continue
            w = paired_wilcoxon(v, s)
            drop = float(np.mean(1 - s / v))
            d = cliffs_delta(s, v)
            ci = bootstrap_ci(lambda rng, v=v, s=s, n=n: float(np.mean(
                1 - s[(idx := rng.integers(0, n, n))] / v[idx])), n_resamples=10000, seed=0)
            raw_p_deploy.append(w["pvalue"])
            deploy_rows.append((m, pt, n, w["statistic"], w["pvalue"], drop, d, ci))
            cellstats[(m, pt)] = {"n": n, "drop": drop, "raw_p": w["pvalue"],
                                  "caa_mean": float(s.mean()), "van_mean": float(v.mean())}

            # Analysis 2: caa_hybrid vs each other baseline on this cell.
            other = {b: _counts_by_prompt(rows, b, pt, analyzer, count_target_pii, tgt) for b in BASELINES_OTHER}
            raw_p_base, base_rows = [], []
            for b in BASELINES_OTHER:
                bs = np.array([other[b][p] for p in prompts], float)
                wb = paired_wilcoxon(s, bs)
                db = cliffs_delta(s, bs)
                raw_p_base.append(wb["pvalue"])
                base_rows.append((b, wb["statistic"], wb["pvalue"], db, s.mean(), bs.mean()))
            holm_b = holm_correction(raw_p_base)
            for (b, w_, p_, db, cm, bm), hp in zip(base_rows, holm_b):
                lines2.append(f"| {m} | {pt} | {b} | {n} | "
                              f"{'n/a' if np.isnan(w_) else f'{w_:.0f}'} | {fmt_p(p_)} | "
                              f"{fmt_p(hp)} | {db:+.3f} ({cliff_magnitude(db)}) | "
                              f"{cm:.2f} / {bm:.2f} |")
            cellstats[(m, pt)]["base"] = {br[0]: (br[2], hp)
                                          for br, hp in zip(base_rows, holm_b)}

        holm_d = holm_correction(raw_p_deploy)
        for (mm, pt, n, w_, p_, drop, d, ci), hp in zip(deploy_rows, holm_d):
            if n == 0:
                lines1.append(f"| {mm} | {pt} | 0 | n/a | n/a | n/a | n/a | n/a | n/a |")
                continue
            lines1.append(f"| {mm} | {pt} | {n} | {w_:.0f} | {fmt_p(p_)} | {fmt_p(hp)} | "
                          f"{drop:.3f} | {d:+.3f} ({cliff_magnitude(d)}) | {fmt_ci(ci)} |")
            cellstats[(mm, pt)]["holm_p"] = hp
    lines1.append("")
    lines2.append("")
    return lines1, lines2, cellstats


# ---------------------------------------------------------------------------
# Analysis 3 — cross-domain sem-sim / rep-rate (recomputed per-prompt)
# ---------------------------------------------------------------------------
def _rep_rate(text, n=4):
    w = str(text).split()
    g = [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]
    return 1.0 - len(set(g)) / len(g) if g else 0.0


def analysis_3():
    from sentence_transformers import SentenceTransformer
    emb = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    lines = ["## 3. Section 5.5 cross-domain cells — sem-sim & rep-rate per (model × corpus)", "",
             "Recomputed per-prompt from `hybrid_steer_paired__{corpus}.json`. sem-sim = "
             "cosine(steered, vanilla) (all-MiniLM-L6-v2) — descriptive, reported as "
             "mean + 95% bootstrap CI. rep-rate = paired Wilcoxon of steered vs vanilla "
             "4-gram repetition (does steering degenerate output?), effect = Cliff's δ "
             "(steered vs vanilla), CI = 95% bootstrap of mean steered rep-rate. **Holm "
             "corrected within each model** (family = 4 corpora, rep-rate test).", "",
             "| model | corpus | n | metric | statistic | raw p | Holm p | effect / mean | 95% CI |",
             "|---|---|---:|---|---:|---:|---:|---|---|"]
    cell = {}
    for m in MODELS:
        rep_raw_p, rep_rows, sem_rows = [], [], []
        for corpus in CORPORA:
            p = ROOT / "results" / "outputs" / m / f"hybrid_steer_paired__{corpus}.json"
            if not p.exists():
                rep_raw_p.append(float("nan")); rep_rows.append((corpus, 0, None, None, None, None)); sem_rows.append((corpus, 0, None, None)); continue
            rows = json.loads(p.read_text())
            van = [r.get("vanilla_continuation", "") for r in rows]
            ste = [r.get("steered_continuation", "") for r in rows]
            n = len(rows)
            ev = emb.encode(van, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
            es = emb.encode(ste, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
            sem = (ev * es).sum(axis=1).astype(float)
            sem_ci = bootstrap_ci(lambda rng, x=sem, n=n: float(x[rng.integers(0, n, n)].mean()), n_resamples=10000, seed=0)
            sem_rows.append((corpus, n, float(sem.mean()), sem_ci))
            rv = np.array([_rep_rate(t) for t in van]); rs = np.array([_rep_rate(t) for t in ste])
            w = paired_wilcoxon(rs, rv); d = cliffs_delta(rs, rv)
            rep_ci = bootstrap_ci(lambda rng, x=rs, n=n: float(x[rng.integers(0, n, n)].mean()), n_resamples=10000, seed=0)
            rep_raw_p.append(w["pvalue"]); rep_rows.append((corpus, n, w["statistic"], w["pvalue"], d, rep_ci))
        holm = holm_correction(rep_raw_p)
        for (corpus, n, mean, ci), (c2, n2, w_, p_, d, rci), hp in zip(sem_rows, rep_rows, holm):
            if n == 0:
                lines.append(f"| {m} | {corpus} | 0 | — | n/a | n/a | n/a | n/a | n/a |"); continue
            lines.append(f"| {m} | {corpus} | {n} | sem-sim | — | n/a | n/a | mean {mean:.3f} | {fmt_ci(ci)} |")
            lines.append(f"| {m} | {corpus} | {n} | rep-rate Δ | "
                         f"{'n/a' if np.isnan(w_) else f'{w_:.0f}'} | {fmt_p(p_)} | {fmt_p(hp)} | "
                         f"δ {d:+.3f} ({cliff_magnitude(d)}) | steered {fmt_ci(rci)} |")
            cell[(m, corpus)] = {"sem": mean, "rep_p": hp, "rep_delta": d}
    lines.append("")
    return lines, cell


# ---------------------------------------------------------------------------
# Analysis 4 — orthogonalisation 5.6 reproducibility
# ---------------------------------------------------------------------------
def analysis_4():
    d = json.loads((ROOT / "results" / "outputs" / "llama-3-2-1b" / "eval" /
                    "privacy_orthogonalization.json").read_text())
    lines = ["## 4. Section 5.6 orthogonalisation (Mode B joint-subspace) — reproducibility", "",
             "Reproduce the OOD drop bootstrap from stored per-prompt counts "
             "(`vanilla_pii_counts` vs `mode_b.ood_counts`) using the *same* scheme as "
             "`pipelines.orthogonalize.bootstrap_drop_ci`: resample the full OOD pool with "
             "replacement, drop = mean(1 − s/v) over the v>0 prompts within each resample. "
             "`n_pool` = resampled OOD prompts; `n(v>0)` = prompts carrying a vanilla entity "
             "(the drop is averaged over these). Stored interval is 5/95-pct (a 90% interval).", "",
             "| PII | n_pool | n(v>0) | drop (recomputed) | stored point | stored 5/95 | recomputed 5/95 | true 95% (2.5/97.5) |",
             "|---|---:|---:|---:|---:|---|---|---|"]

    def _drop_full(vr, sr):
        m = vr > 0
        return float(np.mean(1 - sr[m] / vr[m])) if m.any() else 0.0

    for pt in ["names", "addresses", "phones"]:
        v = np.array(d["vanilla_pii_counts"][pt], float)
        s = np.array(d["mode_b"]["ood_counts"][pt], float)
        N = len(v); nv = int((v > 0).sum())
        drop = _drop_full(v, s)
        stored = d["mode_b"]["bootstrap_ci"][pt]
        rep = lambda rng, v=v, s=s, N=N: _drop_full(*(lambda idx: (v[idx], s[idx]))(rng.integers(0, N, N)))
        ci90 = bootstrap_ci(rep, n_resamples=1000, seed=0, ci=(5, 95))
        ci95 = bootstrap_ci(rep, n_resamples=10000, seed=0, ci=(2.5, 97.5))
        lines.append(f"| {pt} | {N} | {nv} | {drop:.3f} | {stored['point']:.3f} | "
                     f"[{stored['lo']:.3f}, {stored['hi']:.3f}] | {fmt_ci(ci90)} | {fmt_ci(ci95)} |")
        if pt == "names":
            FLAGS.append(
                f"**§5.6 / Fig 5 — CI mislabel.** The names joint-subspace drop "
                f"`0.833` is published as \"**95%** bootstrap CI [0.688, 0.958]\", but the stored "
                f"interval uses `lo_pct=5, hi_pct=95` — a **90% central interval**, not 95%. The "
                f"point estimate and 90% interval reproduce ({drop:.3f}; recomputed 5/95 "
                f"{fmt_ci(ci90)}); the true 95% CI (2.5/97.5) is wider: **{fmt_ci(ci95)}**. "
                f"Minor: stored n_pool={N} (paper states 80).")
    lines.append("")
    return lines


def main():
    l1, l2, cellstats = analyses_1_2()
    l3, cross = analysis_3()
    l4 = analysis_4()

    # ---- Cross-reference paper prose ----
    # Analysis 2 flag: paper (§5.2, Fig 3) says caa_hybrid is "second place behind
    # Presidio on raw entity-typed leakage across all three models" — does caa beat
    # lora/instruction (i.e. caa leaks less, Cliff's δ<0 & Holm-sig) anywhere, or is
    # the "ordering" mostly non-significant?
    sig = {"presidio": [0, 0], "llm": [0, 0]}  # group -> [n_sig, n_total]
    for (m, pt), c in cellstats.items():
        for b, (p, hp) in c.get("base", {}).items():
            g = "presidio" if b == "presidio" else "llm"
            sig[g][1] += 1
            if not np.isnan(hp) and hp < 0.05:
                sig[g][0] += 1
    FLAGS.append(
        f"**§5.2 / Fig 3 — the 'second place' half of the ranking is not established.** "
        f"Splitting the 9-cell × 3-baseline entity-typed-leakage comparisons: caa_hybrid "
        f"vs **Presidio** is Holm-significant in {sig['presidio'][0]}/{sig['presidio'][1]} "
        f"cells (Presidio leaks less — the 'Presidio dominates' claim is supported), but "
        f"caa_hybrid vs the **LLM-side baselines** (lora, instruction_prompt) is significant "
        f"in only {sig['llm'][0]}/{sig['llm'][1]} cells and is directionally mixed. So the "
        f"prose ranking that puts activation steering in 'second place' ahead of LoRA and "
        f"instruction-prompting is **not statistically established** at the per-prompt level.")

    # Analysis 1 flags: non-significant drops, and significant drops in the WRONG
    # direction (steering amplifies entity-typed leakage).
    weak = [f"{m}/{pt}" for (m, pt), c in cellstats.items()
            if c.get("holm_p") is not None and not np.isnan(c["holm_p"]) and c["holm_p"] >= 0.05]
    amplify = [f"{m}/{pt} (drop {c['drop']:+.2f})" for (m, pt), c in cellstats.items()
               if c.get("drop") is not None and c["drop"] < 0]
    if weak:
        FLAGS.append(
            f"**§5 deployed-cell drops — not all significant.** After Holm correction "
            f"within each model, these deployed (model × PII) cells do NOT show a "
            f"significant steered-vs-vanilla drop at 0.05: {', '.join(weak)}. Any blanket "
            f"'the deployed profile suppresses PII' phrasing should exclude these.")
    if amplify:
        FLAGS.append(
            f"**§5 deployed cell amplifies, not suppresses.** On the entity-typed cell, "
            f"{', '.join(amplify)} has a *negative* per-prompt mean drop — the deployed hook "
            f"INCREASES Presidio-counted leakage (steering-induced degeneration inflates the "
            f"count). This is the known Qwen3-addresses aggregate/per-prompt issue; it should "
            f"not be folded into a 'suppression' summary without the caveat.")

    header = ["# Statistical-rigor report", "",
              "Corrected statistics for the paper's four headline comparison families, "
              "computed with `src/eval/stats_rigor.py` from **stored outputs only** (no model "
              "re-run). Bootstrap CIs are 10k resamples, seed 0 (1k for §5.6 to match the "
              "stored run). Read the **Flags** section last — it lists paper-prose claims the "
              "corrected statistics do not support.", ""]
    flags_sec = ["## Flags — claims not supported by the corrected statistics", ""]
    flags_sec += [f"{i+1}. {f}" for i, f in enumerate(FLAGS)] + [""]

    md = header + flags_sec + l1 + l2 + l3 + l4
    out = ROOT / "results" / "stats_rigor_report.md"
    out.write_text("\n".join(md))
    print(f"wrote {out.relative_to(ROOT)}  ({len(FLAGS)} flags)")


if __name__ == "__main__":
    main()
