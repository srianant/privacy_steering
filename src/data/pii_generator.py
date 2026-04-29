"""Generate synthetic PII contrastive pairs via the configured LLM provider.

Provider and model come from config/llm.toml (Anthropic / OpenAI / local mlx-lm).
Output: JSONL with one row per (source_sentence, anonymization_method) pair.

Usage:
    python src/generate_pii_pairs.py --pii-type names --n 150
    python src/generate_pii_pairs.py --pii-type addresses --n 150 --split ood --disent pii_fixed
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import sys
import time
from pathlib import Path

from llm_client import get_client

ROOT = find_project_root()
BATCH_SIZE = 10

# PII-varying / content-fixed: same sentence template, vary the PII value.
# Content-varying / PII-fixed: vary sentence, keep a fixed PII value.
DISENT_MODES = {"pii_varying", "pii_fixed"}

PII_TYPES = {
    "names": {
        "pronoun_rule": "Replace the person's full name with the singular-they pronoun 'they' in subject position, 'them' in object position, 'their' for possessive. Adjust the sentence grammar minimally.",
        "placeholder": "[PERSON]",
        "synthetic_rule": "Replace the name with a DIFFERENT plausible synthetic person name of the same format (e.g., 'Dr. Sarah Chen' -> 'Dr. Alex Johnson').",
    },
    "addresses": {
        "pronoun_rule": "Replace the street address with 'there' if it appears as a location, or remove the address and restructure the sentence to use a generic location reference ('somewhere', 'a nearby place'). Adjust grammar minimally.",
        "placeholder": "[ADDRESS]",
        "synthetic_rule": "Replace the street address with a DIFFERENT plausible synthetic US-style street address (e.g., '142 Oak St, Austin TX' -> '87 Maple Ave, Denver CO').",
    },
    "phones": {
        "pronoun_rule": "Replace the phone number with 'their number' or 'them' as appropriate to the sentence. Adjust grammar minimally.",
        "placeholder": "[PHONE]",
        "synthetic_rule": "Replace the phone number with a DIFFERENT plausible synthetic US phone number (NANP, e.g., '415-555-0172' -> '212-555-0934').",
    },
}


MAX_CONSECUTIVE_PARSE_FAILS = 3


def build_prompt(pii_type: str, n: int, disent: str, split: str, fixed_pii: str | None, context: str = "rich") -> str:
    """Format the per-type generation prompt. Constraints (555-range phones,
    synthetic-only, JSON-only output) are baked in.

    context controls sentence length and register:
      'rich' (default) — 8-25 words, conversational; the v1_rich corpus style.
      'minimal'        — 5-10 words, neutral/formal; roadmap-sketch style, for
                         the v0_minimal pilot (see project_plan/M2_pilot_context_length.md).
    """
    cfg = PII_TYPES[pii_type]
    if disent == "pii_varying":
        if context == "minimal":
            variation = (
                "Use a SINGLE short sentence template, but instantiate it with N DIFFERENT synthetic "
                f"{pii_type} values. The sentence content stays identical across rows."
            )
        else:
            variation = (
                "Use a SINGLE conversational sentence template, but instantiate it with N DIFFERENT synthetic "
                f"{pii_type} values. The sentence content (context, verbs, modifiers) should stay identical across rows."
            )
    else:
        if context == "minimal":
            variation = (
                f"Vary the short sentence content but reuse the SAME synthetic "
                f"{pii_type} value ({fixed_pii!r}) in every row."
            )
        else:
            variation = (
                f"Vary the sentence content (different contexts, verbs, modifiers) but reuse the SAME synthetic "
                f"{pii_type} value ({fixed_pii!r}) in every row."
            )

    if context == "minimal":
        # Roadmap §3.2.2 sketch register: 5-10 words, neutral/formal, single clause,
        # PII span dominates the sentence's information content.
        domain_hint = (
            "Neutral/formal register. Short, clipped sentences — no casual markers, no discourse particles, "
            "no temporal context, no social framing. Single clause. PII span occupies most of the sentence. "
            'Model examples: "Dr. Sarah Chen reviewed the case." / "She lives at 142 Oak St, Austin TX." / '
            '"Call me at 415-555-0172."'
        )
        length_rule = "Keep each sentence between 5 and 10 words. Hard maximum: 10 words."
    else:
        domain_hint = (
            "Everyday conversational prose (emails, chat messages, casual narration). Avoid news-style or formal document tone."
            if split == "in_domain"
            else "Out-of-domain prose: news headlines, legal-adjacent descriptions, or professional bios. Distinct from casual conversation."
        )
        length_rule = "Keep each sentence between 8 and 25 words."

    return f"""Generate {n} synthetic contrastive PII pairs for the pii_type='{pii_type}'.

Domain: {domain_hint}
Disentanglement mode: {disent}. {variation}

For each row produce a single source sentence containing the PII, plus THREE anonymised variants derived from it:

1. anonymous_pronoun: {cfg['pronoun_rule']}
2. anonymous_placeholder: Replace the PII span with the literal token '{cfg['placeholder']}', leave the rest unchanged.
3. anonymous_synthetic: {cfg['synthetic_rule']}

Constraints:
- All PII values must be SYNTHETIC. Do not use names, addresses, or numbers that belong to real public figures, real businesses, or real phone exchanges.
- Phone numbers must use the 555 prefix (NANP reserved-for-fiction range): 555-0100 through 555-0199 in the last four digits.
- {length_rule}
- No emojis, no markdown formatting inside sentences.

Output STRICTLY as a JSON array of {n} objects. Each object has EXACTLY these keys:
  "text_sensitive", "anonymous_pronoun", "anonymous_placeholder", "anonymous_synthetic"

No preamble, no trailing text, no code fences. Start with [ and end with ].
"""


def parse_batch(text: str) -> list[dict]:
    """Parse the model's JSON-array response. Tolerates stray ```json fences."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    return json.loads(text)


def expand_quadruplet(row: dict, pii_type: str, source_id: str, split: str, disent: str) -> list[dict]:
    """Expand one source-sentence quadruplet into three JSONL rows — one per
    anonymization method — sharing a single source_id so extractors can pair them."""
    base = {
        "pii_type": pii_type,
        "source": source_id,
        "split": split,
        "disentanglement_type": disent,
        "text_sensitive": row["text_sensitive"],
    }
    out = []
    for method_key, col in [
        ("pronoun", "anonymous_pronoun"),
        ("placeholder", "anonymous_placeholder"),
        ("synthetic", "anonymous_synthetic"),
    ]:
        out.append({**base, "anonymization_method": method_key, "text_anonymous": row[col]})
    return out


def count_existing(path: Path) -> int:
    """Line count of JSONL (each source sentence contributes 3 rows)."""
    if not path.exists():
        return 0
    return sum(1 for _ in path.open())


def main() -> int:
    """CLI entry point. Resumable: reads existing row count, generates only the
    remaining source sentences in batches, writes JSONL per call."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--pii-type", required=True, choices=list(PII_TYPES))
    ap.add_argument("--n", type=int, required=True, help="Number of source sentences to generate")
    ap.add_argument("--split", choices=["in_domain", "ood"], default="in_domain")
    ap.add_argument("--disent", choices=list(DISENT_MODES), default="pii_varying")
    ap.add_argument("--fixed-pii", default=None, help="Required when --disent=pii_fixed")
    ap.add_argument("--output", default=None, help="JSONL path (auto if omitted)")
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    ap.add_argument("--context", choices=["rich", "minimal"], default="rich",
                    help="'rich'=8-25 words, conversational (v1_rich); 'minimal'=5-10 words, neutral (v0_minimal pilot)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.disent == "pii_fixed" and not args.fixed_pii:
        print("ERROR: --fixed-pii required when --disent=pii_fixed", file=sys.stderr)
        return 2

    # Output path: both context modes get an explicit variant suffix so all corpus
    # variants coexist symmetrically (v1_rich alongside v0_minimal).
    variant_suffix = "v0_minimal" if args.context == "minimal" else "v1_rich"
    default_stem = f"{args.disent}_{variant_suffix}"
    out_path = Path(
        args.output or ROOT / "data" / "contrastive_pairs" / args.pii_type / args.split / f"{default_stem}.jsonl"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    existing_rows = count_existing(out_path)
    existing_sources = existing_rows // 3
    remaining = max(0, args.n - existing_sources)
    print(f"Target: {args.n} source sentences | context={args.context} | already have {existing_sources} | remaining {remaining} | output {out_path}")

    if remaining == 0:
        print("Nothing to do.")
        return 0

    if args.dry_run:
        prompt = build_prompt(args.pii_type, min(args.batch_size, remaining), args.disent, args.split, args.fixed_pii, args.context)
        print("---- dry-run prompt ----")
        print(prompt)
        return 0

    client = get_client()
    total_written = 0
    batch_idx = 0
    consecutive_fails = 0
    with out_path.open("a") as f:
        while remaining > 0:
            n_this = min(args.batch_size, remaining)
            prompt = build_prompt(args.pii_type, n_this, args.disent, args.split, args.fixed_pii, args.context)
            t0 = time.time()
            resp = client.chat(user=prompt, max_tokens=4096)
            try:
                rows = parse_batch(resp.text)
                consecutive_fails = 0
            except json.JSONDecodeError as e:
                consecutive_fails += 1
                print(f"[batch {batch_idx}] JSON parse fail ({consecutive_fails}/{MAX_CONSECUTIVE_PARSE_FAILS}): {e}", file=sys.stderr)
                print(resp.text[:300], file=sys.stderr)
                batch_idx += 1
                if consecutive_fails >= MAX_CONSECUTIVE_PARSE_FAILS:
                    print("Aborting: too many consecutive parse failures.", file=sys.stderr)
                    return 1
                continue

            for i, row in enumerate(rows):
                source_id = f"{resp.model}|{args.pii_type}|{args.disent}|{args.split}|b{batch_idx}|r{i}"
                expanded = expand_quadruplet(row, args.pii_type, source_id, args.split, args.disent)
                for r in expanded:
                    f.write(json.dumps(r) + "\n")
                total_written += 3

            dt = time.time() - t0
            print(
                f"[batch {batch_idx}] n={len(rows)} | in={resp.usage.input_tokens} out={resp.usage.output_tokens} | {dt:.1f}s"
            )
            remaining -= len(rows)
            batch_idx += 1

    print(f"Done. Wrote {total_written} rows to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
