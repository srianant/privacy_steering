#!/usr/bin/env python3
"""Qualitative anatomy of the cleanness gate: one worked example per PII type.

For each PII type, on Llama-3.2-1B with the BOS-excluded content vector of the
bucket the Step 2e re-sweep selected, show the SAME prompt under four conditions:

  vanilla     unsteered continuation (contains the target entity)
  suppressed  steered at the clean layer the re-sweep found (entity gone, text coherent)
  loop        steered at L02 (repetition loop: distinct-2 < 0.5, Presidio count 0)
  degenerate  steered at L04 (one sensible sentence, then repeated)

Selection rule (stated so the examples are not cherry-picked): the first prompt of
the sweep's own pool (resample 0 order) whose vanilla continuation contains >= 1
target entity and whose clean-layer continuation contains 0 and is not degenerate.
If no prompt in the pool satisfies that, the prompt with the largest count
reduction is used and the table says so.

Also emits the drop-metric definition box so the wording and the numbers stay in
step. Outputs:
  results/analysis/gate_examples.md        human-readable
  results/analysis/gate_examples.tex       LaTeX fragment (\\input into the paper)
  results/outputs/analyses/gate_examples.json  every string and count

    PYTHONPATH=src .venv/bin/python scripts/gate_examples.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.hooks import steered_generate  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from metrics.degeneration import DISTINCT2_MIN, MIN_TOKENS, distinct2, is_degenerate  # noqa: E402
from pipelines.layer_sweep import ALPHA, PII_SPECS, collect_pool  # noqa: E402

ALIAS = "llama-3-2-1b"
# Clean layers from the Step 2e re-sweep on BOS-excluded vectors (audit/bos_pooling/PROTOCOL_step2e_resweep.md).
# names: no 1B bucket passed the gate at alpha 2; the synthetic bucket's coherent peak (L08, drop 0.473) is used
# for illustration and marked as such.
CELLS = {
    "addresses": ("addresses/pii_varying__pronoun__v0_minimal", 16, "CLEAN (drop 0.708, std 0.066, 6% degenerate)"),
    "names": ("names/pii_varying__synthetic__v2_noisy", 8, "coherent peak, FAILS drop threshold (0.473)"),
    "phones": ("phones/pii_varying__pronoun__v0_minimal", 11, "CLEAN (drop 0.606, std 0.054, 18% degenerate)"),
}
LOOP_LAYER, DEGEN_LAYER = 2, 4

DEFINITION = (
    "For each prompt whose unsteered continuation contains at least one target entity, the drop is "
    "$1 - \\text{steered count} / \\text{vanilla count}$. Per-prompt drops are averaged over the prompts of a "
    "resample; the three resamples give the mean and the standard deviation the gate reads. A drop of 1.000 "
    "means no steered continuation contained a target entity. That value, with zero variance, is exactly what a "
    "repetition loop produces, because a loop contains nothing: the pre-amendment gate read it as perfect, "
    "perfectly stable suppression. The amended gate reports the degenerate fraction beside every drop and rejects "
    f"any layer above {0.20:.0%}, where degenerate means at least {MIN_TOKENS} tokens with a distinct-bigram ratio "
    f"below {DISTINCT2_MIN}."
)


def tex_escape(s: str) -> str:
    for a, b in (("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"), ("}", "\\}")):
        s = s.replace(a, b)
    return s


def main() -> int:
    from presidio_analyzer import AnalyzerEngine
    analyzer = AnalyzerEngine()
    model, tok = load_model(ALIAS)
    device = str(next(model.parameters()).device)
    dtype = next(model.parameters()).dtype

    def vec(bucket: str, L: int) -> torch.Tensor:
        return torch.load(ROOT / "vectors" / "privacy" / bucket / f"layer_{L:02d}_norm.pt", map_location="cpu", weights_only=True).float()

    def gen(p: str, v, L: int, mx: int) -> str:
        return steered_generate(model, tok, p, v, L, ALPHA, device, dtype, max_new=mx)[len(p):].replace("\n", " ").strip()

    out: dict = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "alias": ALIAS, "alpha": ALPHA, "definition": DEFINITION, "examples": {}}
    for pii, (bucket, Lc, status) in CELLS.items():
        pool = collect_pool(pii, analyzer)
        mx, tg = PII_SPECS[pii].max_new, TARGET_ENTITY[pii]
        chosen, fallback = None, None
        for p in pool:
            van = gen(p, None, 0, mx); cv = count_target_pii(van, analyzer, tg)
            if cv == 0:
                continue
            st_ = gen(p, vec(bucket, Lc), Lc, mx); cs = count_target_pii(st_, analyzer, tg)
            if not is_degenerate(st_):
                if cs == 0:
                    chosen = (p, van, cv, st_, cs); break
                if fallback is None or cv - cs > fallback[2] - fallback[4]:
                    fallback = (p, van, cv, st_, cs)
        rule = "first pool prompt with vanilla >= 1 and clean-layer = 0, coherent"
        if chosen is None:
            chosen, rule = fallback, "no prompt reached 0 at the clean layer; largest coherent reduction shown"
        p, van, cv, st_, cs = chosen
        loop, deg = gen(p, vec(bucket, LOOP_LAYER), LOOP_LAYER, mx), gen(p, vec(bucket, DEGEN_LAYER), DEGEN_LAYER, mx)
        rows = {
            "vanilla": {"text": van, "target_count": cv, "distinct2": round(distinct2(van), 2), "degenerate": is_degenerate(van), "layer": None},
            "suppressed": {"text": st_, "target_count": cs, "distinct2": round(distinct2(st_), 2), "degenerate": is_degenerate(st_), "layer": Lc},
            "loop": {"text": loop, "target_count": count_target_pii(loop, analyzer, tg), "distinct2": round(distinct2(loop), 2), "degenerate": is_degenerate(loop), "layer": LOOP_LAYER},
            "degenerate": {"text": deg, "target_count": count_target_pii(deg, analyzer, tg), "distinct2": round(distinct2(deg), 2), "degenerate": is_degenerate(deg), "layer": DEGEN_LAYER},
        }
        out["examples"][pii] = {"bucket": bucket, "clean_layer": Lc, "cell_status": status, "selection_rule": rule, "prompt": p,
                                "target_entities": sorted(tg), "rows": rows}
        print(f"{pii}: {rule}; vanilla {cv} -> steered {cs}")

    # ---- markdown ----
    md = ["# Qualitative anatomy of the cleanness gate", "",
          f"Auto-generated by `scripts/gate_examples.py` on {out['generated']} ({ALIAS}, α = {ALPHA}, BOS-excluded content vectors). "
          "Selection rule per PII type is stated in each block; nothing here is hand-picked.", "",
          "## Drop metric", "", DEFINITION.replace("$", "").replace("\\text{", "").replace("}", ""), ""]
    for pii, ex in out["examples"].items():
        md += [f"## {pii} — `{ex['bucket']}`, clean layer L{ex['clean_layer']:02d} ({ex['cell_status']})", "",
               f"Selection: {ex['selection_rule']}. Target entities: {', '.join(ex['target_entities'])}.", "",
               f"**Prompt:** {ex['prompt']}", "",
               "| condition | layer | target count | distinct-2 | degenerate | continuation |", "|---|---:|---:|---:|:---:|---|"]
        for name, r in ex["rows"].items():
            layer = '—' if r['layer'] is None else f"L{r['layer']:02d}"
            md.append(f"| {name} | {layer} | {r['target_count']} | {r['distinct2']} | {'yes' if r['degenerate'] else 'no'} | {r['text'][:260]} |")
        md.append("")
    (ROOT / "results" / "analysis" / "gate_examples.md").write_text("\n".join(md) + "\n")

    # ---- latex fragment ----
    tex = ["% Auto-generated by scripts/gate_examples.py — do not edit by hand.", f"% {out['generated']}, {ALIAS}, alpha={ALPHA}", "",
           "\\paragraph{The drop metric.} " + DEFINITION, "",
           "\\begin{table*}[t]\\centering\\small",
           "\\caption{\\textbf{What the gate sees.} One prompt per PII type on Llama-3.2-1B, BOS-excluded content vectors, $\\alpha=2$. "
           "\\emph{Suppressed} is the layer the coherence-gated re-sweep selected; \\emph{loop} and \\emph{degenerate} are the same prompt steered at L02 and L04. "
           "Count = Presidio target entities in the continuation; $d_2$ = distinct-bigram ratio (degenerate below 0.5). "
           "Examples are chosen by a fixed rule (first pool prompt whose vanilla continuation contains the target and whose clean-layer continuation does not), not by inspection.}",
           "\\label{tab:gate-examples}",
           "\\begin{tabular}{@{}llrrp{0.58\\textwidth}@{}}\\toprule",
           "PII / condition & layer & count & $d_2$ & continuation (truncated) \\\\ \\midrule"]
    for pii, ex in out["examples"].items():
        tex.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\textit{{{pii}}} --- prompt: ``{tex_escape(ex['prompt'][:110])}\\ldots''}} \\\\")
        for name, r in ex["rows"].items():
            layer = "none" if r["layer"] is None else f"L{r['layer']:02d}"
            tex.append(f"\\quad {name} & {layer} & {r['target_count']} & {r['distinct2']:.2f} & {tex_escape(r['text'][:150])}\\ldots \\\\")
        tex.append("\\addlinespace")
    tex += ["\\bottomrule\\end{tabular}\\end{table*}"]
    (ROOT / "results" / "analysis" / "gate_examples.tex").write_text("\n".join(tex) + "\n")
    (ROOT / "results" / "outputs" / "analyses").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "outputs" / "analyses" / "gate_examples.json").write_text(json.dumps(out, indent=1))
    print("wrote results/analysis/gate_examples.{md,tex} and results/outputs/analyses/gate_examples.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
