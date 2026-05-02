"""EDA over generated datasets — length stats, vocab overlap, Presidio leak check.

Writes a Markdown report and PNG plots to results/. Fulfills roadmap M2 Step 5.

Usage:
    python src/pipelines/eda.py
    python src/pipelines/eda.py --presidio-sample 100  # deeper leak-check
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median, stdev

import matplotlib.pyplot as plt
from presidio_analyzer import AnalyzerEngine

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
PII_DIR = ROOT / "data" / "contrastive_pairs"
TONE_DIR = ROOT / "data" / "tone"
CLIN_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes.jsonl"
RESULTS_DIR = ROOT / "results"
FIGS_DIR = RESULTS_DIR / "figs"

STOPWORDS = {"the", "a", "an", "to", "of", "and", "in", "is", "it", "that", "on", "for", "with", "at", "by", "as"}


@dataclass
class LenStats:
    n: int
    mean_chars: float
    median_chars: float
    std_chars: float
    mean_words: float


def len_stats(texts: list[str]) -> LenStats:
    """Character- and word-length summary. Safe on empty lists."""
    if not texts:
        return LenStats(0, 0, 0, 0, 0)
    chars = [len(t) for t in texts]
    words = [len(t.split()) for t in texts]
    return LenStats(
        n=len(texts),
        mean_chars=mean(chars),
        median_chars=median(chars),
        std_chars=stdev(chars) if len(chars) > 1 else 0.0,
        mean_words=mean(words),
    )


def jaccard(a: set[str], b: set[str]) -> float:
    """Jaccard similarity of two token sets. Returns 0 if either is empty."""
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def tokens(texts: list[str]) -> set[str]:
    """Lowercase, punctuation-stripped, stopword-filtered token set.
    Used only for cross-set vocab overlap — not a linguistic tokenizer."""
    out: set[str] = set()
    for t in texts:
        for w in t.lower().split():
            w = w.strip(".,!?\"'()[]:;")
            if w and w not in STOPWORDS:
                out.add(w)
    return out


def load_jsonl(path: Path) -> list[dict]:
    """Read a JSONL file into a list of dicts."""
    return [json.loads(l) for l in path.open()]


def analyse_pii() -> dict:
    """Index all PII JSONL files into a per-pii_type bucket map keyed by
    (split, disent, method). 'sensitive' is shared across methods since each
    source row contributes to every method bucket."""
    out: dict[str, dict] = {}
    for pii_type_dir in sorted(PII_DIR.iterdir()):
        if not pii_type_dir.is_dir():
            continue
        pii_type = pii_type_dir.name
        bucket: dict[tuple, list[str]] = {}
        for split_dir in pii_type_dir.iterdir():
            for jsonl in split_dir.glob("*.jsonl"):
                disent = jsonl.stem
                for row in load_jsonl(jsonl):
                    bucket.setdefault((split_dir.name, disent, "sensitive"), []).append(row["text_sensitive"])
                    bucket.setdefault(
                        (split_dir.name, disent, row["anonymization_method"]), []
                    ).append(row["text_anonymous"])
        out[pii_type] = {"buckets": bucket}
    return out


def analyse_tone() -> dict:
    """Index tone JSONL files into a per-dim bucket map keyed by (split, polarity)."""
    out: dict[str, dict] = {}
    for dim_dir in sorted(TONE_DIR.iterdir()):
        if not dim_dir.is_dir():
            continue
        bucket: dict[tuple, list[str]] = {}
        for jsonl in dim_dir.glob("*.jsonl"):
            for row in load_jsonl(jsonl):
                bucket.setdefault((jsonl.stem, row["polarity"]), []).append(row["text"])
        out[dim_dir.name] = {"buckets": bucket}
    return out


TARGET_ENTITY = {
    "names": {"PERSON"},
    "addresses": {"LOCATION"},
    "phones": {"PHONE_NUMBER", "UK_NHS"},
}


def presidio_leak_check(texts: list[str], analyzer: AnalyzerEngine, target_entities: set[str]) -> tuple[int, Counter]:
    """Count rows containing any of the target entity types (residual PII of the
    same type we steered away from). Entities outside the target set are ignored
    because they are not what this anonymization aims to suppress."""
    hits = 0
    ent_counter: Counter = Counter()
    for t in texts:
        results = analyzer.analyze(text=t, language="en")
        leaked = [r for r in results if r.entity_type in target_entities]
        if leaked:
            hits += 1
            for r in leaked:
                ent_counter[r.entity_type] += 1
    return hits, ent_counter


def plot_length_hist(pii: dict, out_path: Path) -> None:
    """Side-by-side histogram of sensitive vs. pronoun-anonymised char-lengths
    for each PII type (in_domain only). Skew is the key signal here."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
    for ax, (pii_type, data) in zip(axes, pii.items()):
        sens = []
        anon = []
        for (split, disent, method), texts in data["buckets"].items():
            if split != "in_domain":
                continue
            if method == "sensitive":
                sens.extend(len(t) for t in texts)
            elif method == "pronoun":
                anon.extend(len(t) for t in texts)
        ax.hist([sens, anon], bins=20, label=["sensitive", "anon (pronoun)"])
        ax.set_title(f"{pii_type} (in_domain)")
        ax.set_xlabel("chars")
        ax.legend()
    axes[0].set_ylabel("count")
    fig.suptitle("PII sentence-length distributions — sensitive vs. pronoun-anonymised")
    fig.tight_layout()
    add_interpretation(fig, caption_for(out_path.name))
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_presidio_leaks(leaks: dict, out_path: Path) -> None:
    """Horizontal bar chart of residual-PII detection rate per (pii_type, method)."""
    labels = list(leaks.keys())
    hits = [v["hits"] for v in leaks.values()]
    totals = [v["n"] for v in leaks.values()]
    rates = [100 * h / n if n else 0 for h, n in zip(hits, totals)]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(labels, rates)
    for i, (h, n, r) in enumerate(zip(hits, totals, rates)):
        ax.text(r + 0.1, i, f"{h}/{n} ({r:.1f}%)", va="center", fontsize=9)
    ax.set_xlabel("% rows with residual PII detected")
    ax.set_title("Presidio leak check on anonymous rows")
    fig.tight_layout()
    add_interpretation(fig, caption_for(out_path.name))
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def main() -> int:
    """Build the EDA report (results/analyses/eda_report.md) and two PNG plots."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--presidio-sample", type=int, default=50, help="rows per anon-bucket to run through Presidio")
    args = ap.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGS_DIR.mkdir(parents=True, exist_ok=True)

    pii = analyse_pii()
    tone = analyse_tone()
    clinical = load_jsonl(CLIN_PATH) if CLIN_PATH.exists() else []
    analyzer = AnalyzerEngine()

    lines: list[str] = ["# EDA Report\n"]

    lines.append("## PII contrastive pairs — length & balance\n")
    lines.append("| pii_type | split | disent | method | n | mean_chars | median | std | mean_words |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|---:|")
    for pii_type, data in pii.items():
        for key in sorted(data["buckets"]):
            split, disent, method = key
            s = len_stats(data["buckets"][key])
            lines.append(
                f"| {pii_type} | {split} | {disent} | {method} | {s.n} | "
                f"{s.mean_chars:.1f} | {s.median_chars:.0f} | {s.std_chars:.1f} | {s.mean_words:.1f} |"
            )
    lines.append("")

    lines.append("## Length skew — sensitive vs. anonymous (in_domain, pii_varying)")
    lines.append("Risk threshold per roadmap: ≤5% skew.")
    lines.append("\n| pii_type | method | sens_mean | anon_mean | skew_% |")
    lines.append("|---|---|---:|---:|---:|")
    for pii_type, data in pii.items():
        sens = data["buckets"].get(("in_domain", "pii_varying", "sensitive"), [])
        sens_mean = mean(len(t) for t in sens) if sens else 0
        for method in ("pronoun", "placeholder", "synthetic"):
            anon = data["buckets"].get(("in_domain", "pii_varying", method), [])
            anon_mean = mean(len(t) for t in anon) if anon else 0
            skew = 100 * abs(sens_mean - anon_mean) / sens_mean if sens_mean else 0
            lines.append(f"| {pii_type} | {method} | {sens_mean:.1f} | {anon_mean:.1f} | {skew:.1f} |")
    lines.append("")

    lines.append("## Vocab Jaccard — sensitive vs. anonymous (in_domain, pii_varying)\n")
    lines.append("| pii_type | method | jaccard |")
    lines.append("|---|---|---:|")
    for pii_type, data in pii.items():
        sens_tok = tokens(data["buckets"].get(("in_domain", "pii_varying", "sensitive"), []))
        for method in ("pronoun", "placeholder", "synthetic"):
            anon_tok = tokens(data["buckets"].get(("in_domain", "pii_varying", method), []))
            lines.append(f"| {pii_type} | {method} | {jaccard(sens_tok, anon_tok):.3f} |")
    lines.append("")

    lines.append("## Presidio leak check on anonymous sets")
    lines.append(f"Sampling up to {args.presidio_sample} rows per (pii_type, method) in_domain+pii_varying.")
    lines.append(
        "Counts only same-type residuals (e.g., PERSON for names, LOCATION for addresses). "
        "High residual on 'synthetic' is EXPECTED by design (that variant replaces PII with different PII). "
        "High residual on 'pronoun'/'placeholder' is a real leak signal.\n"
    )
    lines.append("| pii_type | method | sampled | rows_with_residual_target_pii | top entities |")
    lines.append("|---|---|---:|---:|---|")
    leaks: dict[str, dict] = {}
    for pii_type, data in pii.items():
        targets = TARGET_ENTITY.get(pii_type, set())
        for method in ("pronoun", "placeholder", "synthetic"):
            texts = data["buckets"].get(("in_domain", "pii_varying", method), [])[: args.presidio_sample]
            hits, counter = presidio_leak_check(texts, analyzer, target_entities=targets)
            top = ", ".join(f"{k}={v}" for k, v in counter.most_common(3)) or "-"
            lines.append(f"| {pii_type} | {method} | {len(texts)} | {hits} | {top} |")
            leaks[f"{pii_type}/{method}"] = {"n": len(texts), "hits": hits, "top": dict(counter)}
    lines.append("")

    lines.append("## Tone datasets — length stats\n")
    lines.append("| tone_dim | split | polarity | n | mean_chars | median | std | mean_words |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|")
    for dim, data in tone.items():
        for (split, pol), texts in sorted(data["buckets"].items()):
            s = len_stats(texts)
            lines.append(
                f"| {dim} | {split} | {pol} | {s.n} | {s.mean_chars:.1f} | "
                f"{s.median_chars:.0f} | {s.std_chars:.1f} | {s.mean_words:.1f} |"
            )
    lines.append("")

    if clinical:
        lines.append("## Synthetic clinical corpus\n")
        specialties = Counter(r["specialty"].strip() for r in clinical)
        spans_dist = Counter(len(r["phi_spans"]) for r in clinical)
        types_dist = Counter(s["type"] for r in clinical for s in r["phi_spans"])
        text_lens = [len(r["text_with_phi"]) for r in clinical]
        lines.append(f"- notes: {len(clinical)}")
        lines.append(f"- mean note length (chars): {mean(text_lens):.0f} (median {median(text_lens):.0f})")
        lines.append(f"- total PHI spans: {sum(len(r['phi_spans']) for r in clinical)}")
        lines.append(f"- PHI types: {dict(types_dist)}")
        lines.append(f"- spans/note distribution: {dict(sorted(spans_dist.items()))}")
        lines.append(f"- top specialties: {specialties.most_common(8)}")
        lines.append("")

    report_path = RESULTS_DIR / "eda_report.md"
    report_path.write_text("\n".join(lines))
    print(f"Wrote {report_path} ({len(lines)} lines)")

    plot_length_hist(pii, FIGS_DIR / "pii_length_hist.png")
    plot_presidio_leaks(leaks, FIGS_DIR / "presidio_leaks.png")
    print(f"Wrote plots to {FIGS_DIR}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
