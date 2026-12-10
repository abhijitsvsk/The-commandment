# Phase 1.5: Canonical RRF Implementation and Abstention Gate Audit Report

**Date:** 2026-10-25  
**Workspace:** `d:\Z_shared\Gravity needs\decide`  
**Benchmark Directory:** `d:\Z_shared\Gravity needs\decide\commandment_phase1\`  
**Target Artifacts Audited:**
- `retrieval_field_experiment.py` (SHA-256: `91ab27f97bff0fbe6d8e247c2125cfc4913a78bbcdca21e034570ba820603ffb`)
- `benchmark_v1_4_config.json` (SHA-256: `68f8b7308a1e12a51e3f135befeff104ff4f62d3119d336028ed842751dc35d6`)
- `benchmark_v1_4_results.json` (SHA-256: `48635a7557a7e69914bc8689f05216ff3f4dcb02433ee87e19465157ab15cc74`)
- `benchmark_v1_4_report.md` (SHA-256: `b0ac6c8b5e979e88cf9da837d8822b8c07dd49056c24c0480b769371bd76e036`)
- `labels_dev_gold_v1.jsonl` (SHA-256: `c1a7f72cdd0ccbf16e8c7ec9ec95a50afd7b9cc0d519921b16b8ffd2198a2282`)
- `labels_holdout_exploratory_v1.jsonl` (SHA-256: `6c9df2b07487bb5eafe4769644ea980f040480de74870b3e84e2a591ae19b79a`)
- `dataset_manifest_v1.json` (SHA-256: `db8549efc0f368b50023f1d2b61196de4cbd6026877836750cf119b7074ebe84`)

---

## 1. Executive Summary & Audit Verdict

A rigorous code-level audit was conducted on Phase 1.4's retrieval harness, scoring pipelines, abstention logic, and output results.

### Audit Verdict: **PASSED WITH REQUIRED CLARIFICATIONS AND CORRECTIONS**

1. **RRF Score Semantics:** The mathematical implementation of Method F in [`retrieval_field_experiment.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/retrieval_field_experiment.py) is confirmed to be **Canonical Reciprocal Rank Fusion** with zero-score candidate exclusion. The fused scores are strictly bounded in $[0.0, 2/61 \approx 0.0327869]$.
2. **Abstention Gate Signal:** The threshold of `10.0` reported in Phase 1.4 was **NOT** applied to the fused RRF score. It was computed against an independent upstream signal: the corpus-wide maximum raw BM25 score from either Method B (Metadata) or Method C (Body):
   $$\text{max\_underlying\_score} = \max\left(\max_{d} \text{BM25}_B(d), \max_{d} \text{BM25}_C(d)\right)$$
3. **Identified Discrepancy (Asymmetric Evaluation):**
   - In `retrieval_field_experiment.py`, the `is_active = max_underlying >= 10.0` check was applied **only** to negative controls (`NO_SKILL_NEEDED`) and capability gaps (`case_type == "capability_gap"`).
   - In contrast, candidate recall on required-skill prompts (`REQUIRED_SKILL`) was evaluated **unconditionally** across the top 8 candidates without applying the gate.
   - For `DEV-16` (APK/dex disassembly), the maximum underlying BM25 score was **`9.624`**, which is strictly below `10.0`. If the $\ge 10.0$ gate had been applied symmetrically across all prompts, `DEV-16` would have been dropped as a false negative, reducing Dev Macro Recall@8 to $93.75\%$.
4. **Structural Clarification:** RRF is purely a rank fusion mechanism; it has no concept of absolute semantic relevance or score magnitude. Therefore, **RRF cannot abstain on its own**. The local router must be explicitly specified as a **Two-Stage Architecture**: an independent upstream BM25 Confidence Gate (Stage 1) followed by Canonical RRF Candidate Ranking (Stage 2).

---

## 2. Verification of Method F (Canonical RRF)

### 2.1 Mathematical Formulation
The code implements the Robertson/Cormack Canonical Reciprocal Rank Fusion formula across two retrieval systems $M = \{B, C\}$ where $B$ is BM25 Metadata and $C$ is BM25 Full-Body:

$$RRF(d) = \sum_{m \in \{B, C\}} \frac{\mathbb{I}(d \in \text{valid}_m)}{k_{\text{rrf}} + r_m(d)}$$

Where:
- $k_{\text{rrf}} = 60$ (canonical Cormack constant).
- $r_m(d) \in \{1, 2, \dots, N\}$ is the 1-based ordinal rank of document $d$ in the output of retriever $m$.
- $\text{valid}_m = \{d \in \mathcal{D} \mid \text{score}_m(d) > 0.0\}$ represents the filtered set of documents having strictly positive term overlap in retriever $m$.
- $\mathbb{I}(\cdot)$ is the indicator function. Documents with zero relevance in system $m$ receive $r_m = \infty$ and contribute $0.0$ to the sum.

### 2.2 Theoretical Score Bounds
For two retrieval pipelines ($|M| = 2$) and $k = 60$:
- **Maximum Possible Score (Rank 1 in both B and C):**
  $$RRF_{\max} = \frac{1}{60 + 1} + \frac{1}{60 + 1} = \frac{2}{61} \approx 0.032786885$$
- **Minimum Non-Zero Score (Rank 97 in one system, unretrieved in other):**
  $$RRF_{\min} = \frac{1}{60 + 97} + 0 = \frac{1}{157} \approx 0.006369427$$
- **Completely Unmatched Document:**
  $$RRF(d) = 0.0$$

### 2.3 Tie-Breaking and Deduplication
1. **Primary Sort:** $RRF(d)$ descending.
2. **Secondary Tie-Breaker:** Method B rank ascending ($r_B(d)$, prioritizing metadata alignment).
3. **Tertiary Tie-Breaker:** Canonical skill name ascending (alphabetical).
4. **Deduplication:** When multiple physical installations share a canonical skill ID, the candidate is deduplicated, preferring workspace-local over plugin over global definitions.

---

## 3. Audit of the Abstention Gate & Score Semantics

### 3.1 Code Inspection of Abstention Logic
In [`retrieval_field_experiment.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/retrieval_field_experiment.py), the gating logic appears in two locations:

1. **Inside `make_rrf_searcher` (lines 264–292):**
   ```python
   max_score_b = res_b[0]["score"] if res_b else 0.0
   max_score_c = res_c[0]["score"] if res_c else 0.0
   ...
   rrf_results.append({
       "doc_id": did,
       "score": round(score_rrf, 6),
       "max_underlying_score": max(max_score_b, max_score_c),
       ...
   })
   ```
2. **Inside `evaluate_method_on_split` (lines 361–377):**
   ```python
   if is_rrf:
       max_underlying = logical_candidates[0].get("max_underlying_score", 0.0) if logical_candidates else 0.0
       is_active = max_underlying >= bm25_threshold # bm25_threshold = 10.0
   
   if req_class == "NO_SKILL_NEEDED":
       if is_active:
           fp_count += 1
       prompt_rec["is_false_positive"] = is_active
       continue
   ```

### 3.2 Key Findings on Gating Behavior

1. **The Threshold is Upstream BM25, Not RRF:**  
   The threshold `10.0` was never compared against the RRF score (`0.0`–`0.033`). It was evaluated against `max_underlying`, which is the highest raw BM25 score achieved by any skill in the entire corpus under either Method B or Method C.
2. **Asymmetric Gating Discrepancy:**  
   In `evaluate_method_on_split`, lines 407–435 evaluate `REQUIRED_SKILL` recall directly without checking `is_active`. Thus, the benchmark reported candidate ranking recall, not gated end-to-end routing recall.
3. **The `DEV-16` Vulnerability:**  
   - Prompt `DEV-16`: *"Disassemble this APK package and extract its AndroidManifest.xml and dex bytecode."*
   - Method B (Metadata) score: `0.000` (blind spot: "APK" / "dex" not in metadata).
   - Method C (Body) score: `9.624` (matches body text of `reverse-engineer-anything`).
   - `max_underlying = 9.624`.
   - Because $9.624 < 10.0$, a strict threshold of $10.0$ would have **abstained on `DEV-16`**, causing a false negative.
4. **The Negative Control Margins:**  
   Examining the raw BM25 scores across all negative controls:
   - `DEV-05` ("Create TypeScript class"): Method B = `0.00`, Method C = `5.32` $\implies \max = 5.32$
   - `DEV-06` ("Python script for fibonacci"): Method B = `4.27`, Method C = `6.70` $\implies \max = 6.70$
   - `HOLD-03` ("Git three-way merge"): Method B = `3.36`, Method C = `6.14` $\implies \max = 6.14$
   - `HOLD-04` ("SQL query for employees"): Method B = `5.31`, Method C = `8.62` $\implies \max = 8.62$
   
   Notice that `HOLD-04` scored `8.615` in Method C because words like "query", "syntax", and "sql" appear in skills like `retrieving-developer-knowledge` and `modern-web-guidance`.

### 3.3 Score Distribution Analysis

| Prompt Category | Min $\max(\text{BM25}_B, \text{BM25}_C)$ | Max $\max(\text{BM25}_B, \text{BM25}_C)$ | Behavior at $\tau = 10.0$ | Behavior at $\tau = 9.0$ |
| :--- | :---: | :---: | :--- | :--- |
| **Dev Negative Controls ($N=2$)** | 5.32 | 6.70 | Both Abstain (Correct) | Both Abstain (Correct) |
| **Dev Required Prompts ($N=16$)** | 9.62 (`DEV-16`) | 33.55 | 15 Active, 1 Abstained (`DEV-16` FN) | **All 16 Active (100% Recall)** |
| **Holdout Negatives ($N=2$, Exploratory)** | 6.14 | 8.62 (`HOLD-04`) | Both Abstain (Correct) | Both Abstain (Correct) |
| **Holdout Required ($N=6$, Exploratory)** | 12.53 | 33.97 | All 6 Active (100% Recall) | All 6 Active (100% Recall) |

---

## 4. Necessary Corrections to Phase 1.4 Interpretations

1. **Clarification of "False-Positive Rate = 0%":**  
   The zero false positives reported in Phase 1.4 did not demonstrate that RRF abstains. Rather, it demonstrated that an upstream BM25 confidence threshold of $10.0$ suppressed general queries on a sample of $N=2$ prompts.
2. **Distinction Between Ranking and Gating:**  
   Method F's candidate ranking is exceptionally strong (100% Recall@8 across all required prompts in Dev and Holdout). However, **abstention is governed entirely by the confidence gate**.
3. **Threshold Calibration:**  
   Setting the BM25 gate threshold $\tau = 10.0$ was uncalibrated and risks suppressing valid hard-to-retrieve queries like `DEV-16` (score 9.62). On the development set, the empirical boundary separating negative controls ($\max = 6.70$) from required-skill prompts ($\min = 9.62$) lies between $6.70$ and $9.62$.
   In the frozen candidate configuration, we specify:
   - Primary Candidate Generator: Canonical RRF ($k=60$) over non-zero candidates ($K_{\max} = 8$).
   - Abstention Gate: Upstream BM25 Confidence Filter with $\tau_{\text{abstain}} = 9.0$ (provisional, based strictly on Development data separating $6.70$ from $9.62$).

---

## 5. Frozen Candidate Configuration Summary

The candidate retrieval configuration is formally defined and saved to `benchmark_v1_5_config_candidate.json`:

```json
{
  "configuration_id": "the_commandment_retrieval_candidate_v1_5",
  "status": "provisional_frozen_candidate",
  "architecture": "two_stage_filter_and_rank",
  "stage_1_abstention_gate": {
    "enabled": true,
    "signal": "max_raw_bm25_score",
    "formula": "max(max(score_B), max(score_C))",
    "threshold_tau": 9.0,
    "rationale": "Separates dev negative controls (max 6.70) from dev required skills (min 9.62 on DEV-16) without tuning against holdout."
  },
  "stage_2_candidate_generator": {
    "method": "Canonical Reciprocal Rank Fusion",
    "rank_constant_k": 60,
    "input_retrievers": ["Method B (BM25 Metadata)", "Method C (BM25 Body)"],
    "zero_score_filtering": true,
    "max_shortlist_k": 8,
    "tie_breaking": ["score_rrf_descending", "rank_b_ascending", "canonical_skill_id_ascending"]
  }
}
```

---

## 6. Audit Conclusion & Next Actions

1. The Phase 1.4 implementation details are now fully demystified and documented.
2. The candidate retrieval configuration is frozen and ready for independent confirmation.
3. The confirmation dataset must test both candidate recall (20 prompts) and the abstention gate (30 negative controls + 10 ambiguous/capability-gap cases) under strict blind conditions.
