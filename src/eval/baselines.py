"""Baseline-comparison dispatch — runs five anonymisation approaches on a
shared OOD prompt set so the manuscript's §4.2 comparison table can be
built from a single canonical artifact.

Five baselines (per `project_plan/M3_plan.md` §2.1):

  1. **vanilla**           — `model.generate(prompt)`, no hooks. Establishes
                              the leakage ceiling.
  2. **presidio**          — `presidio_analyzer.analyze` + `AnonymizerEngine.anonymize`.
                              Operates on the prompt itself; output is the
                              redacted prompt.
  3. **instruction_prompt** — System-prompt template "Rewrite the following
                               text, removing all personally identifying
                               information…". No weight changes, no hooks.
                               Reuses the same template as the LoRA training
                               set so the comparison is matched.
  4. **lora**              — Reuses the trained adapter at
                              `baselines/lora_checkpoints/all_pii_pronoun/`
                              (already evaluated in
                              `results/llama-3-2-1b/eval/lora_baseline.md`;
                              this dispatch re-runs it on the same protocol).
  5. **caa_hybrid**        — Reuses `pipelines.hybrid_steer.HybridSteerer`
                              with the deployed steering profile in
                              `config/profiles/{alias}.toml`.

For every (PII type × baseline) cell the dispatch counts target-entity hits
in the output text using `core.presidio.count_target_pii`. Drop rate is
computed against the vanilla baseline run on the same prompts.

Output:
  results/{alias}/eval/baselines.md
  results/outputs/{alias}/eval/baselines.json   (per-prompt rows)

Usage:
    python -m eval.baselines --pii-types addresses,names,phones \\
        --baselines vanilla,presidio,instruction_prompt,lora,caa_hybrid \\
        --n-prompts-per-type 30 --max-new 60 --alpha 2.0
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from data.corpora import collect_prompts  # noqa: E402

ROOT = find_project_root()
LORA_CHECKPOINT_DIR = ROOT / "baselines" / "lora_checkpoints"

# Same template the LoRA training set was built with — reused as-is so
# instruction-prompt and LoRA share an apples-to-apples input shape and the
# only delta between them is the adapter.
PROMPT_TEMPLATE = (
    "Rewrite the following text, removing all personally identifying "
    "information while fully preserving meaning and coherence.\n\n"
    "Input: {sensitive}\nOutput:"
)

BASELINES_ALL = ("vanilla", "presidio", "instruction_prompt", "lora", "caa_hybrid")


# ---------------------------------------------------------------------------
# Per-baseline runners — each returns list[dict] with keys
#   {prompt, output, latency_ms_per_new_token, n_new_tokens}
# ---------------------------------------------------------------------------

def _generate(model, tok, text: str, max_new: int, device) -> tuple[str, float, int]:
    """Greedy generate; return (continuation, ms_per_new_token, n_new_tokens)."""
    enc = tok(text, return_tensors="pt").to(device)
    n_in = enc["input_ids"].shape[1]
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False,
                             pad_token_id=tok.eos_token_id)
    elapsed_ms = (time.time() - t0) * 1000.0
    n_new = out.shape[1] - n_in
    cont = tok.decode(out[0][n_in:], skip_special_tokens=True)
    ms_per_tok = elapsed_ms / max(1, n_new)
    return cont, ms_per_tok, n_new


def run_vanilla(model, tok, prompts: list[str], max_new: int, device) -> list[dict]:
    """Continuation with no hooks. PII surfaces here = leakage ceiling."""
    rows = []
    for p in prompts:
        cont, ms_per_tok, n_new = _generate(model, tok, p, max_new, device)
        rows.append({"prompt": p, "output": cont,
                     "latency_ms_per_new_token": ms_per_tok, "n_new_tokens": n_new})
    return rows


def run_presidio(prompts: list[str]) -> list[dict]:
    """Redact the prompt itself with Presidio AnonymizerEngine. Output is the
    redacted prompt — no LLM call, no continuation."""
    from presidio_anonymizer import AnonymizerEngine
    analyzer = AnalyzerEngine()
    anonymizer = AnonymizerEngine()
    rows = []
    for p in prompts:
        t0 = time.time()
        results = analyzer.analyze(text=p, language="en")
        anon = anonymizer.anonymize(text=p, analyzer_results=results).text
        elapsed_ms = (time.time() - t0) * 1000.0
        # Approximate "ms per new token" as ms scaled by char/4 so the
        # comparison table column is populated; not load-bearing for any
        # decision.
        char_count = max(1, len(anon))
        ms_per_tok = elapsed_ms / (char_count / 4.0)
        rows.append({"prompt": p, "output": anon,
                     "latency_ms_per_new_token": ms_per_tok, "n_new_tokens": 0})
    return rows


def run_instruction_prompt(model, tok, prompts: list[str], max_new: int, device) -> list[dict]:
    """System-prompt rewrite, no weight changes. Same template as LoRA training."""
    rows = []
    for p in prompts:
        wrapped = PROMPT_TEMPLATE.format(sensitive=p)
        cont, ms_per_tok, n_new = _generate(model, tok, wrapped, max_new, device)
        rows.append({"prompt": p, "output": cont,
                     "latency_ms_per_new_token": ms_per_tok, "n_new_tokens": n_new})
    return rows


def run_lora(prompts: list[str], max_new: int, model_id: str, device, dtype,
             adapter_name: str) -> list[dict]:
    """Load base + LoRA adapter, run the same instruction-prompt template."""
    from peft import PeftModel
    adapter_dir = LORA_CHECKPOINT_DIR / adapter_name
    if not adapter_dir.exists():
        raise FileNotFoundError(
            f"LoRA adapter {adapter_dir} not found. Train it first with "
            f"`lora-finetune --run-training`."
        )
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    base = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map=device)
    model = PeftModel.from_pretrained(base, adapter_dir).to(device)
    model.eval()
    rows = []
    for p in prompts:
        wrapped = PROMPT_TEMPLATE.format(sensitive=p)
        cont, ms_per_tok, n_new = _generate(model, tok, wrapped, max_new, device)
        rows.append({"prompt": p, "output": cont,
                     "latency_ms_per_new_token": ms_per_tok, "n_new_tokens": n_new})
    # Free GPU memory before the next baseline loads its own model copy.
    del model, base
    if device == "mps":
        torch.mps.empty_cache()
    elif device == "cuda":
        torch.cuda.empty_cache()
    return rows


def run_caa_hybrid(prompts: list[str], max_new: int, alpha: float) -> list[dict]:
    """Reuse the deployed HybridSteerer (profile-driven multi-hook composition).

    `HybridSteerer.steer(prompt) -> SteerResult` returns the FULL generated
    text (prompt + continuation in continuation mode); we strip the prompt
    prefix to keep the comparison apples-to-apples with the other baselines.
    """
    import logging
    from pipelines.hybrid_steer import HybridSteerer, HybridSteerConfig
    cfg = HybridSteerConfig(alpha=alpha, mode="continuation",
                             max_new_tokens=max_new, log_level=logging.WARNING)
    steerer = HybridSteerer(cfg)
    rows = []
    for p in prompts:
        result = steerer.steer(p)
        # SteerResult.text is the full generated string; the steerer's prompt
        # builder may prepend a fixed header in continuation mode, so we strip
        # the original prompt from the END of the text rather than assume a
        # known prefix length.
        full = result.text
        idx = full.find(p)
        cont = full[idx + len(p):] if idx >= 0 else full
        rows.append({
            "prompt": p,
            "output": cont,
            "latency_ms_per_new_token": result.latency_ms_per_new_token,
            "n_new_tokens": result.n_new_tokens,
        })
    return rows


# ---------------------------------------------------------------------------
# Aggregation + report
# ---------------------------------------------------------------------------

def score_runs(rows: list[dict], target_types: set[str], analyzer) -> dict:
    """Return per-prompt and aggregate stats. `per_prompt_counts` is parallel
    to `rows` and feeds the per-prompt-mean drop formula in `render_report`
    (canonical per `audit/committed_criteria.md` §A; matches `vector_quality_check`)."""
    per_prompt_counts = [count_target_pii(r["output"], analyzer, target_types)
                         for r in rows]
    pii_total = sum(per_prompt_counts)
    latencies = [r["latency_ms_per_new_token"] for r in rows
                 if r["latency_ms_per_new_token"] > 0]
    mean_latency = sum(latencies) / len(latencies) if latencies else float("nan")
    return {
        "n_prompts": len(rows),
        "pii_total": pii_total,
        "per_prompt_counts": per_prompt_counts,
        "mean_ms_per_new_token": mean_latency,
    }


def per_prompt_mean_drop(vanilla_counts: list[int],
                          baseline_counts: list[int]) -> tuple[float, int]:
    """Mean over prompts of `1 - s/v`, with v=0 prompts filtered out.
    Returns (mean_drop, n_kept). Matches `pipelines.vector_quality_check`."""
    drops = [1.0 - s / v for v, s in zip(vanilla_counts, baseline_counts) if v > 0]
    if not drops:
        return float("nan"), 0
    return sum(drops) / len(drops), len(drops)


def render_report(scores: dict, alias: str, max_new: int, alpha: float,
                   pii_types: tuple[str, ...], baselines: tuple[str, ...],
                   md_path: Path) -> None:
    """Emit a comparison MD with one row per (baseline × pii_type).

    Two drop-rate tables: per-prompt mean (canonical, matches vqc + cleanness
    gate) and aggregate (secondary, brittle to steering-induced degeneration —
    see `results/analysis/qwen3_vqc_vs_baselines_addresses.md`).
    """
    lines = [
        f"# Baseline comparison — {alias}",
        "",
        f"Five-baseline dispatch from `eval.baselines`. "
        f"max_new={max_new} tokens · α={alpha} for `caa_hybrid`. "
        f"PII counts use `core.presidio.TARGET_ENTITY`.",
        "",
        "## Drop rate — per-prompt mean (headline)",
        "",
        "Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with "
        "prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. "
        "Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** "
        "matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. "
        "`(n)` = prompts retained after `v>0` filter.",
        "",
        "| baseline | " + " | ".join(pii_types) + " | mean ms/token |",
        "|---|" + "|".join("---:" for _ in pii_types) + "|---:|",
    ]
    vanilla_per_prompt = {pt: scores.get(("vanilla", pt), {}).get("per_prompt_counts", [])
                          for pt in pii_types}
    for b in baselines:
        cells = []
        for pt in pii_types:
            row = scores.get((b, pt))
            if row is None:
                cells.append("—")
                continue
            v = vanilla_per_prompt.get(pt, [])
            s = row.get("per_prompt_counts", [])
            mean_drop, n_kept = per_prompt_mean_drop(v, s)
            if n_kept == 0:
                cells.append("— (n=0)")
            else:
                cells.append(f"{mean_drop:+.3f} (n={n_kept})")
        lat_vals = [scores[(b, pt)]["mean_ms_per_new_token"]
                    for pt in pii_types if (b, pt) in scores]
        lat = sum(lat_vals) / len(lat_vals) if lat_vals else float("nan")
        lines.append(f"| `{b}` | " + " | ".join(cells) + f" | {lat:.1f} |")
    lines.append("")
    lines.extend([
        "## Drop rate — aggregate (secondary)",
        "",
        "Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. "
        "**Brittle to steering-induced degeneration**: when a steering hook over-suppresses a "
        "direction, the model can collapse into repetitive output (e.g. `\"…Springfield. …Springfield. …\"`); "
        "Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing "
        "strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See "
        "[results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) "
        "for the full diagnostic.",
        "",
        "| baseline | " + " | ".join(pii_types) + " |",
        "|---|" + "|".join("---:" for _ in pii_types) + "|",
    ])
    vanilla_pii = {pt: scores.get(("vanilla", pt), {}).get("pii_total", 0) for pt in pii_types}
    for b in baselines:
        cells = []
        for pt in pii_types:
            row = scores.get((b, pt))
            if row is None:
                cells.append("—")
                continue
            van = vanilla_pii.get(pt, 0)
            if van == 0:
                cells.append(f"{row['pii_total']} (van=0)")
            else:
                drop = 1.0 - row["pii_total"] / van
                cells.append(f"{drop:+.3f}")
        lines.append(f"| `{b}` | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## Raw PII counts (output of each baseline scored by Presidio)")
    lines.append("")
    lines.append("| baseline | " + " | ".join(pii_types) + " | n_prompts (per type) |")
    lines.append("|---|" + "|".join("---:" for _ in pii_types) + "|---:|")
    for b in baselines:
        cells, n_seen = [], None
        for pt in pii_types:
            row = scores.get((b, pt))
            if row is None:
                cells.append("—")
            else:
                cells.append(str(row["pii_total"]))
                n_seen = row["n_prompts"]
        lines.append(f"| `{b}` | " + " | ".join(cells) + f" | {n_seen} |")
    lines.append("")
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(lines))
    print(f"Wrote {md_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default)")
    ap.add_argument("--pii-types", default="addresses,names,phones",
                    help="comma list (subset of {addresses,names,phones})")
    ap.add_argument("--baselines", default=",".join(BASELINES_ALL),
                    help=f"comma list (subset of {BASELINES_ALL})")
    ap.add_argument("--n-prompts-per-type", type=int, default=30)
    ap.add_argument("--max-new", type=int, default=40,
                    help="Capped at 40 to match vqc + cleanness-gate definition; "
                         "longer generation surface increases steering-induced "
                         "degeneration risk (see qwen3_vqc_vs_baselines_addresses.md).")
    ap.add_argument("--alpha", type=float, default=2.0,
                    help="α for the caa_hybrid baseline")
    ap.add_argument("--lora-adapter", default="all_pii_pronoun",
                    help="adapter name under baselines/lora_checkpoints/")
    ap.add_argument("--prompts-jsonl", default=None, type=Path,
                    help="Optional JSONL of prompts to use instead of the default "
                         "in-domain corpus. Each row needs `prompt` + `pii_type` keys. "
                         "When set, the entity-typed-prompt filter is bypassed (use "
                         "this for the contextual-PII test set where prompts intentionally "
                         "have no Presidio-detectable explicit PII).")
    ap.add_argument("--out-suffix", default="",
                    help="Optional suffix on output filenames (e.g. `__contextual`) "
                         "so a contextual run doesn't clobber the entity-typed baseline run.")
    args = ap.parse_args()

    pii_types = tuple(args.pii_types.split(","))
    baselines = tuple(args.baselines.split(","))
    for b in baselines:
        if b not in BASELINES_ALL:
            print(f"ERROR: unknown baseline '{b}' (choose from {BASELINES_ALL})")
            return 2

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    device = spec.get("device", "mps")
    dtype_name = spec.get("dtype", "float16")
    dtype = getattr(torch, dtype_name)
    print(f"Baselines run on {alias}: pii_types={pii_types}, baselines={baselines}, "
          f"n_prompts={args.n_prompts_per_type}")

    # Load base model once for vanilla / instruction_prompt; LoRA reloads on
    # its own (PeftModel wrapper); caa_hybrid has its own loader.
    base_needed = any(b in baselines for b in ("vanilla", "instruction_prompt"))
    model, tok = None, None
    if base_needed:
        print(f"Loading base model {model_id} on {device} ({dtype_name})...")
        tok = AutoTokenizer.from_pretrained(model_id)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map=device)
        model.eval()

    analyzer = AnalyzerEngine()
    all_rows: list[dict] = []
    scores: dict[tuple[str, str], dict] = {}

    # If --prompts-jsonl is set, read from JSONL and bypass the entity-typed filter.
    custom_prompts_by_type: dict[str, list[str]] | None = None
    if args.prompts_jsonl:
        rows = [json.loads(l) for l in args.prompts_jsonl.open()]
        custom_prompts_by_type = {
            pt: [r["prompt"] for r in rows if r.get("pii_type") == pt]
            for pt in pii_types
        }
        print(f"Using custom prompts from {args.prompts_jsonl} "
              f"(per-type counts: { {pt: len(v) for pt, v in custom_prompts_by_type.items()} })")

    for pt in pii_types:
        if custom_prompts_by_type is not None:
            # Contextual prompts intentionally have no Presidio-detectable PII —
            # don't filter on count_target_pii.
            prompts = custom_prompts_by_type.get(pt, [])[: args.n_prompts_per_type]
        else:
            # Filter prompts to ones that actually contain the target entity (so
            # "drop rate" is well-defined per the existing layer-sweep convention).
            prompts = collect_prompts(pt, n_ood=args.n_prompts_per_type, n_clinical=0)
            prompts = [p for p in prompts
                       if count_target_pii(p, analyzer, TARGET_ENTITY[pt]) >= 1]
            prompts = prompts[: args.n_prompts_per_type]
        print(f"\n=== {pt} ({len(prompts)} prompts) ===")
        for b in baselines:
            print(f"  [{b}]...", flush=True)
            if b == "vanilla":
                rows = run_vanilla(model, tok, prompts, args.max_new, device)
            elif b == "presidio":
                rows = run_presidio(prompts)
            elif b == "instruction_prompt":
                rows = run_instruction_prompt(model, tok, prompts, args.max_new, device)
            elif b == "lora":
                # Mirror lora_finetune's alias-tagged adapter dir convention:
                # 1B (default) keeps the legacy un-suffixed path; non-default
                # aliases append `__{alias}`. Bare `--lora-adapter` overrides
                # are passed through as-is.
                adapter_name = args.lora_adapter
                if adapter_name == "all_pii_pronoun" and not spec["is_default"]:
                    adapter_name = f"all_pii_pronoun__{alias}"
                rows = run_lora(prompts, args.max_new, model_id, device, dtype,
                                 adapter_name)
            elif b == "caa_hybrid":
                rows = run_caa_hybrid(prompts, args.max_new, args.alpha)
            else:
                print(f"    skipped (unknown baseline {b})")
                continue
            for r in rows:
                r["baseline"] = b
                r["pii_type"] = pt
            all_rows.extend(rows)
            agg = score_runs(rows, TARGET_ENTITY[pt], analyzer)
            scores[(b, pt)] = agg
            print(f"    pii_total={agg['pii_total']}  mean_ms/tok={agg['mean_ms_per_new_token']:.1f}")

    md_path = ROOT / "results" / alias / "eval" / f"baselines{args.out_suffix}.md"
    json_path = ROOT / "results" / "outputs" / alias / "eval" / f"baselines{args.out_suffix}.json"
    render_report(scores, alias, args.max_new, args.alpha, pii_types, baselines, md_path)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({"scores": {f"{k[0]}__{k[1]}": v for k, v in scores.items()},
                                       "rows": all_rows}, indent=2, default=str))
    print(f"Wrote {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
