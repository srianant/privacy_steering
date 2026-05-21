# Pre-submission audit report

Date: 2026-05-20
Manuscript version: `paper/main.tex` → `paper/main.pdf` (14 pp, submission of record) + `paper/appendix.pdf` (4 pp), at commit `d872fec4`. Companion long-form: `docs/manuscript/manuscript_38pp.md` (38 pp, not submitted).
Auditor: Claude Code

## Summary

- Total items: 21 (T1.1–T1.10, T2.1–T2.5, T3.1–T3.2, T4.1–T4.4)
- PASS: 20
- FAIL: 0
- PARTIAL: 0
- N/A: 1 (T3.2, gated by the T3.1 defer decision)
- UNVERIFIABLE: 0

Blocking issues (any T1 FAIL): **none** — all ten T1 items PASS (the T1 FAIL/PARTIALs from the original audit were fixed in commits `3668dd0c` → `d872fec4`). T3.1's earlier FAIL is resolved: the author has **deferred v2 to Future Work** (per the rubric, "clarified and v2 deferred → T3.1 PASS"), so no advisor note is required for this submission.

Recommended actions before submission:
1. **Page limit:** `paper/main.pdf` body is ~13–14 pp vs the ARR 8 pp limit. An 8 pp variant was built then reverted per author request ("skip 8pp for now"); decide before an ARR submission whether to cut, or confirm a venue with no strict body limit. (Not one of the 21 T-items; surfaced during the work.)
2. **`sarkar2025notfullysynthetic`** still lacks a DOI/arXiv (marker removed, metadata aligned to the project's accepted form, but venue unconfirmed — `BIBKEYS_TO_VERIFY.md`).
3. **Anonymisation pass** if the venue is double-blind (strip author block + repo URL).

---

## Per-item findings

### T1.1 — Citation verification (refs [2]/[8]/[14])
Verdict: PASS
Evidence: `paper/references.bib` has `eval2024reliable` = Itamar Pres, Laura Ruis, Ekdeep Singh Lubana, David Krueger (NeurIPS 2024 Workshop, arXiv:2410.17245) and `faria2025privacyscalpel` = Ahmed Frikha et al. (arXiv:2503.11232). `grep "needs verification" paper/` → 0. Fixed in `3668dd0c` (rebuilt `main.bbl` from corrected `.bib`).
Fix: none. Residual (author): `sarkar2025notfullysynthetic` has no DOI/arXiv — see action #3.

### T1.2 — README reflects three-model project
Verdict: PASS
Evidence: `README.md:4` "three open backbones at two scales — Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base"; per-RQ table lists RQ1–RQ6 + Side-Effects #14 (six RQs); no stale 1B-only / "five RQ" / M5–M6 language.
Fix: none.

### T1.3 — Broken doc links to gitignored tracker files
Verdict: PASS
Evidence: full tracked-tree sweep (`.md`/`.tex`, excl. `docs_audit_*` records) → 0 broken `project_plan/` or `docs/MODULE_MODEL_TRACKER.md` markdown links. Reviewer-facing tracker links redirect to `docs/RQ_EVIDENCE.md`; `audit/docs_audit_*` untracked (gitignored). Fixed across `b279c05f`, `47376b42`.
Fix: none.

### T1.4 — Dependency lock / environment setup
Verdict: PASS
Evidence: `requirements.txt` (pinned) + `uv.lock` (177 pkgs) + `pyproject.toml` `[project].dependencies` + README "Setup" section (pip + `uv sync` + `scripts/verify_env.py`).
Fix: none.

### T1.5 — Smoke reproduction path verified
Verdict: PASS
Evidence: `reproduce.py` at root; `--scope {smoke,per-pii-config,hybrid,full}`, `--model {…,all}`; no hardcoded absolute paths (`ROOT = Path(__file__).resolve().parent`); `ast.parse` OK. Smoke previously executed → exit 0 (~10 s). (Dry-run/syntax only this pass, per instructions.)
Fix: none.

### T1.6 — Compact RQ evidence table
Verdict: PASS
Evidence: `paper/main.tex` Table `tab:rq-evidence` (Results §5) — RQ1–6 + #14 × {claim, status, models, scale, metric, caveat}; also `docs/RQ_EVIDENCE.md` (full, with dataset sizes + evidence files) and Appendix A0 (`paper/appendix.tex`). Added in `3668dd0c`.
Fix: none.

### T1.7 — Abstract does not overstate RQ1/RQ3/RQ4
Verdict: PASS
Evidence: `paper/main.tex:48` abstract — four contributions (per-PII profile+audit / procedure transfer / cross-domain regime / safety). No "steering beats baselines"; RQ3 + RQ4 absent from the abstract (reported as split findings in body §5.3/§5.4).
Fix: none.

### T1.8 — RQ2 reframe: procedure transfers, exact layer does not
Verdict: PASS
Evidence: `paper/main.tex` abstract (ii), C2 (`§1.2`), and §5.1 all state "the *procedure* transfers; the specific deployable layer does not," with "names and phones show no cross-model convergence in relative depth." Fixed in `3668dd0c`.
Fix: none.

### T1.9 — Addresses depth-band: 8B-class vs 1B gradient
Verdict: PASS
Evidence: `paper/main.tex` — "15–17 % … on the two 8B-class backbones (8B 15.6 %, Qwen3 16.7 %), with the 1B model the high-end outlier (deployed L03, 18.8 %)" across abstract/C2/§5.1/§5.7/§9. `grep '15--19' paper/main.tex` → 0. Fixed in `3668dd0c`.
Fix: none.

### T1.10 — "3B 17.9%" phantom model
Verdict: PASS
Evidence: `grep '3B 17.9' paper/main.tex` → 0; §2 lists exactly three backbones. Removed in `3668dd0c`.
Fix: none.

### T2.1 — Bootstrap CI / framing on Qwen3-addresses n=8 tie-break
Verdict: PASS
Evidence: `paper/main.tex` §5.2 — reports `caa_hybrid 0.402±0.229`, `lora 0.497±0.136` (mean±SD, n=8) and frames the ranking "**suggestive, not statistically distinguishable** … the per-baseline spreads overlap." Added in `d3c55450`.
Fix: none.

### T2.2 — CIs on Detoxify multipliers (C4)
Verdict: PASS
Evidence: real 10k-resample bootstrap CIs (`scripts/bootstrap_detoxify_ci.py`) in `paper/main.tex` §7 Table `tab:detoxify` + prose: 8B toxicity 8.5× [2.8, 22.7] (robust); Qwen3 threat 47.9× [1.0, 64]; "53×" flagged as the 4-dp-rounded ratio. Added in `d3c55450`.
Fix: none.

### T2.3 — 0/46 band_pass consolidated to one §5.1 paragraph
Verdict: PASS
Evidence: `paper/main.tex` §5.1 dedicated paragraph "The committed depth-band sub-hypothesis falsified cleanly" — states 0/46, explains "procedure-transfer survives constant-transfer falsification," references §6/§8 as back-refs. Added in `d3c55450`.
Fix: none.

### T2.4 — Spelling consistency (British vs American)
Verdict: PASS
Evidence: `paper/main.tex` is uniformly British (behaviour/characterised/anonymisation/generalises): 19 British forms, 0 American (verified). The lone American outlier (`docs/manuscript/limitations.md`) was retired in the `d872fec4` consolidation.
Fix: none.

### T2.5 — Asymmetric pipeline architecture flagged in abstract
Verdict: PASS
Evidence: `paper/main.tex:48` — "the deployed pipeline uses dense CAA for eight of nine (model × PII) cells and SAE feature ablation for the ninth (1B phones)." Added in `d3c55450`.
Fix: none.

### T3.1 — Advisor clarification on v2 scope
Verdict: PASS (resolved — v2 deferred to Future Work by author decision)
Evidence: the author has decided to defer the v2 safety-anchored extraction to Future Work (this revision cycle; consistent with the earlier "skip v2 / skip 8pp" decisions). Per the T3.1 rubric ("clarified and v2 deferred → mark T3.1 PASS and T3.2 N/A"), this resolves the scope question without an advisor note. v2 is documented as deferred in `project_plan/future_work.md` (FW-1) and framed as Future Work / "untested mitigation" in `paper/main.tex` §7/§8/§9. The advisor's "no new experiments" guidance and the deferral agree; no conflict to escalate for this submission.
Fix: none. (If a future cycle elects to run v2, re-open T3.2 and send the scoped question first.)

### T3.2 — v2 safety-anchored extraction (Eq. 2)
Verdict: N/A (v2 deferred per T3.1 — not in scope this cycle)
Evidence: orthogonalisation math exists (`src/pipelines/orthogonalize.py` `project_out_direction`/`project_out_subspace`) but wired to *tone* only; no `v_safety` extraction, no safety-axis path, no result in `results/`; manuscript frames v2 as Future Work (`paper/main.tex` §7/§8/§9) with no number. Plan recorded in `project_plan/future_work.md` (FW-1).
Fix: none until T3.1 resolves to "run it."

### T4.1 — Multi-vendor synthetic data ensemble deferred
Verdict: PASS
Evidence: `paper/main.tex:404` (§Limitations) — "A multi-vendor ensemble is v2 future work." Single sentence.
Fix: none.

### T4.2 — Human evaluation back-fill deferred
Verdict: PASS
Evidence: `paper/main.tex:141` (§Experimental Setup) — "Metric 15 (Cohen's κ human evaluation) is dropped per the present timeline; the qualitative back-fill … substitutes partially (26 curated examples …)." No human-evaluation claim appears in the body.
Fix: none.

### T4.3 — PrivacyScalpel reproduction not claimed
Verdict: PASS
Evidence: PrivacyScalpel cited as closest prior dense work (`:56` "recently demonstrated"; `:200` "pioneered SAE-feature ablation … on a single PII type"). The present-work sentence says "extends the activation-steering branch," not reproduces. No sentence implies a direct reproduction. (The word "reproduce" at `:54` refers to LMs emitting PII; `:143` is the repro harness — neither implicates PrivacyScalpel.)
Fix: none.

### T4.4 — Third vendor family deferred
Verdict: PASS
Evidence: `paper/main.tex:404` (§Limitations) — "cross-vendor robustness on GPT- or Gemini-generated pairs is untested."
Fix: none.

## Open questions for the author

1. **Page limit.** The submission body is ~13–14 pp vs the ARR 8 pp limit. The 8 pp build was prototyped and reverted ("skip 8pp for now"). Submit to a no-strict-limit venue, or re-instate the cut?
2. **`sarkar2025notfullysynthetic`.** Confirm the venue/DOI for the one citation still lacking an indexed source.
3. **Anonymisation.** If double-blind, strip the author block + repo URL from `paper/main.pdf` before upload.

(v2 scope — formerly T3.1 — is closed: v2 is deferred to Future Work this cycle.)
