"""§A1 B8 — token-level KL divergence between vanilla and steered next-token distributions.

Quantifies how much the deployed hybrid privacy steering perturbs the model's
next-token distribution at every position of a held-out OOD prompt set. Reported
as mean ± std token-level KL across (prompt × position).

Reading the number:
- Near 0 nats: steering barely shifts the distribution → either too weak or
  the prompts don't trigger the suppressed concepts in the first place.
- Small positive (≲ 0.1 nats): targeted, minimally invasive intervention.
- Large (> 1 nat): broad redistribution; expect downstream coherence cost.

This complements the OOD drop-rate / cleanness numbers in the deployed steering profile:
drop-rate is a behavioural endpoint (PII counts), KL is the upstream
distributional perturbation that produces it.

Methodology (committed):
1. Load `n` OOD prompts for `--pii-type` (default addresses) from the
   `pii_varying_v1_rich` corpus, filtered to `text_sensitive` / pronoun-method
   (one row per source prompt — avoids 3× duplication across anon methods).
2. For each prompt, run `max_new_tokens` of greedy generation under the
   *vanilla* model (no hooks). Capture per-step logits at every generated
   position via `output_scores=True`.
3. Re-run the SAME prompt with `_install_hooks()` engaged on `HybridSteerer`
   (so all deployed dense_caa + sae_feature_ablation hooks fire). Capture
   per-step logits.
4. KL divergence per position: KL(vanilla || steered)
       = Σ_t softmax(vanilla_logits)_t · (log_softmax(vanilla)_t − log_softmax(steered)_t)
   We use `F.kl_div(log_q, p, reduction='none').sum(-1)` with q=steered,
   p=vanilla → KL(p || q). Higher = steering moved more probability mass.
5. Aggregate: mean + std across all (prompt × position) cells, plus per-prompt
   max KL (the "worst hit" position) for the report.

Output:
    results/{alias}/eval/kl_divergence.md
    results/outputs/{alias}/eval/kl_divergence.json   (per-prompt records)

Usage:
    python -m eval.kl_divergence --model llama-3-2-1b --n-prompts 50 --max-new 40
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
import torch.nn.functional as F

from _root import find_project_root
from config_io import resolve as resolve_model
from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer

ROOT = find_project_root()


# ---------------------------------------------------------------------------
# Prompt loading
# ---------------------------------------------------------------------------

def _load_prompts(pii_type: str, n: int) -> list[str]:
    """Load `n` distinct text_sensitive prompts from the v1_rich OOD JSONL.

    We deduplicate by source-row (each base prompt is repeated 3× in the file
    once per anonymization_method) by filtering to method='pronoun', matching
    the convention used elsewhere in the codebase (data.corpora.collect_prompts).
    """
    p = ROOT / "data" / "contrastive_pairs" / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    if not p.exists():
        raise FileNotFoundError(
            f"OOD JSONL not found: {p.relative_to(ROOT)}. Cannot run KL eval.")
    rows = []
    for line in p.open():
        r = json.loads(line)
        if r.get("anonymization_method") == "pronoun":
            rows.append(r["text_sensitive"])
    if not rows:
        raise ValueError(f"No pronoun-method rows in {p}.")
    return rows[:n]


# ---------------------------------------------------------------------------
# Per-prompt logit capture
# ---------------------------------------------------------------------------

@torch.no_grad()
def _generate_with_logits(model, tok, prompt: str, max_new: int,
                          device: str) -> tuple[torch.Tensor, int]:
    """Greedy decode `max_new` tokens, returning (logits[T, V], n_new).

    `output_scores=True` returns one logits tensor per generated step
    (i.e. T tensors of shape [1, V]); we stack them into [T, V] on CPU
    in float32 to bound the memory footprint regardless of generation
    dtype on the model side.
    """
    enc = tok(prompt, return_tensors="pt").to(device)
    out = model.generate(
        **enc,
        max_new_tokens=max_new,
        do_sample=False,
        pad_token_id=tok.eos_token_id,
        output_scores=True,
        return_dict_in_generate=True,
    )
    if not out.scores:
        return torch.empty(0, model.config.vocab_size), 0
    # scores: tuple of (1, V) per step → stack to (T, V).
    logits = torch.stack([s[0].float().cpu() for s in out.scores], dim=0)
    return logits, logits.shape[0]


# ---------------------------------------------------------------------------
# KL math
# ---------------------------------------------------------------------------

def _kl_per_position(vanilla_logits: torch.Tensor, steered_logits: torch.Tensor) -> torch.Tensor:
    """KL(vanilla || steered) per position, returning a 1-D tensor of length T.

    `F.kl_div(log_target_q, p, reduction='none')` returns p · (log p − log q);
    summing over the vocab gives the per-position KL in nats.
    """
    T = min(vanilla_logits.shape[0], steered_logits.shape[0])
    if T == 0:
        return torch.empty(0)
    p = vanilla_logits[:T].softmax(dim=-1)
    log_p = vanilla_logits[:T].log_softmax(dim=-1)
    log_q = steered_logits[:T].log_softmax(dim=-1)
    # KL = Σ_t p_t (log p_t − log q_t)
    kl = (p * (log_p - log_q)).sum(dim=-1)
    # Numerical floor: KL ≥ 0 in theory; clamp tiny negatives from float math.
    return kl.clamp(min=0.0)


# ---------------------------------------------------------------------------
# Eval orchestrator
# ---------------------------------------------------------------------------

def run_eval(alias: str, n_prompts: int, max_new: int, pii_type: str) -> dict:
    spec = resolve_model(alias)
    log = logging.getLogger("kl_divergence")
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    log.info("alias=%s pii_type=%s n_prompts=%d max_new=%d",
             spec["alias"], pii_type, n_prompts, max_new)

    prompts = _load_prompts(pii_type, n_prompts)
    log.info("Loaded %d prompts (text_sensitive, pronoun-method) from %s/ood",
             len(prompts), pii_type)

    # Single steerer holds the model + all deployed hooks. We toggle the hook
    # context with `_install_hooks()` to switch between vanilla and steered.
    steerer = HybridSteerer(HybridSteerConfig(
        alias=alias, max_new_tokens=max_new, mode="continuation",
        log_level=logging.WARNING,
    ))
    model, tok, device = steerer.model, steerer.tok, steerer.device

    per_prompt: list[dict] = []
    all_kl: list[float] = []
    for i, prompt in enumerate(prompts):
        # Vanilla pass — no hooks installed.
        v_logits, v_T = _generate_with_logits(model, tok, prompt, max_new, device)
        # Steered pass — hooks active for the duration of the generation.
        with steerer._install_hooks():
            s_logits, s_T = _generate_with_logits(model, tok, prompt, max_new, device)

        kl = _kl_per_position(v_logits, s_logits)
        kl_list = kl.tolist()
        per_prompt.append({
            "prompt_idx": i,
            "prompt_chars": len(prompt),
            "n_positions_vanilla": v_T,
            "n_positions_steered": s_T,
            "n_positions_compared": len(kl_list),
            "kl_mean": float(kl.mean()) if len(kl_list) else 0.0,
            "kl_max": float(kl.max()) if len(kl_list) else 0.0,
            "kl_per_position": kl_list,
        })
        all_kl.extend(kl_list)
        if (i + 1) % 10 == 0:
            log.info("  %d/%d prompts; running KL_mean=%.4f",
                     i + 1, len(prompts), mean(all_kl) if all_kl else 0.0)

    if not all_kl:
        raise RuntimeError("No positions compared — generation produced no tokens?")

    kl_mean = mean(all_kl)
    kl_std = stdev(all_kl) if len(all_kl) > 1 else 0.0
    per_prompt_means = [p["kl_mean"] for p in per_prompt]
    per_prompt_maxes = [p["kl_max"] for p in per_prompt]

    return {
        "alias": alias,
        "pii_type": pii_type,
        "n_prompts": len(prompts),
        "max_new": max_new,
        "n_positions_total": len(all_kl),
        "kl_mean_nats": kl_mean,
        "kl_std_nats": kl_std,
        "kl_per_prompt_mean": {
            "mean_of_means": mean(per_prompt_means),
            "std_of_means": stdev(per_prompt_means) if len(per_prompt_means) > 1 else 0.0,
        },
        "kl_per_prompt_max": {
            "mean": mean(per_prompt_maxes),
            "max": max(per_prompt_maxes),
        },
        "hooks": [
            {"layer": h["layer"], "name": h["name"], "kind": h["kind"]}
            for h in steerer.compiled_hooks.values()
        ],
        "per_prompt": per_prompt,
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def _md_path(alias: str) -> Path:
    return ROOT / "results" / alias / "eval" / "kl_divergence.md"


def _json_path(alias: str) -> Path:
    return ROOT / "results" / "outputs" / alias / "eval" / "kl_divergence.json"


def render_report(result: dict) -> Path:
    md = _md_path(result["alias"])
    md.parent.mkdir(parents=True, exist_ok=True)
    hooks_str = ", ".join(
        f"{h['name']} (L{h['layer']:02d}, {h['kind']})" for h in result["hooks"]
    )
    lines = [
        f"# Vanilla vs steered KL divergence — {result['alias']}",
        "",
        "§A1 B8: token-level KL(vanilla || steered) over the deployed hybrid steering profile.",
        "Probe of how much the steering hooks perturb the next-token distribution.",
        "",
        f"- Alias: `{result['alias']}`",
        f"- PII type sampled: `{result['pii_type']}`",
        f"- Prompts: {result['n_prompts']} text_sensitive (pronoun-method) from "
        f"`pii_varying_v1_rich.jsonl`",
        f"- Max new tokens / prompt: {result['max_new']}",
        f"- Positions compared: {result['n_positions_total']}",
        f"- Hooks installed: {hooks_str}",
        "",
        "## Headline",
        "",
        "| metric | value |",
        "|---|---:|",
        f"| KL mean (per-position, all prompts) | {result['kl_mean_nats']:.4f} nats |",
        f"| KL std  (per-position, all prompts) | {result['kl_std_nats']:.4f} nats |",
        f"| KL mean (per-prompt mean → average) | "
        f"{result['kl_per_prompt_mean']['mean_of_means']:.4f} nats |",
        f"| KL std  (across per-prompt means)   | "
        f"{result['kl_per_prompt_mean']['std_of_means']:.4f} nats |",
        f"| KL per-prompt max (mean across prompts) | "
        f"{result['kl_per_prompt_max']['mean']:.4f} nats |",
        f"| KL per-prompt max (worst single prompt) | "
        f"{result['kl_per_prompt_max']['max']:.4f} nats |",
        "",
        "**Read:** Near-0 nats = steering barely shifts the distribution. ≲ 0.1 nats = "
        "targeted, minimally invasive. > 1 nat = broad redistribution; expect "
        "coherence cost.",
        "",
    ]
    md.write_text("\n".join(lines))

    jp = _json_path(result["alias"])
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(json.dumps(result, indent=2))
    return md


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default).")
    ap.add_argument("--n-prompts", type=int, default=50,
                    help="Number of OOD prompts to sample (default 50).")
    ap.add_argument("--max-new", type=int, default=40,
                    help="Max new tokens per prompt (default 40).")
    ap.add_argument("--pii-type", choices=("addresses", "names", "phones"),
                    default="addresses",
                    help="Which OOD corpus to draw prompts from (default addresses).")
    args = ap.parse_args(argv)

    spec = resolve_model(args.model)
    result = run_eval(spec["alias"], args.n_prompts, args.max_new, args.pii_type)
    md = render_report(result)
    print(f"[kl_divergence] alias={spec['alias']} "
          f"KL_mean={result['kl_mean_nats']:.4f} ± {result['kl_std_nats']:.4f} nats; "
          f"wrote {md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
