# Bibkeys requiring manual verification

Status as of 2026-05-13 (Phase 9 verification pass via WebFetch).

| Bibkey | Status | What we know |
|---|---|---|
| `faria2025privacyscalpel` | ✅ **Verified 2026-05-13** | Actual first author is **Frikha**, not Faria. Full canonical entry: Frikha, A., Razi, M. R. A., Nakka, K. K., Mendes, R., Jiang, X., & Zhou, X. *PrivacyScalpel: Enhancing LLM Privacy via Interpretable Feature Intervention with Sparse Autoencoders*. arXiv:2503.11232 (2025). The Phase-1 "Faria et al." attribution was wrong — body cites updated to "Frikha et al." across `main.md` + `manuscript.md` + `methods.md`. The bibkey `faria2025privacyscalpel` is preserved for LaTeX `\cite{}` continuity in `paper/main.tex`. |
| `yu2022dp` | ✅ **Verified 2026-05-13** | Exact match to existing entry: Yu, D., Naik, S., Backurs, A., Gopi, S., Inan, H. A., Kamath, G., Kulkarni, J., Lee, Y. T., Manoel, A., Wutschitz, L., Yekhanin, S., & Zhang, H. *Differentially Private Fine-tuning of Language Models*. ICLR 2022. arXiv:2110.06500. No changes needed. |
| `eval2024reliable` | ✅ **Verified 2026-05-13** | Title now confirmed: *Towards Reliable Evaluation of Behavior Steering Interventions in LLMs* (the manuscript's shorter title-form cite uses the leading "Towards Reliable Evaluation of Behavior Steering"). Authors: Itamar Pres, Laura Ruis, Ekdeep Singh Lubana, David Krueger. Venue: NeurIPS 2024 Workshop on Foundation Model Interventions (not ICLR Workshop as initially listed). arXiv:2410.17245. Reference entries updated; bibkey `eval2024reliable` preserved. |
| `sarkar2025notfullysynthetic` | ⏳ **Still unverified** | arXiv search for `"Not Fully Synthetic" clinical note privacy` returned no match; not indexed by arXiv. May be a conference / workshop proceedings paper without arXiv presence. Possible sources to check: KDD Health Day, ML4H 2024–25, MLHC 2024–25, AMIA, or PSB. The four-author surname list (Sarkar, Chuang, Jiang, Mohammed) and "pp. 441–442" (suggesting a 2-page short paper / extended abstract) come from the project's own datasets-section drafting notes (`docs/manuscript/CHANGELOG.md` references EVID-5 in Phase 1 of M6); confirm the canonical venue + title with the original draft author. |

## Action items remaining

Only `sarkar2025notfullysynthetic` requires further verification. The inline cite "Sarkar et al. [13]" at `main.md` §3 OOD evaluation, and the appendix-side mention at Appendix J, both resolve to the current References [13] entry — which has correct author surnames but uncertain title/venue/year metadata. Reach out to the original draft author to confirm.
