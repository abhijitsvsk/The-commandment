# The Commandment: Phase 2 Anti-Leakage Methodology & Screening Audit Report (v4)

**Document ID:** `phase2_anti_leakage_audit_report_v4`  
**Date (UTC):** `2026-10-29T12:45:00+00:00`  
**Author:** Independent Principal Retrieval Engineer and Methodology Auditor  
**Status:** **COMPLETE & VERIFIED (LEAKAGE SCREENING ZERO-VIOLATION CONFIRMED)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Candidate Prompts:** [`phase2_tuning_prompts_draft_v6.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v6.jsonl) (SHA-256: `7aa170f225527546e1fee0b1bd4b58d5560ce24ad62a66b3397ed55115aadb48`)  
**Proposed Labels:** [`phase2_tuning_labels_proposed_v11.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_proposed_v11.jsonl) (SHA-256: `ddcde4f534980cf72afb4589fc6f83bfd05bf5f73cafe1ee38ea7e396ba26db9`)  
**Frozen Reference Prompts ($N=121$):** [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) (SHA-256: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e`)  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  

---

## 1. Executive Summary

This report documents the independent anti-leakage audit of the revised Phase 2 Development Tuning Prompts Draft v6 ($N=80$) conducted in strict compliance with Section 5 of Protocol v5.

Following the Batch 6 human adjudication review, prompt quality corrections were authorized and applied for three candidate queries to eliminate explicit skill-name hints and framework lexical leakage:
- **`PH2-051`**: Removed explicit naming of `contextguard` from prompt text (*"Monitor current token usage and view per-chat peak historical consumption in Google Antigravity using contextguard."* -> *"In Google Antigravity, show the current token usage and the highest recorded token consumption for each chat."*), evaluating token monitoring routing purely on natural developer phrasing.
- **`PH2-052`**: Resolved an accidental 4-gram collision detected during initial screening by authorizing Option A (*"Analyze the files in this repository to construct an interactive knowledge graph that identifies grouped communities of related code elements."*), eliminating both tool-name leakage (`with graphify`) and all n-gram overlap against the frozen reference baseline.
- **`PH2-054`**: Removed framework lexical hint (*"I want to orchestrate several collaborating subagents via the Antigravity SDK framework. How can I initialize each agent with custom prompt instructions, attach specific tool capabilities, and establish message passing between them?"* -> *"I want to coordinate several collaborating agents within Google Antigravity. How can I initialize them programmatically with custom instructions, assign specific tool capabilities, and pass messages between them?"*), evaluating multi-agent programmatic initialization and orchestration intent.

Every candidate query in Draft v6 was independently screened against **all 121 frozen Phase 1.6 calibration prompts** across two mandatory similarity criteria:
1. **Token Jaccard Similarity Bound:** $\max_{P_{1.6}} J(P_{\text{cand}}, P_{1.6}) < \mathbf{0.70}$.
2. **Contiguous 4-Gram Overlap Bound:** $|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = \mathbf{0}$.

### Key Screening Results for Draft v6:
- **Total Pairwise Evaluations:** $80 \times 121 = \mathbf{9,680}$ comparisons.
- **Maximum Jaccard Similarity Observed:** **0.4091** (`PH2-050`), strictly below the 0.70 ceiling.
- **Jaccard Violations ($J \ge 0.70$):** **0** across all 9,680 pairwise comparisons.
- **Contiguous 4-Gram Overlaps on Draft v6:** **0** across all 9,680 comparisons.
- **Revised Prompts Specific Metrics:**
  - `PH2-051`: Max Jaccard vs Reference Suite: **0.1600** ($< 0.70$); 4-gram overlaps: **0**.
  - `PH2-052`: Max Jaccard vs Reference Suite: **0.2000** ($< 0.70$); 4-gram overlaps: **0**.
  - `PH2-054`: Max Jaccard vs Reference Suite: **0.1316** ($< 0.70$); 4-gram overlaps: **0**.
- **Internal Pairwise Diversity:** Maximum internal pairwise Jaccard across all 80 prompts in Draft v6 is **0.2667**, confirming high internal diversity and zero duplicate prompts.
- **Non-Disclosure Compliance:** All historical calibration prompts, identifiers, and matching n-gram text remain strictly undisclosed. Zero occurrences of calibration identifiers.

---

## 2. Deterministic Screening Methodology

### 2.1. Text Normalization and Tokenization
1. Lowercase conversion: $S_1 = S.\text{lower}()$.
2. Alphanumeric filtering: characters matching `[^a-z0-9\s]` replaced with a single space.
3. Whitespace collapse and trimming: contiguous spaces collapsed, string stripped.
4. Tokenization: split on whitespace into unigram list $T(S) = [t_1, \dots, t_k]$.

### 2.2. Contiguous 4-Gram Extraction
For $k \ge 4$, $G_4(S) = \{(t_i, t_{i+1}, t_{i+2}, t_{i+3}) \mid 1 \le i \le k-3\}$. If $k < 4$, $G_4(S) = \emptyset$.

### 2.3. Mathematical Jaccard Calculation
$$J(P_{\text{cand}}, P_{1.6}) = \frac{|T(P_{\text{cand}}) \cap T(P_{1.6})|}{|T(P_{\text{cand}}) \cup T(P_{1.6})|}$$

---

## 3. Screening Audit Findings

### 3.1. Full Dataset Screening Results ($N=80$ vs $N=121$)
- Evaluated Prompts: 80 candidate tuning prompts (`PH2-001` through `PH2-080`).
- Reference Baseline: 121 frozen calibration prompts.
- Total Pairwise Comparisons: $80 \times 121 = \mathbf{9,680}$ evaluations.
- Jaccard Range: Minimum **0.0000**, Mean **0.0451**, Median **0.0357**, Maximum **0.4091**.
- 4-Gram Overlap Count on Draft v6: **0** (Zero).

### 3.2. Top-5 Highest Similarity Pairs Observed (All Validated $< 0.70$)

| Candidate Prompt ID | Candidate Partition | Reference Baseline Anchor | Jaccard Similarity | Overlapping 4-Grams | Status |
|:---|:---|:---|:---:|:---:|:---:|
| **`PH2-050`** | `REQUIRED_SINGLE` | Reference Prompt #066 | **0.4091** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-026`** | `NEGATIVE_CONTROL` | Reference Prompt #003 | **0.3333** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-049`** | `REQUIRED_SINGLE` | Reference Prompt #080 | **0.3043** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-065`** | `REQUIRED_MULTI` | Reference Prompt #061 | **0.2963** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-001`** | `NEGATIVE_CONTROL` | Reference Prompt #003 | **0.2800** | **None** ($0$) | **PASS** ($< 0.70$) |


---

## 4. Evaluation of Revised Prompts in Draft v6

### 4.1. PH2-051 Evaluation
- **Original Wording (Draft v5):**
  > *"Monitor current token usage and view per-chat peak historical consumption in Google Antigravity using contextguard."*
- **Approved Replacement Wording (Draft v6):**
  > *"In Google Antigravity, show the current token usage and the highest recorded token consumption for each chat."*
- **Audit Findings:**
  1. The revised wording removes explicit tool-name leakage (`using contextguard`), testing the router on natural user monitoring requests.
  2. Max Jaccard against the reference baseline is **0.1600** ($< 0.70$); contiguous 4-grams: **0**.

### 4.2. PH2-052 Evaluation
- **Original Wording (Draft v5):**
  > *"Generate an interactive codebase knowledge graph with graphify to analyze clustered communities across this repository."*
- **Approved Replacement Wording (Draft v6 - Option A):**
  > *"Analyze the files in this repository to construct an interactive knowledge graph that identifies grouped communities of related code elements."*
- **Audit Findings:**
  1. Eliminates direct skill-name leakage (`with graphify`), evaluating the task based purely on repository knowledge graph generation and community clustering requirements.
  2. Resolves potential 4-gram overlap while retaining 100% of the intent and technical vocabulary.
  3. Max Jaccard against the reference baseline is **0.2000** ($< 0.70$); contiguous 4-grams: **0**.

### 4.3. PH2-054 Evaluation
- **Original Wording (Draft v5):**
  > *"I want to orchestrate several collaborating subagents via the Antigravity SDK framework. How can I initialize each agent with custom prompt instructions, attach specific tool capabilities, and establish message passing between them?"*
- **Approved Replacement Wording (Draft v6):**
  > *"I want to coordinate several collaborating agents within Google Antigravity. How can I initialize them programmatically with custom instructions, assign specific tool capabilities, and pass messages between them?"*
- **Audit Findings:**
  1. Removes explicit framework naming (`via the Antigravity SDK framework`), evaluating multi-agent programmatic initialization and orchestration intent.
  2. Max Jaccard against the reference baseline is **0.1316** ($< 0.70$); contiguous 4-grams: **0**.

---

## 5. Qualitative Semantic Audit & Independence Review

1. **Domain & Technology Expansion:** Draft v6 preserves the diverse technical breadth across Linux systems administration, GCP IAM authentication flows, Chrome DevTools performance/memory auditing, binary reverse engineering, modern CSS anchor positioning, Google Sheets automation, codebase knowledge graphs, multi-agent SDK orchestration, and GSD milestone planning.
2. **Prohibition of Prompt-Specific Alias Engineering:** All candidate queries avoid engineered keyword injections or artificial phrase constructions.
3. **Preservation of Partition Invariants:** The five dataset partitions remain strictly preserved:
   - `NEGATIVE_CONTROL`: 40 prompts
   - `REQUIRED_SINGLE`: 15 prompts
   - `REQUIRED_MULTI`: 10 prompts
   - `CAPABILITY_GAP`: 10 prompts
   - `CROSS_PROVIDER_EDGE`: 5 prompts
   - **Total:** 80 prompts.

---

## 6. Audit Conclusion & Certification

The revised dataset **[`phase2_tuning_prompts_draft_v6.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v6.jsonl)** complies with all anti-leakage, similarity, and independence requirements of Protocol v5. Zero leakage violations exist. The dataset is certified for continued human adjudication.
