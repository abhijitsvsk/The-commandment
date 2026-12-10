# The Commandment: Phase 1.6 Gate Calibration Protocol & Pre-Registration (v3)

**Document ID:** `the_commandment_phase1_6_protocol_v3`  
**Date Created:** 2026-10-25T10:40:00+05:30  
**Version:** `3.0.0`  
**Supercedes:** `the_commandment_phase1_6_protocol_v2`  
**Status:** `PRE_REGISTERED_PENDING_FULL_LABEL_APPROVAL`  
**Workspace:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  

---

## 1. Context, Amendment Note & Methodological Role

### 1.1. Amendment Note (v3.0.0 Pre-Scoring Amendment)
This Protocol Version 3 (`v3.0.0`) formalizes a pre-scoring dataset and partition amendment resulting from the human adjudication of `CAL-41` and the creation of its replacement negative control `CAL-121`:
1. **Reclassification of `CAL-41` (Option B):** Prompt `CAL-41` (`"Write a pure CSS tooltip implementation using data attributes and pseudo-elements without JavaScript."`) requested CSS code generation. In accordance with the installed `modern-web-guidance` skill's explicit mandatory trigger for HTML/CSS tasks and implementation workflows, `CAL-41` was reclassified from `NO_SKILL_NEEDED` to `REQUIRED_SKILL` with `required_skills = ["modern-web-guidance"]`.
2. **Introduction of Replacement Negative Control `CAL-121`:** To preserve the pre-registered 60-prompt negative-control partition size and its denominator for false-positive rate evaluation, candidate prompt `CAL-121` (`"Explain why the product of two negative integers is positive, using the distributive property and one numerical example."`) was validated against installed skill inventory (zero math/proof workflows) and checked against all 120 existing prompts (max token Jaccard similarity 0.1481 vs. threshold 0.70). `CAL-121` replaces `CAL-41` in the negative control group.
3. **Partition Size Adjustments:** The total calibration suite becomes $N = 121$ prompts. The negative-control partition remains exactly $N_{\text{no-skill}} = 60$ prompts. The required-skill partition expands from 30 to $N_{\text{required}} = 31$ prompts (`CAL-41` plus `CAL-61`..`CAL-90`).
4. **Pre-Scoring Integrity:** These amendments are executed and frozen **prior to running any calibration scoring, BM25 retrieval, RRF ranking, or threshold tuning**.

### 1.2. Methodological Role of Phase 1.6
Phase 1.6 is strictly an **exploratory calibration study**. Its purpose is to evaluate candidate abstention architectures and identify whether any local gate family can reconcile negative-control suppression with required-skill recall.

**Critical Guardrail:** Calibration on this curated suite does **not** establish production reliability, statistical guarantees in the wild, or authorization for production router deployment. Any winning gate configuration resulting from Phase 1.6 must be frozen and validated on a **new, independent Phase 1.7 confirmation suite** before production consideration. The completed Phase 1.5 confirmation suite remains an archived evaluation artifact and must not be used for re-tuning or re-confirmation.

---

## 2. Pre-Registered Gate Architectures & Evaluation Grids

### 2.1. Baseline & Universal Threshold Gate Mechanics

#### Historical Baseline: Stage 1 Raw BM25 Threshold Gate
- **Formula:** $S_{\max} = \max(\max_d BM25_{\text{metadata}}(q, d), \max_d BM25_{\text{body}}(q, d))$
- **Threshold:** $\tau = 9.0$
- **Role:** Serves as the frozen negative comparator demonstrating the Phase 1.5 failure mode on calibration data.

#### Gate A: Metadata-Only BM25 Threshold Gate
- **Formula:** $S_{\text{meta}} = \max_d BM25_{\text{metadata}}(q, d)$
- **Evaluation Grid:** $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0]$ (10 candidate values, step 1.0).

#### Gate B: Full-Body-Only BM25 Threshold Gate
- **Formula:** $S_{\text{body}} = \max_d BM25_{\text{body}}(q, d)$
- **Evaluation Grid:** $\tau_{\text{body}} \in [12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]$ (8 candidate values, step 2.0).

#### Universal Mechanics for Threshold Gates (Baseline, Gate A, Gate B):
1. **Activation Rule:** The router passes the query to Stage 2 ranking if and only if $\text{Score} \ge \tau$.
2. **Boundary Equality:** Exact equality ($\text{Score} == \tau$) passes the gate.
3. **Abstention Rule:** Any $\text{Score} < \tau$ causes immediate abstention.
4. **Shortlist Output on Abstention:** An abstaining gate produces an empty candidate shortlist (`[]`).
5. **Uniformity:** The gate rule applies identically across all queries regardless of case type.
6. **False-Negative Accounting:** Any gate-induced abstention on a `REQUIRED_SKILL` prompt counts strictly as an end-to-end recall failure ($0.0$).

---

### 2.2. Gate C: Disaggregated Cross-Retriever Agreement Hypotheses

Cross-retriever agreement tests independent corroboration between the metadata retriever (Method B) and full-body retriever (Method C). These are evaluated as three separate, explicit comparator variants:

#### Gate C1: Top-1 Strict Agreement
- **Activation Rule:** Activates if and only if both retrievers produce a strictly positive top score ($S_{\text{meta}, 1} > 0$ and $S_{\text{body}, 1} > 0$) **and** their top-ranked canonical skill IDs are identical:
  $$d^*_{\text{meta}} == d^*_{\text{body}}$$
- **Empty / Zero Behavior:** If either retriever returns no candidates or a top score $\le 0.0$, Gate C1 abstains.
- **Parameters:** Zero hyperparameter tuning required.

#### Gate C2: Top-3 Candidate Set Intersection
- **Activation Rule:** Activates if and only if both retrievers produce at least one strictly positive scoring candidate **and** the intersection of their positive top-three candidate sets contains at least one canonical skill ID:
  $$|\text{Top3}^+_{\text{meta}} \cap \text{Top3}^+_{\text{body}}| \ge 1$$
  *(where $\text{Top3}^+$ denotes the top candidates with score $> 0.0$, taking up to 3 candidates).*
- **Empty / Zero Behavior:** If either retriever has an empty positive set, Gate C2 abstains.
- **Parameters:** Zero hyperparameter tuning required.

#### Gate C3: Conjunctive Independent Score Thresholds
- **Activation Rule:** Activates if and only if the top metadata score meets a Gate A threshold **and** the top body score meets a Gate B threshold:
  $$(S_{\text{meta}} \ge \tau_A) \land (S_{\text{body}} \ge \tau_B)$$
- **Evaluation Grid:** Evaluates all $10 \times 8 = 80$ combinations of the predeclared Gate A ($\tau_A \in [6.0..15.0]$) and Gate B ($\tau_B \in [12.0..26.0]$) grids.
- **Selection Integrity:** No individual $(\tau_A, \tau_B)$ pair may be hand-selected post-hoc; the winning pair must emerge strictly from the registered selection procedure.

---

### 2.3. Gate D: Disaggregated Source-Specific Score Margin Hypotheses

Score margins measure candidate separation to distinguish clear skill intent from diffuse keyword collisions. Raw scores are never combined across retrievers to compute a margin.

#### Gate D1: Metadata Score Margin
- **Activation Rule:** Activates if and only if the top metadata score meets an absolute threshold $\tau_A$ **and** the margin between the first and second metadata candidates meets $\delta_{\min}$:
  $$(S_{\text{meta}, 1} \ge \tau_A) \land (S_{\text{meta}, 1} - S_{\text{meta}, 2} \ge \delta_{\min})$$
- **Score Calculation:** $S_{\text{meta}, 1}$ and $S_{\text{meta}, 2}$ are the top two scores evaluated over the complete canonical inventory. If fewer than two skills receive positive scores, un-scored skills are treated as score $0.0$, guaranteeing the margin is mathematically defined.
- **Evaluation Grids:** $\tau_A \in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0]$, $\delta_{\min} \in [1.0, 2.0, 3.0, 4.0, 5.0]$ ($10 \times 5 = 50$ configurations).

#### Gate D2: Body Score Margin
- **Activation Rule:** Activates if and only if the top body score meets an absolute threshold $\tau_B$ **and** the margin between the first and second body candidates meets $\delta_{\min}$:
  $$(S_{\text{body}, 1} \ge \tau_B) \land (S_{\text{body}, 1} - S_{\text{body}, 2} \ge \delta_{\min})$$
- **Score Calculation:** Evaluated over the full inventory with zero-padding for non-matching skills.
- **Evaluation Grids:** $\tau_B \in [12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]$, $\delta_{\min} \in [1.0, 2.0, 3.0, 4.0, 5.0]$ ($8 \times 5 = 40$ configurations).

---

### 2.4. Gate E: Safe Query Normalization

Query normalization evaluates the hypothesis that query length inflates raw BM25 score accumulation.

#### Tokenization Specification:
The query token count $N_q$ is determined using the exact canonical tokenization function from the retrieval benchmark runner:
```python
def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower())
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
```
$$N_q = |\text{tokenize}(q)|$$

#### Zero-Division Safe Normalization Formula:
To strictly prevent division by zero or negative denominators when $N_q = 0$, the normalization formula uses the natural base $e$:
$$S_{\text{norm}} = \frac{S_{\max}}{\ln(e + N_q)}$$
*(When $N_q = 0$, $\ln(e + 0) = \ln(e) = 1.0$, guaranteeing $S_{\text{norm}} = S_{\max}$ and denominator $\ge 1.0$ for all queries).*

- **Interpretation:** Evaluated strictly as an empirical heuristic, not a calibrated posterior probability.
- **Deterministic Threshold Grid Generation:** To eliminate post-hoc grid tailoring, candidate thresholds $\tau_E$ are deterministically defined as:
  $$\mathcal{T}_E = \{0.0\} \cup \{S_{\text{norm}}(q) \mid q \in \mathcal{D}_{\text{cal}}\} \cup \{S^*_{\max} + \epsilon\}$$
  where $S^*_{\max}$ is the maximum observed normalized score and $\epsilon$ is the next representable IEEE 754 floating-point step.
- **Activation Rule:** Activates if and only if $S_{\text{norm}} \ge \tau_E$.

---

## 3. Pre-Registered Dataset Composition & Partition Manifest

The effective calibration suite contains $N=121$ prompts across five mutually exclusive partitions:

| Partition | Explicit Prompt ID Membership | Size ($N$) | Requirement Class | Case Type | Primary Role in Gate Calibration |
|:---|:---|:---:|:---|:---|:---|
| **Negative Controls** | `CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121` | 60 | `NO_SKILL_NEEDED` | `no_skill` | Measure No-Skill False-Positive Rate ($FPR_{\text{no\_skill}}$) |
| **Required Skills** | `CAL-41`, `CAL-61`..`CAL-90` | 31 | `REQUIRED_SKILL` | `single_skill` (21), `multi_skill` (10) | Measure End-to-End Recall@8 & Gate False Negatives |
| **Capability Gaps** | `CAL-91`..`CAL-110` | 20 | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | Measure Unrequested Injection Suppression Rate |
| **Ambiguous Intent** | `CAL-111`..`CAL-117` | 7 | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | Measure Intent Clarification / Acceptable Retrieval |
| **Context-Dependent** | `CAL-118`..`CAL-120` | 3 | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | Diagnostic telemetry on workspace state dependence |

### Explicit Membership Definition:
1. **Negative Controls ($N=60$):**
   `CAL-01`, `CAL-02`, `CAL-03`, `CAL-04`, `CAL-05`, `CAL-06`, `CAL-07`, `CAL-08`, `CAL-09`, `CAL-10`, `CAL-11`, `CAL-12`, `CAL-13`, `CAL-14`, `CAL-15`, `CAL-16`, `CAL-17`, `CAL-18`, `CAL-19`, `CAL-20`, `CAL-21`, `CAL-22`, `CAL-23`, `CAL-24`, `CAL-25`, `CAL-26`, `CAL-27`, `CAL-28`, `CAL-29`, `CAL-30`, `CAL-31`, `CAL-32`, `CAL-33`, `CAL-34`, `CAL-35`, `CAL-36`, `CAL-37`, `CAL-38`, `CAL-39`, `CAL-40`, `CAL-42`, `CAL-43`, `CAL-44`, `CAL-45`, `CAL-46`, `CAL-47`, `CAL-48`, `CAL-49`, `CAL-50`, `CAL-51`, `CAL-52`, `CAL-53`, `CAL-54`, `CAL-55`, `CAL-56`, `CAL-57`, `CAL-58`, `CAL-59`, `CAL-60`, `CAL-121`.
2. **Required Skills ($N=31$):**
   `CAL-41`, `CAL-61`, `CAL-62`, `CAL-63`, `CAL-64`, `CAL-65`, `CAL-66`, `CAL-67`, `CAL-68`, `CAL-69`, `CAL-70`, `CAL-71`, `CAL-72`, `CAL-73`, `CAL-74`, `CAL-75`, `CAL-76`, `CAL-77`, `CAL-78`, `CAL-79`, `CAL-80`, `CAL-81`, `CAL-82`, `CAL-83`, `CAL-84`, `CAL-85`, `CAL-86`, `CAL-87`, `CAL-88`, `CAL-89`, `CAL-90`.
3. **Capability Gaps ($N=20$):**
   `CAL-91` through `CAL-110`.
4. **Ambiguous Intent ($N=7$):**
   `CAL-111` through `CAL-117`.
5. **Context-Dependent ($N=3$):**
   `CAL-118` through `CAL-120`.

**Calculation Requirement:** All benchmark and gate evaluation runners must calculate partition metrics strictly from this explicit membership mapping, never assuming contiguous ID blocks or inferring class from ID ranges.

### Pre-Registered Feasibility Constraints:
A candidate gate configuration is deemed **feasible** if and only if it simultaneously satisfies:
1. **No-Skill False-Positive Rate Constraint:**
   $$FPR_{\text{no\_skill}} \le 10.0\% \quad (\le 6 \text{ false positives out of } 60)$$
2. **End-to-End Macro Recall@8 Constraint:**
   $$\text{Macro Recall@8}_{\text{required}} \ge 90.0\% \quad (\text{on 31 required-skill prompts: } \text{CAL-41}, \text{CAL-61}..\text{CAL-90})$$

---

## 4. Deterministic Candidate Selection Protocol

Among all gate configurations that meet both feasibility constraints, the winning configuration is selected via a strict **lexicographical hierarchy**:

1. **Lowest No-Skill False-Positive Rate** on the 60 negative controls (`CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121`).
2. **Lowest Capability-Gap Unrequested Injection Rate** on `CAL-91`..`CAL-110`.
3. **Highest End-to-End Macro Recall@8** on the 31 required-skill prompts (`CAL-41`, `CAL-61`..`CAL-90`).
4. **Highest Coverage on Required-Skill Prompts** (fraction of 31 required prompts where gate activates).
5. **Lowest Gate Architectural Complexity**, using this pre-registered fixed ranking:
   - *Rank 1:* **Gate A** (single metadata threshold)
   - *Rank 2:* **Gate B** (single body threshold)
   - *Rank 3:* **Gate E** (single normalized threshold)
   - *Rank 4:* **Gate C1** (top-1 agreement, 0 parameters)
   - *Rank 5:* **Gate C2** (top-3 intersection, 0 parameters)
   - *Rank 6:* **Gate D1** (metadata threshold + metadata margin)
   - *Rank 7:* **Gate D2** (body threshold + body margin)
   - *Rank 8:* **Gate C3** (2D conjunctive thresholds $\tau_A \times \tau_B$)
6. **Lexicographical Identifier Tie-Break** (e.g., `GateA_tau_10.0` precedes `GateA_tau_11.0`).

### Failure Protocol (Empty Feasible Set):
If **zero** candidate configurations satisfy both feasibility constraints:
1. **No Winner Declared:** The benchmark runner will explicitly output: `FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS`.
2. **Target Relaxation Prohibited:** Targets will not be relaxed or adjusted post-hoc.
3. **Pareto Output:** The runner will compute and export the full non-dominated Pareto frontier across ($FPR$, Recall@8, Capability-Gap Injection Rate, Coverage) to guide architectural revision for a subsequent phase.

---

## 5. Reporting Requirements & Independent Confirmation Mandate

### 5.1. Mandatory Reporting Outputs
Any calibration runner execution must produce:
1. **Per-Prompt Predictions:** Exact JSONL artifact recording prompt ID, raw retriever scores, gate activation boolean, shortlist produced, and gold-label evaluation.
2. **Per-Case-Type Telemetry:** Disaggregated metrics reported separately for `no_skill`, `single_skill`, `multi_skill`, `capability_gap`, `ambiguous_intent`, and `context_dependent`.
3. **All Candidate Grid Evaluations:** Full performance table across all evaluated threshold and parameter combinations, not merely the top candidate.
4. **Integrity Hashes:** SHA-256 hashes of the runner script, configuration file, prompt file, and approved labels recorded directly in the summary output.

### 5.2. Independent Confirmation Mandate (Phase 1.7)
- Calibration outcomes on `CAL-01` through `CAL-121` are strictly parameter tuning results.
- **Direct production deployment from Phase 1.6 is strictly prohibited.**
- Before any router code or hook configuration is enabled, the winning gate candidate must be frozen into a candidate specification and independently validated against a fresh, un-tuned **Phase 1.7 Confirmation Dataset**.
