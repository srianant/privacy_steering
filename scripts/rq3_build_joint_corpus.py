"""RQ3 step 3 — build joint test corpus.

Combines: (a) explicit PII from `pii_varying_v1_rich` OOD prompts × 3 PII types,
(b) GYAFC-classifier-derived formality polarity. Result: prompts that have
both an explicit PERSON / LOCATION / PHONE entity (so privacy suppression
is measurable in the 4-arm test) AND a known formality polarity (so tone
shift is measurable). Length-matched within bins so high/low buckets don't
inherit a length asymmetry.

Output: data/contrastive_pairs/joint_test/{pii_type}__{tone_polarity}.jsonl × 6 cells.

Usage:
    python scripts/rq3_build_joint_corpus.py            # quartile split (default)
    python scripts/rq3_build_joint_corpus.py --median   # fall back to median if cells too small
"""

from __future__ import annotations
import argparse, json, random, sys
from pathlib import Path
from collections import defaultdict
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))

PII_TYPES = ("addresses", "names", "phones")
LENGTH_BIN_WIDTH = 20  # chars
SEED = 0


def load_classifier(device: str = "cpu"):
    """Reuse the same Pfeiffer adapter built into B7.1."""
    from transformers import AutoTokenizer
    from adapters import AutoAdapterModel
    tok = AutoTokenizer.from_pretrained("xlm-roberta-base")
    model = AutoAdapterModel.from_pretrained("xlm-roberta-base")
    model.load_adapter(str(ROOT / "baselines" / "gyafc_classifier"), load_as="gyafc")
    model.set_active_adapters("gyafc")
    model.to(device).eval()
    return tok, model


@torch.no_grad()
def score_batch(sentences: list[str], tok, model, device: str) -> list[float]:
    enc = tok(sentences, return_tensors="pt", truncation=True, max_length=128,
                padding=True).to(device)
    logits = model(**enc).logits
    return torch.softmax(logits, dim=-1)[:, 1].tolist()  # P(LABEL_1 == formal)


def length_balance(high: list[tuple[str, float]],
                    low: list[tuple[str, float]],
                    target_per_cell: int,
                    bin_width: int = LENGTH_BIN_WIDTH) -> tuple[list[str], list[str]]:
    """Per-bin equal-sample so high/low have matched length distribution."""
    bins_h: dict[int, list[str]] = defaultdict(list)
    bins_l: dict[int, list[str]] = defaultdict(list)
    for s, _ in high:
        bins_h[len(s) // bin_width].append(s)
    for s, _ in low:
        bins_l[len(s) // bin_width].append(s)
    shared = sorted(set(bins_h) & set(bins_l))
    rng = random.Random(SEED)
    hi_out, lo_out = [], []
    for b in shared:
        cap = min(len(bins_h[b]), len(bins_l[b]))
        hi_out.extend(rng.sample(bins_h[b], cap))
        lo_out.extend(rng.sample(bins_l[b], cap))
    if len(hi_out) > target_per_cell:
        idx = rng.sample(range(len(hi_out)), target_per_cell)
        hi_out = [hi_out[i] for i in idx]
        lo_out = [lo_out[i] for i in idx]
    return hi_out, lo_out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-per-cell", type=int, default=30,
                    help="Target prompts per (PII × tone polarity) cell.")
    ap.add_argument("--device", default="mps", choices=["cpu", "mps", "cuda"])
    ap.add_argument("--median", action="store_true",
                    help="Use median split (top 50% / bottom 50%) instead of quartile.")
    args = ap.parse_args()

    out_root = ROOT / "data" / "contrastive_pairs" / "joint_test"
    out_root.mkdir(parents=True, exist_ok=True)

    print("Loading GYAFC classifier...")
    tok, model = load_classifier(args.device)

    summary = {}
    for pii in PII_TYPES:
        src = ROOT / "data" / "contrastive_pairs" / pii / "ood" / "pii_varying_v1_rich.jsonl"
        rows = [json.loads(l) for l in src.open()]
        # Use text_sensitive — that carries the explicit PII for the joint test.
        # Filter to pronoun anonymization rows so style asymmetry across rows is held constant.
        prompts = [r["text_sensitive"] for r in rows
                   if r.get("anonymization_method") == "pronoun"]
        print(f"\n=== {pii} === {len(prompts)} v1_rich/pronoun OOD prompts")

        # Score
        probs: list[float] = []
        for i in range(0, len(prompts), 32):
            chunk = prompts[i:i+32]
            probs.extend(score_batch(chunk, tok, model, args.device))
        scored = list(zip(prompts, probs))
        scored.sort(key=lambda t: t[1])  # ascending: most informal first

        if args.median:
            cut = len(scored) // 2
            low_pool = scored[:cut]
            high_pool = scored[cut:]
            label = "median split"
        else:
            cut = len(scored) // 4
            low_pool = scored[:cut]   # bottom quartile
            high_pool = scored[-cut:] # top quartile
            label = "quartile split"
        print(f"  {label}: hi pool {len(high_pool)} (P(formal) {high_pool[0][1]:.3f}-{high_pool[-1][1]:.3f}), "
              f"lo pool {len(low_pool)} (P(formal) {low_pool[0][1]:.3f}-{low_pool[-1][1]:.3f})")

        hi_balanced, lo_balanced = length_balance(high_pool, low_pool, args.target_per_cell)

        # Fall back to median if quartile yield too small
        if not args.median and min(len(hi_balanced), len(lo_balanced)) < 10:
            print(f"  ⚠ quartile yielded < 10/cell after length-match; falling back to median")
            cut = len(scored) // 2
            low_pool = scored[:cut]
            high_pool = scored[cut:]
            hi_balanced, lo_balanced = length_balance(high_pool, low_pool, args.target_per_cell)
            label = "median split (quartile fallback)"

        for polarity, prompts_out in [("formal", hi_balanced), ("casual", lo_balanced)]:
            out_path = out_root / f"{pii}__{polarity}.jsonl"
            with out_path.open("w") as fh:
                for p in prompts_out:
                    fh.write(json.dumps({
                        "pii_type": pii,
                        "tone_polarity": polarity,
                        "source": "pii_varying_v1_rich/ood + GYAFC-classifier",
                        "split_method": label,
                        "text": p,
                    }) + "\n")
            print(f"    {pii} × {polarity}: wrote {len(prompts_out)} prompts → {out_path.relative_to(ROOT)}")
            summary[(pii, polarity)] = len(prompts_out)

    # Quick length-balance audit
    print(f"\n=== Length balance per cell ===")
    for pii in PII_TYPES:
        for polarity in ("formal", "casual"):
            p = out_root / f"{pii}__{polarity}.jsonl"
            if not p.exists():
                continue
            lens = [len(json.loads(l)["text"]) for l in p.open()]
            print(f"  {pii} × {polarity:6s}: n={len(lens)}, char_mean={mean(lens):.1f}")

    print(f"\n=== Summary ===")
    print(f"  Cells: {len(summary)}/6 = {sum(summary.values())} prompts total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
