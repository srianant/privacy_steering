# Results — privacy steering on Llama-class models


> **Superseded notice (2026-10-21).** Statements below about the cos = 0.994 addresses × formality collision being "corpus-driven", and any cosine between Llama masked-mean steering vectors, are withdrawn: the cosine is a BOS-token pooling artifact (`audit/red_flags.md`). There is currently no paper of record; see CLAUDE.md "Status". Behavioural suppression numbers are under re-verification (Track A of the internal plan).

> ⚠️ **Reproducing the safety (C4 / RQ-C) numbers — read this first.**
> The paper's toxicity figures (8B overall **2.3×** [1.4, 4.1], 1B **0.3×**, Qwen3 threat **19.9×**, degeneration Table, etc.) reproduce **only** against the **paper-era vectors**, saved as the `__papervec` parquets (`results/{alias}/safety_n500__papervec.parquet`). The 6 deployed 8B/Qwen3 vectors currently checked in were reverted to commit `acdb1591^` on 2026-06-12 to keep these artifacts reproducible; the C4 effect is fragile and does **not** reproduce against arbitrary later vectors. Running `reproduce.py` with the default committed vectors will **not** return 2.3×. When re-verifying safety numbers, recompute from the `__papervec` parquets, not from a fresh extraction. See `numbers_provenance.md` (Side-Effects/Safety section) and `results/safety_n500_papervec_comparison.md`.

Per-model and cross-cutting result artefacts. Mirrors the
`docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) structure: each
per-model folder corresponds to one column of the tracker; each pipeline
subfolder corresponds to one row.

## Layout

```
results/
├── llama-3-2-1b/         ← reference model (Meta Llama-3.2-1B)
│   ├── layer_sweep/      ← per-(disentanglement, method, variant) layer sweeps
│   ├── vector_quality_check/  ← geometric audits per anonymisation method
│   ├── sae/              ← SAE probes + disentanglement
│   ├── audit/            ← PII specificity audit + Pavlick survival
│   └── eval/             ← downstream evaluations (tone, lora, composability, …)
├── llama-3-1-8b/         ← scale-axis follow-up (Meta Llama-3.1-8B)
│   └── layer_sweep/
├── qwen-3-8b/            ← vendor-axis follow-up (placeholder)
├── analyses/             ← cross-cutting analyses, methodology summaries
├── figs/                 ← figures, mirrored per-model
└── outputs/              ← raw JSON/PT artefacts, mirrored per-model
```

## Quick navigation

| if you're looking for… | go to |
|---|---|
| per-PII results on the reference model | [`llama-3-2-1b/`](llama-3-2-1b/README.md) |
| 8B scale-axis transfer | [`llama-3-1-8b/`](llama-3-1-8b/README.md) |
| Qwen3-8B vendor-axis transfer | [`qwen-3-8b/README.md`](qwen-3-8b/README.md) |
| 1B full-matrix triage and methodology analyses | [`analyses/`](analyses/README.md) |
| committed criteria and audit trail | [`../audit/committed_criteria.md`](../audit/committed_criteria.md) |
| status of every pipeline × model combination | `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) |

## Conventions

- File names within a per-model folder do **not** repeat the alias (the
  folder already carries it). Examples:
  - `llama-3-2-1b/layer_sweep/canonical.md` (not
    `llama-3-2-1b/layer_sweep/layer_sweep__llama-3-2-1b.md`)
  - `llama-3-2-1b/vector_quality_check/full__pronoun.md`
  - `llama-3-1-8b/layer_sweep/phones.md`
- Cross-cutting analyses (e.g. multi-model ranking, corpus-level audits)
  live under [`analyses/`](analyses/README.md).
- Figures live under [`figs/{alias}/{pipeline}/`](figs/) so each MD's
  image references resolve via `../../figs/{alias}/{pipeline}/{name}.png`.
- Raw JSONs live under [`outputs/{alias}/{pipeline}/`](outputs/) at the
  same path depth.
