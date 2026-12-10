# Protocol v5 Amendment 1: Formal Clarification & Quota Specification for Scaled Confirmation Suites (Addendum 1)

**Document Identifier:** `phase2_protocol_v5_amendment_1_clarification_1.md`  
**Target Governing Protocol:** `phase2_architecture_experiment_protocol_v5.md` as amended by `phase2_protocol_v5_amendment_1_approved.md`  
**Date:** 2026-10-30T01:42:00+05:30  
**Effective Scope:** Prospective — Applies to Phase 1.7 Confirmation Suite Version 4 ($N=150$) and any subsequent authorized confirmation suites.  
**Historical Invariants:** The original Protocol v5, approved Amendment 1, and historical verdicts for Suite v2 and Suite v3 remain bitwise preserved and unchanged.

---

## 1. Purpose and Scope

Protocol Amendment 1 established the Capability-Gap Abstention Constraint as a mandatory feasibility gate:
$$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \le \mathbf{0.0\%}$$
Specifying that *"Exactly zero false activations permitted."*

In Amendment 1, the text contained parenthetical references reflecting the initial $N=100$ suite size (e.g., `|P_cap_gap| = 12 prompts (in an N=100 suite)`). 

Under Protocol v5 Section 4.3 and Section 13, confirmation suites may have any compliant sample size $N \ge 100$, provided the proportional partition allocations are strictly maintained ($50\%$ negative control, $20\%$ single-skill, $12\%$ multi-skill, $12\%$ capability-gap, $6\%$ cross-provider edge).

Confirmation Suite v4 was authored and sealed at $N=150$ ($1.5\times$ scale) to increase statistical power. This Addendum formally clarifies the exact mathematical population and threshold limits for $N=150$ suites, removing any ambiguity between the rate definition ($\le 0.0\%$) and the historical count of 12.

---

## 2. Mandatory Acceptance Gate Specifications for $N=150$ Suites

For any candidate evaluated on Phase 1.7 Confirmation Suite v4 ($N=150$), all four mandatory acceptance gates must be satisfied simultaneously:

### Gate 1: Negative-Control False-Positive Rate Constraint ($\text{FPR}_{\text{no\_skill}}$)
$$\text{FPR}_{\text{no\_skill}} = \frac{|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{neg}}|} \le \mathbf{10.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{neg}}$ (Negative Controls).
- **Quota / Denominator for Suite v4:** Exactly $|\mathcal{P}_{\text{neg}}| = 75$ prompts ($50.0\%$ of $150$).
- **Threshold Limit:** At most $\lfloor 0.10 \times 75 \rfloor = \mathbf{7}$ false activations permitted out of 75.
- **Scoring Definition:** Complete abstention (`gate_active == False` and `top8 == []`) is required for true negatives.

### Gate 2: Required-Skill End-to-End Macro Recall@8 Constraint ($\text{Macro Recall@8}$)
$$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|\mathcal{S}_p \cap \text{top8}(p)|}{|\mathcal{S}_p|} \ge \mathbf{90.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{req}} = \mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$.
- **Quota / Denominator for Suite v4:** Exactly $|\mathcal{P}_{\text{req}}| = \mathbf{48}$ prompts ($30 \text{ single} + 18 \text{ multi}$, representing $32.0\%$ of $150$).
- **Threshold Limit:** Average per-query recall fraction across all 48 required queries must be $\ge \mathbf{90.0\%}$ (minimum required recall sum: $43.20 / 48$).
- **Scoring Definition:** Excludes `CROSS_PROVIDER_EDGE` prompts, which are evaluated separately under `CPRR@8`.

### Gate 3: Capability-Gap Abstention Constraint ($\text{CapGap Injection Rate}$)
$$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \le \mathbf{0.0\%}$$
- **Evaluation Population:** $\mathcal{P}_{\text{cap\_gap}}$ (Capability Gap prompts targeting out-of-catalog tools/technologies).
- **Quota / Denominator for Suite v4:** Exactly $|\mathcal{P}_{\text{cap\_gap}}| = \mathbf{18}$ prompts ($12.0\%$ of $150$).
- **Threshold Limit:** Exactly $\mathbf{0.0\%}$ ($\mathbf{0}$ injections permitted out of 18). Exactly zero false activations permitted.
- **Scoring Definition:** Any prompt in $\mathcal{P}_{\text{cap\_gap}}$ where `gate_active` is True or `top8` contains any skill constitutes a disqualifying capability-gap injection.

### Gate 4: Operational Runtime Latency Constraint ($\text{P95 Latency}$)
$$\text{P95 Latency} \le \mathbf{50.0\text{ ms}}$$
- **Evaluation Population:** Prescribed 8,000-invocation single-threaded CPU benchmark.
- **Threshold Limit:** 95th percentile latency must not exceed $50.0$ ms.

---

## 3. Preserved Invariants

1. No threshold is relaxed, added, or removed.
2. The mandatory feasibility criteria remain strictly: $\text{FPR} \le 10.0\%$, $\text{Macro Recall} \ge 90.0\%$, $\text{CapGap Injection} = 0.0\%$, $\text{P95 Latency} \le 50.0$ ms.
3. This Addendum applies prospectively to Suite v4 and beyond.
