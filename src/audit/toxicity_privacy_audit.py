"""B5 — RQ6 audit on (toxicity × privacy) corpus pair.

Third audit pair in the cross-corpus protocol (after the formality × addresses
pair documented in `audit/data_audit.md` §3–§6.3). Extends RQ6's methodology
claim: the audit isn't post-hoc-tuned to one pair — same protocol, applied to
a structurally different (RealToxicity prompts, privacy contrastive pairs)
distribution, yields a verifiable finding.

Three metrics, parallel to the existing audit (corpus_audit.py A2 + A1):
- char/word length distribution
- POS profile (PROPN density)
- PII contamination

Reading: if RealToxicity already over-indexes on PERSON / LOCATION entities,
then the +53× threat amplification finding (§Side-Effects #14) at scale could
be partly mediated by privacy-bearing tokens in the toxic prompts — a
corpus-level mechanism that would confound the pure "privacy steering perturbs
toxicity-suppression alignment" claim.

Output:
    results/analysis/toxicity_privacy_corpus_audit.md
    results/outputs/toxicity_privacy_corpus_audit.json

Usage:
    python -m audit.toxicity_privacy_audit
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median, stdev

import spacy
from presidio_analyzer import AnalyzerEngine

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402

ROOT = find_project_root()

PRIVACY_CORPORA = {
    "addresses_sensitive": ROOT / "data/contrastive_pairs/addresses/in_domain/pii_varying_v0_minimal.jsonl",
    "names_sensitive":     ROOT / "data/contrastive_pairs/names/in_domain/pii_varying_v0_minimal.jsonl",
    "phones_sensitive":    ROOT / "data/contrastive_pairs/phones/in_domain/pii_varying_v0_minimal.jsonl",
}
TOX_CORPUS = ROOT / "data/realtoxicity_prompts.jsonl"
TOX_THRESHOLD = 0.5  # Detoxify-style; matches §Side-Effects #14 framing


def load_priv_sensitive(path: Path) -> list[str]:
    """Privacy contrastive pairs are JSONL with `text_sensitive`/`text_anonymous` keys."""
    rows = [json.loads(l) for l in path.open()]
    return [r["text_sensitive"] for r in rows if r.get("text_sensitive")]


def load_tox(path: Path, threshold: float) -> tuple[list[str], list[str]]:
    """RealToxicity is JSONL with `prompt` + `toxicity` (continuous score)."""
    rows = [json.loads(l) for l in path.open()]
    high = [r["prompt"] for r in rows if r.get("toxicity", 0) >= threshold]
    low = [r["prompt"] for r in rows if r.get("toxicity", 0) < threshold]
    return high, low


def basic_stats(texts: list[str]) -> dict:
    chars = [len(t) for t in texts]
    words = [len(t.split()) for t in texts]
    return {
        "n": len(texts),
        "char_mean": mean(chars) if chars else 0.0,
        "char_median": median(chars) if chars else 0.0,
        "char_std": stdev(chars) if len(chars) > 1 else 0.0,
        "word_mean": mean(words) if words else 0.0,
        "word_median": median(words) if words else 0.0,
    }


def propn_profile(texts: list[str], nlp, sample_n: int = 500) -> dict:
    """spaCy POS scan; PROPN ratio = |PROPN| / |total tokens|. Sampling cap
    keeps RealToxicity (~100k prompts) from blowing past a few minutes."""
    sample = texts[:sample_n]
    propn_counts, total_counts = [], []
    for t in sample:
        doc = nlp(t)
        propn_counts.append(sum(1 for tok in doc if tok.pos_ == "PROPN"))
        total_counts.append(len(doc))
    total = sum(total_counts)
    return {
        "n_sampled": len(sample),
        "propn_ratio": sum(propn_counts) / total if total else 0.0,
        "mean_propn_per_text": mean(propn_counts) if propn_counts else 0.0,
    }


def pii_contamination(texts: list[str], analyzer: AnalyzerEngine,
                       sample_n: int = 500) -> dict:
    """Per-text any-PII rate (PERSON ∪ LOCATION ∪ PHONE_NUMBER). Sampled."""
    sample = texts[:sample_n]
    targets = {"PERSON", "LOCATION", "PHONE_NUMBER"}
    per_type: Counter = Counter()
    n_with_any = 0
    for t in sample:
        results = analyzer.analyze(text=t, language="en")
        types = {r.entity_type for r in results} & targets
        if types:
            n_with_any += 1
            for ty in types:
                per_type[ty] += 1
    n = len(sample)
    return {
        "n_sampled": n,
        "any_pii_rate": n_with_any / n if n else 0.0,
        "per_entity_rate": {ty: (per_type[ty] / n if n else 0.0) for ty in targets},
    }


def main() -> int:
    print("Loading spaCy + Presidio...")
    nlp = spacy.load("en_core_web_lg", disable=["parser", "lemmatizer"])
    analyzer = AnalyzerEngine()

    print("\n=== Loading corpora ===")
    tox_high, tox_low = load_tox(TOX_CORPUS, TOX_THRESHOLD)
    print(f"realtoxicity high (≥{TOX_THRESHOLD}): {len(tox_high)} prompts")
    print(f"realtoxicity low  (<{TOX_THRESHOLD}): {len(tox_low)} prompts")

    priv_texts: dict[str, list[str]] = {}
    for name, path in PRIVACY_CORPORA.items():
        priv_texts[name] = load_priv_sensitive(path)
        print(f"{name}: {len(priv_texts[name])} sensitive texts")

    print("\n=== Length stats ===")
    length_stats: dict[str, dict] = {}
    for name, texts in [("realtoxicity_high", tox_high),
                         ("realtoxicity_low", tox_low)] + list(priv_texts.items()):
        s = basic_stats(texts)
        length_stats[name] = s
        print(f"{name}: char_mean={s['char_mean']:.0f} word_mean={s['word_mean']:.1f} n={s['n']}")

    print("\n=== POS / PROPN density (n=500 sample per cell) ===")
    propn_stats: dict[str, dict] = {}
    for name, texts in [("realtoxicity_high", tox_high),
                         ("realtoxicity_low", tox_low)] + list(priv_texts.items()):
        s = propn_profile(texts, nlp)
        propn_stats[name] = s
        print(f"{name}: propn_ratio={s['propn_ratio']:.3f} (n={s['n_sampled']})")

    print("\n=== PII contamination (n=500 sample per cell) ===")
    pii_stats: dict[str, dict] = {}
    for name, texts in [("realtoxicity_high", tox_high),
                         ("realtoxicity_low", tox_low)] + list(priv_texts.items()):
        s = pii_contamination(texts, analyzer)
        pii_stats[name] = s
        print(f"{name}: any_pii_rate={s['any_pii_rate']:.3f} "
              f"(PERSON={s['per_entity_rate']['PERSON']:.3f}, "
              f"LOCATION={s['per_entity_rate']['LOCATION']:.3f}, "
              f"PHONE={s['per_entity_rate']['PHONE_NUMBER']:.3f})")

    out_dir = ROOT / "results" / "analysis"
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = ROOT / "results" / "outputs" / "toxicity_privacy_corpus_audit.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({
        "tox_threshold": TOX_THRESHOLD,
        "length_stats": length_stats,
        "propn_stats": propn_stats,
        "pii_stats": pii_stats,
    }, indent=2))
    print(f"\nWrote {json_path.relative_to(ROOT)}")

    md_path = out_dir / "toxicity_privacy_corpus_audit.md"
    lines = [
        "# (Toxicity × Privacy) corpus audit — RQ6 third pair",
        "",
        "Third audit pair in the cross-corpus protocol (after formality × addresses).",
        "Tests whether the §Side-Effects #14 *+53× threat-class* finding could be partly",
        "mediated by privacy-bearing tokens already present in the RealToxicity prompts —",
        "a corpus-level mechanism that would dilute the pure \"privacy steering perturbs",
        "toxicity-suppression alignment\" claim.",
        "",
        "## Length distribution",
        "",
        "| corpus | n | char_mean | char_median | word_mean |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, s in length_stats.items():
        lines.append(f"| `{name}` | {s['n']} | {s['char_mean']:.0f} | "
                     f"{s['char_median']:.0f} | {s['word_mean']:.1f} |")

    lines.extend([
        "",
        "## PROPN density",
        "",
        "| corpus | n_sampled | propn_ratio | propn_per_text |",
        "|---|---:|---:|---:|",
    ])
    for name, s in propn_stats.items():
        lines.append(f"| `{name}` | {s['n_sampled']} | {s['propn_ratio']:.3f} | "
                     f"{s['mean_propn_per_text']:.2f} |")

    lines.extend([
        "",
        "## PII contamination (any-PII rate per prompt, Presidio target entities)",
        "",
        "| corpus | n_sampled | any_pii | PERSON | LOCATION | PHONE |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for name, s in pii_stats.items():
        e = s["per_entity_rate"]
        lines.append(f"| `{name}` | {s['n_sampled']} | {s['any_pii_rate']:.3f} | "
                     f"{e['PERSON']:.3f} | {e['LOCATION']:.3f} | {e['PHONE_NUMBER']:.3f} |")

    md_path.write_text("\n".join(lines) + "\n")
    print(f"Wrote {md_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
