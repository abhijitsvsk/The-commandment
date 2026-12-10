# The Commandment: Phase 2 Protocol Final Consistency & Rigor Audit Report (v1)

**Document ID:** `phase2_protocol_final_audit_report_v1`  
**Date (UTC):** `2026-10-25T09:40:00+00:00`  
**Author:** Independent Principal Engineer and Experimental-Methodology Auditor  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Investigation Directory:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Baseline:** Phase 1.6 Calibration under [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Subject Under Final Audit:** [`phase2_architecture_experiment_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v2.md)  
**Successor Protocol Deliverable:** [`phase2_architecture_experiment_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v3.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary & Audit Mandate

This document records the exhaustive final methodology audit of Phase 2 Protocol v2 prior to authorizing the construction of the Phase 2 Development Tuning Dataset ($N=80$).

The audit inspected the actual text, tabular definitions, mathematical formulations, and verifier implementations of the Phase 2 architecture investigation. The audit confirmed that while Protocol v2 successfully established the general multi-stage architecture and anti-leakage principles, **five specific technical inconsistencies and operational ambiguities** require formal resolution in Protocol v3 before dataset authoring begins:

1. **Pipeline Family Count Discrepancy:** Reconciling the narrative text ("nine distinct experimental pipelines") with the actual 8-family tabular enumeration totaling 110 configurations.
2. **Acceptance Criteria Hierarchy:** Re-classifying Complete Multi-Skill Recall ($\text{CMSR@8}$) strictly as a supplementary diagnostic metric rather than an unauthorized hard feasibility gate.
3. **Provider Bypass Vulnerabilities:** Identifying risks where isolated broad keywords (`sync`, `both`) could falsely bypass provider suppression on generic coding queries, and defining scoped, multi-word triggers.
4. **Reproducible Anti-Leakage Specification:** Providing exact, algorithmic definitions for text normalization, tokenization, Jaccard similarity, 4-gram generation, and rejection logging.
5. **Latency Benchmarking Protocol Rigor:** Formally demarcating cold-start index loading from per-query routing latency, and distinguishing timer resolution from OS scheduling accuracy.

---

## 2. Comprehensive Audit Findings & Severity Classification

| Audit ID | Severity | Focus Area | Specific Issue Identified | Resolution in Protocol v3 |
|:---|:---:|:---|:---|:---|
| **AUD-FIN-01** | **Medium** | Configuration Grid | **Pipeline Family Count Discrepancy:** Protocol v2 Section 9 stated *"pre-registers 9 distinct experimental pipelines"*, but enumerated exactly 8 pipeline families (`Pipe_0_Baseline`, 4 standalone, 3 cumulative). | Clarify that the configuration grid comprises **8 pipeline families** totaling exactly **110 pre-registered configurations** ($7 + 15 + 7 + 10 + 15 + 21 + 14 + 21 = 110$). |
| **AUD-FIN-02** | **High** | Acceptance Criteria | **Unauthorized Hard Feasibility Elevation of CMSR:** Protocol v2 Section 12 item 2 listed $\text{CMSR@8} \ge 90.0\%$ as a mandatory selection gate without prior project authorization. | Maintain the established dual feasibility targets as the **only** hard gates ($\text{FPR} \le 10.0\%$, $\text{Macro Recall@8} \ge 90.0\%$). Reclassify $\text{CMSR@8}$ as a **supplementary diagnostic metric**. |
| **AUD-FIN-03** | **High** | Provider Discrimination | **Broad Keyword Bypass Collisions:** Using bare unigrams (`sync`, `both`) to bypass provider suppression risks false bypasses on general tasks (e.g. `sync.Cond` in Go, or updating "both" tests). | Restrict bypass evaluation to queries with $\ge 1$ recognized cloud entity, require multi-word contextual phrases (`sync between`, `migrate to`), and explicitly forbid bare isolated unigrams. |
| **AUD-FIN-04** | **Medium** | Anti-Leakage | **Operational Ambiguity in Similarity Auditing:** Protocol v2 specified Jaccard $< 0.70$ and zero 4-gram overlap, but omitted formal tokenization and normalization algorithms. | Define deterministic normalization (lowercasing, punctuation stripping, alphanumeric splitting), 4-gram generation, and mandatory rejection audit trail logging. |
| **AUD-FIN-05** | **Medium** | Latency Measurement | **Cold-Start vs Routing Latency Demarcation:** The timing boundary was not explicitly isolated from initial index loading. | Specify that index and dictionary loading are measured separately as **Initialization Latency**; per-query benchmark measures purely `route(query_text)` across 8,000 timed invocations. |

---

## 3. Detailed Forensic Analysis & Evidence

### 3.1. Reconciliation of the Pipeline Family Count (AUD-FIN-01)
In Protocol v2 Section 9, the introductory text stated:
> *"The evaluation grid pre-registers 9 distinct experimental pipelines across standalone ablations and cumulative integrations:"*

However, the table in Section 9 explicitly enumerated the following rows:
1. `Pipe_0_Baseline`: $\tau_{\text{meta}} \in [6.0..12.0]$ (step 1.0) $\implies \mathbf{7}$ configurations.
2. `Pipe_A_PhraseAlone`: $\tau_{\text{meta}} \in [6.0..10.0] \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \implies 5 \times 3 = \mathbf{15}$ configurations.
3. `Pipe_B_MetadataAlone`: $\tau_{\text{meta}} \in [4.0..10.0]$ (step 1.0) $\implies \mathbf{7}$ configurations.
4. `Pipe_C_ProviderAlone`: $\tau_{\text{meta}} \in [6.0..10.0] \times \text{Mode} \in [\text{Strict}, \text{Soft}] \implies 5 \times 2 = \mathbf{10}$ configurations.
5. `Pipe_D_DiverseAlone`: $\tau_{\text{meta}} \in [6.0..10.0] \times \text{Cap} \in [1, 2, 3] \implies 5 \times 3 = \mathbf{15}$ configurations.
6. `Pipe_BA_Phrase`: $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \implies 7 \times 3 = \mathbf{21}$ configurations.
7. `Pipe_BAC_Provider`: $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [10.0, \text{Bypass}] \times \text{Strict} \implies 7 \times 2 = \mathbf{14}$ configurations.
8. `Pipe_BACD_Full`: Full grid $\times \text{Cap} \in [1, 2, 3] \implies 7 \times 3 = \mathbf{21}$ configurations.

**Mathematical Reconstruction:**
$$\sum \text{Configs} = 7 + 15 + 7 + 10 + 15 + 21 + 14 + 21 = \mathbf{110}$$
The configuration sum of 110 is exact. The count of families is exactly **8** (1 Baseline + 4 Standalone Ablations + 3 Cumulative Stages = 8). The phrase "9 distinct experimental pipelines" was a narrative drafting artifact and is corrected to "8 pipeline families" in Protocol v3.

### 3.2. Clarification of Acceptance Criteria & Feasibility Gates (AUD-FIN-02)
Governing project decisions in Phase 1.6 established exactly two feasibility constraints:
1. $\text{FPR}_{\text{no\_skill}} \le 10.0\%$
2. $\text{Macro Recall@8} \ge 90.0\%$

Protocol v2 introduced Complete Multi-Skill Recall@8 ($\text{CMSR@8}$) and placed $\text{CMSR@8} \ge 90.0\%$ in Section 12 as a mandatory candidate selection criterion. 
*Methodological Determination:* While measuring multi-skill completeness is vital to diagnose retrieval saturation, elevating it to a mandatory go/no-go feasibility gate without explicit prior human authorization violates project guardrails. In Protocol v3:
- The dual feasibility targets remain the **sole mandatory feasibility gates**.
- $\text{CMSR@8}$ is classified as a **supplementary diagnostic metric**.
- Elevating $\text{CMSR@8}$ to a hard gate is documented as an explicit open proposal for future human adjudication.

### 3.3. Provider Bypass Vulnerabilities on Broad Unigrams (AUD-FIN-03)
In Protocol v2, the bypass rule specified that keywords like `sync`, `both`, or `and` would disengage provider suppression.
*Forensic Finding:* Standard programming tasks frequently use `sync` and `both`:
- `CAL-03`: *"Implement a thread-safe bounded blocking queue in Go using sync.Cond and channels..."*
- `CAL-83`: *"Audit the changes in this phase branch... then automatically create atomic fixes..."*
If a naive filter disengages whenever "sync" appears, general Go or systems programming queries would cause unintended filter bypasses.
*Resolution in Protocol v3:*
1. Provider bypass is **only evaluated if at least one cloud provider entity (AWS, Azure, GCP, Snowflake) is present**.
2. Bypass keywords must be multi-word contextual phrases: `sync between`, `sync with`, `migrate to`, `migration from`, `compare with`, `versus`, `across clouds`. Bare unigrams (`sync`, `both`, `and`) are strictly prohibited as triggers.

### 3.4. Audit of the Earlier Verifier Failure (Stage 9)
In turn step 946 of the execution log, `verify_phase2_protocol_v2.py` initially exited with code 1.
- **Root Cause Recovered from Execution Logs:**  
  Check 5 tested for literal string containment of `"10.0%"` and `"90.0%"`. In `phase2_architecture_experiment_protocol_v2.md`, KaTeX math formatting rendered the values as `\mathbf{10.0\%}` and `\mathbf{90.0\%}` (with backslashes escaping the `%`). Plain Python substring search `"10.0%"` evaluated to `False`.
- **Nature of the Edit:**  
  The verifier was edited to accept `("10.0%" in text or "10.0\\%" in text)`.
- **Methodological Evaluation:**  
  The failure was a syntax artifact of naive substring matching, not an underlying policy defect. However, it revealed that the verifier relied on superficial keyword matching rather than checking structured table headers and numerical values in context. In `verify_phase2_protocol_v3.py`, checks are restructured to validate semantic integrity and tabular consistency.

---

## 4. Certification of Successor Protocol v3

The auditor certifies that [`phase2_architecture_experiment_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v3.md):
1. Resolves all five preflight audit issues completely and rigorously.
2. Preserves the fixed dual feasibility targets without relaxation.
3. Guarantees complete cryptographic immutability of all Phase 1.5, Phase 1.6, and Phase 1.7 baseline artifacts.
4. Maintains `phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json).
