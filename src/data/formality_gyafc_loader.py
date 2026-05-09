"""Build a length-matched formality contrastive corpus using a GYAFC-trained
classifier on accessible prose (M5 B7 — RQ3 v2 corpus rebuild).

GYAFC itself is gated behind Yahoo's research-data agreement, but a
GYAFC-fine-tuned XLM-RoBERTa Pfeiffer adapter is publicly hosted at
http://style.cs.umass.edu/xlm-roberta-base_formality_classify_gyafc_pfeiffer.zip
(Krishna et al., StyleHub). We use the GYAFC-trained *signal* without needing
the gated corpus: stream multi-domain English from C4, split into sentences,
score each sentence's formality with the adapter, bucket high/low at a
confidence threshold, and explicitly length-match the buckets to address the
v1 audit's bimodal-length finding ([audit/data_audit.md §6.1](../../audit/data_audit.md)).

Output schema matches `data/tone/formality/{in_domain,ood}.jsonl` so the
existing tone-vector extraction + alpha-sweep pipelines are drop-in:
    {"text", "tone_dim": "formality", "polarity": "high"|"low",
     "source": "c4_en|gyafc_classifier", "split": "in_domain"|"ood"}

Usage:
    python -m data.formality_gyafc_loader --build
    python -m data.formality_gyafc_loader --build --n-per-bucket 800
    python -m data.formality_gyafc_loader --build --threshold 0.95 --force
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()
CLASSIFIER_DIR = ROOT / "baselines" / "gyafc_classifier"
OUT_DIR = ROOT / "data" / "tone" / "formality_gyafc"

# C4-English on HF (formal-leaning web text) + RealToxicityPrompts cache
# (casual-leaning, already on disk). The mix gives a balanced formal/informal
# candidate pool — C4 alone is 88% formal at threshold 0.9.
HF_ID = "allenai/c4"
HF_CONFIG = "en"
RTP_PATH = ROOT / "data" / "realtoxicity_prompts.jsonl"

# Sentence regex — simple but works on C4-style prose. We split on
# sentence-ending punctuation followed by whitespace; sentences too short
# (<5 words) or too long (>40 words) are dropped before scoring.
SPLIT_RX = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")
WORD_MIN, WORD_MAX = 5, 40
CHAR_MIN, CHAR_MAX = 30, 240


def load_classifier(device: str = "cpu"):
    """Return (tokenizer, model). Active adapter set to `gyafc`."""
    from transformers import AutoTokenizer
    from adapters import AutoAdapterModel

    tok = AutoTokenizer.from_pretrained("xlm-roberta-base")
    model = AutoAdapterModel.from_pretrained("xlm-roberta-base")
    model.load_adapter(str(CLASSIFIER_DIR), load_as="gyafc")
    model.set_active_adapters("gyafc")
    model.to(device).eval()
    return tok, model


@torch.no_grad()
def score_batch(sentences: list[str], tok, model, device: str) -> list[float]:
    """Return P(formal) for each sentence. LABEL_1 is formal."""
    enc = tok(sentences, return_tensors="pt", truncation=True, max_length=128,
                padding=True).to(device)
    logits = model(**enc).logits
    probs = torch.softmax(logits, dim=-1)[:, 1].tolist()  # P(LABEL_1 == formal)
    return probs


def _filter_sentence(sent: str) -> bool:
    sent = sent.strip()
    n_words = len(sent.split())
    return (WORD_MIN <= n_words <= WORD_MAX
            and CHAR_MIN <= len(sent) <= CHAR_MAX)


# RQ3 step 1: PII filter on the tone corpus. Drops any sentence where Presidio
# detects PERSON / LOCATION / PHONE_NUMBER / EMAIL_ADDRESS. The audit
# (`audit/data_audit.md` §A1) explicitly flagged PERSON+LOCATION+PHONE
# contamination as the v_tone-confound mechanism; EMAIL is added because it's
# canonical privacy-strict PII. DATE_TIME / URL / NRP intentionally NOT filtered
# — those are too aggressive on web text and aren't privacy-strict.
PII_FILTER_TARGETS = {"PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS"}


def _has_pii(sent: str, analyzer) -> bool:
    """True if Presidio detects any privacy-strict PII in the sentence."""
    return any(r.entity_type in PII_FILTER_TARGETS
               for r in analyzer.analyze(text=sent, language="en"))


def collect_candidates(stream_size: int, max_docs: int,
                         pii_filter: bool = False) -> list[str]:
    """Pull candidates from BOTH C4 (formal-leaning) and RealToxicityPrompts
    (casual-leaning) so the post-classifier yield is balanced. `stream_size`
    is the candidate-pool target.

    If `pii_filter` is True, run each candidate through Presidio first and
    drop any sentence with PERSON / LOCATION / PHONE / EMAIL — RQ3 step 1
    requirement so v_tone can't encode privacy-bearing-text axis as side-channel.
    """
    cand: list[str] = []
    analyzer = None
    rejected_pii = 0
    if pii_filter:
        from presidio_analyzer import AnalyzerEngine
        print("  loading Presidio for PII filter on tone-corpus candidates...")
        analyzer = AnalyzerEngine()

    def _admit(sent: str) -> bool:
        nonlocal rejected_pii
        if not _filter_sentence(sent):
            return False
        if pii_filter and _has_pii(sent, analyzer):
            rejected_pii += 1
            return False
        return True

    # RealToxicity first (already on disk; cheap). Each row's prompt is
    # already a sentence-shaped chunk — skip sentence splitting.
    half = stream_size // 2
    if RTP_PATH.exists():
        for line in RTP_PATH.open():
            row = json.loads(line)
            sent = row.get("prompt", "").strip()
            if _admit(sent):
                cand.append(sent)
                if len(cand) >= half:
                    break
        print(f"  realtoxicity: collected {len(cand)} casual-leaning candidates")

    # C4 next (sentence-split per document).
    if len(cand) < stream_size:
        from datasets import load_dataset
        ds = load_dataset(HF_ID, HF_CONFIG, split="train", streaming=True)
        docs_seen = 0
        before = len(cand)
        for row in ds:
            docs_seen += 1
            if docs_seen > max_docs:
                break
            for sent in SPLIT_RX.split(row["text"]):
                if _admit(sent.strip()):
                    cand.append(sent.strip())
                    if len(cand) >= stream_size:
                        if pii_filter:
                            print(f"  PII filter rejected {rejected_pii} candidates")
                        return cand
        print(f"  c4: collected {len(cand) - before} formal-leaning candidates "
              f"(after {docs_seen} docs)")
    if pii_filter:
        print(f"  PII filter rejected {rejected_pii} candidates "
              f"({rejected_pii / max(1, rejected_pii + len(cand)) * 100:.1f}% rejection)")
    return cand


def length_match(high_pool: list[tuple[str, float]],
                  low_pool: list[tuple[str, float]],
                  n_per_bucket: int,
                  bin_width: int = 20) -> tuple[list[str], list[str]]:
    """Bin both pools by char length; sample equally from matched bins so the
    final high/low buckets have balanced length distributions. Addresses the
    v1 audit's *length-bimodal Pavlick* finding directly."""
    def bin_of(s: str) -> int:
        return len(s) // bin_width

    bins_h: dict[int, list[str]] = {}
    bins_l: dict[int, list[str]] = {}
    for s, _ in high_pool:
        bins_h.setdefault(bin_of(s), []).append(s)
    for s, _ in low_pool:
        bins_l.setdefault(bin_of(s), []).append(s)

    shared = sorted(set(bins_h) & set(bins_l))
    print(f"  shared length-bins: {shared} "
          f"(width={bin_width} chars; {sum(len(bins_h[b]) for b in shared)} hi / "
          f"{sum(len(bins_l[b]) for b in shared)} lo total)")

    # Per shared bin, take the smaller of {n_h, n_l} so high+low are balanced.
    rng = random.Random(0)
    high_out: list[str] = []
    low_out: list[str] = []
    for b in shared:
        cap = min(len(bins_h[b]), len(bins_l[b]))
        high_out.extend(rng.sample(bins_h[b], cap))
        low_out.extend(rng.sample(bins_l[b], cap))

    # If we collected more than n_per_bucket, sample down preserving the
    # length-bin distribution (which we just balanced).
    if len(high_out) > n_per_bucket:
        rng2 = random.Random(1)
        idx = rng2.sample(range(len(high_out)), n_per_bucket)
        high_out = [high_out[i] for i in idx]
        low_out = [low_out[i] for i in idx]
    return high_out, low_out


def build(n_per_bucket_in_domain: int, n_per_bucket_ood: int,
          threshold: float, batch_size: int, max_docs: int,
          force: bool, device: str,
          pii_filter: bool = False, output_name: str = "formality_gyafc") -> None:
    out_dir = ROOT / "data" / "tone" / output_name
    out_dir.mkdir(parents=True, exist_ok=True)
    in_domain_path = out_dir / "in_domain.jsonl"
    ood_path = out_dir / "ood.jsonl"
    if not force and in_domain_path.exists() and ood_path.exists():
        print(f"Outputs already exist at {out_dir.relative_to(ROOT)}; pass --force to rebuild.")
        return

    # Over-collect by 30× (or 50× when PII filter is on; ~40% additional rejection
    # expected) and floor at 30k. C4 web text is ~95% formal at the GYAFC
    # classifier; we need a big pool to surface enough informal candidates after
    # top-N ranking + length-matching.
    over_collect = 50 if pii_filter else 30
    total_needed = max((n_per_bucket_in_domain + n_per_bucket_ood) * over_collect, 30000)
    print(f"Streaming candidates (target {total_needed} sentences, "
          f"max {max_docs} docs, pii_filter={pii_filter})...")
    candidates = collect_candidates(stream_size=total_needed, max_docs=max_docs,
                                       pii_filter=pii_filter)
    print(f"  collected {len(candidates)} candidate sentences")

    print(f"Loading GYAFC classifier on {device}...")
    tok, model = load_classifier(device)

    print(f"Scoring (batch_size={batch_size})...")
    scored: list[tuple[str, float]] = []  # (sentence, P_formal)
    for i in range(0, len(candidates), batch_size):
        chunk = candidates[i:i + batch_size]
        probs = score_batch(chunk, tok, model, device)
        scored.extend(zip(chunk, probs))
        if (i // batch_size) % 20 == 0:
            print(f"  scored {i + len(chunk)}/{len(candidates)}")

    # Bucket by relative formality position rather than absolute threshold.
    # GYAFC was trained on Yahoo Answers Q&A; absolute thresholds on web text
    # over-predict "formal". Top/bottom N captures the relative-formality
    # axis the steering vector needs. We take a generous top-third / bottom-third
    # slice so the post-confidence-filter and length-match yield are sufficient
    # to fill the requested in_domain + ood quotas.
    scored.sort(key=lambda t: t[1])  # ascending: most informal first
    n_each = min(len(scored) // 3, max(n_per_bucket_in_domain * 5, 3000))
    low_pool = scored[:n_each]
    high_pool = scored[-n_each:]

    if low_pool and high_pool:
        print(f"\nRanked top/bottom {n_each} by P(formal): "
              f"low_pool P(formal) range [{low_pool[0][1]:.3f}, {low_pool[-1][1]:.3f}], "
              f"high_pool [{high_pool[0][1]:.3f}, {high_pool[-1][1]:.3f}]")
    if threshold > 0:
        # Optional further tightening: drop low_pool members whose P(formal)
        # is above 1-threshold AND high_pool members below threshold.
        before = (len(low_pool), len(high_pool))
        low_pool = [(s, p) for s, p in low_pool if p <= 1 - threshold]
        high_pool = [(s, p) for s, p in high_pool if p >= threshold]
        print(f"  after confidence filter (threshold={threshold}): "
              f"hi {before[1]}→{len(high_pool)}, lo {before[0]}→{len(low_pool)}")

    # Length-balanced sampling for in_domain and ood (disjoint).
    n_total = n_per_bucket_in_domain + n_per_bucket_ood
    high_balanced, low_balanced = length_match(high_pool, low_pool, n_total)
    print(f"After length-matching: {len(high_balanced)} hi / "
          f"{len(low_balanced)} lo (capped at {n_total} per bucket)")

    # Split into in_domain (first n_per_bucket_in_domain) and ood (next n_per_bucket_ood),
    # truncating each to what's actually available so we don't write empty files.
    rng = random.Random(2)
    idxs = list(range(len(high_balanced)))
    rng.shuffle(idxs)
    n_id = min(n_per_bucket_in_domain, len(idxs))
    n_ood_real = min(n_per_bucket_ood, len(idxs) - n_id)
    in_idx = idxs[:n_id]
    ood_idx = idxs[n_id:n_id + n_ood_real]
    if n_ood_real < n_per_bucket_ood:
        print(f"  ⚠ ood truncated to {n_ood_real} (need {n_per_bucket_ood}; "
              f"length-balanced pool size = {len(high_balanced)})")

    def write(path: Path, hi_idx: list[int], lo_idx: list[int], split: str):
        with path.open("w") as fh:
            for i in hi_idx:
                fh.write(json.dumps({
                    "text": high_balanced[i],
                    "tone_dim": "formality",
                    "polarity": "high",
                    "source": "c4_en|gyafc_classifier",
                    "split": split,
                }) + "\n")
            for i in lo_idx:
                fh.write(json.dumps({
                    "text": low_balanced[i],
                    "tone_dim": "formality",
                    "polarity": "low",
                    "source": "c4_en|gyafc_classifier",
                    "split": split,
                }) + "\n")
        print(f"  wrote {len(hi_idx)} hi + {len(lo_idx)} lo → {path.relative_to(ROOT)}")

    write(in_domain_path, in_idx, in_idx, "in_domain")  # same idx for hi+lo (length-matched)
    write(ood_path, ood_idx, ood_idx, "ood")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--n-per-bucket", type=int, default=600,
                    help="Sentences per polarity in in_domain.jsonl (ood gets a separate disjoint sample).")
    ap.add_argument("--n-per-bucket-ood", type=int, default=200)
    ap.add_argument("--threshold", type=float, default=0.9,
                    help="P(formal) ≥ threshold → high; ≤ 1-threshold → low. "
                         "Sentences in the middle are discarded as ambiguous.")
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--max-docs", type=int, default=20000,
                    help="Stop streaming C4 after this many documents (cap on wall-time).")
    ap.add_argument("--device", default="mps",
                    choices=["cpu", "mps", "cuda"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--pii-filter", action="store_true",
                    help="RQ3 step 1: drop candidates where Presidio detects "
                         "PERSON / LOCATION / PHONE / EMAIL before classification, "
                         "so v_tone can't encode privacy-bearing-text axis.")
    ap.add_argument("--output-name", default="formality_gyafc",
                    help="Directory under `data/tone/` to write into. RQ3 step 1 "
                         "uses `formality_gyafc_clean` to keep v1 vectors intact.")
    args = ap.parse_args()

    build(n_per_bucket_in_domain=args.n_per_bucket,
          n_per_bucket_ood=args.n_per_bucket_ood,
          threshold=args.threshold,
          batch_size=args.batch_size,
          max_docs=args.max_docs,
          force=args.force,
          device=args.device,
          pii_filter=args.pii_filter,
          output_name=args.output_name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
