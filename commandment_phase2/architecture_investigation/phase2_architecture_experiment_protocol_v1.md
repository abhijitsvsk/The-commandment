# The Commandment: Phase 2 Architecture Experiment Protocol (v1)

**Document ID:** `phase2_architecture_experiment_protocol_v1`  
**Date (UTC):** `2026-10-25T08:55:00+00:00`  
**Author:** Senior Principal Engineer and Methodological Auditor  
**Status:** **PROPOSED PROTOCOL (AWAITING HUMAN REVIEW & AUTHORIZATION)**  
**Target Workspace:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Parent Investigation Report:** [`phase2_architecture_investigation_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_investigation_v1.md)  
**Baseline Protocol Reference:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Primary Research Question

> **Can a deterministic, multi-stage hybrid lexical architecture—combining refined skill trigger metadata (Candidate B), explicit phrase/alias matching (Candidate A), deterministic provider discrimination (Candidate C), and category-diverse RRF pooling (Candidate D)—satisfy the pre-registered dual feasibility constraints ($\text{FPR}_{\text{no\_skill}} \le 10.0\%$ and $\text{Macro Recall@8} \ge 90.0\%$) within a 50 ms latency budget, where unigram BM25 scalar gate thresholding previously failed?**

---

## 2. Selected Candidate Mechanisms and Primary Baseline

### Primary Baseline:
- **Baseline Configuration (`Baseline_Phase1_6_RRF60`):** Canonical dual-index BM25 ($k_1=1.2, b=0.75$) with RRF fusion ($k=60$) and unigram scalar gate thresholding (Gates A, C3, and E as evaluated in Phase 1.6).

### Evaluated Candidate Mechanisms:
1. **Candidate B (Refined Trigger Metadata):** A pre-compiled skill index separating core operational triggers from broad explanatory text, eliminating generic development verbs (`script`, `code`, `inspect`) from metadata weighting.
2. **Candidate A (Exact Phrase and Multi-Word Alias Boosting):** An exact-phrase matching table providing additive score bonuses or direct gate activation when a query contains multi-word intent phrases (e.g., "CSS tooltip", "disassemble binary", "DOM inspection").
3. **Candidate C (Deterministic Provider Discrimination):** A rule-based filter that detects explicit third-party cloud infrastructure entities (e.g. AWS, Azure, Terraform Cloud) and suppresses irrelevant provider shortlists (e.g. Google Cloud skills).
4. **Candidate D (Category-Diverse RRF Pooling):** A post-RRF diversification stage capping representation from any single functional skill family (e.g. at most 2 Chrome DevTools sub-skills in top 8) to prevent multi-skill crowding.

---

## 3. Falsifiable Hypotheses for Each Candidate

1. **Hypothesis B (Metadata Scoping):**  
   *Refining metadata triggers will reduce the peak unigram BM25 score on negative-control prompts (`CAL-17`, `CAL-24`, `CAL-38`) by at least $2.5$ points without lowering single-skill required recall below $100\%$.*
2. **Hypothesis A (Phrase Boosting):**  
   *Exact multi-word phrase matching will restore gate activation for `CAL-41`, `CAL-65`, and `CAL-70`, raising required-skill prompt coverage by $\ge 6.45\%$ (+2 prompts) while increasing negative-control false activations by $0.0\%$.*
3. **Hypothesis C (Provider Discrimination):**  
   *Deterministic provider entity checking will reduce capability-gap unrequested injection rate on cloud prompts (`CAL-92`, `CAL-95`, `CAL-98`, `CAL-102`, `CAL-107`) from $35.0\%$ to $\le 5.0\%$ (no more than 1 injection out of 20).*
4. **Hypothesis D (Diverse RRF Fusion):**  
   *Post-RRF category pooling will recover the second required skill in `CAL-83`, `CAL-85`, and `CAL-89`, lifting unconstrained multi-skill Macro Recall@8 from $85.0\%$ to $100.0\%$, and theoretical recall ceiling from $95.16\%$ to $100.0\%$.*
5. **Combined Feasibility Hypothesis (Hybrid Pipeline):**  
   *The integrated pipeline (Candidates B + A + C + D) will achieve $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ AND $\text{Macro Recall@8} \ge 90.0\%$ simultaneously on the development evaluation split with end-to-end CPU latency $< 15$ ms.*

---

## 4. Input Datasets and Artifact Versions

| Dataset / Artifact | Version | Identifier | Role in Phase 2 |
|:---|:---:|:---|:---|
| **Phase 1.6 Calibration Prompts** | v2 | [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) | Exploratory Diagnostic & Sanity Check ($N=121$) |
| **Phase 1.6 Ground Truth Labels** | Final v1 | [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) | Exploratory Ground Truth ($N=121$) |
| **Phase 2 Development Tuning Set** | v1 | `phase2_tuning_prompts_v1.jsonl` (to be created) | Parameter grid optimization & tuning ($N=80$) |
| **Phase 2 Development Labels** | v1 | `phase2_tuning_labels_v1.jsonl` (to be created) | Tuning Ground Truth ($N=80$) |
| **Phase 1.7 Confirmation Suite** | Final | Held in cold storage / uncommitted | **Untouched Independent Benchmark** ($N=100+$) |

---

## 5. Dataset Role Separation: Exploratory vs Confirmation

1. **Exploratory Use of Phase 1.6 Data:**  
   The Phase 1.6 dataset ($N=121$) was used to diagnose failure modes and generate hypotheses. Consequently, evaluating Phase 2 candidates on Phase 1.6 data measures *hypothesis fitting*, not true generalization. Success on Phase 1.6 is a necessary pre-condition to proceed, but **cannot be used as evidence of general feasibility**.
2. **Phase 2 Tuning Set ($N=80$):**  
   Used strictly for hyperparameter selection (e.g. phrase match boost weights, diversity family thresholds).
3. **Untouched Phase 1.7 Confirmation Suite ($N=100+$):**  
   Held strictly offline and blinded. No tuning, feature engineering, or inspection of Phase 1.7 prompts is permitted. The final frozen pipeline will be run exactly once against Phase 1.7.

---

## 6. Prompt Categories and Minimum Coverage Requirements

The Phase 2 evaluation datasets must maintain balanced coverage across the following registered partitions:

| Partition | Description | Minimum Count (Tuning Set) | Minimum Count (Confirmation Set) |
|:---|:---|:---:|:---:|
| **`NEGATIVE_CONTROL`** | General coding/system tasks needing no skill | $\ge 40$ | $\ge 50$ |
| **`REQUIRED_SINGLE`** | Unambiguous single skill required | $\ge 20$ | $\ge 30$ |
| **`REQUIRED_MULTI`** | Multiple complementary skills required | $\ge 10$ | $\ge 15$ |
| **`CAPABILITY_GAP`** | Third-party services/tools absent from registry | $\ge 15$ | $\ge 20$ |
| **`AMBIGUOUS_OR_UNCERTAIN`** | Ambiguous intent / context-dependent queries | $\ge 5$ | $\ge 10$ |

---

## 7. Frozen Label and Data-Integrity Rules

1. **Zero Runtime Data Mutation:** Label files must be cryptographically hashed and verified before benchmark execution.
2. **Immutable Denominators:** Partition denominators are strictly fixed at dataset freeze. No dynamic exclusion of difficult prompts is permitted.
3. **No Retrospective Relabeling:** If a candidate produces an unexpected output, the label cannot be altered after observing the prediction.

---

## 8. Metrics, Denominators, and Feasibility Targets

The Phase 2 evaluation enforces the identical feasibility constraints established in Phase 1.6:

### Primary Feasibility Targets:
1. **Negative-Control False-Positive Rate:**
   $$\text{FPR}_{\text{no\_skill}} = \frac{|\{p \in \mathcal{P}_{\text{no\_skill}} \mid \text{gate\_active}_p \lor |\text{shortlist}_p| > 0\}|}{|\mathcal{P}_{\text{no\_skill}}|} \le \mathbf{10.0\%}$$
2. **Required-Skill End-to-End Macro Recall@8:**
   $$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{required}}|} \sum_{p \in \mathcal{P}_{\text{required}}} \frac{|\mathcal{S}_p \cap \text{shortlist}_p[0..8]|}{|\mathcal{S}_p|} \ge \mathbf{90.0\%}$$

### Secondary Diagnostic Metrics:
3. **Prompt Coverage Rate:**
   $$\text{Coverage Rate} = \frac{|\{p \in \mathcal{P}_{\text{required}} \mid |\mathcal{S}_p \cap \text{shortlist}_p[0..8]| > 0\}|}{|\mathcal{P}_{\text{required}}|}$$
4. **Operational Capability-Gap Injection Rate:**
   $$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{shortlist}_p| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|}$$
5. **End-to-End Latency P95 / P99:** Must remain $\le 50.0$ ms on single-threaded CPU.

---

## 9. Configuration Grid and Parameter Enumeration

Phase 2 pre-registers an explicit grid of candidate pipeline configurations:

| Pipeline ID | Candidate Components | Parameter Sweep Grid | Config Count |
|:---|:---|:---|:---:|
| `Pipe_Baseline` | Canonical Dual BM25 + RRF | $\tau_{\text{meta}} \in [6.0..12.0]$ (step 1.0) | 7 |
| `Pipe_B_Scoped` | Candidate B (Scoped Metadata) | $\tau_{\text{meta}} \in [4.0..10.0]$ (step 1.0) | 7 |
| `Pipe_BA_Phrase` | Candidates B + A (Phrase Boost) | $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}]$ | 21 |
| `Pipe_BAC_Provider` | Candidates B + A + C (Provider Filter) | $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [10.0, \text{Bypass}] \times \text{FilterMode} \in [\text{Strict}, \text{Soft}]$ | 28 |
| `Pipe_BACD_Full` | Candidates B + A + C + D (Diverse RRF) | Full pipeline $\times \text{DiversityCap} \in [1, 2, 3]$ per skill family | 42 |
| **Total Pre-Registered Grid** | | | **105** |

---

## 10. Measurement of Failure Mechanisms

Each diagnosed failure mechanism from Phase 1.6 will be tracked via targeted instrumented counters:
- **Natural-Language Abstentions:** Monitored via activation status on the keyword-sparse test slice (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89` equivalents).
- **Generic False Positives:** Monitored via false activation count on the negative-control slice.
- **Cross-Cloud Collisions:** Monitored via injection count on the capability-gap cloud slice.
- **Multi-Skill Crowding:** Monitored via per-skill recall delta on the multi-skill required slice.

---

## 11. Evaluation Procedure and Independent Verification Plan

1. **Preflight Static Verification:** Verify SHA-256 digests and record counts of all inputs before running any code.
2. **Deterministic Offline Execution:** Execute the pre-registered 105 configurations sequentially in a sandboxed, network-isolated Python process.
3. **Dual Metric Calculation:** Compute metrics independently in the runner AND in an external verifier script without shared code.
4. **Pareto Frontier Export:** Compute and export the full non-dominated Pareto frontier across (FPR, Macro Recall, Coverage, CapGap Injection).

---

## 12. Runtime Measurement Conditions

- **Environment:** Windows 11 / AMD64 architecture, Python 3.14 standard environment.
- **Isolation:** Warm-up pass of 10 prompts prior to timing. Timing measured using `time.perf_counter_ns()`.
- **Constraint:** Zero network calls, zero GPU acceleration, zero background thread execution. P95 latency must not exceed 50.0 ms.

---

## 13. Reproducibility Requirements

- All index artifacts, phrase tables, provider mappings, and taxonomy definitions must be stored as versioned JSON files under `commandment_phase2/architecture_investigation/indexes/`.
- The evaluation runner must be fully deterministic with random seeds set to a constant (`42`) if any tie-breaking is required.

---

## 14. Stop Conditions and Failure-Reporting Rules

Execution of the Phase 2 experiment must immediately halt with a formal failure report if:
1. Any candidate pipeline exceeds the 50 ms latency budget on P95.
2. Candidate A phrase matching introduces $> 2$ new false positives on negative controls.
3. Candidate C provider filtering suppresses any valid required-skill prompt.
4. Independent metric reconstruction disagrees with runner output by $> 10^{-5}$.

---

## 15. Candidate Selection or Rejection Criteria

- **Selection for Confirmation:** A candidate pipeline will be selected for evaluation against the untouched Phase 1.7 confirmation suite **if and only if**:
  1. It achieves $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ on the development tuning dataset.
  2. It achieves $\text{Macro Recall@8} \ge 90.0\%$ on the development tuning dataset.
  3. It incurs P95 latency $\le 50.0$ ms.
- **Rejection:** If all 105 candidate configurations fail to meet both criteria, Phase 2 will record a formal `PHASE_2_FEASIBILITY_FAILURE`, and Candidate E (local neural classifier) will be evaluated under a separate, newly authorized protocol.

---

## 16. Requirement for Untouched Phase 1.7 Confirmation

Under no circumstances may any candidate pipeline be recommended for production deployment or hook activation based solely on development tuning results. 

A formal deployment recommendation strictly requires **pre-registered confirmation on the untouched Phase 1.7 confirmation dataset** following full human sign-off.
