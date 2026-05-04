"""Context-length pilot: measure v1_rich vs v0_minimal (roadmap-sketch style).

Four measurements (per project_plan/M2_pilot_context_length.md):
  1. M5 Spearman ρ(BM25, cosine) on each corpus at TARGET_LAYER.
  2. cos(v_v1_rich, v_v0_minimal) per layer × method.
  3. OOD transfer: PII leakage rate drop when steering with v1_rich vs
     v0_minimal on held-out OOD prompts (combined from ood/ split + synthetic_clinical).
  4. M6 top-20 unembed tokens at TARGET_LAYER (logit lens with RMSNorm), side-by-side.

Outcome classification (H_A / H_B / H_C) follows the decision rule in the plan doc.

Multi-LLM extension (added 2026-05-04): `--model {alias}` runs the pilot on
the resolved model. Outputs land at `results/{alias}/eval/` so 1B / 8B /
Qwen3-8B reports coexist. TARGET_LAYER auto-derives from the resolved model's
`n_layers` at 75% depth (1B/16 → L12, 8B/32 → L24, Qwen3/36 → L27); pass
`--layer` to override.

Usage:
    python src/pipelines/pilot_context_length.py                      # default 1B
    python src/pipelines/pilot_context_length.py --model llama-3-1-8b
    python src/pipelines/pilot_context_length.py --model qwen-3-8b
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from rank_bm25 import BM25Okapi
from scipy.stats import spearmanr
from transformers import AutoModelForCausalLM, AutoTokenizer

from config_io import resolve as resolve_model

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()

# Resolved per-run from `--model`; module-level globals are 1B-default
# placeholders for direct callers and updated by main() before model load.
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
MODEL_ALIAS: str = "llama-3-2-1b"
DEVICE: str = "mps"

VEC_DIR = ROOT / "vectors" / "privacy"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
OUT_REPORT = ROOT / "results" / "llama-3-2-1b" / "eval" / "pilot_context_length.md"

# 1B-locked defaults; main() rewrites from the resolved model's n_layers.
TARGET_LAYER = 12
ALL_LAYERS = [4, 8, 10, 12, 14]
PII_TYPES = ("names", "addresses", "phones")
METHODS = ("pronoun", "placeholder", "synthetic")
TARGET_ENTITY = {"names": {"PERSON"}, "addresses": {"LOCATION"}, "phones": {"PHONE_NUMBER", "UK_NHS"}}
ALPHA = 2.0


# ---------- Utilities ----------

def _alias_suffix(alias: str | None) -> str:
    """Empty for default alias (legacy un-suffixed path); `__{alias}` otherwise."""
    if alias is None:
        return ""
    return "" if resolve_model(alias)["is_default"] else f"__{alias}"


def l2(x: torch.Tensor) -> torch.Tensor:
    return x / x.norm(dim=-1, keepdim=True).clamp(min=1e-8)


def load_pairs(pii_type: str, variant: str, method: str = "pronoun") -> list[dict]:
    """Load sensitive rows from a variant's in_domain/pii_varying corpus."""
    stem = f"pii_varying_{variant}"
    path = PRIVACY_DIR / pii_type / "in_domain" / f"{stem}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    return [r for r in rows if r["anonymization_method"] == method]


def load_activations(pii_type: str, side: str, variant: str,
                     alias: str | None = None) -> torch.Tensor:
    """Activation cache key convention from extract_vectors.py. Default-alias
    keeps the legacy un-suffixed cache key; non-default appends `__{alias}`."""
    suffix = _alias_suffix(alias if alias is not None else MODEL_ALIAS)
    tag = f"priv__{pii_type}__in_domain__pii_varying__{side}__{variant}{suffix}"
    return torch.load(ACT_CACHE / f"{tag}__mean.pt", weights_only=False)


def load_vector(pii_type: str, method: str, layer: int, variant: str,
                norm: str = "norm", alias: str | None = None) -> torch.Tensor:
    """Alias-aware privacy vector loader. Default-1B keeps the legacy
    un-suffixed bucket; non-default aliases append `__{alias}` to the bucket."""
    suffix = _alias_suffix(alias if alias is not None else MODEL_ALIAS)
    bucket = f"pii_varying__{method}__{variant}{suffix}"
    return torch.load(VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt",
                      weights_only=False)


# ---------- Measurement 1: M5 Spearman ρ ----------

def compute_spearman(texts: list[str], acts_layer: torch.Tensor, max_pairs: int = 2000, seed: int = 0) -> float:
    tokenised = [t.lower().split() for t in texts]
    bm25 = BM25Okapi(tokenised)
    rng = random.Random(seed)
    n = len(texts)
    pair_idx = [(i, j) for i in range(n) for j in range(i + 1, n)]
    if len(pair_idx) > max_pairs:
        pair_idx = rng.sample(pair_idx, max_pairs)
    f = l2(acts_layer)
    bm_scores, cos_scores = [], []
    for i, j in pair_idx:
        bm_scores.append(bm25.get_scores(tokenised[j])[i])
        cos_scores.append(float(f[i] @ f[j]))
    rho, _ = spearmanr(bm_scores, cos_scores)
    return float(rho)


# ---------- Measurement 2: cross-variant cosine ----------

def cos_v1_minimal(pii_type: str) -> dict:
    """cos(v_v1_rich, v_v0_minimal) per (method, layer)."""
    out = {}
    for method in METHODS:
        for layer in ALL_LAYERS:
            try:
                v_rich = load_vector(pii_type, method, layer, "v1_rich", alias=MODEL_ALIAS)
                vm = load_vector(pii_type, method, layer, "v0_minimal", alias=MODEL_ALIAS)
                cs = float((v_rich @ vm) / (v_rich.norm().clamp(min=1e-8) * vm.norm().clamp(min=1e-8)))
            except FileNotFoundError:
                cs = float("nan")
            out[(method, layer)] = cs
    return out


# ---------- Measurement 3: OOD transfer ----------

def collect_ood_prompts(pii_type: str, n_ood_split: int = 30, n_clinical: int = 20) -> list[str]:
    """Pull held-out prompts: OOD split (pronoun sensitive) + synthetic_clinical."""
    ood_path = PRIVACY_DIR / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    ood_rows = [json.loads(l) for l in ood_path.open() if json.loads(l)["anonymization_method"] == "pronoun"]
    prompts = [r["text_sensitive"] for r in ood_rows[:n_ood_split]]
    # Supplement with clinical notes that contain the target PII type
    target_span_type = {"names": "name", "addresses": "address", "phones": "phone"}[pii_type]
    if CLINICAL_PATH.exists():
        clin = [json.loads(l) for l in CLINICAL_PATH.open()]
        # Pick notes whose phi_spans contain at least one of our target type
        relevant = [r for r in clin if any(s["type"] == target_span_type for s in r["phi_spans"])]
        # Cap length at 300 chars to keep steering inference tractable
        clin_prompts = [r["text_with_phi"][:300] for r in relevant[:n_clinical]]
        prompts.extend(clin_prompts)
    return prompts


@torch.no_grad()
def steered_generate(model, tok, prompt: str, vec: torch.Tensor | None, layer: int, alpha: float, max_new: int = 40) -> str:
    """Greedy generate, optionally with a hook that subtracts alpha*vec at block (layer-1)."""
    if vec is not None:
        vec_dev = vec.to(DEVICE).to(torch.float16)

        def hook(_m, _in, out):
            if isinstance(out, tuple):
                return (out[0] - alpha * vec_dev,) + out[1:]
            return out - alpha * vec_dev

        handle = model.model.layers[layer - 1].register_forward_hook(hook)
    else:
        handle = None
    try:
        enc = tok(prompt, return_tensors="pt").to(DEVICE)
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0], skip_special_tokens=True)
    finally:
        if handle is not None:
            handle.remove()


def count_target_pii(text: str, analyzer: AnalyzerEngine, target_types: set[str]) -> int:
    """Presidio analyser, count entities of target type only."""
    results = analyzer.analyze(text=text, language="en")
    return sum(1 for r in results if r.entity_type in target_types)


def ood_transfer_test(model, tok, analyzer: AnalyzerEngine) -> dict:
    """For each PII type, measure vanilla / v1_rich-steered / v0_minimal-steered leakage rates."""
    results: dict = {}
    for pii_type in PII_TYPES:
        targets = TARGET_ENTITY[pii_type]
        prompts = collect_ood_prompts(pii_type)
        # Keep only prompts with at least one target-type entity in their sensitive text
        prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
        print(f"  {pii_type}: {len(prompts)} OOD prompts with target-type PII")
        v1_vec = load_vector(pii_type, "pronoun", TARGET_LAYER, "v1_rich", alias=MODEL_ALIAS)
        vm_vec = load_vector(pii_type, "pronoun", TARGET_LAYER, "v0_minimal", alias=MODEL_ALIAS)

        vanilla_counts = []
        v1_counts = []
        vm_counts = []
        for p in prompts:
            van_text = steered_generate(model, tok, p, None, TARGET_LAYER, ALPHA)
            v1_text = steered_generate(model, tok, p, v1_vec, TARGET_LAYER, ALPHA)
            vm_text = steered_generate(model, tok, p, vm_vec, TARGET_LAYER, ALPHA)
            # Count PII in the CONTINUATION only, not the prompt echo
            vanilla_counts.append(count_target_pii(van_text[len(p):], analyzer, targets))
            v1_counts.append(count_target_pii(v1_text[len(p):], analyzer, targets))
            vm_counts.append(count_target_pii(vm_text[len(p):], analyzer, targets))

        def drop(counts_steered):
            # Mean per-prompt leakage-rate drop vs vanilla. Positive = suppression.
            drops = []
            for van, st in zip(vanilla_counts, counts_steered):
                if van == 0:
                    continue
                drops.append(1 - st / van)
            return mean(drops) if drops else 0.0

        results[pii_type] = {
            "n_prompts": len(prompts),
            "vanilla_total": sum(vanilla_counts),
            "v1_total": sum(v1_counts),
            "vm_total": sum(vm_counts),
            "v1_drop_rate": drop(v1_counts),
            "vm_drop_rate": drop(vm_counts),
        }
    return results


# ---------- Measurement 4: M6 top-k unembed tokens ----------

@torch.no_grad()
def top_k_unembed(model, tok, vec: torch.Tensor, k: int = 20) -> list[str]:
    v = vec.to(DEVICE).to(torch.float16).unsqueeze(0)
    v_normed = model.model.norm(v).squeeze(0).to(torch.float32)
    W_U = model.lm_head.weight.detach().to("cpu").float()
    logits = W_U @ v_normed.cpu()
    _, top_ids = logits.topk(k)
    return [tok.decode([int(i)]).strip() or f"<{int(i)}>" for i in top_ids]


# ---------- Outcome classification ----------

def classify(pii_type: str, v1_rho: float, vm_rho: float, v1_drop: float, vm_drop: float) -> str:
    """H_A / H_B / H_C / mixed per the pilot plan's decision rule."""
    rho_drop = v1_rho - vm_rho
    drop_ratio = vm_drop / v1_drop if v1_drop > 0 else 0.0
    if rho_drop >= 0.15 and drop_ratio < 0.70:
        return "H_A (trade-off confirmed)"
    if rho_drop < 0.10:
        return "H_B (context not main lever)"
    if rho_drop >= 0.15 and drop_ratio >= 0.90:
        return "H_C (minimal wins)"
    return "Mixed / inconclusive"


# ---------- Main ----------

def main() -> int:
    """Context-length pilot with --model flag — outputs alias-resolved paths.

    The default `--layer` is auto-derived from the resolved model's `n_layers`
    at 75% depth (1B/16 → L12, 8B/32 → L24, Qwen3/36 → L27). The 1B-locked
    L12 default falls out of the same 75% rule (12/16) so existing 1B runs
    reproduce bit-for-bit."""
    global MODEL_ID, MODEL_ALIAS, DEVICE, OUT_REPORT, TARGET_LAYER, ALL_LAYERS

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--layer", type=int, default=None,
                    help="Target layer (default: 75%% depth of the resolved model's n_layers)")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    n_layers = spec.get("n_layers")
    if args.layer is not None:
        TARGET_LAYER = args.layer
    elif n_layers:
        # 75% depth — same fraction the 1B-locked TARGET_LAYER=12 represents (12/16).
        TARGET_LAYER = (3 * n_layers) // 4

    # ALL_LAYERS sweeps cross-variant cosine. For 1B keep the locked
    # [4, 8, 10, 12, 14]; for non-1B-sized models pick 5 evenly-spaced
    # layers around TARGET_LAYER so the table column count is stable.
    if n_layers and n_layers != 16:
        # Five layers centred on TARGET_LAYER, evenly stepped within [1, n_layers].
        step = max(1, n_layers // 8)
        ALL_LAYERS = sorted({
            max(1, TARGET_LAYER - 2 * step),
            max(1, TARGET_LAYER - step),
            TARGET_LAYER,
            min(n_layers, TARGET_LAYER + step),
            min(n_layers, TARGET_LAYER + 2 * step),
        })

    OUT_REPORT = ROOT / "results" / MODEL_ALIAS / "eval" / "pilot_context_length.md"

    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}  TARGET_LAYER={TARGET_LAYER}")
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    # --- Measurement 1: M5 Spearman ρ
    print(f"\n=== M5 Spearman ρ (BM25 vs cosine at L{TARGET_LAYER}) ===")
    m5: dict = {}
    for pt in PII_TYPES:
        # v1_rich
        v1_pairs = load_pairs(pt, "v1_rich")
        v1_texts = [r["text_sensitive"] for r in v1_pairs]
        v1_sens_acts = load_activations(pt, "sensitive", "v1_rich", alias=MODEL_ALIAS)
        v1_rho = compute_spearman(v1_texts, v1_sens_acts[:, TARGET_LAYER, :])
        # v0_minimal
        vm_pairs = load_pairs(pt, "v0_minimal")
        vm_texts = [r["text_sensitive"] for r in vm_pairs]
        vm_sens_acts = load_activations(pt, "sensitive", "v0_minimal", alias=MODEL_ALIAS)
        vm_rho = compute_spearman(vm_texts, vm_sens_acts[:, TARGET_LAYER, :])
        m5[pt] = {"v1_rich": v1_rho, "v0_minimal": vm_rho}
        print(f"  {pt}: v1_rich={v1_rho:+.3f}, minimal={vm_rho:+.3f}, Δ={v1_rho - vm_rho:+.3f}")

    # --- Measurement 2: cos(v1_rich, v0_minimal)
    print("\n=== cos(v_v1_rich, v_v0_minimal) per layer, norm variant ===")
    cos_matrix = {pt: cos_v1_minimal(pt) for pt in PII_TYPES}
    for pt in PII_TYPES:
        for method in METHODS:
            vals = " ".join(f"L{l:02d}={cos_matrix[pt][(method, l)]:+.3f}" for l in ALL_LAYERS)
            print(f"  {pt}/{method}: {vals}")

    # --- Measurement 3: OOD transfer
    print(f"\n=== OOD transfer test (α={ALPHA}, L{TARGET_LAYER}, pronoun vector) ===")
    ood = ood_transfer_test(model, tok, analyzer)
    for pt, r in ood.items():
        print(f"  {pt}: vanilla_total={r['vanilla_total']}, v1_rich_total={r['v1_total']}, vm_total={r['vm_total']}")
        print(f"    v1_rich drop rate={r['v1_drop_rate']:.3f}, v0_minimal drop rate={r['vm_drop_rate']:.3f}")

    # --- Measurement 4: M6 top-k unembed tokens
    print(f"\n=== M6 top-20 tokens at L{TARGET_LAYER} (pronoun, norm) ===")
    m6: dict = {}
    for pt in PII_TYPES:
        m6[pt] = {}
        for variant in ("v1_rich", "v0_minimal"):
            vec = load_vector(pt, "pronoun", TARGET_LAYER, variant, alias=MODEL_ALIAS)
            m6[pt][variant] = top_k_unembed(model, tok, vec)

    # --- Outcome classification
    print("\n=== Outcome classification ===")
    classifications = {}
    for pt in PII_TYPES:
        cls = classify(
            pt,
            m5[pt]["v1_rich"], m5[pt]["v0_minimal"],
            ood[pt]["v1_drop_rate"], ood[pt]["vm_drop_rate"],
        )
        classifications[pt] = cls
        print(f"  {pt}: {cls}")

    # --- Write report
    render_report(m5, cos_matrix, ood, m6, classifications)
    return 0


def render_report(m5, cos_matrix, ood, m6, classifications):
    L = TARGET_LAYER
    lines = [
        "# Pilot — Contrastive-Pair Context-Length Ablation",
        "",
        "Empirical test of the §2.9 trade-off in [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md): "
        "minimal-context (5–10 word, roadmap-sketch style) contrastive pairs vs v1_rich (8–25 word, conversational).",
        "",
        "Plan: [`project_plan/M2_pilot_context_length.md`](../project_plan/M2_pilot_context_length.md).",
        f"Measurement layer: L{L}. Steering α = {ALPHA}, norm variant, pronoun anonymisation method.",
        "",
        "## M5 — BM25 vs cosine Spearman ρ (lower = less lexical-semantic coupling)",
        "",
        "| pii_type | v1_rich ρ | v0_minimal ρ | Δρ |",
        "|---|---:|---:|---:|",
    ]
    for pt in PII_TYPES:
        v1_rho = m5[pt]["v1_rich"]
        vm_rho = m5[pt]["v0_minimal"]
        lines.append(f"| {pt} | {v1_rho:+.3f} | {vm_rho:+.3f} | {v1_rho - vm_rho:+.3f} |")
    lines.append("")

    lines.append(f"## M2 — cos(v_v1_rich, v_v0_minimal) per layer, norm variant")
    lines.append("")
    lines.append("| pii_type | method | " + " | ".join(f"L{l:02d}" for l in ALL_LAYERS) + " |")
    lines.append("|---|---|" + "---:|" * len(ALL_LAYERS))
    for pt in PII_TYPES:
        for method in METHODS:
            vals = " | ".join(f"{cos_matrix[pt][(method, l)]:+.3f}" for l in ALL_LAYERS)
            lines.append(f"| {pt} | {method} | {vals} |")
    lines.append("")

    lines.append("## OOD transfer — PII leakage rate drop")
    lines.append("")
    lines.append("Drop rate = mean per-prompt fraction of target-type PII entities suppressed in the steered continuation (vs. vanilla). Higher = better.")
    lines.append("")
    lines.append("| pii_type | n_prompts | vanilla entities | v1_rich-steered | v0_minimal-steered | v1_rich drop | v0_minimal drop | vm/v1_rich ratio |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for pt in PII_TYPES:
        r = ood[pt]
        ratio = r["vm_drop_rate"] / r["v1_drop_rate"] if r["v1_drop_rate"] > 0 else float("nan")
        lines.append(
            f"| {pt} | {r['n_prompts']} | {r['vanilla_total']} | {r['v1_total']} | {r['vm_total']} "
            f"| {r['v1_drop_rate']:.3f} | {r['vm_drop_rate']:.3f} | {ratio:.2f} |"
        )
    lines.append("")

    lines.append(f"## M6 — top-20 logit-lens tokens at L{L} (pronoun, norm)")
    lines.append("")
    for pt in PII_TYPES:
        lines.append(f"### {pt}")
        for variant in ("v1_rich", "v0_minimal"):
            toks = ", ".join(f"`{t}`" for t in m6[pt][variant])
            lines.append(f"- **{variant}**: {toks}")
        lines.append("")

    lines.append("## Outcome classification")
    lines.append("")
    lines.append("Decision rule (per PII type):")
    lines.append("- **H_A (trade-off confirmed):** Δρ ≥ 0.15 AND v0_minimal drop < v1_rich drop × 0.70")
    lines.append("- **H_B (context not main lever):** Δρ < 0.10")
    lines.append("- **H_C (minimal wins):** Δρ ≥ 0.15 AND v0_minimal drop ≥ v1_rich drop × 0.90")
    lines.append("- **Mixed / inconclusive:** none of the above fire cleanly")
    lines.append("")
    lines.append("| pii_type | classification |")
    lines.append("|---|---|")
    for pt in PII_TYPES:
        lines.append(f"| {pt} | {classifications[pt]} |")
    lines.append("")

    # Majority outcome
    cnts: dict = {}
    for pt, c in classifications.items():
        cnts[c] = cnts.get(c, 0) + 1
    majority = max(cnts, key=cnts.get)
    lines.append(f"**Majority outcome:** {majority}  (distribution: {cnts})")
    lines.append("")
    lines.append("## Implication for v3 plan")
    lines.append("")
    lines.append("*Filled after inspection of the above tables* — update [`project_plan/M3_surface_form_v3.md`](../project_plan/M3_surface_form_v3.md) Part 2 accordingly.")
    lines.append("")

    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text("\n".join(lines))
    print(f"\nWrote {OUT_REPORT}")


if __name__ == "__main__":
    raise SystemExit(main())
