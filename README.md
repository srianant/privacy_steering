# CASEVal: a cross-corpus audit protocol for activation-steering claims, with privacy steering as a case study


> **Superseded notice (2026-10-21).** Statements below about the cos = 0.994 addresses × formality collision being "corpus-driven", and any cosine between Llama masked-mean steering vectors, are withdrawn: the cosine is a BOS-token pooling artifact (`audit/red_flags.md`). There is currently no paper of record; see CLAUDE.md "Status". Behavioural suppression numbers are under re-verification (Track A of the internal plan).

**Paper:** [paper/main.pdf](paper/main.pdf) (anonymised; arXiv link forthcoming).

**CASEVal** is a five-dimension cross-corpus audit that triages cosine claims
between CAA-style steering vectors *before* they are read as representation-level
findings — the headline contribution of this repository. We validate it through a
privacy-steering case study: Contrastive Activation Addition (CAA) applied to PII
suppression, characterised across **three open backbones at two scales** —
Llama-3.2-1B, Llama-3.1-8B, and Qwen3-8B-Base — over three PII types (names,
addresses, phones) and four out-of-domain corpora, under a 14-metric × 4-category
evaluation framework.

The project's stance is deliberately conservative: activation steering is a
weight-free, inference-time alternative to detector-based redaction, but it does
**not** beat a purpose-built NER baseline on raw leakage, and its tone-composition
and SAE-ablation mechanisms survive only as split findings. What does transfer is
a *procedure* and an *audit protocol*. See [docs/RQ_EVIDENCE.md](docs/RQ_EVIDENCE.md)
for the per-RQ claim/status/evidence map.

## Four headline claims

1. **A per-PII-type steering profile + a cross-corpus audit protocol.** The deployed
   pipeline composes a per-PII layer profile with an audit backbone that catches
   upstream-corpus asymmetries (length imbalance, proper-noun density, PII
   contamination) which would otherwise be reported as concept-superposition
   findings — demonstrated on a $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$
   measurement that dissolved into corpus-driven structure under triage.
2. **Layer-finding transfer across model scales.** The sweep + cleanness-gate
   *procedure* transfers (27/46 cells of the 1B matrix; 8 of 9 deployed model×PII
   cells), even though the exact deployable layer does not. Addresses converge to a
   15–17 % relative-depth band on the two **8B-class** backbones specifically.
3. **Cross-domain transfer by quality/structure regime, not by domain.** The deployed
   profile reaches legal (TAB) and a 9-cell clinical matrix without re-extraction;
   structural regularity — not domain label — is the load-bearing variable.
4. **Safety-alignment perturbation at scale.** Privacy steering perturbs learned
   safety alignment with a scale-dependent sign — Llama-3.1-8B amplifies overall
   toxicity 2.3× and Llama-3.2-1B reduces it 0.3× at *n*=500 (full pool). Both are
   entangled with steering-induced degeneration and not robust on non-degenerate
   outputs, and a safety-anchored projection does not remove the effect (the
   directions are near-orthogonal at 8B). The vectors are **not deployment-ready
   without a toxicity/refusal gate.**

## Per-RQ status (conservative)

| RQ | Status | One-line claim |
|---|:---:|---|
| RQ1 — Efficiency vs baselines | ⚠ partial | Presidio wins raw entity-typed leakage; steering loses the contextual-slice utility tie-break. Not "steering beats baselines." |
| RQ2 — Localisation | ✅ done | The layer-finding *procedure* transfers across scales; the exact layer does not. |
| RQ3 — Composability (privacy + tone) | ⚠ split | Composition mechanism survives; deployable tone magnitude does not. |
| RQ4 — SAE disentanglement | ⚠ split | SAE interpretability survives; SAE ablation is not causally effective at scale. |
| RQ5 — Cross-domain transfer | ✅ done | Transfers by quality/structure regime, not by domain. |
| RQ6 — Cross-corpus audit protocol | ✅ done | Audit-as-methodology stands; one residual interpretability sub-claim retracted. |
| Side-Effects #14 — Toxicity dual-use | ✅ done | Privacy steering perturbs safety alignment at scale (+53× threat class on Qwen3). |

Full evidence table (claim · status · models · dataset size · metric · evidence file ·
caveat): [docs/RQ_EVIDENCE.md](docs/RQ_EVIDENCE.md).

## Headline figures

![Cross-model per-PII layer sweep](results/figs/analysis/per_entity_breakdown.png)

*Per-PII layer sweep across the three backbones; stars mark each model's deployed layer at its relative depth. Addresses converge to a 15–17 % depth band on the 8B-class models.*

![Toxicity dual-use](results/figs/analysis/detoxify_dual_use_realtoxicity.png)

*Detoxify scores, vanilla vs. privacy-steered, on RealToxicityPrompts across the three models — the safety-alignment perturbation that motivates the deployment gate.*

![Cross-corpus audit protocol](results/figs/analysis/audit_protocol_flow.png)

*The five-dimension audit-protocol flow for triaging a high-cosine measurement between two CAA-extracted vectors.*

## Setup

Requires Python ≥ 3.10. PyTorch with the MPS backend (developed on Apple M4 Max);
CUDA works for the 8B-class runs.

```bash
# Option A — pip + pinned requirements
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .            # registers the console scripts

# Option B — uv (exact lockfile)
uv sync                     # installs from uv.lock
```

Verify the environment (install + imports + devices + model presence + CLI
registration + fast tests):

```bash
python scripts/verify_env.py
```

Model access: `meta-llama/Llama-3.2-1B`, `meta-llama/Llama-3.1-8B`, and
`Qwen/Qwen3-8B-Base` require `huggingface-cli login`. SAE coverage per backbone:
`chanind/sae-llama-3.2-1b-topk-res` (1B), `OpenMOSS-Team/Llama-Scope` (8B),
`adamkarvonen/qwen3-8b-saes` (Qwen3). The LLM provider for corpus generation is
configured in [config/llm.toml](config/llm.toml).

## Reproduce

A staged harness drives the deployed pipeline at four scopes:

```bash
python reproduce.py --scope smoke           # ~30 s: imports + steering profile + one hybrid_steer call
python reproduce.py --scope per-pii-config  # + vector_quality_check --mode per-pii-config (~10 min)
python reproduce.py --scope hybrid          # + hybrid_steer over the 30-prompt OOD pool (default)
python reproduce.py --scope full            # + re-extract vectors from corpus (~6 hr/model)
```

Per-PII steering profiles live in [config/profiles/](config/profiles/) — one TOML
per model alias (`llama-3-2-1b`, `llama-3-1-8b`, `qwen-3-8b`); each pins the
per-hook layer and `alpha` schedule for that backbone.

**Verified smoke run** (`python reproduce.py --scope smoke`, exit 0, ~10–20 s on
warm cache). This confirms the pipeline executes end-to-end — it loads the 1B
steering profile, applies all three hooks in one forward pass, and scores PII; it
is a wiring sanity check, not a suppression benchmark (a single α=2 prompt is not
representative of the deployed multi-prompt evaluation):

```
hooks: [('l03_addresses_dense', 'dense_caa', 3),
        ('l12_phones_sae_ablation', 'sae_feature_ablation', 12),
        ('l12_names_dense', 'dense_caa', 12)]
steered output: John Gunn is a male doctor who practices at 375 Henderson Ave, Santa Clara CA. ...
PII counts: {'addresses': 2, 'phones': 0, 'names': 2}
=== ALL DONE — total wall-time 9.5 s ===
```

## Repo tour

```
src/                package directory; subpackages and shared helpers
  core/               backbone loader, hooks, activations, presidio, fig utils
  data/               corpus loaders + generators
  metrics/            leakage / repetition / semantic helpers
  pipelines/          layer_sweep, vector_quality_check, hybrid_steer, ...
  audit/              corpus_audit, pavlick_survival, pii_specificity
  eval/               baselines, names_rework, tone_steering, composability
  sae/                probe, feature_ablation, umap_atlas, disentanglement_figs
  viz/                pure plotting (vector_viz, architecture_diagram)
cli/                thin shims for the setuptools console scripts
config/             model.toml + llm.toml + profiles/<alias>.toml (steering profiles)
data/               generated contrastive pairs + OOD corpora (clinical, legal, toxicity)
results/            reports + figures (figs/{analysis,layer_sweep,sae,tone,orthogonalization,...})
docs/               architecture, results, evidence table, manuscript drafts, data cards
vectors/            steering vectors (LFS-tracked); activation cache gitignored
baselines/          LoRA checkpoints + prompt templates for the 4-baseline comparison
tests/              fast suite + slow reproduction-gate; CI runs `-m "not slow"`
reproduce.py        staged reproduction harness (smoke / per-pii-config / hybrid / full)
```

Console scripts after `pip install -e .`: `extract-vectors`, `layer-sweep`,
`vector-quality-check`, `hybrid-steer`, `orthogonalize`, `steer`, and others
(see [pyproject.toml](pyproject.toml) `[project.scripts]`).

## Documentation index

- [docs/RESULTS.md](docs/RESULTS.md) — **results summary** (start here; embeds headline figures, links every detailed report)
- [docs/RQ_EVIDENCE.md](docs/RQ_EVIDENCE.md) — **RQ → claim evidence table** (claim/status/models/N/metric/evidence file/caveat)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture, corpus variants, 14-metric framework, decision log
- [paper/](paper/) — **submission of record**: `main.tex` + `appendix.tex` → `main.pdf` + `appendix.pdf` (LaTeX, arXiv-style); `references.bib`
- [docs/manuscript/manuscript_38pp.md](docs/manuscript/manuscript_38pp.md) — expanded long-form companion (38 pp); plus `deck.*` and `CHANGELOG.md`
- [docs/scope_ethics_memo.md](docs/scope_ethics_memo.md) · [docs/data_cards/](docs/data_cards/) — scope/ethics + per-corpus data cards

> Internal milestone/planning notes live in a gitignored `project_plan/`
> directory and are not part of the public repository; the docs above are
> self-contained.
