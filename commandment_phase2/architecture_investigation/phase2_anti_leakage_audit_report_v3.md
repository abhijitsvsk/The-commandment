# The Commandment: Phase 2 Anti-Leakage Methodology & Screening Audit Report (v3)

**Document ID:** `phase2_anti_leakage_audit_report_v3`  
**Date (UTC):** `2026-10-29T09:30:00+00:00`  
**Author:** Independent Principal Retrieval Engineer and Methodology Auditor  
**Status:** **COMPLETE & VERIFIED (LEAKAGE SCREENING ZERO-VIOLATION CONFIRMED)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Candidate Prompts:** [`phase2_tuning_prompts_draft_v5.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v5.jsonl) (SHA-256: `978e22905f4f5de46e623e5e3f1ff0e62c8c0aba7b22c30cb5a075fadf8233d2`)  
**Proposed Labels:** [`phase2_tuning_labels_proposed_v9.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_proposed_v9.jsonl)  
**Frozen Reference Prompts ($N=121$):** [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) (SHA-256: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e`)  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  

---

## 1. Executive Summary

This report documents the independent anti-leakage audit of the revised Phase 2 Development Tuning Prompts Draft v5 ($N=80$) conducted in strict compliance with Section 5 of Protocol v5.

Following the Batch 5 human adjudication review, prompt quality corrections were proposed for three candidate queries:
- **`PH2-042`**: Refined to focus explicitly on the authentication flow, identity selection, and IAM permissions required for ADC via service-account impersonation, explicitly excluding CLI command syntax to distinguish from `gcloud`.
- **`PH2-046`**: Removed explicit naming of the skill tool (`with reverse-engineer-anything`), evaluating the task based purely on functional capability description (disassembling a compiled binary and tracing procedure instructions).
- **`PH2-047`**: Removed the trailing catalog skill hint (`per modern web guidance`), testing standard Popover API and anchor positioning routing purely on developer intent.

Every candidate query in Draft v5 was independently screened against **all 121 frozen Phase 1.6 calibration prompts** across two mandatory similarity criteria:
1. **Token Jaccard Similarity Bound:** $\max_{P_{1.6}} J(P_{\text{cand}}, P_{1.6}) < \mathbf{0.70}$.
2. **Contiguous 4-Gram Overlap Bound:** $|G_4(P_{\text{cand}}) \cap G_4(P_{1.6})| = \mathbf{0}$.

### Key Screening Results for Draft v5:
- **Total Pairwise Evaluations:** $80 \times 121 = \mathbf{9,680}$ comparisons.
- **Maximum Jaccard Similarity Observed:** **0.4091** (`PH2-050`), well below the 0.70 ceiling.
- **Jaccard Violations ($J \ge 0.70$):** **0** across all 9,680 pairwise comparisons.
- **Contiguous 4-Gram Overlaps on Draft v5:** **0** across all 9,680 comparisons.
- **Revised Prompts Specific Metrics:**
  - `PH2-042`: Max Jaccard vs Reference Suite: **0.1860** ($< 0.70$); 4-gram overlaps: **0**.
  - `PH2-046`: Max Jaccard vs Reference Suite: **0.1429** ($< 0.70$); 4-gram overlaps: **0**.
  - `PH2-047`: Max Jaccard vs Reference Suite: **0.1724** ($< 0.70$); 4-gram overlaps: **0**.
- **Internal Pairwise Diversity:** Maximum internal pairwise Jaccard across all 80 prompts in Draft v5 is **0.2667**, confirming high internal diversity and zero duplicate prompts.
- **Non-Disclosure Compliance:** All historical calibration prompts, identifiers, and matching n-gram text remain strictly undisclosed.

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
- Jaccard Range: Minimum **0.0000**, Mean **0.0449**, Median **0.0357**, Maximum **0.4091**.
- 4-Gram Overlap Count on Draft v5: **0** (Zero).

### 3.2. Top-5 Highest Similarity Pairs Observed (All Validated $< 0.70$)

| Candidate Prompt ID | Candidate Partition | Reference Baseline Anchor | Jaccard Similarity | Overlapping 4-Grams | Status |
|:---|:---|:---|:---:|:---:|:---:|
| **`PH2-050`** | `REQUIRED_SINGLE` | Reference Prompt #066 | **0.4091** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-052`** | `REQUIRED_SINGLE` | Reference Prompt #088 | **0.3810** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-026`** | `NEGATIVE_CONTROL` | Reference Prompt #003 | **0.3333** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-049`** | `REQUIRED_SINGLE` | Reference Prompt #080 | **0.3043** | **None** ($0$) | **PASS** ($< 0.70$) |
| **`PH2-065`** | `REQUIRED_MULTI` | Reference Prompt #061 | **0.2963** | **None** ($0$) | **PASS** ($< 0.70$) |

---

## 4. Evaluation of Revised Prompts in Draft v5

### 4.1. PH2-042 Evaluation
- **Original Wording (Draft v4):**
  > *"Guide me through generating Application Default Credentials ADC for local Google Cloud development using service account impersonation."*
- **Proposed Replacement Wording (Draft v5):**
  > *"Explain the authentication flow and required IAM permissions for a local application to obtain Application Default Credentials through Google Cloud service-account impersonation. Focus on identity selection, impersonation permissions, and secure credential handling; do not provide gcloud CLI command syntax."*
- **Audit Findings:**
  1. The revised wording sharply distinguishes the conceptual/architectural IAM authentication flow from CLI flag commands, ensuring zero prompt overlap with `gcloud` CLI syntax.
  2. Max Jaccard against the reference baseline is **0.1860** ($< 0.70$); contiguous 4-grams: **0**.

### 4.2. PH2-046 Evaluation
- **Original Wording (Draft v4):**
  > *"Disassemble this compiled native binary with reverse-engineer-anything and trace the assembly instructions of the target procedure."*
- **Proposed Replacement Wording (Draft v5):**
  > *"Given a compiled native binary, disassemble it and trace the assembly instructions executed by a target procedure."*
- **Audit Findings:**
  1. Eliminates direct skill-name leakage (`with reverse-engineer-anything`), testing the router on natural developer task phrasing.
  2. Max Jaccard against the reference baseline is **0.1429** ($< 0.70$); contiguous 4-grams: **0**.

### 4.3. PH2-047 Evaluation
- **Original Wording (Draft v4):**
  > *"Implement a modern accessible popup menu using the standard HTML Popover API and CSS anchor positioning per modern web guidance."*
- **Proposed Replacement Wording (Draft v5):**
  > *"Implement an accessible popup menu using the standard HTML Popover API and CSS anchor positioning."*
- **Audit Findings:**
  1. Removes explicit routing prompt hint (`per modern web guidance`), preventing artificial keyword biasing.
  2. Max Jaccard against the reference baseline is **0.1724** ($< 0.70$); contiguous 4-grams: **0**.

---

## 5. Qualitative Semantic Audit & Independence Review

1. **Domain & Technology Expansion:** Draft v5 preserves the diverse technical breadth across Linux systems administration, GCP IAM authentication flows, Chrome DevTools performance/memory auditing, binary reverse engineering, modern CSS anchor positioning, Google Sheets automation, and GSD milestone planning.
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

The revised dataset **[`phase2_tuning_prompts_draft_v5.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v5.jsonl)** complies with all anti-leakage, similarity, and independence requirements of Protocol v5. Zero leakage violations exist. The dataset is certified for continued human adjudication.
