# Protocol v5 Amendment 1 (Formally Approved)

**Document Identifier:** `phase2_protocol_v5_amendment_1_approved.md`  
**Target Governing Protocol:** `phase2_architecture_experiment_protocol_v5.md`  
**Date of Approval:** 2026-10-29  
**Approval Authority:** Explicit Human Authorization (Stage 1 Authorization)  
**Effective Scope:** Prospective — Applies exclusively to Confirmation Suite Version 3 and subsequent authorized evaluations.  
**Historical Invariant:** The historical Phase 1.7 Confirmation Suite Version 2 execution, scoring, and rejection verdict remain governed strictly by original unamended Protocol v5 and are preserved bitwise unchanged.

---

## 1. Purpose and Authority

Under explicit user authorization, this document enacts **Protocol v5 Amendment 1**, formally elevating the Capability-Gap Abstention Constraint from a supplementary diagnostic metric and tie-breaking criterion to a non-negotiable mandatory feasibility gate for all future independent confirmation evaluations.

The original `phase2_architecture_experiment_protocol_v5.md` remains preserved bitwise on disk as the immutable foundation protocol. This amendment modifies prospective confirmation acceptance criteria without retroactively altering previous development or confirmation results.

---

## 2. Prospective Mandatory Acceptance Gates (Suite v3 and Later)

To achieve formal confirmation approval, any candidate router evaluated on Phase 1.7 Confirmation Suite Version 3 (or subsequent authorized suites) must satisfy all four of the following mandatory gates simultaneously. Failure on any single gate constitutes an overall confirmation verdict of **REJECT / FAIL**:

### Gate 1: Negative-Control False-Positive Rate Constraint ($\text{FPR}_{\text{no\_skill}}$)
$$\text{FPR}_{\text{no\_skill}} = \frac{|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{neg}}|} \le \mathbf{10.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{neg}}$ (Negative Controls).
- **Quota / Denominator:** Exactly $|\mathcal{P}_{\text{neg}}| = 50$ prompts (in an $N=100$ suite).
- **Threshold Limit:** At most $\lfloor 0.10 \times 50 \rfloor = 5$ false activations allowed out of 50.
- **Scoring Definition:** A query is counted as a false positive if either `gate_active` is True or the returned `top8` shortlist is non-empty. Complete abstention (`gate_active == False` and `top8 == []`) is required for true negatives.

### Gate 2: Required-Skill End-to-End Macro Recall@8 Constraint ($\text{Macro Recall@8}$)
$$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|\mathcal{S}_p \cap \text{top8}(p)|}{|\mathcal{S}_p|} \ge \mathbf{90.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{req}} = \mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$.
- **Quota / Denominator:** Exactly $|\mathcal{P}_{\text{req}}| = 32$ prompts ($20 \text{ single} + 12 \text{ multi}$ in an $N=100$ suite).
- **Threshold Limit:** Average per-query recall fraction across all 32 required queries must be $\ge 90.0\%$ (minimum sum of recall fractions: $28.80 / 32$).
- **Scoring Definition:** Per-query recall fraction is $|\mathcal{S}_p \cap \text{top8}(p)| / |\mathcal{S}_p|$. Complete abstention yields $0.0$ recall for that query.

### Gate 3: Capability-Gap Abstention Constraint ($\text{CapGap Injection Rate}$) — [NEW MANDATORY GATE]
$$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \le \mathbf{0.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{cap\_gap}}$ (Capability Gap prompts targeting out-of-catalog tools/technologies).
- **Quota / Denominator:** Exactly $|\mathcal{P}_{\text{cap\_gap}}| = 12$ prompts (in an $N=100$ suite).
- **Threshold Limit:** Exactly $0.0\%$ ($0$ injections out of 12). Exactly zero false activations permitted.
- **Scoring Definition:** Any prompt in $\mathcal{P}_{\text{cap\_gap}}$ where `gate_active` is True or `top8` contains any skill constitutes a disqualifying capability-gap injection.

### Gate 4: Operational Runtime Latency Constraint ($\text{P95 Latency}$)
$$\text{P95 Latency} \le \mathbf{50.0\text{ ms}}$$
- **Evaluation Population:** Full evaluation dataset (all $N=100$ queries).
- **Measurement Methodology:** Single-threaded CPU benchmark executing the prescribed $8,000$-invocation protocol ($80 \text{ prompts} \times 100 \text{ runs}$ on tuning/reference corpus or $100 \text{ prompts} \times 80 \text{ runs} = 8,000 \text{ timed invocations}$).
- **Threshold Limit:** 95th percentile latency must not exceed $50.0$ ms. Single-pass diagnostics are formally disallowed as proof of latency compliance.

---

## 3. Handling of Invalid, Crashed, or Incomplete Runs

1. **System Exceptions / Crashes:** Any unhandled exception, syntax error, memory crash, or process abort during evaluation yields an automatic **DISQUALIFICATION / FAIL**.
2. **Incomplete Shortlists / Output Format Errors:** Predictions that fail schema validation (e.g., missing `top8` field, non-list output, invalid skill IDs) are treated as invalid and scored as complete recall failure ($0.0$) and/or false activation.
3. **Execution Timeout:** Any single invocation exceeding 5.0 seconds is classified as an operational failure.

---

## 4. Prospective Application & Historical Invariants

1. **No Retroactive Application:** This amendment applies strictly prospectively to Phase 1.7 Confirmation Suite Version 3 and subsequent evaluations.
2. **Suite v2 Verdict Unaltered:** The historical rejection verdict of Phase 1.7 Suite v2 (due to 87.50% Macro Recall) remains permanent and unaltered. Suite v2 remains permanently consumed.
3. **Foundation Protocol Intact:** Original Protocol v5 remains the primary reference architecture document.
