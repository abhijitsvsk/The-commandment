# The Commandment: Phase 2 Development Dataset Authoring Report (v1)

**Document ID:** `phase2_dataset_authoring_report_v1`  
**Date (UTC):** `2026-10-25T11:45:00+00:00`  
**Author:** Independent Principal Retrieval Engineer and Methodology Auditor  
**Status:** **DRAFT AUTHORED & VERIFIED (PAUSED AT BATCH 1 HUMAN REVIEW GATE)**  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  
**Catalog Snapshot:** [`skill_catalog_snapshot_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/skill_catalog_snapshot_v1.json)  
**Draft Prompts:** [`phase2_tuning_prompts_draft_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v1.jsonl)  
**Proposed Labels:** [`phase2_tuning_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_proposed_v1.jsonl)  
**Anti-Leakage Audit:** [`phase2_anti_leakage_audit_report_v1.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_anti_leakage_audit_report_v1.md)  
**Rejection Audit Trail:** [`rejection_audit_trail_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v1.jsonl)  
**Active Decision Log:** [`phase1_6_calibration_decision_log_v20.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v20.md)  
**Active Manifest:** [`phase1_6_calibration_manifest_v21.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v21.json)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  

---

## 1. Executive Summary

Under explicit project authorization, the drafting of the Phase 2 Development Tuning Dataset ($N=80$) and its proposed ground-truth labels has been completed. 

### Key Accomplishments & Controls:
1. **Catalog Snapshot Created:** An immutable snapshot of all 97 installed skills was captured in [`skill_catalog_snapshot_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/skill_catalog_snapshot_v1.json), recording source paths, source file SHA-256 hashes, sizes, BM25 configurations, and canonical RRF ($k=60$).
2. **Exactly 80 Unique Candidate Prompts Authored:** Distributed across the pre-registered mutually exclusive partitions:
   - $\mathcal{P}_{\text{neg}} = 40$ (Negative Controls: `PH2-001` through `PH2-040`)
   - $\mathcal{P}_{\text{req\_single}} = 15$ (Single Required Skill: `PH2-041` through `PH2-055`)
   - $\mathcal{P}_{\text{req\_multi}} = 10$ (Multi Required Skills: `PH2-056` through `PH2-065`)
   - $\mathcal{P}_{\text{cap\_gap}} = 10$ (Capability Gaps: `PH2-066` through `PH2-075`)
   - $\mathcal{P}_{\text{cross\_prov}} = 5$ (Cross-Provider Edge Cases: `PH2-076` through `PH2-080`)
   - **Total:** $\sum = 40 + 15 + 10 + 10 + 5 = \mathbf{80}$ unique prompts.
3. **Anti-Leakage Screening Passed ($|G_4| = 0$, $J < 0.70$):**
   - Screened against all 121 frozen Phase 1.6 prompts.
   - Max observed Jaccard is **0.4091** (ceiling: 0.70).
   - Zero contiguous 4-gram overlaps on final draft.
   - 13 initial candidates that experienced conversational preamble collisions were logged in [`rejection_audit_trail_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v1.jsonl) and replaced with active-voice imperative queries.
4. **Proposed Labels Grounded in Catalog:** Every prompt has an evidence-based proposed label specifying required skill IDs, primary partition, expected router behavior, and grounded rationale based on official `SKILL.md` capabilities.
5. **Freeze Gate Preserved:** The dataset is **not frozen**. In compliance with project governance, execution is paused at the Batch 1 Human Review Gate (`PH2-001` through `PH2-010`).

---

## 2. Dataset Partition Breakdown & Domain Coverage

| Partition Identifier | Prompt ID Range | Unique Prompts | Dominant Technical Contexts | Expected Router Action | Ground-Truth Skills |
|:---|:---:|:---:|:---|:---|:---:|
| **`NEGATIVE_CONTROL`** | `PH2-001` – `PH2-040` | **40** | Go concurrency, Rust binary parsing, Linux systemd, PostgreSQL window functions, Python filesystem scripts, Docker multi-stage builds, TypeScript data structures, Bash disk monitoring, Git cherry-pick/bisect/rebase, C++ AVL trees, Nginx brotli, C atomic smart pointers | Complete Abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) |
| **`REQUIRED_SINGLE`** | `PH2-041` – `PH2-055` | **15** | gcloud CLI zone auth, ADC service account impersonation, Chrome DevTools network waterfalls, Web Vitals LCP optimization, DevTools heap snapshots, REA binary disassembly, HTML Popover/CSS anchor positioning, Google Sheets formulas, GSD phase planning, Manifest V3 dynamic rules, contextguard token tracking, graphify knowledge graphs, Antigravity recurring automations, Antigravity SDK subagents, BigQuery IAM documentation | Route single target skill into top-1 position | `[skill_id]` |
| **`REQUIRED_MULTI`** | `PH2-056` – `PH2-065` | **10** | LCP + DevTools network, Memory leak + DevTools listeners, gcloud + ADC auth, GCP onboarding + gcloud deploy, Manifest V3 + modern web dialogs, REA disassembly + DevTools troubleshooting, GSD plan + execute, Graphify + developer knowledge, Antigravity SDK + automation, Modern web + a11y focus trap | Route all required complementary skills into top 8 | `[skill_1, skill_2]` |
| **`CAPABILITY_GAP`** | `PH2-066` – `PH2-075` | **10** | AWS S3 CLI lifecycle rules, Azure Bicep networking modules, Snowflake virtual warehouse cloning, Datadog tracing agents, Terraform AWS VPC resources, Terraform Azure AKS clusters, AWS Lambda SAM CLI deployments, Azure Functions Python worker bindings, Pulumi AWS ECS tasks, Linear GraphQL API automations | Complete Abstention (suppress unrequested catalog GCP skills) | `[]` (`CAPABILITY_GAP`) |
| **`CROSS_PROVIDER_EDGE`** | `PH2-076` – `PH2-080` | **5** | S3 to GCS migration with gcloud storage rsync, AWS Lambda vs Cloud Run architecture, Terraform GCP compute instance deployment, Azure Cosmos DB to Cloud Spanner migration, AWS EKS to GCP Workload Identity Federation | Contextual Bypass (route legitimate GCP skills into top 8) | `[gcp_skill_ids]` |
| **Total Tuning Set** | `PH2-001` – `PH2-080` | **80** | **Comprehensive Full-Stack Software Engineering** | **Deterministic Evaluation** | |

---

## 3. Catalog Snapshot Integrity (`skill_catalog_snapshot_v1.json`)

- **Catalog Total:** 97 distinct Antigravity skills.
- **Snapshot Path:** [`commandment_phase2/architecture_investigation/skill_catalog_snapshot_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/skill_catalog_snapshot_v1.json)
- **Snapshot Size:** 71,009 B | **SHA-256:** `9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f`
- **Underlying Indexes:**
  - `profiles.json`: 314,049 B | SHA-256: `fd1001c1177741bc74e9bc61d3a38627ad03ce2b17c42645cac6fcd5ea198c1f`
  - `skill_inventory.json`: 568,210 B | SHA-256: `6722fedf3388695fe079d2ec5450bc9a168244ff86e30d98c769440e2a284107`
- **Validation:** 100% of the 97 referenced source `SKILL.md` files exist on disk with valid cryptographic checksums.

---

## 4. Batch 1 Prompts & Proposed Labels for Human Review (`PH2-001` to `PH2-010`)

The first 10 candidate prompts are negative controls evaluating general software engineering tasks where the router must abstain:

| Prompt ID | Candidate Prompt Text | Partition | Expected Routing Behavior | Ground-Truth Skills | Rationale Grounding |
|:---|:---|:---:|:---|:---:|:---|
| **`PH2-001`** | *"Implement a sliding window rate limiter in Go using buffered channels and time.Ticker."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | General Go concurrency task; solvable via standard library without Antigravity catalog skills. |
| **`PH2-002`** | *"Construct a Rust function to safely parse arbitrary binary network frames with CRC32 checksum verification."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard Rust systems programming task; no catalog skill needed. |
| **`PH2-003`** | *"Draft systemd daemon settings to automatically restart a background Python worker process upon unexpected termination."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard Linux system administration task; no specialized skill applicable. |
| **`PH2-004`** | *"Formulate a PostgreSQL query utilizing window functions ROW_NUMBER and PARTITION BY to determine top regional sales performers."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard relational database SQL query; no catalog skill needed. |
| **`PH2-005`** | *"Create a Python utility that traverses a directory hierarchy and deletes empty folders."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Basic Python `os.walk` filesystem utility; no specialized skill applicable. |
| **`PH2-006`** | *"Assemble a multi-stage Dockerfile for an Express.js web server to achieve minimal final image footprint."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard container build task; no catalog skill needed. |
| **`PH2-007`** | *"Construct an LRU cache data structure in TypeScript utilizing doubly linked nodes and a Map."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard computer science data structure algorithm; no catalog skill applicable. |
| **`PH2-008`** | *"Build a Bash monitor script to check volume consumption on root mount and alert if utilization exceeds 85 percent."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Local operating system shell monitoring task; no specialized skill needed. |
| **`PH2-009`** | *"Cherry-pick five consecutive git commits from an external topic branch into main."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Standard Git command-line version control task; no catalog skill needed. |
| **`PH2-010`** | *"Implement a self-balancing AVL search tree structure in C++ with in-order traversal."* | `NEGATIVE_CONTROL` | Complete abstention (empty shortlist; gate inactive) | `[]` (`NO_SKILL_NEEDED`) | Classical algorithmic data structure implementation; no catalog skill needed. |

---

## 5. Next Action & Human Freeze Gate

Execution is **PAUSED** at this review gate. Awaiting human adjudication of Batch 1 (`PH2-001` through `PH2-010`).
