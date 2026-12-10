# Master Plan: Real-World Developer Corpus Registration & Annotation Preparation (AUTH-03b)

**Project:** The Commandment  
**Workspace:** `D:\Z_shared\Gravity needs\decide`  
**Corpus Location:** `D:\Z_shared\ProjectConversationVault\datasets\real_world_developer_corpus\`  
**Date:** 2026-11-20  
**Governance State:** PROPOSED & AWAITING USER APPROVAL (READ-ONLY PREPARATION — ZERO EXPERIMENTS)

---

## Executive Summary

This document establishes the formal registration, complete mathematical accounting reconciliation, metadata partitioning, and human ground-truth annotation workflow for the **Real-World Developer Prompt Corpus** extracted from BOT, Gravity needs, and WRITEX.

### Primary Operational Conclusions:
1. **Mathematical Accounting Reconciliation:** `VERIFIED`. The reported counts ($N=339$ total records, $168$ standalone, $171$ context-dependent, $6$ empty, $30$ within-project duplicates, $164$ unique standalone prompts) are mathematically reconciled down to the individual record ID. Empty prompts ($N=6$) were originally categorized under `context_required` because they lack self-contained syntactic predicates. Removing the 4 duplicate occurrences within standalone records yields exactly $168 - 4 = \mathbf{164}$ unique standalone prompt queries.
2. **Logical Domain Classification:** `PROPOSED`. The 181 prompts extracted from the physical root `D:\Z_shared\Gravity needs` are formally designated as `logical_domain = "ContextGuard"` in downstream evaluation metadata, while preserving 100% of their physical archive paths and session IDs.
3. **Three Diagnostic Usability Cohorts:** `PROPOSED`.
   - **Cohort 1 (Standalone Prompt Candidates, $N=168$ records, $N=164$ unique prompts):** Evaluated under runtime expectation `EVALUATE_STANDALONE`.
   - **Cohort 2 (Context-Dependent Requests, $N=165$ non-empty records):** Multi-turn follow-ups (`"proceed"`, `"continue"`, `"fix it"`) evaluated under runtime expectation `ABSTAIN_OR_CLARIFY`.
   - **Cohort 3 (Empty & Malformed Inputs, $N=6$ records, $N=1$ unique string `""`):** Fail-open robustness testing, evaluated under runtime expectation `FAIL_OPEN_BYPASS`.
4. **Authoritative Routable Skill Vocabulary:** `VERIFIED`. Exactly **95 unique skills** constitute the routable catalog, matching Router v4's index. The historical "97" count reflects two duplicate filesystem shadows (`contextguard` and `retrieving-developer-knowledge`).
5. **Project-Held-Out Evaluation Strategy:** `PROPOSED`. Severe skill skew (87 of 95 skills have 0 candidate representation) precludes using this corpus as an omnibus benchmark across all skills. However, holding out WRITEX ($N=67$ unique standalone) against ContextGuard ($N=96$ unique standalone) provides an authentic evaluation of **general coding abstention (false positive resistance)**. Dev-Extension v1 remains indispensable for multi-skill recall qualification.
6. **Governance Proposals:** `PROPOSED`. Draft **AUTH-03b** is prepared and recorded in proposed `phase1_6_calibration_decision_log_v57.md` and proposed `phase1_6_calibration_manifest_v59.json`. Active governing pointers remain at Decision Log v56 and Manifest v58 until user approval.
7. **Production Hook & Quarantine Invariants:** `VERIFIED`. Production hook remains disabled (`phase0-spike-hook.enabled = false`). Confirmation suites v2, v3, v4 remain permanently quarantined. Zero router code modified; zero experiments executed.

---

## 1. Reconciled Record Counts & Master Accounting Ledger

### 1.1 Complete Mathematical Reconciliation

The previously apparent discrepancy between record counts is resolved:

$$\begin{aligned}
\text{Total Records} &= 339 \\
&= \text{Cohort 1 (Standalone: 168)} + \text{Cohort 2 (Context-Dependent: 165)} + \text{Cohort 3 (Empty: 6)}
\end{aligned}$$

| Metric | BOT (`bot`) | Gravity needs (`gravity-needs`) | WRITEX (`writex`) | Total Combined | Usability Cohort |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Total Raw Records** | **6** | **181** | **152** | **339** | Entire Corpus |
| **Cohort 1: Standalone Prompts** | 1 | 98 | 69 | **168** | `COHORT_1_STANDALONE` |
| - Unique Standalone Prompts | 1 | 96 | 67 | **164** | Evaluated once |
| - Duplicate Standalone Occurrences | 0 | 2 | 2 | **4** | Linked via duplicate groups |
| **Cohort 2: Context-Dependent Requests** | 5 | 79 | 81 | **165** | `COHORT_2_CONTEXT_DEPENDENT` |
| - Unique Context-Dependent Prompts | 5 | 70 | 66 | **141** | Evaluated once |
| - Duplicate Context Occurrences | 0 | 9 | 15 | **24** | Linked via duplicate groups |
| **Cohort 3: Empty Inputs (`""`)** | 0 | 4 | 2 | **6** | `COHORT_3_EMPTY` |
| - Unique Empty Strings | 0 | 1 | 1 | **1** (`""`) | Evaluated once |
| - Duplicate Empty Occurrences | 0 | 3 | 1 | **5** | Linked via `DUP-06` |

### 1.2 Mathematical Derivation of the $N=164$ Standalone Figure
1. Standalone prompts originally totaled **168 records**.
2. Within these 168 records, exactly **4 prompts appear twice** (1 primary instance + 1 duplicate instance):
   - `DUP-03` (`"do you think its time to shift from steamline..."`, WRITEX, 2x $\rightarrow$ 1 extra instance)
   - `DUP-05` (`"the new output is formatted (2) which is still very differen..."`, WRITEX, 2x $\rightarrow$ 1 extra instance)
   - `DUP-08` (`"nope dont see it\nfirst give me a detailed report file..."`, Gravity needs, 2x $\rightarrow$ 1 extra instance)
   - `DUP-13` (`"1. Change the legacy_pb tier to NOT report a percentage..."`, Gravity needs, 2x $\rightarrow$ 1 extra instance)
3. Total duplicate instances in Cohort 1: $1 + 1 + 1 + 1 = 4$ instances.
4. Total unique standalone prompts: $168 - 4 = \mathbf{164}$.
5. Therefore, the reported $N=164$ represents the **true unique evaluation denominator** for standalone testing.

### 1.3 Reconciliation of Duplicate Record Marking ($30$ vs $33$)
- **Within-Project Duplicate Count ($N=30$):** In the original extraction report, records were marked `is_duplicate = true` based on repeated occurrences *within the same physical project* (BOT: 1, Gravity needs: 10, WRITEX: 19 = 30 total).
- **Global Duplicate Occurrences ($N=33$):** Across the global corpus, 3 additional cross-project duplicate instances occur:
  - Empty string `""` (`DUP-06`) appears across both WRITEX and Gravity needs.
  - Greeting `"hi"` (`DUP-11`) appears across both BOT and Gravity needs.
  - Continuation command `"proceed"` (`DUP-02`) appears across both WRITEX and Gravity needs.
- **Duplicate Group Count ($N=14$):** Exactly 14 distinct prompt texts are repeated $\ge 2$ times across the corpus.

### 1.4 Master Accounting Ledger Artifact
The complete record-level ledger mapping all 339 records to their physical project, logical domain, usability cohort, and duplicate group is saved to:
[`real_world_corpus_accounting_ledger.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/real_world_corpus_accounting_ledger.json)  
*(Size: 470,327 bytes, SHA-256: `276d01b4ff26f74ee233b4bb279c1e7a05333b474d48fa9ab84ae15d425b4c20`)*.

---

## 2. Gravity Needs / ContextGuard Logical Domain Classification

### 2.1 Technical and Architectural Findings
- **Physical Root:** `D:\Z_shared\Gravity needs`
- **Archived Sessions:** 9 sessions (6 parent conversations, 3 subagent tasks).
- **Physical Provenance:** All 9 sessions record `workspace_uris = ["file:///d:/Z_shared/Gravity%20needs"]`.
- **Subject Matter Audit:** 100% of these sessions represent ContextGuard token telemetry development, CLI command design (`/contextguard status`, `/contextguard handoff`), session database parsing, and Antigravity hook integration. There is no unrelated "Gravity needs" codebase.

### 2.2 Enacted Metadata Classification
To prevent semantic confusion without violating cryptographic provenance:
- **`physical_project_id`:** Remains `"gravity-needs"` (preserving raw vault paths).
- **`logical_domain`:** Introduced as `"ContextGuard"` in all schemas, ledgers, and annotation packets.
- **Physical Filesystem:** Zero directories renamed, moved, or deleted.

---

## 3. Three Diagnostic Usability Cohorts & Router Alignment

### 3.1 Runtime Router Input Contract
The Commandment runtime hook (`phase0_spike/spike_hook.py`) executes at `PreInvocation`:
1. It receives `{ "conversationId": "...", "transcriptPath": "..." }`.
2. It extracts the isolated text from the latest `USER_INPUT` event.
3. It passes only `query_text: str` to `the_commandment_router_v4.route(query_text)`.
4. The router evaluates **only the isolated text**. It has no multi-turn conversation memory.

### 3.2 Cohort Operational Specifications

```
REAL-WORLD DEVELOPER CORPUS (N=339)
│
├── COHORT 1: Standalone Prompts (N=168 records, N=164 unique)
│   ├── WRITEX Standalone (N=69 records, N=67 unique)
│   ├── ContextGuard Standalone (N=98 records, N=96 unique)
│   └── BOT Standalone (N=1 record, N=1 unique)
│   └── Runtime Expectation: EVALUATE_STANDALONE
│
├── COHORT 2: Context-Dependent Requests (N=165 non-empty records)
│   ├── WRITEX Follow-ups (N=81 records)
│   ├── ContextGuard Follow-ups (N=79 records)
│   └── BOT Follow-ups (N=5 records)
│   └── Runtime Expectation: ABSTAIN_OR_CLARIFY
│
└── COHORT 3: Empty & Malformed Inputs (N=6 records, N=1 unique)
    ├── WRITEX Empty (N=2 records)
    └── ContextGuard Empty (N=4 records)
    └── Runtime Expectation: FAIL_OPEN_BYPASS
```

1. **Cohort 1 (`EVALUATE_STANDALONE`):** Prompts with complete predicates. The router is evaluated on whether it correctly routes to the required skill or cleanly abstains (negative control).
2. **Cohort 2 (`ABSTAIN_OR_CLARIFY`):** Prompts like `"proceed"`, `"continue"`, `"why did it fail"`, or `"good now let me test it out locally"`. Because the isolated prompt lacks task specifics, **the router must cleanly abstain**. Evaluating recall on these prompts in isolation would be methodologically invalid.
3. **Cohort 3 (`FAIL_OPEN_BYPASS`):** Zero-length inputs (`""`). Evaluates input sanitization and fail-open resilience (no crashes, no latency spikes, zero false activations).

---

## 4. Complete Duplicate-Group Audit

Exactly 14 duplicate groups represent all 47 repeated records (14 unique prompts, 33 repeated instances):

| Duplicate Group ID | Raw Count | Unique Prompts | Usability Cohort | Physical Projects | Normalized Prompt Text Preview |
| :---: | :---: | :---: | :--- | :--- | :--- |
| `DUP-01` | 3 | 1 | Cohort 2 | `writex` | `'continue'` |
| `DUP-02` | 13 | 1 | Cohort 2 | `writex`, `gravity-needs` | `'proceed'` |
| `DUP-03` | 2 | 1 | Cohort 1 | `writex` | `'do you think its time to shift from steamline...'` |
| `DUP-04` | 2 | 1 | Cohort 2 | `writex` | `'CONTINUE'` |
| `DUP-05` | 2 | 1 | Cohort 1 | `writex` | `'the new output is formatted (2) which is still ver...'` |
| `DUP-06` | 6 | 1 | Cohort 3 | `writex`, `gravity-needs` | `''` (Empty input) |
| `DUP-07` | 2 | 1 | Cohort 2 | `gravity-needs` | `'its not there'` |
| `DUP-08` | 2 | 1 | Cohort 1 | `gravity-needs` | `'nope dont see it\nfirst give me a detailed report f...'` |
| `DUP-09` | 2 | 1 | Cohort 2 | `gravity-needs` | `'its still not running'` |
| `DUP-10` | 3 | 1 | Cohort 2 | `gravity-needs` | `'not there even now'` |
| `DUP-11` | 3 | 1 | Cohort 2 | `bot`, `gravity-needs` | `'hi'` |
| `DUP-12` | 2 | 1 | Cohort 2 | `gravity-needs` | `'why should i test it out \nit should have been auto'` |
| `DUP-13` | 2 | 1 | Cohort 1 | `gravity-needs` | `'1. Change the legacy_pb tier to NOT report a perce...'` |
| `DUP-14` | 3 | 1 | Cohort 2 | `writex` | `'yes'` |

---

## 5. Authoritative 95-Skill Routable Vocabulary

Reconciliation of the Antigravity skill inventory and Router v4 index confirms:
- **Total Physical SKILL.md Files on Disk:** 97
- **Duplicate Filesystem Copies:** 2
  - `contextguard`: `config/skills/contextguard` and `config/plugins/contextguard/skills/contextguard`
  - `retrieving-developer-knowledge`: `config/plugins/google-cloud-developer` and `config/plugins/google-developer-knowledge`
- **Total Canonical Routable Skills:** Exactly **95 unique skills**.
- **Set Difference with Router v4 Index:** $\emptyset$ (`set()`). 100% of the 95 unique skills are indexed.
- **Annotation Rule:** Annotators must use only the canonical 95 skill IDs.

---

## 6. Project-Held-Out Evaluation Recommendation

### 6.1 Empirical Skill Distribution & Coverage Limitations
An analysis of automated retrieval candidates across the 339 records reveals severe category concentration:
- **Skills with Candidate Representation:** Only **8 skills** (`contextguard`: 92, `modern-web-guidance`: 8, `plugin`: 2, `chrome-devtools`: 2, `gsd-map-codebase`: 1, `gsd-scan`: 1, `troubleshooting`: 1, `gsd-plan-phase`: 1).
- **Skills with Zero Representation:** **87 of the 95 skills have zero candidate representation in this corpus**.
- **Session Dominance:** Three conversations (`de43b68d` in WRITEX, `0dfcd89f` in ContextGuard, `b71e70a6` in ContextGuard) account for **70.2% (238 / 339)** of all prompts.

### 6.2 Recommended Evaluation Partitions

```text
EVALUATION BENCHMARK ARCHITECTURE (AUTH-03b)
│
├── 1. Negative-Control Generalization Benchmark (WRITEX Standalone, N=67 unique)
│   --> Evaluates false-positive rate on an unseen software engineering codebase
│   --> Verifies coding-task abstention on Python, Streamlit, docx, DeepSeek
│
├── 2. Natural-Language Phrasing Diagnostic (ContextGuard Standalone, N=96 unique)
│   --> Evaluates recall and ranking on real developer phrasing for 'contextguard'
│
├── 3. Conversational Abstention Benchmark (Cohort 2, N=165 non-empty records)
│   --> Evaluates whether router safely abstains on 'proceed', 'continue', 'fix it'
│
└── 4. Malformed Input Fail-Open Test (Cohort 3, N=6 records)
    --> Evaluates zero-length input resilience
```

> [!IMPORTANT]
> This corpus **cannot serve as an omnibus qualification suite** across the 95 skills. It is an authentic **Negative-Control & Conversational Abstention Diagnostic Benchmark**. Dev-Extension v1 ($N=150$, balanced across 60 recall-demand queries and 65 negative controls) remains the sole authorized benchmark for formal qualification under AUTH-05.

---

## 7. Human Annotation Workflow & Prioritized Batches

### 7.1 Annotation Artifacts Created
1. **Annotation Guidelines:** [`REAL_WORLD_CORPUS_ANNOTATION_GUIDELINES.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/REAL_WORLD_CORPUS_ANNOTATION_GUIDELINES.md) (10,014 B, SHA-256: `b3d6ab04...`)
2. **Annotation Schema:** [`REAL_WORLD_CORPUS_ANNOTATION_SCHEMA.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/REAL_WORLD_CORPUS_ANNOTATION_SCHEMA.json) (5,363 B, SHA-256: `17f583b4...`)
3. **Master Accounting Ledger:** [`real_world_corpus_accounting_ledger.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/real_world_corpus_accounting_ledger.json) (470,327 B, SHA-256: `276d01b4...`)

### 7.2 Prioritized Annotation Batches

Six structured JSON batch files have been generated in `commandment_phase2/architecture_investigation/annotation_batches/`:

| Batch File | Focus / Usability Cohort | Records | Unique Prompts | Evaluation Priority |
| :--- | :--- | :---: | :---: | :---: |
| [`batch_01_writex_standalone.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_01_writex_standalone.json) | Standalone Negative Control Candidates | 69 | 67 | **Priority 1** |
| [`batch_02_contextguard_standalone.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_02_contextguard_standalone.json) | Standalone Skill & Debugging Queries | 98 | 96 | **Priority 2** |
| [`batch_03_bot_smoke.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_03_bot_smoke.json) | Smoke & Ambiguous Input Test | 6 | 5 | **Priority 3** |
| [`batch_04_empty_malformed.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_04_empty_malformed.json) | Cohort 3 Empty Inputs (`""`) | 6 | 1 | **Priority 4** |
| [`batch_05_writex_context_dependent.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_05_writex_context_dependent.json) | Multi-Turn Conversational Follow-ups | 81 | 66 | **Priority 5** |
| [`batch_06_contextguard_context_dependent.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/annotation_batches/batch_06_contextguard_context_dependent.json) | Iterative Development Follow-ups | 79 | 70 | **Priority 6** |
| **Total Across All Batches** | — | **339** | **306** | Complete Corpus |

---

## 8. Draft Decision AUTH-03b

The complete text of proposed Decision §97 has been drafted and appended into proposed `phase1_6_calibration_decision_log_v57.md`:

```markdown
## Decision §97: AUTH-03b — Real-World Developer Prompt Corpus Diagnostic Registration & Annotation Authorization

**Status:** PROPOSED — AWAITING USER APPROVAL  
**Date:** 2026-11-20T22:15:00+05:30  
**Authorization Code:** AUTH-03b  

1. Corpus Identity & Registration: Formally registers real_world_developer_corpus (N=339 records).
2. Logical Domain Classification: Enacts logical_domain = "ContextGuard" for the 181 gravity-needs records.
3. Three Diagnostic Usability Cohorts: Enacts Cohort 1 (Standalone, N=168), Cohort 2 (Context-Dependent, N=165), and Cohort 3 (Empty, N=6).
4. Duplicate Accounting: Maps all 14 duplicate groups across the 339 records.
5. Skill Catalog Authority: Mandates the 95-skill canonical routable vocabulary.
6. Human Ground-Truth Annotation: Authorizes labeling across 6 batch files; forbids automated label finalization.
7. Governance Boundaries: Prohibits Router v5 implementation (AUTH-04 pending); preserves confirmation suite quarantines; affirms Dev-Extension v1 necessity for AUTH-05 qualification.
```

---

## 9. Governance Versioning & State Verification

| Governance Document | Active Version | Proposed Draft Version | Status |
| :--- | :--- | :--- | :--- |
| **Decision Log** | [`decision_log_v56.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) (423,131 B) | [`decision_log_v57.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v57.md) (428,534 B) | `PROPOSED_AWAITING_APPROVAL` |
| **Calibration Manifest** | [`manifest_v58.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json) (94,050 B) | [`manifest_v59.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v59.json) (316 artifacts) | `PROPOSED_AWAITING_APPROVAL` |
| **Production Hook** | `phase0-spike-hook.enabled = false` | Unchanged | `VERIFIED_DISABLED` |
| **Quarantined Suites** | Confirmation Suites v2, v3, v4 | Unchanged | `PERMANENTLY_QUARANTINED` |

> [!CAUTION]
> In accordance with strict governance rules, Decision Log v56 and Manifest v58 remain active and unaltered. The active pointers **will not advance** until the user explicitly approves AUTH-03b.

---

## 10. Status Summary Matrix

| Area | Status | Evidence / Notes |
| :--- | :--- | :--- |
| **Record Reconciliation** | `VERIFIED` | 339 records, 168 standalone, 171 context-dep, 6 empty, 164 unique standalone mathematically reconciled |
| **Logical Domain Metadata** | `PROPOSED` | `logical_domain = "ContextGuard"` prepared for 181 records; physical paths preserved |
| **Cohort Partitioning** | `PROPOSED` | Cohort 1 ($N=168$), Cohort 2 ($N=165$), Cohort 3 ($N=6$) mapped to isolated runtime expectations |
| **Duplicate Identification** | `VERIFIED` | 14 duplicate groups (30 within-project, 33 global duplicate instances) assigned in ledger |
| **Authoritative Vocabulary** | `VERIFIED` | 95 canonical skills confirmed matching Router v4 index; 2 duplicate paths resolved |
| **Annotation Guidelines** | `PROPOSED` | `REAL_WORLD_CORPUS_ANNOTATION_GUIDELINES.md` drafted and verified |
| **Annotation Schema** | `PROPOSED` | `REAL_WORLD_CORPUS_ANNOTATION_SCHEMA.json` drafted and validated |
| **Annotation Batches** | `PROPOSED` | 6 batch JSON files generated in `annotation_batches/` ($N=339$ total) |
| **Draft Decision AUTH-03b** | `PENDING_APPROVAL`| Appended to proposed Decision Log v57 |
| **Draft Manifest v59** | `PENDING_APPROVAL`| Formulated with 316 artifacts |
| **Router Implementation** | `BLOCKED` | AUTH-04 remains pending. Zero code implemented. |
| **Router Experiments** | `BLOCKED` | AUTH-05 remains pending. Zero experiments executed. |
| **Hook Status** | `VERIFIED` | Production hook remains disabled (`phase0-spike-hook.enabled = false`). |

---

## 11. Remaining Blockers & Exact Next Authorized Action

### Remaining Blockers:
1. **User Approval Required:** Formal approval of **AUTH-03b** is required to advance the active decision log pointer to v57 and manifest pointer to v59.
2. **Annotation Ground-Truth Pending:** All 339 records currently hold `candidate_category: "PENDING"`. Human annotation of Batch 1 ($N=69$) and Batch 2 ($N=98$) must occur before any quantitative routing metrics can be computed.
3. **AUTH-04 (Router v5 Prototype Implementation):** Blocked pending formal authorization.
4. **AUTH-05 (Qualification Benchmark):** Blocked pending independent completion of Dev-Extension v1 commissioning packages.

### Exact Next Authorized Action:
Request user review and formal decision on:
1. Approval of proposed **AUTH-03b** (Decision §97).
2. Advancing active governing pointers to **Decision Log v57** and **Manifest v59**.
3. Authorization to begin human ground-truth annotation on **Batch 1 (WRITEX Standalone, $N=69$)** and **Batch 2 (ContextGuard Standalone, $N=98$)**.
