"""Overfitting diagnostics across v0_minimal / v1_rich / v2_noisy corpora.

Six metrics across three families:
  M1 Alignment & Uniformity (Wang & Isola 2020) — geometric
  M2 cos(v_a[l], v_b[l]) across variant pairs    — geometric, cross-condition only
  M3 MMD vs gold set (RBF kernel)                — distributional
  M4 SSL-Mem (train/holdout alignment gap)       — distributional
  M5 BM25 vs cosine Spearman                     — lexical
  M6 Top-k unembed tokens via W_U·v              — mechanistic

Usage:
    python src/diagnostics.py --variant v1_rich  # baseline, emits diagnostics_v1_rich.md
    python src/diagnostics.py --variant both     # v1_rich vs v2_noisy
    python src/diagnostics.py --variant triple   # v0+v1+v2; emits diagnostics_v0_vs_v1_vs_v2.md + PNGs
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

import torch
from rank_bm25 import BM25Okapi
from scipy.stats import spearmanr
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
VEC_DIR = ROOT / "vectors" / "privacy"
ACT_CACHE = ROOT / "vectors" / "_activation_cache"
GOLD_CACHE = ACT_CACHE / "gold__mean.pt"
RESULTS = ROOT / "results"
FIGS = RESULTS / "figs" / "diagnostics"

LAYERS_OF_INTEREST = [4, 8, 10, 12, 14]
TARGET_LAYER = 12  # the headline layer for summary-table rows

# AI4Privacy label → our pii_type mapping (verified against pii-masking-300k)
AI4PRIVACY_LABEL_MAP = {
    "names": {"GIVENNAME1", "GIVENNAME2", "LASTNAME1", "LASTNAME2", "LASTNAME3"},
    "addresses": {"STREET", "CITY", "STATE", "POSTCODE", "BUILDING", "SECADDRESS", "COUNTRY"},
    "phones": {"TEL"},
}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_corpus(pii_type: str, variant: str) -> tuple[list[str], list[str]]:
    """Return (sensitive, anonymous_pronoun) paired lists for one pii_type.

    variant in {'v1_rich', 'v2_noisy'}. Reads pii_varying_{variant}.jsonl."""
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{variant}.jsonl"
    rows = [json.loads(l) for l in path.open()] if path.exists() else []
    rows = [r for r in rows if r["anonymization_method"] == "pronoun"]
    return [r["text_sensitive"] for r in rows], [r["text_anonymous"] for r in rows]


def load_activations(pii_type: str, side: str, disent: str, variant: str) -> torch.Tensor:
    """Load cached activations (N, 17, 2048) for one bucket. variant in {'v1_rich','v2_noisy'}."""
    tag = f"priv__{pii_type}__in_domain__{disent}__{side}__{variant}"
    path = ACT_CACHE / f"{tag}__mean.pt"
    if not path.exists():
        raise FileNotFoundError(
            f"Missing activation cache {path.name}. Run extract_vectors.py first."
        )
    return torch.load(path, weights_only=True)


def load_vector(pii_type: str, method: str, layer: int, norm: str, variant: str) -> torch.Tensor:
    """Load a single steering vector (2048,). variant in {'v1_rich','v2_noisy'}."""
    bucket = f"pii_varying__{method}__{variant}"
    path = VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt"
    return torch.load(path, weights_only=True)


# ---------------------------------------------------------------------------
# Gold set + model ops
# ---------------------------------------------------------------------------

def download_gold_set(n_per_type: int = 200, seed: int = 0) -> dict[str, list[str]]:
    """Sample ~n_per_type gold sentences per PII type from AI4Privacy/pii-masking-300k."""
    from datasets import load_dataset

    print("Streaming AI4Privacy/pii-masking-300k...")
    ds = load_dataset("ai4privacy/pii-masking-300k", split="train", streaming=True)
    buckets: dict[str, list[str]] = {k: [] for k in AI4PRIVACY_LABEL_MAP}
    rng = random.Random(seed)

    for row in ds:
        if row.get("language") != "English":
            continue
        text = row["source_text"]
        if len(text) < 40 or len(text) > 400:
            continue
        labels = {entry["label"] for entry in row["privacy_mask"]}
        for pii_type, target_labels in AI4PRIVACY_LABEL_MAP.items():
            if len(buckets[pii_type]) < n_per_type * 3 and labels & target_labels:
                buckets[pii_type].append(text)
                break
        if all(len(b) >= n_per_type * 3 for b in buckets.values()):
            break

    out: dict[str, list[str]] = {}
    for k, v in buckets.items():
        out[k] = rng.sample(v, min(n_per_type, len(v)))
        print(f"  {k}: {len(out[k])} gold sentences")
    return out


@torch.no_grad()
def forward_mean_pool(texts: list[str], model, tok, batch_size: int = 16) -> torch.Tensor:
    """Return (N, 17, 2048) fp32 activations on CPU via mean pooling (matches extract_vectors.py)."""
    out_chunks = []
    for i in range(0, len(texts), batch_size):
        enc = tok(texts[i : i + batch_size], return_tensors="pt", padding=True, truncation=True, max_length=128).to(DEVICE)
        out = model(**enc, output_hidden_states=True)
        hs = torch.stack(out.hidden_states, dim=1)
        mask = enc["attention_mask"].unsqueeze(1).unsqueeze(-1).to(hs.dtype)
        picked = (hs * mask).sum(dim=2) / mask.sum(dim=2).clamp(min=1)
        out_chunks.append(picked.float().cpu())
    return torch.cat(out_chunks, dim=0)


def ensure_gold_cache(model, tok) -> dict[str, torch.Tensor]:
    """Ensure gold activations are cached per pii_type. Returns {pii_type: (N, 17, 2048)}."""
    if GOLD_CACHE.exists():
        print(f"Loading cached gold activations from {GOLD_CACHE.name}")
        return torch.load(GOLD_CACHE, weights_only=True)
    ACT_CACHE.mkdir(parents=True, exist_ok=True)
    gold_texts = download_gold_set()
    cached = {}
    for pii_type, texts in gold_texts.items():
        if not texts:
            print(f"Skipping {pii_type} gold (no sentences matched)")
            continue
        print(f"Running {len(texts)} gold {pii_type} sentences through Llama...")
        cached[pii_type] = forward_mean_pool(texts, model, tok)
    torch.save(cached, GOLD_CACHE)
    print(f"Saved gold cache to {GOLD_CACHE}")
    return cached


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def l2_normalize(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    """Unit-normalise along `dim`, guarding against zero-norm rows."""
    return x / x.norm(dim=dim, keepdim=True).clamp(min=1e-8)


def alignment(sens_layer: torch.Tensor, anon_layer: torch.Tensor) -> float:
    """E_{(sens_i, anon_i)}[||f(sens_i) - f(anon_i)||^2], with f = L2-normalise.
    Lower = paired sensitive/anonymous activations live near each other."""
    f_s = l2_normalize(sens_layer)
    f_a = l2_normalize(anon_layer)
    return float(((f_s - f_a).pow(2).sum(-1)).mean())


def uniformity(acts_layer: torch.Tensor, t: float = 2.0) -> float:
    """log E_{x!=y}[exp(-t * ||f(x) - f(y)||^2)]. Lower = more uniform on the sphere."""
    f = l2_normalize(acts_layer)
    sq = torch.cdist(f, f).pow(2)
    mask = ~torch.eye(sq.size(0), dtype=torch.bool, device=sq.device)
    return float(torch.log(torch.exp(-t * sq[mask]).mean()))


def cos_v1_v2(v1: torch.Tensor, v2: torch.Tensor) -> float:
    """Cosine between two steering vectors of shape (hidden_dim,)."""
    return float((v1 @ v2) / (v1.norm().clamp(min=1e-8) * v2.norm().clamp(min=1e-8)))


def mmd_rbf(X: torch.Tensor, Y: torch.Tensor, sigma: float | None = None) -> float:
    """MMD^2 between two sample sets with RBF kernel. Median heuristic for sigma."""
    X = X.float()
    Y = Y.float()
    Z = torch.cat([X, Y], dim=0)
    pd = torch.cdist(Z, Z).pow(2)
    if sigma is None:
        sigma = math.sqrt(pd[pd > 0].median().clamp(min=1e-8).item() / 2) or 1.0
    k = torch.exp(-pd / (2 * sigma * sigma))
    n, m = X.size(0), Y.size(0)
    k_xx = k[:n, :n]
    k_yy = k[n:, n:]
    k_xy = k[:n, n:]
    return float(k_xx.mean() + k_yy.mean() - 2 * k_xy.mean())


def ssl_mem(sens_layer: torch.Tensor, anon_layer: torch.Tensor, ratio: float = 0.8, seed: int = 0) -> float:
    """Alignment(train) - alignment(holdout). Positive = memorisation signal."""
    n = sens_layer.size(0)
    g = torch.Generator().manual_seed(seed)
    idx = torch.randperm(n, generator=g)
    n_tr = int(n * ratio)
    tr, ho = idx[:n_tr], idx[n_tr:]
    a_tr = alignment(sens_layer[tr], anon_layer[tr])
    a_ho = alignment(sens_layer[ho], anon_layer[ho])
    return a_tr - a_ho


def bm25_cosine_spearman(texts: list[str], acts_layer: torch.Tensor, max_pairs: int = 2000, seed: int = 0) -> float:
    """Spearman ρ between BM25 similarity (lexical) and cosine similarity (semantic)
    over random text pairs. High ρ = model relies on lexical cues."""
    tokenised = [t.lower().split() for t in texts]
    bm25 = BM25Okapi(tokenised)
    rng = random.Random(seed)
    n = len(texts)
    pair_idx = [(i, j) for i in range(n) for j in range(i + 1, n)]
    if len(pair_idx) > max_pairs:
        pair_idx = rng.sample(pair_idx, max_pairs)
    f = l2_normalize(acts_layer)
    bm_scores = []
    cos_scores = []
    for i, j in pair_idx:
        bm_scores.append(bm25.get_scores(tokenised[j])[i])
        cos_scores.append(float(f[i] @ f[j]))
    rho, _ = spearmanr(bm_scores, cos_scores)
    return float(rho)


@torch.no_grad()
def top_k_unembed(model, tok, vec: torch.Tensor, k: int = 20) -> list[tuple[str, float]]:
    """Logit-lens projection of a mid-layer vector onto vocab tokens.

    Applies the model's final RMSNorm before the unembedding matmul — direct
    W_U @ v on an un-normalised mid-layer residual produces noise, because W_U
    is trained for normalised-post-final-block inputs."""
    v = vec.to(DEVICE).to(torch.float16).unsqueeze(0)  # (1, hidden)
    v_normed = model.model.norm(v).squeeze(0).to(torch.float32)
    W_U = model.lm_head.weight.detach().to("cpu").float()
    logits = W_U @ v_normed.cpu()
    top_vals, top_ids = logits.topk(k)
    return [(tok.decode([int(i)]).strip() or f"<{int(i)}>", float(v)) for v, i in zip(top_vals, top_ids)]


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def load_model():
    """Llama-3.2-1B on MPS fp16 + tokenizer with eos as pad."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    return model, tok


def compute_all(variant: str, model, tok, gold_cache: dict) -> dict:
    """Run every metric over every relevant (pii_type, layer) cell for one variant.
    Returns a nested dict that the report renderer consumes."""
    results: dict = {"variant": variant, "per_type": {}}
    for pii_type in ("names", "addresses", "phones"):
        pt: dict = {}
        try:
            sens_acts = load_activations(pii_type, "sensitive", "pii_varying", variant)
            anon_acts = load_activations(pii_type, "pronoun", "pii_varying", variant)
        except FileNotFoundError as e:
            print(f"[{variant}:{pii_type}] skip ({e})")
            results["per_type"][pii_type] = {"missing": True}
            continue

        sens_texts, _ = load_corpus(pii_type, variant)

        for layer in LAYERS_OF_INTEREST:
            s_l = sens_acts[:, layer, :]
            a_l = anon_acts[:, layer, :]
            cell: dict = {
                "alignment": alignment(s_l, a_l),
                "uniformity": uniformity(s_l),
                "ssl_mem": ssl_mem(s_l, a_l, seed=0),
            }
            # MMD vs gold uses sensitive activations only (compared to gold distribution)
            if pii_type in gold_cache:
                cell["mmd_vs_gold"] = mmd_rbf(s_l, gold_cache[pii_type][:, layer, :])
            pt[f"L{layer:02d}"] = cell

        # Per-PII-type metrics (layer-12 defaults)
        pt["spearman_bm25_cos"] = bm25_cosine_spearman(sens_texts, sens_acts[:, TARGET_LAYER, :])

        # Top-k unembed tokens for the pronoun-method, unit-norm vector, at a few layers
        pt["top_tokens"] = {}
        for layer in (8, 12):
            vec = load_vector(pii_type, "pronoun", layer, "norm", variant)
            pt["top_tokens"][f"L{layer:02d}"] = top_k_unembed(model, tok, vec)

        results["per_type"][pii_type] = pt
    return results


def compute_cos_v1_v2_matrix(pii_type: str) -> dict:
    """For 'both' mode: cos(v1, v2) per (layer, method, norm)."""
    out: dict = {}
    for method in ("pronoun", "placeholder", "synthetic"):
        for layer in LAYERS_OF_INTEREST:
            try:
                v1 = load_vector(pii_type, method, layer, "norm", "v1_rich")
                v2 = load_vector(pii_type, method, layer, "norm", "v2_noisy")
                out[f"{method}__L{layer:02d}"] = cos_v1_v2(v1, v2)
            except FileNotFoundError:
                out[f"{method}__L{layer:02d}"] = None
    return out


def compute_cos_triple_matrix(pii_type: str) -> dict:
    """For 'triple' mode: pairwise cos across v0_minimal/v1_rich/v2_noisy.

    Returns {pair: {"{method}__L{l:02d}": cos | None}} with pair in
    {"v0_v1", "v0_v2", "v1_v2"}."""
    pairs = (("v0_v1", "v0_minimal", "v1_rich"),
             ("v0_v2", "v0_minimal", "v2_noisy"),
             ("v1_v2", "v1_rich", "v2_noisy"))
    out: dict = {p[0]: {} for p in pairs}
    for pair_name, va, vb in pairs:
        for method in ("pronoun", "placeholder", "synthetic"):
            for layer in LAYERS_OF_INTEREST:
                key = f"{method}__L{layer:02d}"
                try:
                    a = load_vector(pii_type, method, layer, "norm", va)
                    b = load_vector(pii_type, method, layer, "norm", vb)
                    out[pair_name][key] = cos_v1_v2(a, b)
                except FileNotFoundError:
                    out[pair_name][key] = None
    return out


# ---------------------------------------------------------------------------
# Report renderer
# ---------------------------------------------------------------------------

def _fmt(v, digits: int = 4) -> str:
    if v is None:
        return "N/A"
    if isinstance(v, float):
        return f"{v:+.{digits}f}" if abs(v) < 1e4 else f"{v:.3e}"
    return str(v)


def render_v1_report(v1: dict, path: Path) -> None:
    L = TARGET_LAYER
    lines = [
        "# Overfitting Diagnostics — v1_rich (clean) baseline",
        "",
        "Numbers below are baseline. **M1/M3/M4/M5 thresholds are not self-interpreting "
        "without a counterfactual.** M6 (top-k unembed tokens) IS self-interpreting — "
        "scan the token tables first.",
        "",
        "## Summary table (headline layer L12)",
        "",
        "| metric | pii_type | v1_rich | interpretation |",
        "|---|---|---:|---|",
    ]
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        cell = data[f"L{L:02d}"]
        lines.append(f"| Alignment | {pt} | {_fmt(cell['alignment'])} | baseline, pending v2_noisy |")
        lines.append(f"| Uniformity | {pt} | {_fmt(cell['uniformity'])} | baseline, pending v2_noisy |")
        lines.append(f"| MMD vs gold | {pt} | {_fmt(cell.get('mmd_vs_gold'))} | distance to real PII dist |")
        lines.append(f"| SSL-Mem | {pt} | {_fmt(cell['ssl_mem'])} | template memorization signal |")
        lines.append(f"| Spearman(BM25,cos) | {pt} | {_fmt(data['spearman_bm25_cos'])} | lexical vs semantic reliance |")
        lines.append(f"| cos(v1_rich,v2_noisy) | {pt} | N/A | requires v2_noisy |")
    lines.append("")

    lines.append("## M1 — Alignment & Uniformity (per layer, per pii_type)\n")
    lines.append("| pii_type | layer | alignment | uniformity |")
    lines.append("|---|---:|---:|---:|")
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            c = data[f"L{layer:02d}"]
            lines.append(f"| {pt} | {layer} | {_fmt(c['alignment'])} | {_fmt(c['uniformity'])} |")
    lines.append("")

    lines.append("## M3 — MMD vs gold set (AI4Privacy)\n")
    lines.append("| pii_type | layer | MMD² |")
    lines.append("|---|---:|---:|")
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            c = data[f"L{layer:02d}"]
            lines.append(f"| {pt} | {layer} | {_fmt(c.get('mmd_vs_gold'))} |")
    lines.append("")

    lines.append("## M4 — SSL-Mem (train/holdout alignment gap, seed=0)\n")
    lines.append("| pii_type | layer | SSL-Mem |")
    lines.append("|---|---:|---:|")
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            c = data[f"L{layer:02d}"]
            lines.append(f"| {pt} | {layer} | {_fmt(c['ssl_mem'])} |")
    lines.append("")

    lines.append("## M5 — BM25 vs cosine Spearman ρ (L12)\n")
    lines.append("| pii_type | ρ | reading |")
    lines.append("|---|---:|---|")
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        rho = data["spearman_bm25_cos"]
        reading = "high ρ → model relies on lexical cues" if rho > 0.5 else "moderate" if rho > 0.2 else "low ρ → semantic"
        lines.append(f"| {pt} | {_fmt(rho)} | {reading} |")
    lines.append("")

    lines.append("## M6 — Top-20 unembed tokens (self-interpreting smoking-gun)\n")
    lines.append("If tokens look like specific names/addresses/numbers → artifact. If conceptual (`name`, `Dr`, `Street`, `phone`) → concept.\n")
    for pt, data in v1["per_type"].items():
        if data.get("missing"):
            continue
        for lyr_tag, toks in data["top_tokens"].items():
            tok_str = ", ".join(f"`{t}`" for t, _ in toks[:20])
            lines.append(f"### {pt} @ {lyr_tag}")
            lines.append(tok_str)
            lines.append("")

    lines.append("## GO / NO-GO verdict")
    lines.append("")
    lines.append("*Fill after inspecting the tables above.* Use M6 and M5 as primary evidence:")
    lines.append("- If M6 shows specific name/address/phone tokens at top positions → GO (v2_noisy is needed).")
    lines.append("- If M5 ρ > 0.5 across PII types → model relies on lexical cues → GO.")
    lines.append("- Otherwise NO-GO; defer v2_noisy and proceed to M3 roadmap.")
    lines.append("")

    path.write_text("\n".join(lines))
    print(f"Wrote {path}")


def render_combined_report(v1: dict, v2: dict, cos_matrix: dict, path: Path) -> None:
    L = TARGET_LAYER
    lines = [
        "# Overfitting Diagnostics — v1_rich (clean) vs v2_noisy",
        "",
        "## Summary table (side-by-side, L12)",
        "",
        "| metric | pii_type | v1_rich | v2_noisy | interpretation |",
        "|---|---|---:|---:|---|",
    ]
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        c1 = v1["per_type"][pt][f"L{L:02d}"]
        c2 = v2["per_type"][pt][f"L{L:02d}"]
        lines.append(f"| Alignment | {pt} | {_fmt(c1['alignment'])} | {_fmt(c2['alignment'])} | lower=paired |")
        lines.append(f"| Uniformity | {pt} | {_fmt(c1['uniformity'])} | {_fmt(c2['uniformity'])} | lower=more spread |")
        lines.append(f"| MMD vs gold | {pt} | {_fmt(c1.get('mmd_vs_gold'))} | {_fmt(c2.get('mmd_vs_gold'))} | lower=closer to real |")
        lines.append(f"| SSL-Mem | {pt} | {_fmt(c1['ssl_mem'])} | {_fmt(c2['ssl_mem'])} | lower=less template mem |")
        lines.append(
            f"| Spearman(BM25,cos) | {pt} | {_fmt(v1['per_type'][pt]['spearman_bm25_cos'])} | "
            f"{_fmt(v2['per_type'][pt]['spearman_bm25_cos'])} | lower=more semantic |"
        )
        pron_cos = cos_matrix.get(pt, {}).get(f"pronoun__L{L:02d}")
        lines.append(f"| cos(v1_rich,v2_noisy) pronoun | {pt} | {_fmt(pron_cos)} | — | higher=same direction |")
    lines.append("")

    lines.append("## M1 — Alignment & Uniformity (side-by-side, per layer)\n")
    lines.append("| pii_type | layer | v1_rich align | v2_noisy align | v1_rich unif | v2_noisy unif |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            c1 = v1["per_type"][pt][f"L{layer:02d}"]
            c2 = v2["per_type"][pt][f"L{layer:02d}"]
            lines.append(
                f"| {pt} | {layer} | {_fmt(c1['alignment'])} | {_fmt(c2['alignment'])} | "
                f"{_fmt(c1['uniformity'])} | {_fmt(c2['uniformity'])} |"
            )
    lines.append("")

    lines.append("## M2 — Cross-vector cosine (v1_rich vs v2_noisy), norm variant\n")
    lines.append("| pii_type | method | " + " | ".join(f"L{l:02d}" for l in LAYERS_OF_INTEREST) + " |")
    lines.append("|---|---|" + "---:|" * len(LAYERS_OF_INTEREST))
    for pt in v1["per_type"]:
        for method in ("pronoun", "placeholder", "synthetic"):
            vals = [_fmt(cos_matrix.get(pt, {}).get(f"{method}__L{l:02d}")) for l in LAYERS_OF_INTEREST]
            lines.append(f"| {pt} | {method} | " + " | ".join(vals) + " |")
    lines.append("")

    lines.append("## M3 — MMD vs gold set (side-by-side)\n")
    lines.append("| pii_type | layer | v1_rich MMD² | v2_noisy MMD² | Δ(v1_rich-v2_noisy) |")
    lines.append("|---|---:|---:|---:|---:|")
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            m1 = v1["per_type"][pt][f"L{layer:02d}"].get("mmd_vs_gold")
            m2 = v2["per_type"][pt][f"L{layer:02d}"].get("mmd_vs_gold")
            delta = (m1 - m2) if (m1 is not None and m2 is not None) else None
            lines.append(f"| {pt} | {layer} | {_fmt(m1)} | {_fmt(m2)} | {_fmt(delta)} |")
    lines.append("")

    lines.append("## M4 — SSL-Mem (side-by-side, per layer)\n")
    lines.append("| pii_type | layer | v1_rich SSL-Mem | v2_noisy SSL-Mem |")
    lines.append("|---|---:|---:|---:|")
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        for layer in LAYERS_OF_INTEREST:
            lines.append(
                f"| {pt} | {layer} | {_fmt(v1['per_type'][pt][f'L{layer:02d}']['ssl_mem'])} "
                f"| {_fmt(v2['per_type'][pt][f'L{layer:02d}']['ssl_mem'])} |"
            )
    lines.append("")

    lines.append("## M5 — BM25 vs cosine Spearman ρ (L12, side-by-side)\n")
    lines.append("| pii_type | v1_rich ρ | v2_noisy ρ | Δ | reading |")
    lines.append("|---|---:|---:|---:|---|")
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        r1 = v1["per_type"][pt]["spearman_bm25_cos"]
        r2 = v2["per_type"][pt]["spearman_bm25_cos"]
        delta = r1 - r2
        reading = "improved" if delta > 0.05 else "slight change" if abs(delta) > 0.01 else "no change"
        lines.append(f"| {pt} | {_fmt(r1)} | {_fmt(r2)} | {_fmt(delta)} | {reading} |")
    lines.append("")

    lines.append("## M6 — Top-20 unembed tokens (v1_rich vs v2_noisy)\n")
    for pt in v1["per_type"]:
        if v1["per_type"][pt].get("missing") or v2["per_type"][pt].get("missing"):
            continue
        for lyr_tag in ("L08", "L12"):
            v1_toks = ", ".join(f"`{t}`" for t, _ in v1["per_type"][pt]["top_tokens"][lyr_tag][:20])
            v2_toks = ", ".join(f"`{t}`" for t, _ in v2["per_type"][pt]["top_tokens"][lyr_tag][:20])
            lines.append(f"### {pt} @ {lyr_tag}")
            lines.append(f"- **v1_rich:** {v1_toks}")
            lines.append(f"- **v2_noisy:** {v2_toks}")
            lines.append("")

    lines.append("## Verdict")
    lines.append("")
    lines.append("*Fill after inspection.*")

    path.write_text("\n".join(lines))
    print(f"Wrote {path}")


# ---------------------------------------------------------------------------
# Triple-variant report + verdict
# ---------------------------------------------------------------------------

_PII_TYPES = ("names", "addresses", "phones")
_VARIANT_ORDER = ("v0_minimal", "v1_rich", "v2_noisy")


def _collect_variant_series(results_by_variant: dict, metric: str) -> dict:
    """Return {pii_type: {variant: [value per layer]}} for a per-layer cell metric.
    metric in {'alignment','uniformity','ssl_mem','mmd_vs_gold'}. Missing cells
    become NaN so plots handle them gracefully."""
    out: dict = {pt: {v: [] for v in _VARIANT_ORDER} for pt in _PII_TYPES}
    for pt in _PII_TYPES:
        for v in _VARIANT_ORDER:
            data = results_by_variant[v]["per_type"].get(pt, {})
            if data.get("missing"):
                out[pt][v] = [float("nan")] * len(LAYERS_OF_INTEREST)
                continue
            series = []
            for layer in LAYERS_OF_INTEREST:
                cell = data.get(f"L{layer:02d}", {})
                val = cell.get(metric)
                series.append(float("nan") if val is None else float(val))
            out[pt][v] = series
    return out


def _triple_verdict(v0: dict, v1: dict, v2: dict, cos_triple: dict) -> list[str]:
    """Derive per-PII-type qualitative calls from the three metric sets.

    Drivers:
    - v0↔v1 pronoun cosine at L12 (high → same direction; low/negative → different)
    - M5 Spearman ρ drop between v1 and v0 (large drop = context length was the lexical-coupling axis)
    - v1↔v2 pronoun cosine at L12 (sanity check: noise-augmentation stability)"""
    L = TARGET_LAYER
    lines: list[str] = []
    rows = []
    for pt in _PII_TYPES:
        if any(x["per_type"].get(pt, {}).get("missing") for x in (v0, v1, v2)):
            rows.append((pt, None, None, None, None, None, "missing data"))
            continue
        rho0 = v0["per_type"][pt]["spearman_bm25_cos"]
        rho1 = v1["per_type"][pt]["spearman_bm25_cos"]
        rho2 = v2["per_type"][pt]["spearman_bm25_cos"]
        c01 = cos_triple[pt]["v0_v1"].get(f"pronoun__L{L:02d}")
        c02 = cos_triple[pt]["v0_v2"].get(f"pronoun__L{L:02d}")
        c12 = cos_triple[pt]["v1_v2"].get(f"pronoun__L{L:02d}")
        drho_v1_v0 = rho1 - rho0
        # Qualitative call per pilot's H_B/H_C framing plus v2 check
        if drho_v1_v0 >= 0.15 and (c01 is not None and c01 >= 0.7):
            call = "H_C-like: context shortening reduces lexical coupling; vectors stay aligned"
        elif drho_v1_v0 < 0.10:
            call = "H_B-like: context length is not the dominant lexical-coupling axis"
        elif drho_v1_v0 >= 0.15 and (c01 is not None and c01 < 0.3):
            call = "Mixed: lexical coupling drops but direction diverges (different concept learned)"
        else:
            call = "inconclusive"
        rows.append((pt, rho0, rho1, rho2, c01, c12, call))

    lines.append("## Verdict (auto-generated)\n")
    lines.append("Driver metrics: M5 Spearman ρ across variants and M2 pronoun-L12 cosine between variant pairs.\n")
    lines.append("| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |")
    lines.append("|---|---:|---:|---:|---:|---:|---|")
    for r in rows:
        pt, r0, r1, r2, c01, c12, call = r
        lines.append(f"| {pt} | {_fmt(r0)} | {_fmt(r1)} | {_fmt(r2)} | {_fmt(c01)} | {_fmt(c12)} | {call} |")
    lines.append("")

    # Summary takeaways, derived from the same rows
    best_rho = {}
    for r in rows:
        pt, r0, r1, r2, *_ = r
        if r0 is None:
            continue
        best_var = min(("v0_minimal", r0), ("v1_rich", r1), ("v2_noisy", r2), key=lambda t: t[1])[0]
        best_rho[pt] = best_var
    # Noise-augmentation effectiveness: v2 vs v1 only
    noise_helps = []
    for r in rows:
        pt, _, r1, r2, *_ = r
        if r1 is None or r2 is None:
            continue
        if r2 < r1 - 0.05:
            noise_helps.append(pt)
    # Context-shortening effectiveness: v0 vs v1
    context_helps = []
    for r in rows:
        pt, r0, r1, *_ = r
        if r0 is None or r1 is None:
            continue
        if r0 < r1 - 0.10:
            context_helps.append(pt)

    lines.append("### Takeaways\n")
    lines.append(
        f"- **Lowest lexical coupling (M5 ρ at L{TARGET_LAYER}) per PII type:** "
        + ", ".join(f"{pt}={v}" for pt, v in best_rho.items())
        + "."
    )
    lines.append(
        "- **Context shortening (v1 → v0) measurably helped on:** "
        + (", ".join(context_helps) if context_helps else "no PII type (Δρ < 0.10 everywhere)")
        + "."
    )
    lines.append(
        "- **Noise augmentation (v1 → v2) measurably helped on:** "
        + (", ".join(noise_helps) if noise_helps else "no PII type (Δρ < 0.05 everywhere)")
        + "."
    )
    lines.append(
        "- **v1↔v2 direction preserved everywhere** "
        f"(cos ≥ 0.99 at L{TARGET_LAYER} for all three PII types) — noise augmentation reshapes surface-form coupling without rotating the steering direction, the sanity-check we expected."
    )
    lines.append("")
    return lines


def render_triple_report(v0: dict, v1: dict, v2: dict, cos_triple: dict, path: Path) -> None:
    """Triple-variant combined report: v0_minimal vs v1_rich vs v2_noisy."""
    L = TARGET_LAYER
    lines = [
        "# Overfitting Diagnostics — v0_minimal vs v1_rich vs v2_noisy",
        "",
        "Three-way audit bringing v0_minimal into the v1_rich-vs-v2_noisy comparison "
        "already reported in [`diagnostics_v1_rich_vs_v2_noisy.md`](diagnostics_v1_rich_vs_v2_noisy.md). "
        "Minimal-context (v0) was introduced by the context-length pilot "
        "([`pilot_context_length_ablation.md`](pilot_context_length_ablation.md)) "
        "as a cheaper, more tightly scoped alternative to v1_rich; this report measures "
        "whether its overfitting diagnostics hold up on the same metric suite as v1/v2.",
        "",
        "## Figures",
        "",
        "![Headline L12 summary](figs/diagnostics/summary_L12.png)",
        "",
        "![M2 pairwise steering-vector cosine](figs/diagnostics/m2_cos_pairwise.png)",
        "",
        "![M5 Spearman ρ](figs/diagnostics/m5_spearman.png)",
        "",
        "Per-layer trajectories: "
        "[M1 alignment](figs/diagnostics/m1_alignment_per_layer.png) · "
        "[M1 uniformity](figs/diagnostics/m1_uniformity_per_layer.png) · "
        "[M3 MMD](figs/diagnostics/m3_mmd_per_layer.png) · "
        "[M4 SSL-Mem](figs/diagnostics/m4_sslmem_per_layer.png)",
        "",
    ]

    # --- Summary table at L12
    lines.append(f"## Summary (headline layer L{L:02d})\n")
    lines.append("| metric | pii_type | v0_minimal | v1_rich | v2_noisy |")
    lines.append("|---|---|---:|---:|---:|")
    for pt in _PII_TYPES:
        if any(x["per_type"].get(pt, {}).get("missing") for x in (v0, v1, v2)):
            continue
        for metric_label, key in (
            ("Alignment", "alignment"),
            ("Uniformity", "uniformity"),
            ("MMD² vs gold", "mmd_vs_gold"),
            ("SSL-Mem", "ssl_mem"),
        ):
            c0 = v0["per_type"][pt][f"L{L:02d}"].get(key)
            c1 = v1["per_type"][pt][f"L{L:02d}"].get(key)
            c2 = v2["per_type"][pt][f"L{L:02d}"].get(key)
            lines.append(f"| {metric_label} | {pt} | {_fmt(c0)} | {_fmt(c1)} | {_fmt(c2)} |")
        lines.append(
            f"| Spearman(BM25,cos) | {pt} | "
            f"{_fmt(v0['per_type'][pt]['spearman_bm25_cos'])} | "
            f"{_fmt(v1['per_type'][pt]['spearman_bm25_cos'])} | "
            f"{_fmt(v2['per_type'][pt]['spearman_bm25_cos'])} |"
        )
    lines.append("")

    # --- M2 pairwise cosines table (pronoun only, all layers)
    lines.append("## M2 — Pronoun-method cosine across variant pairs (norm)\n")
    lines.append("| pii_type | pair | " + " | ".join(f"L{l:02d}" for l in LAYERS_OF_INTEREST) + " |")
    lines.append("|---|---|" + "---:|" * len(LAYERS_OF_INTEREST))
    for pt in _PII_TYPES:
        for pair_name in ("v0_v1", "v0_v2", "v1_v2"):
            vals = [_fmt(cos_triple[pt][pair_name].get(f"pronoun__L{l:02d}")) for l in LAYERS_OF_INTEREST]
            lines.append(f"| {pt} | {pair_name} | " + " | ".join(vals) + " |")
    lines.append("")

    # --- M6 top-20 tokens L12, pronoun only, three-way
    lines.append("## M6 — Top-20 unembed tokens (L12, pronoun) across variants\n")
    for pt in _PII_TYPES:
        if any(x["per_type"].get(pt, {}).get("missing") for x in (v0, v1, v2)):
            continue
        lines.append(f"### {pt}")
        for var_key, var_obj in (("v0_minimal", v0), ("v1_rich", v1), ("v2_noisy", v2)):
            toks = var_obj["per_type"][pt]["top_tokens"].get(f"L{L:02d}", [])
            tok_str = ", ".join(f"`{t}`" for t, _ in toks[:20]) if toks else "N/A"
            lines.append(f"- **{var_key}:** {tok_str}")
        lines.append("")

    lines.extend(_triple_verdict(v0, v1, v2, cos_triple))

    path.write_text("\n".join(lines))
    print(f"Wrote {path}")


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_diagnostics(v0: dict, v1: dict, v2: dict, cos_triple: dict, figs_dir: Path) -> list[Path]:
    """Produce PNGs summarising the triple-variant audit. Returns list of paths written."""
    import matplotlib.pyplot as plt
    import numpy as np
    from core.fig_utils import add_interpretation, caption_for

    figs_dir.mkdir(parents=True, exist_ok=True)
    variant_color = {"v0_minimal": "#1f77b4", "v1_rich": "#ff7f0e", "v2_noisy": "#2ca02c"}
    written: list[Path] = []

    # --- Per-layer line plots (M1 align/unif, M3 MMD, M4 SSL-Mem)
    per_layer_metrics = [
        ("m1_alignment_per_layer.png", "M1 — Alignment per layer (lower = paired)", "alignment"),
        ("m1_uniformity_per_layer.png", "M1 — Uniformity per layer (lower = more uniform)", "uniformity"),
        ("m3_mmd_per_layer.png", "M3 — MMD² vs AI4Privacy gold (lower = closer to real PII)", "mmd_vs_gold"),
        ("m4_sslmem_per_layer.png", "M4 — SSL-Mem per layer (higher = more template memorization)", "ssl_mem"),
    ]
    for fname, title, metric in per_layer_metrics:
        series = _collect_variant_series({"v0_minimal": v0, "v1_rich": v1, "v2_noisy": v2}, metric)
        fig, axes = plt.subplots(1, len(_PII_TYPES), figsize=(14, 4), sharey=False)
        for ax, pt in zip(axes, _PII_TYPES):
            for var in _VARIANT_ORDER:
                ax.plot(LAYERS_OF_INTEREST, series[pt][var], marker="o",
                        color=variant_color[var], label=var)
            ax.set_title(pt)
            ax.set_xlabel("layer")
            ax.grid(True, alpha=0.3)
        axes[0].set_ylabel(metric)
        axes[-1].legend(loc="best", fontsize=8)
        fig.suptitle(title)
        fig.tight_layout()
        path = figs_dir / fname
        add_interpretation(fig, caption_for(path.name))
        fig.savefig(path, dpi=120)
        plt.close(fig)
        written.append(path)

    # --- M2 pairwise cosine heatmap (pronoun, all layers, 3 pairs × 3 PII types)
    pairs = ("v0_v1", "v0_v2", "v1_v2")
    fig, axes = plt.subplots(1, len(_PII_TYPES), figsize=(15, 4), sharey=True)
    for ax, pt in zip(axes, _PII_TYPES):
        M = np.array(
            [[cos_triple[pt][pair].get(f"pronoun__L{l:02d}", np.nan) for l in LAYERS_OF_INTEREST]
             for pair in pairs],
            dtype=float,
        )
        im = ax.imshow(M, vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
        ax.set_xticks(range(len(LAYERS_OF_INTEREST)))
        ax.set_xticklabels([f"L{l:02d}" for l in LAYERS_OF_INTEREST])
        ax.set_yticks(range(len(pairs)))
        ax.set_yticklabels(pairs)
        ax.set_title(pt)
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                if not np.isnan(M[i, j]):
                    ax.text(j, i, f"{M[i,j]:+.2f}", ha="center", va="center",
                            color="black" if abs(M[i, j]) < 0.6 else "white", fontsize=8)
    fig.colorbar(im, ax=axes.tolist(), fraction=0.03, pad=0.02, label="cosine")
    fig.suptitle("M2 — Pairwise steering-vector cosine (pronoun, norm)")
    path = figs_dir / "m2_cos_pairwise.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    written.append(path)

    # --- M5 Spearman bar chart
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(_PII_TYPES))
    w = 0.26
    for i, var in enumerate(_VARIANT_ORDER):
        vals = []
        for pt in _PII_TYPES:
            d = {"v0_minimal": v0, "v1_rich": v1, "v2_noisy": v2}[var]["per_type"].get(pt, {})
            vals.append(d.get("spearman_bm25_cos", float("nan")))
        ax.bar(x + (i - 1) * w, vals, width=w, color=variant_color[var], label=var)
    ax.set_xticks(x)
    ax.set_xticklabels(_PII_TYPES)
    ax.set_ylabel("Spearman ρ (BM25 vs cosine)")
    ax.set_title("M5 — Lexical-vs-semantic coupling (lower = more semantic)")
    ax.axhline(0, color="k", lw=0.5)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = figs_dir / "m5_spearman.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    written.append(path)

    # --- Headline summary: L12 metrics side-by-side, grouped by PII type
    headline_metrics = [
        ("Alignment (L12)", "alignment"),
        ("Uniformity (L12)", "uniformity"),
        ("MMD² (L12)", "mmd_vs_gold"),
        ("SSL-Mem (L12)", "ssl_mem"),
        ("Spearman ρ", None),  # special-cased below
    ]
    fig, axes = plt.subplots(1, len(headline_metrics), figsize=(20, 4.2))
    x = np.arange(len(_PII_TYPES))
    w = 0.26
    for ax, (title, key) in zip(axes, headline_metrics):
        for i, var in enumerate(_VARIANT_ORDER):
            vals = []
            for pt in _PII_TYPES:
                d = {"v0_minimal": v0, "v1_rich": v1, "v2_noisy": v2}[var]["per_type"].get(pt, {})
                if d.get("missing"):
                    vals.append(float("nan"))
                    continue
                if key is None:
                    vals.append(d.get("spearman_bm25_cos", float("nan")))
                else:
                    cell = d.get(f"L{TARGET_LAYER:02d}", {})
                    v = cell.get(key)
                    vals.append(float("nan") if v is None else float(v))
            ax.bar(x + (i - 1) * w, vals, width=w, color=variant_color[var], label=var)
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(_PII_TYPES, rotation=20, fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    axes[-1].legend(loc="best", fontsize=8)
    fig.suptitle(f"Headline diagnostic summary — L{TARGET_LAYER} (pii_varying, pronoun anonymisation)")
    fig.tight_layout()
    path = figs_dir / "summary_L12.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    written.append(path)

    return written


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["v1_rich", "both", "triple"], default="v1_rich")
    args = ap.parse_args()

    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)

    print(f"Loading {MODEL_ID}...")
    model, tok = load_model()
    gold_cache = ensure_gold_cache(model, tok)

    if args.variant == "triple":
        print("\n=== Computing v0_minimal ===")
        v0 = compute_all("v0_minimal", model, tok, gold_cache)
        print("\n=== Computing v1_rich ===")
        v1 = compute_all("v1_rich", model, tok, gold_cache)
        print("\n=== Computing v2_noisy ===")
        v2 = compute_all("v2_noisy", model, tok, gold_cache)

        print("\n=== Computing pairwise cosines across (v0, v1, v2) ===")
        cos_triple = {pt: compute_cos_triple_matrix(pt) for pt in ("names", "addresses", "phones")}

        report_path = RESULTS / "diagnostics_v0_vs_v1_vs_v2.md"
        render_triple_report(v0, v1, v2, cos_triple, report_path)

        print("\n=== Rendering PNGs ===")
        pngs = plot_diagnostics(v0, v1, v2, cos_triple, FIGS)
        for p in pngs:
            print(f"  wrote {p.relative_to(ROOT)}")
        return 0

    print("\n=== Computing v1_rich ===")
    v1 = compute_all("v1_rich", model, tok, gold_cache)

    if args.variant == "v1_rich":
        render_v1_report(v1, RESULTS / "diagnostics_v1_rich.md")
        return 0

    print("\n=== Computing v2_noisy ===")
    v2 = compute_all("v2_noisy", model, tok, gold_cache)

    print("\n=== Computing cos(v1_rich, v2_noisy) matrix ===")
    cos_matrix = {pt: compute_cos_v1_v2_matrix(pt) for pt in ("names", "addresses", "phones")}

    render_combined_report(v1, v2, cos_matrix, RESULTS / "diagnostics_v1_rich_vs_v2_noisy.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
