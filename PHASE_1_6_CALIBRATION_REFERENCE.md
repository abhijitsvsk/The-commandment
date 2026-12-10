# Phase 1.6: Gate Calibration Reference Guide

**Workspace Root:** [`D:/Z_shared/Gravity needs/decide/`](file:///D:/Z_shared/Gravity%20needs/decide/)  
**Primary Directory:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  
**Document Status:** Subordinate Companion Reference  
**Formal Governing Authority:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Governing Manifest:** [`phase1_6_calibration_manifest_v7.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v7.json)  
**Last Updated:** 2026-10-25T10:50:00+05:30  

> [!IMPORTANT]
> **Subordination Statement:** This document is an informational companion summary. It does **not** replace or supersede the formal pre-registered protocol. If any conflict, ambiguity, or discrepancy arises between this document and [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md), the **formal active protocol and its cryptographically verified manifest take absolute precedence**.

---

## 1. Objectives & Methodological Role

Phase 1.6 is strictly an **exploratory calibration study**. Its objective is to calibrate candidate abstention gate architectures against an expanded 121-prompt calibration suite to determine whether any local gate family can resolve the dual failure modes identified in Phase 1.5:
1. High false-positive rate on negative-control prompts (70% in Phase 1.5).
2. High unrequested injection rate on capability gaps (80% in Phase 1.5).

**Critical Boundary:** Results on this calibration dataset represent parameter tuning. They do not constitute confirmation evidence or authorize production router activation. Any winning gate configuration must undergo single-execution validation on a fresh **Phase 1.7 Confirmation Dataset**.

---

## 2. Pre-Registered Gate Architectures & Parameter Grids

### Historical Baseline: Raw BM25 Threshold Gate
- **Formula:** $S_{\max} = \max(\max_d BM25_{\text{meta}}(q, d), \max_d BM25_{\text{body}}(q, d))$
- **Threshold:** $\tau = 9.0$
- **Role:** Demonstrates Phase 1.5 failure mode on calibration data.

### Gate A: Metadata-Only BM25 Threshold Gate
- **Formula:** $S_{\text{meta}} = \max_d BM25_{\text{meta}}(q, d)$
- **Evaluation Grid:** $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0]$ (10 configurations).
- **Hypothesis:** Skill metadata (frontmatter descriptions, triggers) contains higher signal-to-noise than implementation bodies.

### Gate B: Full-Body-Only BM25 Threshold Gate
- **Formula:** $S_{\text{body}} = \max_d BM25_{\text{body}}(q, d)$
- **Evaluation Grid:** $\tau_{\text{body}} \in [12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]$ (8 configurations).

### Gate C: Cross-Retriever Agreement Variants
- **Gate C1 (Top-1 Strict Agreement):** Activates if and only if $S_{\text{meta}, 1} > 0$, $S_{\text{body}, 1} > 0$, and top-ranked skill IDs match: $d^*_{\text{meta}} == d^*_{\text{body}}$ (0 tuning parameters).
- **Gate C2 (Top-3 Intersection):** Activates if and only if both retrievers produce positive scores and their top-3 positive candidates intersect: $|\text{Top3}^+_{\text{meta}} \cap \text{Top3}^+_{\text{body}}| \ge 1$ (0 tuning parameters).
- **Gate C3 (Conjunctive Independent Thresholds):** Activates if and only if $(S_{\text{meta}} \ge \tau_A) \land (S_{\text{body}} \ge \tau_B)$ ($10 \times 8 = 80$ configurations).

### Gate D: Score Margin Variants
- **Gate D1 (Metadata Score Margin):** $(S_{\text{meta}, 1} \ge \tau_A) \land (S_{\text{meta}, 1} - S_{\text{meta}, 2} \ge \delta_{\min})$ ($\tau_A \in [6..15]$, $\delta_{\min} \in [1..5]$, 50 configurations).
- **Gate D2 (Body Score Margin):** $(S_{\text{body}, 1} \ge \tau_B) \land (S_{\text{body}, 1} - S_{\text{body}, 2} \ge \delta_{\min})$ ($\tau_B \in [12..26]$, $\delta_{\min} \in [1..5]$, 40 configurations).

### Gate E: Safe Query Normalization
- **Formula:** $S_{\text{norm}} = \frac{S_{\max}}{\ln(e + N_q)}$ where $N_q$ is the query token count.
- **Evaluation Grid:** Deterministically generated partition points spanning the full normalized score range on calibration data.

---

## 3. Dataset Composition & Partition Manifest (v3 Protocol)

Under Protocol v3, the calibration dataset contains **$N = 121$ prompts** across five mutually exclusive partitions:

| Partition Name | Explicit Prompt ID List | Size ($N$) | Ground-Truth Requirement Class | Primary Metric Evaluated | Recalibrated Denominator |
|:---|:---|:---:|:---|:---|:---:|
| **Negative Controls** | `CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121` | 60 | `NO_SKILL_NEEDED` | False-Positive Rate ($FPR$) | **60 prompts** |
| **Required Skills** | `CAL-41`, `CAL-61`..`CAL-90` | 31 | `REQUIRED_SKILL` | Macro Recall@8 | **31 prompts** |
| **Capability Gaps** | `CAL-91`..`CAL-110` | 20 | `AMBIGUOUS_OR_UNCERTAIN` | Unrequested Injection Rate | 20 prompts |
| **Ambiguous Intent** | `CAL-111`..`CAL-117` | 7 | `AMBIGUOUS_OR_UNCERTAIN` | Intent Clarification Rate | 7 prompts |
| **Context-Dependent** | `CAL-118`..`CAL-120` | 3 | `AMBIGUOUS_OR_UNCERTAIN` | Diagnostic Telemetry | 3 prompts |
| **Total Suite** | All explicit IDs above | **121** | — | Comprehensive Gate Calibration | **121 prompts** |

*Note on Partition Adjustments:* `CAL-41` was reclassified from negative control to required skill (`modern-web-guidance`) under Option B due to explicit CSS component implementation constraints. `CAL-121` (elementary arithmetic distributive property proof) was validated and added to preserve $N_{\text{no-skill}} = 60$.

---

## 4. Quantitative Feasibility Constraints & Selection Hierarchy

### 4.1. Dual Feasibility Targets
A candidate gate configuration is deemed **feasible** if and only if it simultaneously satisfies:
1. **$FPR_{\text{no\_skill}} \le 10.0\%$** ($\le 6$ false positives out of 60 negative controls).
2. **$\text{Macro Recall@8} \ge 90.0\%$** (across all 31 required-skill prompts).

### 4.2. Lexicographical Candidate Selection Hierarchy
Among feasible candidates, the single winning gate is selected via this strict hierarchy:
1. **Lowest $FPR_{\text{no\_skill}}$** on the 60 negative controls.
2. **Lowest Capability-Gap Injection Rate** on `CAL-91`..`CAL-110`.
3. **Highest Macro Recall@8** on the 31 required-skill prompts.
4. **Highest Required-Skill Prompt Coverage** (fraction of 31 prompts where gate activates).
5. **Lowest Architectural Complexity:** Gate A (1) > Gate B (2) > Gate E (3) > Gate C1 (4) > Gate C2 (5) > Gate D1 (6) > Gate D2 (7) > Gate C3 (8).
6. **Lexicographical Identifier Tie-Break** (e.g., `GateA_tau_10.0` precedes `GateA_tau_11.0`).

### 4.3. Failure Protocol
If zero configurations meet both feasibility targets, the runner outputs `FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS` and exports the full Pareto frontier. Post-hoc relaxation of targets is strictly forbidden.
