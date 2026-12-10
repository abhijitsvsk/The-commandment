# Phase 1.6 Gate Calibration Implementation Crosswalk (v1)

**Workspace Root:** [`D:\Z_shared\Gravity needs\decide\`](file:///D:/Z_shared/Gravity%20needs/decide/)  
**Document ID:** `phase1_6_gate_calibration_implementation_crosswalk_v1`  
**Date:** 2026-10-25T13:25:00+05:30  
**Governing Protocol:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Target Runner:** [`run_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/run_phase1_6_gate_calibration_v1.py)  
**Target Test Suite:** [`test_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/test_phase1_6_gate_calibration_v1.py)  

---

## 1. Architectural Crosswalk Overview

This document formally maps every pre-registered specification in Protocol v3 to its exact programmatic implementation in `run_phase1_6_gate_calibration_v1.py` and unit test coverage in `test_phase1_6_gate_calibration_v1.py`.

The Commandment uses a decoupled **Two-Stage Architecture**:
1. **Stage 1 (Upstream Abstention Gate):** Evaluates the raw query signal against pre-registered threshold, agreement, margin, or length-normalized criteria. If the gate rejects the query, the router immediately **abstains** and emits an empty shortlist (`[]`).
2. **Stage 2 (Candidate Ranking):** If and only if Stage 1 activates, candidate scores from dual BM25 retrievers (Method B Metadata and Method C Full-Body) are fused via Canonical Reciprocal Rank Fusion ($k=60$) to generate a ranked shortlist of up to 8 candidates.

---

## 2. Gate Family Implementation Mapping

| Gate Identifier | Protocol v3 Reference | Mathematical Formula / Activation Rule | Parameter Grid & Configurations | Code Location (`run_phase1_6_gate_calibration_v1.py`) | Unit Test Reference |
|:---|:---|:---|:---|:---|:---|
| **Historical Baseline** | Sec 2.1 (lines 32–36) | $S_{\max} = \max(S_{\text{meta}}, S_{\text{body}}) \ge \tau$ | $\tau = 9.0$ (1 configuration, frozen comparator) | `evaluate_historical_baseline()` | `test_threshold_boundaries` |
| **Gate A** | Sec 2.1 (lines 37–40) | $S_{\text{meta}} = \max_d BM25_{\text{meta}}(q, d) \ge \tau_{\text{meta}}$ | $\tau_{\text{meta}} \in [6.0..15.0]$, step 1.0 (10 configurations) | `evaluate_gate_a()` | `test_threshold_boundaries` |
| **Gate B** | Sec 2.1 (lines 41–44) | $S_{\text{body}} = \max_d BM25_{\text{body}}(q, d) \ge \tau_{\text{body}}$ | $\tau_{\text{body}} \in [12.0..26.0]$, step 2.0 (8 configurations) | `evaluate_gate_b()` | `test_threshold_boundaries` |
| **Gate C1** | Sec 2.2 (lines 59–64) | $S_{\text{meta}, 1} > 0 \land S_{\text{body}, 1} > 0 \land d^*_{\text{meta}} == d^*_{\text{body}}$ | Zero hyperparameters (1 configuration) | `evaluate_gate_c1()` | `test_gate_c1_strict_agreement` |
| **Gate C2** | Sec 2.2 (lines 65–71) | $\|\text{Top3}^+_{\text{meta}} \cap \text{Top3}^+_{\text{body}}\| \ge 1$ | Zero hyperparameters (1 configuration) | `evaluate_gate_c2()` | `test_gate_c2_top3_intersection` |
| **Gate C3** | Sec 2.2 (lines 72–79) | $(S_{\text{meta}} \ge \tau_A) \land (S_{\text{body}} \ge \tau_B)$ | $\tau_A \in [6.0..15.0] \times \tau_B \in [12.0..26.0]$ (80 configurations) | `evaluate_gate_c3()` | `test_gate_c3_conjunctive` |
| **Gate D1** | Sec 2.3 (lines 84–89) | $(S_{\text{meta}, 1} \ge \tau_A) \land (S_{\text{meta}, 1} - S_{\text{meta}, 2} \ge \delta_{\min})$ | $\tau_A \in [6.0..15.0] \times \delta_{\min} \in [1.0..5.0]$ (50 configurations) | `evaluate_gate_d1()` | `test_gate_margin_edge_cases` |
| **Gate D2** | Sec 2.3 (lines 90–97) | $(S_{\text{body}, 1} \ge \tau_B) \land (S_{\text{body}, 1} - S_{\text{body}, 2} \ge \delta_{\min})$ | $\tau_B \in [12.0..26.0] \times \delta_{\min} \in [1.0..5.0]$ (40 configurations) | `evaluate_gate_d2()` | `test_gate_margin_edge_cases` |
| **Gate E** | Sec 2.4 (lines 98–122) | $S_{\text{norm}} = \frac{S_{\max}}{\ln(e + N_q)} \ge \tau_E$ | Deterministic grid: $\mathcal{T}_E = \{0.0\} \cup \{S_{\text{norm}}(q) \mid q \in \mathcal{D}_{\text{cal}}\} \cup \{S^*_{\max} + \epsilon\}$ (123 configurations) | `evaluate_gate_e()` | `test_gate_e_safe_normalization` |

**Total Candidate Configurations Evaluated:** $1 \text{ (Baseline)} + 10 \text{ (A)} + 8 \text{ (B)} + 1 \text{ (C1)} + 1 \text{ (C2)} + 80 \text{ (C3)} + 50 \text{ (D1)} + 40 \text{ (D2)} + 123 \text{ (E)} = \mathbf{314 \text{ configurations}}$.

---

## 3. Retrieval & Ranking Crosswalk

### 3.1. Tokenization & BM25 Parameters
- **Tokenization:** `re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower())`, filtered by length $> 1$ and `STOP_WORDS` exclusion.
- **BM25 Parameters:** $k_1 = 1.2$, $b = 0.75$, Lucene IDF formula: $\ln(1.0 + \frac{N - n + 0.5}{n + 0.5})$.
- **Corpus Indexes:**
  - Method B (Metadata): `name` + `description` from [`profiles.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json).
  - Method C (Full-Body): `full_profile_text` from [`profiles.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json).

### 3.2. Canonical Reciprocal Rank Fusion (Method F)
- **Constant:** $k_{\text{rrf}} = 60$.
- **Formula:** $RRF(d) = \sum_{m \in \{B, C\}} \frac{\mathbb{I}(\text{score}_m(d) > 0.0)}{60 + \text{rank}_m(d)}$.
- **Tie-Breaking Hierarchy:**
  1. $RRF(d)$ descending.
  2. Method B ordinal rank ascending (`rank_b`, prioritizing metadata alignment; missing treated as $\infty$).
  3. Canonical skill name ascending (alphabetical).
- **Candidate Shortlist:** Deduplicated top $\le 8$ skills.

---

## 4. Pre-Registered Metrics & Denominators

| Metric Name | Protocol v3 Reference | Partition Membership & Denominator | Mathematical Formula | Code Location |
|:---|:---|:---|:---|:---|
| **No-Skill FPR** ($FPR_{\text{no\_skill}}$) | Sec 3 (lines 130, 153) | 60 Negative Controls (`CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121`), $N=60$ | $\frac{\text{False Positives}}{60}$, where FP occurs iff gate activates ($\|\text{shortlist}\| > 0$) | `compute_no_skill_fpr()` |
| **End-to-End Macro Recall@8** | Sec 3 (lines 131, 155) | 31 Required-Skill Prompts (`CAL-41`, `CAL-61`..`CAL-90`), $N=31$ | $\frac{1}{31} \sum_{i=1}^{31} \frac{\|R_i \cap S_i\|}{\|R_i\|}$, where $S_i = \emptyset$ (recall $= 0.0$) if gate abstains | `compute_macro_recall_at_8()` |
| **Required-Skill Coverage** | Sec 4 (line 166) | 31 Required-Skill Prompts, $N=31$ | $\frac{\sum_{i=1}^{31} \mathbb{I}(\text{gate activated on } q_i)}{31}$ | `compute_prompt_coverage()` |
| **Capability-Gap Injection Rate** | Sec 3 (line 132), Sec 4 (line 164) | 20 Capability Gaps (`CAL-91`..`CAL-110`), $N=20$ | $\frac{\text{Unrequested Injections}}{20}$, where injection occurs iff gate activates | `compute_capability_gap_injection_rate()` |
| **Ambiguous Intent Retrieval Rate** | Sec 3 (line 133) | 7 Ambiguous Intent Prompts (`CAL-111`..`CAL-117`), $N=7$ | Telemetry: fraction of prompts with abstention, and fraction where shortlist intersects `acceptable_skills` | `compute_ambiguous_intent_telemetry()` |
| **Context Dependent Retrieval Rate** | Sec 3 (line 134) | 3 Context Dependent Prompts (`CAL-118`..`CAL-120`), $N=3$ | Telemetry: fraction of prompts with abstention, and fraction where shortlist intersects `acceptable_skills` | `compute_context_dependent_telemetry()` |

---

## 5. Candidate Selection Protocol & Lexicographical Ordering

Under Section 4 of Protocol v3:
1. **Feasibility Criteria:** A configuration is feasible iff:
   $$FPR_{\text{no\_skill}} \le 10.0\% \quad (\le 6 \text{ false positives out of } 60)$$
   $$\text{Macro Recall@8} \ge 90.0\% \quad (\ge 27.9 / 31 \text{ macro recall contribution})$$
2. **Winner Selection Hierarchy (among feasible configurations):**
   - **Key 1:** Lowest $FPR_{\text{no\_skill}}$ (ascending).
   - **Key 2:** Lowest Capability-Gap Injection Rate (ascending).
   - **Key 3:** Highest Macro Recall@8 (descending).
   - **Key 4:** Highest Required-Skill Coverage (descending).
   - **Key 5:** Architectural Complexity Preference:
     `Gate A (1) > Gate B (2) > Gate E (3) > Gate C1 (4) > Gate C2 (5) > Gate D1 (6) > Gate D2 (7) > Gate C3 (8)` (ascending rank).
   - **Key 6:** Lexicographical configuration identifier string tie-break (ascending).
3. **Empty Feasible Set Protocol:**
   If zero configurations meet both feasibility criteria:
   - Output status: `FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS`.
   - Prohibit post-hoc target relaxation.
   - Compute and export the non-dominated Pareto frontier across ($FPR_{\text{no\_skill}}$, Macro Recall@8, Capability-Gap Injection Rate, Coverage).
