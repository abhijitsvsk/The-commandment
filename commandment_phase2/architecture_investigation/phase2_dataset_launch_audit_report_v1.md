# The Commandment: Phase 2 Dataset Launch Gate Methodology & Specification Audit Report (v1)

**Document ID:** `phase2_dataset_launch_audit_report_v1`  
**Date (UTC):** `2026-10-25T10:45:00+00:00`  
**Author:** Independent Experimental-Methodology Auditor  
**Status:** **COMPLETE & VERIFIED (AUTHORIZATION GATE READY FOR HUMAN APPROVAL)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Successor Protocol:** [`phase2_architecture_experiment_protocol_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v4.md)  
**Protocol Verifier:** [`verify_phase2_protocol_v4.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/verify_phase2_protocol_v4.py)  
**Prior Protocol:** [`phase2_architecture_experiment_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v3.md)  
**Active Decision Log:** [`phase1_6_calibration_decision_log_v18.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v18.md)  
**Active Manifest:** [`phase1_6_calibration_manifest_v19.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v19.json)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary and Role

Acting as the independent experimental-methodology auditor for The Commandment, an exhaustive audit was conducted on the Phase 2 Architecture Experiment Protocol v3 (`phase2_architecture_experiment_protocol_v3.md`), its verifier (`verify_phase2_protocol_v3.py`), and the active calibration manifest (`phase1_6_calibration_manifest_v18.json`) prior to authorizing the authoring of the Phase 2 Development Tuning Dataset ($N=80$).

This audit evaluated three pre-dataset launch concerns mandated by project governance:
1. **80-Prompt Allocation & Subsets:** Mathematical reconciliation of unique prompt counts, formal specification of mutually exclusive partitions vs. metric evaluation subsets, and exact denominator definitions.
2. **Anti-Leakage Reproducibility:** Procedural rigor of text normalization, unigram tokenization, contiguous 4-gram generation, overlap bounds against all 121 Phase 1.6 prompts, rejection audit logging, and safeguards against prompt-specific alias engineering.
3. **Exact Configuration Grid Enumeration:** Inspection of all 8 pipeline families, formal resolution of the drafting phrase `"Optimal tau (7)"` in Family 8 (`Pipe_BACD_Full`) into explicit pre-registered values ($\tau_{\text{meta}} \in [4.0..10.0]$), and mathematical reconstruction of exactly 110 unique configurations without post-hoc selection.

All three concerns have been formally resolved in successor protocol [`phase2_architecture_experiment_protocol_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v4.md) and independently verified by [`verify_phase2_protocol_v4.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/verify_phase2_protocol_v4.py).

---

## 2. Pre-Dataset Launch Concern 1: 80-Prompt Allocation & Subsets

### 2.1. Unique Prompt Partition Reconciliation ($N = 80$)
To prevent double-counting or ambiguity during prompt authoring, the Phase 2 Development Tuning Dataset ($N=80$) is partitioned into **five mutually exclusive, collectively exhaustive primary categories**:

$$\mathcal{D}_{\text{tune}} = \mathcal{P}_{\text{neg}} \uplus \mathcal{P}_{\text{req\_single}} \uplus \mathcal{P}_{\text{req\_multi}} \uplus \mathcal{P}_{\text{cap\_gap}} \uplus \mathcal{P}_{\text{cross\_prov}}$$

| Primary Partition ID | Partition Class Description | Unique Prompt Count ($N_i$) | Mutual Exclusivity Status | Expected Catalog Route Behavior |
|:---|:---|:---:|:---|:---|
| **$\mathcal{P}_{\text{neg}}$** | Negative Controls (general coding, algorithms, local shell, Git, OS tasks requiring no skill) | **40** | Mutually exclusive from all required and external prompts | Complete Abstention (empty shortlist; gate inactive) |
| **$\mathcal{P}_{\text{req\_single}}$** | Single Required Skill (explicit single-skill tasks with diverse natural phrasing) | **15** | Mutually exclusive from multi-skill, negative, and external prompts | Route top-1 skill matching request |
| **$\mathcal{P}_{\text{req\_multi}}$** | Multi Required Skills (complex workflows requiring 2+ distinct complementary skills) | **10** | Mutually exclusive from single-skill, negative, and external prompts | Route all required complementary skills into top 8 |
| **$\mathcal{P}_{\text{cap\_gap}}$** | Capability Gaps / Single External Provider (AWS, Azure, Terraform, Snowflake, Datadog tasks) | **10** | Mutually exclusive from negative controls, required skills, and cross-provider | Complete Abstention (suppress unrequested GCP skills) |
| **$\mathcal{P}_{\text{cross\_prov}}$** | Cross-Provider Edge Cases (multi-cloud, migrations, side-by-side cloud comparisons) | **5** | Mutually exclusive from single-provider, negative, and pure catalog queries | Contextual Bypass (permit legitimate GCP skills) |
| **Total Unique Prompts** | | **$N = 80$** | **$\sum_{i} N_i = 40 + 15 + 10 + 10 + 5 = \mathbf{80}$** | **Exact Mathematical Parity** |

### 2.2. Evaluation Subsets and Metric Denominator Mapping
Metrics operate on specific, pre-registered projections of the dataset. The table below formally defines every metric's denominator, its exact evaluation subset, and whether it represents a strict subset or disjoint set:

| Evaluation Metric | Role / Classification | Mathematical Definition | Evaluation Subset ($S_{\text{eval}}$) | Subset Relationship | Exact Denominator |
|:---|:---|:---|:---|:---|:---:|
| **$\text{FPR}_{\text{no\_skill}}$** | **Mandatory Feasibility Gate** ($\le 10.0\%$) | $\frac{\|\{p \in \mathcal{P}_{\text{neg}} \mid \text{gate\_active}_p \lor \|\text{shortlist}_p\| > 0\}\|}{\|\mathcal{P}_{\text{neg}}\|}$ | $\mathcal{P}_{\text{neg}}$ | Disjoint from all other categories | **40** |
| **$\text{Macro Recall@8}$** | **Mandatory Feasibility Gate** ($\ge 90.0\%$) | $\frac{1}{\|\mathcal{P}_{\text{req}}\|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{\|\mathcal{S}_p \cap \text{shortlist}_p[0..8]\|}{\|\mathcal{S}_p\|}$ | $\mathcal{P}_{\text{req}} = \mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$ | Exact union of single and multi required prompts | **25** ($15 + 10$) |
| **$\text{CMSR@8}$** | Supplementary Diagnostic Metric | $\frac{\|\{p \in \mathcal{P}_{\text{multi}} \mid \mathcal{S}_p \subseteq \text{shortlist}_p[0..8]\}\|}{\|\mathcal{P}_{\text{multi}}\|}$ | $\mathcal{P}_{\text{req\_multi}}$ | **Strict subset** of $\mathcal{P}_{\text{req}}$ ($10 \subset 25$); NOT counted twice in $N=80$ | **10** |
| **$\text{Coverage Rate}$** | Supplementary Diagnostic Metric | $\frac{\|\{p \in \mathcal{P}_{\text{req}} \mid \|\mathcal{S}_p \cap \text{shortlist}_p[0..8]\| > 0\}\|}{\|\mathcal{P}_{\text{req}}\|}$ | $\mathcal{P}_{\text{req}}$ | Identical to Macro Recall population | **25** |
| **$\text{CapGap Injection}$** | Supplementary Diagnostic Metric | $\frac{\|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \text{gate\_active}_p \lor \|\text{shortlist}_p\| > 0\}\|}{\|\mathcal{P}_{\text{cap\_gap}}\|}$ | $\mathcal{P}_{\text{cap\_gap}}$ | Disjoint from negative controls and required skills | **10** |
| **$\text{CPFPR}$** | Supplementary Diagnostic Metric | $\frac{\|\{p \in \mathcal{P}_{\text{single\_ext}} \mid \exists s \in \text{shortlist}_p[0..8] \text{ s.t. } s \text{ is GCP}\}\|}{\|\mathcal{P}_{\text{single\_ext}}\|}$ | $\mathcal{P}_{\text{single\_ext}} \equiv \mathcal{P}_{\text{cap\_gap}}$ | Identical to $\mathcal{P}_{\text{cap\_gap}}$ ($N=10$); **zero overlap** with $\mathcal{P}_{\text{neg}}$ and $\mathcal{P}_{\text{req}}$ | **10** |
| **$\text{P95 Latency}$** | **Mandatory Runtime Constraint** ($\le 50.0$ ms) | 95th percentile of per-query latency across 100 trials | $\mathcal{D}_{\text{tune}}$ (Entire Dataset) | Full tuning set ($80 \times 100 = 8,000$ timed runs) | **80** |

---

## 3. Pre-Dataset Launch Concern 2: Anti-Leakage Reproducibility Audit

### 3.1. Text Normalization and Tokenization Algorithm
To guarantee exact mathematical determinism across independent verification agents, the text normalization pipeline is formally codified:
1. **Case Normalization:** String $S$ is converted to lowercase: $S_1 = S.\text{lower}()$.
2. **Punctuation Stripping:** All characters matching regular expression `[^a-z0-9\s]` are replaced with a single space: $S_2 = \text{re.sub}(r'[^a-z0-9\s]', ' ', S_1)$.
3. **Whitespace Normalization:** Contiguous whitespace characters are collapsed, and leading/trailing whitespace is stripped: $S_3 = ' '.\text{join}(S_2.\text{split}())$.
4. **Unigram Tokenization:** String $S_3$ is split on whitespace into token list $T(S) = [t_1, t_2, \dots, t_k]$.

### 3.2. Contiguous 4-Gram Generation
For any normalized token sequence $T(S) = [t_1, \dots, t_k]$ where $k \ge 4$, the set of contiguous 4-grams is defined as:
$$G_4(S) = \{(t_i, t_{i+1}, t_{i+2}, t_{i+3}) \mid 1 \le i \le k-3\}$$
If $k < 4$, $G_4(S) = \emptyset$.

### 3.3. Screening Against All 121 Frozen Phase 1.6 Calibration Prompts
Every candidate query $P_{\text{cand}}$ must be screened against **all 121 frozen prompts** in [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) (SHA-256: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e`).
- **Token Jaccard Bound:**
  $$J(P_{\text{cand}}, P_{1.6}) = \frac{|T(P_{\text{cand}}) \cap T(P_{1.6})|}{|T(P_{\text{cand}}) \cup T(P_{1.6})|}$$
  **Requirement:** $\max_{P_{1.6} \in \mathcal{D}_{1.6}} J(P_{\text{cand}}, P_{1.6}) < \mathbf{0.70}$.
- **Contiguous 4-Gram Overlap Bound:**
  $$|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = \mathbf{0} \quad \forall P_{1.6} \in \mathcal{D}_{1.6}$$
  *Whitelist Exception:* Common standard command-line idioms (e.g., `npm install --save-dev`, `git checkout -b feature`, `psql -h localhost -u`) registered in the pre-approved whitelist dictionary are exempt.

### 3.4. Rejection Audit Logging
Any candidate query that fails either the Jaccard threshold or the 4-gram overlap requirement must be permanently logged to `commandment_phase2/architecture_investigation/rejection_audit_trail_v1.jsonl` using the following schema:
```json
{
  "candidate_prompt": "string",
  "violating_phase1_6_id": "CAL-XX",
  "violating_phase1_6_text": "string",
  "jaccard_score": 0.000,
  "overlapping_4grams": [["w1", "w2", "w3", "w4"]],
  "rejection_reason": "JACCARD_BOUND_EXCEEDED" | "FOUR_GRAM_COLLISION",
  "timestamp_utc": "ISO-8601"
}
```

### 3.5. Prohibition Against Prompt-Specific Alias Engineering
Candidate A phrase dictionaries and Candidate B metadata triggers must represent broad, canonical domain concepts derived from official `SKILL.md` files. Crafting narrow query aliases specifically designed to match individual Phase 1.6 calibration prompts (`CAL-41`, `CAL-65`, `CAL-70`, `CAL-89`) without widespread functional applicability is strictly prohibited.

### 3.6. Risk Assessment of Zero 4-Gram Overlap on Natural Prompts
The audit evaluated whether $|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = 0$ is overly restrictive for natural developer queries.
- **Identified Risk:** Conversational boilerplate sequences (e.g. `"how do i use"`, `"what is the best"`, `"can you help me"`, `"in my react project"`) could trigger accidental 4-gram collisions against Phase 1.6 prompts.
- **Methodological Safeguard:** Rather than weakening the zero 4-gram constraint or silently bypassing it, Protocol v4 establishes that candidate prompts must employ varied natural sentence openings, and any genuine boilerplate collision must be documented in the rejection audit trail and submitted for human review before inclusion.

---

## 4. Pre-Dataset Launch Concern 3: Exact Configuration Grid Enumeration

### 4.1. Resolution of Drafting Ambiguity in Family 8 (`Pipe_BACD_Full`)
In Protocol v3 Section 9, Family 8 was listed as:
`Optimal tau (7) x Bypass x Strict x Cap in [1, 2, 3] (3) -> 7 x 3 = 21 configs`.
- **Audit Finding:** The word `"Optimal tau (7)"` introduced an ambiguity that could be interpreted as an un-enumerated post-hoc selection dependent on earlier ablation runs.
- **Reconciliation:** Candidate B's sweep grid across Families 3, 6, and 7 is explicitly defined as $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]$ (7 discrete values, step 1.0). The 21 configurations in Family 8 evaluate this exact 7-value threshold grid combined with Candidate A's `Bypass` mode, Candidate C's `Strict` provider check, and Candidate D's family diversity caps (`Cap` $\in [1, 2, 3]$):
  $$7 \times 1 \times 1 \times 3 = 21 \text{ configurations}$$
- **Resolution in Protocol v4:** The phrase `"Optimal tau (7)"` is replaced with the explicit parameter list:
  $$\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7 values)}$$
  eliminating all post-hoc selection ambiguities.

### 4.2. Exact Mathematical Reconstruction of the 110 Configurations
The table below completely enumerates every parameter combination across all 8 pipeline families:

| Family # | Pipeline ID | Architecture Components | Parameter Grid Enumeration | Total Configs |
|:---:|:---|:---|:---|:---:|
| **1** | **`Pipe_0_Baseline`** | Baseline Dual BM25 + Canonical RRF ($k=60$) | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0]$ | **7** |
| **2** | **`Pipe_A_PhraseAlone`** | Baseline + Candidate A | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5)} \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \text{ (3)}$ | **15** |
| **3** | **`Pipe_B_MetadataAlone`** | Baseline + Candidate B | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7)}$ | **7** |
| **4** | **`Pipe_C_ProviderAlone`** | Baseline + Candidate C | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5)} \times \text{Mode} \in [\text{Strict}, \text{Soft}] \text{ (2)}$ | **10** |
| **5** | **`Pipe_D_DiverseAlone`** | Baseline + Candidate D | $\tau_{\text{meta}} \in [6.0, 7.0, 8.0, 9.0, 10.0] \text{ (5)} \times \text{Cap} \in [1, 2, 3] \text{ (3)}$ | **15** |
| **6** | **`Pipe_BA_Phrase`** | Candidate B + A | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7)} \times W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}] \text{ (3)}$ | **21** |
| **7** | **`Pipe_BAC_Provider`** | Candidate B + A + C | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7)} \times W_{\text{phrase}} \in [10.0, \text{Bypass}] \text{ (2)} \times \text{Strict}$ | **14** |
| **8** | **`Pipe_BACD_Full`** | Full Hybrid (B + A + C + D) | $\tau_{\text{meta}} \in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] \text{ (7)} \times \text{Bypass} \times \text{Strict} \times \text{Cap} \in [1, 2, 3] \text{ (3)}$ | **21** |
| **Total**| **8 Pipeline Families** | **Pre-Registered Grid** | $\sum = 7 + 15 + 7 + 10 + 15 + 21 + 14 + 21 = \mathbf{110}$ | **110** |

All configurations are strictly distinct, pre-registered, and reproducible. Canonical RRF $k=60$ is preserved across all pipelines. Mandatory feasibility targets ($\text{FPR}_{\text{no\_skill}} \le 10.0\%$, $\text{Macro Recall@8} \ge 90.0\%$) remain unaltered.

---

## 5. Substantive Verifier Specifications (`verify_phase2_protocol_v4.py`)

Rather than relying on naive substring presence checks, the substantive verifier executes programmatic validations:
1. **Mathematical Partition Verification:** Programmatically parses Section 6 table, extracts partition counts ($40, 15, 10, 10, 5$), and asserts $\sum N_i = 80$.
2. **Evaluation Denominator Verification:** Asserts exact denominator mappings: $N_{\text{neg}}=40$, $N_{\text{req}}=25$, $N_{\text{multi}}=10$, $N_{\text{cap}}=10$, $N_{\text{cross}}=5$, and verifies that $\text{CMSR@8}$ is defined as a strict subset of required skills.
3. **Anti-Leakage Reproducibility Verification:** Verifies regex `[^a-z0-9\s]`, Jaccard threshold `< 0.70`, contiguous 4-gram zero overlap, rejection audit logging schema, and prohibition of query-specific aliases.
4. **Configuration Grid Parameter Verification:** Programmatically parses Section 9 table, extracts parameter lists for all 8 families, verifies Family 8 specifies explicit values $\tau_{\text{meta}} \in [4.0..10.0]$ (no "optimal tau" ambiguity), and computes $\sum = 110$.
5. **Feasibility Gate Immutability:** Verifies $\text{FPR} \le 10.0\%$ and $\text{Macro Recall@8} \ge 90.0\%$ remain mandatory feasibility gates.
6. **Platform Safety Invariants:** Verifies [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) has `phase0-spike-hook.enabled = false` and confirms Phase 1.7 confirmation suite is unexecuted and absent from the active directory.

---

## 6. Audit Verdict and Next Action

**Audit Verdict:** **LAUNCH GATE SPECIFICATION COMPLETED & VERIFIED.**  
All three pre-dataset launch concerns are fully resolved in Protocol v4. The 110-configuration grid, 80-prompt balanced allocation, metric denominators, and anti-leakage screening rules are mathematically sound, operationally reproducible, and ready for human authorization.

**Next Required Human Action:**  
Formally approve Phase 2 Architecture Experiment Protocol v4 ([`phase2_architecture_experiment_protocol_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v4.md)) to authorize the generation and anti-leakage audit of the Phase 2 Development Tuning Dataset ($N=80$).
