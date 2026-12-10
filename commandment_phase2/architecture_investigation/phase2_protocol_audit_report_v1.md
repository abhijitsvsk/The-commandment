# The Commandment: Phase 2 Protocol Preflight Audit Report (v1)

**Document ID:** `phase2_protocol_audit_report_v1`  
**Date (UTC):** `2026-10-25T09:10:00+00:00`  
**Author:** Senior Retrieval Engineer and Independent Experimental-Methodology Auditor  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Target Investigation Directory:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Baseline:** Phase 1.6 Calibration under [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Subject Under Audit:** [`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md)  
**Successor Protocol:** [`phase2_architecture_experiment_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v2.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary & Audit Mandate

This preflight audit evaluates the initial draft protocol ([`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md)) against rigorous methodological standards for information retrieval experiments, leakage prevention, ablation comparability, and deployment safety.

The audit identified **six critical methodological omissions and structural defects** in Protocol v1. While the high-level research vision (deterministic hybrid pipeline) is conceptually sound, Protocol v1 lacked independent ablation controls, rigorous dataset isolation procedures, edge-case definitions for multi-provider queries, and formalized metrics for complete multi-skill recall. 

This report documents all identified defects, provides the technical rationale for each required correction, and certifies the design of the successor protocol ([`phase2_architecture_experiment_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v2.md)).

---

## 2. Preflight Audit Findings Matrix

| Finding ID | Severity | Affected Section in Protocol v1 | Identified Defect | Required Methodological Resolution in Protocol v2 |
|:---|:---:|:---|:---|:---|
| **AUD-01** | **Critical** | Section 9 (Configuration Grid) | **Omission of Independent Component Baselines:** The protocol jumped directly into a cumulative cascade (B, B+A, B+A+C, B+A+C+D), failing to evaluate Candidate A alone, Candidate C alone, or Candidate D alone. | Pre-register standalone pipelines for each candidate mechanism independently (`Pipe_A_PhraseAlone`, `Pipe_B_MetadataAlone`, `Pipe_C_ProviderAlone`, `Pipe_D_DiverseAlone`) alongside the cumulative sequence to isolate individual causal contributions. |
| **AUD-02** | **Critical** | Section 5 (Dataset Role Separation) | **Lack of Concrete Leakage & Near-Duplicate Safeguards:** Protocol v1 mentioned that Phase 1.6 data was exploratory, but provided no automated checks or authoring restrictions to prevent prompts or phrases from copying Phase 1.6 queries. | Formalize exact anti-leakage rules: prohibition of verbatim/near-verbatim Phase 1.6 rewrites; automated n-gram containment and token Jaccard similarity threshold ($< 0.70$); prohibition of tailoring phrases to specific Phase 1.6 prompt IDs. |
| **AUD-03** | **High** | Section 2 & 3 (Candidate C Definition) | **Underspecified Multi-Cloud & Cross-Provider Edge Cases:** Naive provider suppression would falsely suppress GCP skills when queries involve comparisons (AWS vs GCP), migrations (Azure to GCP), multi-cloud tasks, or negative instructions ("do not use AWS"). | Explicitly pre-register provider conflict handling: automatic disengagement/bypass of provider suppression when $\ge 2$ providers are detected or comparison/migration intent verbs are present; explicit parsing of negative syntax. |
| **AUD-04** | **High** | Section 2 & 4 (Candidate B & A Rules) | **Source Integrity & Alias Grounding Protections:** Unclear distinction between modifying installed skill files vs generating a router index; lack of admissibility bounds for phrase aliases. | Mandate zero destructive changes to source `SKILL.md` files; require all refined trigger metadata to reside in a standalone, versioned router index; require phrases to be multi-word ($\ge 2$ words) and verifiable in official documentation. |
| **AUD-05** | **Medium** | Section 8 (Metrics & Denominators) | **Omission of Complete Multi-Skill Recall Metric:** Protocol v1 tracked average macro recall across skills, but did not measure whether *both* required skills were simultaneously retrieved for multi-skill requests. | Introduce **Complete Multi-Skill Recall@8 ($\text{CMSR@8}$)**: the fraction of multi-skill prompts where $100\%$ of required skills are retrieved within the top 8 slots. Introduce **Cross-Provider False-Positive Rate ($\text{CPFPR}$)**. |
| **AUD-06** | **Medium** | Section 12 & 13 (Runtime Measurement) | **Conflation of Latency Estimates with Measured Benchmarks:** Protocol v1 quoted estimated latencies ($\approx 3.6 - 6.9$ ms) without specifying the strict, reproducible runtime benchmarking harness. | Formally separate pre-experimental analytical estimates from empirically measured runtimes; specify exact timing harness conditions (process isolation, garbage collection control, 20 warm-up runs, 100 timed iterations, P95/P99 latency reporting). |

---

## 3. Detailed Forensic Analysis of Audit Findings

### AUD-01: Ablation Integrity and Independent Candidate Evaluation
- **Methodological Risk:** In Protocol v1, candidate pipelines were defined exclusively in cumulative fashion:
  - `Pipe_Baseline` (BM25 + RRF)
  - `Pipe_B_Scoped` (Baseline + Candidate B)
  - `Pipe_BA_Phrase` (Baseline + B + A)
  - `Pipe_BAC_Provider` (Baseline + B + A + C)
  - `Pipe_BACD_Full` (Baseline + B + A + C + D)
- **Defect:** If `Pipe_BA_Phrase` achieves an improvement over `Pipe_B_Scoped`, it is impossible to determine whether Candidate A alone is superior to the baseline, or if Candidate A only functions as an error corrector for Candidate B's metadata pruning. Without standalone evaluations of `Pipe_A_PhraseAlone`, `Pipe_C_ProviderAlone`, and `Pipe_D_DiverseAlone`, the experiment violates the classical ceteris paribus scientific standard.
- **Resolution in Protocol v2:** Expand the grid to include 4 standalone pipelines and 4 cumulative pipelines (plus baseline), yielding a balanced 9-family comparative structure.

### AUD-02: Calibration Dataset Leakage Prevention
- **Methodological Risk:** The 121 prompts in Phase 1.6 were extensively analyzed in [`phase1_6_gate_failure_diagnosis_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_failure_diagnosis_v2.md). If developers author phrase rules specifically to fix `CAL-41` ("CSS tooltip") or `CAL-65` ("DOM inspection"), the resulting system will overfit the calibration dataset and fail on real developer traffic.
- **Resolution in Protocol v2:**
  1. Authoring rules for phrase dictionaries must be derived strictly from official skill documentation and broad domain terminology, never from prompt text in `phase1_6_calibration_prompts_v2.jsonl`.
  2. Every newly authored prompt in the Phase 2 Development Tuning Set ($N=80$) must undergo an automated similarity audit against all 121 Phase 1.6 prompts: token Jaccard similarity must be strictly $< 0.70$, and 4-gram overlap must be zero, unless the prompt is a standard, unavoidable technical command.

### AUD-03: Provider Discrimination Edge Cases (Multi-Cloud & Migrations)
- **Methodological Risk:** Candidate C was conceived to prevent AWS CDK prompts (`CAL-92`) or Azure Bicep prompts (`CAL-98`) from falsely triggering Google Cloud skills (`gcloud`, `google-cloud-recipe-auth`). However, developer queries are frequently multi-cloud:
  - Query: *"How do I migrate my AWS S3 bucket to Google Cloud Storage using gcloud storage?"*
  - A naive provider filter matching `aws` would suppress `gcloud`, causing a catastrophic false negative (recall failure).
- **Resolution in Protocol v2:**
  - Define a multi-provider bypass rule: If a prompt mentions more than one recognized cloud provider, or contains explicit comparison/migration vocabulary (`migrate`, `migration`, `export to`, `sync with`, `compare`, `versus`, `vs`, `both`), provider filtering must automatically disengage.
  - Full lexical retrieval must be allowed to rank both cloud skills based on query evidence.

### AUD-04: Skill Source File Immutability
- **Methodological Risk:** Modifying installed `SKILL.md` files directly in `C:\Users\jithu\.gemini\...` would alter the active developer environment out-of-band, corrupting reproducibility.
- **Resolution in Protocol v2:**
  - Strict immutability of installed skill source files.
  - Candidate B must generate an external, versioned, read-only router index: `indexes/skill_metadata_router_v1.json`. The original skill files remain untouched.

### AUD-05: Multi-Skill Complete Recall Measurement
- **Methodological Risk:** Macro recall averages per-prompt recall ($0.5$ for 1 of 2 skills). In multi-skill requests (e.g. `CAL-83`, `CAL-85`), returning only 1 skill leaves the developer without the second essential tool.
- **Resolution in Protocol v2:**
  - Define **Complete Multi-Skill Recall@8 ($\text{CMSR@8}$)**:
    $$\text{CMSR@8} = \frac{|\{p \in \mathcal{P}_{\text{multi}} \mid \mathcal{S}_p \subseteq \text{shortlist}_p[0..8]\}|}{|\mathcal{P}_{\text{multi}}|}$$
  - Both standard Macro Recall@8 and CMSR@8 must be reported for all candidate configurations.

### AUD-06: Latency Measurement Rigor
- **Methodological Risk:** Theoretical analytical estimates ($\approx 3.6 - 6.9$ ms) were presented in Protocol v1 without operational measurement protocols.
- **Resolution in Protocol v2:**
  - Establish a formal benchmarking harness: CPU single-threaded, 20 warm-up runs, 100 consecutive measurement iterations, nanosecond precision (`time.perf_counter_ns()`), reporting P50, P95, P99, and Max latency.

---

## 4. Preflight Audit Certification

The auditor certifies that:
1. All identified defects from Protocol v1 are fully addressed and corrected in [`phase2_architecture_experiment_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v2.md).
2. The core feasibility targets ($FPR \le 10.0\%$, Macro Recall $\ge 90.0\%$) remain strictly unchanged.
3. Protected baselines (Phase 1.5, Phase 1.6, Phase 1.7, and `.agents/hooks.json`) remain strictly untouched and unexecuted.
4. The successor protocol is ready for independent cryptographic verification.
