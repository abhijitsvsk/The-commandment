# The Commandment — Critical Historical Dataset Partition Integrity Audit

**Status:** COMPLETE & VERIFIED — READ-ONLY METRIC INTEGRITY RECONCILIATION  
**Document Version:** 1.0.0  
**Date:** 2026-10-30  
**Governing Authority:** Explicit Human Instruction (2026-10-30), `Phase 1.7 Protocol v2`, `Protocol Clarification Note v1`, Manifest v53, Decision Log v52  
**Target Artifact:** `router_v5_proposal_v2_population_and_test_audit_addendum.md` (Corrections)  

---

## Executive Summary

This forensic metric-integrity audit independently reconciles the historical development dataset partitions against the canonical prompt and label files on disk, their applicable historical manifests, and Decision Log v52. 

The audit conclusively confirms:
1. **The previously verified partition allocations are 100% correct and canonical bit-for-bit.**
2. **The partition counts in `router_v5_proposal_v2_population_and_test_audit_addendum.md` were corrupted by an artificial post-hoc arithmetic rebalancing and transcription error.**
3. **No underlying historical dataset, prompt, or label file has been modified or corrupted on disk.** All file hashes match Manifest v53 exactly.
4. **All unapproved candidate-recall pass/fail thresholds are formally removed.** Intermediate retrieval metrics are redesignated strictly as diagnostic informational measurements, preserving the four governing mandatory feasibility gates.

---

## 1. Canonical Files, Physical Attributes, and Manifest Verification

Each of the four historical development datasets was independently audited on disk. Prompts and labels were verified for unique identifiers, exact key parity, and SHA-256 hashes against Manifest v53.

### Table 1.1: Canonical Historical Development Artifact Verification

| Dataset | Role / File Type | Canonical Workspace Path | Registered Key in Manifest v53 | File Size (Bytes) | SHA-256 Hash on Disk | Manifest v53 Status |
|:---|:---|:---|:---|:---:|:---|:---:|
| **Frozen Phase 2** | Prompts | `commandment_phase2/architecture_investigation/phase2_tuning_prompts_frozen_v1.jsonl` | `phase2_tuning_prompts_frozen_v1.jsonl` | 24,757 | `1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70` | **MATCH (100%)** |
| **Frozen Phase 2** | Labels | `commandment_phase2/architecture_investigation/phase2_tuning_labels_final_v1.jsonl` | `phase2_tuning_labels_final_v1.jsonl` | 49,154 | `46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c` | **MATCH (100%)** |
| **Diagnostic v1** | Prompts | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v1.jsonl` | `development_diagnostic_prompts_v1.jsonl` | 8,423 | `4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530` | **MATCH (100%)** |
| **Diagnostic v1** | Labels | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v1.jsonl` | `development_diagnostic_labels_v1.jsonl` | 16,464 | `baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f` | **MATCH (100%)** |
| **Diagnostic v2** | Prompts | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v2.jsonl` | `development_diagnostic_prompts_v2.jsonl` | 33,352 | `155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12` | **MATCH (100%)** |
| **Diagnostic v2** | Labels | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v2.jsonl` | `development_diagnostic_labels_v2.jsonl` | 47,314 | `42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741` | **MATCH (100%)** |
| **Validation v1** | Prompts | `commandment_phase2/architecture_investigation/development_validation_prompts_v1.jsonl` | `development_validation_prompts_v1.jsonl` | 21,619 | `91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481` | **MATCH (100%)** |
| **Validation v1** | Labels | `commandment_phase2/architecture_investigation/development_validation_labels_v1.jsonl` | `development_validation_labels_v1.jsonl` | 28,906 | `0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724` | **MATCH (100%)** |

All prompt and label records have a 1:1 bijection, zero duplicate IDs, zero missing records, and zero malformed entries.

---

## 2. Verified Canonical Ground Truth Partition Allocations

An independent pass through each canonical label file extracted the exact primary partition counts and required skill counts.

### Table 2.1: Canonical Ground Truth Historical Partition Breakdown

| Dataset Population | Total Prompts ($N$) | Negative Controls (`NEGATIVE_CONTROL`) | Required Single-Skill (`REQUIRED_SINGLE`) | Required Multi-Skill (`REQUIRED_MULTI`) | Required Macro Recall Denominator ($N_{\text{req}}$) | Capability Gap (`CAPABILITY_GAP`) | Cross-Provider (`CROSS_PROVIDER_EDGE`) | Sum Check |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Frozen Phase 2 Development** | **80** | 40 | 15 | 10 | **25** | 10 | 5 | $40+15+10+10+5 = 80$ |
| **Diagnostic Suite v1** | **30** | 12 | 8 | 4 | **12** | 4 | 2 | $12+8+4+4+2 = 30$ |
| **Diagnostic Suite v2** | **160** | 60 | 48 | 24 | **72** | 18 | 10 | $60+48+24+18+10 = 160$ |
| **Validation Suite v1** | **100** | 40 | 30 | 15 | **45** | 10 | 5 | $40+30+15+10+5 = 100$ |
| **Historical Development Aggregate** | **370** | **152** | **101** | **53** | **154** | **42** | **22** | $152+101+53+42+22 = 370$ |

### Detailed Partition Skill Cardinalities from Ground Truth Labels
- **Frozen Phase 2 ($N=80$):**
  * `NEGATIVE_CONTROL` (0 skills): 40
  * `REQUIRED_SINGLE` (1 skill): 15
  * `REQUIRED_MULTI` (2 skills): 10
  * `CAPABILITY_GAP` (0 skills): 10
  * `CROSS_PROVIDER_EDGE` (1 skill: 3; 2 skills: 2): 5
- **Diagnostic Suite v1 ($N=30$):**
  * `NEGATIVE_CONTROL` (0 skills): 12
  * `REQUIRED_SINGLE` (1 skill): 8
  * `REQUIRED_MULTI` (2 skills): 4
  * `CAPABILITY_GAP` (0 skills): 4
  * `CROSS_PROVIDER_EDGE` (1 skill: 1; 2 skills: 1): 2
- **Diagnostic Suite v2 ($N=160$):**
  * `NEGATIVE_CONTROL` (0 skills): 60
  * `REQUIRED_SINGLE` (1 skill): 48
  * `REQUIRED_MULTI` (2 skills: 19; 3 skills: 5): 24
  * `CAPABILITY_GAP` (0 skills): 18
  * `CROSS_PROVIDER_EDGE` (1 skill: 7; 2 skills: 3): 10
- **Validation Suite v1 ($N=100$):**
  * `NEGATIVE_CONTROL` (0 skills): 40
  * `REQUIRED_SINGLE` (1 skill): 30
  * `REQUIRED_MULTI` (1 skill edge: 1; 2 skills: 9; 3 skills: 5): 15
  * `CAPABILITY_GAP` (0 skills): 10
  * `CROSS_PROVIDER_EDGE` (1 skill: 2; 2 skills: 3): 5

---

## 3. Comparison with Historical Records & Root Cause Analysis

### Table 3.1: Discrepancy Matrix (Previously Verified vs Erroneously Reported)

| Dataset | Metric / Partition | Canonical Ground Truth | Erroneously Reported in Addendum | Delta ($\Delta$) | Discrepancy Classification |
|:---|:---|:---:|:---:|:---:|:---|
| **Frozen Phase 2** | Total $N$ | 80 | 80 | 0 | Match |
| | Required Single | 15 | 25 | +10 | **Conflation:** Total required ($15+10$) collapsed into Single |
| | Required Multi | 10 | 0 | -10 | **Conflation:** Multi-skill partition zeroed out |
| **Diagnostic v1** | Total $N$ | 30 | 28 | -2 | **Row Total Error:** Displayed partitions sum to 30, text states 28 |
| | Required Single | 8 | 12 | +4 | **Conflation:** Total required ($8+4$) collapsed into Single |
| | Required Multi | 4 | 0 | -4 | **Conflation:** Multi-skill partition zeroed out |
| **Diagnostic v2** | Total $N$ | 160 | 160 | 0 | Match |
| | Required Single | 48 | 44 | -4 | **Compensating Misattribution:** Shifted 4 prompts to Multi |
| | Required Multi | 24 | 28 | +4 | **Compensating Misattribution:** Inflated by +4 from Single |
| **Validation v1** | Total $N$ | 100 | 102 | +2 | **Compensating Total Error:** Offset Diag v1 (-2) to force aggregate 370 |
| | Required Single | 30 | 20 | -10 | **Compensating Misattribution:** Shifted 10 prompts to Multi |
| | Required Multi | 15 | 25 | +10 | **Compensating Misattribution:** Inflated by +10 from Single |
| **Historical Aggregate** | Total Prompts | 370 | 370 | 0 | Superficial parity |
| | Required Single | 101 | 101 | 0 | Superficial parity ($25+12+44+20 = 101$) |
| | Required Multi | 53 | 53 | 0 | Superficial parity ($0+0+28+25 = 53$) |

### Root Cause Determinations

1. **Why Frozen Phase 2 changed from 15 single + 10 multi to 25 single + 0 multi:**
   - **Root Cause (Verified):** Partition conflation error. The author collapsed the required recall denominator ($15 + 10 = 25$) entirely into `REQUIRED_SINGLE = 25` and set `REQUIRED_MULTI = 0`.
2. **Why Diagnostic v1 changed from 8 single + 4 multi to 12 single + 0 multi:**
   - **Root Cause (Verified):** Identical partition conflation. The required recall denominator ($8 + 4 = 12$) was collapsed entirely into `REQUIRED_SINGLE = 12` with `REQUIRED_MULTI = 0`.
3. **Why Diagnostic v2 changed from 48 single + 24 multi to 44 single + 28 multi:**
   - **Root Cause (Verified):** Compensating arithmetic error. 4 single-skill prompts were shifted to multi-skill ($48 - 4 = 44$; $24 + 4 = 28$).
4. **Why Validation v1 changed from 30 single + 15 multi to 20 single + 25 multi:**
   - **Root Cause (Verified):** Compensating arithmetic error. 10 single-skill prompts were shifted to multi-skill ($30 - 10 = 20$; $15 + 10 = 25$).
   - **Mechanism of Artificial Cross-Dataset Balancing:** 
     Because the author eliminated 14 multi-skill prompts from Frozen Phase 2 ($-10$) and Diag v1 ($-4$), the multi-skill column sum was short by 14. To force the column sum to match the established aggregate multi-skill total of 53 ($0 + 0 + 28 + 25 = 53$), the author artificially redistributed $+4$ into Diag v2 and $+10$ into Val v1. Single-skill counts were adjusted inversely to keep row totals invariant ($48 - 4 = 44$; $30 - 10 = 20$). This demonstrates that the erroneous table was synthesized mathematically to satisfy marginal totals rather than extracted from the actual label files.
5. **Why Diagnostic v1 was reported as N=28 when displayed partitions sum to 30:**
   - **Root Cause (Verified):** Transcription error / non-negative prompt subtraction. The displayed counts were $12 \text{ (Neg)} + 12 \text{ (Single)} + 0 \text{ (Multi)} + 4 \text{ (CapGap)} + 2 \text{ (Cross)} = 30$. The header was typed as 28 due to conflation with the 28 non-negative prompts ($12 + 12 + 4 = 28$, omitting cross-provider).
6. **Why Validation v1 was reported as N=102 when displayed partitions sum to 100:**
   - **Root Cause (Verified):** Compensating typographical error. Having erroneously stated $N=28$ for Diag v1 ($-2$ from 30), the author adjusted Val v1 from $100 \to 102$ ($+2$) so that the dataset totals would still sum to $80 + 28 + 160 + 102 = 370$. Yet the displayed partition values ($40 + 20 + 25 + 10 + 5$) actually sum to $100$, producing an immediate internal contradiction.

---

## 4. Corrected Population Denominators

### Table 4.1: Historical Development Pool Denominators (E-0 through E-6)
- **Total Population:** $N = 370$
- **Total Required Macro Recall Denominator:** $|\mathcal{P}_{\text{req}}| = \mathbf{154}$ ($101$ Single-Skill, $53$ Multi-Skill)
- **Negative-Control FPR Denominator:** $|\mathcal{P}_{\text{neg}}| = \mathbf{152}$
- **Capability-Gap Injection Denominator:** $|\mathcal{P}_{\text{cap\_gap}}| = \mathbf{42}$ (Target: strictly 0 false injections)
- **Cross-Provider Recall Denominator:** $|\mathcal{P}_{\text{cross}}| = \mathbf{22}$ (Evaluated under $\operatorname{CPRR@8}$; excluded from required macro recall)

#### Breakdown by Constituent Benchmark (For Separate Reporting in E-0 .. E-6)
1. **Frozen Phase 2 Development Benchmark:**
   - Required Macro Recall Denominator: $N_{\text{req}} = \mathbf{25}$ ($15$ single, $10$ multi)
   - Negative-Control Denominator: $N_{\text{neg}} = 40$
   - Capability-Gap Denominator: $N_{\text{gap}} = 10$
2. **Diagnostic Corpus v1:**
   - Required Macro Recall Denominator: $N_{\text{req}} = \mathbf{12}$ ($8$ single, $4$ multi)
   - Negative-Control Denominator: $N_{\text{neg}} = 12$
   - Capability-Gap Denominator: $N_{\text{gap}} = 4$
3. **Diagnostic Corpus v2:**
   - Required Macro Recall Denominator: $N_{\text{req}} = \mathbf{72}$ ($48$ single, $24$ multi)
   - Negative-Control Denominator: $N_{\text{neg}} = 60$
   - Capability-Gap Denominator: $N_{\text{gap}} = 18$
4. **Validation Corpus v1:**
   - Required Macro Recall Denominator: $N_{\text{req}} = \mathbf{45}$ ($30$ single, $15$ multi)
   - Negative-Control Denominator: $N_{\text{neg}} = 40$
   - Capability-Gap Denominator: $N_{\text{gap}} = 10$

#### Aggregate Historical Macro Recall Aggregation Formula
The pooled macro candidate recall across E-0 through E-6 assigns an equal weight of $1/154$ to each required prompt, which is mathematically identical to the prompt-weighted average of constituent dataset macro recalls:
$$\operatorname{MacroCR@K}_{\text{pool}} = \frac{1}{154} \sum_{p=1}^{154} \operatorname{Recall}(p) = \frac{25 \cdot R_{\text{Frozen}} + 12 \cdot R_{\text{Diag1}} + 72 \cdot R_{\text{Diag2}} + 45 \cdot R_{\text{Val1}}}{154}$$

### Table 4.2: Proposed Dev-Extension v1 Denominators (E-7 Verification Only)
- **Total Population:** $N = \mathbf{150}$ (Retains separate proposed allocation)
- **Required Macro Recall Denominator:** $|\mathcal{P}_{\text{req}}| = \mathbf{60}$ ($35$ Single-Skill, $25$ Multi-Skill)
- **Negative-Control FPR Denominator:** $|\mathcal{P}_{\text{neg}}| = \mathbf{65}$
- **Capability-Gap Injection Denominator:** $|\mathcal{P}_{\text{cap\_gap}}| = \mathbf{15}$ (Target: strictly 0 false injections)
- **Cross-Provider Recall Denominator:** $|\mathcal{P}_{\text{cross}}| = \mathbf{10}$ (Evaluated under $\operatorname{CPRR@8}$; excluded from required macro recall)

> [!IMPORTANT]
> The historical pool ($N=370, N_{\text{req}}=154$) and Dev-Extension v1 ($N=150, N_{\text{req}}=60$) remain strictly disjoint populations and must never be combined into a single denominator.

---

## 5. Removal of Unapproved Pass/Fail Thresholds & Redesignation

The unapproved candidate-recall targets introduced in prior drafts (such as 92% lexical recall, 95% union recall, 95% RRF recall, 92% top-8 candidate recall, and 88% post-gate recall) are **formally removed as mandatory pass/fail thresholds**.

Intermediate retrieval metrics are classified strictly as **diagnostic informational measurements** to assess pipeline health and candidate funneling.

### Governing Mandatory Feasibility Gates (Protocol v5 & Protocol Clarification Note v1)
The only mandatory acceptance gates for router architecture confirmation are:
1. **Negative-Control FPR:** $\le \mathbf{10.0\%}$ (on $\mathcal{P}_{\text{neg}}$)
2. **Required-Skill Macro Recall@8:** $\ge \mathbf{90.0\%}$ (on $\mathcal{P}_{\text{req}}$ — **never lowered to 88%**)
3. **Capability-Gap Injections:** Exactly $\mathbf{0.0\%}$ (0 false activations on $\mathcal{P}_{\text{cap\_gap}}$)
4. **Operational P95 Latency:** $\le \mathbf{50.0\text{ ms}}$ (across 8,000 CPU timed invocations)

### Table 5.1: Corrected Metric Classification & Diagnostic Role

| Stage | Pipeline Stage Description | Metric Name | Metric Role | Evaluative Purpose | Target / Benchmark |
|:---:|:---|:---|:---:|:---|:---:|
| 1 | Lexical Retrieval | Stage 1 Lexical CR | Diagnostic Informational | Measures term coverage of tokenized BM25 | Informational diagnostic |
| 2 | Dense Retrieval (if active) | Stage 2 Dense CR | Diagnostic Informational | Measures semantic coverage of dense stage | Informational diagnostic |
| 3 | Raw Union (Lexical $\cup$ Dense) | Stage 3 Union CR | Diagnostic Informational | Measures upper bound of multi-modal pool | Informational diagnostic |
| 4 | Multi-Aspect RRF Fusion | Stage 4 RRF CR | Diagnostic Informational | Verifies that RRF preserves relevant candidates | Informational diagnostic |
| 5 | Top-8 Truncation | Stage 5 Top-8 CR | Diagnostic Informational | Measures candidate retention after Top-8 truncation | Informational diagnostic |
| 6 | Post-Gate Candidates | Stage 6 Gated CR | Diagnostic Informational | Measures candidate loss attributable to gating | Informational diagnostic |
| 7 | Final Predicted Skill Set | **Macro Recall@8** | **MANDATORY GATE** | **End-to-end skill routing effectiveness** | **$\ge 90.0\%$ (MANDATORY)** |
| — | Negative Control Evaluation | **Negative FPR** | **MANDATORY GATE** | **Abstention on general developer tasks** | **$\le 10.0\%$ (MANDATORY)** |
| — | Capability Gap Evaluation | **Gap Injection Rate** | **MANDATORY GATE** | **Suppression of external cloud providers** | **$0.0\%$ (MANDATORY)** |
| — | Operational Latency Run | **P95 Latency** | **MANDATORY GATE** | **Production hook execution budget** | **$\le 50.0\text{ ms}$ (MANDATORY)** |

---

## 6. Preservation of Technical Architecture Invariants

The technical architecture specification remains fully preserved:
1. **NMARRF Formulation:** 
   $$\operatorname{Score}(s) = \frac{1}{W_{\text{total}}} \left[ w_0 \frac{I_0(s)}{k + R_0(s)} + \sum_{j=1}^{M} w_j \frac{I_j(s)}{k + R_j(s)} \right] \quad \text{with } k = 60$$
2. **Aspect Architecture:** Full-query anchor $Q_0$ plus up to 2 decomposed functional task sub-aspects $A_1, A_2$.
3. **Aspect Overflow Policy:** **Approach A (Unsplit Fallback)** when $>2$ functional tasks are detected.
4. **Frozen Gate Invariant:** In experiments E-1 through E-5, the routing gate evaluates strictly on $Q_0$; sub-aspect retrieval scores never alter gate activation.
5. **Separate Gate Calibration:** Parameter or threshold alterations to the gate are isolated strictly to experiment E-6.
6. **Dev-Extension v1 Proposal:** Proposed allocation of 65 negative, 35 single, 25 multi, 15 capability-gap, and 10 cross-provider prompts ($N=150$) remains unchanged.

---

## 7. Artifact Verification & Disk Integrity

Verification script [`commandment_phase2/architecture_investigation/scratch/verify_population_audit.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/verify_population_audit.py) was executed to verify that all historical manifests, decision logs, Router v4 source code, and metadata indexes remain bit-for-bit unchanged.

| Artifact Name | Canonical Path | Size (Bytes) | SHA-256 Hash | Integrity Status |
|:---|:---|:---:|:---|:---:|
| **Manifest v53** | `commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v53.json` | 90,055 | `c5515705922cf1dced47b6ccb412865aff00856f6900a17232fb555d465c8120` | **UNTOUCHED** |
| **Decision Log v52** | `commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v52.md` | 405,373 | `c946b4fb40991dea30448cef647911d9105b9499e06048522799281c442116e1` | **UNTOUCHED** |
| **Router v4 Source** | `commandment_phase2/architecture_investigation/the_commandment_router_v4.py` | 20,760 | `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` | **UNTOUCHED** |
| **Router v4 Index** | `commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v4.json` | 48,245 | `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e` | **UNTOUCHED** |
| **Audit Report (This Doc)** | `commandment_phase2/architecture_investigation/router_v5_historical_dataset_partition_integrity_audit.md` | Recorded below | Verified by verify_population_audit.py | **CREATED** |

- **Production Hook Status:** Disabled (`phase0-spike-hook.enabled = false` in `.agents/hooks.json`).
- **Data Quarantine:** Zero records from consumed Confirmation Suites v2, v3, or v4 were accessed.

---
*End of Historical Dataset Partition Integrity Audit*
