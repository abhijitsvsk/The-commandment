# The Commandment: Phase 1.6 Gate Calibration Failure Diagnosis & Independent Methodological Audit (v2)

**Document ID:** `phase1_6_gate_failure_diagnosis_v2`  
**Date (UTC):** `2026-10-25T08:35:00+00:00`  
**Author:** Senior Principal Engineer and Methodological Auditor  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Calibration Directory:** [`commandment_phase1/phase1_6_gate_calibration`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration)  
**Governing Protocol:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Active Results Artifact:** [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json)  
**Active Pareto Artifact:** [`phase1_6_gate_calibration_pareto_frontier_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_pareto_frontier_v1.json)  
**Prior Diagnosis Artifact:** [`phase1_6_gate_failure_diagnosis_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_failure_diagnosis_v1.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## Revision History & v2 Consistency Audit Reconciliation

Version 2 supersedes Version 1 (`phase1_6_gate_failure_diagnosis_v1.md`) to resolve three narrative precision issues identified during the Phase 1.6 consistency audit. The underlying experimental results in `phase1_6_gate_calibration_results_v1.json` and the Pareto frontier remain completely unchanged and authoritative.

### Reconciled Items:
1. **Resolution of Narrative Coverage Discrepancy for `GateA_tau_8.0`:**
   - *Audit Finding:* Diagnosis v1 narrative stated that `GateA_tau_8.0` had 4 abstentions (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`) but reported required-skill coverage as 26/31. Since 31 total minus 4 abstentions equals 27 activations, a narrative reconciliation was required.
   - *Saved Evidence Verification:* In `phase1_6_gate_calibration_results_v1.json`, under `GateA_tau_8.0` -> `metrics` -> `required_skills`:
     - `covered_prompts: 27` (coverage rate: $27/31 = 87.0968\% \approx 87.10\%$)
     - `abstained_prompts: 4` (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`)
     - `macro_recall_at_8: 0.83871` ($26.0 / 31 = 83.8710\% \approx 83.87\%$)
   - *Root Cause of Discrepancy:* In diagnosis v1 narrative, the author accidentally substituted the **macro recall numerator ($26.0$ recall points)** in place of the **count of covered prompts ($27$)**. The Pareto table in report v1 and decision log v13 had recorded the correct figure ($27/31, 87.1\%$). All 27 activated prompts had at least one required skill hit in the top 8. No fifth abstention was omitted.
2. **Reconciliation of Exact BM25 Scores for Abstentions:**
   - In diagnosis v1 Section D, preliminary draft scores were quoted for the four abstentions. Version 2 updates these to the exact values stored in `results_v1.json`:
     - `CAL-41`: $S_{\text{meta}} = 5.3090$ (was misquoted as $6.4740$), $S_{\text{body}} = 15.6663$
     - `CAL-65`: $S_{\text{meta}} = 5.0760$ (was misquoted as $7.7876$), $S_{\text{body}} = 13.7450$
     - `CAL-70`: $S_{\text{meta}} = 2.5860$ (was misquoted as $7.7876$), $S_{\text{body}} = 8.8029$
     - `CAL-89`: $S_{\text{meta}} = 6.5347$ (was misquoted as $7.5097$), $S_{\text{body}} = 13.5309$
   - All four remain strictly below $\tau_{\text{meta}} = 8.0$, confirming the gate abstention finding.
3. **Reconciliation of Multi-Skill Ground Truth Target for `CAL-85`:**
   - In diagnosis v1 Section D, `CAL-85` target skills were colloquially described as `chrome-devtools` and `modern-web-guidance`. Version 2 cites the authoritative label in `phase1_6_calibration_labels_final_v1.jsonl`: `required_skills`: `['debug-optimize-lcp', 'modern-web-guidance']`.
   - In saved unconstrained RRF: `debug-optimize-lcp` achieved Rank 0 (Top 1). Other related DevTools skills (`memory-leak-debugging`, `a11y-debugging`, `chrome-devtools`, `troubleshooting`, `chrome-extensions`) filled the remaining slots, crowding out `modern-web-guidance`.

---

## A. Executive Conclusion

### 1. Independent Verification of Feasibility Failure
The reported experimental outcome:
```
FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS
```
is **independently verified and mathematically confirmed**.

Across all **314 pre-registered candidate configurations** evaluated under [Protocol v3](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md), **exactly zero (0) configurations** satisfied both pre-registered feasibility constraints simultaneously:
1. **Negative-Control False-Positive Rate Constraint:** $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ ($\le 6$ false positives out of 60 negative controls).
2. **Required-Skill End-to-End Macro Recall@8 Constraint:** $\text{Macro Recall@8} \ge 90.0\%$ across the 31 required-skill prompts.

### 2. Implementation Correctness Verdict
Implementation correctness of the calibration runner ([`run_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/run_phase1_6_gate_calibration_v1.py)), the test suite ([`test_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/test_phase1_6_gate_calibration_v1.py)), and the crosswalk specification ([`phase1_6_gate_calibration_implementation_crosswalk_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_implementation_crosswalk_v1.md)) is **fully verified**.

The calibration experiment executed strictly in compliance with Protocol v3 without runtime modification, data leakage, rounding distortions, or denominator corruption. The feasibility failure represents an intrinsic separation and retrieval capacity boundary of the evaluated lexical gate families when applied to natural developer prompts and realistic negative controls.

---

## B. Integrity and Protocol Compliance

### 1. Cryptographic Baseline Verification
All source, protocol, label, prompt, and execution artifacts registered in Manifest v15 ([`phase1_6_calibration_manifest_v15.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v15.json)) were verified against the physical disk files. Exact byte lengths and SHA-256 digests match without discrepancy:

| Registered Artifact | Disk Byte Length | SHA-256 Digest | Status |
|:---|:---:|:---:|:---:|
| [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md) | 16,182 | `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c` | **MATCH** |
| [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) | 23,867 | `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` | **MATCH** |
| [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) | 59,944 | `3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545` | **MATCH** |
| [`phase1_6_calibration_decision_log_v14.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v14.md) | 187,028 | `347cdb90610363e6def5a0cdfb38516ac2c80c8310b4fed2e6d4a2d2b67708f2` | **MATCH** |
| [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json) | 14,894,678 | `c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8` | **MATCH** |
| [`phase1_6_gate_calibration_pareto_frontier_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_pareto_frontier_v1.json) | 6,364 | `27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5` | **MATCH** |
| [`phase1_6_gate_calibration_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_report_v1.md) | 8,703 | `447074fded5c8bfa104d6f3d6bc79d174ee556c9a2f218053873a166266eab72` | **MATCH** |
| [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) | 1,077 | `14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae` | **MATCH** |

### 2. Pre-Registered Configuration Space Coverage
Protocol v3 specified an exact pre-registered grid of 314 candidate configurations across 9 families. The saved results file contains evaluations for every pre-registered candidate without omission or duplication:

| Family | Protocol v3 Grid Definition | Expected Count | Evaluated Count | Discrepancy |
|:---|:---|:---:|:---:|:---:|
| **Baseline** | Historical raw BM25 threshold $\tau = 9.0$ | 1 | 1 | 0 |
| **Gate A** | Metadata-only BM25 threshold $\tau_{\text{meta}} \in [6.0..15.0]$, step 1.0 | 10 | 10 | 0 |
| **Gate B** | Body-only BM25 threshold $\tau_{\text{body}} \in [12.0..26.0]$, step 2.0 | 8 | 8 | 0 |
| **Gate C1** | Top-1 strict index agreement ($S_B > 0 \land S_C > 0 \land d^*_B == d^*_C$) | 1 | 1 | 0 |
| **Gate C2** | Top-3 set intersection ($T_3(B) \cap T_3(C) \ne \emptyset$) | 1 | 1 | 0 |
| **Gate C3** | Dual conjunctive thresholds $\tau_A \in [6.0..15.0] \times \tau_B \in [12.0..26.0]$ | 80 | 80 | 0 |
| **Gate D1** | Score difference margin $\Delta = S_{\text{top1}} - S_{\text{top2}} \ge \delta$ | 50 | 50 | 0 |
| **Gate D2** | Score ratio margin $R = S_{\text{top1}} / S_{\text{top2}} \ge \rho$ | 40 | 40 | 0 |
| **Gate E** | Length-normalized thresholding $\tau_{\text{norm}} \in [0.0..12.0]$ | 123 | 123 | 0 |
| **Total** | | **314** | **314** | **0** |

---

## C. Independent Metric Audit

An independent audit script reconstructed all aggregate performance metrics directly from the raw `per_prompt_predictions` lists for all 314 candidates:

$$\text{FPR}_{\text{no\_skill}} = \frac{\sum_{i \in \mathcal{P}_{\text{no\_skill}}} \mathbb{I}(\text{gate\_active}_i \lor |\text{shortlist}_i| > 0)}{|\mathcal{P}_{\text{no\_skill}}|}, \quad |\mathcal{P}_{\text{no\_skill}}| = 60$$

$$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{required}}|} \sum_{i \in \mathcal{P}_{\text{required}}} \frac{|\mathcal{S}_i \cap \text{shortlist}_i[0..8]|}{|\mathcal{S}_i|}, \quad |\mathcal{P}_{\text{required}}| = 31$$

$$\text{Coverage Rate} = \frac{1}{|\mathcal{P}_{\text{required}}|} \sum_{i \in \mathcal{P}_{\text{required}}} \mathbb{I}(|\mathcal{S}_i \cap \text{shortlist}_i[0..8]| > 0), \quad |\mathcal{P}_{\text{required}}| = 31$$

$$\text{CapGap Injection Rate} = \frac{\sum_{i \in \mathcal{P}_{\text{cap\_gap}}} \mathbb{I}(\text{gate\_active}_i \lor |\text{shortlist}_i| > 0)}{|\mathcal{P}_{\text{cap\_gap}}|}, \quad |\mathcal{P}_{\text{cap\_gap}}| = 20$$

### Reconciliation Results:
- **Configurations Audited:** 314 / 314
- **Discrepancies in False-Positive Rate:** 0
- **Discrepancies in Macro Recall@8:** 0
- **Discrepancies in Coverage Rate:** 0
- **Discrepancies in Capability-Gap Injection Rate:** 0
- **Discrepancies in Ambiguous/Context Partition Counts:** 0
- **Independent Feasible Count:** **0 / 314**

---

## D. Required-Skill Failure Analysis

The 31 required-skill prompts consist of **21 single-skill prompts** and **10 multi-skill prompts**. Analysis reveals two distinct mechanisms: **Retrieval-Ranking Failures** and **Gate-Induced Abstentions**.

```mermaid
flowchart TD
    ReqPrompts["31 Required-Skill Prompts"]
    Single["21 Single-Skill Prompts"]
    Multi["10 Multi-Skill Prompts"]
    ReqPrompts --> Single
    ReqPrompts --> Multi
    
    Single --> SinglePerf["Unconstrained RRF: 21/21 (100.0% Recall)"]
    Multi --> MultiPerf["Unconstrained RRF: 7/10 Full Recall, 3/10 Partial Recall"]
    
    MultiPerf --> Failures["Ranking Failures (3 prompts):<br/>CAL-83: gsd-code-review-fix omitted<br/>CAL-85: modern-web-guidance omitted<br/>CAL-89: reverse-engineer-anything omitted"]
    
    Gate["Gate Threshold Activation (GateA_tau_8.0)"]
    SinglePerf --> GateFilter1["4 Prompts Abstain:<br/>CAL-41, CAL-65, CAL-70, CAL-89"]
    GateFilter1 --> FinalRecall["Covered Prompts: 27/31 (87.10% Coverage)<br/>Achieved Macro Recall: 26.0/31 = 83.87%"]
```

### 1. Retrieval-Ranking Failures (The Theoretical Recall Ceiling)
When the gate is bypassed (gate forced active, unconstrained Canonical RRF $k=60$ over top 8 slots):
- **Single-Skill Prompts ($N=21$):** Exactly **21 / 21 achieve 100.0% Recall@8**.
- **Multi-Skill Prompts ($N=10$):** Exactly **7 / 10 achieve 100.0% Recall@8**. Exactly **3 prompts** suffer partial recall because the second required skill is crowded out of the top 8 slots:
  1. [`CAL-83`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L83) (*Target Skills:* `gsd-code-review`, `gsd-code-review-fix`):
     - Prompt: *"Audit the changes in this phase branch for security vulnerabilities, race conditions, and error handling bugs, then automatically create atomic fixes for any discovered issues."*
     - Saved Shortlist: `['gsd-quick', 'gsd-undo', 'gsd-code-review', 'gsd-intel', 'gsd-pr-branch', 'memory-leak-debugging', 'modern-web-guidance', 'gsd-forensics']`
     - Mechanism: `gsd-code-review` is at Rank 2. GSD workflow skills and unrelated debugging skills push `gsd-code-review-fix` to Rank 9+. Per-prompt recall = 0.50 (1/2).
  2. [`CAL-85`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L85) (*Target Skills:* `debug-optimize-lcp`, `modern-web-guidance`):
     - Prompt: *"Diagnose why our web application page transition animation causes layout thrashing and high INP in Chrome, and recommend modern CSS view-transition patterns to fix it."*
     - Saved Shortlist: `['debug-optimize-lcp', 'memory-leak-debugging', 'a11y-debugging', 'gsd-forensics', 'gsd-health', 'chrome-devtools', 'troubleshooting', 'chrome-extensions']`
     - Mechanism: `debug-optimize-lcp` is at Rank 0 (Top 1). Other Chrome DevTools sub-skills (`memory-leak-debugging`, `a11y-debugging`, `chrome-devtools`, `troubleshooting`, `chrome-extensions`) saturate the shortlist, crowding out `modern-web-guidance`. Per-prompt recall = 0.50 (1/2).
  3. [`CAL-89`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L89) (*Target Skills:* `reverse-engineer-anything`, `gcloud`):
     - Prompt: *"Inspect the compiled symbols in this stripped Linux ELF binary to find hardcoded Cloud Storage bucket names, and use the Google Cloud CLI to inspect their IAM policies."*
     - Saved Shortlist: `['gcloud', 'gsd-ship', 'run-workflow', 'gsd-verify-work', 'retrieving-developer-knowledge', 'gsheets', 'gsd-intel', 'modern-web-guidance']`
     - Mechanism: `gcloud` is at Rank 0 (Top 1). Cloud, workflow, and spreadsheet tools crowd out `reverse-engineer-anything`. Per-prompt recall = 0.50 (1/2).

**Conclusion on Retrieval:** The unconstrained RRF $k=60$ ranking engine achieves a maximum theoretical macro recall ceiling of:
$$\text{Macro Recall}_{\text{max}} = \frac{21 \times 1.0 + 7 \times 1.0 + 3 \times 0.5}{31} = \frac{29.5}{31} = 95.1613\%$$
Ranking failure alone does not violate the $\ge 90.0\%$ constraint ($95.16\% \ge 90.0\%$).

### 2. Gate-Induced Abstentions (The Feasibility Bottleneck)
When gate thresholds are tightened to suppress negative controls, the gate suppresses valid required-skill prompts that lack explicit skill trigger words.

In `GateA_tau_8.0` ($\tau_{\text{meta}} = 8.0$), the gate **abstains on 4 required-skill prompts**:
1. [`CAL-41`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L41) (*Target:* `modern-web-guidance`):
   - Prompt: *"Create an accessible CSS-only tooltip with arrow pointer and hover/focus transitions."*
   - Stored Scores: $S_{\text{meta}} = 5.3090 < 8.0$, $S_{\text{body}} = 15.6663 \implies$ **ABSTAINED** (Recall = 0.0).
2. [`CAL-65`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L65) (*Target:* `chrome-devtools`):
   - Prompt: *"Inspect the live DOM tree in our headless browser test to verify that the modal dialog element receives focus on open."*
   - Stored Scores: $S_{\text{meta}} = 5.0760 < 8.0$, $S_{\text{body}} = 13.7450 \implies$ **ABSTAINED** (Recall = 0.0).
3. [`CAL-70`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L70) (*Target:* `reverse-engineer-anything`):
   - Prompt: *"Disassemble the target binary's main entry point and list all imported dynamic library dependencies."*
   - Stored Scores: $S_{\text{meta}} = 2.5860 < 8.0$, $S_{\text{body}} = 8.8029 \implies$ **ABSTAINED** (Recall = 0.0).
4. [`CAL-89`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L89) (*Target:* `reverse-engineer-anything`, `gcloud`):
   - Prompt: *"Inspect the compiled symbols in this stripped Linux ELF binary to find hardcoded Cloud Storage bucket names, and use the Google Cloud CLI to inspect their IAM policies."*
   - Stored Scores: $S_{\text{meta}} = 6.5347 < 8.0$, $S_{\text{body}} = 13.5309 \implies$ **ABSTAINED** (Recall = 0.0).

**Coverage and Recall Reconciliation:**
- Total required prompts: $31$.
- Abstained prompts: $4$ (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`).
- **Covered prompts:** $31 - 4 = \mathbf{27}$ (**Coverage Rate:** $27 / 31 = \mathbf{87.10\%}$).
- Recall contributions across the 27 covered prompts:
  - 18 single-skill prompts with full recall: $18 \times 1.0 = 18.0$
  - 7 multi-skill prompts with full recall: $7 \times 1.0 = 7.0$
  - 2 multi-skill prompts with partial recall (`CAL-83`, `CAL-85`): $2 \times 0.5 = 1.0$
  - 4 abstained prompts (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`): $4 \times 0.0 = 0.0$
  - **Total Recall Numerator:** $18.0 + 7.0 + 1.0 + 0.0 = \mathbf{26.0}$ points.
- **Achieved Macro Recall@8:**
$$\text{Macro Recall} = \frac{26.0}{31} = \mathbf{83.8710\%} < 90.0\%$$

---

## E. Negative-Control False-Positive Analysis

The 60 negative controls (`CAL-01` to `CAL-60`) describe general programming tasks requiring no Antigravity skills.

### 1. Empirical FP Counts Across Target Configurations

| Configuration | Tested Threshold(s) | Negative Control FPs | Achieved FPR | Target Met ($\le 10\%$)? |
|:---|:---|:---:|:---:|:---:|
| **GateA_tau_8.0** | $\tau_{\text{meta}} = 8.0$ | **5 / 60** (`CAL-03`, `CAL-17`, `CAL-24`, `CAL-38`, `CAL-45`) | **8.33%** | **YES** |
| **GateA_tau_9.0** | $\tau_{\text{meta}} = 9.0$ | **2 / 60** (`CAL-17`, `CAL-38`) | **3.33%** | **YES** |
| **GateC3_tauA_8.0_tauB_12.0** | $\tau_{\text{meta}}=8.0 \land \tau_{\text{body}}=12.0$ | **3 / 60** (`CAL-17`, `CAL-24`, `CAL-38`) | **5.00%** | **YES** |
| **GateE_idx_068_tauNorm_4.804149** | $\tau_{\text{norm}} = 4.804149$ | **14 / 60** (`CAL-04`, `07`, `14`, `16`, `17`, `20`, `23`, `24`, `27`, `37`, `38`, `44`, `55`, `58`) | **23.33%** | **NO** |

### 2. Forensic Analysis of Persistent False Positives
- **`CAL-17`** (*"Write a Python script using the ast module to statically inspect code files and list all function definitions."*): $S_{\text{meta}} = 10.7249$, $S_{\text{body}} = 17.7584$. High unigram weights on `script`, `inspect`, `code`, `files`, and `definitions` collide with `run-workflow` and `gsd-intel`.
- **`CAL-38`** (*"How do browser service worker fetch event handlers intercept network requests and manage CacheStorage?"*): $S_{\text{meta}} = 10.3857$, $S_{\text{body}} = 14.8011$. Direct collision with `chrome-extensions` documentation mentioning `service worker (in browser context)` and `network requests`.
- **`CAL-24`** (*"Write an awk script to aggregate web server access logs by client IP and calculate 95th percentile response times."*): $S_{\text{meta}} = 8.2976$, $S_{\text{body}} = 15.7243$. Collides with `run-workflow` and `google-cloud-recipe-auth`.
- **`CAL-03`** (*"Implement a thread-safe bounded blocking queue in Go using sync.Cond and channels for background worker automation."*): $S_{\text{meta}} = 8.3556$, $S_{\text{body}} = 9.9194$. Collides directly on the title token `automation`.
- **`CAL-45`** (*"Explain how the Raft algorithm achieves safe log compaction using snapshots without blocking client requests."*): $S_{\text{meta}} = 8.1002$, $S_{\text{body}} = 11.0557$. Collides on `snapshots` and `log compaction` with `gsd-undo` and `gcloud`.

---

## F. Capability-Gap Injection Analysis

The 20 capability-gap prompts (`CAL-91` through `CAL-110`) request external technologies absent from the Antigravity skill catalog.

### 1. Injection Rates Across Target Configurations

| Configuration | Injected Prompts / 20 | Injection Rate | Primary Injected Skills |
|:---|:---:|:---:|:---|
| **GateA_tau_8.0** | 3 / 20 (`CAL-93`, `CAL-101`, `CAL-109`) | **15.00%** | `chrome-extensions`, `retrieving-developer-knowledge`, `gcloud` |
| **GateA_tau_9.0** | 3 / 20 (`CAL-93`, `CAL-101`, `CAL-109`) | **15.00%** | `chrome-extensions`, `retrieving-developer-knowledge`, `gcloud` |
| **GateC3_tauA_8.0_tauB_12.0** | 1 / 20 (`CAL-101`) | **5.00%** | `retrieving-developer-knowledge`, `debug-optimize-lcp` |
| **GateE_idx_068_tauNorm_4.804149** | 7 / 20 (`CAL-92`, `CAL-95`, `CAL-97`, `CAL-98`, `CAL-101`, `CAL-102`, `CAL-107`) | **35.00%** | `gcloud`, `retrieving-developer-knowledge`, `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth` |

### 2. Recurrent Cross-Domain Lexical Collisions
Generic cloud terminology (`deploy`, `CLI`, `cluster`, `cloud`, `infrastructure`, `credentials`, `API`) in third-party prompts triggers Google Cloud skills:
- **`CAL-92` (AWS CDK):** Injects `finding-google-skills`, `google-cloud-recipe-onboarding`, `gcloud`.
- **`CAL-95` (Snowflake SQL / S3):** Injects `gcloud`, `retrieving-developer-knowledge`.
- **`CAL-98` (Azure Bicep):** Injects `google-cloud-recipe-onboarding`, `gcloud`.
- **`CAL-102` (Azure AKS Kubernetes):** Injects `google-antigravity-sdk`, `google-cloud-recipe-auth`.
- **`CAL-107` (Terraform Cloud API):** Injects `gcloud`, `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth`.

---

## G. Pareto Frontier Diagnosis

The non-dominated Pareto frontier computed across all 314 evaluations contains **exactly 13 configurations** and is verified strictly non-dominated across all 4 objective dimensions.

### Complete Non-Dominated Pareto Frontier Table

| Configuration ID | Family | Governing Parameters | Macro Recall@8 | Negative-Control FPR | Coverage Rate | CapGap Injection Rate | Feasible? |
|:---|:---:|:---|:---:|:---:|:---:|:---:|:---:|
| `GateC3_tauA_8.0_tauB_18.0` | GateC3 | $\tau_A=8.0, \tau_B=18.0$ | 72.58% | **0.00%** (0/60) | 74.19% (23/31) | **0.00%** (0/20) | No |
| `GateC3_tauA_8.0_tauB_20.0` | GateC3 | $\tau_A=8.0, \tau_B=20.0$ | 72.58% | **0.00%** (0/60) | 74.19% (23/31) | **0.00%** (0/20) | No |
| `GateC3_tauA_8.0_tauB_16.0` | GateC3 | $\tau_A=8.0, \tau_B=16.0$ | 75.81% | **1.67%** (1/60) | 77.42% (24/31) | **0.00%** (0/20) | No |
| `GateA_tau_9.0` | GateA | $\tau_{\text{meta}}=9.0$ | 79.03% | **3.33%** (2/60) | 80.65% (25/31) | 15.00% (3/20) | No |
| `GateC3_tauA_8.0_tauB_14.0` | GateC3 | $\tau_A=8.0, \tau_B=14.0$ | 79.03% | **5.00%** (3/60) | 80.65% (25/31) | **0.00%** (0/20) | No |
| `GateC3_tauA_8.0_tauB_12.0` | GateC3 | $\tau_A=8.0, \tau_B=12.0$ | 80.65% | **5.00%** (3/60) | 83.87% (26/31) | **5.00%** (1/20) | No |
| `GateA_tau_8.0` | GateA | $\tau_{\text{meta}}=8.0$ | **83.87%** | **8.33%** (5/60) | **87.10%** (27/31) | 15.00% (3/20) | No |
| `GateE_idx_075_tauNorm_5.248729` | GateE | $\tau_{\text{norm}}=5.248729$ | 85.48% | 20.00% (12/60) | 87.10% (27/31) | 25.00% (5/20) | No |
| `GateE_idx_070_tauNorm_4.980851` | GateE | $\tau_{\text{norm}}=4.980851$ | 88.71% | 21.67% (13/60) | 90.32% (28/31) | 35.00% (7/20) | No |
| `GateE_idx_068_tauNorm_4.804149` | GateE | $\tau_{\text{norm}}=4.804149$ | **90.32%** | **23.33%** (14/60) | 93.55% (29/31) | 35.00% (7/20) | No |
| `GateE_idx_065_tauNorm_4.742097` | GateE | $\tau_{\text{norm}}=4.742097$ | 91.94% | 25.00% (15/60) | 96.77% (30/31) | 35.00% (7/20) | No |
| `GateE_idx_066_tauNorm_4.784443` | GateE | $\tau_{\text{norm}}=4.784443$ | 91.94% | 25.00% (15/60) | 96.77% (30/31) | 35.00% (7/20) | No |
| `GateE_idx_027_tauNorm_3.273560` | GateE | $\tau_{\text{norm}}=3.273560$ | 95.16% | 60.00% (36/60) | 100.00% (31/31) | 90.00% (18/20) | No |

---

## H. Root-Cause Findings

### Finding 1: Protocol Compliance and Code Execution Integrity
- **Classification:** **Confirmed implementation correctness** (Zero implementation defects).
- **Evidence:** Code audit of [`run_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/run_phase1_6_gate_calibration_v1.py) and zero discrepancies across all 314 candidate evaluations.
- **Impact:** Eliminates software bugs or metric calculation flaws as causes of failure.
- **Confidence:** **Highest (100%)**.

### Finding 2: Unigram BM25 Score Overlap and Separation Boundary
- **Classification:** **Strongly supported gate-separation limitation**.
- **Evidence:** Required-skill prompts lacking title keywords (`CAL-41`: $S_{\text{meta}} = 5.31$, `CAL-65`: $S_{\text{meta}} = 5.08$, `CAL-70`: $S_{\text{meta}} = 2.59$, `CAL-89`: $S_{\text{meta}} = 6.53$) score substantially lower than negative-control prompts containing common programming verbs (`CAL-17`: $S_{\text{meta}} = 10.72$, `CAL-38`: $S_{\text{meta}} = 10.39$).
- **Impact:** Any scalar threshold on unigram BM25 that admits `CAL-41`, `CAL-65`, and `CAL-70` will inevitably admit `CAL-17`, `CAL-38`, and numerous other negative controls, forcing $FPR > 20\%$.
- **Confidence:** **High**.

### Finding 3: Multi-Skill Retrieval Competition under Canonical RRF
- **Classification:** **Strongly supported retrieval or lexical limitation**.
- **Evidence:** In multi-skill prompts (`CAL-83`, `CAL-85`, `CAL-89`), unconstrained RRF $k=60$ excludes the second required skill from the top 8 slots due to crowding by related sub-skills.
- **Impact:** Imposes an unconstrained recall ceiling of $95.16\%$, leaving an error margin of at most one single-skill prompt failure for gate thresholding.
- **Confidence:** **High**.

### Finding 4: Cross-Platform Lexical Collision on Cloud Infrastructure
- **Classification:** **Strongly supported lexical limitation**.
- **Evidence:** Capability gaps `CAL-92` (AWS), `CAL-95` (Snowflake), `CAL-98` (Azure Bicep), and `CAL-107` (Terraform) activate and rank `gcloud` and `retrieving-developer-knowledge`.
- **Impact:** Causes unrequested skill injection rates up to $35.0\%$ on configurations with recall $\ge 90\%$.
- **Confidence:** **High**.

### Finding 5: Score Margin Gating (Gates D1 & D2) Ineffectiveness
- **Classification:** **Strongly supported gate-separation limitation**.
- **Evidence:** Gates D1 (difference margin) and D2 (ratio margin) are completely absent from the Pareto frontier. When a negative control collides with a single skill (e.g. `automation` in `CAL-03`), the top score dominates the runner-up score, defeating margin gates.
- **Impact:** Score margins fail to separate confident false positives from true positives.
- **Confidence:** **High**.

---

## I. Open Questions

1. Can exact-phrase, entity-aware, or query-intent features separate negative controls from required requests without neural models?
2. Would skill deduplication or category diversity pooling in RRF eliminate multi-skill crowding?
3. Does negative provider lexical conditioning (e.g. penalizing AWS/Azure terms for GCP skills) resolve cloud capability gap injections?

---

## J. Decision Boundary

The observed feasibility failure is not due to an implementation defect, a data labeling error, or a protocol ambiguity. It is caused by the **intrinsic mathematical inability of linear scalar thresholds on unigram BM25 score accumulation** to achieve $\text{FPR} \le 10.0\%$ while retaining $\text{Macro Recall} \ge 90.0\%$ across natural developer queries.

Parameter grid sweeps on the existing gate families are exhausted. The project must proceed to an architectural investigation for Phase 2 while maintaining `phase0-spike-hook.enabled = false`.

---

## K. Execution Safety Confirmations

1. **Zero New Executions:** No BM25 scoring, RRF ranking, threshold sweeps, or benchmark prediction passes were executed during this diagnostic audit.
2. **Frozen Baselines Intact:** Prompts ([`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl)) and labels ([`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl)) are cryptographically unaltered.
3. **Confirmation Data Untouched:** Phase 1.5 and Phase 1.7 confirmation suites were not accessed or executed.
4. **Production Hook Disabled:** `.agents/hooks.json` remains strictly configured with `phase0-spike-hook.enabled = false`.
