# The Commandment: Phase 2 Experimental Readiness Audit Report (v1)

**Document ID:** `phase2_experimental_readiness_audit_report_v1`  
**Date (UTC):** `2026-10-25T11:30:00+00:00`  
**Author:** Independent Principal Retrieval Engineer, Methodology Auditor, and Reproducibility Reviewer  
**Status:** **COMPLETE & VERIFIED (READINESS DETERMINATION: READY FOR HUMAN APPROVAL)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  
**Substantive Protocol Verifier:** [`verify_phase2_protocol_v5.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/verify_phase2_protocol_v5.py)  
**Prior Protocol:** [`phase2_architecture_experiment_protocol_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v4.md)  
**Prior Launch Audit Report:** [`phase2_dataset_launch_audit_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_dataset_launch_audit_report_v1.md)  
**Active Decision Log:** [`phase1_6_calibration_decision_log_v19.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v19.md)  
**Active Manifest:** [`phase1_6_calibration_manifest_v20.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v20.json)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary & Audit Mandate

Acting as the independent principal retrieval engineer, experimental-methodology auditor, and reproducibility reviewer for The Commandment, an exhaustive technical and methodological audit was conducted to determine whether Phase 2 is sufficiently specified and operationally reproducible to authorize development dataset authoring.

### Strict Execution Boundary Observed:
- **Zero Dataset Authoring:** Neither `phase2_tuning_prompts_v1.jsonl` nor `phase2_tuning_labels_v1.jsonl` was created or authored.
- **Zero Predictions or Sweeps:** No BM25 scoring, RRF ranking, candidate predictions, threshold sweeps, or benchmarks were run.
- **Phase 1.7 Blind Confirmation Intact:** The Phase 1.7 confirmation suite remains untouched, offline, and unaccessed.
- **Production Hook Disabled:** [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) remains strictly configured with `phase0-spike-hook.enabled = false`.
- **Feasibility Targets Unaltered:** Dual feasibility targets ($\text{FPR} \le 10.0\%$ and $\text{Macro Recall@8} \ge 90.0\%$) and latency budget ($\text{P95} \le 50.0$ ms) were preserved without post-hoc relaxation.

---

## 2. Baseline Verification and Historical Execution Review

### 2.1. Cryptographic Baseline Verification
All protected reference artifacts registered in Manifest v19 were verified against disk:
- `phase1_6_gate_calibration_protocol_v3.md`: `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c` (MATCH)
- `phase1_6_calibration_prompts_v2.jsonl`: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` (MATCH)
- `phase1_6_calibration_labels_final_v1.jsonl`: `3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545` (MATCH)
- `phase1_6_gate_calibration_results_v1.json`: `c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8` (MATCH)
- `phase1_6_gate_calibration_pareto_frontier_v1.json`: `27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5` (MATCH)
- `phase1_6_gate_failure_diagnosis_v1.md`: `019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72` (MATCH)
- `phase1_6_gate_failure_diagnosis_v2.md`: `a4155b4d95eb903e181a1b4b8447a75b05b644303a395768242733699c1bad22` (MATCH)
- `.agents/hooks.json`: `14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae` (MATCH, `enabled = false`)

### 2.2. Execution History Review of Past Failures and Fixes
1. **Turn Step 946 (Verifier v2 Check 5):** `verify_phase2_protocol_v2.py` failed when string searching for `"10.0%"` and `"90.0%"` because the markdown text escaped percent signs in KaTeX math (`10.0\%` and `90.0\%`). *Resolution:* Verifiers were upgraded to test both formatted math expressions and plaintext.
2. **Turn Step 980 / 1003 (Heading Mismatch):** Verifier Check 6 searched for `"Query-Specific Phrase Tuning"` while the document heading was refined to `"Prompt-Specific Alias Engineering"`. *Resolution:* Terminology was standardized.
3. **Turn Step 1012 (Verifier v4 Check 4):** `verify_phase2_protocol_v4.py` failed looking for literal `FPR_no_skill` because the markdown table row was formatted in KaTeX math as `**$\text{FPR}_{\text{no\_skill}}$**`. *Resolution:* Pattern was updated to match both LaTeX formatted and plaintext representations.
4. **PowerShell Quote/Variable Interpolation:** Inline PowerShell commands with `$` were interpreted as environment variables, corrupting one-liner scripts. *Resolution:* All verifier and manifest tasks now run via standalone Python script files.

---

## 3. Substantive Audit of the 80-Prompt Design & Labeling Specification

### 3.1. Primary Partition Reconciliation ($N = 80$)
The 80 tuning prompts are divided into **5 mutually exclusive, collectively exhaustive primary categories**:

$$\mathcal{D}_{\text{tune}} = \mathcal{P}_{\text{neg}} \uplus \mathcal{P}_{\text{req\_single}} \uplus \mathcal{P}_{\text{req\_multi}} \uplus \mathcal{P}_{\text{cap\_gap}} \uplus \mathcal{P}_{\text{cross\_prov}}$$

$$\sum N_i = 40 + 15 + 10 + 10 + 5 = \mathbf{80}$$

- **`NEGATIVE_CONTROL` ($\mathcal{P}_{\text{neg}}$, $N=40$):** General programming, shell scripting, algorithms, OS tasks where no skill should be triggered. Expected output: empty shortlist.
- **`REQUIRED_SINGLE` ($\mathcal{P}_{\text{req\_single}}$, $N=15$):** Explicit single-skill requests with natural phrasing.
- **`REQUIRED_MULTI` ($\mathcal{P}_{\text{req\_multi}}$, $N=10$):** Complex workflows requiring 2+ distinct complementary skills.
- **`CAPABILITY_GAP` ($\mathcal{P}_{\text{cap\_gap}}$, $N=10$):** Out-of-catalog tools/services (AWS, Azure, Terraform, Snowflake, Datadog) where no catalog skill exists. Expected output: complete abstention; zero injection of catalog GCP skills.
- **`CROSS_PROVIDER_EDGE` ($\mathcal{P}_{\text{cross\_prov}}$, $N=5$):** Multi-cloud, comparison, and migration queries where GCP skills are legitimately relevant.

### 3.2. Ground-Truth Labeling & Freezing Specifications (Codified in Protocol v5 Section 6.3)
1. **Catalog Capability Grounding:** Ground-truth required skills ($\mathcal{S}_p$) must be established based strictly on capabilities documented in installed catalog `SKILL.md` files. If a skill does not explicitly document capability for a task, it cannot be labeled as required.
2. **`NO_SKILL_NEEDED` Assignment:** Assigned exclusively to $\mathcal{P}_{\text{neg}}$ ($N=40$). Denotes general developer tasks where no skill should be retrieved ($\mathcal{S}_p = \emptyset$).
3. **Capability Gap vs Negative Control Demarcation:**
   - $\mathcal{P}_{\text{neg}}$ prompts do not request specialized external cloud tooling.
   - $\mathcal{P}_{\text{cap\_gap}}$ prompts explicitly request non-catalog external platforms. $\mathcal{S}_p = \emptyset$ (abstention required). Emitting a catalog GCP skill is classified as a cross-provider intrusion.
4. **Terraform Provider-Specific Labeling Rule:** Terraform queries are **not automatically capability gaps**. If a Terraform query targets GCP infrastructure (`google_compute_instance`), GCP catalog skills are legitimate. If it targets AWS (`aws_s3_bucket`) or Azure, it represents an external capability gap.
5. **Cross-Provider and Migration Query Labeling:** In $\mathcal{P}_{\text{cross\_prov}}$ ($N=5$), queries involving migration to GCP or comparison with GCP legitimately require relevant GCP catalog skills, which are populated in $\mathcal{S}_p$.
6. **Independent Adjudication and Freezing:** All 80 prompts and their proposed ground-truth labels must be independently audited and adjudicated by a human reviewer prior to any grid sweeps or pipeline executions. Once approved, `phase2_tuning_prompts_v1.jsonl` and `phase2_tuning_labels_v1.jsonl` are cryptographically hashed and registered in the calibration manifest.

---

## 4. Substantive Metric & Evaluation Population Audit

### 4.1. Formal Top-Eight Set Notation
To eliminate slicing ambiguities, the top-eight retrieved skill set is mathematically defined across all metrics as:
$$\text{top8}(p) = \{s_i \in \text{shortlist}_p \mid 1 \le i \le \min(8, |\text{shortlist}_p|)\} = \text{shortlist}_p[0:8]$$

### 4.2. Metric Specifications, Populations, and Denominators

| Metric Identifier | Mathematical Definition | Evaluation Population | Denominator | Target / Classification |
|:---|:---|:---|:---:|:---|
| **$\text{FPR}_{\text{no\_skill}}$** | $\frac{\|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor \|\text{top8}(p)\| > 0\}\|}{\|\mathcal{P}_{\text{neg}}\|}$ | $\mathcal{P}_{\text{neg}}$ | **40** | **Mandatory Feasibility Gate** ($\le 10.0\%$, $\le 4 / 40$) |
| **$\text{Macro Recall@8}$** | $\frac{1}{\|\mathcal{P}_{\text{req}}\|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{\|\mathcal{S}_p \cap \text{top8}(p)\|}{\|\mathcal{S}_p\|}$ | $\mathcal{P}_{\text{req}} = \mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$ | **25** | **Mandatory Feasibility Gate** ($\ge 90.0\%$) |
| **$\text{P95 Latency}$** | 95th percentile over sorted 8,000 runs | $\mathcal{D}_{\text{tune}}$ (80 queries $\times$ 100 trials) | **80** | **Mandatory Runtime Constraint** ($\le 50.0$ ms) |
| **$\text{CMSR@8}$** | $\frac{\|\{p \in \mathcal{P}_{\text{multi}} \mid \mathcal{S}_p \subseteq \text{top8}(p)\}\|}{\|\mathcal{P}_{\text{multi}}\|}$ | $\mathcal{P}_{\text{req\_multi}}$ | **10** | Supplementary Diagnostic Metric (Subset of $\mathcal{P}_{\text{req}}$) |
| **$\text{Coverage Rate}$** | $\frac{\|\{p \in \mathcal{P}_{\text{req}} \mid \|\mathcal{S}_p \cap \text{top8}(p)\| > 0\}\|}{\|\mathcal{P}_{\text{req}}\|}$ | $\mathcal{P}_{\text{req}}$ | **25** | Supplementary Diagnostic Metric |
| **$\text{CapGap Injection}$** | $\frac{\|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor \|\text{top8}(p)\| > 0\}\|}{\|\mathcal{P}_{\text{cap\_gap}}\|}$ | $\mathcal{P}_{\text{cap\_gap}}$ | **10** | Supplementary Diagnostic Metric |
| **$\text{CPFPR}$** | $\frac{\|\{p \in \mathcal{P}_{\text{single\_ext}} \mid \exists s \in \text{top8}(p) \text{ s.t. } s \text{ is GCP}\}\|}{\|\mathcal{P}_{\text{single\_ext}}\|}$ | $\mathcal{P}_{\text{single\_ext}} \equiv \mathcal{P}_{\text{cap\_gap}}$ | **10** | Supplementary Diagnostic Metric |
| **$\text{CPRR@8}$** | $\frac{1}{\|\mathcal{P}_{\text{cross\_prov}}\|} \sum_{p \in \mathcal{P}_{\text{cross\_prov}}} \frac{\|\mathcal{S}_p \cap \text{top8}(p)\|}{\|\mathcal{S}_p\|}$ | $\mathcal{P}_{\text{cross\_prov}}$ | **5** | Supplementary Diagnostic Metric (Preserves cross-cloud GCP skills) |

### 4.3. Gate Activation with Empty Shortlist Justification
Counting $\text{gate\_active}_p \lor |\text{top8}(p)| > 0$ as a false positive is explicitly justified: triggering the scalar gate on a negative control represents an erroneous dispatch decision that incurs unnecessary downstream routing computation and signals a false activation, even if subsequent filters truncate the shortlist to zero.

---

## 5. Substantive Cross-Provider Evaluation Audit

### 5.1. Addition of Cross-Provider Relevant-Skill Recall ($\text{CPRR@8}$)
Protocol v4 lacked an explicit metric to track whether provider discrimination over-suppressed valid catalog skills on multi-cloud, comparison, and migration queries. Protocol v5 adds **Supplementary Cross-Provider Relevant-Skill Recall@8 ($\text{CPRR@8}$)**:
- Evaluated strictly on $\mathcal{P}_{\text{cross\_prov}}$ ($N=5$).
- Measures whether the required GCP catalog skills ($\mathcal{S}_p$) for migration targets or comparison subjects are retained in $\text{top8}(p)$.
- Classified as a **supplementary diagnostic metric** (not a hard feasibility gate).

### 5.2. Provider-Filter Rules (Candidate C)
- **Two-Condition Evaluation:** Provider filtering activates only if at least one recognized cloud entity (AWS, Azure, GCP, Terraform, Snowflake) is present.
- **Contextual Bypass:** Provider suppression is disengaged if $\ge 2$ cloud entities appear OR multi-word comparison/migration phrases appear (`"migrate to"`, `"migration from"`, `"export to"`, `"compare with"`, `"versus"`, `"across clouds"`, `"multi-cloud"`, `"sync between"`, `"sync with"`).
- **Prohibited Bare Unigrams:** Single unigrams (`sync`, `both`, `and`, `to`) are strictly prohibited as isolated bypass triggers (e.g. preventing Go `sync.Cond` from bypassing).
- **Negative Context Parsing:** Negation phrases (`"not gcloud"`, `"do not use aws"`, `"without azure"`) invert positive matching.

---

## 6. Substantive Anti-Leakage Audit

1. **Algorithm:** Lowercase, regex `[^a-z0-9\s]` to space, whitespace collapse, unigram tokenization.
2. **Bounds:** $\max_{P_{1.6}} J(P_{\text{cand}}, P_{1.6}) < 0.70$ and $|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = 0$ against all 121 frozen Phase 1.6 prompts.
3. **Audit Trail:** Rejections must be logged to `rejection_audit_trail_v1.jsonl` with structured metadata.
4. **Prohibition of Prompt-Specific Alias Engineering:** Aliases must derive from official `SKILL.md` files; targeting individual calibration prompts (`CAL-41`, `CAL-65`, etc.) is strictly forbidden.
5. **Lexical Overlap vs. Semantic Paraphrase Assessment:**  
   Lexical bounds ($J < 0.70$, 4-gram $= 0$) prevent verbatim or near-verbatim copying, but cannot detect semantic paraphrases (e.g. synonym substitution). Protocol v5 mandates an **independent qualitative semantic audit** during human adjudication to verify operational variance.

---

## 7. Concrete Programmatic Enumeration of the 110 Configurations

The 110 configurations were programmatically enumerated from the concrete parameter values in Protocol v5:

```python
# Reconstructed Grid Summary:
# Family 1: Pipe_0_Baseline (7 configs): tau in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0]
# Family 2: Pipe_A_PhraseAlone (15 configs): tau in [6.0..10.0] (5) x W_phrase in [5.0, 10.0, Bypass] (3)
# Family 3: Pipe_B_MetadataAlone (7 configs): tau in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] (7)
# Family 4: Pipe_C_ProviderAlone (10 configs): tau in [6.0..10.0] (5) x Mode in [Strict, Soft] (2)
# Family 5: Pipe_D_DiverseAlone (15 configs): tau in [6.0..10.0] (5) x Cap in [1, 2, 3] (3)
# Family 6: Pipe_BA_Phrase (21 configs): tau in [4.0..10.0] (7) x W_phrase in [5.0, 10.0, Bypass] (3)
# Family 7: Pipe_BAC_Provider (14 configs): tau in [4.0..10.0] (7) x W_phrase in [10.0, Bypass] (2) x Strict (1)
# Family 8: Pipe_BACD_Full (21 configs): tau in [4.0..10.0] (7) x Bypass (1) x Strict (1) x Cap in [1, 2, 3] (3)
# Total: 7 + 15 + 7 + 10 + 15 + 21 + 14 + 21 = 110 unique configurations.
```

- Every configuration has an explicit, deterministic ID.
- Zero duplicate combinations.
- The drafting phrase `"Optimal tau (7)"` was completely eliminated; Family 8 explicitly uses $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]$ (7 discrete values).
- Canonical RRF $k=60$ is preserved across all pipelines.

---

## 8. Candidate Selection Hierarchy & Failure Handling Audit

1. **Mandatory Conditions:** $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ (on 40 negative controls), $\text{Macro Recall@8} \ge 90.0\%$ (on 25 required prompts), and $\text{P95 Latency} \le 50.0\text{ ms}$.
2. **Deterministic 5-Level Tie-Breaking Hierarchy:**
   - Level 1: Highest Complete Multi-Skill Recall ($\text{CMSR@8}$) on $\mathcal{P}_{\text{req\_multi}}$.
   - Level 2: Lowest Cross-Provider False-Positive Rate ($\text{CPFPR}$) on $\mathcal{P}_{\text{cap\_gap}}$.
   - Level 3: Highest Cross-Provider Relevant-Skill Recall ($\text{CPRR@8}$) on $\mathcal{P}_{\text{cross\_prov}}$.
   - Level 4: Lowest P95 Latency.
   - Level 5: Lowest Architectural Complexity (fewer active pipeline components).
3. **Failure Handling When No Candidate Passes:** If zero configurations meet mandatory criteria, the experiment reports `PHASE_2_FEASIBILITY_FAILURE` and stops. No targets may be relaxed, and no prompts may be pruned.
4. **Latency Breach Rejection:** Any candidate passing quality criteria but exceeding 50.0 ms is classified as `LATENCY_BREACH_REJECTED`.
5. **Pareto Frontier:** Computed over 4 dimensions: minimizing $\text{FPR}$, maximizing $\text{Macro Recall@8}$, minimizing $\text{CapGap Injection}$, and minimizing $\text{P95 Latency}$.
6. **Confirmation Invariant:** Development-set performance cannot authorize production deployment; winning configuration must be frozen and evaluated against Phase 1.7 blind confirmation suite ($N=100+$).

---

## 9. Runtime Measurement Methodology Audit

- **Operation Timed:** Strictly `router.route(query_text)` (query string in to top-8 shortlist out).
- **Index Initialization:** Measured separately as **Initialization Latency** and excluded from routing benchmarks.
- **Platform:** Windows 11 / AMD64, Python 3.14 single-threaded CPU.
- **Execution Protocol:** 20 warm-up runs; 100 consecutive timed trials per query across all 80 queries ($8,000$ timed runs per configuration).
- **Equal Weighting & Percentile Math:** Each query contributes exactly 100 trials ($1/80$ weight). Percentiles computed over sorted array $L_{\text{sorted}}[8000]$: P50 at index 4000, P95 at index 7600, P99 at index 7920, Max at index 8000.
- **Garbage Collection:** `gc.disable()` during timed loops; `gc.enable()` and `gc.collect()` run between configurations.
- **Resolution vs. Accuracy:** Sub-microsecond timer resolution noted; OS scheduling governor bounds accuracy to $\pm 0.1$ ms.

---

## 10. Substantive Verifier Specifications (`verify_phase2_protocol_v5.py`)

The verifier executes 11 substantive, programmatic validation checks:
1. Validates all 8 protected baseline hashes and hooks state (`phase0-spike-hook.enabled = false`).
2. Validates presence and required sections in readiness audit report v1.
3. Validates all 13 core sections in Protocol v5.
4. Programmatically parses Section 6.1 table and asserts $\sum N_i = 80$.
5. Programmatically parses Section 6.2 table and asserts denominators for all 8 metrics ($N_{\text{neg}}=40, N_{\text{req}}=25, N_{\text{multi}}=10, N_{\text{coverage}}=25, N_{\text{cap}}=10, N_{\text{cpfpr}}=10, N_{\text{cprr}}=5, N_{\text{latency}}=80$).
6. Verifies exact top-eight set notation ($\text{top8}(p) = \text{shortlist}_p[0:8]$).
7. Verifies anti-leakage regex, Jaccard $< 0.70$, 4-gram $= 0$, audit logging, and qualitative semantic review requirement.
8. Programmatically enumerates the 110 configurations from concrete parameters, asserting uniqueness and family counts (7, 15, 7, 10, 15, 21, 14, 21).
9. Verifies feasibility targets, 5-level tie-breaking hierarchy, and failure reporting on zero passing candidates.
10. Verifies latency benchmarking protocol (8,000 runs, equal weighting, percentile calculations, `gc.disable()`).
11. Confirms Phase 1.7 confirmation suite is unexecuted and absent from the active calibration directory.

---

## 11. Final Determination

**Final Readiness Determination:** **A. READY FOR HUMAN APPROVAL**

### Evidence Supporting Readiness:
1. **Mathematical Completeness:** Primary partitions sum to exactly 80 unique prompts, and all 8 evaluation metrics have explicit, non-overlapping denominators.
2. **Operational Reproducibility:** Anti-leakage screening algorithm, contiguous 4-gram bounds, and rejection audit logging are deterministic and fully specified.
3. **Airtight Grid Enumeration:** The 110 configurations across 8 pipeline families are explicitly enumerated with zero post-hoc selections.
4. **Clear Decision Rules:** Acceptance criteria, 5-level tie-breaking hierarchy, latency measurement math, and stop conditions on failure are unambiguous.
5. **Preserved Invariants:** Frozen baselines remain cryptographically intact, Phase 1.7 confirmation remains strictly offline, and the production hook remains disabled.

### Decisions Submitted for Human Authorization:
1. Formally adopt Phase 2 Architecture Experiment Protocol v5 ([`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)).
2. Authorize the authoring of the 80 candidate prompts and proposed ground-truth labels under the pre-registered partitions and anti-leakage screening rules.
