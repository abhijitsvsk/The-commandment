# The Commandment: Phase 2 Architectural Investigation (v1)

**Document ID:** `phase2_architecture_investigation_v1`  
**Date (UTC):** `2026-10-25T08:45:00+00:00`  
**Author:** Senior Principal Engineer and Methodological Auditor  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Phase 2 Investigation Directory:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Baseline:** Phase 1.6 Calibration under [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Predecessor Diagnosis Artifact:** [`phase1_6_gate_failure_diagnosis_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_failure_diagnosis_v2.md)  
**Draft Proposed Protocol:** [`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary

Phase 1.6 gate calibration exhaustively evaluated 314 candidate configurations across 8 gate families (Gates A through E and Historical Baseline) using BM25 unigram retrieval and Canonical Reciprocal Rank Fusion ($k=60$). Exactly zero candidates satisfied the dual feasibility constraints ($\text{FPR}_{\text{no\_skill}} \le 10.0\%$ and $\text{Macro Recall@8} \ge 90.0\%$).

This investigation formalizes the architectural findings from Phase 1.6, establishes an evidence-to-mechanism matrix linking empirical failures to structural causes, evaluates five candidate architectural enhancements, and formulates a prioritized, minimal experimental protocol for Phase 2.

### Core Architectural Conclusions:
1. **Baseline Preservation:** BM25 lexical retrieval and Canonical RRF remain the foundational, sub-millisecond retrieval baseline for The Commandment.
2. **Failure of Scalar Unigram Thresholding:** Linear thresholds on unigram BM25 score accumulation cannot simultaneously achieve low false activation on generic development prompts while preserving high recall on naturally phrased, keyword-sparse required queries.
3. **Recommended Minimal Experiment:** A deterministic, multi-stage hybrid pipeline combining:
   - **Candidate B (Refined Trigger Metadata & Technology Boundaries):** Separates provider-specific vocabularies (GCP vs AWS vs Azure) and prunes generic code-editing verbs from skill documentation.
   - **Candidate A (Exact Phrase and Alias Boosting):** Supplies targeted score bonuses for multi-word intent phrases (e.g., "CSS tooltip", "disassemble binary", "DOM inspection") without lowering the global unigram gate threshold.
   - **Candidate D (Category-Diverse RRF Pooling):** Restricts top-8 shortlist saturation by related sub-skills (e.g. Chrome DevTools sub-skills), guaranteeing multi-skill coverage.

---

## 2. Verified Phase 1.6 Outcome

The Phase 1.6 calibration experiment concluded with the verified status:
```
FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS
```

Key empirical facts established by the calibration record in [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json):
- **Configurations Evaluated:** 314 (1 Historical Baseline, 10 Gate A, 8 Gate B, 1 Gate C1, 1 Gate C2, 80 Gate C3, 50 Gate D1, 40 Gate D2, 123 Gate E).
- **Configurations Meeting Both Feasibility Constraints:** **0**.
- **Best Recall at $\text{FPR} \le 10.0\%$:** `GateA_tau_8.0` achieved **83.87%** Macro Recall@8 ($\text{FPR} = 8.33\%$, 5 false positives), failing the $90.0\%$ recall target by $6.13\%$ (2 covered prompts short).
- **Best FPR at $\text{Recall} \ge 90.0\%$:** `GateE_idx_068_tauNorm_4.804149` achieved **90.32%** Macro Recall@8, but incurred an unacceptable **23.33%** FPR (14 false positives), exceeding the $10.0\%$ limit by $13.33\%$ (8 false positives).
- **Pareto Frontier:** 13 strictly non-dominated configurations spanning from 72.58% recall (0.0% FPR) to 95.16% recall (60.0% FPR).
- **Production State:** Hook remains strictly disabled (`phase0-spike-hook.enabled = false`). Phase 1.7 confirmation suite was withheld and not executed.

---

## 3. Diagnosis-Report Consistency Findings

A rigorous consistency audit between [`phase1_6_gate_failure_diagnosis_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_failure_diagnosis_v1.md) and the raw evaluation rows in [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json) identified and resolved three narrative discrepancies in [`phase1_6_gate_failure_diagnosis_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_failure_diagnosis_v2.md):

1. **Resolution of Narrative Coverage Discrepancy for `GateA_tau_8.0`:**
   - In diagnosis v1 narrative, required-skill coverage for `GateA_tau_8.0` was written as 26/31, despite listing 4 abstentions (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`).
   - Audit of the authoritative JSON (`results_v1.json`) confirms:
     - `covered_prompts: 27` (Coverage Rate = $27/31 = 87.10\%$)
     - `abstained_prompts: 4` ($31 - 4 = 27$)
     - `macro_recall_at_8: 0.83871` ($26.0 / 31 = 83.87\%$)
   - *Cause:* The diagnosis v1 author accidentally substituted the **macro recall numerator ($26.0$)** in place of the **count of covered prompts ($27$)**. The Pareto table in report v1 and decision log v13 had recorded the correct figure ($27/31$). All 27 activated prompts had at least one required skill hit in the top 8. No fifth abstention was omitted.
2. **Reconciliation of Exact Stored BM25 Scores:**
   - In diagnosis v1 Section D, preliminary draft scores were quoted for the four abstentions. Version 2 updates these to the exact values in `results_v1.json`:
     - `CAL-41`: $S_{\text{meta}} = 5.3090 < 8.0$, $S_{\text{body}} = 15.6663$
     - `CAL-65`: $S_{\text{meta}} = 5.0760 < 8.0$, $S_{\text{body}} = 13.7450$
     - `CAL-70`: $S_{\text{meta}} = 2.5860 < 8.0$, $S_{\text{body}} = 8.8029$
     - `CAL-89`: $S_{\text{meta}} = 6.5347 < 8.0$, $S_{\text{body}} = 13.5309$
   - All four are strictly below 8.0, confirming the gate abstention mechanism.
3. **Reconciliation of `CAL-85` Target Skills:**
   - Ground truth labels in [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) define `required_skills`: `['debug-optimize-lcp', 'modern-web-guidance']`.
   - In unconstrained RRF: `debug-optimize-lcp` achieved Rank 0 (Top 1), while `modern-web-guidance` was crowded out by other DevTools sub-skills.

---

## 4. Evidence-to-Mechanism Matrix

The table below links every empirical failure pattern identified in the Phase 1.6 dataset to its observed evidence, demonstrated mechanism, confidence classification, and proposed architectural intervention.

| Failure Pattern | Observed Evidence (Prompt IDs & Scores) | Demonstrated Root Mechanism | Confidence Level | Proposed Intervention |
|:---|:---|:---|:---:|:---|
| **A. Natural-Language Recall Loss** | `CAL-41` ($S_{\text{meta}}=5.31$), `CAL-65` ($S_{\text{meta}}=5.08$), `CAL-70` ($S_{\text{meta}}=2.59$), `CAL-89` ($S_{\text{meta}}=6.53$) abstain on $\tau_{\text{meta}} \ge 8.0$. | Prompts use natural developer descriptions ("CSS tooltip", "modal focus in DOM", "disassemble binary entry point") that lack the literal title unigrams of the target skills (`modern-web-guidance`, `chrome-devtools`, `reverse-engineer-anything`). | **Confirmed by saved evidence** | **Candidate A (Phrase/Alias Matching)** & **Candidate B (Trigger Metadata)** |
| **B. Generic-Task False Positives** | `CAL-17` ($S_{\text{meta}}=10.72$), `CAL-38` ($S_{\text{meta}}=10.39$), `CAL-24` ($S_{\text{meta}}=8.30$), `CAL-03` ($S_{\text{meta}}=8.36$), `CAL-45` ($S_{\text{meta}}=8.10$) fire on negative controls. | Common programming verbs (`script`, `inspect`, `code`, `files`) and technical nouns (`automation`, `service worker`, `snapshots`) collide with broad skill descriptions (`run-workflow`, `chrome-extensions`, `automation`). | **Confirmed by saved evidence** | **Candidate B (Scoping Metadata)** & **Candidate C (Intent Discrimination)** |
| **C. Cross-Cloud False Positives** | `CAL-92` (AWS CDK), `CAL-95` (Snowflake/S3), `CAL-98` (Azure Bicep), `CAL-102` (Azure AKS), `CAL-107` (Terraform) inject `gcloud` and `retrieving-developer-knowledge` (up to 35% injection rate). | Dense representation of shared cloud vocabulary (`deploy`, `CLI`, `cluster`, `cloud`, `infrastructure`, `API`) in GCP skill metadata triggers activation on non-GCP provider queries. | **Confirmed by saved evidence** | **Candidate C (Provider Discrimination)** & **Candidate B (Provider Boundaries)** |
| **D. Multi-Skill Top-8 Crowding** | `CAL-83` (omits `gsd-code-review-fix`), `CAL-85` (omits `modern-web-guidance`), `CAL-89` (omits `reverse-engineer-anything`) under unconstrained RRF $k=60$. | Multiple skills belonging to the same functional family (e.g. 5 DevTools sub-skills in `CAL-85`, multiple GSD skills in `CAL-83`) monopolize top ranks, pushing the second distinct required capability past Rank 8. | **Confirmed by saved evidence** | **Candidate D (Category-Diverse RRF Pooling)** |
| **E. Score Margin Gating Failure** | Gates D1 ($\Delta = S_1 - S_2$) and D2 ($R = S_1 / S_2$) completely absent from the 13-member Pareto frontier. | When a negative control collides with a single skill (e.g. `automation` in `CAL-03`), the top score dominates the runner-up score, defeating margin gates. | **Confirmed by saved evidence** | Abandon standalone score-margin gating in Phase 2. |

---

## 5. Root Causes and Confidence Levels

1. **Protocol & Implementation Integrity (Confidence: Highest / 100%):**  
   The runner, test suite, and crosswalk executed strictly in compliance with Protocol v3. Metrics reconcile with zero errors across all 314 evaluations.
2. **Unigram BM25 Separation Boundary (Confidence: Strongly Supported):**  
   Unigram score distributions of negative controls ($S > 10.0$) and keyword-sparse required queries ($S < 8.0$) overlap severely. Linear thresholding cannot separate these distributions without collateral damage.
3. **Canonical RRF Multi-Skill Saturation (Confidence: Strongly Supported):**  
   RRF treats each candidate document independently without semantic diversity. Closely related sub-skills with shared vocabulary crowd the top 8 positions, creating an unconstrained recall ceiling of 95.16%.
4. **Vocabulary Collisions in Cloud Technology (Confidence: Strongly Supported):**  
   Generic cloud operations vocabulary lack negative conditioning in unigram BM25, causing GCP skills to fire on AWS/Azure tasks.

---

## 6. Candidate Architectural Directions

Five architectural enhancements were formulated to address the diagnosed failure mechanisms while strictly maintaining local-first execution, determinism, and the 50 ms latency budget.

### Candidate A: Explicit Phrase and Alias Matching
- **Concept:** Introduce an exact-phrase and n-gram alias index alongside unigram BM25. Prompts matching explicit multi-word intent phrases (e.g., "CSS tooltip", "disassemble binary", "DOM tree inspection") receive targeted score boosts or direct gate activation bypass.
- **Role with Baseline:** Augments BM25/RRF; does not replace lexical scoring.
- **Failure Addressed:** A (Natural-Language Recall Loss).
- **Risks:** Overly broad aliases could increase FPR. Requires strict alias curation guidelines.

### Candidate B: Refined Skill Trigger Metadata & Boundaries
- **Concept:** Re-index skill metadata to explicitly distinguish core triggers from broad descriptive body text. Demote generic development verbs (`script`, `code`, `inspect`) from metadata weight and delineate technology boundaries.
- **Role with Baseline:** Improves the input corpus for the BM25 index. Preserves installed `SKILL.md` files by using a versioned, pre-compiled index mapping.
- **Failures Addressed:** A (Recall Loss), B (Generic-Task FPs), C (Cross-Cloud FPs).
- **Risks:** Requires rigorous provenance tracking against the installed skill catalog.

### Candidate C: Deterministic Intent and Provider Discrimination
- **Concept:** A lightweight, rule-based lexical pre-filter that inspects provider entities (e.g. `aws`, `azure`, `gcp`, `terraform`) and task operational verbs (`write`, `explain`, `debug` vs `run`, `deploy`). Contradictory provider signals suppress irrelevant skill shortlists (e.g. suppressing `gcloud` when `aws` or `azure` is explicitly requested).
- **Role with Baseline:** Operates as a fast, pre-gate or post-ranking filter.
- **Failures Addressed:** B (Generic FPs), C (Cross-Cloud FPs).
- **Risks:** Rule fragility if developers use ambiguous or cross-platform phrasing. Must be deterministic and transparent.

### Candidate D: Category-Diverse RRF Pooling
- **Concept:** A post-RRF shortlist diversification algorithm. Instead of taking the raw top 8 candidates, the shortlist enforces category diversity (e.g. at most 2 skills from the same skill family, such as DevTools or GSD) unless explicitly supported by multi-skill query terms.
- **Role with Baseline:** Operates as a deterministic re-ranking pass on the RRF output.
- **Failure Addressed:** D (Multi-Skill Top-8 Crowding).
- **Risks:** Requires an explicit, versioned skill taxonomy. Could demote valid secondary sub-skills if taxonomy is too coarse.

### Candidate E: Lightweight Local Intent Model
- **Concept:** A small local embedding model (e.g. MobileBERT, MiniLM) or fast linear classifier running on CPU to classify query intent.
- **Role with Baseline:** Replaces or supplements BM25 gating.
- **Failures Addressed:** A, B, C.
- **Risks:** Heavy runtime dependencies (ONNX runtime, PyTorch), CPU memory footprint, cold-start latency risk exceeding the 50 ms budget, and loss of deterministic explainability.

---

## 7. Candidate Comparison and Prioritization Matrix

| Evaluation Dimension | Candidate A: Phrase & Alias Matching | Candidate B: Refined Trigger Metadata | Candidate C: Provider Discrimination | Candidate D: Category-Diverse RRF | Candidate E: Local Intent Model |
|:---|:---:|:---:|:---:|:---:|:---:|
| **Primary Target Failure** | Natural-Language Recall (A) | Recall (A) & Generic FPs (B) | Cross-Cloud FPs (C) & FPs (B) | Multi-Skill Crowding (D) | All Failures (A, B, C) |
| **Expected Benefit** | Elevates CAL-41, 65, 70 above gate | Eliminates unigram score inflation | Suppresses GCP skills on AWS/Azure | Lifts CAL-83, 85, 89 into top 8 | Semantic intent classification |
| **Falsifiable Hypothesis** | **Hypothesis A:** Phrase match on $\ge 3$ words boosts recall $+6.4\%$ with $0\%$ FPR increase | **Hypothesis B:** Scoped metadata lowers negative control max BM25 by $\ge 3.0$ pts | **Hypothesis C:** Negative provider rules drop CapGap injection to $\le 5.0\%$ | **Hypothesis D:** Diversity pooling achieves $100\%$ Recall@8 on multi-skill | **Hypothesis E:** Embedding classifier achieves $FPR \le 5\%$, Recall $\ge 95\%$ |
| **False-Positive Risk** | Moderate (if aliases are too broad) | Low (purely restrictive) | Low (deterministic rules) | Negligible (only affects ranks) | High (embedding false matches) |
| **Recall Risk** | Low (additive bonus) | Moderate (if trigger pruned) | Moderate (if query mentions 2 clouds)| Low (preserves top 1 per group) | Moderate (out-of-domain prompts) |
| **Implementation Complexity** | Low (regex / exact substring) | Low (index generation script) | Low (deterministic rule set) | Low (grouping & interleaving) | High (ONNX/runtime inference) |
| **Runtime Dependencies** | Zero (pure Python standard lib) | Zero (pure Python standard lib) | Zero (pure Python standard lib) | Zero (pure Python standard lib) | High (ONNX Runtime, Tokenizers) |
| **Effect on 50ms Budget** | Negligible ($< 0.5$ ms) | Zero (compile-time only) | Negligible ($< 0.2$ ms) | Negligible ($< 0.1$ ms) | Severe ($15 - 45$ ms CPU latency)|
| **Maintainability (Solo Dev)** | High (declarative JSON) | High (declarative JSON) | High (declarative JSON) | High (declarative taxonomy) | Low (model weights, retraining) |
| **Rejection Condition** | Any phrase increases FPR by $> 2\%$ | Any pruned term causes recall loss | False suppression of valid cloud query | Re-ranking drops recall on single-skill | Latency $> 30$ ms or FPR $> 10\%$ |
| **Investigation Priority** | **Priority 2 (Core Additive)** | **Priority 1 (Foundational)** | **Priority 3 (Filter Extension)** | **Priority 4 (Ranking Extension)** | **Deferred (Contingency Only)** |

---

## 8. Recommended Minimal Experiment

To minimize complexity and preserve the 50 ms offline latency budget, Candidate E (neural model) is **explicitly deferred**. 

The recommended minimal experiment for Phase 2 is a **deterministic lexical-intent pipeline** combining Candidates B, A, C, and D evaluated on an expanded, strictly segregated dataset:

```mermaid
flowchart TD
    UserQuery["User Developer Query"] --> ProvFilter["Stage 1: Candidate C (Provider & Negative Entity Filter)"]
    ProvFilter --> LexGate["Stage 2: Candidate B (Refined Trigger Metadata) + Candidate A (Exact Phrase Boost)"]
    LexGate -->|Gate Inactive: S < tau AND No Phrase Hit| Abstain["Abstain (Empty Shortlist)"]
    LexGate -->|Gate Active: S >= tau OR Phrase Hit| RRF["Stage 3: Canonical RRF (k=60) Multi-Index Retrieval"]
    RRF --> DivPool["Stage 4: Candidate D (Category-Diverse RRF Pooling)"]
    DivPool --> FinalShortlist["Final Top-8 Shortlist (Macro Recall >= 90%, FPR <= 10%)"]
```

### Experimental Pipeline Progression:
1. **Experiment 2.1 (Index & Metadata Cleanliness - Candidate B):** Re-index skill metadata with strict trigger scoping. Measure reduction in negative-control maximum BM25 scores.
2. **Experiment 2.2 (Phrase & Alias Boost - Candidates B + A):** Add exact phrase matching to evaluate whether `CAL-41`, `CAL-65`, `CAL-70`, and `CAL-89` achieve activation at $\text{FPR} \le 10.0\%$.
3. **Experiment 2.3 (Provider Discrimination - Candidates B + A + C):** Add provider conflict resolution to eliminate capability-gap cross-cloud injections.
4. **Experiment 2.4 (Diverse RRF Fusion - Candidates B + A + C + D):** Add post-RRF diversity pooling to evaluate recovery of `CAL-83`, `CAL-85`, and `CAL-89` in the top 8 slots.

---

## 9. Draft Experiment Protocol Reference

The complete experimental design, hypothesis enumeration, metric definitions, dataset split strategy, and stop conditions are specified in the companion protocol document:
[`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md).

---

## 10. Runtime and Resource Analysis

Antigravity operates as an ultra-low-latency local hook. Hook invocation budgets require end-to-end routing decisions in **$\le 50$ milliseconds** on standard developer laptop CPUs without GPU acceleration.

### Latency Budget Allocation (Proposed Phase 2 Pipeline):
- **Tokenization & Normalization:** $\approx 0.3 - 0.6$ ms.
- **Provider & Negative Intent Check (Candidate C):** $\approx 0.1 - 0.2$ ms (deterministic substring/regex lookup).
- **Exact Phrase & Alias Match (Candidate A):** $\approx 0.2 - 0.5$ ms (trie or set lookup).
- **Unigram BM25 Metadata & Body Retrieval (Candidate B):** $\approx 2.5 - 4.5$ ms (in-memory inverted index).
- **Canonical RRF Fusion:** $\approx 0.4 - 0.8$ ms.
- **Category Diversity Pooling (Candidate D):** $\approx 0.1 - 0.3$ ms.
- **Total Estimated Latency:** **$\approx 3.6 - 6.9$ milliseconds** (well under the 50 ms budget, leaving $> 40$ ms safety margin).

In contrast, Candidate E (local ONNX embedding inference) requires $25 - 65$ ms on CPU for sequence length 64, consuming 80–120 MB of RAM and risking timeout violations under load.

---

## 11. Data Separation and Confirmation Strategy

To avoid iterative overfitting and confirmation bias, Phase 2 strictly mandates **three-way dataset separation**:

1. **Phase 1.6 Calibration Dataset ($N=121$):** Formally designated as an **Exploratory Development Set**. Because hypotheses and error analyses were derived directly from this distribution, reaching feasibility on this dataset is necessary but **not sufficient** for validation.
2. **Phase 2 Development Tuning Set ($N=80$ new prompts):** A newly curated set of developer queries containing balanced negative controls, complex phrasing, and cross-provider requests, used exclusively for hyperparameter tuning.
3. **Phase 1.7 Untouched Confirmation Suite ($N=100+$ prompts):** An immutable, strictly blinded benchmark suite held in cold storage. Under no circumstances may Phase 2 tuning inspect or evaluate against Phase 1.7 data until an architectural candidate passes all pre-registered milestones on development splits.

---

## 12. Risks, Limitations, and Unresolved Questions

1. **Risk of Alias Explosion:** Manually maintained phrase lists can become brittle or inconsistent as new skills are introduced. *Mitigation:* Strict schema and automated linting for alias registries.
2. **Provider Scope Ambiguities:** Multi-cloud infrastructure tasks (e.g. Terraform managing both AWS and GCP) could trigger conflicting provider suppression rules. *Mitigation:* Multi-provider queries must fall back to unconstrained lexical retrieval.
3. **Taxonomy Governance:** Candidate D requires an explicit taxonomy of skill families. If skill classifications are misconfigured, diversity pooling could suppress valid distinct skills.
4. **Overfitting to Calibration Prompts:** Enhancements designed specifically for `CAL-41` or `CAL-85` may fail to generalize to broader natural distributions.

---

## 13. Decision Required from the Human Reviewer

The Senior Principal Engineer and Methodological Auditor requests explicit human authorization on the following decision:

> **Formally approve the Phase 2 Architectural Investigation Report and authorize Phase 2 Protocol v1 ([`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md)) for experimental implementation, while maintaining `phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json).**
