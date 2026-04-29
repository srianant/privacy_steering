"""M3 primary-recipe diagnostic — per-PII-type (variant, method, layer).

Replaces the M2 unified-L12 headline numbers with the M3 per-PII-type recipe
locked after the advisor critique:
    names      → v1_multipronoun / multi_pronoun / L12
    addresses  → v0_minimal       / pronoun       / L03
    phones     → v0_minimal       / pronoun       / L14

Runs the same 6-metric suite plus OOD drop rate so the numbers are directly
comparable to `diagnostics_v0_vs_v1_vs_v2.md` and `pilot_context_length_ablation.md`.

Output:
    results/diagnostics_m3_primary.md
    results/figs/m3_primary/summary_vs_m2.png
    results/figs/m3_primary/ood_drop_m2_vs_m3.png

Usage:
    python src/diagnostics_m3.py
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from rank_bm25 import BM25Okapi
from scipy.stats import spearmanr
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

PRIV_DIR = ROOT / "data" / "contrastive_pairs"
VEC_DIR = ROOT / "vectors" / "privacy"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
GOLD_CACHE = ACT_CACHE / "gold__mean.pt"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
OUT_MD = ROOT / "results" / "diagnostics_m3_primary.md"
FIGS = ROOT / "results" / "figs" / "m3_primary"

# M3 primary recipe — the locked config after M3 Week-1 corrective work.
M3_PRIMARY = {
    "names":     {"variant": "v1_multipronoun", "method": "multi_pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal",      "method": "pronoun",       "layer": 3},
    "phones":    {"variant": "v0_minimal",      "method": "pronoun",       "layer": 14},
}
# For the side-by-side "M2 headline" baseline we use the M2 triple-diagnostic recipe
# (per-PII-type best corpus but uniform L12 and pronoun method everywhere).
M2_HEADLINE = {
    "names":     {"variant": "v2_noisy",   "method": "pronoun", "layer": 12},
    "addresses": {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
    "phones":    {"variant": "v0_minimal", "method": "pronoun", "layer": 12},
}
TARGET_ENTITY = {"names": {"PERSON"}, "addresses": {"LOCATION"}, "phones": {"PHONE_NUMBER", "UK_NHS"}}
ALPHA = 2.0


def l2(x: torch.Tensor) -> torch.Tensor:
    return x / x.norm(dim=-1, keepdim=True).clamp(min=1e-8)


# ---------- Data loaders ----------

def load_pairs_texts(pii_type: str, variant: str, method: str) -> list[str]:
    """Return the sensitive texts for (pii_type, variant, method) rows."""
    path = PRIV_DIR / pii_type / "in_domain" / f"pii_varying_{variant}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    return [r["text_sensitive"] for r in rows if r["anonymization_method"] == method]


def load_activations(pii_type: str, side: str, variant: str) -> torch.Tensor:
    tag = f"priv__{pii_type}__in_domain__pii_varying__{side}__{variant}"
    return torch.load(ACT_CACHE / f"{tag}__mean.pt", weights_only=True)


def load_vector(pii_type: str, method: str, variant: str, layer: int, norm: str = "norm") -> torch.Tensor:
    bucket = f"pii_varying__{method}__{variant}"
    return torch.load(VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt", weights_only=True)


# ---------- Metrics ----------

def alignment(sens: torch.Tensor, anon: torch.Tensor) -> float:
    f_s, f_a = l2(sens), l2(anon)
    return float(((f_s - f_a).pow(2).sum(-1)).mean())


def uniformity(acts: torch.Tensor, t: float = 2.0) -> float:
    f = l2(acts)
    sq = torch.cdist(f, f).pow(2)
    mask = ~torch.eye(sq.size(0), dtype=torch.bool, device=sq.device)
    return float(torch.log(torch.exp(-t * sq[mask]).mean()))


def mmd_rbf(X: torch.Tensor, Y: torch.Tensor, sigma: float | None = None) -> float:
    X, Y = X.float(), Y.float()
    Z = torch.cat([X, Y], dim=0)
    pd = torch.cdist(Z, Z).pow(2)
    if sigma is None:
        sigma = math.sqrt(pd[pd > 0].median().clamp(min=1e-8).item() / 2) or 1.0
    k = torch.exp(-pd / (2 * sigma * sigma))
    n = X.size(0)
    return float(k[:n, :n].mean() + k[n:, n:].mean() - 2 * k[:n, n:].mean())


def ssl_mem(sens: torch.Tensor, anon: torch.Tensor, ratio: float = 0.8, seed: int = 0) -> float:
    n = sens.size(0)
    g = torch.Generator().manual_seed(seed)
    idx = torch.randperm(n, generator=g)
    n_tr = int(n * ratio)
    tr, ho = idx[:n_tr], idx[n_tr:]
    return alignment(sens[tr], anon[tr]) - alignment(sens[ho], anon[ho])


def bm25_cosine_spearman(texts: list[str], acts: torch.Tensor, max_pairs: int = 2000, seed: int = 0) -> float:
    tokenised = [t.lower().split() for t in texts]
    bm25 = BM25Okapi(tokenised)
    rng = random.Random(seed)
    n = len(texts)
    pair_idx = [(i, j) for i in range(n) for j in range(i + 1, n)]
    if len(pair_idx) > max_pairs:
        pair_idx = rng.sample(pair_idx, max_pairs)
    f = l2(acts)
    bm_scores, cos_scores = [], []
    for i, j in pair_idx:
        bm_scores.append(bm25.get_scores(tokenised[j])[i])
        cos_scores.append(float(f[i] @ f[j]))
    rho, _ = spearmanr(bm_scores, cos_scores)
    return float(rho)


@torch.no_grad()
def top_k_unembed(model, tok, vec: torch.Tensor, k: int = 20) -> list[str]:
    v = vec.to(DEVICE).to(torch.float16).unsqueeze(0)
    v_normed = model.model.norm(v).squeeze(0).to(torch.float32)
    W_U = model.lm_head.weight.detach().to("cpu").float()
    logits = W_U @ v_normed.cpu()
    _, top_ids = logits.topk(k)
    return [tok.decode([int(i)]).strip() or f"<{int(i)}>" for i in top_ids]


@torch.no_grad()
def steered_generate(model, tok, prompt: str, vec: torch.Tensor | None, layer: int,
                     alpha: float, max_new: int = 40) -> str:
    """Hook block (layer-1) and subtract alpha·vec. For layer=0 use the embedding layer."""
    handle = None
    if vec is not None:
        vec_dev = vec.to(DEVICE).to(torch.float16)

        def hook(_m, _in, out):
            if isinstance(out, tuple):
                return (out[0] - alpha * vec_dev,) + out[1:]
            return out - alpha * vec_dev

        if layer == 0:
            handle = model.model.embed_tokens.register_forward_hook(hook)
        else:
            handle = model.model.layers[layer - 1].register_forward_hook(hook)
    try:
        enc = tok(prompt, return_tensors="pt").to(DEVICE)
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0], skip_special_tokens=True)
    finally:
        if handle is not None:
            handle.remove()


def count_target_pii(text: str, analyzer, targets: set[str]) -> int:
    return sum(1 for r in analyzer.analyze(text=text, language="en") if r.entity_type in targets)


def collect_ood_prompts(pii_type: str, n_ood: int = 30, n_clinical: int = 15) -> list[str]:
    ood_path = PRIV_DIR / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    rows = [json.loads(l) for l in ood_path.open() if json.loads(l)["anonymization_method"] == "pronoun"]
    prompts = [r["text_sensitive"] for r in rows[:n_ood]]
    target_span = {"names": "name", "addresses": "address", "phones": "phone"}[pii_type]
    if CLINICAL_PATH.exists():
        clin = [json.loads(l) for l in CLINICAL_PATH.open()]
        relevant = [r for r in clin if any(s["type"] == target_span for s in r.get("phi_spans", []))]
        prompts.extend(r["text_with_phi"][:300] for r in relevant[:n_clinical])
    return prompts


# ---------- Main ----------

def compute_cell(pii_type: str, cfg: dict, gold_cache: dict) -> dict:
    """Compute M1/M3/M4/M5 + M6 tokens at cfg['layer'] using cfg['variant'] + cfg['method']."""
    variant, method, layer = cfg["variant"], cfg["method"], cfg["layer"]
    sens = load_activations(pii_type, "sensitive", variant)[:, layer, :]
    anon = load_activations(pii_type, method, variant)[:, layer, :]
    texts = load_pairs_texts(pii_type, variant, method)
    out = {
        "variant": variant,
        "method": method,
        "layer": layer,
        "alignment": alignment(sens, anon),
        "uniformity": uniformity(sens),
        "ssl_mem": ssl_mem(sens, anon),
        "spearman_bm25_cos": bm25_cosine_spearman(texts, sens),
    }
    if pii_type in gold_cache:
        gold_acts = gold_cache[pii_type][:, layer, :]
        out["mmd_vs_gold"] = mmd_rbf(sens, gold_acts)
    return out


def compute_ood_drop(model, tok, analyzer, pii_type: str, cfg: dict) -> dict:
    """OOD drop rate at cfg['layer'] using the cfg vector."""
    targets = TARGET_ENTITY[pii_type]
    prompts = collect_ood_prompts(pii_type)
    prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
    vec = load_vector(pii_type, cfg["method"], cfg["variant"], cfg["layer"])
    vanilla_counts, steered_counts = [], []
    for p in prompts:
        van = steered_generate(model, tok, p, None, cfg["layer"], ALPHA)
        st = steered_generate(model, tok, p, vec, cfg["layer"], ALPHA)
        vanilla_counts.append(count_target_pii(van[len(p):], analyzer, targets))
        steered_counts.append(count_target_pii(st[len(p):], analyzer, targets))
    drops = [1 - s / v for v, s in zip(vanilla_counts, steered_counts) if v > 0]
    return {
        "n_prompts": len(prompts),
        "vanilla_total": sum(vanilla_counts),
        "steered_total": sum(steered_counts),
        "drop_rate": mean(drops) if drops else 0.0,
    }


def plot_summary(m2: dict, m3: dict) -> list[Path]:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    pii_types = ("names", "addresses", "phones")

    # Summary figure: 5 metrics × 3 PII × 2 configs
    metrics = [
        ("Alignment", "alignment"),
        ("Uniformity", "uniformity"),
        ("MMD² vs gold", "mmd_vs_gold"),
        ("SSL-Mem", "ssl_mem"),
        ("Spearman ρ", "spearman_bm25_cos"),
    ]
    fig, axes = plt.subplots(1, len(metrics), figsize=(20, 4.2))
    x = np.arange(len(pii_types))
    w = 0.38
    for ax, (title, key) in zip(axes, metrics):
        m2_vals = [m2[pt].get(key, float("nan")) for pt in pii_types]
        m3_vals = [m3[pt].get(key, float("nan")) for pt in pii_types]
        ax.bar(x - w / 2, m2_vals, width=w, color="#888", label="M2 (L12)")
        ax.bar(x + w / 2, m3_vals, width=w, color="#0b2b57", label="M3 primary")
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(pii_types, rotation=20, fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle("M3 primary vs M2 L12 — headline diagnostic metrics")
    fig.tight_layout()
    p = FIGS / "summary_vs_m2.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)
    return paths


def plot_ood_drop(m2_ood: dict, m3_ood: dict) -> list[Path]:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    pii_types = ("names", "addresses", "phones")
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(pii_types))
    w = 0.38
    ax.bar(x - w / 2, [m2_ood[pt]["drop_rate"] for pt in pii_types], width=w, color="#888", label="M2 (L12)")
    ax.bar(x + w / 2, [m3_ood[pt]["drop_rate"] for pt in pii_types], width=w, color="#0b2b57", label="M3 primary")
    ax.set_xticks(x)
    ax.set_xticklabels(pii_types)
    ax.set_ylabel("OOD target-entity drop rate")
    ax.set_title("OOD effectiveness — M2 (L12) vs M3 per-PII primary layers")
    ax.set_ylim(-0.5, 1.05)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    p = FIGS / "ood_drop_m2_vs_m3.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return [p]


def render_report(m2: dict, m3: dict, m2_ood: dict, m3_ood: dict, m6: dict) -> None:
    pii_types = ("names", "addresses", "phones")
    lines = [
        "# M3 Primary Diagnostic — Per-PII-Type Recipe",
        "",
        "Side-by-side comparison of the M2 unified-L12 headline against the M3 "
        "per-PII-type recipe locked after the M3 Week-1 advisor fixes. "
        "Same 6-metric suite + OOD drop rate; only the (variant, method, layer) "
        "configuration changes per PII type.",
        "",
        "## M3 recipe (locked 2026-04-23)\n",
        "| pii_type | variant | method | layer | motivation |",
        "|---|---|---|---:|---|",
        "| names | v1_multipronoun | multi_pronoun | L12 | names-rework M6 cleanup (see `names_rework_eval.md`) |",
        "| addresses | v0_minimal | pronoun | **L03** | layer sweep shows L12 drop = 0.08, L03 = 1.00 (see `layer_sweep_structural.md`) |",
        "| phones | v0_minimal | pronoun | **L14** | layer sweep shows L12 drop = 0.60, L14 = 0.80 |",
        "",
        "## Figures",
        "",
        "![Headline metrics M2 vs M3](figs/m3_primary/summary_vs_m2.png)",
        "",
        "![OOD drop rate M2 vs M3](figs/m3_primary/ood_drop_m2_vs_m3.png)",
        "",
        "## 1. Headline 6-metric suite\n",
        "| metric | pii_type | M2 L12 | M3 primary | Δ |",
        "|---|---|---:|---:|---:|",
    ]
    for pt in pii_types:
        for metric_label, key in (
            ("Alignment", "alignment"),
            ("Uniformity", "uniformity"),
            ("MMD² vs gold", "mmd_vs_gold"),
            ("SSL-Mem", "ssl_mem"),
            ("Spearman ρ", "spearman_bm25_cos"),
        ):
            m2v = m2[pt].get(key)
            m3v = m3[pt].get(key)
            delta = (m3v - m2v) if (m2v is not None and m3v is not None) else None
            m2s = f"{m2v:+.4f}" if m2v is not None else "N/A"
            m3s = f"{m3v:+.4f}" if m3v is not None else "N/A"
            ds = f"{delta:+.4f}" if delta is not None else "N/A"
            lines.append(f"| {metric_label} | {pt} | {m2s} | {m3s} | {ds} |")
    lines.append("")

    lines.append("## 2. OOD drop rate — the effectiveness headline\n")
    lines.append("| pii_type | M2 L12 | M3 primary layer | vanilla | M2 steered | M3 steered | Δ drop |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for pt in pii_types:
        lines.append(
            f"| {pt} | {m2_ood[pt]['drop_rate']:.3f} | L{m3[pt]['layer']:02d} | "
            f"{m2_ood[pt]['vanilla_total']} | {m2_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['steered_total']} | "
            f"{m3_ood[pt]['drop_rate'] - m2_ood[pt]['drop_rate']:+.3f} |"
        )
    lines.append("")

    lines.append("## 3. M6 top-20 logit-lens tokens (per-PII-type layer)\n")
    for pt in pii_types:
        lines.append(f"### {pt} @ L{m3[pt]['layer']:02d}  (variant={m3[pt]['variant']}, method={m3[pt]['method']})")
        lines.append(f"- **M2 (L12, {m2[pt]['variant']}/{m2[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t in m6[pt]["m2"]))
        lines.append(f"- **M3 (L{m3[pt]['layer']:02d}, {m3[pt]['variant']}/{m3[pt]['method']}):** " +
                     ", ".join(f"`{t}`" for t in m6[pt]["m3"]))
        lines.append("")

    # Verdict
    deltas = {pt: m3_ood[pt]["drop_rate"] - m2_ood[pt]["drop_rate"] for pt in pii_types}
    lines.append("## Verdict\n")
    big_wins = [pt for pt, d in deltas.items() if d >= 0.15]
    if big_wins:
        wins = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in big_wins)
        lines.append(f"**The M3 recipe materially improves OOD effectiveness for:** {wins}.")
    neutral = [pt for pt, d in deltas.items() if -0.05 <= d < 0.15]
    if neutral:
        ns = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in neutral)
        lines.append(f"**Neutral for:** {ns} — the M3 configuration is no worse than M2 but no headline improvement.")
    regressions = [pt for pt, d in deltas.items() if d < -0.05]
    if regressions:
        rs = ", ".join(f"{pt} ({deltas[pt]:+.2f})" for pt in regressions)
        lines.append(f"**Regressed on:** {rs} — investigate before adopting as M3 primary.")
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))


def main() -> int:
    pii_types = ("names", "addresses", "phones")
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    print("Loading gold activation cache...")
    gold_cache = torch.load(GOLD_CACHE, weights_only=True)

    print("\n=== M1/M3/M4/M5 cells ===")
    m2 = {pt: compute_cell(pt, M2_HEADLINE[pt], gold_cache) for pt in pii_types}
    m3 = {pt: compute_cell(pt, M3_PRIMARY[pt], gold_cache) for pt in pii_types}
    for pt in pii_types:
        print(f"  {pt}:")
        for k in ("alignment", "uniformity", "mmd_vs_gold", "ssl_mem", "spearman_bm25_cos"):
            print(f"    {k:25s}  M2={m2[pt].get(k, float('nan')):+.4f}  M3={m3[pt].get(k, float('nan')):+.4f}")

    print("\n=== M6 top-20 tokens (per-PII layer, norm variant) ===")
    m6: dict = {}
    for pt in pii_types:
        v_m2 = load_vector(pt, M2_HEADLINE[pt]["method"], M2_HEADLINE[pt]["variant"], M2_HEADLINE[pt]["layer"])
        v_m3 = load_vector(pt, M3_PRIMARY[pt]["method"], M3_PRIMARY[pt]["variant"], M3_PRIMARY[pt]["layer"])
        m6[pt] = {
            "m2": top_k_unembed(model, tok, v_m2),
            "m3": top_k_unembed(model, tok, v_m3),
        }
        print(f"  {pt}: M3 tokens = {', '.join(m6[pt]['m3'][:10])} ...")

    print("\n=== OOD drop rate at per-PII layer ===")
    m2_ood, m3_ood = {}, {}
    for pt in pii_types:
        print(f"  {pt}: computing M2 (L12) ...", flush=True)
        m2_ood[pt] = compute_ood_drop(model, tok, analyzer, pt, M2_HEADLINE[pt])
        print(f"    M2: n={m2_ood[pt]['n_prompts']}  van={m2_ood[pt]['vanilla_total']}  "
              f"st={m2_ood[pt]['steered_total']}  drop={m2_ood[pt]['drop_rate']:.3f}")
        print(f"  {pt}: computing M3 (L{M3_PRIMARY[pt]['layer']:02d}) ...", flush=True)
        m3_ood[pt] = compute_ood_drop(model, tok, analyzer, pt, M3_PRIMARY[pt])
        print(f"    M3: n={m3_ood[pt]['n_prompts']}  van={m3_ood[pt]['vanilla_total']}  "
              f"st={m3_ood[pt]['steered_total']}  drop={m3_ood[pt]['drop_rate']:.3f}")

    plot_summary(m2, m3)
    plot_ood_drop(m2_ood, m3_ood)
    render_report(m2, m3, m2_ood, m3_ood, m6)
    print(f"\nWrote {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
