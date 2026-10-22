# Paper fix queue — staged edits for the next paper session

Prepared 2026-07-03 from `audit/claim_audit.md`. **No `paper/` file has been edited.** Each item gives file:line, the current string, and the proposed replacement. Line numbers are against the audited revision of `paper/main.tex` (532 lines) and `paper/appendix.tex` (177 lines); re-grep before applying in case the source shifted.

Legend: **[A] mechanical/factual** — unambiguous, low-judgment. **[B] framing** — needs an editorial decision. **[C] the two flagged defects.** **[D] soft/optional.**

---

## A — Mechanical factual corrections (verified against artifacts)

### A1. Appendix E: 8B baseline row is actually the 1B row — **APPLIED 2026-07-03 (D1 gate)**
`appendix.tex:109`
- Current: `\texttt{caa\_hybrid} drops to $\sim 0.22 / 0.71 / 0.46$ (addresses / names / phones)`
- Fix: `\texttt{caa\_hybrid} drops to $\sim 0.32 / 0.71 / 0.12$ (addresses / names / phones)`
- Evidence: `results/llama-3-1-8b/eval/baselines.md` → 0.317 / 0.714 / 0.115. The quoted 0.22/0.71/0.46 is verbatim the 1B row (`llama-3-2-1b/eval/baselines.md` 0.219/0.717/0.458).

### A2. §3: Qwen3-8B layer count and comparison total — **APPLIED 2026-07-03 (D1 gate)**
`main.tex:245`
- Current: `17 layers for Llama-3.2-1B and 33 layers each for Llama-3.1-8B and Qwen3-8B` … `(15{,}300 total on 1B; 29{,}700 each on 8B and Qwen3)`
- Fix: `17 layers for Llama-3.2-1B, 33 for Llama-3.1-8B, and 37 for Qwen3-8B` … `(15{,}300 total on 1B; 29{,}700 on 8B; 33{,}300 on Qwen3)`
- Evidence: Qwen3-8B has 36 blocks → 37 residual hook points (L00–L36), confirmed by row count in `results/qwen-3-8b/layer_sweep/*.md`. 37×300×3 = 33,300.

### A3. §5.1: 1B L16 addresses drop cites the wrong corpus bucket — **APPLIED 2026-07-03 (D1 gate)**
`main.tex:299`
- Current: `peaks at L16 (100\% depth, drop $0.804 \pm 0.021$)`
- Fix: `peaks at L16 (100\% depth, drop $0.806 \pm 0.028$)`
- Evidence: the deployed `pii_varying__pronoun__v0_minimal` corpus (which this sentence and Fig `fig:per-entity` name) gives 0.806 ± 0.028; 0.804 ± 0.021 is the `placeholder/v2_noisy` bucket. Matches the figure caption and `numbers_provenance.md`.

### A4. §5.4 + Appendix A: "SAE ≥60% monosemantic on every cell" is false for 1B — **APPLIED 2026-07-03 (D1 gate; also fixed App I 'five cells/~72%' → 'four 8B/Qwen3 cells/~70%' and A0 row)**
`main.tex:322` and `main.tex:489` (both say `$\geq 60\%$ on every cell across 1B / 8B / Qwen3`)
- Fix: change `$\geq 60\%$` → `$\geq 50\%$` in both places.
- Evidence: `results/llama-3-2-1b/sae/disentanglement.md §4` — names-L12 = 5/10 and addr-L08 = 5/10 (both 50%). The paper's own Appendix I already says "50–60% on 1B", so ≥50% reconciles the headline with the appendix.

### A5. §Safety: top-ten toxicity-mass range excludes Qwen3 — **APPLIED 2026-07-03 (D1 gate)**
`main.tex:362`
- Current: `the top ten prompts carry $40$--$69\%$ of the steered toxicity mass`
- Fix: `the top ten prompts carry $40$--$74\%$ of the steered toxicity mass`
- Evidence: recompute from parquets — 8B 40.1%, 1B 69.1%, Qwen3 74.0%.

### A6. Appendix J: corpus-size decomposition is wrong — **RESOLVED (2026-07-03), fix wording below**
`appendix.tex:168`
- Current: `450 source sentences $\times$ 3 anonymisation methods $=$ 1{,}350 rows each`
- **Ground truth (all three data cards `docs/data_cards/pii_{addresses,names,phones}.md`, identical):** per PII type = **150 unique source sentences**, **450 total rows** (= 150 × 3 anonymisation methods), split as in_domain pii_fixed 120 + in_domain pii_varying 240 + ood pii_varying 90. Across the three primaries: **450 unique sentences / 1,350 rows total.**
- So the paper's arithmetic "450 × 3 = 1,350" is right *as a global count*, but mislabels it: "450 source sentences" is the 3-type total (150 each) and "1,350 rows **each**" should be **450 each / 1,350 total**.
- **The 1,860 (names on-disk) is NOT the primary-corpus figure** — it is the sum of every stored names variant (v0_minimal 150 + v0_ai4privacy 50 + v1_multipronoun 80+30 + v1_rich 240+300 + v1_rich_multipronoun 320+120 + v2_noisy 240+90 + fixed_v1_rich 120 + fixed_v2_noisy 120 = 1,860), i.e. the same 150 source sentences re-expressed across ~6 corpus variants **plus** the v2_noisy robustness ablation (which Appendix J lists separately) and the ai4privacy reference. Not the number to cite.
- Fix: `150 source sentences per PII type $\times$ 3 anonymisation methods $=$ 450 rows each (1{,}350 across the three primaries)`.

---

## B — Framing / editorial decisions (pick a reading)

### B1. "8 of 9" vs "7–8 of 9" — **RESOLVED & APPLIED (2026-07-03): committed reading is "8 of 9".**
- History: the most recent revision (`61dcd96e`, 2026-06-21) set the body to "the headline **8 of 9** deployed cells"; the "7–8 of 9" hedge is the older wording that was left behind in the appendix + status docs.
- Applied: `paper/appendix.tex:75`, `numbers_provenance.md`, `docs/RESULTS.md`, `docs/scope_ethics_memo.md` all now say **8 of 9** (Qwen3-8B phones the sole non-deployed cell). appendix.pdf rebuilt.
- Intentionally left (companion/historical, separate stale-number debt): `docs/manuscript/manuscript_38pp.md`, `docs/manuscript/deck.md`, `docs/manuscript/CHANGELOG.md`.

### B2. §5.2 / Fig 3: "second place / Presidio wins every model" over-reaches
`main.tex:309`, `main.tex:313`, Fig 3 caption
- `results/stats_rigor_report.md` Flag #2: caa-hybrid vs the LLM-side baselines is Holm-significant in only 6/18 cells and directionally mixed → the runner-up ordering is **not statistically established**. Also on 8B, LoRA achieves perfect suppression (raw 0/0/0 → drop 1.000) and outranks both Presidio (addresses) and caa-hybrid.
- Decision: add a one-clause caveat ("the second-place ordering below Presidio is not statistically separable at the per-prompt level; on 8B LoRA also reaches the entity-typed floor") or restrict the "wins/second-place" language to the cells where it is significant.

### B3. Fig 6 caption: "dissolves the formality/politeness cosines" over-claims for politeness — **APPLIED 2026-07-03 (D1 gate; caption scoped to formality + below-boundary clause for politeness)**
Fig `composability` caption (`main.tex:473`) says "The high formality/politeness cosines are the superposition the cross-corpus audit dissolves."
- Applying Procedure 1 faithfully (both-corpora firing for length/PROPN, per Fig 2's "both >X" wording) to every audited pair (`experiments/caseval_sensitivity.py`): the audit fires **3/5 on formality×addresses** (robustly, full-grid stable) but only **1/5 on politeness×addresses** (clean) — the politeness collision (cos 0.769) rests on a *single* shared axis (length), below the ≥2/5 bar. So the ≥2/5 rule does **not** "dissolve" the politeness cosine; the caption conflates formality (decisively flagged) with politeness (below threshold).
- Decision: scope the caption to formality (e.g. "the high formality cosines are the superposition the audit dissolves; the politeness/sentiment collisions rest on a single corpus axis and sit at or below the ≥2/5 boundary"). This is honest and does not weaken the headline. Full per-pair verdicts in `results/caseval_sensitivity/summary.md`.

---

## C — The two flagged defects

### C1 (Defect A). Names-retraction CI: relabel to the true 95% interval — **APPLIED 2026-07-03 (commit 2c0b99a2): [0.654, 0.972] + n=78 in all three locations**
Three locations, all currently `95\% CI $[0.66, 0.96]$`:
- §5.6 `main.tex:287`
- Fig 10 caption (`fig:joint-mode`) `main.tex:520` — also change `$n$ as labelled` → `$n=78$`
- Appendix F `appendix.tex:129`
- Fix: `95\% CI $[0.654, 0.972]$` (or, if you prefer to keep the stored numbers, relabel `$[0.688, 0.958]$` as a **90%** interval — but 95% is the paper's stated convention).
- Evidence: verified by direct recompute from stored counts (n_pool=78, n(v>0)=14, seed 0): true 95% (2.5/97.5) = **[0.654, 0.972]** at both 10k and 1k resamples; the stored [0.688, 0.958] is a 90% (5/95) interval. `stats_rigor_report.md §4` concurs.
- Also: the global "10,000 resamples" claim (`main.tex:251`) is satisfied by [0.654, 0.972] (it holds at 10k), so no change needed there once the CI is corrected — but if you keep the stored 1k interval, carve this CI out of the 10k claim.

### C2 (Defect B). Reconcile the deployed vector form with Eq. 1 / Algorithm 1 / Figure 1 — **APPLIED 2026-07-03 (commit 2c0b99a2): Eq. 1 defines v̂, Alg. 1 consumes it, Fig. 1 + captions updated, α-calibration note added**
- Ground truth: the deployed hooks load the **L2-normalised** (`norm`) vector (`config/profiles/*.toml` `norm="norm"`; `hybrid_steer.py:_vec_path`), and α (2 for 1B/8B, 4 for Qwen3 addr/names) is applied to that normalised vector. §3.2 and Appendix C already say this correctly.
- Inconsistency: Eq. 1 (`main.tex:178`), Algorithm 1 (`main.tex:190-191`), Figure 1 step 2 (`main.tex:66`), and the Deployment-profile paragraph (`main.tex:232`) present the raw mean-difference `v^{(l)}` with no normalisation step.
- Fix (pick one): (a) add `\;v^{(l)} \leftarrow v^{(l)}/\lVert v^{(l)}\rVert_2` as a final line of Eq. 1 and reference it in Algorithm 1, or (b) add one sentence after Eq. 1 / in the Algorithm 1 caption: "the deployed hook uses the $L_2$-normalised $\hat v^{(l)}=v^{(l)}/\lVert v^{(l)}\rVert$ (§3.2); α is calibrated against $\hat v$." Option (b) is the smaller change.

---

## D — Soft / optional (low risk, author's discretion)

- **0.994 layer label** (`main.tex` abstract/§1/§5.6, Fig 2): "at layer 12" is true only for the formality side; the pairing is `cos(v_addr@L03, v_formality@L12)`, masked-mean-pooled. Now fully verified (masked-mean → 0.99–0.994; last-token → −0.031). Optional one-line footnote: "the addresses vector is taken at its deployed layer L03; the formality vector at L12; both masked-mean-pooled — the last-token variants give ≈0, which is itself diagnostic of the length asymmetry." (The composability figure caption at `main.tex:473` already states the pooling point.)
- **"~30 GPU-hours"** (`appendix.tex:105`): no artifact supports it; `data_audit.md`'s own reproduction block totals ~32 **minutes** across the three audit scripts. Either drop the figure, cite the true audit-script runtime, or, if it means the full noisy-corpus re-extraction (~6 h/model per §3), say so.
- **Qwen3-names SAE "Δ-drop +0.00"** (Appendix I): that is the k=10 value only; it rises to +0.25 at k≥30. If the point is "flat/inert", it does not hold for Qwen3-names past k=10 — either scope it to k=10 or use a genuinely flat cell.
- **Char-drop %** (§5.6 "~43%"): fine as printed ((55−31)/55 = 43.6%); just note `data_audit.md:101` prose says "54% relative difference" and `numbers_provenance.md` rounds to "44%" — harmonise the supporting docs, not the paper.
- **Table 4 (privacyscalpel) "This work — addresses 0.66"**: this is the deployed-layer sweep-peak drop (0.663), not the eval per-prompt mean (0.317); the table's "for orientation only" disclaimer covers it, but be aware the two numbers differ ~2×.
- **App B pooling-pilot table** (2.12/1.87/3.13/3.18) and **"49 of 50 MIMIC inject"**: internally plausible but have no backing artifact in `results/`. If challenged, regenerate the source or soften to "nearly all".

---

*All values in Sections A and C verified by opening the artifacts (and, for the safety/CI/cosine items, recomputing directly). Sections B and D are judgment calls flagged for the author.*
