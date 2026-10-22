# WS8.1 old -> new section map

| Old structure | New structure |
|---|---|
| Abstract | Abstract (unchanged) |
| 1 Introduction (Fig 1, 3 RQs, 3 contributions) | 1 Introduction (unchanged) |
| Related Work (placed after Methods) | **2 Related Work** (moved up; + positioning + PrivacyScalpel tables) |
| 2 Experimental setup | merged into **3 Methodology** -> 3.2 Steering pipeline + 3.3 Evaluation framework |
| 3 Methods (Procedure 1 audit, Eq. 1, ActAdd hook, variants) | merged into **3 Methodology**: Procedure 1 promoted to **3.1 Cross-corpus audit protocol (CASEVal)**; CAA/hook/pooling/variants -> 3.2 |
| 4 Results: 5.1 RQ-A audit, 5.2 RQ-B layers, 5.3 baselines, scope, 5.5 cross-domain | **4 Findings**: 4.1 Audit case study (RQ-A); 4.2 Transfer across scale and domain (RQ-B) with 4.2.1 baselines, 4.2.2 scope, 4.2.3 cross-domain |
| 7 Safety and ethics (separate top-level section) | folded into **4.3 Safety side-effects and mitigation (RQ-C)** |
| 6 Discussion (+ Why these patterns emerge) | **5 Discussion** (unchanged) |
| 8 Limitations | **6 Limitations** |
| 9 Conclusion | **7 Conclusion** |
| (none) | **Code Availability** line (new) |
| References (after appendices) | **References moved before Appendices** |
| Appendix: Negative results, Additional figures | Appendices (unchanged) |

Reorder was content-preserving (label/cite/ref multiset unchanged; `sec:setup` and `sec:methods` kept as alias labels so no cross-reference broke). Compiles 19 pp, zero undefined references.
