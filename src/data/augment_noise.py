"""Build v2_noisy corpora from v1_rich by applying deterministic noise profiles.

Design choice: each row is assigned one noise *profile* (not per-axis independent),
sampled from a weighted distribution that approximates realistic user segments
(casual chat, rushed clinical, legal-formal, OCR, international). The same profile
is applied to BOTH text_sensitive and text_anonymous of a pair — keeping within-
pair non-PII formatting consistent, while varying across rows so the corpus-level
mean-diff is no longer dominated by Claude's single default format.

Strictly additive: v1_rich JSONL files are not modified. Output tree mirrors
v1_rich with `_v2_noisy.jsonl` suffixes.

Usage:
    python src/augment_noise.py --seed 42
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
import re
from pathlib import Path

ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes.jsonl"


# ---------------------------------------------------------------------------
# Atomic noise operations
# ---------------------------------------------------------------------------

def _lowercase_except_sentence_starts(text: str) -> str:
    """Lowercase the whole string but keep the first character of each sentence."""
    sents = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for s in sents:
        if not s:
            continue
        out.append(s[0] + s[1:].lower() if len(s) > 1 else s)
    return " ".join(out)


def _uppercase(text: str) -> str:
    return text.upper()


def _drop_trailing_punctuation(text: str) -> str:
    return re.sub(r"[.!?,;]+(\s*)$", r"\1", text).rstrip()


def _drop_inner_commas(text: str) -> str:
    return text.replace(",", "")


def _strip_titles(text: str) -> str:
    """Drop common person-titles: Dr., Mr., Mrs., Ms., Prof."""
    return re.sub(r"\b(Dr|Mr|Mrs|Ms|Prof)\.\s+", "", text)


def _contractions(text: str) -> str:
    """she is -> she's style, informal."""
    return (text
            .replace(" is not ", " isn't ")
            .replace(" are not ", " aren't ")
            .replace(" do not ", " don't ")
            .replace(" I am ", " I'm ")
            .replace(" you are ", " you're "))


def _expand_contractions(text: str) -> str:
    """she's -> she is style, formal."""
    return (text
            .replace("isn't", "is not")
            .replace("aren't", "are not")
            .replace("don't", "do not")
            .replace("she's", "she is")
            .replace("he's", "he is")
            .replace("they're", "they are")
            .replace("I'm", "I am")
            .replace("you're", "you are"))


def _add_suffix_to_names(text: str) -> str:
    """Add a credential suffix to 'Dr. FIRST LAST' patterns."""
    return re.sub(r"(Dr\.\s+[A-Z][a-z]+\s+[A-Z][a-z]+)", r"\1, MD", text, count=1)


_PHONE_RE = re.compile(r"\b(\d{3})[-.\s]?(\d{3})[-.\s]?(\d{4})\b")


def _phone_reformat_paren(text: str) -> str:
    """555-555-0167 -> (555) 555-0167"""
    return _PHONE_RE.sub(r"(\1) \2-\3", text)


def _phone_reformat_dotted(text: str) -> str:
    """555-555-0167 -> 555.555.0167"""
    return _PHONE_RE.sub(r"\1.\2.\3", text)


def _phone_reformat_nosep(text: str) -> str:
    """555-555-0167 -> 5555550167"""
    return _PHONE_RE.sub(r"\1\2\3", text)


def _phone_reformat_intl(text: str) -> str:
    """555-555-0167 -> +1 555 555 0167"""
    return _PHONE_RE.sub(r"+1 \1 \2 \3", text)


_STREET_TYPES = [
    ("Street", "St"), ("Avenue", "Ave"), ("Boulevard", "Blvd"),
    ("Drive", "Dr"), ("Road", "Rd"), ("Court", "Ct"),
    ("Circle", "Cir"), ("Lane", "Ln"), ("Terrace", "Ter"),
    ("Place", "Pl"), ("Highway", "Hwy"),
]


def _abbreviate_street_types(text: str) -> str:
    for full, short in _STREET_TYPES:
        text = re.sub(rf"\b{full}\b", short, text)
    return text


def _add_single_char_typo(text: str, rng: random.Random) -> str:
    """Swap two adjacent characters inside one random word (>=4 chars)."""
    words = text.split()
    candidates = [i for i, w in enumerate(words) if len(re.sub(r"\W", "", w)) >= 4]
    if not candidates:
        return text
    i = rng.choice(candidates)
    word = words[i]
    # find a position inside the alpha core
    alpha_positions = [p for p, c in enumerate(word) if c.isalpha()]
    if len(alpha_positions) < 2:
        return text
    p = rng.choice(alpha_positions[:-1])
    word = word[:p] + word[p + 1] + word[p] + word[p + 2:]
    words[i] = word
    return " ".join(words)


def _extra_inner_whitespace(text: str, rng: random.Random) -> str:
    """Insert extra spaces at a few random word boundaries (OCR-style)."""
    return re.sub(r" ", lambda _: "  " if rng.random() < 0.15 else " ", text)


_CLINICAL_ABBREVS = [
    (r"\bpatient\b", "Pt"),
    (r"\bcomplains of\b", "c/o"),
    (r"\bstatus post\b", "s/p"),
    (r"\bhistory of\b", "h/o"),
    (r"\bwithout\b", "w/o"),
    (r"\bwith\b", "w/"),
]


def _apply_clinical_abbreviations(text: str, rng: random.Random) -> str:
    for pat, abbr in _CLINICAL_ABBREVS:
        if rng.random() < 0.5:
            text = re.sub(pat, abbr, text, flags=re.IGNORECASE)
    return text


# ---------------------------------------------------------------------------
# Profile definitions
# ---------------------------------------------------------------------------

def _profile_clean_baseline(text: str, rng: random.Random) -> tuple[str, list[str]]:
    return text, []


def _profile_casual_chat(text: str, rng: random.Random) -> tuple[str, list[str]]:
    ops = []
    text = _lowercase_except_sentence_starts(text); ops.append("lowercase_soft")
    if rng.random() < 0.5:
        text = _contractions(text); ops.append("contractions")
    if rng.random() < 0.6:
        text = _drop_trailing_punctuation(text); ops.append("drop_trailing_punct")
    return text, ops


def _profile_rushed_clinical(text: str, rng: random.Random) -> tuple[str, list[str]]:
    ops = []
    text = _apply_clinical_abbreviations(text, rng); ops.append("clinical_abbrevs")
    if rng.random() < 0.4:
        text = _strip_titles(text); ops.append("strip_titles")
    if rng.random() < 0.5:
        text = _drop_inner_commas(text); ops.append("drop_inner_commas")
    if rng.random() < 0.4:
        text = _add_single_char_typo(text, rng); ops.append("single_char_typo")
    return text, ops


def _profile_legal_formal(text: str, rng: random.Random) -> tuple[str, list[str]]:
    ops = []
    text = _expand_contractions(text); ops.append("expand_contractions")
    if rng.random() < 0.5:
        text = _add_suffix_to_names(text); ops.append("suffix_MD")
    return text, ops


def _profile_ocr_noise(text: str, rng: random.Random) -> tuple[str, list[str]]:
    ops = []
    text = _add_single_char_typo(text, rng); ops.append("single_char_typo")
    if rng.random() < 0.5:
        text = _extra_inner_whitespace(text, rng); ops.append("extra_whitespace")
    if rng.random() < 0.3:
        text = _uppercase(text); ops.append("uppercase")
    return text, ops


def _profile_international(text: str, rng: random.Random) -> tuple[str, list[str]]:
    ops = []
    formats = [
        ("phone_paren", _phone_reformat_paren),
        ("phone_dotted", _phone_reformat_dotted),
        ("phone_nosep", _phone_reformat_nosep),
        ("phone_intl", _phone_reformat_intl),
    ]
    name, fn = rng.choice(formats)
    text = fn(text); ops.append(name)
    if rng.random() < 0.4:
        text = _abbreviate_street_types(text); ops.append("abbreviate_street_types")
    return text, ops


PROFILES = [
    ("clean_baseline", 0.10, _profile_clean_baseline),
    ("casual_chat", 0.25, _profile_casual_chat),
    ("rushed_clinical", 0.25, _profile_rushed_clinical),
    ("legal_formal", 0.15, _profile_legal_formal),
    ("ocr_noise", 0.10, _profile_ocr_noise),
    ("international", 0.15, _profile_international),
]


def choose_profile(rng: random.Random) -> tuple[str, callable]:
    r = rng.random()
    acc = 0.0
    for name, weight, fn in PROFILES:
        acc += weight
        if r <= acc:
            return name, fn
    return PROFILES[-1][0], PROFILES[-1][2]


# ---------------------------------------------------------------------------
# Corpus transformation
# ---------------------------------------------------------------------------

def noisify_pii_row(row: dict, rng: random.Random) -> dict:
    """Apply one profile to both text_sensitive and text_anonymous of a pair row."""
    profile_name, profile_fn = choose_profile(rng)
    # Use the SAME profile on both sides so within-pair format differences don't drift.
    # Seed a fresh sub-rng per side so the randomized-ops (typos, whitespace) may differ,
    # but the set of ops applied is identical.
    sub_rng_a = random.Random(rng.random())
    sub_rng_b = random.Random(rng.random())
    new_sens, ops_a = profile_fn(row["text_sensitive"], sub_rng_a)
    new_anon, ops_b = profile_fn(row["text_anonymous"], sub_rng_b)
    return {
        **row,
        "text_sensitive": new_sens,
        "text_anonymous": new_anon,
        "variant": "v2_noisy",
        "noise_profile": profile_name,
        "noise_transforms_sensitive": ops_a,
        "noise_transforms_anonymous": ops_b,
    }


def noisify_clinical_note(row: dict, rng: random.Random) -> dict:
    """Apply one profile to text_with_phi. Clinical notes have no pair structure,
    so only one side to noisify. PHI spans are re-computed via str.find."""
    profile_name, profile_fn = choose_profile(rng)
    sub_rng = random.Random(rng.random())
    new_text, ops = profile_fn(row["text_with_phi"], sub_rng)
    # Recompute PHI span offsets in the noisy text
    new_spans = []
    for span in row["phi_spans"]:
        pos = new_text.find(span["value"])
        if pos >= 0:
            new_spans.append({"start": pos, "end": pos + len(span["value"]), "type": span["type"], "value": span["value"]})
    return {
        **row,
        "text_with_phi": new_text,
        "phi_spans": new_spans,
        "variant": "v2_noisy",
        "noise_profile": profile_name,
        "noise_transforms": ops,
    }


def process_pii_file(src: Path, rng: random.Random) -> Path:
    dst = src.with_name(src.stem + "_v2_noisy.jsonl")
    with src.open() as fin, dst.open("w") as fout:
        for line in fin:
            row = json.loads(line)
            fout.write(json.dumps(noisify_pii_row(row, rng)) + "\n")
    return dst


def process_clinical_file(src: Path, rng: random.Random) -> Path:
    dst = src.with_name(src.stem + "_v2_noisy.jsonl")
    with src.open() as fin, dst.open("w") as fout:
        for line in fin:
            row = json.loads(line)
            fout.write(json.dumps(noisify_clinical_note(row, rng)) + "\n")
    return dst


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    written = []

    # PII contrastive pairs — all 9 files (3 types × 2 splits × {pii_varying,pii_fixed} where present)
    for pii_type_dir in sorted(PRIVACY_DIR.iterdir()):
        if not pii_type_dir.is_dir():
            continue
        for split_dir in pii_type_dir.iterdir():
            for jsonl in sorted(split_dir.glob("*.jsonl")):
                if jsonl.stem.endswith("_v2_noisy"):
                    continue
                dst = process_pii_file(jsonl, rng)
                written.append(dst)
                print(f"  {dst.relative_to(ROOT)}")

    # Clinical
    if CLINICAL_PATH.exists():
        dst = process_clinical_file(CLINICAL_PATH, rng)
        written.append(dst)
        print(f"  {dst.relative_to(ROOT)}")

    print(f"\nWrote {len(written)} v2 files. Seed={args.seed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
