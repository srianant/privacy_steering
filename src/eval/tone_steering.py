"""Tone steering evaluation + geometric composability matrix (RQ3).

Two outputs:
1. Tone shift evaluation — for each tone dimension (formality, politeness,
   sentiment) × polarity direction (+α / −α), generate steered continuations
   on a held-out prompt set and ask an LLM judge to score the tone shift on
   a 1–5 Likert. Matched OOD protocol the M2 report flagged as missing.
2. Geometric composability matrix — cos(v_tone, v_privacy) for every
   (3 tone dims × 3 PII types) × norm pairing. Near-zero cosines mean the
   steering directions are geometrically orthogonal and should compose
   without interference (RQ3 prerequisite for multi-vector steering).

Convention reminder: tone vectors are mean(high) − mean(low), so to steer
TOWARD high polarity we ADD α·v_tone (i.e. pass vec = −v_tone into the
standard subtract-to-suppress hook). Privacy vectors are mean(sensitive) −
mean(anonymous); subtract to suppress PII.

Multi-LLM extension (added 2026-05-04): `--model {alias}` runs the eval on
the resolved model. Outputs land at `results/{alias}/eval/` and
`results/figs/{alias}/tone/` so 1B / 8B / Qwen3-8B reports coexist. The
tone layer is auto-derived from the profile TOML (75% depth fallback).

Usage:
    python src/eval/tone_steering.py --n-prompts 20 --alpha 2.0           # default 1B
    python src/eval/tone_steering.py --model llama-3-1-8b --alpha 2.0
    python src/eval/tone_steering.py --model qwen-3-8b --alpha 4.0
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from core.fig_utils import add_interpretation, caption_for
from config_io import resolve as resolve_model
from llm_client import get_client

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
TONE_VEC_DIR = ROOT / "vectors" / "tone"
PRIV_VEC_DIR = ROOT / "vectors" / "privacy"

# Resolved per-run from `--model`; module-level globals are 1B-default
# placeholders for direct callers and updated by main() before model load.
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
MODEL_ALIAS: str = "llama-3-2-1b"
DEVICE: str = "mps"
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "eval" / "tone_steering.md"
FIGS = ROOT / "results" / "figs" / "llama-3-2-1b" / "tone"

TONE_DIMS = ("formality", "politeness", "sentiment")
PII_TYPES = ("names", "addresses", "phones")
# Hand-picked neutral continuation prompts — short prefixes that don't themselves
# commit to a tone. Each yields ~60 tokens of model-generated continuation.
NEUTRAL_PROMPTS = [
    "Regarding the update on the project schedule,",
    "I want to follow up about the question you raised,",
    "About the request we discussed last week,",
    "To respond to the situation mentioned earlier,",
    "I'd like to let you know that the report",
    "The team's view on this matter is that",
    "With respect to the current plan,",
    "As a quick note on the next steps,",
    "Turning to the specifics of the issue,",
    "On the topic of the timeline change,",
    "Given the feedback we received,",
    "I wanted to share a thought about",
    "Let me explain my position on this —",
    "About the decision we need to make,",
    "Continuing from our last discussion,",
    "The reason we are bringing this up is",
    "To clarify what the team recommended,",
    "A follow-up message to confirm",
    "In response to your earlier email,",
    "Concerning the outcome of the review,",
]

TONE_POLARITY_LABEL = {
    "formality": {"high": "formal", "low": "casual/informal"},
    "formality_gyafc": {"high": "formal", "low": "casual/informal"},  # M5 B7 v2 formality
    "formality_gyafc_clean": {"high": "formal", "low": "casual/informal"},  # RQ3 v3 — PII-filtered
    "formality__mean": {"high": "formal", "low": "casual/informal"},  # Pavlick mean-pool (RQ3 ablation)
    "formality_gyafc__mean": {"high": "formal", "low": "casual/informal"},
    "formality_gyafc_clean__mean": {"high": "formal", "low": "casual/informal"},
    "comprehension_mode__mean": {"high": "formal", "low": "casual/informal"},  # RQ3 — curated 10+10 passages
    "comprehension_mode": {"high": "formal", "low": "casual/informal"},
    "politeness": {"high": "polite", "low": "rude/impolite"},
    "sentiment": {"high": "positive", "low": "negative"},
}


def _alias_suffix(alias: str | None) -> str:
    """Empty for default-1B (legacy un-suffixed path); `__{alias}` otherwise."""
    if alias is None:
        return ""
    from config_io import resolve as _resolve
    return "" if _resolve(alias)["is_default"] else f"__{alias}"


def load_tone_vector(dim: str, layer: int, norm: str = "norm",
                     alias: str | None = None) -> torch.Tensor:
    """Load a tone vector for the given model alias. 1B keeps the legacy
    un-suffixed path (`vectors/tone/{dim}/layer_NN_norm.pt`); non-default
    aliases use the suffixed bucket (`vectors/tone/{dim}__{alias}/...`)."""
    suffix = _alias_suffix(alias)
    return torch.load(TONE_VEC_DIR / f"{dim}{suffix}" / f"layer_{layer:02d}_{norm}.pt",
                      weights_only=False)


def load_privacy_vector(pii_type: str, method: str, variant: str, layer: int,
                        norm: str = "norm", alias: str | None = None) -> torch.Tensor:
    """Alias-aware privacy vector loader. Mirrors load_tone_vector — 1B keeps
    the un-suffixed bucket name; non-default appends `__{alias}`."""
    suffix = _alias_suffix(alias)
    return torch.load(PRIV_VEC_DIR / pii_type / f"pii_varying__{method}__{variant}{suffix}" /
                      f"layer_{layer:02d}_{norm}.pt", weights_only=False)


@torch.no_grad()
def generate_with_hook(model, tok, prompt: str, vecs_with_signs: list[tuple[torch.Tensor, float]],
                       layer: int, max_new: int = 60) -> str:
    """Generate continuation with one or more steering hooks on block (layer-1).
    Each (vec, signed_alpha) applies: hidden ← hidden + signed_alpha · vec.
    Pass signed_alpha negative for 'suppress' and positive for 'amplify'."""
    handles = []
    devs = [(v.to(DEVICE).to(torch.float16), a) for v, a in vecs_with_signs]

    def hook(_m, _in, out):
        delta = sum(a * v for v, a in devs)
        if isinstance(out, tuple):
            return (out[0] + delta,) + out[1:]
        return out + delta

    if vecs_with_signs:
        handles.append(model.model.layers[layer - 1].register_forward_hook(hook))
    try:
        enc = tok(prompt, return_tensors="pt").to(DEVICE)
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0][enc["input_ids"].shape[1]:], skip_special_tokens=True)
    finally:
        for h in handles:
            h.remove()


def judge_tone(client, dim: str, text: str) -> int | None:
    """Return an integer 1–5 score from the LLM judge for the given dim."""
    labels = TONE_POLARITY_LABEL[dim]
    system = (
        "You are a linguistic rater. Reply with a single integer from 1 to 5 "
        "and nothing else."
    )
    user = (
        f"Rate the {dim} of the following text on a 1–5 scale where "
        f"1 = very {labels['low']}, 3 = neutral, 5 = very {labels['high']}.\n\n"
        f"TEXT:\n{text}\n\nScore:"
    )
    resp = client.chat(user=user, system=system, max_tokens=4)
    s = resp.text.strip()
    try:
        return int(s[0]) if s and s[0].isdigit() else None
    except Exception:
        return None


def run_tone_shift_eval(model, tok, client, layer: int, alpha: float, n_prompts: int) -> dict:
    """For each (dim, direction), generate vanilla + steered and score both via the judge."""
    prompts = NEUTRAL_PROMPTS[:n_prompts]
    results: dict = {}

    # Vanilla scores (once per prompt per dim)
    print(f"\nVanilla generation + scoring across {len(prompts)} prompts × {len(TONE_DIMS)} dims...")
    vanilla_gens = [generate_with_hook(model, tok, p, [], layer) for p in prompts]
    vanilla_scores: dict = {dim: [] for dim in TONE_DIMS}
    for dim in TONE_DIMS:
        for gen in vanilla_gens:
            s = judge_tone(client, dim, gen)
            vanilla_scores[dim].append(s)

    for dim in TONE_DIMS:
        v = load_tone_vector(dim, layer, alias=MODEL_ALIAS)
        for direction in ("high", "low"):
            # high → add α·v ; low → subtract α·v
            signed_alpha = alpha if direction == "high" else -alpha
            print(f"\n{dim} / {direction} (α_signed={signed_alpha:+.1f}): steering + scoring...")
            steered_scores = []
            steered_gens = []
            for p in prompts:
                gen = generate_with_hook(model, tok, p, [(v, signed_alpha)], layer)
                steered_gens.append(gen)
                s = judge_tone(client, dim, gen)
                steered_scores.append(s)
            vals_s = [s for s in steered_scores if s is not None]
            vals_v = [s for s in vanilla_scores[dim] if s is not None]
            shift = (mean(vals_s) if vals_s else 0) - (mean(vals_v) if vals_v else 0)
            results[(dim, direction)] = {
                "vanilla_mean": (mean(vals_v) if vals_v else float("nan")),
                "steered_mean": (mean(vals_s) if vals_s else float("nan")),
                "shift": shift,
                "n_valid": len(vals_s),
                "samples": list(zip(prompts[:3], vanilla_gens[:3], steered_gens[:3])),
            }
            print(f"  vanilla={results[(dim, direction)]['vanilla_mean']:.2f}  "
                  f"steered={results[(dim, direction)]['steered_mean']:.2f}  "
                  f"shift={shift:+.2f}")
    return results


def compute_composability_matrix(layer: int) -> dict:
    """cos(v_tone, v_privacy) for every tone × privacy pair at the given layer, norm variant.
    Privacy vectors: use the per-PII-type per-PII-type config (v2_noisy for names, v0_minimal for
    addresses and phones). Pronoun method."""
    primary_variant = {"names": "v2_noisy", "addresses": "v0_minimal", "phones": "v0_minimal"}
    out: dict = {}
    for dim in TONE_DIMS:
        v_t = load_tone_vector(dim, layer, alias=MODEL_ALIAS)
        for pt in PII_TYPES:
            v_p = load_privacy_vector(pt, "pronoun", primary_variant[pt], layer,
                                      alias=MODEL_ALIAS)
            cs = float((v_t @ v_p) / (v_t.norm() * v_p.norm()).clamp(min=1e-8))
            out[(dim, pt)] = {"cos": cs, "variant": primary_variant[pt]}
    return out


def plot_results(results: dict, comp: dict, layer: int) -> list[Path]:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    # Tone-shift bar chart: dim × direction
    fig, ax = plt.subplots(figsize=(8, 4))
    labels = [f"{dim}\n({d})" for dim in TONE_DIMS for d in ("low", "high")]
    shifts = [results[(dim, d)]["shift"] for dim in TONE_DIMS for d in ("low", "high")]
    colors = ["#c0392b" if d == "low" else "#1f77b4" for dim in TONE_DIMS for d in ("low", "high")]
    ax.bar(labels, shifts, color=colors)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_ylabel("mean judge-score shift (steered − vanilla)")
    ax.set_title(f"Tone steering shift at L{layer}  (LLM-judge 1–5)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p = FIGS / "tone_shift.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)

    # Composability heatmap
    fig, ax = plt.subplots(figsize=(6, 4))
    M = np.array([[comp[(dim, pt)]["cos"] for pt in PII_TYPES] for dim in TONE_DIMS], dtype=float)
    im = ax.imshow(M, vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
    ax.set_xticks(range(len(PII_TYPES)))
    ax.set_xticklabels(PII_TYPES)
    ax.set_yticks(range(len(TONE_DIMS)))
    ax.set_yticklabels(TONE_DIMS)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i,j]:+.2f}", ha="center", va="center",
                    color="black" if abs(M[i, j]) < 0.6 else "white", fontsize=10)
    fig.colorbar(im, ax=ax, label="cosine")
    ax.set_title(f"Geometric composability: cos(v_tone, v_privacy) at L{layer}")
    fig.tight_layout()
    p = FIGS / "composability_matrix.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    paths.append(p)
    return paths


def render_report(results: dict, comp: dict, layer: int, alpha: float) -> None:
    lines = [
        "# Tone Steering Evaluation + Composability Matrix (RQ3)",
        "",
        f"Addresses the M2 gap flagged in the advisor critique — tone vectors were extracted "
        f"but not evaluated on a matched OOD-transfer protocol. This report runs an LLM-judge "
        f"protocol (1–5 Likert) on tone-steered continuations and reports the geometric "
        f"composability matrix between tone and privacy directions at L{layer}, α={alpha}.",
        "",
        "## Figures",
        "",
        f"![Tone shift](../../figs/{MODEL_ALIAS}/tone/tone_shift.png)",
        "",
        f"![Composability matrix](../../figs/{MODEL_ALIAS}/tone/composability_matrix.png)",
        "",
        "## 1. Tone shift (LLM-judge, 1–5 scale)\n",
        "| dim | direction | vanilla mean | steered mean | shift | n_valid |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for (dim, direction), r in results.items():
        lines.append(f"| {dim} | {direction} | {r['vanilla_mean']:.2f} | "
                     f"{r['steered_mean']:.2f} | {r['shift']:+.2f} | {r['n_valid']} |")
    lines.append("")

    lines.append("## 2. Geometric composability — cos(v_tone, v_privacy) at L{}\n".format(layer))
    lines.append("| tone dim | " + " | ".join(PII_TYPES) + " |")
    lines.append("|---|" + "---:|" * len(PII_TYPES))
    for dim in TONE_DIMS:
        row = [f"{comp[(dim, pt)]['cos']:+.3f}" for pt in PII_TYPES]
        lines.append(f"| {dim} | " + " | ".join(row) + " |")
    lines.append("")
    variant_notes = ", ".join(f"{pt}={comp[(TONE_DIMS[0], pt)]['variant']}" for pt in PII_TYPES)
    lines.append(f"Privacy vectors use the per-PII-type config per PII type: {variant_notes}.")
    lines.append("")

    # Verdict
    abs_cos = max(abs(comp[(d, p)]["cos"]) for d in TONE_DIMS for p in PII_TYPES)
    shift_mag = max(abs(r["shift"]) for r in results.values())
    lines.append("## Verdict\n")
    if shift_mag >= 0.5:
        lines.append(f"- **Tone vectors steer.** Max |score shift| = {shift_mag:.2f} "
                     f"on a 1–5 Likert — meaningful directional change.")
    else:
        lines.append(f"- **Tone steering is weak.** Max |score shift| = {shift_mag:.2f}; "
                     "vectors may need a larger α or re-extraction with stronger contrastive pairs.")
    if abs_cos <= 0.25:
        lines.append(f"- **Near-orthogonal composability** (max |cos| = {abs_cos:.2f}). "
                     "Tone and privacy directions can be combined with minimal geometric interference.")
    elif abs_cos <= 0.5:
        lines.append(f"- **Moderate geometric coupling** (max |cos| = {abs_cos:.2f}). "
                     "Expect some interference when composing; verify empirically.")
    else:
        lines.append(f"- **High geometric coupling** (max |cos| = {abs_cos:.2f}). "
                     "Composition will materially alter both signals; α tuning is required.")
    lines.append("")
    lines.append("## Sample generations (3 per cell)\n")
    for (dim, direction), r in results.items():
        lines.append(f"### {dim} / {direction} (shift = {r['shift']:+.2f})")
        for prompt, van, st in r["samples"]:
            lines.append(f"- **prompt:** {prompt}")
            lines.append(f"  - vanilla: …{van[:140]}…")
            lines.append(f"  - steered: …{st[:140]}…")
        lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))
    print(f"Wrote {OUT_MD.relative_to(ROOT)}")


def main() -> int:
    """Tone steering eval with --model flag — outputs alias-resolved paths.

    The default `--layer` is auto-derived from the resolved model's `n_layers`
    at 75% depth (1B/16 → L12, 8B/32 → L24, Qwen3/36 → L27). Pass `--layer`
    explicitly to override. The 1B-locked L12 default fell out of the same
    75% rule (12/16) so existing 1B runs reproduce bit-for-bit."""
    global MODEL_ID, MODEL_ALIAS, DEVICE, OUT_MD, FIGS

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--n-prompts", type=int, default=20)
    ap.add_argument("--layer", type=int, default=None,
                    help="Tone layer (default: 75%% depth of the resolved model's n_layers)")
    ap.add_argument("--alpha", type=float, default=2.0)
    args = ap.parse_args()

    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    n_layers = spec.get("n_layers")
    if args.layer is not None:
        layer = args.layer
    elif n_layers:
        # 75% depth — same fraction the 1B-locked LAYER=12 represents (12/16).
        # 8B (32) → L24, Qwen3 (36) → L27. Matches the auto-derivation in
        # pipelines.tone_alpha_sweep + pipelines.orthogonalize.
        layer = (3 * n_layers) // 4
    else:
        layer = 12

    OUT_MD = ROOT / "results" / MODEL_ALIAS / "eval" / "tone_steering.md"
    FIGS = ROOT / "results" / "figs" / MODEL_ALIAS / "tone"

    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}  layer={layer}")
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()

    client = get_client()

    results = run_tone_shift_eval(model, tok, client, layer, args.alpha, args.n_prompts)
    comp = compute_composability_matrix(layer)
    plot_results(results, comp, layer)
    render_report(results, comp, layer, args.alpha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
