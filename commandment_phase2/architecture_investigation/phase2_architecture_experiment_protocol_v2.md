# The Commandment: Phase 2 Architecture Experiment Protocol (v2)

**Document ID:** `phase2_architecture_experiment_protocol_v2`  
**Date (UTC):** `2026-10-25T09:20:00+00:00`  
**Author:** Senior Retrieval Engineer and Independent Experimental-Methodology Auditor  
**Status:** **PROPOSED PROTOCOL (AWAITING HUMAN REVIEW & AUTHORIZATION)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Preflight Audit Report:** [`phase2_protocol_audit_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_protocol_audit_report_v1.md)  
**Prior Draft Protocol:** [`phase2_architecture_experiment_protocol_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v1.md)  
**Parent Investigation Report:** [`phase2_architecture_investigation_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_investigation_v1.md)  
**Baseline Protocol Reference:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Primary Research Question

> **Can a deterministic, multi-stage hybrid lexical architecture—combining refined skill trigger metadata (Candidate B), explicit phrase/alias matching (Candidate A), deterministic provider discrimination (Candidate C), and category-diverse RRF pooling (Candidate D)—satisfy the pre-registered dual feasibility constraints ($\text{FPR}_{\text{no\_skill}} \le 10.0\%$ and $\text{Macro Recall@8} \ge 90.0\%$) within a 50 ms latency budget, where unigram BM25 scalar gate thresholding previously failed?**

---

## 2. Selected Candidate Mechanisms and Baseline

### Primary Baseline:
- **Baseline Configuration (`Baseline_Phase1_6_RRF60`):** Dual-index unigram BM25 ($k_1=1.2, b=0.75$) with Canonical Reciprocal Rank Fusion ($k=60$) and unigram scalar gate thresholding (Gates A, C3, and E as evaluated in Phase 1.6).

### Evaluated Candidate Mechanisms:
1. **Candidate B (Refined Trigger Metadata):** An external, pre-compiled skill index separating core operational triggers from broad explanatory text, eliminating generic development verbs (`script`, `code`, `inspect`) from metadata weighting while strictly preserving source `SKILL.md` files.
2. **Candidate A (Exact Phrase and Multi-Word Alias Boosting):** An exact-phrase matching dictionary providing additive score bonuses or direct gate activation when a query contains multi-word intent phrases (e.g., "CSS tooltip", "disassemble binary", "DOM inspection").
3. **Candidate C (Deterministic Provider Discrimination):** A rule-based filter that detects explicit third-party cloud infrastructure entities (e.g. AWS, Azure, Terraform Cloud, Snowflake) and suppresses irrelevant provider shortlists, equipped with an automatic bypass for multi-cloud, comparison, and migration queries.
4. **Candidate D (Category-Diverse RRF Pooling):** A post-RRF diversification stage capping representation from any single functional skill family (e.g. at most 2 Chrome DevTools sub-skills in top 8) to prevent multi-skill crowding, equipped with intent-expansion rules.

---

## 3. Falsifiable Hypotheses

### Standalone Component Hypotheses (Ablation Controls):
1. **Hypothesis B (Metadata Scoping Alone):**  
   *Refining metadata triggers will reduce the peak unigram BM25 score on negative-control prompts by at least $2.5$ points without lowering single-skill required recall below $100.0\%$.*
2. **Hypothesis A (Phrase Boosting Alone):**  
   *Exact multi-word phrase matching directly on top of the unadjusted baseline will restore activation for keyword-sparse required queries, increasing macro recall by $\ge 5.0\%$ without increasing negative-control false activations by more than $1.0\%$.*
3. **Hypothesis C (Provider Discrimination Alone):**  
   *Deterministic provider checking on top of the baseline will reduce capability-gap unrequested injection rate on cloud prompts from $35.0\%$ to $\le 5.0\%$ (no more than 1 injection out of 20) while preserving $100\%$ recall on multi-cloud comparison/migration queries.*
4. **Hypothesis D (Diverse RRF Fusion Alone):**  
   *Post-RRF category pooling on top of the unconstrained baseline will raise Complete Multi-Skill Recall@8 ($\text{CMSR@8}$) from $70.0\%$ to $\ge 90.0\%$ by recovering crowded-out secondary skills.*

### Cumulative Integration Hypotheses:
5. **Hypothesis B+A (Metadata + Phrase):**  
   *Combining scoped metadata with phrase matching will achieve $\text{Macro Recall@8} \ge 88.0\%$ at $\text{FPR} \le 8.0\%$.*
6. **Hypothesis B+A+C (Metadata + Phrase + Provider):**  
   *Adding provider discrimination will reduce capability-gap injection to $\le 5.0\%$ while maintaining $\text{Macro Recall@8} \ge 88.0\%$ and $\text{FPR} \le 8.0\%$.*
7. **Combined Feasibility Hypothesis (Full Pipeline B+A+C+D):**  
   *The integrated pipeline will simultaneously achieve $\text{FPR}_{\text{no\_skill}} \le 10.0\%$, $\text{Macro Recall@8} \ge 90.0\%$, and $\text{CMSR@8} \ge 90.0\%$ with P95 latency $< 15$ ms on single-threaded CPU.*

---

## 4. Input Datasets, Roles, and Strict Separation

To eliminate confirmation bias and prevent iterative hyperparameter overfitting, three datasets are strictly segregated:

```
┌────────────────────────────────────────────────────────────────────────┐
│ Phase 1.6 Calibration Set (N=121) [FROZEN]                             │
│ Role: Exploratory Diagnostic & Post-hoc Sanity Check                   │
│ Rule: Used ONLY to confirm diagnosis; NOT for tuning or validation     │
└────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Zero prompt copying permitted)
┌────────────────────────────────────────────────────────────────────────┐
│ Phase 2 Development Tuning Set (N=80) [TO BE INDEPENDENTLY AUTHORED]   │
│ Role: Hyperparameter Sweep & Candidate Pipeline Selection              │
│ Rule: Independently authored; Jaccard overlap < 0.70 vs Phase 1.6      │
└────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Selected pipeline locked & frozen)
┌────────────────────────────────────────────────────────────────────────┐
│ Phase 1.7 Confirmation Suite (N=100+) [UNTOUCHED / BLIND STORAGE]       │
│ Role: Final Pre-Deployment Independent Confirmation                    │
│ Rule: Strictly blinded; ZERO inspection or tuning permitted            │
└────────────────────────────────────────────────────────────────────────┘
```

1. **Phase 1.6 Calibration Dataset ($N=121$, Frozen):**  
   - Prompts: [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) (SHA-256: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e`)
   - Labels: [`phase1_6_calibration_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_final_v1.jsonl) (SHA-256: `3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545`)
   - Status: Exclusively diagnostic. Reaching feasibility on this dataset is necessary but **not sufficient**.
2. **Phase 2 Development Tuning Dataset ($N=80$, Future Deliverable):**  
   - Format: `phase2_tuning_prompts_v1.jsonl` and `phase2_tuning_labels_v1.jsonl`.
   - Status: Newly authored, independent queries for grid sweeps and candidate selection.
3. **Phase 1.7 Confirmation Suite ($N=100+$, Held in Cold Storage):**  
   - Status: Blinded, immutable confirmation suite. Under no circumstances may Phase 2 tuning inspect or evaluate against Phase 1.7 data prior to formal human authorization.

---

## 5. Anti-Leakage & Data Integrity Protocols

1. **Prohibition of Verbatim or Near-Verbatim Duplication:**  
   No prompt in the Phase 2 development set may copy or paraphrase prompts from Phase 1.6.
2. **Automated Near-Duplicate Audit:**  
   Before freezing `phase2_tuning_prompts_v1.jsonl`, every proposed prompt must be evaluated against all 121 Phase 1.6 prompts:
   - **Token Jaccard Similarity:** Must be strictly $< 0.70$ against every Phase 1.6 prompt.
   - **4-Gram Containment:** Zero identical 4-grams permitted, excluding universal shell/programming constructs (e.g. `psql -h localhost`, `git checkout -b`).
3. **Prohibition of Prompt-Specific Alias Engineering:**  
   Phrase aliases in Candidate A must be derived from official documentation or general software engineering terminology. Authoring phrases that specifically target individual Phase 1.6 prompt IDs (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`) without broad domain applicability is strictly prohibited.
4. **Independent Adjudication:**  
   All Phase 2 labels must be recorded with verifiable reasoning and independently adjudicated before benchmark execution.

---

## 6. Prompt Categories and Balanced Denominators

The Phase 2 Development Tuning Set ($N=80$) must maintain balanced representation across the following pre-registered partitions:

| Partition Class | Description | Minimum Target Count | Permitted Denominator |
|:---|:---|:---:|:---:|
| **`NEGATIVE_CONTROL`** | Standard programming, scripting, algorithms, OS tasks requiring no skill | $N_{\text{neg}} = 40$ | 40 |
| **`REQUIRED_SINGLE`** | Explicit single-skill requests with diverse natural phrasing | $N_{\text{req\_single}} = 15$ | 15 |
| **`REQUIRED_MULTI`** | Complex tasks requiring two distinct complementary skills | $N_{\text{req\_multi}} = 10$ | 10 |
| **`CAPABILITY_GAP`** | Out-of-catalog tools/services (AWS, Azure, Terraform, Linear, Datadog) | $N_{\text{cap\_gap}} = 10$ | 10 |
| **`CROSS_PROVIDER_EDGE`** | Multi-cloud, migration, and comparison queries (AWS vs GCP, Azure to GCP) | $N_{\text{cross\_prov}} = 5$ | 5 |
| **Total Tuning Set** | | **$N = 80$** | **80** |

---

## 7. Candidate Safeguards and Operational Edge-Case Rules

### Candidate A Safeguards (Phrase and Alias Matching):
- **Admissibility Bounds:** Admissible phrases must be multi-word ($\ge 2$ words; e.g. "CSS tooltip", "disassemble binary", "DOM tree inspection", "largest contentful paint"). Single generic words (`script`, `code`, `cloud`, `inspect`, `automation`) are strictly forbidden.
- **Collision Pre-Screening:** Every proposed phrase must be evaluated against the 40 negative controls in the tuning set. Any phrase that triggers on a negative control must be immediately rejected.
- **Provenance:** Every alias must map directly to a documented feature in the target skill's `SKILL.md`.

### Candidate B Safeguards (Refined Trigger Metadata):
- **Source Immutability:** Installed `SKILL.md` files must remain strictly unmodified. All metadata refinements must be compiled into a separate, versioned router index: `indexes/skill_metadata_router_v1.json`.
- **Dual Testing Requirement:** The evaluation harness must measure both:
  1. *Negative-control false-positive reduction* (confirming generic unigrams are suppressed).
  2. *Required-skill recall preservation* (confirming that pruning did not eliminate obscure legitimate triggers).

### Candidate C Safeguards (Provider Discrimination & Multi-Cloud Edge Cases):
- **Supported Provider Entities:** AWS (`aws`, `cdk`, `s3`, `dynamodb`, `boto3`), Azure (`azure`, `az cli`, `bicep`, `arm template`, `aks`), GCP (`gcp`, `google cloud`, `gcloud`, `bigquery`), Terraform (`terraform`, `hcl`), Snowflake (`snowflake`, `snowsql`).
- **Multi-Provider & Comparison Bypass Rule:**  
  If a prompt matches $\ge 2$ distinct provider entities, OR contains explicit comparison/migration keywords (`compare`, `versus`, `vs`, `migrate`, `migration`, `both`, `and`, `export to`, `sync`), **provider suppression is automatically disengaged**. Full lexical retrieval proceeds across all skill candidates.
- **Negative Syntax Handling:**  
  Phrases matching negative intent (e.g. "do not use gcloud", "without azure", "instead of aws") must NOT be treated as a positive provider signal.

### Candidate D Safeguards (Category-Diverse Ranking):
- **Deterministic Skill Taxonomy:**  
  Skills are pre-mapped into versioned capability families (e.g. `gcp-cloud`, `chrome-devtools`, `gsd-workflow`, `reverse-engineering`, `web-standards`, `utilities`).
- **Diversity Cap with Intent Expansion:**  
  By default, no skill family may occupy more than 2 slots in the top-8 shortlist.  
  *Exception (Intent Expansion):* If a query explicitly contains distinct sub-capability intent keywords corresponding to multiple sub-skills within the same family (e.g. explicitly requesting both "LCP performance" and "DOM memory leak"), the family cap is expanded to 3 slots.

---

## 8. Comprehensive Metrics, Denominators, and Feasibility Targets

### Mandatory Feasibility Constraints (Non-Negotiable):
1. **Negative-Control False-Positive Rate:**
   $$\text{FPR}_{\text{no\_skill}} = \frac{|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor |\text{shortlist}_p| > 0\}|}{|\mathcal{P}_{\text{neg}}|} \le \mathbf{10.0\%} \quad (\le 4 / 40)$$
2. **Required-Skill End-to-End Macro Recall@8:**
   $$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|\mathcal{S}_p \cap \text{shortlist}_p[0..8]|}{|\mathcal{S}_p|} \ge \mathbf{90.0\%} \quad (|\mathcal{P}_{\text{req}}| = 25)$$

### Secondary Required Performance Metrics:
3. **Complete Multi-Skill Recall@8 ($\text{CMSR@8}$):**
   $$\text{CMSR@8} = \frac{|\{p \in \mathcal{P}_{\text{multi}} \mid \mathcal{S}_p \subseteq \text{shortlist}_p[0..8]\}|}{|\mathcal{P}_{\text{multi}}|} \ge \mathbf{90.0\%} \quad (|\mathcal{P}_{\text{multi}}| = 10)$$
4. **Required-Skill Prompt Coverage Rate:**
   $$\text{Coverage Rate} = \frac{|\{p \in \mathcal{P}_{\text{req}} \mid |\mathcal{S}_p \cap \text{shortlist}_p[0..8]| > 0\}|}{|\mathcal{P}_{\text{req}}|} \ge \mathbf{95.0\%}$$
5. **Operational Capability-Gap Injection Rate:**
   $$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{shortlist}_p| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \le \mathbf{10.0\%}$$
6. **Cross-Provider False-Positive Rate ($\text{CPFPR}$):**
   $$\text{CPFPR} = \frac{|\{p \in \mathcal{P}_{\text{single\_prov}} \mid \exists s \in \text{shortlist}_p[0..8] \text{ s.t. } \text{provider}(s) \ne \text{provider}(p)\}|}{|\mathcal{P}_{\text{single\_prov}}|}$$
7. **End-to-End P95 Latency:** Must not exceed $\mathbf{50.0\text{ ms}}$ on single-threaded CPU.

---

## 9. Pre-Registered Configuration Grid (Ablations & Cumulative Sequence)

The evaluation grid pre-registers 9 distinct experimental pipelines across standalone ablations and cumulative integrations:

| Pipeline ID | Architectural Description | Tested Grid / Parameters | Config Count | Purpose |
|:---|:---|:---|:---:|:---|
| **`Pipe_0_Baseline`** | Phase 1.6 Dual BM25 + Canonical RRF ($k=60$) | $\tau_{\text{meta}} \in [6.0..12.0]$ (step 1.0) | 7 | Foundational benchmark baseline |
| **`Pipe_A_PhraseAlone`** | Baseline + Candidate A (Phrase Matching) | $\tau_{\text{meta}} \in [6.0..10.0] \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}]$ | 15 | Standalone ablation for Phrase Match |
| **`Pipe_B_MetadataAlone`** | Baseline + Candidate B (Scoped Metadata Index) | $\tau_{\text{meta}} \in [4.0..10.0]$ (step 1.0) | 7 | Standalone ablation for Metadata Scoping |
| **`Pipe_C_ProviderAlone`** | Baseline + Candidate C (Provider Filter) | $\tau_{\text{meta}} \in [6.0..10.0] \times \text{Mode} \in [\text{Strict}, \text{Soft}]$ | 10 | Standalone ablation for Provider Filter |
| **`Pipe_D_DiverseAlone`** | Baseline + Candidate D (Diverse RRF) | $\tau_{\text{meta}} \in [6.0..10.0] \times \text{Cap} \in [1, 2, 3]$ | 15 | Standalone ablation for Diversity Pooling |
| **`Pipe_BA_Phrase`** | Candidates B + A | $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}]$ | 21 | Cumulative Stage 1: Metadata + Phrase |
| **`Pipe_BAC_Provider`** | Candidates B + A + C | $\tau_{\text{meta}} \in [4.0..10.0] \times W_{\text{phrase}} \in [10.0, \text{Bypass}] \times \text{Strict}$ | 14 | Cumulative Stage 2: Adding Provider Check |
| **`Pipe_BACD_Full`** | Full Hybrid: Candidates B + A + C + D | Full grid $\times \text{Cap} \in [1, 2, 3]$ | 21 | Cumulative Stage 3: Full Hybrid Pipeline |
| **Total Pre-Registered Configurations** | | | **110** | **Complete Rigorous Evaluation** |

---

## 10. Operational Latency Benchmarking Protocol

To strictly separate theoretical analytical estimates from measured empirical values:
1. **Benchmark Platform:** Standard developer workstation (Windows 11 / AMD64), Python 3.14.
2. **Process Isolation:** Benchmarking runs in a dedicated, isolated Python process with network isolation.
3. **Execution Protocol:**
   - 20 warm-up queries to pre-populate OS disk caches and Python byte-code structures.
   - 100 consecutive measurement trials per configuration.
   - Timing recorded at nanosecond resolution via `time.perf_counter_ns()`.
   - Python garbage collection disabled (`gc.disable()`) during timed loops to prevent GC jitter from skewing latency percentiles.
4. **Reported Latency Metrics:** Mean, Median (P50), 95th Percentile (P95), 99th Percentile (P99), and Maximum observed latency.
5. **Hard Latency Constraint:** P95 latency must be strictly $\le 50.0$ ms. Any candidate exceeding 50.0 ms is automatically rejected.

---

## 11. Stop Conditions and Failure-Reporting Rules

Execution of the Phase 2 experiment must halt immediately with a formal `PHASE_2_EXECUTION_FAILURE` report if:
1. **Latency Breach:** Any candidate pipeline records P95 latency $> 50.0$ ms.
2. **Collision Breach:** Candidate A phrase matching fires on $> 2$ negative-control prompts in the tuning set.
3. **Provider Over-Suppression:** Candidate C provider filter mistakenly suppresses a valid required-skill prompt on a multi-cloud or migration query.
4. **Diversity Truncation:** Candidate D diversity pooling reduces single-skill prompt recall compared to the baseline.
5. **Calculation Drift:** Independent metric reconstruction disagrees with runner output by $> 10^{-5}$.

---

## 12. Candidate Selection Criteria for Phase 1.7 Confirmation

A candidate configuration from the 110-configuration grid will be selected for independent Phase 1.7 confirmation **if and only if**:
1. It satisfies the dual feasibility targets on the Phase 2 Development Tuning Set:
   $$\text{FPR}_{\text{no\_skill}} \le 10.0\% \quad \text{AND} \quad \text{Macro Recall@8} \ge 90.0\%$$
2. It satisfies the multi-skill completeness target:
   $$\text{CMSR@8} \ge 90.0\%$$
3. It satisfies the latency constraint:
   $$\text{P95 Latency} \le 50.0\text{ ms}$$
4. It is non-dominated across the 4 primary objective dimensions.

If no configuration satisfies these criteria, Phase 2 will conclude with a formal `PHASE_2_FEASIBILITY_FAILURE`, and Candidate E (local neural model) will be formally considered under a newly authorized architecture cycle.

---

## 13. Pre-Deployment Independent Confirmation Invariant

Development tuning dataset results **cannot and do not authorize production deployment**. 

Under all circumstances, the winning configuration must be frozen and evaluated against the **untouched, strictly blinded Phase 1.7 confirmation suite ($N=100+$)** with full human adjudication before any hook activation or production release is considered.
