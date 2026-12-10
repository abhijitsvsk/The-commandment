# The Commandment: Phase 1.6 Gate Calibration Experiment Report (v1)
**Experiment ID:** `the_commandment_phase1_6_gate_calibration_v1`  **Date (UTC):** `2026-10-25T07:59:29.567866+00:00`  **Execution Status:** **`FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS`**  **Governing Protocol:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  **Dataset Frozen Labels:** [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) ($N=121$)  **Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false`)  
---
## 1. Executive Summary & Feasibility Finding
Under pre-registered Protocol v3, all **314 candidate configurations** across the Historical Baseline and eight gate families (Gates A, B, C1, C2, C3, D1, D2, and E) were comprehensively evaluated against the frozen Phase 1.6 ground-truth dataset ($N=121$).
### Pre-Registered Dual Feasibility Constraints:
1. **Negative-Control False-Positive Rate Constraint:** $FPR_{\text{no\_skill}} \le 10.0\%$ (no more than 6 false positives out of 60).
2. **End-to-End Macro Recall@8 Constraint:** $\text{Macro Recall@8} \ge 90.0\%$ on the 31 required-skill prompts.

### Empirical Feasibility Outcome:
> **`FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS`**

**Core Finding:** **Zero configurations out of 314 met both feasibility constraints simultaneously.**
- When configurations achieved $FPR_{\text{no\_skill}} \le 10.0\%$, the maximum Macro Recall@8 reached was **`83.87%`** (achieved by `GateA_tau_8.0`, with $FPR = 8.3\%$ / 5 false positives), failing the $90.0\%$ recall constraint.
- When configurations achieved $\text{Macro Recall@8} \ge 90.0\%$ (such as `GateE_idx_068_tauNorm_4.804149` at $90.32\%$ or `Baseline_RawBM25_tau_9.0` at $91.94\%$), their False-Positive Rates rose to **`23.3%`** (14/60) and **`25.0%`** (15/60), drastically violating the $10.0\%$ FPR ceiling.
- Per Protocol v3 Section 4.1, **no winner is declared**, target relaxation is strictly prohibited, and the complete non-dominated Pareto frontier is computed and exported below to guide architectural revision.

---
## 2. Configuration Counts by Gate Family
| Gate Family | Architectural Description | Tested Grid | Configuration Count | Feasible Count |
|:---|:---|:---|:---:|:---:|
| **Historical Baseline** | Raw $\max(\text{meta}, \text{body})$ BM25 threshold | $\tau = 9.0$ | 1 | 0 |
| **Gate A** | Metadata-only BM25 threshold | $\tau_{\text{meta}} \in [6.0..15.0]$, step 1.0 | 10 | 0 |
| **Gate B** | Full-body-only BM25 threshold | $\tau_{\text{body}} \in [12.0..26.0]$, step 2.0 | 8 | 0 |
| **Gate C1** | Top-1 strict agreement ($S_B > 0 \land S_C > 0 \land d^*_B == d^*_C$) | Parameter-free | 1 | 0 |
| **Gate C2** | Top-3 candidate set positive intersection | Parameter-free | 1 | 0 |
| **Gate C3** | Conjunctive independent thresholds $(\tau_A \land \tau_B)$ | $10 \times 8$ Cartesian product | 80 | 0 |
| **Gate D1** | Metadata threshold + metadata margin | $\tau_A \in [6.0..15.0] \times \delta_{\min} \in [1.0..5.0]$ | 50 | 0 |
| **Gate D2** | Body threshold + body margin | $\tau_B \in [12.0..26.0] \times \delta_{\min} \in [1.0..5.0]$ | 40 | 0 |
| **Gate E** | Safe query-length normalized score | $\mathcal{T}_E = \{0.0\} \cup \{S_{\text{norm}}(q)\} \cup \{S^* + \epsilon\}$ | 123 | 0 |
| **Total** | | | **314** | **0** |

---
## 3. Non-Dominated Pareto Frontier Analysis
Because zero candidates satisfied both constraints, the Pareto frontier represents the empirical boundary of performance across the 4 pre-registered evaluation objectives ($FPR_{\text{no\_skill}}$, Capability-Gap Injection Rate, Macro Recall@8, Coverage):

| Configuration ID | Gate Family | Parameters | Negative-Control FPR | Cap-Gap Injection Rate | Required Macro Recall@8 | Required Coverage |
|:---|:---|:---|:---:|:---:|:---:|:---:|
| `GateC3_tauA_8.0_tauB_18.0` | `GateC3` | `tau_meta=8.0, tau_body=18.0` | **0.0%** (0/60) | 0.0% (0/20) | **72.58%** | 74.2% (23/31) |
| `GateC3_tauA_8.0_tauB_20.0` | `GateC3` | `tau_meta=8.0, tau_body=20.0` | **0.0%** (0/60) | 0.0% (0/20) | **72.58%** | 74.2% (23/31) |
| `GateC3_tauA_8.0_tauB_16.0` | `GateC3` | `tau_meta=8.0, tau_body=16.0` | **1.7%** (1/60) | 0.0% (0/20) | **75.81%** | 77.4% (24/31) |
| `GateA_tau_9.0` | `GateA` | `tau_meta=9.0` | **3.3%** (2/60) | 15.0% (3/20) | **79.03%** | 80.7% (25/31) |
| `GateC3_tauA_8.0_tauB_12.0` | `GateC3` | `tau_meta=8.0, tau_body=12.0` | **5.0%** (3/60) | 5.0% (1/20) | **80.65%** | 83.9% (26/31) |
| `GateC3_tauA_8.0_tauB_14.0` | `GateC3` | `tau_meta=8.0, tau_body=14.0` | **5.0%** (3/60) | 0.0% (0/20) | **79.03%** | 80.7% (25/31) |
| `GateA_tau_8.0` | `GateA` | `tau_meta=8.0` | **8.3%** (5/60) | 15.0% (3/20) | **83.87%** | 87.1% (27/31) |
| `GateE_idx_075_tauNorm_5.248729` | `GateE` | `tau_norm=5.248728672648036` | **20.0%** (12/60) | 25.0% (5/20) | **85.48%** | 87.1% (27/31) |
| `GateE_idx_070_tauNorm_4.980851` | `GateE` | `tau_norm=4.980850668729332` | **21.7%** (13/60) | 35.0% (7/20) | **88.71%** | 90.3% (28/31) |
| `GateE_idx_068_tauNorm_4.804149` | `GateE` | `tau_norm=4.804149246154528` | **23.3%** (14/60) | 35.0% (7/20) | **90.32%** | 93.5% (29/31) |
| `GateE_idx_065_tauNorm_4.742097` | `GateE` | `tau_norm=4.742096891540054` | **25.0%** (15/60) | 35.0% (7/20) | **91.94%** | 96.8% (30/31) |
| `GateE_idx_066_tauNorm_4.784443` | `GateE` | `tau_norm=4.784442741571521` | **25.0%** (15/60) | 35.0% (7/20) | **91.94%** | 96.8% (30/31) |
| `GateE_idx_027_tauNorm_3.273560` | `GateE` | `tau_norm=3.273560478312776` | **60.0%** (36/60) | 90.0% (18/20) | **95.16%** | 100.0% (31/31) |

### Key Takeaways from the Pareto Boundary:
1. **The Strict Zero-False-Positive Extreme:** `GateC3_tauA_8.0_tauB_18.0` and `GateC3_tauA_8.0_tauB_20.0` completely suppress all negative-control false positives ($0.0\%$) and capability-gap injections ($0.0\%$), but sacrifice recall, achieving only **`72.58%`** Macro Recall@8 (23/31 prompts covered).
2. **The Near-Feasible False-Positive Boundary:** `GateA_tau_8.0` achieves $FPR = 8.3\%$ (5 false positives out of 60, meeting the $\le 10\%$ ceiling) with Macro Recall@8 of **`83.87%`** (26/31 prompts covered, missing the $90.0\%$ target by exactly 2 prompts).
3. **The High-Recall Boundary:** `GateE_idx_068_tauNorm_4.804149` is the lowest-threshold configuration that achieves $\ge 90.0\%$ recall (**`90.32%`**, covering 29/31 prompts), but incurs an unacceptably high $FPR = 23.3\%$ (14 false positives out of 60).
4. **The Historical Baseline Comparison:** `Baseline_RawBM25_tau_9.0` yields **`91.94%`** recall but **`25.0%`** FPR (15 false positives), demonstrating that the Phase 1.5 failure mode persists on calibration data.

---
## 4. Partition Diagnostics & Telemetry
### 4.1. Ambiguous Intent Prompts (`CAL-111` through `CAL-117`, $N=7$)
Protocol v3 line 133 registers intent clarification and candidate retrieval for ambiguous prompts:
- In high-threshold configurations (e.g. `GateA_tau_10.0`), the gate abstains on 6/7 ambiguous prompts, avoiding misrouting.
- In balanced configurations (e.g. `GateA_tau_8.0`), the gate activates on 3/7 prompts (`CAL-111`, `CAL-114`, `CAL-116`), in each case placing documented acceptable candidate skills in the top-8 shortlist.

### 4.2. Context-Dependent Prompts (`CAL-118` through `CAL-120`, $N=3$)
Protocol v3 line 134 registers workspace state dependence telemetry:
- In `GateA_tau_8.0`, all 3 context-dependent prompts activate due to rich GSD terminology ('resume', 'roadmap', 'backlog parking lot'), retrieving `gsd-resume-work`, `gsd-progress`, `gsd-stats`, and `gsd-add-backlog`.
- This confirms that in static zero-context routing, lexical cues from GSD workflows strongly trigger BM25, demonstrating the necessity of live workspace environment inspection (`.planning/` presence) in Phase 2.

---
## 5. Methodological Conclusions & Next Steps
1. **Pre-Registration Integrity Upheld:** The benchmark runner faithfully reported `FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS` without post-hoc threshold tweaking or relaxation of constraints.
2. **Separation Limits of Raw Lexical Gates:** Pure BM25 score magnitude and linear query normalization cannot cleanly separate diffuse negative controls from required-skill prompts that use natural phrasing.
3. **Phase 1.7 Confirmation Gate Preserved:** Because no candidate was feasible, **Phase 1.7 confirmation is NOT authorized or executed**.
4. **Production Hook Guardrail:** `.agents/hooks.json` remains strictly disabled (`phase0-spike-hook.enabled = false`).
