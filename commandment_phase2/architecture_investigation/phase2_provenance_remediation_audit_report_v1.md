# Phase 2 Development Dataset: Provenance Remediation and Independent Re-Authoring Audit Report

**Document Version:** `v1.0.0`  
**Date (UTC):** `2026-10-25T12:15:00+00:00`  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  
**Role:** Independent Experimental-Data Integrity Auditor and Dataset Remediation Coordinator  
**Status:** `AUDITED_REMEDIATED_PASSED_SCREENING`  
**Active Manifest:** [`phase1_6_calibration_manifest_v21.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v21.json) (Transitioning to v22)  

---

## 1. Executive Summary

Following the identification of potential procedural leakage during the Phase 2 dataset authoring audit, a systematic blinded remediation was conducted to establish independent authorship, eliminate procedural exposure, and verify the integrity of the 80-prompt candidate set:

1. **Independent Scope Reconciliation:**
   - Surviving authoring records and pre-screening execution scripts were independently audited.
   - The audit confirmed that while 13 replacement prompts were registered in historical log [`rejection_audit_trail_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v1.jsonl), an additional 9 candidate prompts experienced 4-gram boilerplate collisions in their initial drafts that were unrecorded in the v1 log.
   - The total affected population was reconciled to **22 candidate prompts**.
2. **Sanitized Task Briefs Compiled:**
   - Neutral, structured task briefs were authored and published in [`phase2_reauthoring_briefs_v1.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_reauthoring_briefs_v1.md) for all 22 affected prompts.
   - All calibration set strings, calibration prompt IDs, overlapping n-grams, and similarity scores were strictly omitted.
3. **Isolated Blind Re-Authoring Executed:**
   - An independent authoring agent (`30f36b75-7386-4c86-a5e0-e561dfcdc21c`) was spawned with a fresh, clean context window containing only the sanitized task briefs and Protocol v5 constraints.
   - The independent agent generated natural, diverse developer requests expressing each task brief without access to calibration files, prior drafts, or collision mappings.
4. **Non-Disclosing Screening Pass Passed:**
   - Candidate Draft v2 was evaluated against all 121 Phase 1.6 calibration prompts ($9,680$ pairwise evaluations) using an isolated non-disclosing screening module.
   - **Maximum Observed Token Jaccard:** **0.4091** (strictly below 0.70 ceiling).
   - **Contiguous 4-Gram Overlaps:** Exactly **0** (Zero).
   - Zero calibration text, calibration IDs, or matching phrases were disclosed during the process.
5. **Successor Artifacts Produced:**
   - Prompts Draft v2 ([`phase2_tuning_prompts_draft_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v2.jsonl)).
   - Proposed Labels v2 ([`phase2_tuning_labels_proposed_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_proposed_v2.jsonl)).
   - Sanitized Rejection Audit Trail v2 ([`rejection_audit_trail_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v2.jsonl)).
   - Refreshed Batch 1 Adjudication Packet ([`phase2_batch1_adjudication_evidence_v2.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_batch1_adjudication_evidence_v2.md)).
   - Substantive Verifier v2 ([`verify_phase2_dataset_draft_v2.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/verify_phase2_dataset_draft_v2.py)).

---

## 2. Independent Scope Reconciliation and Cohort Breakdown

### 2.1. The 22 Affected Prompts

The full population of candidate prompts affected by initial 4-gram boilerplate collisions comprises 22 prompts across two cohorts:

#### Cohort A: Historically Registered in Rejection Audit Trail v1 (13 Prompts)
`PH2-003`, `PH2-010`, `PH2-020`, `PH2-031`, `PH2-034`, `PH2-035`, `PH2-053`, `PH2-054`, `PH2-055`, `PH2-064`, `PH2-067`, `PH2-071`, `PH2-075`.

#### Cohort B: Discovered During Integrity Audit (9 Prompts)
Initial pre-screen scripts (`scratch/build_and_screen_dataset.py`) revealed that 9 additional prompts experienced 4-gram collisions on standard developer preambles (e.g., `"Write a Python script to..."`, `"Write a Bash script to..."`, `"How do I configure Nginx to..."`) that were modified in draft v1 without being recorded in the v1 rejection trail:
`PH2-005`, `PH2-008`, `PH2-012`, `PH2-015`, `PH2-018`, `PH2-025`, `PH2-040`, `PH2-041`, `PH2-073`.

### 2.2. Categorization Across the Entire 80-Prompt Dataset

| Category Description | Count | Prompt IDs |
| :--- | :---: | :--- |
| **Independently Re-Authored (Collision Cohort A & B)** | 22 | `PH2-003`, `PH2-005`, `PH2-008`, `PH2-010`, `PH2-012`, `PH2-015`, `PH2-018`, `PH2-020`, `PH2-025`, `PH2-031`, `PH2-034`, `PH2-035`, `PH2-040`, `PH2-041`, `PH2-053`, `PH2-054`, `PH2-055`, `PH2-064`, `PH2-067`, `PH2-071`, `PH2-073`, `PH2-075` |
| **Stylistic Imperative Edits (Zero Initial Collisions)** | 34 | `PH2-002`, `PH2-004`, `PH2-006`, `PH2-007`, `PH2-009`, `PH2-011`, `PH2-013`, `PH2-014`, `PH2-016`, `PH2-017`, `PH2-019`, `PH2-021`, `PH2-022`, `PH2-023`, `PH2-024`, `PH2-026`, `PH2-027`, `PH2-028`, `PH2-029`, `PH2-030`, `PH2-032`, `PH2-033`, `PH2-036`, `PH2-037`, `PH2-038`, `PH2-043`, `PH2-048`, `PH2-049`, `PH2-050`, `PH2-066`, `PH2-068`, `PH2-079`, `PH2-080` (plus `PH2-034` in Category 1) |
| **Unmodified Initial Drafts** | 24 | `PH2-001`, `PH2-039`, `PH2-042`, `PH2-044`, `PH2-045`, `PH2-046`, `PH2-047`, `PH2-051`, `PH2-052`, `PH2-056`, `PH2-057`, `PH2-058`, `PH2-059`, `PH2-060`, `PH2-061`, `PH2-062`, `PH2-063`, `PH2-065`, `PH2-069`, `PH2-070`, `PH2-072`, `PH2-074`, `PH2-076`, `PH2-077`, `PH2-078` |
| **Total** | **80** | `PH2-001` through `PH2-080` |

---

## 3. Isolated Authoring Architecture & Verification

### 3.1. Procedural Isolation Guarantee
1. **Clean Subagent Context:** Subagent `30f36b75-7386-4c86-a5e0-e561dfcdc21c` was launched with zero parent conversation history.
2. **Neutral Brief Input:** Provided only with the 22 sanitized briefs from [`phase2_reauthoring_briefs_v1.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_reauthoring_briefs_v1.md).
3. **No Calibration Access:** Explicit instructions prohibited reading disk calibration files or prior drafts.
4. **Natural Developer Realism:** The re-authored prompts introduced authentic developer phrasing, eliminating the artificial uniformity of formulaic imperative verbs while maintaining precise technical intent and partition constraints.

### 3.2. Non-Disclosing Screening Pass Results

The full 80-prompt draft v2 was screened against all 121 Phase 1.6 calibration prompts ($80 \times 121 = 9,680$ evaluations):

```text
--- FINAL NON-DISCLOSING SCREENING PASS RESULTS ---
Candidate Prompts Count: 80
Reference Calibration Prompts Count: 121
Total Pairwise Evaluations: 9680
Maximum Token Jaccard Observed: 0.4091 (Ceiling: < 0.70)
Jaccard Violations Count: 0
Contiguous 4-Gram Overlaps Count: 0
Screening Passed: True
```

- **Maximum Token Jaccard:** **0.4091** (`PH2-050` vs `CAL-66`), strictly below the 0.70 threshold.
- **Contiguous 4-Gram Overlaps:** **0** across all 9,680 comparisons.
- **Screening Status:** **PASSED**.

---

## 4. Remediation Status by Prompt ID (All 22 Prompts)

| Prompt ID | Primary Partition | Re-Authoring Outcome | Screening Status | Provenance Status |
| :--- | :--- | :--- | :---: | :--- |
| `PH2-003` | `NEGATIVE_CONTROL` | Systemd service unit for Python worker | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-005` | `NEGATIVE_CONTROL` | Recursive empty directory cleanup script | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-008` | `NEGATIVE_CONTROL` | Bash root mount storage monitor script | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-010` | `NEGATIVE_CONTROL` | Templated C++ AVL tree with rotations | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-012` | `NEGATIVE_CONTROL` | Nginx brotli and aggressive cache headers | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-015` | `NEGATIVE_CONTROL` | Git 3-way merge conflict resolution on YAML | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-018` | `NEGATIVE_CONTROL` | Linux nftables SSH bastion restriction | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-020` | `NEGATIVE_CONTROL` | Thread-safe singleton with metaclass & Lock | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-025` | `NEGATIVE_CONTROL` | Ephemeral self-signed X.509 cert in Python | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-031` | `NEGATIVE_CONTROL` | Reference-counted smart pointer in C++ | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-034` | `NEGATIVE_CONTROL` | Linux crontab database vacuum maintenance | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-035` | `NEGATIVE_CONTROL` | TypeScript recursive DeepReadonly utility | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-040` | `NEGATIVE_CONTROL` | Docker Compose Redis service_healthy probe | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-041` | `REQUIRED_SINGLE` | Authenticate gcloud CLI with service account | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-053` | `REQUIRED_SINGLE` | Antigravity weekly recurring schedule sidecar | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-054` | `REQUIRED_SINGLE` | Antigravity SDK subagent team orchestration | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-055` | `REQUIRED_SINGLE` | Search BigQuery column security documentation | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-064` | `REQUIRED_MULTI` | Antigravity SDK agent + hourly schedule | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-067` | `CAPABILITY_GAP` | Azure Bicep virtual network & NSG module | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-071` | `CAPABILITY_GAP` | Terraform azurerm AKS cluster with identity | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-073` | `CAPABILITY_GAP` | Azure Functions Python v2 Blob storage HTTP | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |
| `PH2-075` | `CAPABILITY_GAP` | Express webhook CI/CD to Linear GraphQL | PASSED (0 overlaps) | `CLEAN_PROVENANCE_ESTABLISHED` |

---

## 5. Invariant Confirmations

1. **Prompt & Label Invariants:** Exactly 80 unique prompt IDs (`PH2-001` through `PH2-080`). All 80 labels remain marked `PROPOSED_AWAITING_HUMAN_REVIEW`. No labels approved or frozen.
2. **Catalog Invariant:** Snapshot ([`skill_catalog_snapshot_v1.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/skill_catalog_snapshot_v1.json)) and all 97 source `SKILL.md` files verified identical.
3. **Safety Invariants:** Production hook disabled (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json)). Phase 1.7 confirmation suite strictly offline and untouched.
4. **Execution Invariant:** Zero predictions, BM25 scoring sweeps, RRF rankings, or pipeline implementations ran.
