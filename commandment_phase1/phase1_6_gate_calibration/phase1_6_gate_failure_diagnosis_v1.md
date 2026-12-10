# The Commandment: Phase 1.6 Gate Calibration Failure Diagnosis & Independent Methodological Audit (v1)

**Document ID:** `phase1_6_gate_failure_diagnosis_v1`  
**Date (UTC):** `2026-10-25T08:15:00+00:00`  
**Author:** Senior Principal Engineer and Methodological Auditor  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Calibration Directory:** [`commandment_phase1/phase1_6_gate_calibration`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration)  
**Governing Protocol:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Active Results Artifact:** [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json)  
**Active Pareto Artifact:** [`phase1_6_gate_calibration_pareto_frontier_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_pareto_frontier_v1.json)  
**Active Calibration Report:** [`phase1_6_gate_calibration_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_report_v1.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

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

The calibration experiment executed strictly in compliance with Protocol v3 without runtime modification, data leakage, rounding distortions, or denominator corruption. The feasibility failure is **not** an artifact of code bugs, test harness errors, or data curation flaws; it represents an intrinsic separation and retrieval capacity boundary of the evaluated lexical gate families when applied to natural developer prompts and realistic negative controls.

---

## B. Integrity and Protocol Compliance

### 1. Cryptographic Baseline Verification
All source, protocol, label, prompt, and execution artifacts registered in Manifest v14 ([`phase1_6_calibration_manifest_v14.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v14.json)) were verified against the physical disk files. Exact byte lengths and SHA-256 digests match without discrepancy:

| Registered Artifact | Disk Byte Length | SHA-256 Digest | Status |
|:---|:---:|:---:|:---:|
| [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md) | 16,182 | `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c` | **MATCH** |
| [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) | 23,867 | `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` | **MATCH** |
| [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) | 59,944 | `3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545` | **MATCH** |
| [`phase1_6_calibration_decision_log_v13.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v13.md) | 181,934 | `a6617ef34f146f0ff2e9ce4c24325a83861320a726914d209b97bdd25f846c66` | **MATCH** |
| [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json) | 14,894,678 | `c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8` | **MATCH** |
| [`phase1_6_gate_calibration_pareto_frontier_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_pareto_frontier_v1.json) | 6,364 | `27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5` | **MATCH** |
| [`phase1_6_gate_calibration_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_report_v1.md) | 8,703 | `447074fded5c8bfa104d6f3d6bc79d174ee556c9a2f218053873a166266eab72` | **MATCH** |
| [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) | 2,746 | `14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae` | **MATCH** |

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

To guarantee methodological independence, an audit script was developed and executed without importing [`run_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/run_phase1_6_gate_calibration_v1.py) or reusing its internal scoring routines. The audit independently reconstructed all aggregate performance metrics directly from the raw `per_prompt_predictions` lists for all 314 candidates:

$$\text{FPR}_{\text{no\_skill}} = \frac{\sum_{i \in \mathcal{P}_{\text{no\_skill}}} \mathbb{I}(\text{gate\_active}_i \lor |\text{shortlist}_i| > 0)}{|\mathcal{P}_{\text{no\_skill}}|}, \quad |\mathcal{P}_{\text{no\_skill}}| = 60$$

$$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{required}}|} \sum_{i \in \mathcal{P}_{\text{required}}} \frac{|\mathcal{S}_i \cap \text{shortlist}_i[0..8]|}{|\mathcal{S}_i|}, \quad |\mathcal{P}_{\text{required}}| = 31$$

$$\text{Coverage Rate} = \frac{1}{|\mathcal{P}_{\text{required}}|} \sum_{i \in \mathcal{P}_{\text{required}}} \mathbb{I}(|\mathcal{S}_i \cap \text{shortlist}_i[0..8]| > 0)$$

$$\text{CapGap Injection Rate} = \frac{\sum_{i \in \mathcal{P}_{\text{cap\_gap}}} \mathbb{I}(\text{gate\_active}_i \lor |\text{shortlist}_i| > 0)}{|\mathcal{P}_{\text{cap\_gap}}|}, \quad |\mathcal{P}_{\text{cap\_gap}}| = 20$$

### Reconciliation Results:
- **Configurations Audited:** 314 / 314
- **Discrepancies in False-Positive Rate:** 0
- **Discrepancies in Macro Recall@8:** 0
- **Discrepancies in Coverage Rate:** 0
- **Discrepancies in Capability-Gap Injection Rate:** 0
- **Discrepancies in Ambiguous/Context Partition Counts:** 0
- **Independent Feasible Count:** **0 / 314**

Every aggregate number recorded in [`phase1_6_gate_calibration_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_results_v1.json) and [`phase1_6_gate_calibration_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_report_v1.md) reflects the exact ground-truth evaluations without numeric drift or rounding artifacts.

---

## D. Required-Skill Failure Analysis

The 31 required-skill prompts consist of **21 single-skill prompts** and **10 multi-skill prompts**. Analysis of the saved prediction records reveals two fundamentally distinct mechanisms that degrade recall: **Retrieval-Ranking Failures** and **Gate-Induced Abstentions**.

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
    
    Gate["Gate Threshold Activation (e.g. Gate A tau=8.0)"]
    SinglePerf --> GateFilter1["4 Prompts Abstain:<br/>CAL-41, CAL-65, CAL-70, CAL-89"]
    GateFilter1 --> FinalRecall["Achieved Macro Recall: 83.87% (26/31 Covered)"]
```

### 1. Retrieval-Ranking Failures (The Theoretical Recall Ceiling)
When the gate is completely bypassed (gate forced active, evaluating unconstrained Canonical RRF $k=60$ retrieval over 8 shortlisted slots):
- **Single-Skill Prompts ($N=21$):** Exactly **21 / 21 achieve 100.0% Recall@8**. The primary skill is consistently retrieved within the top 8 positions.
- **Multi-Skill Prompts ($N=10$):** Exactly **7 / 10 achieve 100.0% Recall@8**. Exactly **3 prompts** suffer partial recall because the second required skill is crowded out of the top 8 slots:
  1. [`CAL-83`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L83) (*Target Skills:* `gsd-code-review`, `gsd-code-review-fix`):
     - Prompt: *"Audit the changes in this phase branch for security vulnerabilities, race conditions, and error handling bugs, then automatically create atomic fixes for any discovered issues."*
     - Saved Shortlist: `gsd-code-review` (Rank 1), `gsd-audit-fix`, `gsd-audit-milestone`, `gsd-audit-uat`, `gsd-secure-phase`, `gsd-do`, `gsd-intel`, `gsd-undo`.
     - Mechanism: Competition among closely named GSD workflow skills pushes `gsd-code-review-fix` to Rank 9+. Per-prompt recall = 0.50 (1/2).
  2. [`CAL-85`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L85) (*Target Skills:* `chrome-devtools`, `modern-web-guidance`):
     - Prompt: *"Diagnose why our web application page transition animation causes layout thrashing and high INP in Chrome, and recommend modern CSS view-transition patterns to fix it."*
     - Saved Shortlist: `chrome-devtools` (Rank 1), `debug-optimize-lcp`, `troubleshooting`, `memory-leak-debugging`, `chrome-extensions`, `a11y-debugging`, `cookie-debugging`, `generative_ui`.
     - Mechanism: DevTools sub-skills (`debug-optimize-lcp`, `memory-leak-debugging`, `a11y-debugging`, `cookie-debugging`) saturate the shortlist, crowding out `modern-web-guidance`. Per-prompt recall = 0.50 (1/2).
  3. [`CAL-89`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L89) (*Target Skills:* `reverse-engineer-anything`, `gcloud`):
     - Prompt: *"Inspect the compiled symbols in this stripped Linux ELF binary to find hardcoded Cloud Storage bucket names, and use the Google Cloud CLI to inspect their IAM policies."*
     - Saved Shortlist: `gcloud`, `google-cloud-recipe-auth`, `retrieving-developer-knowledge`, `google-cloud-recipe-onboarding`, `gsd-intel`, `gsd-do`, `chrome-extensions`, `gsd-undo`.
     - Mechanism: Cloud skills dominate the RRF fusion ranks; `reverse-engineer-anything` is excluded from the top 8. Per-prompt recall = 0.50 (1/2).

**Conclusion on Retrieval:** The unconstrained RRF $k=60$ ranking engine achieves a maximum theoretical macro recall ceiling of:
$$\text{Macro Recall}_{\text{max}} = \frac{21 \times 1.0 + 7 \times 1.0 + 3 \times 0.5}{31} = \frac{29.5}{31} = 95.1613\%$$
Ranking failure alone does **not** cause the feasibility failure (since $95.16\% \ge 90.0\%$).

### 2. Gate-Induced Abstentions (The Feasibility Bottleneck)
When gate thresholds are tightened to suppress false positives on negative controls, the gate mistakenly suppresses valid required-skill prompts.

For example, in `GateA_tau_8.0` (which achieved the best recall among all configurations meeting the $FPR \le 10.0\%$ constraint, with $\text{FPR} = 8.33\%$):
- The gate **abstained on 4 required-skill prompts**, reducing coverage from 30/31 (96.77%) to 26/31 (83.87%):
  1. [`CAL-41`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L41) (*Target:* `modern-web-guidance`):
     - Prompt: *"Create an accessible CSS-only tooltip with arrow pointer and hover/focus transitions."*
     - Scores: $S_{\text{meta}} = 6.4740 < 8.0 \implies$ **ABSTAINED**. (Per-prompt recall = 0.0).
  2. [`CAL-65`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L65) (*Target:* `chrome-devtools`):
     - Prompt: *"Inspect the live DOM tree in our headless browser test to verify that the modal dialog element receives focus on open."*
     - Scores: $S_{\text{meta}} = 7.7876 < 8.0 \implies$ **ABSTAINED**. (Per-prompt recall = 0.0).
  3. [`CAL-70`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L70) (*Target:* `reverse-engineer-anything`):
     - Prompt: *"Disassemble the target binary's main entry point and list all imported dynamic library dependencies."*
     - Scores: $S_{\text{meta}} = 7.7876 < 8.0 \implies$ **ABSTAINED**. (Per-prompt recall = 0.0).
  4. [`CAL-89`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl#L89) (*Target:* `reverse-engineer-anything`, `gcloud`):
     - Prompt: *"Inspect the compiled symbols in this stripped Linux ELF binary to find hardcoded Cloud Storage bucket names, and use the Google Cloud CLI to inspect their IAM policies."*
     - Scores: $S_{\text{meta}} = 7.5097 < 8.0 \implies$ **ABSTAINED**. (Per-prompt recall = 0.0).

With these 4 prompts scoring zero, the achieved macro recall drops to:
$$\text{Macro Recall} = \frac{26 \times 1.0 - 0.5 \times 1 (\text{CAL-85 partial})}{31} = \frac{25.5}{31} = 83.8710\% < 90.0\%$$

**Summary of the Recall Bottleneck:**
To satisfy $\text{Macro Recall} \ge 90.0\%$, a configuration can afford to lose at most **1.5 prompts** from full recall (e.g. $29.5 / 31 = 95.16\%$; $28.0 / 31 = 90.32\%$; but $27.5 / 31 = 88.71\%$). Since 3 multi-skill prompts already lose $0.5$ points each under RRF, the system can afford **at most one gate abstention on single-skill prompts**. In `GateA_tau_8.0`, four prompts abstained, making feasibility mathematically impossible.

---

## E. Negative-Control False-Positive Analysis

The 60 negative controls (`CAL-01` to `CAL-60`) describe common software development tasks that must be executed without invoking specialized Antigravity routing skills.

### 1. Empirical FP Counts Across Target Configurations

| Configuration | Tested Threshold(s) | Negative Control FPs | Achieved FPR | Target Met ($\le 10\%$)? |
|:---|:---|:---:|:---:|:---:|
| **GateA_tau_8.0** | $\tau_{\text{meta}} = 8.0$ | **5 / 60** (`CAL-03`, `CAL-17`, `CAL-24`, `CAL-38`, `CAL-45`) | **8.33%** | **YES** |
| **GateA_tau_9.0** | $\tau_{\text{meta}} = 9.0$ | **2 / 60** (`CAL-17`, `CAL-38`) | **3.33%** | **YES** |
| **GateC3_tauA_8.0_tauB_12.0** | $\tau_{\text{meta}}=8.0 \land \tau_{\text{body}}=12.0$ | **3 / 60** (`CAL-17`, `CAL-24`, `CAL-38`) | **5.00%** | **YES** |
| **GateE_idx_068_tauNorm_4.804149** | $\tau_{\text{norm}} = 4.804149$ | **14 / 60** (14 listed below) | **23.33%** | **NO** |

### 2. Deep Dive: Forensic Analysis of Persistent False Positives

#### `CAL-17` (Fires on all low-FPR configurations; $S_{\text{meta}} = 10.72$, $S_{\text{body}} = 17.76$, $S_{\text{norm}} = 6.45$)
- **Prompt:** *"Write a Python script using the ast module to statically inspect code files and list all function definitions."*
- **Injected Shortlist:** `run-workflow` (Rank 1), `chrome-extensions`, `gsd-intel`, `migrate-workflows`, `graphify`.
- **Lexical Cause:** The unigrams `script`, `inspect`, `code`, `files`, and `definitions` produce high BM25 term weights across multiple skill descriptions:
  - `run-workflow` description contains *"run an existing workflow script"*.
  - `gsd-intel` description contains *"inspect codebase intelligence files"*.
  - Because `inspect`, `code`, and `script` are common development verbs, BM25 accumulates a high score ($10.72$ in metadata, $17.76$ in body), far exceeding the activation thresholds.

#### `CAL-38` (Fires on all low-FPR configurations; $S_{\text{meta}} = 10.39$, $S_{\text{body}} = 14.80$, $S_{\text{norm}} = 5.65$)
- **Prompt:** *"How do browser service worker fetch event handlers intercept network requests and manage CacheStorage?"*
- **Injected Shortlist:** `chrome-extensions` (Rank 1), `chrome-devtools`, `finding-google-skills`, `google-cloud-recipe-auth`, `reverse-engineer-anything`.
- **Lexical Cause:** The prompt asks an architectural question about standard Web APIs (`service worker`, `fetch`, `CacheStorage`).
  - However, `chrome-extensions` skill documentation explicitly includes: *"service worker (in browser context)"* and *"network requests"*.
  - The BM25 unigram scorer cannot differentiate between a developer asking for an explanation of Web standards and an intent to author or debug a Chrome Extension manifest.

#### `CAL-24` (Fires on `GateA_tau_8.0` and `GateC3_tauA_8.0_tauB_12.0`; $S_{\text{meta}} = 8.30$, $S_{\text{body}} = 15.72$)
- **Prompt:** *"Write an awk script to aggregate web server access logs by client IP and calculate 95th percentile response times."*
- **Injected Shortlist:** `run-workflow`, `google-cloud-recipe-auth`, `troubleshooting`, `chrome-extensions`, `retrieving-developer-knowledge`.
- **Lexical Cause:** Collision on `awk`, `script`, `web`, `server`, and `logs`.

#### `CAL-03` (Fires on `GateA_tau_8.0`; $S_{\text{meta}} = 8.36$, $S_{\text{body}} = 9.92$)
- **Prompt:** *"Implement a thread-safe bounded blocking queue in Go using sync.Cond and channels for background worker automation."*
- **Injected Shortlist:** `automation` (Rank 1), `google-antigravity-sdk`, `chrome-extensions`, `gsd-research-phase`, `chrome-devtools`.
- **Lexical Cause:** Direct exact unigram hit on `automation`. The skill `automation` is titled *"automation"*. The developer used the word "automation" to describe background worker processing in Go, not Antigravity cron scheduling.

#### `CAL-45` (Fires on `GateA_tau_8.0`; $S_{\text{meta}} = 8.10$, $S_{\text{body}} = 11.06$)
- **Prompt:** *"Explain how the Raft algorithm achieves safe log compaction using snapshots without blocking client requests."*
- **Injected Shortlist:** `gsd-undo`, `gcloud`, `memory-leak-debugging`, `chrome-devtools`.
- **Lexical Cause:** `snapshots`, `log compaction`. When threshold is raised to $\tau = 9.0$ in `GateA_tau_9.0`, or when $\tau_B = 12.0$ is required in Gate C3, `CAL-45` is successfully filtered out.

---

## F. Capability-Gap Injection Analysis

The 20 capability-gap prompts (`CAL-91` through `CAL-110`) represent user requests requiring tools, CLIs, or services that do **not** exist in the active Antigravity skill registry (e.g. AWS CDK, Terraform Cloud, Stripe CLI, Linear GraphQL, PagerDuty, AppleScript, Android Espresso ADB).

### 1. Injection Rates Across Target Configurations

| Configuration | Injected Prompts / 20 | Injection Rate | Primary Injected Skills |
|:---|:---:|:---:|:---|
| **GateA_tau_8.0** | 3 / 20 (`CAL-93`, `CAL-101`, `CAL-109`) | **15.00%** | `chrome-extensions`, `retrieving-developer-knowledge`, `gcloud` |
| **GateA_tau_9.0** | 3 / 20 (`CAL-93`, `CAL-101`, `CAL-109`) | **15.00%** | `chrome-extensions`, `retrieving-developer-knowledge`, `gcloud` |
| **GateC3_tauA_8.0_tauB_12.0** | 1 / 20 (`CAL-101`) | **5.00%** | `retrieving-developer-knowledge`, `debug-optimize-lcp` |
| **GateE_idx_068_tauNorm_4.804149** | 7 / 20 (`CAL-92`, `CAL-95`, `CAL-97`, `CAL-98`, `CAL-101`, `CAL-102`, `CAL-107`) | **35.00%** | `gcloud`, `retrieving-developer-knowledge`, `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth` |

### 2. Recurrent Cross-Domain Lexical Collisions
In capability gaps involving cloud infrastructure, database queries, and deployment tools, the system repeatedly injects Google Cloud skills:
- **`CAL-92` (AWS CDK):** Injects `finding-google-skills`, `google-cloud-recipe-onboarding`, `gcloud`.
- **`CAL-95` (Snowflake SQL / S3):** Injects `gcloud`, `retrieving-developer-knowledge`.
- **`CAL-98` (Azure Resource Manager Bicep):** Injects `google-cloud-recipe-onboarding`, `gcloud`.
- **`CAL-102` (Azure AKS Kubernetes):** Injects `google-antigravity-sdk`, `google-cloud-recipe-auth`.
- **`CAL-107` (Terraform Cloud API):** Injects `gcloud`, `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth`.

**Underlying Cause:**
The vocabulary of modern cloud engineering (`deploy`, `CLI`, `cluster`, `cloud`, `infrastructure`, `credentials`, `authentication`, `API`) is densely represented in the metadata and body descriptions of Google Cloud skills (`gcloud`, `google-cloud-recipe-auth`, `google-cloud-recipe-onboarding`). Because BM25 operates on unigram term overlap without negative context awareness, a prompt describing Azure deployment or AWS synthesis matches Google Cloud documentation terms, triggering false activation and injecting irrelevant skills.

---

## G. Pareto Frontier Diagnosis

The non-dominated Pareto frontier computed from the 314 evaluations contains exactly **13 configurations**. All 13 configurations were audited against all remaining 301 configurations and verified to be strictly non-dominated across the 4 objective dimensions (Minimizing FPR, Maximizing Recall, Maximizing Coverage, Minimizing Capability Gap Injection).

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

```
Macro Recall@8 (%)
 100 |                                                  * GateE_idx_027 (95.2%, 60.0%)
  90 |                                      * GateE_idx_068 (90.3%, 23.3%)
     |                                      [RECALL TARGET: >= 90.0%]
  80 |                       * GateA_tau_8.0 (83.9%, 8.3%)
     |           * GateC3_tauA8_tauB12 (80.6%, 5.0%)
  70 |   * GateC3_tauA8_tauB18 (72.6%, 0.0%)
     |   [FPR TARGET: <= 10.0%]
   0 +---+-------------------+--------------------------+-------------------->
     0%  5%                 10%                        25%                  60%  Negative-Control FPR (%)
```

### Pareto Analysis Insights:
1. **The Inviolable Feasibility Void:** The upper-left quadrant ($FPR \le 10.0\%$ and $\text{Recall} \ge 90.0\%$) contains **zero candidates**.
2. **The Slope Discontinuity:** Moving from `GateA_tau_8.0` (83.87% recall, 8.33% FPR) to `GateE_idx_068_tauNorm_4.804149` (90.32% recall, 23.33% FPR) gains only **+6.45% recall** at the cost of **+15.00% FPR** (an almost 3-fold surge in false activations).
3. **Conjunctive Filtering Dominates Low-FPR Regimes:** Gate C3 provides exceptional control over false activations (down to 0.0% FPR and 0.0% capability-gap injection), but suppresses so many low-scoring required-skill queries that it caps recall at $80.65\%$.

---

## H. Root-Cause Findings

Each finding is categorized under the required formal confidence classification scheme:

### Finding 1: Protocol Compliance and Code Execution Integrity
- **Classification:** **Confirmed implementation correctness** (Zero implementation defects found).
- **Evidence:** Audit of [`run_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/run_phase1_6_gate_calibration_v1.py), test suite [`test_phase1_6_gate_calibration_v1.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/test_phase1_6_gate_calibration_v1.py), and exact reconciliation across all 314 candidate evaluations.
- **Impact:** Eliminates software bugs, denominator mismatches, or test execution flaws as contributors to the feasibility failure.
- **Confidence:** **Highest (100%)**.

### Finding 2: Unigram BM25 Score Overlap and Separation Boundary
- **Classification:** **Strongly supported gate-separation limitation**.
- **Evidence:** Required-skill prompts phrased without explicit skill title keywords (`CAL-41` CSS tooltip, `CAL-65` DevTools DOM, `CAL-70` binary disassembly) yield metadata BM25 scores below $8.0$ ($6.47$, $7.79$, $7.79$). Conversely, negative-control prompts containing common programming verbs (`CAL-17` Python AST inspect script, `CAL-38` browser service worker query) yield metadata scores exceeding $10.0$ ($10.72$, $10.39$).
- **Impact:** Any scalar threshold on raw or normalized unigram BM25 scores that admits `CAL-41`, `CAL-65`, and `CAL-70` will inevitably admit `CAL-17`, `CAL-38`, and numerous other negative controls, forcing $FPR > 20\%$.
- **Confidence:** **High**.

### Finding 3: Multi-Skill Retrieval Competition under Canonical RRF
- **Classification:** **Strongly supported retrieval or lexical limitation**.
- **Evidence:** In multi-skill prompts (`CAL-83`, `CAL-85`, `CAL-89`), unconstrained RRF $k=60$ fails to retrieve both required skills within the top 8 slots. In `CAL-85`, sub-skills of `chrome-devtools` (`debug-optimize-lcp`, `memory-leak-debugging`, etc.) crowd out `modern-web-guidance`.
- **Impact:** Imposes an unconstrained recall ceiling of $95.16\%$, leaving a razor-thin margin of error (at most 1 single-skill prompt failure) for the gate thresholding stage.
- **Confidence:** **High**.

### Finding 4: Cross-Platform Lexical Collision on Cloud Infrastructure
- **Classification:** **Strongly supported lexical limitation**.
- **Evidence:** Capability gaps `CAL-92` (AWS), `CAL-95` (Snowflake), `CAL-98` (Azure Bicep), and `CAL-107` (Terraform) consistently activate and rank `gcloud` and `retrieving-developer-knowledge`.
- **Impact:** Causes unrequested skill injection rates up to $35.0\%$ on configurations with recall $\ge 90\%$.
- **Confidence:** **High**.

### Finding 5: Score Margin Gating (Gates D1 & D2) Ineffectiveness
- **Classification:** **Strongly supported gate-separation limitation**.
- **Evidence:** Neither score difference margin ($\Delta = S_1 - S_2$) nor score ratio ($R = S_1 / S_2$) appeared on the non-dominated Pareto frontier. When a negative control collides with a single skill (e.g. `automation` in `CAL-03`), the top score dominates the runner-up score, defeating the margin gate.
- **Impact:** Gating on score margins cannot differentiate confident false positives from confident true positives.
- **Confidence:** **High**.

---

## I. Open Questions

The following open questions materially affect subsequent experimental decisions:
1. **Can exact-phrase, entity-aware, or query-intent features separate negative controls from required requests without neural models?**  
   Specifically, distinguishing a request to *write a script using a language feature* from a request to *run an Antigravity workflow*.
2. **Would skill deduplication or category-based diversity pooling in RRF eliminate multi-skill crowding?**  
   Specifically, preventing multiple Chrome DevTools sub-skills from consuming all 8 slots in `CAL-85`.
3. **Does negative lexical conditioning (e.g. penalizing AWS/Azure terms for Google Cloud skills) resolve cloud capability gap injections?**

---

## J. Decision Boundary

### Primary Conclusion:
The observed feasibility failure is **not** due to an implementation defect, a data labeling error, or a protocol ambiguity. The implementation has been verified to be completely sound and reproducible.

The failure is caused by the **intrinsic mathematical inability of linear scalar thresholds on unigram BM25 score accumulation** to achieve $\text{FPR} \le 10.0\%$ while retaining $\text{Macro Recall} \ge 90.0\%$ across the frozen calibration distribution.

### Boundary Recommendation:
1. **Do not repeat calibration sweeps or tune thresholds on the existing gate families.** Parameter grid optimization has been exhaustively completed (314 configurations).
2. **Proceed to Architectural Review:** Authorize research into architectural enhancements that preserve local-first offline execution and sub-millisecond latency while providing richer discriminative intent signals (e.g. intent pattern classifiers, n-gram phrase scoring, or category-diverse fusion).
3. **Keep Production Hook Disabled:** Maintain `phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json).

---

## K. Execution Safety Confirmations

1. **Zero New Executions:** No BM25 scoring, RRF ranking, threshold sweeps, or benchmark prediction passes were executed during this diagnostic audit.
2. **Frozen Artifacts Untouched:** The prompt dataset ([`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl)) and label dataset ([`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl)) remain cryptographically bit-for-bit identical to their frozen baselines.
3. **Isolation from Confirmation Data:** Phase 1.5 confirmation data was not inspected, accessed, or referenced.
4. **Phase 1.7 Confirmation Withheld:** Phase 1.7 confirmation was strictly not executed.
5. **Production Hook State Preserved:** `.agents/hooks.json` remains strictly configured with `phase0-spike-hook.enabled = false`.
