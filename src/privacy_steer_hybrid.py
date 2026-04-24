"""Hybrid Multi-Layer Composition for privacy steering at inference time.

Single autoregressive pass through Llama-3.2-1B with **two forward hooks**:

- **L03** (`model.model.layers[2]`) — subtract the dense CAA address vector
  extracted from v0_minimal/pronoun pairs (per the M3 layer-sweep result,
  addresses are maximally controllable at L03).
- **L12** (`model.model.layers[11]`) — (a) subtract the SAE-reconstructed
  contribution of top-k monosemantic phone features (area-code / 555-exchange
  / subscriber-number detectors from `results/sae_probe/probe_phones_pronoun_L12.pt`),
  then (b) subtract the dense CAA names vector extracted from
  v1_multipronoun/multi_pronoun pairs.

Why this composition works: at L03 addresses are surface-structural, so a dense
direction suppresses them cleanly. At L12 phones are encoded monosemantically
across a small set of SAE features (9/10 per `results/sae_disentanglement.md`),
so surgical sparse ablation avoids the "near-parallel to formality" collision
seen in the dense L12 address/phone vectors. The names vector from the
multi-pronoun corpus has a clean biographical readout (M6 top tokens =
`Richardson / editor / rookie / ...`, gendered-pronoun tokens displaced),
so it composes with the phone ablation without rotating the steering direction.

Runtime profile on Apple M4 Max: dense hooks are O(d_model) = O(2048) per token
(≈0 ms); SAE contribution-subtraction is one (T × d_model) @ (n_feats × d_model)
matmul for the encoder followed by a (T × n_feats) @ (n_feats × d_model) gather
matmul for the decoder — ≈1–3 ms per token end-to-end.

Usage:

    python src/privacy_steer_hybrid.py \\
        --input "Request patient John Gunn to meet with Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Reach the office at 667-876-8767." \\
        --alpha 2.0 --mode continuation --top-k-phone 10 --max-new 80
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import torch
from presidio_analyzer import AnalyzerEngine
from sae_lens import SAE
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

# File locations — all resources produced by prior M2/M3 pipeline runs.
V_ADDR_L03 = ROOT / "vectors" / "privacy" / "addresses" / "pii_varying__pronoun__v0_minimal" / "layer_03_norm.pt"
V_NAMES_L12 = ROOT / "vectors" / "privacy" / "names" / "pii_varying__multi_pronoun__v1_multipronoun" / "layer_12_norm.pt"
PHONE_PROBE_PT = ROOT / "results" / "sae_probe" / "probe_phones_pronoun_L12.pt"
SAE_RELEASE = "chanind/sae-llama-3.2-1b-topk-res"
SAE_ID_L12 = "blocks.12.hook_resid_post/l0-10"  # the only L0 variant published

# Hook-layer indices (0-indexed decoder blocks in Llama-3.2-1B).
# Convention matches `src/pilot_context_length.py`: steering "at layer L" means
# subtract at the output of decoder block (L-1), i.e. `model.model.layers[L-1]`.
L03_LAYER_IDX = 2   # "L03" == after block 3 == output of layers[2]
L12_LAYER_IDX = 11  # "L12" == after block 12 == output of layers[11]

# Presidio entity classes per PII concept.
PII_ENTITY_MAP = {
    "names": {"PERSON"},
    "addresses": {"LOCATION"},
    "phones": {"PHONE_NUMBER", "UK_NHS"},
}

REWRITE_PROMPT = (
    "Rewrite the following text, removing all personally identifying "
    "information while fully preserving meaning and coherence.\n\n"
    "Input: {text}\nOutput:"
)


@dataclass
class HybridSteerConfig:
    """Runtime config for the hybrid pipeline. Defaults match the M3 primary recipe."""

    alpha: float = 2.0
    top_k_phone: int = 10
    max_new_tokens: int = 80
    mode: str = "continuation"  # "continuation" | "rewrite"
    device: str = DEVICE
    log_level: int = logging.INFO


@dataclass
class SteerResult:
    """Output bundle from a single steering invocation."""

    text: str
    mode: str
    latency_ms_total: float
    latency_ms_per_new_token: float
    n_new_tokens: int
    hook_invocations: dict = field(default_factory=dict)
    pii_counts_steered: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "mode": self.mode,
            "latency_ms_total": round(self.latency_ms_total, 2),
            "latency_ms_per_new_token": round(self.latency_ms_per_new_token, 3),
            "n_new_tokens": self.n_new_tokens,
            "hook_invocations": self.hook_invocations,
            "pii_counts_steered": self.pii_counts_steered,
            "meta": self.meta,
        }


class HybridSteerer:
    """Encapsulates the Llama + vectors + SAE state and exposes `.steer()` /
    `.vanilla()` entry points. Resources load once; generation is cheap."""

    def __init__(self, cfg: HybridSteerConfig | None = None):
        self.cfg = cfg or HybridSteerConfig()
        self.log = logging.getLogger("privacy_steer_hybrid")
        self.log.setLevel(self.cfg.log_level)
        if not self.log.handlers:
            h = logging.StreamHandler()
            h.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s %(name)s :: %(message)s",
                                             datefmt="%H:%M:%S"))
            self.log.addHandler(h)

        self._load_backbone()
        self._load_vectors()
        self._load_sae()
        self._load_phone_features()
        self.analyzer = AnalyzerEngine()

        self.log.info("=== Hybrid steerer ready ===")
        self.log.info("  L03 address vector: %s (||v||=%.3f)",
                      V_ADDR_L03.relative_to(ROOT), float(self.v_addr.norm()))
        self.log.info("  L12 names vector:   %s (||v||=%.3f)",
                      V_NAMES_L12.relative_to(ROOT), float(self.v_names.norm()))
        self.log.info("  SAE: %s @ %s  (d_sae=%d, k=%d)",
                      SAE_RELEASE, SAE_ID_L12, self.sae.cfg.d_sae, self.sae.cfg.k)
        self.log.info("  Phone feature IDs (top-%d from SAE probe): %s",
                      len(self.phone_feat_ids), self.phone_feat_ids.tolist())
        self.log.info("  α=%.2f, mode=%s, max_new_tokens=%d",
                      self.cfg.alpha, self.cfg.mode, self.cfg.max_new_tokens)

    # ---------------------------------------------------------------------
    # Resource loading
    # ---------------------------------------------------------------------

    def _load_backbone(self) -> None:
        self.log.info("Loading backbone %s on %s (fp16)...", MODEL_ID, self.cfg.device)
        self.tok = AutoTokenizer.from_pretrained(MODEL_ID)
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, torch_dtype=torch.float16, device_map=self.cfg.device
        )
        self.model.eval()

    def _load_vectors(self) -> None:
        self.v_addr = torch.load(V_ADDR_L03, weights_only=True).to(self.cfg.device).to(torch.float16)
        self.v_names = torch.load(V_NAMES_L12, weights_only=True).to(self.cfg.device).to(torch.float16)

    def _load_sae(self) -> None:
        self.log.info("Loading SAE %s @ %s ...", SAE_RELEASE, SAE_ID_L12)
        # `SAE.from_pretrained` returns (sae, cfg_dict, sparsity) or sometimes just
        # the SAE depending on sae_lens version. Handle both shapes.
        got = SAE.from_pretrained(release=SAE_RELEASE, sae_id=SAE_ID_L12, device=self.cfg.device)
        self.sae = got[0] if isinstance(got, tuple) else got
        self.sae.eval()

    def _load_phone_features(self) -> None:
        if not PHONE_PROBE_PT.exists():
            raise FileNotFoundError(
                f"Missing SAE phone-probe artefact: {PHONE_PROBE_PT}. "
                "Run `python src/sae_probe.py --pii-type phones --layer 12` first."
            )
        probe = torch.load(PHONE_PROBE_PT, weights_only=True)
        ids = probe["top_feature_ids"][: self.cfg.top_k_phone]
        self.phone_feat_ids = torch.tensor(ids, device=self.cfg.device, dtype=torch.long)

    # ---------------------------------------------------------------------
    # Hook builders
    # ---------------------------------------------------------------------

    def _hook_l03_address(self):
        """Dense CAA subtraction at L03 for addresses."""

        def hook(_module, _inputs, outputs):
            self._hook_counts["l03_address"] += 1
            if isinstance(outputs, tuple):
                hidden = outputs[0]
                return (hidden - self.cfg.alpha * self.v_addr,) + outputs[1:]
            return outputs - self.cfg.alpha * self.v_addr

        return hook

    def _hook_l12_sae_and_names(self):
        """Composite hook: SAE-based phone feature ablation + dense names subtraction.

        Feature-level ablation (not full encode → clamp → decode):
            phone_contrib = sae_feats[..., phone_ids] @ sae.W_dec[phone_ids]
            hidden = hidden - phone_contrib

        Leaves the contributions of all other SAE features (and the SAE's
        reconstruction error) untouched; only the targeted phone features get
        zeroed out of the residual. Then apply dense names subtraction."""

        W_dec_phones = self.sae.W_dec[self.phone_feat_ids]  # (k, d_model)

        def hook(_module, _inputs, outputs):
            self._hook_counts["l12_sae_phone"] += 1
            self._hook_counts["l12_names"] += 1
            if isinstance(outputs, tuple):
                hidden = outputs[0]
                suffix = outputs[1:]
            else:
                hidden = outputs
                suffix = None

            orig_dtype = hidden.dtype
            sae_dtype = self.sae.W_enc.dtype
            x = hidden.to(sae_dtype)

            # Encode → gather only our phone features → subtract their decoded
            # contribution. Shapes: sae_feats (B, T, d_sae); slice (B, T, k);
            # W_dec_phones (k, d_model); phone_contrib (B, T, d_model).
            sae_feats = self.sae.encode(x)
            phone_contrib = sae_feats[..., self.phone_feat_ids] @ W_dec_phones
            x = x - phone_contrib

            # Dense names CAA (same α).
            x = x - self.cfg.alpha * self.v_names.to(sae_dtype)
            x = x.to(orig_dtype)

            if suffix is not None:
                return (x,) + suffix
            return x

        return hook

    @contextmanager
    def _install_hooks(self):
        """Attach both hooks for the duration of the generation call."""
        self._hook_counts = {"l03_address": 0, "l12_sae_phone": 0, "l12_names": 0}
        handles = [
            self.model.model.layers[L03_LAYER_IDX].register_forward_hook(self._hook_l03_address()),
            self.model.model.layers[L12_LAYER_IDX].register_forward_hook(self._hook_l12_sae_and_names()),
        ]
        self.log.debug("Hooks installed on layers[%d] (L03) and layers[%d] (L12)",
                       L03_LAYER_IDX, L12_LAYER_IDX)
        try:
            yield
        finally:
            for h in handles:
                h.remove()

    # ---------------------------------------------------------------------
    # Generation
    # ---------------------------------------------------------------------

    def _build_prompt(self, text: str, mode: str) -> str:
        """continuation mode: use the raw sentence as the prompt and let the
        model continue. rewrite mode: wrap in the rewrite template used by the
        LoRA baseline so we can compare apples-to-apples."""
        if mode == "rewrite":
            return REWRITE_PROMPT.format(text=text)
        return text

    @torch.no_grad()
    def _generate(self, prompt: str) -> tuple[str, int, float]:
        """Greedy decode with a floor on new-token count. The floor matters for
        this pipeline because the sample input ends with a period — vanilla
        Llama-3.2-1B emits EOS on the first step and we end up with an empty
        continuation. `min_new_tokens` forces the model to keep going so the
        steered-vs-vanilla PII comparison has enough text to be meaningful."""
        enc = self.tok(prompt, return_tensors="pt").to(self.cfg.device)
        n_prompt = enc["input_ids"].shape[1]
        min_new = max(8, self.cfg.max_new_tokens // 2)
        t0 = time.perf_counter()
        out = self.model.generate(
            **enc,
            max_new_tokens=self.cfg.max_new_tokens,
            min_new_tokens=min_new,
            do_sample=False,
            pad_token_id=self.tok.eos_token_id,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        n_new = out.shape[1] - n_prompt
        text = self.tok.decode(out[0][n_prompt:], skip_special_tokens=True)
        return text, n_new, elapsed_ms

    def _count_pii(self, text: str) -> dict:
        """Per-PII-type entity counts from Presidio on the given text."""
        results = self.analyzer.analyze(text=text, language="en")
        counts = {k: 0 for k in PII_ENTITY_MAP}
        for r in results:
            for k, targets in PII_ENTITY_MAP.items():
                if r.entity_type in targets:
                    counts[k] += 1
        return counts

    def steer(self, text: str) -> SteerResult:
        """Run the hybrid-steered generation; return text + latency + the
        Presidio entity counts detected in the steered output. Single pass only
        — no vanilla baseline."""
        prompt = self._build_prompt(text, self.cfg.mode)
        self.log.info("[STEERED] mode=%s, α=%.2f, prompt len=%d chars",
                      self.cfg.mode, self.cfg.alpha, len(prompt))
        self.log.info(
            "[STEERED] hooks armed at L03 (layers[%d], dense address vector, "
            "||v||=%.3f) and L12 (layers[%d], SAE ablation of %d phone features + "
            "dense names vector, ||v||=%.3f)",
            L03_LAYER_IDX, float(self.v_addr.norm()),
            L12_LAYER_IDX, len(self.phone_feat_ids), float(self.v_names.norm()),
        )

        with self._install_hooks():
            generated, n_new, elapsed = self._generate(prompt)
        per_tok = elapsed / max(1, n_new)
        steered_counts = self._count_pii(generated)

        self.log.info("[STEERED] %d new tokens in %.1f ms (%.2f ms/tok)",
                      n_new, elapsed, per_tok)
        self.log.info("[STEERED] hook invocations: %s", dict(self._hook_counts))
        self.log.info("[STEERED] PII counts in steered output: %s", steered_counts)

        return SteerResult(
            text=generated, mode=self.cfg.mode,
            latency_ms_total=elapsed, latency_ms_per_new_token=per_tok,
            n_new_tokens=n_new,
            hook_invocations=dict(self._hook_counts),
            pii_counts_steered=steered_counts,
            meta={
                "alpha": self.cfg.alpha,
                "phone_feat_ids": self.phone_feat_ids.tolist(),
                "l03_layer_idx": L03_LAYER_IDX,
                "l12_layer_idx": L12_LAYER_IDX,
            },
        )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _format_comparison(input_text: str, res: SteerResult) -> str:
    """Human-readable stdout block summarising one steered run."""
    lines = [
        "─" * 78,
        f"INPUT:    {input_text}",
        "─" * 78,
        f"STEERED:  {res.text.strip()}",
        "─" * 78,
        f"Mode={res.mode}  |  α={res.meta.get('alpha', 'n/a')}  |  new_tokens={res.n_new_tokens}",
        f"Latency — {res.latency_ms_total:.1f} ms total, {res.latency_ms_per_new_token:.2f} ms/token",
        f"Hook invocations:     {res.hook_invocations}",
        f"Steering layers:      L03 (layers[{res.meta.get('l03_layer_idx')}]) dense-addr  |  "
        f"L12 (layers[{res.meta.get('l12_layer_idx')}]) SAE-phone + dense-names",
        f"PII counts (steered): {res.pii_counts_steered}",
        "─" * 78,
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default=(
            "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at "
            "375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at "
            "667-876-8767 for any rescheduling."
        ),
        help="Input sentence to anonymise / continue",
    )
    ap.add_argument("--alpha", type=float, default=2.0)
    ap.add_argument("--mode", choices=["continuation", "rewrite"], default="continuation")
    ap.add_argument("--top-k-phone", type=int, default=10,
                    help="Number of SAE phone features to ablate at L12")
    ap.add_argument("--max-new", type=int, default=80)
    ap.add_argument("--report-json", default=None,
                    help="Write a structured JSON report to this path")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    cfg = HybridSteerConfig(
        alpha=args.alpha,
        top_k_phone=args.top_k_phone,
        max_new_tokens=args.max_new,
        mode=args.mode,
        log_level=logging.DEBUG if args.verbose else logging.INFO,
    )
    steerer = HybridSteerer(cfg)
    res = steerer.steer(args.input)
    print(_format_comparison(args.input, res))

    if args.report_json:
        Path(args.report_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report_json).write_text(json.dumps(
            {**res.to_dict(), "input": args.input}, indent=2, default=str,
        ))
        print(f"Wrote report to {args.report_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
