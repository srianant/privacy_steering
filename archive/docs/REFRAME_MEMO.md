# Reframe memo — audit protocol as the centerpiece (WS1.1)

Inputs read: `paper/main.tex`, `docs/REVISION_INVENTORY.md`. Advisor feedback: the
paper reads as several papers stapled together; the strongest, most general
contribution is the **cross-corpus audit protocol** (Procedure 1 / §5.6). This
memo proposes the reframe with privacy steering demoted to a *case study*.
**No `.tex` edited.**

---

## 1. New centerpiece (one paragraph)

We present a **5-dimension cross-corpus audit protocol** that triages suspect
cosine measurements between CAA-style steering vectors before they are read as
representation-level findings. The protocol checks the two contrastive corpora
behind a vector pair along five axes — length asymmetry, PROPN density, entity
(PII) contamination, BM25-vs-cosine Spearman ("lexical cheat-code") correlation,
and logit-lens token overlap — and fires when ≥2 of 5 flag an upstream
asymmetry. We motivate it with a concrete failure it dissolves: an apparent
concept-superposition finding, `cos(v_formality, v_addr) = 0.994` at L12 of
Llama-3.2-1B, which the audit shows is corpus-driven (a ~44%-per-row length
contraction under address pronominalisation plus a 3.2× length-bimodal formality
corpus), not a shared latent direction. The protocol is validated through a
privacy-steering case study spanning 3 backbones (Llama-3.2-1B / Llama-3.1-8B /
Qwen3-8B-Base), 3 PII types (names, addresses, phones), and 4 OOD corpora (TAB
legal + 3 clinical), where it also gates a deployable layer-finding procedure and
surfaces a scale-dependent safety side-effect.

> ⚠ Two framing items the protocol-as-centerpiece needs (flagged, not yet in the
> `.tex`): (a) the **"≥2-of-5 firing rule"** is *new* — the paper currently
> reports the 0.994 case as "all five dimensions flagged" (Fig 7 caption); the
> decision rule must be defined explicitly when we promote the protocol. (b) The
> 5 dimensions are assembled across `src/audit/corpus_audit.py` (dims 1–3) and
> `src/pipelines/vector_quality_check.py` (dims 4–5) — not one module
> (REVISION_INVENTORY F2); a unified `Procedure 1` definition should name both.

---

## 2. Candidate names (Vizuara house style: pronounceable, ≤8 letters, evoke audit/corpus/steering-vector)

Reference style: GBEval, CBEval, HULLMI, BIASMIX. Collision checks are from my
training knowledge — **re-verify with a live search before committing.**

| # | Name | Expansion | Rationale | Collision check |
|---|---|---|---|---|
| 1 | **CASA** | Cross-corpus Asymmetry Steering Audit | 4 letters, clean, says exactly what it does | Common word ("house"); CASA = Court-Appointed Special Advocate; no major ML tool — **mild** |
| 2 | **CAVEAT** | Corpus-Asymmetry Vector-Embedding Audit Triage | The protocol *is* a caveat against naïve cosine — self-describing + memorable | "caveat" is a common English word → memorable but not unique — **mild/medium** |
| 3 | **CASTA** | Cross-corpus Asymmetry STeering-vector Audit | 5 letters, pronounceable, distinctive | "casta" (Spanish caste paintings); negligible ML collision — **low** |
| 4 | **CORVAT** | CORpus-Vector Asymmetry Triage | Evokes corpus+vector; novel token | Near "cravat"/"Corvette"; no ML tool — **low** |
| 5 | **CASEval** | Corpus-Asymmetry Steering EVALuation | Vizuara "-Eval" suffix; doubles as "case (study) eval" | "case eval" generic; no specific tool — **low** |
| 6 | **CCAP** | Cross-Corpus Audit Protocol | Literal; "see-cap" | CCAP = Cisco Converged Cable Access Platform; a clinical CCAP — **medium** |
| 7 | **CASPR** | Corpus-Asymmetry Steering-Probe Review | 5 letters, "casper", friendly | Casper (ghost/mattress); CASPER exists in a few papers — **medium** |
| 8 | **CORSA** | CORpus-asymmetry Steering Audit | 5 letters, pronounceable | Opel/Vauxhall Corsa (car) — **medium (brand)** |
| 9 | **SVAUDIT** | Steering-Vector AUDIT | Maximally literal; unambiguous | None known — **low** (but reads as "SV-Audit", slightly clunky) |
| 10 | **TRACE** | Triage of Representation Asymmetry in Corpus Embeddings | Evokes "trace the cause"; clean backronym | TRACE is heavily reused in ML/security — **high** |

**My shortlist for pronounceability + low collision + on-message:** **CASTA**,
**CASA**, **CORVAT**, **CASEval**. **CAVEAT** is the most *memorable* if you're
willing to accept it being a dictionary word.

---

## 3. Keep / demote / cut — every claim, RQ, non-claim, and results subsection

Rule applied: split-status RQs (RQ3, RQ4) → **appendix**; C4 safety → **main
(case-study headline side-effect)**; RQ1 baselines → **main (context)**; the
audit (C1 audit-half / RQ6 / §5.6) → **centerpiece**.

Legend: **(a) centerpiece**, **(b) case-study support**, **(c) appendix**, **(d) cut**.

### Contributions
| Item | Current | Class | Note |
|---|---|---|---|
| C1 | Per-PII layer profile **+ audit-as-methodology** | **(a)+(b)** — **split it** | The *audit half* becomes the centerpiece (C1′); the per-PII profile becomes case-study support |
| C2 | Layer-finding procedure transfers across scale | **(b)** | The deployment procedure, gated by the audit; case-study evidence |
| C3 | Cross-domain regime classification | **(b)** | RQ5 = done; keep as case-study breadth |
| C4 | Privacy steering perturbs safety (scale-dependent sign) | **(b) main** | Case study's headline side-effect (per rule) — 8B 2.3×, 1B 0.3× |

### Research questions
| RQ | Claim (status) | Class | Note |
|---|---|---|---|
| RQ1 | Presidio wins leakage; steering loses contextual tie-break (partial) | **(b)** | Baselines stay as context (per rule) |
| RQ2 | Sweep+gate procedure transfers (done) | **(b)** | Procedure-transfer evidence under the audit gate |
| RQ3 | Composability (split) | **(c) appendix** | Per rule → "Negative results" appendix (WS1.4) |
| RQ4 | SAE disentanglement (split) | **(c) appendix** | Per rule → "Negative results" appendix (WS1.4) |
| RQ5 | Cross-domain transfer by structure (done) | **(b)** | Case-study breadth |
| RQ6 | Cross-corpus audit-as-methodology (done) | **(a)** | **The centerpiece** |

### Three non-claims
| Non-claim | Class | Note |
|---|---|---|
| (i) tone composability as deployable cell | **(c) appendix** | Folds into the RQ3 negative-results appendix |
| (ii) SAE ablation as cross-model causal mechanism | **(c) appendix** | Folds into the RQ4 negative-results appendix |
| (iii) 1B phones via dense CAA | **(b) main, as scoping** | One-line scoping caveat (deployed path uses SAE@L12); keep in main |

### Results subsections
| § | Title (RQ) | Class | Note |
|---|---|---|---|
| 5.1 | Localisation transfers across scales (RQ2) | **(b)** | Procedure-transfer, audit-gated |
| 5.2 | Efficiency vs. baselines (RQ1) | **(b)** | Context (Presidio vs steering) |
| 5.3 | Composability (RQ3) | **(c) appendix** | Move + 3–4 sentence main-text summary (WS1.4) |
| 5.4 | SAE disentanglement (RQ4) | **(c) appendix** | Move + 3–4 sentence main-text summary (WS1.4) |
| 5.5 | Cross-domain transferability (RQ5) | **(b)** | Case-study breadth |
| 5.6 | Cross-corpus audit protocol (RQ6) | **(a)** | **Promote to lead results section; expand to Procedure 1 + firing rule** |

Nothing is classified **(d) cut** — the split material becomes appendix
"negative/scoping" results, which strengthens the audit narrative ("what the
audit-gated pipeline does *not* support") rather than disappearing.

---

## 4. Single takeaway sentence — 3 options

1. **"Audit the corpora before you interpret the cosine."** *(given; crispest, imperative)*
2. **"A high cosine between steering vectors is a corpus artifact until an audit proves otherwise."** *(states the default-explanation flip)*
3. **"Before you read geometry as representation, rule out the corpus."** *(generalises beyond cosine/steering)*

Recommendation: **#1** as the memorable tagline (intro + conclusion), with **#2**
as the slightly-more-precise Discussion-opening variant (supports WS1.3's
"varied wording, same claim").

---

## 5. Flags / inputs needed before WS1.2–1.4

- **🚩 Abstract beat (4) number is stale.** The WS1.2 spec says "robustly amplifies
  toxicity **8.5×** on Llama-3.1-8B (n=<UPDATED-N from WS4>)". Per WS4 (4.1), the
  **robust** value at **n=500 is 2.3× [1.4, 4.1]**; the **8.5×** was the **n=50**
  upper-tail estimate (89th-pctile draw) — see `results/safety_n500__papervec_table.md`,
  Table 3, and the WS4 power note. **"8.5× at n=500" is not supported.** Proposed
  beat-(4) wording for 1.2: *"…robustly amplifies overall toxicity on
  Llama-3.1-8B — 8.5× at the original n=50, stabilising to 2.3× [1.4, 4.1] at
  n=500 — with a safety-anchored projection as the proposed mitigation."* Confirm
  before I draft the abstract.
- **Title variants (WS1.2 preview)**, once you pick `<NAME>`:
  1. `<NAME>: A Cross-Corpus Audit Protocol for Activation-Steering Claims, with Privacy Steering as a Case Study`
  2. `<NAME>: Auditing Corpus Asymmetry Behind Steering-Vector Cosines — a Privacy-Steering Case Study`
  3. `<NAME>: Triaging Steering-Vector Similarity Claims with a Cross-Corpus Audit (Privacy Steering Case Study)`
- **Numbers I can verify against the repo** for the abstract: cos=0.994 (`audit/data_audit.md`); ~44% length contraction + 3.2× formality ratio (same); 3 backbones / 3 PII / 4 OOD; 8B 2.3× [1.4,4.1] at n=500. **Cannot verify**: the literal "8.5× at n=500" (contradicted — see flag above); the "≥2-of-5 firing rule" (not yet defined in `.tex` — needs adding as part of the reframe).
- **WS1.4 dependency:** demoting RQ3/RQ4 shrinks Table 2; the user noted "per WS8.3 it will shrink anyway." Coordinate so we don't double-edit Table 2.

**Next:** tell me the chosen `<NAME>` (and confirm the beat-(4) wording) → I draft the WS1.2 title + abstract diff for your approval before writing.
