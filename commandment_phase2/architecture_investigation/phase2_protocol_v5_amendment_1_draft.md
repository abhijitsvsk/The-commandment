# Protocol v5 Proposed Amendment 1 (Draft)

**Document:** `phase2_protocol_v5_amendment_1_draft.md`  
**Target Governing Protocol:** `phase2_architecture_experiment_protocol_v5.md`  
**Date:** 2026-10-29  
**Status:** PROPOSED / PENDING FORMAL HUMAN APPROVAL  
**Author:** Antigravity Engineering & Audit  

---

## 1. Context and Identified Discrepancy

Under the currently authoritative `phase2_architecture_experiment_protocol_v5.md` (Sections 6.2, 8.3, and 12.1), the evaluation framework establishes exactly three mandatory feasibility gates:
1. $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ (on $\mathcal{P}_{\text{neg}}$)
2. $\text{Macro Recall@8} \ge 90.0\%$ (on $\mathcal{P}_{\text{req}}$)
3. $\text{P95 Latency} \le 50.0\text{ ms}$ (across 8,000 invocations)

Sections 6.2 and 8.3 explicitly classify **Operational Capability-Gap Injection Rate** ($\text{CapGap Injection}$) and **Cross-Provider False-Positive Rate** ($\text{CPFPR}$) as **Supplementary Diagnostic Metrics**, and Section 12.2 places them as the second tie-breaking criterion ("Lowest Cross-Provider False Positives: Minimizing CPFPR on $\mathcal{P}_{\text{cap\_gap}}$") among configurations that pass the three mandatory gates.

However, recent reporting and candidate confirmation summaries informally treated Capability-Gap Injections as a mandatory gate with an absolute $0.0\%$ constraint. This created an inconsistency between the authoritative protocol text and the reported confirmation criteria.

---

## 2. Proposed Formal Amendment Text

If human stakeholders authorize elevating Capability-Gap Injection Rate from a supplementary diagnostic to a mandatory go/no-go gate for Phase 1.7 Confirmation Suite Version 3, the following modifications will take effect upon formal signature:

### Modification 1: Amend Section 8.1 (Mandatory Feasibility Targets)
Add Criterion 3 (and renumber P95 latency to Criterion 4):
> **3. Capability-Gap Abstention Constraint:**  
> $$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \le \mathbf{0.0\%} \quad (0 / |\mathcal{P}_{\text{cap\_gap}}|)$$  
> Any non-empty routing or active gate on an out-of-catalog capability gap prompt constitutes a disqualifying false positive.

### Modification 2: Amend Section 12.1 (Mandatory Feasibility Thresholds)
Update the candidate selection invariant:
> A candidate configuration will be eligible for Phase 1.7 confirmation if and only if:  
> 1. $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ (on $\mathcal{P}_{\text{neg}}$).  
> 2. $\text{Macro Recall@8} \ge 90.0\%$ (on $\mathcal{P}_{\text{req}}$).  
> 3. $\text{CapGap Injection Rate} \le 0.0\%$ (on $\mathcal{P}_{\text{cap\_gap}}$).  
> 4. $\text{P95 Latency} \le 50.0\text{ ms}$ (across 8,000 invocations).

---

## 3. Decision Rule & Operational Effect

1. **Current Governing Rule (Unamended):** Until this amendment is formally approved by the human operator, `phase2_architecture_experiment_protocol_v5.md` remains in effect as originally written: Capability-Gap Injection Rate is a **Supplementary Diagnostic Metric** and deterministic tie-breaker, not a disqualifying mandatory gate.
2. **Readiness Impact:** Router v3 currently records $0.00\%$ Capability-Gap Injections on both the Phase 2 development set ($0/10$) and the Development Diagnostic Corpus ($0/4$). It satisfies both the unamended protocol and the proposed amended gate.
