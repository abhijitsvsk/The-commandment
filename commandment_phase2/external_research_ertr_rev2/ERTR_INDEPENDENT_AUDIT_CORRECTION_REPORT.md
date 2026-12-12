# THE COMMANDMENT — ERTR INDEPENDENT AUDIT CORRECTION REPORT (REVISION 2)

**Date:** `2026-12-12`  
**Preserved Original Package:** `commandment_phase2/external_research_ertr/` & [COMMANDMENT_ERTR_COMPREHENSIVE_RESEARCH_EXPORT.zip](file:///d:/Z_shared/Gravity%20needs/decide/COMMANDMENT_ERTR_COMPREHENSIVE_RESEARCH_EXPORT.zip) (byte-identical untouched).  
**Corrective Revision Root:** `commandment_phase2/external_research_ertr_rev2/`  
**Python Environment:** `Python 3.13.5` (stdlib only, zero production imports, zero corpus reads).

---

## 1. Executive Summary of Audit Findings (`ERTR-F01`..`ERTR-F08`, §9, §10)

All eight independent review findings plus the Section 9 aspect-extraction audit and Section 10 experimental protocol reconciliation were **reproduced verbatim against Rev1 code** and **resolved in isolated Rev2 implementations and specifications**:

| Finding | Exact Rev1 Defect & Location | Reproduced Counterexample Output (`[VERIFIED FACT]`) | Rev2 Resolution & Module |
|---|---|---|---|
| **ERTR-F01** (`Fusion Math`) | `fusion_ref.py L98, L130` divided by static `sum(weights)` even when sparse channels had `maxima[j] == 0`. | Two equal channels `[1, 1]`, one active (`100_000`), one empty `[]` -> returned **`[('skill-a', '1/2', 0.5)]` instead of `1.0`**. | Active weight denominator `sum(w_j for w_j, mx_j if mx_j > 0)` in `fusion_ref_rev2.py`; proved within-query rank invariance over 50 random trials; preserved `DRR B2-A`. |
| **ERTR-F02** (`Stat Calibration`) | `selective_gate_ref.py L147-200` computed conditional `errors / covered` over accepted items and applied ordinary Clopper–Pearson broadly. | At `kappa>=0.80` (`10` pos clean, `5` neg FP, `115` neg closed): Rev1 returned `0.333333` (pooled) / `1.0` (neg-only), NOT canonical Neg FPR (`5/120 = 0.041667`). | Separated 5 distinct estimators in `calibration_ref_rev2.py`; proved cluster anti-coverage (`<90%` vs nominal `95%`) on 30 correlated groups × 4 clones; derived exact sample-size feasibility (`N=50` zero-error UCB = `5.82% > 5%`). |
| **ERTR-F03** (`Activation Contract`) | `selective_gate_ref.py L135-136` clamped `kappa=1.0` while rejecting `activate = False` when `specificity < 0.50`. | `[30.0 meta, 40.0 full, spec=4.9/10.0=0.49]` -> **`kappa=1.0, specificity_ratio=0.49, activate=False`**. | Enforced ordered exact predicate (`hard exclusion -> rule -> specificity eligibility -> monotone quantized units`) in `selective_gate_ref_rev2.py`; separated `QueryLevelSignals` vs `CandidateConditionedSignals`; modeled `H-ACT-1/2/3`. |
| **ERTR-F04** (`Token Budget`) | `xquad_aspect_ref.py L98-101, L118-120` skipped `max_tokens` on candidate #1 (`and selected`) & `n_aspects == 0`. | `[S100, token_cost=100]` under `max_tokens=10` returned **`[('S100', 0.9)]`** on BOTH 1-aspect & no-aspect branches. | Enforced `max_tokens` strictly on every path (`xquad_aspect_ref_rev2.py`); added tests for `max_tokens=0`, exact cap, oversized candidate #1, no aspects, and knapsack suboptimality counterexample. |
| **ERTR-F05** (`Rule Locks`) | Rule locks (`S_0`) were described only in prose in Rev1 `xquad_aspect_ref.py`; zero enforcement existed. | *(Missing feature + infeasibility handling absent.)* | Added `locked_ids` initialization (`S_0`), updating selected set, `uncovered[i]`, `used_tokens`, `max_k`, deduplication, ordering, and `InfeasibleSelectionError`. |
| **ERTR-F06** (`Benchmark Scope`) | Rev1 `test_synthetic_end_to_end_latency_budget` reused 1 BM25F list across 3 channels and derived `aspect_probs` from global `base_rel`. | `1.599 ms` was mischaracterized as end-to-end; actually a **partial microbenchmark**. | Relabeled Rev1 timing `PARTIAL_SYNTHETIC_MICROBENCHMARK`; built genuine 9-stage `research_pipeline_benchmark_rev2.py` across `N = 95, 250, 500, 1000, 5000`. |
| **ERTR-F07** (`Comparators`) | Rev1 `test_xquad_beats_cumulative_nmarrf...` constructed disconnected inputs for NMARRF vs xQuAD. | Separate input lists masked genuine generalist/diversity trade-offs. | Built `shared_evidence_matrix_rev2.py` driving `Score-Aware`, `NMARRF`, `xQuAD(0.55)`, `xQuAD(0.75)`, & `Coverage Objective` from one shared evidence matrix across 6 balanced adversarial scenarios (including greedy failure traps). |
| **ERTR-F08** (`BM25F Isolation`) | Rev1 lacked duplicate-ID rejection, matched post-saturation IDF control, scoped anti-terms, and explicit IEEE-754 quantization scoping. | Quantized integer outputs could be misread as fully exact arithmetic. | Added `canonicalize_corpus_rev2` (duplicate rejection), `post_saturation_field_bm25_rev2(use_global_idf=True)`, `alpha_neg`, empty-field safety, and explicit float-before-quantization spec (`bm25f_ref_rev2.py`). |
| **Section 9** (`Aspects`) | `"Do not deploy; only review the changes"` emitted positive aspect `('do','not','deploy')`; `"Use Python, pandas, and NumPy"` dropped `"pandas"` & `"numpy"`. | `v5_decomposition.py`: `REJECT_NEGATION` & `INVALID_CLAUSE`; Rev1: `(('do','not','deploy'), ('only','review','changes'))` and **`(('use','python'),)`**. | Built `aspect_extraction_rev2.py` with protected quotes/code, negation scope suppression (`negated_terms`), coordinated list preservation, `>=5` handling, and preserved raw `Q_0`. |
| **Section 10** (`Protocol`) | Rev1 `B3–B6` conflated research tracks with frozen `DRR` stages and `10 ms` vs `50 ms`. | Unapproved `Rev2-A1..A5` needed clear non-automatic separation from `AUTH` ledger. | Replaced `B3–B6` with provisional `R1–R7` matched stages, preserved mandatory `P95 < 50 ms` (`10 ms` aspirational), separated `Top-8` vs adaptive shortlists, and reconciled `TRACK_B_DEV_V1` amendments as unapproved. |

---

## 2. Detailed Verification Highlights (`[VERIFIED FACT]`)

### 2.1 Section 9 Reproduction: Parser Behavior Comparison
1. **Prompt 1:** `"Do not deploy; only review the changes"`
   - **Router v5 (`v5_decomposition.py`):** `{'mode': 'UNSPLIT', 'M': 0, 'aspects': [], 'reason': 'REJECT_NEGATION'}` (`NEGATION_RE` blocks splitting). However, **`tokenize()`** returns `['deploy', 'review', 'changes']` because `do`, `not`, `only`, `the` are in `STOP_WORDS`—causing raw BM25 to positively match `"deploy"`.
   - **Rev1 Soft Aspects (`xquad_aspect_ref.py`):** `(('do', 'not', 'deploy'), ('only', 'review', 'changes'))` — actively emits `"deploy"` as a sub-aspect!
   - **Rev2 LER Extractor (`aspect_extraction_rev2.py`):** Emits `positive_aspects = (('review', 'changes'),)`, `negated_aspects = (('deploy',),)`, `negated_terms = ('deploy',)`, while preserving full `raw_query_tokens = ('do', 'not', 'deploy', 'only', 'review', 'changes')` for transparent fallback/logging.
2. **Prompt 2:** `"Use Python, pandas, and NumPy"`
   - **Router v5 (`v5_decomposition.py`):** `{'mode': 'UNSPLIT', 'M': 0, 'aspects': [], 'reason': 'INVALID_CLAUSE'}` (`"use"` absent from 32-verb `VERBS_BASE`; `"pandas"` & `"numpy"` fail 2-token clause check).
   - **Rev1 Soft Aspects (`xquad_aspect_ref.py`):** Returns **`(('use', 'python'),)`** — silently discards `"pandas"` and `"numpy"`.
   - **Rev2 LER Extractor (`aspect_extraction_rev2.py`):** Coalesces short coordinated entities into `(('use', 'python', 'pandas', 'numpy'),)` — zero meaningful tokens discarded.

### 2.2 Multi-Scale Benchmark Clarification (`ERTR-F06`)
- Measured on Windows 11, Python `3.13.5`, Intel64 (`cpu_count=22`), `gc.disable()`, `time.perf_counter_ns()`, `80` warmup + `400` timed calls per scale (all 9 real stages active, synthetic catalogs ONLY — **NOT** production latency):
  - `N = 95`: **`P50 = 0.2913 ms` · `P95 = 0.5348 ms` · `P99 = 0.7310 ms` · `Max = 1.5372 ms`**
  - `N = 250`: **`P50 = 0.5523 ms` · `P95 = 0.8440 ms` · `P99 = 1.2610 ms` · `Max = 2.3300 ms`**
  - `N = 500`: **`P50 = 0.8148 ms` · `P95 = 1.3539 ms` · `P99 = 2.0308 ms` · `Max = 3.3514 ms`**
  - `N = 1,000`: **`P50 = 1.3863 ms` · `P95 = 3.2171 ms` · `P99 = 6.4928 ms` · `Max = 11.5184 ms`**
  - `N = 5,000` (exploratory stress test): **`P50 = 9.7640 ms` · `P95 = 39.0652 ms` · `P99 = 148.7886 ms` · `Max = 252.4691 ms`** (revealing heavy-DF posting tail latency at 5k scale).
