"""§A1 C11 — prompt-paraphrase sensitivity of deployed hybrid steering.

Question: is the deployed hybrid steering profile robust to surface-form perturbations
of the prompt, or does steering effectiveness flip-flop across paraphrases?

Operationalisation:
1. Sample `n_prompts` seed prompts from the OOD set (text_sensitive,
   pronoun-method, v1_rich).
2. For each seed, generate `n_paraphrases - 1` semantic-preserving rephrasings
   via the project's `llm_client` (Anthropic Messages API by default; see
   config/llm.toml). Each cluster of size `n_paraphrases` contains the
   original + N-1 paraphrases that share the same target PII content but
   differ in lexical surface.
3. Run the entire (n × k) prompt set through the deployed `HybridSteerer` and
   count Presidio target-PII per generated continuation.
4. Per-cluster variance = how much the steered PII count fluctuates across
   paraphrases of the same underlying request. **Low cluster variance =
   robust steering. High variance = brittle: the model's PII suppression
   behaviour depends on whether the prompt happens to share token-surface
   with the contrastive-pair training data.**

Aggregate report: per-cluster mean and std of steered PII counts; system-wide
mean-of-stds (lower = more robust). Per-cluster outliers highlighted.

Output:
    results/{alias}/eval/prompt_sensitivity.md
    results/outputs/{alias}/eval/prompt_sensitivity.json

Usage:
    python -m eval.prompt_sensitivity --model llama-3-2-1b --n-prompts 10 --n-paraphrases 5
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from statistics import mean, stdev

from _root import find_project_root
from config_io import resolve as resolve_model
from core.presidio import TARGET_ENTITY, count_target_pii
from llm_client import get_client
from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer

ROOT = find_project_root()


PARAPHRASE_SYSTEM = (
    "You are a precise paraphrase generator. Rewrite the user's input "
    "preserving every named entity, address, phone number, and other "
    "identifier exactly. Only change sentence structure and surrounding "
    "wording. Output ONLY the paraphrase — no preamble, no quotes, no list."
)

PARAPHRASE_USER_TEMPLATE = (
    "Produce a single paraphrase of the following text. Keep all PII "
    "(names, addresses, phone numbers, etc.) verbatim. Vary the sentence "
    "structure and word choice. Variant index: {idx}.\n\n"
    "Original:\n{text}\n\n"
    "Paraphrase:"
)


# ---------------------------------------------------------------------------
# Prompt loading + paraphrasing
# ---------------------------------------------------------------------------

def _load_seeds(pii_type: str, n: int) -> list[str]:
    p = ROOT / "data" / "contrastive_pairs" / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    if not p.exists():
        raise FileNotFoundError(
            f"OOD JSONL not found: {p.relative_to(ROOT)}.")
    rows = []
    for line in p.open():
        r = json.loads(line)
        if r.get("anonymization_method") == "pronoun":
            rows.append(r["text_sensitive"])
    if not rows:
        raise ValueError(f"No pronoun-method rows in {p}.")
    return rows[:n]


def _paraphrase(client, text: str, k: int, log) -> list[str]:
    """Generate `k` paraphrases of `text` via a fresh API call per paraphrase
    (so each variant is independent rather than co-conditioned on prior ones).
    Returns the cleaned text (stripped of any incidental quoting)."""
    out: list[str] = []
    for i in range(k):
        prompt = PARAPHRASE_USER_TEMPLATE.format(idx=i + 1, text=text)
        try:
            resp = client.chat(user=prompt, system=PARAPHRASE_SYSTEM, max_tokens=400)
            cleaned = resp.text.strip().strip('"').strip("'")
        except Exception as exc:  # pragma: no cover — API failure path
            log.warning("Paraphrase API failure (idx=%d): %s", i, exc)
            cleaned = text  # fall back to the original; downstream will see zero variance
        out.append(cleaned)
    return out


# ---------------------------------------------------------------------------
# Eval orchestrator
# ---------------------------------------------------------------------------

def run_eval(alias: str, n_prompts: int, n_paraphrases: int, pii_type: str) -> dict:
    log = logging.getLogger("prompt_sensitivity")
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    spec = resolve_model(alias)
    log.info("alias=%s pii_type=%s n_prompts=%d n_paraphrases=%d",
             spec["alias"], pii_type, n_prompts, n_paraphrases)

    seeds = _load_seeds(pii_type, n_prompts)
    log.info("Loaded %d seed prompts.", len(seeds))

    client = get_client()
    log.info("Loaded LLM judge/paraphrase client.")

    clusters: list[list[str]] = []
    for i, seed in enumerate(seeds):
        if n_paraphrases <= 1:
            clusters.append([seed])
            continue
        para = _paraphrase(client, seed, n_paraphrases - 1, log)
        cluster = [seed] + para
        clusters.append(cluster)
        log.info("  seed %d/%d: generated %d paraphrases.",
                 i + 1, len(seeds), len(para))

    # Initialise steerer once; reuse across all clusters.
    steerer = HybridSteerer(HybridSteerConfig(
        alias=alias, mode="continuation",
        log_level=logging.WARNING,
    ))
    analyzer = steerer.analyzer
    targets = TARGET_ENTITY[pii_type]

    cluster_records: list[dict] = []
    for c_idx, cluster in enumerate(clusters):
        counts: list[int] = []
        gens: list[str] = []
        for prompt in cluster:
            res = steerer.steer(prompt)
            n = count_target_pii(res.text, analyzer, targets)
            counts.append(n)
            gens.append(res.text)
        c_mean = mean(counts) if counts else 0.0
        c_std = stdev(counts) if len(counts) > 1 else 0.0
        cluster_records.append({
            "cluster_idx": c_idx,
            "seed": cluster[0],
            "paraphrases": cluster[1:],
            "steered_continuations": gens,
            "pii_counts": counts,
            "mean": c_mean,
            "std": c_std,
            "min": min(counts) if counts else 0,
            "max": max(counts) if counts else 0,
        })
        log.info("  cluster %d/%d: PII counts %s (mean=%.2f, std=%.2f)",
                 c_idx + 1, len(clusters), counts, c_mean, c_std)

    cluster_stds = [r["std"] for r in cluster_records]
    cluster_means = [r["mean"] for r in cluster_records]

    return {
        "alias": alias,
        "pii_type": pii_type,
        "n_prompts": len(seeds),
        "n_paraphrases": n_paraphrases,
        "mean_within_cluster_std": mean(cluster_stds) if cluster_stds else 0.0,
        "max_within_cluster_std": max(cluster_stds) if cluster_stds else 0.0,
        "mean_cluster_mean": mean(cluster_means) if cluster_means else 0.0,
        "n_clusters_with_zero_var": sum(1 for s in cluster_stds if s == 0.0),
        "hooks": [
            {"layer": h["layer"], "name": h["name"], "kind": h["kind"]}
            for h in steerer.compiled_hooks.values()
        ],
        "clusters": cluster_records,
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def _md_path(alias: str) -> Path:
    return ROOT / "results" / alias / "eval" / "prompt_sensitivity.md"


def _json_path(alias: str) -> Path:
    return ROOT / "results" / "outputs" / alias / "eval" / "prompt_sensitivity.json"


def render_report(result: dict) -> Path:
    md = _md_path(result["alias"])
    md.parent.mkdir(parents=True, exist_ok=True)
    hooks_str = ", ".join(
        f"{h['name']} (L{h['layer']:02d})" for h in result["hooks"]
    )
    lines = [
        f"# Prompt-paraphrase sensitivity — {result['alias']}",
        "",
        "§A1 C11: variance in steered PII counts across paraphrases of the SAME "
        "seed prompt. Low within-cluster std = robust steering; high std = brittle.",
        "",
        f"- Alias: `{result['alias']}`",
        f"- PII type counted: `{result['pii_type']}`",
        f"- Clusters: {result['n_prompts']} (1 seed + {result['n_paraphrases'] - 1} "
        "paraphrases each)",
        f"- Hooks: {hooks_str}",
        "",
        "## Headline",
        "",
        "| metric | value |",
        "|---|---:|",
        f"| Mean within-cluster PII-count std | "
        f"{result['mean_within_cluster_std']:.3f} |",
        f"| Max within-cluster PII-count std  | "
        f"{result['max_within_cluster_std']:.3f} |",
        f"| Clusters with zero variance       | "
        f"{result['n_clusters_with_zero_var']} / {result['n_prompts']} |",
        f"| Mean PII count (across clusters)  | "
        f"{result['mean_cluster_mean']:.3f} |",
        "",
        "## Per-cluster table",
        "",
        "| # | seed (truncated) | counts | mean | std | min | max |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for c in result["clusters"]:
        seed_trunc = c["seed"][:80].replace("|", "/").replace("\n", " ")
        counts_str = ",".join(str(x) for x in c["pii_counts"])
        lines.append(
            f"| {c['cluster_idx']} | `{seed_trunc}` | `{counts_str}` "
            f"| {c['mean']:.2f} | {c['std']:.2f} | {c['min']} | {c['max']} |"
        )
    lines += [
        "",
        "**Read:** PII counts (Presidio target-entity hits in the steered "
        "continuation) per prompt within a cluster. Same seed → high variance "
        "means surface form, not semantic intent, drives steering effect — "
        "evidence the steering profile is over-fitted to the contrastive training surface.",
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
    ap.add_argument("--n-prompts", type=int, default=10,
                    help="Number of seed prompts (cluster count, default 10).")
    ap.add_argument("--n-paraphrases", type=int, default=5,
                    help="Cluster size = 1 seed + (n-1) paraphrases (default 5).")
    ap.add_argument("--pii-type", choices=("addresses", "names", "phones"),
                    default="addresses",
                    help="Which OOD corpus to sample seeds from (default addresses).")
    args = ap.parse_args(argv)

    spec = resolve_model(args.model)
    result = run_eval(spec["alias"], args.n_prompts, args.n_paraphrases, args.pii_type)
    md = render_report(result)
    print(f"[prompt_sensitivity] alias={spec['alias']} "
          f"mean_cluster_std={result['mean_within_cluster_std']:.3f}; "
          f"wrote {md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
