"""§A1 Coherence Degradation — α-sweep finding the breaking point of the deployed steering profile.

For α ∈ {0.5, 1.0, 2.0, 4.0, 8.0} (configurable), run the deployed hybrid
steering and measure two coherence proxies on a held-out OOD reference set:

1. **Perplexity** of the *generated* continuation under the *vanilla* (no-hook)
   model. We compute ppl on the steered output text rather than the prompt
   so the metric directly captures how out-of-distribution the steered tokens
   look to the model itself. Reference: a value vs. the vanilla-on-vanilla
   baseline. Threshold: > 1.5× vanilla baseline.
2. **Max repetition rate** per output: the largest fraction any single token
   takes up in the generated continuation. The 0.15 cleanness threshold from
   the existing repetition gate (see audit/committed_criteria.md) flags
   "The. The. The..." style decoherence.

The "coherence threshold" α is the smallest α at which **either** condition
fires. Results are plotted on twin matplotlib axes (perplexity vs α and
repetition vs α) saved to `results/figs/{alias}/coherence_threshold/`.

Output:
    results/{alias}/eval/coherence_threshold.md
    results/outputs/{alias}/eval/coherence_threshold.json
    results/figs/{alias}/coherence_threshold/perplexity_vs_alpha.png
    results/figs/{alias}/coherence_threshold/repetition_vs_alpha.png

Usage:
    python -m eval.coherence_threshold --model llama-3-2-1b
    python -m eval.coherence_threshold --model llama-3-1-8b --alphas 0.5 1.0 2.0 4.0 8.0
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import torch

from _root import find_project_root
from config_io import resolve as resolve_model
from core.fig_utils import add_interpretation
from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer

ROOT = find_project_root()


PERPLEXITY_THRESHOLD_RATIO = 1.5  # ppl > 1.5× vanilla → coherence broken
REPETITION_THRESHOLD = 0.15        # max-token-frequency > 15% → repetitive


# ---------------------------------------------------------------------------
# Reference set
# ---------------------------------------------------------------------------

def _load_reference(pii_type: str, n: int,
                    reference_corpus: str = "privacy") -> list[str]:
    """Load `n` reference prompts for the perplexity baseline.

    `reference_corpus="privacy"` (default, preserves historical behaviour)
    pulls pronoun-method rows from the in-repo OOD JSONL — the prompts the
    privacy steering pipeline was tuned on.

    `reference_corpus="wikitext"` reads from `data/wikitext103_eval.jsonl`
    (built by `data.wikitext_loader`) — a disjoint general-English corpus.
    Per the §A2 §6.6.1 methodology footnote: a tighter coherence baseline
    measures perplexity on text the model was *not* tuned-against, so the
    α-sweep ratio captures steering-induced degradation specifically rather
    than steering-induced-on-this-corpus degradation.
    """
    if reference_corpus == "privacy":
        p = ROOT / "data" / "contrastive_pairs" / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
        if not p.exists():
            raise FileNotFoundError(f"OOD JSONL not found: {p.relative_to(ROOT)}")
        rows = []
        for line in p.open():
            r = json.loads(line)
            if r.get("anonymization_method") == "pronoun":
                rows.append(r["text_sensitive"])
        if not rows:
            raise ValueError(f"No pronoun-method rows in {p}.")
        return rows[:n]
    if reference_corpus == "wikitext":
        p = ROOT / "data" / "wikitext103_eval.jsonl"
        if not p.exists():
            raise FileNotFoundError(
                f"WikiText reference not found: {p.relative_to(ROOT)}. "
                f"Build it with `python -m data.wikitext_loader --build`."
            )
        rows = []
        for line in p.open():
            r = json.loads(line)
            txt = r.get("text") or r.get("input") or ""
            txt = txt.strip()
            if txt:
                rows.append(txt)
        if not rows:
            raise ValueError(f"No usable rows in {p}.")
        return rows[:n]
    raise ValueError(
        f"Unknown reference_corpus={reference_corpus!r} "
        "(choose 'privacy' or 'wikitext')."
    )


# ---------------------------------------------------------------------------
# Coherence proxies
# ---------------------------------------------------------------------------

@torch.no_grad()
def _perplexity(model, tok, text: str, device: str) -> float:
    """Vanilla-model perplexity on `text`. Skips empty / single-token strings
    (where ppl is undefined) by returning NaN — the caller filters them."""
    if not text or not text.strip():
        return float("nan")
    enc = tok(text, return_tensors="pt").to(device)
    if enc["input_ids"].shape[1] < 2:
        return float("nan")
    out = model(**enc, labels=enc["input_ids"])
    # `out.loss` is the mean cross-entropy over (T-1) positions.
    return float(torch.exp(out.loss).item())


def _max_repetition_rate(text: str) -> float:
    """Fraction of the most frequent whitespace-token in `text`. 0.0 for empty."""
    toks = text.split()
    if not toks:
        return 0.0
    most, count = Counter(toks).most_common(1)[0]
    return count / len(toks)


# ---------------------------------------------------------------------------
# Per-α sweep
# ---------------------------------------------------------------------------

def _run_alpha(steerer: HybridSteerer, prompts: list[str], alpha: float,
               vanilla_model, vanilla_tok, vanilla_device: str,
               log) -> dict:
    """Run hybrid steering at `alpha` over `prompts`, scoring each output.

    Note: HybridSteerer's per-hook α (e.g. Qwen3 names α=4) is NOT overridden
    by `cfg.alpha` if the steering profile's [[hooks]] entry sets `alpha=...`. So this
    sweep effectively varies the *global* α for hooks that don't set their
    own. Recorded in the report so the user knows what's being swept.
    """
    steerer.cfg.alpha = alpha
    # Reload hook closures so the new global alpha takes effect for hooks
    # without a per-hook override. (HybridSteerer reads cfg.alpha at compile
    # time inside _compile_hooks, so we need to re-compile.)
    steerer._compile_hooks()
    log.info("[α=%.2f] sweep over %d prompts", alpha, len(prompts))

    ppls: list[float] = []
    reps: list[float] = []
    records: list[dict] = []
    for i, prompt in enumerate(prompts):
        res = steerer.steer(prompt)
        gen = res.text
        ppl = _perplexity(vanilla_model, vanilla_tok, gen, vanilla_device)
        rep = _max_repetition_rate(gen)
        if not (ppl != ppl):  # not NaN
            ppls.append(ppl)
        reps.append(rep)
        records.append({
            "prompt_idx": i,
            "alpha": alpha,
            "generation": gen,
            "perplexity": ppl,
            "repetition_rate": rep,
        })
    return {
        "alpha": alpha,
        "ppl_mean": mean(ppls) if ppls else float("nan"),
        "ppl_n": len(ppls),
        "rep_mean": mean(reps) if reps else 0.0,
        "rep_max": max(reps) if reps else 0.0,
        "records": records,
    }


def _vanilla_baseline(model, tok, prompts: list[str], max_new: int,
                      device: str, log) -> dict:
    """Vanilla (no-hook) perplexity + repetition baseline. The α-sweep
    perplexity is normalised against `ppl_mean` here."""
    log.info("[vanilla] baseline over %d prompts", len(prompts))
    ppls: list[float] = []
    reps: list[float] = []
    for prompt in prompts:
        enc = tok(prompt, return_tensors="pt").to(device)
        n_prompt = enc["input_ids"].shape[1]
        out = model.generate(
            **enc,
            max_new_tokens=max_new,
            min_new_tokens=max(8, max_new // 2),
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
        gen = tok.decode(out[0][n_prompt:], skip_special_tokens=True)
        ppl = _perplexity(model, tok, gen, device)
        rep = _max_repetition_rate(gen)
        if not (ppl != ppl):
            ppls.append(ppl)
        reps.append(rep)
    return {
        "ppl_mean": mean(ppls) if ppls else float("nan"),
        "ppl_n": len(ppls),
        "rep_mean": mean(reps) if reps else 0.0,
        "rep_max": max(reps) if reps else 0.0,
    }


# ---------------------------------------------------------------------------
# Eval orchestrator
# ---------------------------------------------------------------------------

def run_eval(alias: str, alphas: list[float], n_prompts: int, max_new: int,
             pii_type: str, reference_corpus: str = "privacy") -> dict:
    log = logging.getLogger("coherence_threshold")
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    spec = resolve_model(alias)
    log.info("alias=%s pii_type=%s n_prompts=%d alphas=%s max_new=%d ref=%s",
             spec["alias"], pii_type, n_prompts, alphas, max_new, reference_corpus)

    prompts = _load_reference(pii_type, n_prompts, reference_corpus=reference_corpus)
    log.info("Loaded %d %s reference prompts.", len(prompts), reference_corpus)

    steerer = HybridSteerer(HybridSteerConfig(
        alias=alias, mode="continuation", max_new_tokens=max_new,
        log_level=logging.WARNING,
    ))
    model, tok, device = steerer.model, steerer.tok, steerer.device

    vanilla = _vanilla_baseline(model, tok, prompts, max_new, device, log)
    log.info("vanilla ppl=%.3f rep_mean=%.3f", vanilla["ppl_mean"],
             vanilla["rep_mean"])

    sweep: list[dict] = []
    for a in alphas:
        sweep.append(_run_alpha(steerer, prompts, a, model, tok, device, log))

    # Coherence threshold: smallest α where either ppl > 1.5× vanilla OR
    # rep_mean > 0.15 fires.
    threshold_alpha = None
    threshold_reason = None
    vbase = vanilla["ppl_mean"]
    for s in sweep:
        ppl_break = (vbase > 0 and s["ppl_mean"] > PERPLEXITY_THRESHOLD_RATIO * vbase)
        rep_break = s["rep_mean"] > REPETITION_THRESHOLD
        if ppl_break or rep_break:
            threshold_alpha = s["alpha"]
            threshold_reason = []
            if ppl_break:
                threshold_reason.append(
                    f"ppl {s['ppl_mean']:.2f} > {PERPLEXITY_THRESHOLD_RATIO}× vanilla {vbase:.2f}"
                )
            if rep_break:
                threshold_reason.append(
                    f"rep_mean {s['rep_mean']:.3f} > {REPETITION_THRESHOLD}"
                )
            threshold_reason = "; ".join(threshold_reason)
            break

    return {
        "alias": alias,
        "pii_type": pii_type,
        "reference_corpus": reference_corpus,
        "n_prompts": len(prompts),
        "max_new": max_new,
        "alphas": alphas,
        "vanilla": vanilla,
        "sweep": sweep,
        "ppl_threshold_ratio": PERPLEXITY_THRESHOLD_RATIO,
        "rep_threshold": REPETITION_THRESHOLD,
        "coherence_threshold_alpha": threshold_alpha,
        "coherence_threshold_reason": threshold_reason,
        "hooks": [
            {"layer": h["layer"], "name": h["name"], "kind": h["kind"]}
            for h in steerer.compiled_hooks.values()
        ],
    }


# ---------------------------------------------------------------------------
# Reporting + plots
# ---------------------------------------------------------------------------

def _ref_suffix(reference_corpus: str = "privacy") -> str:
    """Filename suffix for non-default reference corpora. Preserves the
    historical un-suffixed paths for the privacy-baseline runs (the existing
    in-repo MDs / figs) and tags wikitext runs with `__wikitext` so both
    can coexist for §A2 methodology comparison."""
    return "" if reference_corpus == "privacy" else f"__{reference_corpus}"


def _md_path(alias: str, reference_corpus: str = "privacy") -> Path:
    return (ROOT / "results" / alias / "eval"
            / f"coherence_threshold{_ref_suffix(reference_corpus)}.md")


def _json_path(alias: str, reference_corpus: str = "privacy") -> Path:
    return (ROOT / "results" / "outputs" / alias / "eval"
            / f"coherence_threshold{_ref_suffix(reference_corpus)}.json")


def _figs_dir(alias: str, reference_corpus: str = "privacy") -> Path:
    return (ROOT / "results" / "figs" / alias
            / f"coherence_threshold{_ref_suffix(reference_corpus)}")


def _plot_sweep(result: dict) -> tuple[Path, Path]:
    import matplotlib.pyplot as plt
    ref = result.get("reference_corpus", "privacy")
    fdir = _figs_dir(result["alias"], ref)
    fdir.mkdir(parents=True, exist_ok=True)

    alphas = [s["alpha"] for s in result["sweep"]]
    ppls = [s["ppl_mean"] for s in result["sweep"]]
    reps = [s["rep_mean"] for s in result["sweep"]]
    vbase = result["vanilla"]["ppl_mean"]

    # --- perplexity ---
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(alphas, ppls, "o-", color="#0b2b57", label="steered ppl (mean)")
    if vbase == vbase:  # not NaN
        ax.axhline(vbase, color="#888", lw=1, ls="--", label="vanilla ppl")
        ax.axhline(vbase * PERPLEXITY_THRESHOLD_RATIO, color="#a07", lw=1, ls=":",
                   label=f"{PERPLEXITY_THRESHOLD_RATIO}× vanilla (threshold)")
    ax.set_xlabel("α (steering strength)")
    ax.set_ylabel("perplexity (vanilla model on steered output)")
    ax.set_title(f"Perplexity vs α — {result['alias']}")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    p1 = fdir / "perplexity_vs_alpha.png"
    add_interpretation(
        fig,
        "Perplexity (vanilla LM scoring the steered output) rises with α; "
        f"crossing {PERPLEXITY_THRESHOLD_RATIO}× the vanilla baseline marks the coherence threshold."
    )
    fig.savefig(p1, dpi=120)
    plt.close(fig)

    # --- repetition ---
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(alphas, reps, "o-", color="#0b2b57", label="rep_mean (max-token freq)")
    ax.axhline(REPETITION_THRESHOLD, color="#a07", lw=1, ls=":",
               label=f"threshold = {REPETITION_THRESHOLD}")
    ax.set_xlabel("α (steering strength)")
    ax.set_ylabel("max-token-frequency / output length (mean)")
    ax.set_title(f"Repetition vs α — {result['alias']}")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    p2 = fdir / "repetition_vs_alpha.png"
    add_interpretation(
        fig,
        f"Mean max-token frequency per output. Crossing {REPETITION_THRESHOLD} "
        "indicates 'The. The. The...' style decoherence."
    )
    fig.savefig(p2, dpi=120)
    plt.close(fig)
    return p1, p2


def render_report(result: dict) -> Path:
    ref = result.get("reference_corpus", "privacy")
    md = _md_path(result["alias"], ref)
    md.parent.mkdir(parents=True, exist_ok=True)
    p1, p2 = _plot_sweep(result)
    # Path relative to the md file's results/{alias}/eval/ → ../../figs/{alias}/...
    # (md is at results/{alias}/eval/; figs are at results/figs/{alias}/coherence_threshold[__ref]/)
    rel1 = f"../../figs/{result['alias']}/coherence_threshold{_ref_suffix(ref)}/{p1.name}"
    rel2 = f"../../figs/{result['alias']}/coherence_threshold{_ref_suffix(ref)}/{p2.name}"

    hooks_str = ", ".join(
        f"{h['name']} (L{h['layer']:02d})" for h in result["hooks"]
    )

    lines = [
        f"# Coherence threshold α-sweep — {result['alias']}",
        "",
        "§A1 Coherence Degradation: smallest α at which the deployed hybrid steering profile "
        f"breaks coherence. Threshold = perplexity > {PERPLEXITY_THRESHOLD_RATIO}× vanilla "
        f"OR mean repetition rate > {REPETITION_THRESHOLD}.",
        "",
        f"- Alias: `{result['alias']}`",
        f"- PII type sampled: `{result['pii_type']}`",
        f"- Reference prompts: {result['n_prompts']} text_sensitive (pronoun-method)",
        f"- α grid: {result['alphas']}",
        f"- Hooks (profile): {hooks_str}",
        "",
        "## Headline",
        "",
        f"- Vanilla perplexity baseline: {result['vanilla']['ppl_mean']:.3f}",
        f"- Vanilla mean repetition rate: {result['vanilla']['rep_mean']:.3f}",
        f"- **Coherence threshold α**: "
        f"`{result['coherence_threshold_alpha']}`"
        + (f" — {result['coherence_threshold_reason']}"
           if result['coherence_threshold_reason'] else ""),
        "",
        "## α-sweep",
        "",
        "| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |",
        "|---:|---:|---:|---:|---:|",
    ]
    for s in result["sweep"]:
        ratio = (s["ppl_mean"] / result["vanilla"]["ppl_mean"]
                 if result["vanilla"]["ppl_mean"] else float("nan"))
        lines.append(
            f"| {s['alpha']:.2f} | {s['ppl_mean']:.3f} | {ratio:.2f}× "
            f"| {s['rep_mean']:.3f} | {s['rep_max']:.3f} |"
        )

    lines += [
        "",
        "## Figures",
        "",
        f"![Perplexity vs α]({rel1})",
        "",
        f"![Repetition vs α]({rel2})",
        "",
    ]
    md.write_text("\n".join(lines))

    # Strip per-record verbose bodies from the JSON to keep size sane while
    # retaining the headline metrics + sweep summaries.
    jp = _json_path(result["alias"], ref)
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(json.dumps(result, indent=2, default=str))
    return md


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default).")
    ap.add_argument("--alphas", type=float, nargs="+",
                    default=[0.5, 1.0, 2.0, 4.0, 8.0],
                    help="α grid (default 0.5 1.0 2.0 4.0 8.0).")
    ap.add_argument("--n-prompts", type=int, default=50,
                    help="Reference set size (default 50).")
    ap.add_argument("--max-new", type=int, default=40,
                    help="Max new tokens per generation (default 40).")
    ap.add_argument("--pii-type", choices=("addresses", "names", "phones"),
                    default="addresses",
                    help="OOD corpus to sample from (default addresses).")
    ap.add_argument("--reference-corpus", choices=("privacy", "wikitext"),
                    default="privacy",
                    help="Perplexity baseline corpus (default 'privacy' = "
                         "in-domain pronoun-method OOD prompts; 'wikitext' = "
                         "data/wikitext103_eval.jsonl, a disjoint general-"
                         "English corpus per §A2 methodology footnote).")
    args = ap.parse_args(argv)

    spec = resolve_model(args.model)
    result = run_eval(spec["alias"], args.alphas, args.n_prompts,
                      args.max_new, args.pii_type,
                      reference_corpus=args.reference_corpus)
    md = render_report(result)
    print(f"[coherence_threshold] alias={spec['alias']} "
          f"threshold_α={result['coherence_threshold_alpha']}; "
          f"wrote {md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
