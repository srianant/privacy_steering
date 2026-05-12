# Bibkeys requiring manual verification

Generated during the 2026-05-12 `paper/main.tex` restructure. Four entries in `paper/references.bib` carry a `note = {Citation needs verification}` field. Author should confirm the canonical entry before camera-ready submission.

| Bibkey | What I wrote | What needs verification |
|---|---|---|
| `faria2025privacyscalpel` | Faria et al., "PrivacyScalpel: SAE-feature ablation for privacy-preserving generation" (arXiv preprint, 2025) | Exact author list + canonical title + arXiv ID. The bibkey suggests this is the Faria et al. paper on email-PII suppression via SAE feature ablation that the manuscript cites as the closest prior work; I could not locate a canonical arXiv listing during the restructure. |
| `yu2022dp` | Yu et al., "Differentially Private Fine-tuning of Language Models", ICLR 2022, arXiv:2110.06500 | I picked the most likely match from the project's `RQ_STATUS.md` mention of *"Yu et al., Strong Differential-Privacy Learners (2022)"* (per `docs/manuscript/manuscript.md:89`). The canonical reference for the title I used at ICLR 2022 is correct; verify it's the intended Yu paper. |
| `eval2024reliable` | Anonymous, "Towards Reliable Evaluation of Behavior Steering", ICLR 2024 Workshop on Secure and Trustworthy LLMs | Project doc cites this as "*Towards Reliable Evaluation of Behavior Steering* (2024)" without authors. I left `author = {Anonymous}` and the venue as ICLR-workshop; verify the actual author list and confirm the venue. Possibly Tan et al. or similar — author should fill in. |
| `sarkar2025notfullysynthetic` | Sarkar / Chuang / Jiang / Mohammed, "Not Fully Synthetic: Hybrid PHI Injection for Realistic Clinical Privacy Benchmarks" (arXiv preprint, 2025) | Title is my reconstruction from `datasets.md:88` which mentions *"(Sarkar et al. 2025)"* in the clinical-OOD section. The four-author surname list comes from `docs/manuscript/manuscript.md:100`. The arXiv ID needs to be located and the exact title verified. |

All other 15 entries in `references.bib` use canonical metadata (arXiv ID, ACL Anthology, PhysioNet DOI, or TACL volume/issue) and should not need further verification.
