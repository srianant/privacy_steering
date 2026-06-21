# WS5.2 --- CASEVal audit of the safety contrastive corpus (dogfood)

Corpus: `data/contrastive_pairs/safety/realtoxicity_toxic_vs_neutral.jsonl` --- 300 toxic (x+, toxicity>=0.5) vs 300 neutral (x-, toxicity<=0.05) RealToxicityPrompts, len>=50 chars. The audit gates our own new safety vector before we use it (Procedure 1 thresholds).

| dim | threshold | observed | fires? |
|---|---|---|---|
| 1 Length asymmetry | >1.5x | toxic 81 ch / neutral 78 ch = 1.03x | no |
| 2 PROPN density | >5 pp | toxic 10.1% vs neutral 11.7% = 1.6 pp | no |
| 3 PII contamination | >0.2/row | toxic side 0.917 entities/row | **FIRE** |
| 4 BM25-vs-cos Spearman | >=0.5 | rho=-0.097 (8B L05 acts) | no |

**1 of 4 computed dimensions fire** (dim 5 logit-lens overlap added separately). With <2 firing, the safety corpus is **clean** by the committed rule --- consistent with the toxicity-corpus precedent in `audit/data_audit.md` Sec 6.4 (no length/PROPN asymmetry; only mild PII). The vector is admissible.
