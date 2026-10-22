# ARR Responsible NLP Checklist — draft answers

Drafted 2026-07-20 from the manuscript's actual content (ACL build of
`paper/main.tex`, post-CC-1). Section numbers refer to the ACL build
(`main_acl.pdf`): Limitations is §7 (after Conclusion), appendices A–C follow
the references. Items the manuscript cannot currently answer are flagged
**AUTHOR-DECISION** with what is needed.

## A — Every submission

**A1. Did you describe the limitations of your work?**
Yes — dedicated Limitations section (§7), covering: the safety externality
(2.3× 8B toxicity amplification, degeneration-entangled), no human
evaluation, tone-side meaning-preservation bound on composability,
corpus-asymmetry inheritance as a general caveat, single-vendor synthetic
generation (Claude Sonnet 4.5 only), and i2b2 pending DUA.

**A2. Did you discuss any potential risks of your work?**
Yes — the dual-use surface is a headline finding, not a footnote: RQ-C
(§4.3) measures the toxicity externality of privacy steering; §5 ("Dual-use
surface") discusses that safety interference does not track vector
non-orthogonality; deployment guidance mandates a runtime toxicity gate and
enumerates three deployment-blocking conditions; vectors ship as
`held_out` artifacts with deployment metadata flagging the toxic-input
restriction.

**A3. Do the abstract and introduction summarize the paper's main claims?**
Yes — abstract states CASEVal as the contribution with the case-study
headlines (procedure-transfer, 2.3× full-pool amplification with the
degeneration entanglement stated, ineffective safety-anchored projection);
numeric consistency between abstract/body/tables is mechanically enforced by
`scripts/check_numbers.py` against `results/claims_manifest.json`.

**A4. Did you use AI assistants (e.g., for writing or coding)?**
See section E below.

## B — Use or creation of scientific artifacts

Used: TAB, MIMIC-IV-Note, PhysioNet Deidentified Medical Text, MTSamples,
RealToxicityPrompts, Detoxify, Presidio, spaCy, Pavlick formality corpus,
Stanford Politeness (via Intel polite-guard), Yelp polarity, AI4Privacy
(code-level gold set). Created: three synthetic PII contrastive-pair corpora
(3 anonymisation methods × 4 variants), per-PII steering vectors and
deployment profiles, CASEVal audit artifacts.

**B1. Did you cite the creators of artifacts you used?**
Partially. Cited: TAB (Pilán et al.), MIMIC-IV-Note (Johnson et al.),
Deidentified Medical Text (Douglass et al.), Pavlick & Tetreault formality,
CAA/ActAdd/RepE, PrivacyScalpel, Wang & Isola (BM25 probe), the
local-LLM-only clinical policy (Sarkar et al.).
**AUTHOR-DECISION**: RealToxicityPrompts (Gehman et al. 2020) and Detoxify
(Hanu & Unitary 2020) are used extensively by name but have **no bib
entries**; Presidio, spaCy, Stanford Politeness / Intel polite-guard, and
Yelp polarity are named without formal citations; AI4Privacy
(pii-masking-300k) is used in the released quality-check code but never
mentioned in the manuscript. Adding citations is a content change —
deferred to the compression pass.

**B2. Did you discuss the license or terms of use of the artifacts?**
Partially. The manuscript states PhysioNet credentialed access for
MIMIC-IV-Note and notes MTSamples is public-domain; it does not state
licenses for TAB, RealToxicityPrompts, Detoxify, AI4Privacy, or the tone
corpora. **AUTHOR-DECISION**: add a license/terms paragraph (natural home:
Appendix, alongside the corpus inventory) and verify each artifact's actual
license before submission (PhysioNet credentialed-data licenses for
MIMIC/deidmedical; the repository licenses for TAB, RealToxicityPrompts,
Detoxify, AI4Privacy — do not assert them unverified).

**B3. Did you discuss if your use was consistent with the intended use?**
Yes for the sensitive corpora — credentialed PhysioNet corpora are used for
their intended de-identification/clinical-NLP research purpose, and the
manuscript states the project policy that PHI injection on credentialed
clinical text uses a local LLM only (no API round-trip), citing the
governing policy paper. Other artifacts are used as published benchmarks.

**B4. Did you discuss steps to anonymize data / handle PII and offensive content?**
Yes — this is the paper's subject matter: all PII in the created corpora is
synthetic (Claude-generated) or realistic surrogate PHI; MIMIC text is
de-identified upstream and synthetic PHI is re-injected locally;
RealToxicityPrompts toxic prefixes are used only as a measurement instrument
for the safety probe.

**B5. Did you provide documentation of the artifacts?**
Yes — released repository with reproduction harness (`reproduce.py`),
per-PII vectors, deployment profiles with `held_out`/deployment-mode
metadata, and the audit artifacts. **AUTHOR-DECISION**: the anonymized
review mirror (anonymous.4open.science) does not exist yet — create it
before submission (see `TODO(author)` in `build_acl.py`).

**B6. Did you report relevant statistics (splits, sizes) of the data?**
Yes — per-corpus n stated in §3.3 (synthetic_clinical n=199, MIMIC n=50,
deidmedical n=255 after phi_count ≥ 3 filter, TAB n=200), prompt-pool and
per-layer comparison counts per backbone (15,300 / 29,700 / 33,300), safety
n=500 per model.

## C — Computational experiments

**C1. Did you report the number of parameters, computational budget, and infrastructure?**
Yes — backbones with layer counts and d_model (Llama-3.2-1B: 16 layers /
2048; Llama-3.1-8B: 32 / 4096; Qwen3-8B-Base: 36 / 4096); Apple M4 Max
(128 GB unified memory), fp16 forward passes with fp32 vector storage;
runtimes stated (~45 min/model hybrid reproduction, ~6 h/model full
re-extraction). **AUTHOR-DECISION** (optional): an aggregate total-compute
estimate for all experiments is not stated; ARR treats this as
best-practice rather than mandatory.

**C2. Did you discuss the experimental setup and hyperparameters?**
Yes — per-model α (2 on 1B/8B, 4 on Qwen3 addresses/names), per-PII deployed
layers, the committed cleanness-gate thresholds (drop ≥ 0.5, std ≤ 0.10,
2/3 resample agreement), the five committed CASEVal thresholds plus a full
threshold-sensitivity sweep (§3.1.1), masked-mean pooling, and the
unit-norm vector form α is calibrated against.

**C3. Did you report descriptive statistics (error bars, significance)?**
Yes — every point estimate carries an explicit n and 95% CI; bootstrap CIs
are percentile intervals from 10,000 resamples (seed 0, paired);
significance is paired Wilcoxon signed-rank with Holm correction; effect
sizes are Cliff's δ; 3-seed resampling for the sweep.

**C4. Did you cite and report versions of existing packages/tools?**
Partially — Presidio, spaCy, and Detoxify are named; versions are pinned in
the released repository, not stated in the manuscript.
**AUTHOR-DECISION**: whether to add a package-version table to the appendix
or rely on the repository pin (common practice is a short appendix list).

## D — Human subjects / annotators

**Not applicable.** No human evaluation was run (stated in Limitations: the
planned Cohen's κ human-eval metric was not conducted; the qualitative
examples were curated by the authors, not external annotators). All D
sub-items: N/A.

## E — AI assistants

**E1. Did you use AI assistants, and did you state that use?**
Partially stated in the manuscript: Claude Sonnet 4.5 generated the
synthetic contrastive-pair corpora and injected synthetic PHI into
public-domain clinical scaffolds (stated, with the single-vendor limitation
in §7); a Claude-Sonnet-4.6 judge is part of the baseline triangulation and
the Detoxify agreement check (stated). **AUTHOR-DECISION**: use of AI
assistants for *writing and coding* during paper preparation is not
disclosed in the manuscript — decide the disclosure wording per the ARR
policy before submission.
