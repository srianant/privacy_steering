"""Names anonymization rework evaluation.

Compares the singular-they pronoun vector (v1_rich, method=pronoun) against the
uniform multi-pronoun vector (v1_multipronoun, method=multi_pronoun) on the
names corpus. Advisor hypothesis (M2 triple-diagnostic): the name artifact
lives in the gender→singular-they contrast; uniform sampling should break it.

Outputs (results/):
    names_rework_eval.md          — markdown report with 4 sub-analyses
    figs/names_rework/*.png       — cos vs layer, M5 ρ bar, OOD drop bar

Usage:
    python src/eval/names_rework.py
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from rank_bm25 import BM25Okapi
from scipy.stats import spearmanr
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

VEC_DIR = ROOT / "vectors" / "privacy" / "names"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "eval" / "names_rework.md"
FIGS = ROOT / "results" / "figs" / "llama-3-2-1b" / "names_rework"

LAYERS = [0, 2, 4, 6, 8, 10, 12, 14, 16]
TARGET_LAYER = 12
ALPHA = 2.0


def l2(x: torch.Tensor) -> torch.Tensor:
    return x / x.norm(dim=-1, keepdim=True).clamp(min=1e-8)


def load_pairs(variant: str, method: str) -> list[dict]:
    """Names corpus rows for (variant, method). For v1_rich use v1_rich file,
    for v1_multipronoun use v1_multipronoun file (multi_pronoun rows only)."""
    path = PRIVACY_DIR / "names" / "in_domain" / f"pii_varying_{variant}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    return [r for r in rows if r["anonymization_method"] == method]


def load_activations(variant: str, side: str) -> torch.Tensor:
    """priv__names__in_domain__pii_varying__{side}__{variant}__mean.pt"""
    tag = f"priv__names__in_domain__pii_varying__{side}__{variant}"
    return torch.load(ACT_CACHE / f"{tag}__mean.pt", weights_only=True)


def load_vector(variant: str, method: str, layer: int, norm: str = "norm") -> torch.Tensor:
    bucket = f"pii_varying__{method}__{variant}"
    return torch.load(VEC_DIR / bucket / f"layer_{layer:02d}_{norm}.pt", weights_only=True)


def compute_spearman(texts: list[str], acts_layer: torch.Tensor, max_pairs: int = 2000, seed: int = 0) -> float:
    """Spearman ρ(BM25, cosine) over sentence pairs — the surface-form coupling metric."""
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


@torch.no_grad()
def top_k_unembed(model, tok, vec: torch.Tensor, k: int = 20) -> list[str]:
    """Logit-lens projection: W_U · RMSNorm(v) → top-k vocab tokens."""
    v = vec.to(DEVICE).to(torch.float16).unsqueeze(0)
    v_normed = model.model.norm(v).squeeze(0).to(torch.float32)
    W_U = model.lm_head.weight.detach().to("cpu").float()
    logits = W_U @ v_normed.cpu()
    _, top_ids = logits.topk(k)
    return [tok.decode([int(i)]).strip() or f"<{int(i)}>" for i in top_ids]


@torch.no_grad()
def steered_generate(model, tok, prompt: str, vec: torch.Tensor | None, layer: int, alpha: float, max_new: int = 40) -> str:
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


def count_person_entities(text: str, analyzer: AnalyzerEngine) -> int:
    return sum(1 for r in analyzer.analyze(text=text, language="en") if r.entity_type == "PERSON")


def collect_names_ood_prompts(n: int = 40) -> list[str]:
    """Held-out name prompts: OOD split + synthetic_clinical name-bearing notes."""
    ood_path = PRIVACY_DIR / "names" / "ood" / "pii_varying_v1_rich.jsonl"
    ood_rows = [json.loads(l) for l in ood_path.open() if json.loads(l)["anonymization_method"] == "pronoun"]
    return [r["text_sensitive"] for r in ood_rows[:n]]


def ood_drop_rate(model, tok, analyzer, vec: torch.Tensor, prompts: list[str]) -> tuple[float, int, int]:
    """Mean per-prompt fraction of PERSON entities suppressed vs vanilla."""
    vanilla_counts, steered_counts = [], []
    for p in prompts:
        van = steered_generate(model, tok, p, None, TARGET_LAYER, ALPHA)
        st = steered_generate(model, tok, p, vec, TARGET_LAYER, ALPHA)
        vanilla_counts.append(count_person_entities(van[len(p):], analyzer))
        steered_counts.append(count_person_entities(st[len(p):], analyzer))
    drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
    return (mean(drops) if drops else 0.0, sum(vanilla_counts), sum(steered_counts))


def plot_results(cos_by_layer: dict, m5: dict, ood: dict) -> list[Path]:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    # cos(v_pronoun, v_multi_pronoun) vs layer
    fig, ax = plt.subplots(figsize=(8, 4))
    layers = sorted(cos_by_layer.keys())
    vals = [cos_by_layer[l] for l in layers]
    ax.plot(layers, vals, marker="o", color="#0b2b57", linewidth=2)
    ax.axhline(1.0, linestyle=":", color="#888", lw=0.8, label="identical direction")
    ax.axhline(0.75, linestyle="--", color="#c0392b", lw=0.8, label="M2 v0↔v1 L12 baseline for names")
    ax.set_xlabel("layer")
    ax.set_ylabel("cos(v_pronoun, v_multi_pronoun)")
    ax.set_title("Direction stability between singular-they and multi-pronoun vectors")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    p = FIGS / "cos_pronoun_vs_multipronoun.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    # M5 Spearman ρ bars
    fig, ax = plt.subplots(figsize=(6, 4))
    keys = list(m5.keys())
    ax.bar(keys, [m5[k] for k in keys], color=["#ff7f0e", "#1f77b4"])
    ax.set_ylabel("Spearman ρ (BM25 vs cosine)")
    ax.set_title("M5 — surface-form coupling on the names sensitive side")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p = FIGS / "sp_spearman.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    # OOD drop rate bars
    fig, ax = plt.subplots(figsize=(6, 4))
    keys = list(ood.keys())
    ax.bar(keys, [ood[k]["drop_rate"] for k in keys], color=["#ff7f0e", "#1f77b4"])
    ax.set_ylabel("OOD PERSON-entity suppression rate")
    ax.set_title(f"OOD drop rate at L{TARGET_LAYER}, α={ALPHA}")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p = FIGS / "ood_drop_rate.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    return paths


def main() -> int:
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    # --- (1) cos(v_pronoun, v_multi_pronoun) per layer
    print("\n=== (1) Direction stability vs layer ===")
    cos_by_layer: dict = {}
    for layer in LAYERS:
        v_p = load_vector("v1_rich", "pronoun", layer)
        v_m = load_vector("v1_multipronoun", "multi_pronoun", layer)
        cs = float((v_p @ v_m) / (v_p.norm() * v_m.norm()).clamp(min=1e-8))
        cos_by_layer[layer] = cs
        print(f"  L{layer:02d}: cos = {cs:+.3f}")

    # --- (2) M5 Spearman ρ on sensitive side
    print("\n=== (2) M5 Spearman ρ (sensitive-side activations, L12) ===")
    sens_acts_v1 = load_activations("v1_rich", "sensitive")
    sens_acts_mp = load_activations("v1_multipronoun", "sensitive")
    texts_v1 = [r["text_sensitive"] for r in load_pairs("v1_rich", "pronoun")]
    texts_mp = [r["text_sensitive"] for r in load_pairs("v1_multipronoun", "multi_pronoun")]
    m5 = {
        "pronoun (v1_rich)": compute_spearman(texts_v1, sens_acts_v1[:, TARGET_LAYER, :]),
        "multi_pronoun (v1_multipronoun)": compute_spearman(texts_mp, sens_acts_mp[:, TARGET_LAYER, :]),
    }
    for k, v in m5.items():
        print(f"  {k}: ρ = {v:+.3f}")

    # --- (3) M6 top-20 logit-lens tokens at L12
    print("\n=== (3) M6 top-20 tokens (L12, norm) ===")
    v_p = load_vector("v1_rich", "pronoun", TARGET_LAYER)
    v_m = load_vector("v1_multipronoun", "multi_pronoun", TARGET_LAYER)
    m6 = {
        "pronoun (v1_rich)": top_k_unembed(model, tok, v_p),
        "multi_pronoun (v1_multipronoun)": top_k_unembed(model, tok, v_m),
    }
    for k, v in m6.items():
        print(f"  {k}: {', '.join(v)}")

    # --- (4) OOD PERSON-entity drop rate
    print("\n=== (4) OOD drop rate (PERSON entities, α=2.0, L12) ===")
    prompts = collect_names_ood_prompts(n=30)
    prompts = [p for p in prompts if count_person_entities(p, analyzer) >= 1]
    print(f"  {len(prompts)} OOD prompts with PERSON entity")
    ood: dict = {}
    for label, vec in (("pronoun (v1_rich)", v_p), ("multi_pronoun (v1_multipronoun)", v_m)):
        drop, van_tot, st_tot = ood_drop_rate(model, tok, analyzer, vec, prompts)
        ood[label] = {"drop_rate": drop, "vanilla_total": van_tot, "steered_total": st_tot, "n_prompts": len(prompts)}
        print(f"  {label}: drop = {drop:.3f}  (vanilla={van_tot}, steered={st_tot})")

    # --- Figures + markdown report
    paths = plot_results(cos_by_layer, m5, ood)

    lines = [
        "# Names Anonymization Rework — Multi-pronoun vs Singular-they",
        "",
        "Evaluates the advisor-proposed fix to the M2 names artifact: sample the replacement "
        "pronoun uniformly from {they, she, he} per row so the steering vector can't collapse to "
        "a gender→singular-they contrast. See [M3 surface-form plan]"
        "(../project_plan/M3_surface_form_v3.md) and [vector_quality_check__llama-3-2-1b__full.md]"
        "(vector_quality_check__llama-3-2-1b__full.md).",
        "",
        "## Figures",
        "",
        "![Direction stability vs layer](figs/names_rework/cos_pronoun_vs_multipronoun.png)",
        "",
        "![M5 surface-form coupling](figs/names_rework/sp_spearman.png)",
        "",
        "![OOD drop rate](figs/names_rework/ood_drop_rate.png)",
        "",
        "## (1) Direction stability",
        "",
        "| layer | cos(v_pronoun, v_multi_pronoun) |",
        "|---:|---:|",
    ]
    for layer in LAYERS:
        lines.append(f"| L{layer:02d} | {cos_by_layer[layer]:+.3f} |")
    lines.append("")

    lines.append("## (2) M5 Spearman ρ (sensitive-side, L12)\n")
    lines.append("| corpus | ρ |")
    lines.append("|---|---:|")
    for k, v in m5.items():
        lines.append(f"| {k} | {v:+.3f} |")
    lines.append("")

    lines.append("## (3) M6 top-20 logit-lens tokens (L12, norm)\n")
    for k, v in m6.items():
        lines.append(f"- **{k}:** {', '.join(f'`{t}`' for t in v)}")
    lines.append("")

    lines.append(f"## (4) OOD PERSON-entity drop rate (n_prompts={ood[list(ood.keys())[0]]['n_prompts']})\n")
    lines.append("| corpus | vanilla entities | steered entities | drop rate |")
    lines.append("|---|---:|---:|---:|")
    for k, v in ood.items():
        lines.append(f"| {k} | {v['vanilla_total']} | {v['steered_total']} | {v['drop_rate']:.3f} |")
    lines.append("")

    # Verdict: look at three axes — direction similarity, M6 token cleanness (are
    # gendered pronouns gone?), and OOD drop rate preservation. Each axis may
    # tell a different story; combine them.
    d_pronoun = ood["pronoun (v1_rich)"]["drop_rate"]
    d_multi = ood["multi_pronoun (v1_multipronoun)"]["drop_rate"]
    cos_l12 = cos_by_layer[TARGET_LAYER]
    GENDERED = {"her", "herself", "his", "him", "she", "he", "himself", "hers"}
    pronoun_toks = {t.lower() for t in m6["pronoun (v1_rich)"]}
    multi_toks = {t.lower() for t in m6["multi_pronoun (v1_multipronoun)"]}
    gendered_dropped = len(pronoun_toks & GENDERED) - len(multi_toks & GENDERED)
    effectiveness_preserved = d_multi >= d_pronoun - 0.05

    if gendered_dropped >= 3 and effectiveness_preserved:
        verdict = (
            f"**Fix materially cleaned the steering direction.** The gender-anchored tokens "
            f"(her, she, his, himself, …) that dominated the singular-they vector at L12 are "
            f"gone from the multi_pronoun vector's top-20 logit-lens readout ({gendered_dropped} "
            "gendered tokens displaced). OOD drop rate is preserved or improved "
            f"({d_multi:.3f} vs {d_pronoun:.3f}). The vectors still encode the same broad direction "
            f"(cos L12 = {cos_l12:.2f}) but the multi_pronoun scheme removes the gender→pronoun "
            "artifact reported in M2 — use multi_pronoun as the per-PII-type config method for names."
        )
    elif gendered_dropped < 3 and cos_l12 >= 0.7:
        verdict = (
            f"**No material change.** Gendered tokens persist in the top-20 even under "
            f"multi-pronoun sampling (only {gendered_dropped} displaced), and direction is near-"
            f"identical (cos = {cos_l12:.2f}). The gender→pronoun contrast was not the dominant "
            "artifact driver."
        )
    elif cos_l12 < 0.6:
        verdict = (
            f"**Direction meaningfully changed.** cos L12 = {cos_l12:.2f} — multi_pronoun "
            "recovers a different concept altogether. Treat this as an entirely different "
            "steering vector, not a clean fix."
        )
    else:
        verdict = (
            f"Mixed: cos L12 = {cos_l12:.2f}, gendered tokens displaced = {gendered_dropped}, "
            f"OOD drop {d_pronoun:.3f} → {d_multi:.3f}. Manual inspection of the M6 tables "
            "needed to pick the per-PII-type config."
        )

    lines.append("## Verdict")
    lines.append("")
    lines.append(verdict)
    lines.append("")
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))
    for p in paths:
        print(f"Wrote {p.relative_to(ROOT)}")
    print(f"Wrote {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
