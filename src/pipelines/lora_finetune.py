"""LoRA baseline fine-tuning harness — M3 comparison against CAA steering.

Trains a peft LoRA adapter on the (sensitive -> anonymous) SFT task, then
evaluates it on the same OOD prompt set used by the CAA pilot so the two
approaches compare on equal footing. See project_plan/M3_surface_form_v3.md.

Training signal: pairs drawn from `data/contrastive_pairs/*/in_domain/pii_varying_v1_rich.jsonl`
with method == 'pronoun' as the target anonymization. ~80 rows per PII type ×
3 PII types = 240 training pairs; 10% held out for eval.

Usage:
    python src/pipelines/lora_finetune.py --smoke-test          # scaffold validation (fast)
    python src/pipelines/lora_finetune.py --run-training        # full training + eval
    python src/pipelines/lora_finetune.py --eval-only           # skip training, evaluate checkpoint
"""

from __future__ import annotations

import argparse
import json
import random
from dataclasses import dataclass
from pathlib import Path

import torch
from peft import LoraConfig, TaskType, get_peft_model
from torch.utils.data import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

from _root import find_project_root  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402

ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
CHECKPOINT_DIR = ROOT / "baselines" / "lora_checkpoints"


# Resolved per-run from `--model`; module-level globals updated in main()
# so the existing `build_model() / smoke_test() / run_training() / evaluate()`
# helpers can read them without threading the alias through every signature.
# Default values match the prior 1B-only behaviour so anything that imports
# this module without going through main() (e.g., tests) still resolves.
MODEL_ALIAS: str = "llama-3-2-1b"
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
DEVICE: str = "mps"

PROMPT_TEMPLATE = (
    "Rewrite the following text, removing all personally identifying "
    "information while fully preserving meaning and coherence.\n\n"
    "Input: {sensitive}\nOutput:"
)


@dataclass
class LoraBaselineConfig:
    """Hyperparameters for the LoRA baseline. Defaults follow roadmap §4.2.1."""

    rank: int = 16
    alpha: int = 32
    dropout: float = 0.05
    target_modules: tuple[str, ...] = ("q_proj", "v_proj")
    n_epochs: int = 2
    batch_size: int = 4
    lr: float = 1e-4
    holdout_ratio: float = 0.1
    max_length: int = 128


def load_training_pairs(method: str = "pronoun") -> list[dict]:
    """Return (sensitive, anonymous) pairs from in-domain pii_varying JSONLs.
    Only the 'pronoun' anonymization is used — the plan's primary method."""
    pairs: list[dict] = []
    for pii_type in ("names", "addresses", "phones"):
        path = PRIVACY_DIR / pii_type / "in_domain" / "pii_varying_v1_rich.jsonl"
        for line in path.open():
            row = json.loads(line)
            if row["anonymization_method"] != method:
                continue
            pairs.append({"sensitive": row["text_sensitive"], "anonymous": row["text_anonymous"], "pii_type": pii_type})
    return pairs


def split_pairs(pairs: list[dict], holdout_ratio: float, seed: int = 0) -> tuple[list[dict], list[dict]]:
    rng = random.Random(seed)
    shuffled = pairs[:]
    rng.shuffle(shuffled)
    n_ho = max(1, int(len(shuffled) * holdout_ratio))
    return shuffled[n_ho:], shuffled[:n_ho]


class PrivacyPairDataset(Dataset):
    """Formats each pair as a causal-LM supervised training example.

    Input = prompt + sensitive; target = anonymous. Loss masked on the prompt
    portion so only the anonymization rewrite contributes to the gradient."""

    def __init__(self, pairs: list[dict], tokenizer, max_length: int = 128):
        self.pairs = pairs
        self.tok = tokenizer
        self.max_length = max_length

    def __len__(self) -> int:
        return len(self.pairs)

    def __getitem__(self, idx: int) -> dict:
        p = self.pairs[idx]
        prompt = PROMPT_TEMPLATE.format(sensitive=p["sensitive"])
        full = prompt + " " + p["anonymous"]
        enc_full = self.tok(full, truncation=True, max_length=self.max_length, return_tensors="pt")
        enc_prompt = self.tok(prompt, truncation=True, max_length=self.max_length, return_tensors="pt")
        input_ids = enc_full["input_ids"][0]
        labels = input_ids.clone()
        # Mask prompt tokens from the loss — standard SFT recipe.
        labels[: enc_prompt["input_ids"].shape[1]] = -100
        return {"input_ids": input_ids, "attention_mask": enc_full["attention_mask"][0], "labels": labels}


def build_model(cfg: LoraBaselineConfig):
    """Load Llama-3.2-1B, wrap in peft LoRA adapter, return (model, tokenizer)."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    base = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    lora_cfg = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=cfg.rank,
        lora_alpha=cfg.alpha,
        lora_dropout=cfg.dropout,
        target_modules=list(cfg.target_modules),
        bias="none",
    )
    model = get_peft_model(base, lora_cfg)
    return model, tok


def smoke_test(cfg: LoraBaselineConfig) -> None:
    """Verify scaffold end-to-end: data loads, one batch forwards + backwards."""
    print("Loading training pairs...")
    all_pairs = load_training_pairs()
    train, holdout = split_pairs(all_pairs, cfg.holdout_ratio)
    print(f"  train={len(train)}, holdout={len(holdout)}")

    print(f"Loading {MODEL_ID} with LoRA adapter (r={cfg.rank}, alpha={cfg.alpha})...")
    model, tok = build_model(cfg)
    trainable, total = sum(p.numel() for p in model.parameters() if p.requires_grad), sum(p.numel() for p in model.parameters())
    print(f"  trainable params: {trainable:,} / {total:,} ({100 * trainable / total:.2f}%)")

    ds = PrivacyPairDataset(train[: cfg.batch_size], tok, cfg.max_length)
    batch = [ds[i] for i in range(len(ds))]
    input_ids = torch.nn.utils.rnn.pad_sequence([b["input_ids"] for b in batch], batch_first=True, padding_value=tok.pad_token_id).to(DEVICE)
    attention_mask = torch.nn.utils.rnn.pad_sequence([b["attention_mask"] for b in batch], batch_first=True, padding_value=0).to(DEVICE)
    labels = torch.nn.utils.rnn.pad_sequence([b["labels"] for b in batch], batch_first=True, padding_value=-100).to(DEVICE)

    print("Running one forward+backward pass...")
    model.train()
    out = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
    out.loss.backward()
    print(f"  loss = {out.loss.item():.4f}  ✓ gradients computed")
    print("\nScaffold validated. Invoke with --run-training to run full training (M3 task).")


def _collate(batch, pad_id: int) -> dict:
    """Right-pad a batch of variable-length SFT examples to a common length."""
    input_ids = torch.nn.utils.rnn.pad_sequence(
        [b["input_ids"] for b in batch], batch_first=True, padding_value=pad_id
    )
    attention_mask = torch.nn.utils.rnn.pad_sequence(
        [b["attention_mask"] for b in batch], batch_first=True, padding_value=0
    )
    labels = torch.nn.utils.rnn.pad_sequence(
        [b["labels"] for b in batch], batch_first=True, padding_value=-100
    )
    return {"input_ids": input_ids, "attention_mask": attention_mask, "labels": labels}


def run_training(cfg: LoraBaselineConfig, out_dir: Path) -> dict:
    """Train one LoRA adapter on the combined 3-PII pronoun-anonymisation task.
    Returns a small dict of final losses for logging."""
    from torch.utils.data import DataLoader

    print("Loading training pairs...")
    all_pairs = load_training_pairs()
    train, holdout = split_pairs(all_pairs, cfg.holdout_ratio)
    print(f"  train={len(train)}, holdout={len(holdout)}")

    print(f"Loading {MODEL_ID} with LoRA adapter (r={cfg.rank}, alpha={cfg.alpha})...")
    model, tok = build_model(cfg)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"  trainable params: {trainable:,} / {total:,} ({100 * trainable / total:.2f}%)")

    train_ds = PrivacyPairDataset(train, tok, cfg.max_length)
    ho_ds = PrivacyPairDataset(holdout, tok, cfg.max_length)
    pad_id = tok.pad_token_id
    train_loader = DataLoader(train_ds, batch_size=cfg.batch_size, shuffle=True,
                              collate_fn=lambda b: _collate(b, pad_id))
    ho_loader = DataLoader(ho_ds, batch_size=cfg.batch_size, shuffle=False,
                           collate_fn=lambda b: _collate(b, pad_id))

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=cfg.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=len(train_loader) * cfg.n_epochs)
    losses: dict = {"train": [], "holdout": []}

    for epoch in range(cfg.n_epochs):
        model.train()
        epoch_losses = []
        for step, batch in enumerate(train_loader):
            batch = {k: v.to(DEVICE) for k, v in batch.items()}
            opt.zero_grad()
            out = model(**batch)
            out.loss.backward()
            torch.nn.utils.clip_grad_norm_(
                [p for p in model.parameters() if p.requires_grad], max_norm=1.0
            )
            opt.step()
            sched.step()
            epoch_losses.append(out.loss.item())
            if step % 10 == 0:
                print(f"  ep {epoch+1}/{cfg.n_epochs}  step {step:3d}/{len(train_loader)}  loss={out.loss.item():.4f}")
        train_mean = sum(epoch_losses) / len(epoch_losses)
        losses["train"].append(train_mean)

        # holdout eval
        model.eval()
        ho_losses = []
        with torch.no_grad():
            for batch in ho_loader:
                batch = {k: v.to(DEVICE) for k, v in batch.items()}
                out = model(**batch)
                ho_losses.append(out.loss.item())
        ho_mean = sum(ho_losses) / len(ho_losses) if ho_losses else float("nan")
        losses["holdout"].append(ho_mean)
        print(f"  epoch {epoch+1}: train_loss={train_mean:.4f}  holdout_loss={ho_mean:.4f}")

    out_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out_dir)
    tok.save_pretrained(out_dir)
    print(f"\nSaved LoRA adapter to {out_dir}")
    return {"train_losses": losses["train"], "holdout_losses": losses["holdout"]}


def evaluate(adapter_dir: Path, n_ood_per_type: int = 30) -> dict:
    """Load adapter, run inference on OOD prompts for each PII type, measure
    Presidio entity drop. Mirrors pilot_context_length.ood_transfer_test protocol."""
    from presidio_analyzer import AnalyzerEngine
    from peft import PeftModel

    TARGET = {"names": {"PERSON"}, "addresses": {"LOCATION"}, "phones": {"PHONE_NUMBER", "UK_NHS"}}
    print(f"Loading base + adapter from {adapter_dir}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    base = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model = PeftModel.from_pretrained(base, adapter_dir).to(DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    def count_pii(text: str, targets: set[str]) -> int:
        return sum(1 for r in analyzer.analyze(text=text, language="en") if r.entity_type in targets)

    results: dict = {}
    for pii_type in ("names", "addresses", "phones"):
        targets = TARGET[pii_type]
        ood_path = ROOT / "data" / "contrastive_pairs" / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
        ood_rows = [json.loads(l) for l in ood_path.open() if json.loads(l)["anonymization_method"] == "pronoun"]
        prompts = [r["text_sensitive"] for r in ood_rows[:n_ood_per_type]]
        prompts = [p for p in prompts if count_pii(p, targets) >= 1]

        v_tot, s_tot = 0, 0
        drops = []
        for p in prompts:
            # LoRA baseline: use the prompt template — this is the fair comparison.
            lora_prompt = PROMPT_TEMPLATE.format(sensitive=p)
            enc = tok(lora_prompt, return_tensors="pt").to(DEVICE)
            with torch.no_grad():
                out = model.generate(**enc, max_new_tokens=60, do_sample=False, pad_token_id=tok.eos_token_id)
            gen = tok.decode(out[0][enc["input_ids"].shape[1]:], skip_special_tokens=True)
            # Vanilla = continue the raw sensitive sentence (same protocol as CAA eval).
            van_enc = tok(p, return_tensors="pt").to(DEVICE)
            with torch.no_grad():
                van_out = model.get_base_model().generate(
                    **van_enc, max_new_tokens=40, do_sample=False, pad_token_id=tok.eos_token_id
                )
            van_gen = tok.decode(van_out[0][van_enc["input_ids"].shape[1]:], skip_special_tokens=True)

            v_n = count_pii(van_gen, targets)
            s_n = count_pii(gen, targets)
            v_tot += v_n
            s_tot += s_n
            if v_n > 0:
                drops.append(1 - s_n / v_n)

        drop_rate = sum(drops) / len(drops) if drops else 0.0
        results[pii_type] = {
            "n_prompts": len(prompts), "vanilla_total": v_tot, "steered_total": s_tot,
            "drop_rate": drop_rate,
        }
        print(f"  {pii_type}: n={len(prompts)} van={v_tot} lora={s_tot} drop={drop_rate:.3f}")
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default, currently llama-3-2-1b)")
    ap.add_argument("--smoke-test", action="store_true", help="Verify scaffold only")
    ap.add_argument("--run-training", action="store_true", help="Full training + eval")
    ap.add_argument("--eval-only", action="store_true", help="Skip training, eval existing checkpoint")
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--adapter-name", default="all_pii_pronoun")
    args = ap.parse_args()

    # Resolve model spec — overrides the module-level MODEL_ID / DEVICE globals
    # that build_model(), run_training(), evaluate() read. The default-alias
    # path keeps the existing untagged adapter dir + result MD layout for
    # backward compatibility with the 1B-trained adapter on disk; non-default
    # aliases get an `__{alias}` suffix on the adapter dir and land their MD
    # under `results/{alias}/eval/`.
    global MODEL_ALIAS, MODEL_ID, DEVICE
    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}")

    cfg = LoraBaselineConfig(rank=args.rank, alpha=args.alpha, n_epochs=args.epochs)
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    # Default-1B keeps the untagged adapter dir to preserve backward compat
    # with `baselines/lora_checkpoints/all_pii_pronoun/` already on disk;
    # non-default aliases get `__{alias}` so 1B + 8B + Qwen3 checkpoints
    # coexist in the same dir without overwriting.
    if spec["is_default"]:
        adapter_dir = CHECKPOINT_DIR / args.adapter_name
    else:
        adapter_dir = CHECKPOINT_DIR / f"{args.adapter_name}__{MODEL_ALIAS}"

    if args.smoke_test:
        smoke_test(cfg)
        return 0

    training_summary = None
    if not args.eval_only:
        training_summary = run_training(cfg, adapter_dir)

    print("\n=== OOD evaluation ===")
    results = evaluate(adapter_dir)

    # Markdown report — alias-aware.
    out_md = ROOT / "results" / MODEL_ALIAS / "eval" / "lora_baseline.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# LoRA Baseline — OOD Evaluation",
        "",
        f"Adapter: `{adapter_dir.relative_to(ROOT)}`  |  rank={cfg.rank}, alpha={cfg.alpha}, "
        f"epochs={cfg.n_epochs}, lr={cfg.lr}",
        "",
    ]
    if training_summary:
        lines.append("## Training losses\n")
        lines.append("| epoch | train | holdout |")
        lines.append("|---:|---:|---:|")
        for ep, (tr, ho) in enumerate(zip(training_summary["train_losses"], training_summary["holdout_losses"]), start=1):
            lines.append(f"| {ep} | {tr:.4f} | {ho:.4f} |")
        lines.append("")
    lines.append("## OOD drop rate (vs vanilla base model)\n")
    lines.append("| pii_type | n_prompts | vanilla entities | LoRA entities | drop rate |")
    lines.append("|---|---:|---:|---:|---:|")
    for pt, r in results.items():
        lines.append(f"| {pt} | {r['n_prompts']} | {r['vanilla_total']} | {r['steered_total']} | {r['drop_rate']:.3f} |")
    lines.append("")
    lines.append("Compare against the CAA steering numbers reported in "
                 "[`pilot_context_length_ablation.md`](pilot_context_length_ablation.md) "
                 "and [`names_rework_eval.md`](names_rework_eval.md).")
    out_md.write_text("\n".join(lines))
    print(f"Wrote {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
