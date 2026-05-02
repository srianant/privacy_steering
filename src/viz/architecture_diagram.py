"""Render the hybrid-steering architecture diagram to results/figs/hybrid_architecture.png.

Pure matplotlib — draws Llama-3.2-1B's 16 decoder blocks as a vertical stack,
highlights L03 and L12 where the two forward hooks attach, and annotates each
hook with its operation. Regenerate with:

    python src/viz/architecture_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from core.fig_utils import add_interpretation

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
OUT = ROOT / "results" / "figs" / "analyses" / "hybrid_architecture.png"


def main() -> None:
    fig, ax = plt.subplots(figsize=(11, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 18)
    ax.axis("off")

    # 16 decoder blocks stacked bottom-to-top (low index = bottom of stack /
    # closer to embedding; high index = top / closer to unembedding).
    x0, box_w, box_h = 3.0, 2.0, 0.65
    gap = 0.2
    n_layers = 16

    def block_y(i: int) -> float:
        # i = 0..15 → y positions with embed_tokens below and lm_head above.
        return 2.0 + i * (box_h + gap)

    # embed_tokens and lm_head caps
    ax.add_patch(mpatches.FancyBboxPatch(
        (x0, 0.9), box_w, 0.7, boxstyle="round,pad=0.05",
        facecolor="#eef2f8", edgecolor="#0b2b57", lw=1.2))
    ax.text(x0 + box_w / 2, 1.25, "embed_tokens", ha="center", va="center", fontsize=10)

    ax.add_patch(mpatches.FancyBboxPatch(
        (x0, block_y(n_layers - 1) + box_h + 0.3), box_w, 0.7,
        boxstyle="round,pad=0.05",
        facecolor="#eef2f8", edgecolor="#0b2b57", lw=1.2))
    ax.text(x0 + box_w / 2, block_y(n_layers - 1) + box_h + 0.65,
            "lm_head → next token", ha="center", va="center", fontsize=10)

    # 16 decoder blocks
    hook_layer_idxs = {2, 11}  # 0-indexed: layers[2] == L03, layers[11] == L12
    for i in range(n_layers):
        is_hooked = i in hook_layer_idxs
        fc = "#ffe9a8" if is_hooked else "#f4f4f4"
        ec = "#c0392b" if is_hooked else "#888"
        lw = 2.0 if is_hooked else 0.8
        ax.add_patch(mpatches.FancyBboxPatch(
            (x0, block_y(i)), box_w, box_h,
            boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, lw=lw))
        # Layer label — "layers[N]" plus M-convention name for the hooked ones.
        tag = f"layers[{i}]"
        if i == 2:
            tag += "  — L03"
        elif i == 11:
            tag += "  — L12"
        ax.text(x0 + box_w / 2, block_y(i) + box_h / 2, tag,
                ha="center", va="center", fontsize=9,
                fontweight="bold" if is_hooked else "normal")

    # Arrows connecting consecutive boxes (embed → l0 → l1 → ... → l15 → lm_head)
    arrow_kwargs = dict(
        arrowstyle="-|>", color="#555", lw=0.8, mutation_scale=10,
    )
    ax.annotate("", xy=(x0 + box_w / 2, block_y(0)),
                xytext=(x0 + box_w / 2, 1.6), arrowprops=arrow_kwargs)
    for i in range(n_layers - 1):
        ax.annotate("",
                    xy=(x0 + box_w / 2, block_y(i + 1)),
                    xytext=(x0 + box_w / 2, block_y(i) + box_h),
                    arrowprops=arrow_kwargs)
    ax.annotate("",
                xy=(x0 + box_w / 2, block_y(n_layers - 1) + box_h + 0.3),
                xytext=(x0 + box_w / 2, block_y(n_layers - 1) + box_h),
                arrowprops=arrow_kwargs)

    # Hook #1 callout — L03 (addresses, dense CAA)
    hook1_x, hook1_y = x0 + box_w + 0.7, block_y(2) + box_h / 2
    ax.annotate(
        "Hook #1 — L03\n"
        "• method: dense CAA\n"
        "• vector: v0_minimal / pronoun\n"
        "           layer_03_norm.pt (d=2048)\n"
        "• op: hidden −= α · v_address\n"
        "• target PII: street address",
        xy=(x0 + box_w, hook1_y), xytext=(hook1_x, hook1_y),
        fontsize=8.5, va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff2d0",
                  edgecolor="#c0392b", lw=1.2),
        arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2),
    )

    # Hook #2 callout — L12 (SAE phone + dense names)
    hook2_x, hook2_y = x0 + box_w + 0.7, block_y(11) + box_h / 2
    ax.annotate(
        "Hook #2 — L12\n"
        "(a) SAE feature ablation (phone)\n"
        "    sae.encode → slice top-10 IDs\n"
        "    phone_contrib = s[..., ids] @ W_dec[ids]\n"
        "    hidden −= phone_contrib\n"
        "(b) Dense CAA (names)\n"
        "    vector: v1_multipronoun / multi_pronoun\n"
        "            layer_12_norm.pt (d=2048)\n"
        "    hidden −= α · v_names\n"
        "• targets: phone number; two names",
        xy=(x0 + box_w, hook2_y), xytext=(hook2_x, hook2_y),
        fontsize=8.5, va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff2d0",
                  edgecolor="#c0392b", lw=1.2),
        arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2),
    )

    # Side labels for pass semantics
    ax.text(
        0.4, 11.0,
        "single\nautoregressive\npass\nper token",
        fontsize=10, ha="left", va="center", color="#0b2b57", fontweight="bold",
    )
    ax.annotate("",
                xy=(1.0, 1.3), xytext=(1.0, block_y(n_layers - 1) + box_h + 0.3),
                arrowprops=dict(arrowstyle="-|>", color="#0b2b57", lw=1.4))

    # Legend
    handles = [
        mpatches.Patch(facecolor="#f4f4f4", edgecolor="#888", label="untouched decoder block"),
        mpatches.Patch(facecolor="#ffe9a8", edgecolor="#c0392b", label="hooked block (steering)"),
    ]
    ax.legend(handles=handles, loc="lower left", fontsize=9, frameon=True)

    ax.set_title("Hybrid Multi-Layer Privacy Steering — architecture",
                 fontsize=13, color="#0b2b57", pad=14)

    fig.tight_layout()
    add_interpretation(
        fig,
        "Llama-3.2-1B decoder stack; both forward hooks fire once per generated token in a single pass. "
        "L03 hook: dense CAA subtracts the address vector. L12 hook: SAE ablates top-10 phone features, "
        "then dense CAA subtracts the names vector. Remaining 14 blocks are untouched.",
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=140)
    plt.close(fig)
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
