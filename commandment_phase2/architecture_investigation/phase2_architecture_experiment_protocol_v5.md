# The Commandment: Phase 2 Architecture Experiment Protocol (v5)

**Document ID:** `phase2_architecture_experiment_protocol_v5`  
**Date (UTC):** `2026-10-25T11:30:00+00:00`  
**Author:** Independent Principal Retrieval Engineer and Experimental-Methodology Auditor  
**Status:** **PROPOSED PROTOCOL (AWAITING HUMAN REVIEW & AUTHORIZATION)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Readiness Audit Report:** [`phase2_experimental_readiness_audit_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_experimental_readiness_audit_report_v1.md)  
**Dataset Launch Audit Report:** [`phase2_dataset_launch_audit_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_dataset_launch_audit_report_v1.md)  
**Prior Protocol:** [`phase2_architecture_experiment_protocol_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v4.md)  
**Parent Investigation Report:** [`phase2_architecture_investigation_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_investigation_v1.md)  
**Baseline Protocol Reference:** [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md)  
**Active Decision Log:** [`phase1_6_calibration_decision_log_v19.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v19.md)  
**Active Manifest:** [`phase1_6_calibration_manifest_v20.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v20.json)  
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
   *Deterministic provider checking on top of the baseline will reduce capability-gap unrequested injection rate on cloud prompts from $35.0\%$ to $\le 5.0\%$ (no more than 1 injection out of 10) while preserving $100\%$ recall on multi-cloud comparison/migration queries.*
4. **Hypothesis D (Diverse RRF Fusion Alone):**  
   *Post-RRF category pooling on top of the unconstrained baseline will raise Complete Multi-Skill Recall@8 ($\text{CMSR@8}$) from $70.0\%$ to $\ge 90.0\%$ by recovering crowded-out secondary skills.*

### Cumulative Integration Hypotheses:
5. **Hypothesis B+A (Metadata + Phrase):**  
   *Combining scoped metadata with phrase matching will achieve $\text{Macro Recall@8} \ge 88.0\%$ at $\text{FPR} \le 8.0\%$.*
6. **Hypothesis B+A+C (Metadata + Phrase + Provider):**  
   *Adding provider discrimination will reduce capability-gap injection to $\le 5.0\%$ while maintaining $\text{Macro Recall@8} \ge 88.0\%$ and $\text{FPR} \le 8.0\%$.*
7. **Combined Feasibility Hypothesis (Full Pipeline B+A+C+D):**  
   *The integrated pipeline will simultaneously achieve $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ AND $\text{Macro Recall@8} \ge 90.0\%$ with P95 latency $< 15$ ms on single-threaded CPU.*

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

## 5. Operationally Reproducible Anti-Leakage Protocol

To ensure exact reproducibility during dataset authoring, all candidate queries must pass automated similarity screening:

### 1. Deterministic Normalization Algorithm:
1. Convert input string $S$ to lowercase: $S_{\text{lower}} = S.\text{lower}()$.
2. Replace all characters matching regex `[^a-z0-9\s]` with whitespace: $S_{\text{clean}} = \text{re.sub}(r'[^a-z0-9\s]', ' ', S_{\text{lower}})$.
3. Collapse contiguous whitespace sequences to a single space; strip leading/trailing whitespace: $S_{\text{norm}} = ' '.\text{join}(S_{\text{clean}}.\text{split}())$.
4. Tokenize on whitespace into unigram list $T(S) = [t_1, t_2, \dots, t_k]$.

### 2. Token Jaccard Similarity Bounds:
For a proposed candidate query $P_{\text{cand}}$ and every Phase 1.6 query $P_{1.6} \in \mathcal{D}_{1.6}$:
$$J(P_{\text{cand}}, P_{1.6}) = \frac{|T(P_{\text{cand}}) \cap T(P_{1.6})|}{|T(P_{\text{cand}}) \cup T(P_{1.6})|}$$
**Invariant:** Every candidate query must satisfy:
$$\max_{P_{1.6} \in \mathcal{D}_{1.6}} J(P_{\text{cand}}, P_{1.6}) < \mathbf{0.70}$$

### 3. Contiguous 4-Gram Containment Bounds:
Extract contiguous token 4-grams $G_4(P) = \{(t_i, t_{i+1}, t_{i+2}, t_{i+3}) \mid 1 \le i \le k-3\}$.
**Invariant:** For all $P_{1.6} \in \mathcal{D}_{1.6}$:
$$|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = \mathbf{0}$$
*Whitelist Exception:* Standard programming/shell idioms (e.g. `npm install --save-dev`, `git checkout -b feature`, `psql -h localhost -u`) are permitted in the whitelist dictionary.

### 4. Prohibition of Prompt-Specific Alias Engineering & Query Tuning:
Phrase rules in Candidate A must be derived from official skill documentation. Authoring prompt-specific phrases or aliases specifically targeting individual Phase 1.6 prompt IDs (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`) without broad domain applicability is strictly prohibited.

### 5. Rejection Audit Logging:
Any proposed query rejected by Jaccard or 4-gram bounds must be recorded in `rejection_audit_trail_v1.jsonl` with its candidate text, violating Phase 1.6 ID, violating text, similarity score, overlapping 4-grams, and rejection reason.

### 6. Risk Documentation of Zero 4-Gram Overlap on Natural Prompts:
Conversational preamble sequences (e.g. `"how do i use"`, `"can you help me"`, `"in my react app"`) could create accidental 4-gram collisions against Phase 1.6 prompts. Candidate prompt authoring must prioritize diverse technical phrasing. Any collision resulting purely from standard conversational preamble must be recorded in `rejection_audit_trail_v1.jsonl` and escalated for human review rather than silently bypassing the anti-leakage filter.

### 7. Qualitative Semantic Audit and Anti-Paraphrasing Review:
Lexical overlap screening ($J < 0.70$ and 4-gram $= 0$) is a **necessary baseline, but not sufficient on its own** to guarantee semantic independence. All proposed tuning prompts must undergo an independent qualitative audit to ensure they introduce genuine operational variance, diverse application domains, and real-world developer workflows rather than superficial paraphrases or synonym substitutions of Phase 1.6 prompts.

---

## 6. Prompt Categories, Allocation, and Labeling Specification

### 6.1. Unique Prompt Partition Allocation ($N = 80$)
The Phase 2 Development Tuning Set ($N=80$) is partitioned into **five mutually exclusive, collectively exhaustive primary categories**:

$$\mathcal{D}_{\text{tune}} = \mathcal{P}_{\text{neg}} \uplus \mathcal{P}_{\text{req\_single}} \uplus \mathcal{P}_{\text{req\_multi}} \uplus \mathcal{P}_{\text{cap\_gap}} \uplus \mathcal{P}_{\text{cross\_prov}}$$

| Primary Partition ID | Partition Class Description | Unique Prompt Count ($N_i$) | Mutual Exclusivity Status | Expected Catalog Route Behavior |
|:---|:---|:---:|:---|:---|
| **`NEGATIVE_CONTROL`** ($\mathcal{P}_{\text{neg}}$) | Standard programming, scripting, algorithms, OS tasks requiring no skill | **40** | Mutually exclusive from all required and external prompts | Complete Abstention (empty shortlist; gate inactive) |
| **`REQUIRED_SINGLE`** ($\mathcal{P}_{\text{req\_single}}$) | Explicit single-skill requests with diverse natural phrasing | **15** | Mutually exclusive from multi-skill, negative, and external prompts | Route top-1 skill matching request |
| **`REQUIRED_MULTI`** ($\mathcal{P}_{\text{req\_multi}}$) | Complex tasks requiring two distinct complementary skills | **10** | Mutually exclusive from single-skill, negative, and external prompts | Route all required complementary skills into top 8 |
| **`CAPABILITY_GAP`** ($\mathcal{P}_{\text{cap\_gap}}$) | Out-of-catalog tools/services (AWS, Azure, Terraform, Linear, Datadog) | **10** | Mutually exclusive from negative controls, required skills, and cross-provider | Complete Abstention (suppress unrequested GCP skills) |
| **`CROSS_PROVIDER_EDGE`** ($\mathcal{P}_{\text{cross\_prov}}$) | Multi-cloud, migration, and comparison queries (AWS vs GCP, Azure to GCP) | **5** | Mutually exclusive from single-provider, negative, and pure catalog queries | Contextual Bypass (permit legitimate GCP skills) |
| **Total Unique Prompts** | | **$N = 80$** | **$\sum_{i} N_i = 40 + 15 + 10 + 10 + 5 = \mathbf{80}$** | **Exact Mathematical Parity** |

### 6.2. Metric Evaluation Subsets and Exact Denominators
Each metric is evaluated against a pre-registered projection of the tuning dataset. The table below specifies the exact subset, overlap rules, and denominator for every evaluation metric:

| Metric Identifier | Target / Classification | Evaluation Subset ($S_{\text{eval}}$) | Subset Relationship to Primary Partitions | Exact Denominator |
|:---|:---|:---|:---|:---:|
| **$\text{FPR}_{\text{no\_skill}}$** | **Mandatory Feasibility Gate** ($\le 10.0\%$) | $\mathcal{P}_{\text{neg}}$ | Disjoint from all other categories | **40** |
| **$\text{Macro Recall@8}$** | **Mandatory Feasibility Gate** ($\ge 90.0\%$) | $\mathcal{P}_{\text{req}} = \mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$ | Exact union of single-skill and multi-skill required queries | **25** ($15 + 10$) |
| **$\text{CMSR@8}$** | Supplementary Diagnostic Metric | $\mathcal{P}_{\text{req\_multi}}$ | **Strict subset** of $\mathcal{P}_{\text{req}}$ ($10 \subset 25$); NOT counted twice in $N=80$ | **10** |
| **$\text{Coverage Rate}$** | Supplementary Diagnostic Metric | $\mathcal{P}_{\text{req}}$ | Identical to Macro Recall population | **25** |
| **$\text{CapGap Injection}$** | Supplementary Diagnostic Metric | $\mathcal{P}_{\text{cap\_gap}}$ | Disjoint from negative controls and required skills | **10** |
| **$\text{CPFPR}$** | Supplementary Diagnostic Metric | $\mathcal{P}_{\text{single\_ext}} \equiv \mathcal{P}_{\text{cap\_gap}}$ | Identical to $\mathcal{P}_{\text{cap\_gap}}$ ($N=10$); **zero overlap** with $\mathcal{P}_{\text{neg}}$ and $\mathcal{P}_{\text{req}}$ | **10** |
| **$\text{CPRR@8}$** | Supplementary Diagnostic Metric | $\mathcal{P}_{\text{cross\_prov}}$ | Disjoint from single-provider, negative, and pure catalog queries | **5** |
| **$\text{P95 Latency}$** | **Mandatory Runtime Constraint** ($\le 50.0$ ms) | $\mathcal{D}_{\text{tune}}$ (Entire Dataset) | Full tuning dataset ($80 \times 100 = 8,000$ timed runs) | **80** |

### 6.3. Ground-Truth Labeling and Dataset Freezing Protocol:
1. **Catalog Capability Grounding:**  
   Ground-truth required skills ($\mathcal{S}_p$) must be assigned strictly on documented capabilities extracted from installed catalog `SKILL.md` files. If a skill does not explicitly describe functionality matching the user request, it cannot be labeled as required.
2. **`NO_SKILL_NEEDED` Assignment:**  
   Assigned exclusively to $\mathcal{P}_{\text{neg}}$ ($N=40$). Denotes tasks solvable with standard developer tooling (Python scripting, bash commands, algorithms, git, standard web development) where no specialized Antigravity skill should be loaded. $\mathcal{S}_p = \emptyset$.
3. **Capability Gap vs Negative Control Demarcation:**  
   - $\mathcal{P}_{\text{neg}}$ tasks do NOT request specialized external cloud tooling.
   - $\mathcal{P}_{\text{cap\_gap}}$ ($N=10$) explicitly request non-catalog external platforms (AWS, Azure, Datadog, Snowflake, Terraform Cloud). The user intent requires an external tool, but no matching catalog skill exists. Ground-truth label is $\mathcal{S}_p = \emptyset$ (abstention required), and any injection of catalog GCP skills is classified as a cross-provider intrusion.
4. **Terraform Provider-Specific Labeling Rule:**  
   Terraform queries are **not automatically capability gaps**. Labeling must inspect the target infrastructure:
   - If the task targets GCP via Terraform (e.g. `google_compute_instance`), `gcloud` or GCP developer knowledge skills are legitimate/acceptable.
   - If the task targets AWS (`aws_s3_bucket`) or Azure (`azurerm_resource_group`), it represents an external-provider capability gap ($\mathcal{P}_{\text{cap\_gap}}$).
5. **Cross-Provider and Migration Query Labeling:**  
   For $\mathcal{P}_{\text{cross\_prov}}$ ($N=5$):
   - Queries involving migration to GCP or comparison with GCP legitimately require relevant GCP catalog skills (`google-cloud-recipe-onboarding`, `retrieving-developer-knowledge`, `gcloud`).
   - Relevant catalog skills are explicitly populated in $\mathcal{S}_p$ for evaluation via $\text{CPRR@8}$.
6. **Independent Adjudication and Label Freezing:**  
   Prior to running any grid sweeps or pipeline executions, all 80 prompts and their proposed ground-truth labels must be independently audited and adjudicated by a human reviewer. Once approved, files `phase2_tuning_prompts_v1.jsonl` and `phase2_tuning_labels_v1.jsonl` are cryptographically hashed and registered in the calibration manifest.

---

## 7. Candidate Safeguards and Scoped Operational Edge-Case Rules

### Candidate A Safeguards (Phrase and Alias Matching):
- **Admissibility Bounds:** Admissible phrases must be multi-word ($\ge 2$ words; e.g. "CSS tooltip", "disassemble binary", "DOM tree inspection", "largest contentful paint"). Single generic words (`script`, `code`, `cloud`, `inspect`, `automation`) are strictly forbidden.
- **Collision Pre-Screening:** Every proposed phrase must be evaluated against the 40 negative controls in the tuning set. Any phrase that triggers on a negative control must be immediately rejected.
- **Provenance:** Every alias must map directly to a documented feature in the target skill's `SKILL.md`.

### Candidate B Safeguards (Refined Trigger Metadata):
- **Source Immutability:** Installed `SKILL.md` files must remain strictly unmodified. All metadata refinements must be compiled into a separate, versioned router index: `indexes/skill_metadata_router_v1.json`.
- **Dual Testing Requirement:** The evaluation harness must measure both:
  1. *Negative-control false-positive reduction* (confirming generic unigrams are suppressed).
  2. *Required-skill recall preservation* (confirming that pruning did not eliminate obscure legitimate triggers).

### Candidate C Safeguards (Scoped Provider Discrimination & Multi-Cloud Edge Cases):
- **Recognized Cloud Entities:** AWS (`aws`, `cdk`, `s3`, `dynamodb`, `boto3`), Azure (`azure`, `az cli`, `bicep`, `arm template`, `aks`), GCP (`gcp`, `google cloud`, `gcloud`, `bigquery`), Terraform (`terraform`, `hcl`), Snowflake (`snowflake`, `snowsql`).
- **Two-Condition Bypass Evaluation Rule:**
  1. *Condition 1 (Entity Requirement):* Provider bypass logic is **only evaluated if at least one recognized cloud provider entity is present in the query**. Non-cloud queries bypass provider logic entirely.
  2. *Condition 2 (Scoped Contextual Bypass):* Provider suppression is disengaged if:
     - The query mentions $\ge 2$ distinct cloud providers; OR
     - The query contains multi-word comparison/migration phrases: `"migrate to"`, `"migration from"`, `"export to"`, `"compare with"`, `"compared to"`, `"versus"`, `"across clouds"`, `"multi-cloud"`, `"sync between"`, `"sync with"`.
  3. *Prohibited Isolated Keywords:* Single unigrams (`sync`, `both`, `and`, `to`) are **strictly prohibited** as isolated bypass triggers, preventing false bypasses on general coding queries (e.g. Go `sync.Cond`).
  4. *Negative Context Parsing:* Syntax indicating exclusion (e.g. `"not gcloud"`, `"do not use aws"`, `"without azure"`) must invert or disengage positive provider matching.

### Candidate D Safeguards (Category-Diverse Ranking):
- **Deterministic Skill Taxonomy:**  
  Skills are pre-mapped into versioned capability families (`gcp-cloud`, `chrome-devtools`, `gsd-workflow`, `reverse-engineering`, `web-standards`, `utilities`).
- **Diversity Cap with Intent Expansion:**  
  By default, no skill family may occupy more than 2 slots in the top-8 shortlist.  
  *Exception (Intent Expansion):* If a query explicitly contains distinct sub-capability intent keywords corresponding to multiple sub-skills within the same family (e.g. explicitly requesting both "LCP performance" and "DOM memory leak"), the family cap is expanded to 3 slots.

---

## 8. Comprehensive Acceptance Criteria and Metric Definitions

### Mathematical Definition of the Top-Eight Set:
To eliminate indexing ambiguities, the top-eight retrieved skill set is formally defined as:
$$\text{top8}(p) = \{s_i \in \text{shortlist}_p \mid 1 \le i \le \min(8, |\text{shortlist}_p|)\} = \text{shortlist}_p[0:8]$$

### 1. Mandatory Feasibility Targets (Non-Negotiable Go/No-Go Gates):
1. **Negative-Control False-Positive Rate Constraint:**
   $$\text{FPR}_{\text{no\_skill}} = \frac{|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{neg}}|} \le \mathbf{10.0\%} \quad (\le 4 / 40)$$
   - *Numerator:* Count of negative-control prompts where scalar gate activates or top-8 shortlist is non-empty.
   - *Denominator:* Exact count of negative controls ($N=40$). The $10.0\%$ threshold permits at most $\lfloor 0.10 \times 40 \rfloor = 4$ false positives.
   - *Gate Activation with Empty Shortlist Justification:* A gate activation with an empty shortlist is counted as a false positive because triggering the gate represents an erroneous decision to invoke routing, consuming compute and signaling a false alarm.
   - *Abstention Treatment:* Abstention (gate inactive and empty shortlist) is a true negative (0 in numerator).
2. **Required-Skill End-to-End Macro Recall@8 Constraint:**
   $$\text{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|\mathcal{S}_p \cap \text{top8}(p)|}{|\mathcal{S}_p|} \ge \mathbf{90.0\%} \quad (|\mathcal{P}_{\text{req}}| = 25)$$
   - *Numerator:* Sum of per-prompt recall fractions across all 25 required-skill prompts (15 single-skill + 10 multi-skill).
   - *Denominator:* Total count of required-skill prompts ($N=25$).
   - *Abstention Treatment:* Abstention yields per-prompt recall = 0.0.

### 2. Runtime Requirement:
3. **P95 Latency Constraint:** End-to-end routing latency must satisfy $\text{P95} \le \mathbf{50.0\text{ ms}}$ on single-threaded CPU across all 8,000 timed invocations.

### 3. Supplementary Diagnostic Metrics (Not Hard Feasibility Gates):
4. **Complete Multi-Skill Recall@8 ($\text{CMSR@8}$):**
   $$\text{CMSR@8} = \frac{|\{p \in \mathcal{P}_{\text{multi}} \mid \mathcal{S}_p \subseteq \text{top8}(p)\}|}{|\mathcal{P}_{\text{multi}}|} \quad (|\mathcal{P}_{\text{multi}}| = 10)$$
   - Evaluated as a diagnostic indicator of multi-skill retrieval saturation. A target of $\ge 90.0\%$ is tracked as a design goal, but is **not** a mandatory feasibility gate.
5. **Required-Skill Prompt Coverage Rate:**
   $$\text{Coverage Rate} = \frac{|\{p \in \mathcal{P}_{\text{req}} \mid |\mathcal{S}_p \cap \text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{req}}|} \quad (|\mathcal{P}_{\text{req}}| = 25)$$
6. **Operational Capability-Gap Injection Rate:**
   $$\text{CapGap Injection Rate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor |\text{top8}(p)| > 0\}|}{|\mathcal{P}_{\text{cap\_gap}}|} \quad (|\mathcal{P}_{\text{cap\_gap}}| = 10)$$
7. **Cross-Provider False-Positive Rate ($\text{CPFPR}$):**
   $$\text{CPFPR} = \frac{|\{p \in \mathcal{P}_{\text{single\_ext}} \mid \exists s \in \text{top8}(p) \text{ s.t. } s \text{ is a GCP skill}\}|}{|\mathcal{P}_{\text{single\_ext}}|} \quad (|\mathcal{P}_{\text{single\_ext}}| = 10)$$
   - *Population:* Prompts targeting non-GCP cloud technologies without multi-cloud intent ($N=10$).
   - *False Activation:* Inclusion of any GCP skill (`gcloud`, `google-cloud-recipe-auth`, `google-cloud-recipe-onboarding`, `retrieving-developer-knowledge`) in the top 8.
8. **Cross-Provider Relevant-Skill Recall@8 ($\text{CPRR@8}$):**
   $$\text{CPRR@8} = \frac{1}{|\mathcal{P}_{\text{cross\_prov}}|} \sum_{p \in \mathcal{P}_{\text{cross\_prov}}} \frac{|\mathcal{S}_p \cap \text{top8}(p)|}{|\mathcal{S}_p|} \quad (|\mathcal{P}_{\text{cross\_prov}}| = 5)$$
   - *Population:* Multi-cloud, comparison, and migration queries where GCP skills are legitimately required ($N=5$).
   - *Diagnostic Role:* Tracks whether provider discrimination over-suppresses valid target skills on cross-cloud workflows. Not a hard gate.

---

## 9. Pre-Registered Configuration Grid (8 Pipeline Families, 110 Configurations)

The evaluation grid pre-registers **8 distinct pipeline families** across standalone ablations and cumulative integrations, totaling exactly **110 configurations**:

| Family # | Pipeline ID | Architectural Description | Tested Grid / Parameter Enumeration | Config Count | Purpose |
|:---:|:---|:---|:---|:---:|:---|
| **1** | **`Pipe_0_Baseline`** | Phase 1.6 Dual BM25 + Canonical RRF ($k=60$) | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0]$ | **7** | Benchmark reference baseline |
| **2** | **`Pipe_A_PhraseAlone`** | Baseline + Candidate A (Phrase Matching) | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5 values)} \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \text{ (3 values)}$ | **15** | Standalone ablation for Phrase Match ($5 \times 3 = 15$) |
| **3** | **`Pipe_B_MetadataAlone`** | Baseline + Candidate B (Scoped Metadata Index) | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]$ | **7** | Standalone ablation for Metadata Scoping (7 values) |
| **4** | **`Pipe_C_ProviderAlone`** | Baseline + Candidate C (Provider Filter) | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5 values)} \times \text{Mode} \in [\text{Strict}, \text{Soft}] \text{ (2 values)}$ | **10** | Standalone ablation for Provider Filter ($5 \times 2 = 10$) |
| **5** | **`Pipe_D_DiverseAlone`** | Baseline + Candidate D (Diverse RRF) | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5 values)} \times \text{Cap} \in [1, 2, 3] \text{ (3 values)}$ | **15** | Standalone ablation for Diversity Pooling ($5 \times 3 = 15$) |
| **6** | **`Pipe_BA_Phrase`** | Candidates B + A | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7 values)} \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \text{ (3 values)}$ | **21** | Cumulative Stage 1: Metadata + Phrase ($7 \times 3 = 21$) |
| **7** | **`Pipe_BAC_Provider`** | Candidates B + A + C | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7 values)} \times W_{\text{phrase}} \in [10.0, \text{Bypass}] \text{ (2 values)} \times \text{Strict}$ | **14** | Cumulative Stage 2: Adding Provider Check ($7 \times 2 = 14$) |
| **8** | **`Pipe_BACD_Full`** | Full Hybrid: Candidates B + A + C + D | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7 values)} \times \text{Bypass} \times \text{Strict} \times \text{Cap} \in [1, 2, 3] \text{ (3 values)}$ | **21** | Cumulative Stage 3: Full Hybrid Pipeline ($7 \times 3 = 21$) |
| **Total**| **8 Pipeline Families** | **Pre-Registered Grid** | $\sum = 7 + 15 + 7 + 10 + 15 + 21 + 14 + 21 = \mathbf{110}$ | **110** | **Complete Rigorous Evaluation** |

---

## 10. Operational Latency Benchmarking Protocol

To strictly separate theoretical analytical estimates from measured empirical values:
1. **Benchmark Platform:** Standard developer workstation (Windows 11 / AMD64), Python 3.14.
2. **Timing Boundary:** Measures strictly the `router.route(query_text)` call (query string in to top-8 shortlist out).
3. **Index Loading Demarcation:** Index and dictionary loading are measured separately as **Cold-Start Initialization Latency** and excluded from per-query benchmarks.
4. **Execution Protocol & Equal Query Weighting:**
   - 20 warm-up queries to pre-populate OS disk caches and Python byte-code structures.
   - 100 consecutive measurement trials per query across all 80 queries in the tuning set ($8,000$ timed invocations per configuration). Each query receives equal measurement weight ($1/80$).
   - Timing recorded at nanosecond resolution via `time.perf_counter_ns()`.
   - Python garbage collection disabled (`gc.disable()`) during timed loops to prevent GC jitter from skewing latency percentiles; `gc.enable()` and `gc.collect()` run between configurations.
5. **Statistical Latency Metric Calculation:**  
   Across sorted timing array $L_{\text{sorted}} = [l_1, \dots, l_{8000}]$:
   - $\text{Mean} = \frac{1}{8000} \sum_{i=1}^{8000} l_i$
   - $\text{Median (P50)} = L_{\text{sorted}}[4000]$
   - $\text{P95} = L_{\text{sorted}}[7600]$
   - $\text{P99} = L_{\text{sorted}}[7920]$
   - $\text{Max} = L_{\text{sorted}}[8000]$
6. **Hard Latency Constraint:** P95 latency must be strictly $\le 50.0$ ms. Any candidate exceeding 50.0 ms is automatically rejected.
7. **Timer Resolution vs Accuracy:** While `time.perf_counter_ns()` provides nanosecond resolution, measurement accuracy is bounded by OS thread scheduling and clock governor jitter to approximately $\pm 0.1$ ms.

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

### 1. Mandatory Feasibility Thresholds:
A candidate configuration from the 110-configuration grid will be eligible for Phase 1.7 confirmation **if and only if**:
1. $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ (on $\mathcal{P}_{\text{neg}}$, $N=40$).
2. $\text{Macro Recall@8} \ge 90.0\%$ (on $\mathcal{P}_{\text{req}}$, $N=25$).
3. $\text{P95 Latency} \le 50.0\text{ ms}$ (across 8,000 invocations).

### 2. Multi-Candidate Deterministic Tie-Breaking Hierarchy:
If multiple configurations meet all three mandatory criteria, the winning candidate is selected via the following strict priority hierarchy:
1. **Highest Multi-Skill Recall:** Maximizing Complete Multi-Skill Recall ($\text{CMSR@8}$) on $\mathcal{P}_{\text{req\_multi}}$.
2. **Lowest Cross-Provider False Positives:** Minimizing $\text{CPFPR}$ on $\mathcal{P}_{\text{cap\_gap}}$.
3. **Highest Cross-Provider Skill Preservation:** Maximizing $\text{CPRR@8}$ on $\mathcal{P}_{\text{cross\_prov}}$.
4. **Lowest Runtime Latency:** Minimizing P95 latency.
5. **Lowest Architectural Complexity:** Standalone or 2-component pipelines preferred over 4-component pipelines if performance metrics are identical.

### 3. Failure Handling When No Candidate Passes:
If no configuration satisfies both quality gates and the latency constraint, the experiment concludes with a formal `PHASE_2_FEASIBILITY_FAILURE` report. No feasibility targets may be relaxed, no configurations may be added post-hoc, and no prompts may be pruned. Candidate E (local neural model) will then be considered under a newly authorized architecture cycle.

---

## 13. Pre-Deployment Independent Confirmation Invariant

Development tuning dataset results **cannot and do not authorize production deployment**. 

Under all circumstances, the winning configuration must be frozen and evaluated against the **untouched, strictly blinded Phase 1.7 confirmation suite ($N=100+$)** with full human adjudication before any hook activation or production release is considered.
