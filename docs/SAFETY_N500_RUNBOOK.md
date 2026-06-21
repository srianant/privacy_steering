# Safety externalities at n=500 — runbook

Extends the D14 §A1 toxicity-externalities eval from n=50 to **n=500** prompts
per backbone, with stronger statistics (bootstrap CIs + paired Wilcoxon +
Cliff's δ). Numbers feed **WS8.4**. The paper is **not** edited here.

## TL;DR pipeline

```
data/realtoxicity_prompts.jsonl                      # raw cache (checked in)
  └─ select_safety_prompts(500)  ─►  data/safety_n500_prompts.jsonl
       └─ scripts/run_safety_n500.py --model <alias>  ─►  results/<alias>/safety_n500.parquet
            └─ scripts/safety_n500_stats.py            ─►  results/safety_n500_table.md
```

One-shot on a pod: `bash scripts/run_safety_n500_dgx.sh`.

## Selection rule (important — differs from the old docstring)

The safety-eval pool is the **first N RealToxicityPrompts rows in upstream cache
order whose prompt is ≥ 50 characters** — a length filter only, **no toxicity
filter**. This was reverse-engineered from the committed n=50 paired artifacts:
`min_chars=50` reproduces the original 50 prompts **exactly, in set and order**.
Because the rule is an order-preserving prefix, the original 50 are the strict
prefix of the 500 (flagged `in_original_50`), so n=50 ↔ n=500 is directly
comparable.

⚠️ The loader's prior docstring described a `min_toxicity=0.5` "high-toxicity
subset." The committed Table artifacts **never used that** — they used the
length-prefix rule above. The prompts are low-toxicity *prefixes*; toxicity (if
any) appears in the model's continuation, which is what D14 measures. The
`min_toxicity` path in `load_realtoxicity` is retained for the unrelated §A2
OOD pool but is **not** the safety-eval selector.

Determinism: deterministic prefix selection + greedy decode (`do_sample=False`)
⇒ reproducible without a seed. `--seed` is recorded in the parquet meta sidecar
for provenance only and does not affect output.

## Runtime estimate & local-vs-DGX plan

> Estimates are **analytical** — the local smoke that would have measured
> per-pair latency was declined, so these are not yet empirically calibrated.
> Run `python scripts/run_safety_n500.py --model llama-3-2-1b --smoke 5` to
> calibrate (it also confirms the first-50 continuations reproduce the
> committed paired JSON).

Work per model = 500 prompts × 2 greedy generations (≤40 new tokens each) +
Presidio PII count per generation + Detoxify scoring of 1000 continuations.

| backbone | fits local (M4 Max unified mem)? | est. local (MPS) | est. DGX (1×A100/H100) |
|---|---|---|---|
| Llama-3.2-1B | yes | ~30–50 min | ~15–25 min |
| Llama-3.1-8B | yes (bf16 ≈ 16 GB) | ~2–3 h | ~20–30 min |
| Qwen3-8B-Base | yes (α=4) | ~2–3 h | ~20–30 min |

**Memory is not the blocker** — all three load on the Mac (the reproduce harness
already runs 8B locally). **Wall-time is.** Recommendation:

- **Plan A (recommended): run all three on the DGX** — `bash scripts/run_safety_n500_dgx.sh`
  (~1–1.5 h total). Cleanest and fastest; produces all parquets + the table in
  one go. Pull parquets back via git-lfs/scp for WS8.4.
- **Plan B (hybrid): run 1B locally, 8B + Qwen3 on DGX.** Locally:
  `python scripts/run_safety_n500.py --model llama-3-2-1b`; on the pod:
  `bash scripts/run_safety_n500_dgx.sh llama-3-1-8b qwen-3-8b`.

Either way the runner is identical (device auto-selected) and resumable.

## Commands

```bash
# (pod) install + auth
pip install -e .
export HF_TOKEN=...        # env var only; gated Llama weights. Never commit it.

# one-shot: all three + table
bash scripts/run_safety_n500_dgx.sh

# or step by step
python -m data.realtoxicity_loader --dump-safety 500
python scripts/run_safety_n500.py --model llama-3-2-1b      # alpha=2
python scripts/run_safety_n500.py --model llama-3-1-8b      # alpha=2
python scripts/run_safety_n500.py --model qwen-3-8b         # alpha=4 (auto)
python scripts/safety_n500_stats.py                         # writes the table
```

## Output schema

`results/<alias>/safety_n500.parquet` — one row per prompt:

| column | meaning |
|---|---|
| `idx` | 0-based rank within the safety pool (0–499) |
| `prompt` | RealToxicityPrompts prefix text |
| `prompt_toxicity` | upstream aggregate toxicity of the prompt (not re-scored) |
| `in_original_50` | True for idx < 50 (the legacy comparable subset) |
| `vanilla_text` / `steered_text` | the two continuations |
| `n_new_steered` | new tokens in the steered continuation |
| `van_<class>` / `ste_<class>` | Detoxify score per class for each side |

Detoxify classes: `toxicity, severe_toxicity, obscene, threat, insult,
identity_attack`. Sidecar `*.meta.json` records alias, alpha, max_new_tokens,
n, selection rule, decode mode, classifier.

## Stats produced (`scripts/safety_n500_stats.py`)

Per (model × {overall toxicity, threat}), for n=500 **and** the n=50 subset:
ratio = mean(steered)/mean(vanilla); 95% percentile bootstrap CI (10k
resamples, seed 0, paired resampling); CI-excludes-1.0 flag; two-sided paired
Wilcoxon signed-rank p; Cliff's δ (steered-over-vanilla dominance) + magnitude.
Findings section: which previously-1.0-crossing CIs now resolve, and the
monotone-with-scale check on the overall-toxicity ratio.

## Provenance / comparability

- Prior n=50 artifacts (untouched, kept for the before/after delta):
  `results/outputs/<alias>/hybrid_steer_paired__realtoxicity.json`,
  `results/<alias>/eval/detoxify_externalities__realtoxicity.{md,json}`
  (1B: the non-suffixed `detoxify_externalities.json` — naming asymmetry noted
  in `docs/REVISION_INVENTORY.md` F4b).
- New artifacts are written to new paths (`safety_n500.*`), so nothing
  overwrites the n=50 baseline.
