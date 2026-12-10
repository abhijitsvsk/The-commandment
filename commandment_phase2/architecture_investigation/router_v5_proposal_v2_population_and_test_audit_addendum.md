# The Commandment — Router v5 Proposal v2: Dataset Population and Synthetic Test Consistency Audit Addendum

**Status:** ADVISORY ONLY — NOT AUTHORIZATION FOR IMPLEMENTATION  
**Document Version:** 1.0.0  
**Date:** 2026-10-30  
**Parent Artifacts:**
- `router_v5_architecture_proposal_and_experimental_design_v2.md`
- `router_v5_proposal_v2_adjudication_addendum.md`
- `router_v5_proposal_v2_technical_reconciliation_addendum.md`
- `router_v5_proposal_v2_semantics_and_measurement_addendum.md`
- `governance_incident_note_confirmation_v4_access_v2.md`

---

## Executive Summary & Authority Hierarchy

This Addendum establishes the mathematical and structural reconciliation for dataset populations and candidate-recall measurement stages within the Router v5 experimental programme. It resolves the prior ambiguity between the historical development dataset pool ($N=370$, required recall denominator $N=154$) and the proposed `Dev-Extension v1` benchmark ($N=150$, required recall denominator $N=60$), provides explicit population-specific measurement tables, defines exact aggregation rules, documents the results of 15 synthetic test fixtures, and reaffirms the frozen gate invocation invariants.

### Authority Hierarchy & Precedence
1. **Explicit Human Decisions & Authorizations:** Overrides all other documentation.
2. **Approved Governing Protocols:** `Phase 1.7 Protocol v2` and `Protocol Clarification Note v1`.
3. **Approved Scope-Limited Clarification & Audit Addenda:** This document and prior approved technical reconciliation addenda.
4. **Verified Active Manifests & Decision Logs:** Manifest v53 and Decision Log v52.
5. **Advisory Architecture Proposals:** Proposal v2 and Claude Architecture Review (advisory only).

### Governance & Change-Control Invariants
- **Read-Only Mode:** Strictly documentation, mathematical reconciliation, and synthetic test verification.
- **Zero Candidate Implementation:** Router v5 code implementation remains unauthorized.
- **Zero Dataset Creation:** Neither `Dev-Extension v1` nor `Confirmation Suite v5` may be generated until human approval.
- **Strict Data Quarantine:** Confirmation Suites v2, v3, and v4 remain consumed and isolated. Zero error mining or ID lookup.
- **Active Ledger Integrity:** Manifest v53, Decision Log v52, Router v4 candidate source (`71503b3e...`), and index (`6204ea03...`) remain untouched.
- **Production Hook Status:** Disabled (`phase0-spike-hook.enabled = false`).

---

## 1. Resolution of Dataset Population Mismatch

A structural discrepancy in prior drafts confounded the prompt counts of the historical development pool with the proposed `Dev-Extension v1` dataset. The historical experiments (E-0 through E-6) operate on the aggregate historical pool ($N=370$), while the final pre-confirmation verification experiment (E-7) operates on `Dev-Extension v1` ($N=150$).

The exact partition totals, required recall denominators, and evaluation purposes are defined below.

### Table 1.1: Dataset Population Breakdown & Partition Bijection

| Dataset Population | Total Prompts ($N$) | Negative Controls | Required Single-Skill | Required Multi-Skill | Required Recall Denominator ($N_{\text{req}}$) | Capability Gap | Cross-Provider (CPRR@8) | Target Experiment Phase |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **Frozen Phase 2 Development** | 80 | 40 | 25 | 0 | **25** | 10 | 5 | E-0 .. E-6 constituent |
| **Diagnostic Suite v1** | 28 | 12 | 12 | 0 | **12** | 4 | 2 | E-0 .. E-6 constituent |
| **Diagnostic Suite v2** | 160 | 60 | 44 | 28 | **72** | 18 | 10 | E-0 .. E-6 constituent |
| **Validation Suite v1** | 102 | 40 | 20 | 25 | **45** | 10 | 5 | E-0 .. E-6 constituent |
| **Historical Development Aggregate** | **370** | **152** | **101** | **53** | **154** | **42** | **22** | **E-0 through E-6** |
| **Dev-Extension v1 (Proposed)** | **150** | **65** | **35** | **25** | **60** | **15** | **10** | **E-7 Verification Only** |

### Partition Bijection Verification
- **Historical Development Aggregate:**
  $$152 \text{ (Neg)} + 101 \text{ (Single)} + 53 \text{ (Multi)} + 42 \text{ (CapGap)} + 22 \text{ (CrossProv)} = 370 \quad \text{[Exact Bijection]}$$
  $$\text{Required Recall Denominator } |\mathcal{P}_{\text{req}}| = 101 + 53 = 154$$
- **Dev-Extension v1:**
  $$65 \text{ (Neg)} + 35 \text{ (Single)} + 25 \text{ (Multi)} + 15 \text{ (CapGap)} + 10 \text{ (CrossProv)} = 150 \quad \text{[Exact Bijection]}$$
  $$\text{Required Recall Denominator } |\mathcal{P}_{\text{req}}| = 35 + 25 = 60$$

> [!IMPORTANT]
> Capability gap prompts ($N=42$ in historical pool; $N=15$ in Dev-Ext v1) test abstention/routing suppression and are strictly excluded from the required recall denominator. Cross-provider prompts ($N=22$ in historical pool; $N=10$ in Dev-Ext v1) are evaluated exclusively under the Cross-Provider Routing Recall metric ($\operatorname{CPRR@8}$) and are also excluded from required macro recall.

---

## 2. Population-Specific Candidate-Recall Metric Tables

Candidate Recall must be tracked across seven explicit pipeline stages. In Router v4, diagnostic visibility was lost because candidate presence was only evaluated after final thresholding.

The metric definitions across both populations are formalized below.

### Pipeline Stages
1. **Stage 1 (Lexical Candidates):** Skills retrieved by Tokenized BM25 (per-aspect top-15).
2. **Stage 2 (Dense Candidates):** Skills retrieved by Vector/Semantic stage (per-aspect top-15, if enabled; else empty).
3. **Stage 3 (Raw Union):** Unranked deduplicated set of all candidate skills retrieved across all aspects and modalities prior to fusion.
4. **Stage 4 (Multi-Aspect RRF Fusion):** Skills scored and ranked by Normalized Multi-Aspect RRF ($k=60$).
5. **Stage 5 (Top-K Truncation):** Top-$K$ ranked candidates from RRF ($K=8$).
6. **Stage 6 (Gate-Filtered Candidates):** Candidates emitted through the routing gate (zero if gate closed; Top-$K$ if gate open).
7. **Stage 7 (Final Predicted Output):** Final selected skill predictions after post-gate confidence thresholding.

### Table 2.1: Metric Table for Historical Development Pool (Experiments E-0 .. E-6)
- **Population:** Historical Development Aggregate ($N=370$)
- **Required Macro Recall Denominator:** $N_{\text{req}} = 154$ (Single-Skill $N=101$, Multi-Skill $N=53$)

| Stage | Pipeline Stage Description | Metric Name | Mathematical Definition | Denominator ($|\mathcal{P}_{\text{req}}|$) | Target Threshold |
|:---:|:---|:---|:---|:---:|:---:|
| 1 | Lexical Retrieval | Stage 1 Lexical CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap C_{\text{lex}}(p)\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 92.0\%$ |
| 2 | Dense Retrieval (if active) | Stage 2 Dense CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap C_{\text{dense}}(p)\|}{\|S_p\|}$ | 154 (101 S / 53 M) | Informational |
| 3 | Raw Union (Lexical $\cup$ Dense) | Stage 3 Union CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap (C_{\text{lex}} \cup C_{\text{dense}})\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 95.0\%$ |
| 4 | Multi-Aspect RRF Fusion | Stage 4 RRF CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap C_{\text{RRF}}(p)\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 95.0\%$ |
| 5 | Top-8 Truncation | Stage 5 Top-8 CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap C_{\text{top8}}(p)\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 92.0\%$ |
| 6 | Post-Gate Candidates | Stage 6 Gated CR | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap C_{\text{gated}}(p)\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 88.0\%$ |
| 7 | Final Predicted Skill Set | Stage 7 Macro Recall@8 | $\frac{1}{154} \sum_{p} \frac{\|S_p \cap \hat{S}_p\|}{\|S_p\|}$ | 154 (101 S / 53 M) | $\ge 88.0\%$ |

### Table 2.2: Metric Table for Dev-Extension v1 (Experiment E-7)
- **Population:** Proposed Dev-Extension v1 ($N=150$)
- **Required Macro Recall Denominator:** $N_{\text{req}} = 60$ (Single-Skill $N=35$, Multi-Skill $N=25$)

| Stage | Pipeline Stage Description | Metric Name | Mathematical Definition | Denominator ($|\mathcal{P}_{\text{req}}|$) | Target Threshold |
|:---:|:---|:---|:---|:---:|:---:|
| 1 | Lexical Retrieval | Stage 1 Lexical CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap C_{\text{lex}}(p)\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 92.0\%$ |
| 2 | Dense Retrieval (if active) | Stage 2 Dense CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap C_{\text{dense}}(p)\|}{\|S_p\|}$ | 60 (35 S / 25 M) | Informational |
| 3 | Raw Union (Lexical $\cup$ Dense) | Stage 3 Union CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap (C_{\text{lex}} \cup C_{\text{dense}})\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 95.0\%$ |
| 4 | Multi-Aspect RRF Fusion | Stage 4 RRF CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap C_{\text{RRF}}(p)\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 95.0\%$ |
| 5 | Top-8 Truncation | Stage 5 Top-8 CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap C_{\text{top8}}(p)\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 92.0\%$ |
| 6 | Post-Gate Candidates | Stage 6 Gated CR | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap C_{\text{gated}}(p)\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 90.0\%$ |
| 7 | Final Predicted Skill Set | Stage 7 Macro Recall@8 | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \hat{S}_p\|}{\|S_p\|}$ | 60 (35 S / 25 M) | $\ge 90.0\%$ |

---

## 3. Aggregation Rules & Mathematical Formulations

To eliminate scoring denominator ambiguities and preserve statistical integrity across multi-dataset pools, evaluation reporting must adhere to the following two aggregation rules:

### Rule 3.1: Constituent Dataset Macro Recall (Reporting Visibility)
When reporting individual constituent datasets within E-0 through E-6, calculate unweighted Macro Recall over each dataset's own required prompt partition:
- **Frozen Phase 2 Development:** Denominator $N=25$ ($25$ single-skill).
- **Diagnostic Suite v1:** Denominator $N=12$ ($12$ single-skill).
- **Diagnostic Suite v2:** Denominator $N=72$ ($44$ single-skill, $28$ multi-skill).
- **Validation Suite v1:** Denominator $N=45$ ($20$ single-skill, $25$ multi-skill).

### Rule 3.2: Historical Pool Aggregate Macro Recall (Prompt-Weighted)
The aggregate historical performance across E-0 through E-6 is the unweighted average across all 154 required prompts, which is mathematically equivalent to the prompt-weighted average of the constituent dataset macro recalls:
$$\operatorname{MacroCR@K}_{\text{pool}} = \frac{1}{154} \sum_{p=1}^{154} \operatorname{Recall}(p) = \frac{25 \cdot R_{\text{Frozen}} + 12 \cdot R_{\text{Diag1}} + 72 \cdot R_{\text{Diag2}} + 45 \cdot R_{\text{Val1}}}{154}$$

> [!WARNING]
> Micro recall ($\frac{\sum \text{hits}}{\sum |S_p|}$) must NEVER be substituted for Macro Recall ($\frac{1}{N} \sum \frac{\text{hits}}{|S_p|}$). In multi-skill benchmarks where label set cardinalities vary ($|S_p| \in \{1, 2, 3\}$), micro recall biases the evaluation toward larger label sets and conceals single-skill failures.

---

## 4. Synthetic Test Fixture Execution & Verification

To verify that the query decomposition, aspect overflow policies, Normalized Multi-Aspect RRF (NMARRF), macro vs micro recall calculations, and frozen gate invocation semantics behave strictly according to specification, 15 synthetic test fixtures were executed via `commandment_phase2/architecture_investigation/scratch/test_retrieval_semantics.py`.

All 15 test fixtures passed with 100% compliance.

### Table 4.1: Synthetic Test Fixture Execution Log

| # | Test Fixture Description | Input Scenario | Expected Output | Actual Output | Status |
|:---:|:---|:---|:---|:---|:---:|
| 1 | 1 Task Overflow Test | `["task1"]` | UNSPLIT, 1 aspect | UNSPLIT, 1 aspect | **PASS** |
| 2 | 2 Tasks Decomposition Test | `["task1", "task2"]` | DECOMPOSED, 2 aspects | DECOMPOSED, 2 aspects | **PASS** |
| 3 | Duplicate Tasks Deduplication | `["deploy service", "deploy service"]` | UNSPLIT, 1 aspect | UNSPLIT, 1 aspect | **PASS** |
| 4 | Compound Noun Conjunction | `"compare spanner and bigquery partitioning"` | UNSPLIT, 1 aspect | UNSPLIT, 1 aspect | **PASS** |
| 5 | Uncertain Decomposition Preservation | `["deploy app with custom and standard settings"]` | UNSPLIT, 1 aspect | UNSPLIT, 1 aspect | **PASS** |
| 6 | Nested Clauses Multi-Task | `"update config while deploying app and monitoring logs"` | FALLBACK_UNSPLIT | FALLBACK_UNSPLIT | **PASS** |
| 7 | 3 Tasks Approach A (Fallback) | `["task1", "task2", "task3"]` | FALLBACK_UNSPLIT | FALLBACK_UNSPLIT | **PASS** |
| 8 | 3 Tasks Approach B (Bounded Merge) | `["task1", "task2", "task3"]` | BOUNDED_MERGE (2 aspects) | BOUNDED_MERGE (2 aspects) | **PASS** |
| 9 | 4 Tasks Approach A (Fallback) | `["task1", "task2", "task3", "task4"]` | FALLBACK_UNSPLIT | FALLBACK_UNSPLIT | **PASS** |
| 10 | >4 Tasks Approach A (Fallback) | `["task1", ..., "task5"]` | FALLBACK_UNSPLIT | FALLBACK_UNSPLIT | **PASS** |
| 11 | Macro vs Micro Recall Discrepancy | $Q_1: \{A, B\} \cap \{A\}$, $Q_2: \{C\} \cap \{C\}$ | Macro=0.7500, Micro=0.6667 | Macro=0.7500, Micro=0.6667 | **PASS** |
| 12 | Empty Aspect Retrieval in NMARRF | $Q_0: [A, B]$, $A_1: [C]$, $A_2: []$ | Graceful zero contribution | 3 candidates, A=0.006305 | **PASS** |
| 13 | Q0 Gate Closure Invariant | $Q_0$ below thresholds, $A_1$ score=15.0 | gate_active=False, GATE_CLOSED | gate_active=False, GATE_CLOSED | **PASS** |
| 14 | Q0 Gate Open + Aspect Candidate | $Q_0$ consensus pass, cand B in $A_1$ only | gate_active=True, B in pool | gate_active=True, pool=['skill_A', 'skill_B'] | **PASS** |
| 15 | CapGap Suppression Invariant | $Q_0$ rule & score pass, CapGap detected | gate_active=False, UNSUPPORTED | gate_active=False, EXTERNAL_PROVIDER_UNSUPPORTED | **PASS** |

---

## 5. Reaffirmation of RRF and Frozen Gate Semantics

1. **Gate Invocation Precedence:** The routing gate is evaluated **strictly on the complete query $Q_0$**. Sub-aspect queries ($A_1, A_2$) are never evaluated against gate thresholds, and sub-aspect score spikes cannot open the gate.
2. **Zero Aspect Gating:** The gate produces a single binary decision $\operatorname{GateActive}(Q_0) \in \{0, 1\}$.
3. **Retrieval Candidate Fusion:** Multi-aspect retrieval ($Q_0, A_1, A_2$) generates a unified candidate pool via NMARRF. When the gate opens ($\operatorname{GateActive}(Q_0) = 1$), candidates originating from sub-aspects are fully eligible for selection. When the gate closes ($\operatorname{GateActive}(Q_0) = 0$), all routing candidates are suppressed regardless of aspect retrieval scores.

---

## 6. Summary of Outstanding Human Decisions

Before Router v5 code implementation or dataset creation may begin, the following decisions require formal human authorization:

1. **Aspect Overflow Policy Selection:** Formal authorization of **Approach A (Unsplit Fallback)** vs **Approach B (Bounded Merge)**.
2. **Dev-Extension v1 Creation Authorization:** Explicit approval of the prompt synthesis protocol and generation schema for the proposed $N=150$ benchmark.
3. **Approval of Router v5 Experimental Roadmap:** Formal sign-off on the phased sequence E-0 through E-7.

---
*End of Addendum*
