# `TRACK_B_DEV_V1` Fresh Development Readiness — Human Decision Sheet

**Scope:** Minimum operational workflow and pending governance sign-offs required to unblock `TRACK_B_DEV_V1` (`N = 400`, `N_req = 200`).  
**Baseline Governance Preserved:** `Decision Log v59` / `Manifest v61`, `Router v4`, `Frozen Router v5` (`E6_tau_9_0_full_12_0`), `DRR B0–B2-B`, `score_router_v5.py`, permanent quarantine of `Suite v4` / `Dev-Extension v1` / blind confirmation files.  
**Notice:** Zero prompts or labels authored; zero waivers approved; zero corpus experiments executed.

---

## 1. Workflow Status & Pending Approval Register

| Stage / Control | Current Governance Status | Concrete Operational & Technical Requirements | Operator Action Needed |
|---|---|---|---|
| **Rev2 Validation Infrastructure (`fresh_dev_v1_rev2` + `governed_eval_launcher_v2.py`)** | `ENACTED` (infra & synthetic tests only) | Enforces `N=400` quotas (`60/60/100/100 (>=40 3+ tasks)/50/30`), 4-role separation, strict JSON parsing, disposition checks, SQLite HMAC-anchored single-use ledger, bound evaluator registry. | `[ ]` Approve `governed_eval_launcher_v2.py` as mandatory execution entry (`D-DEV-PREFLIGHT-02`). |
| **1. Independent Prompt Authoring (`D-DEV-AUTH-01`)** | `PENDING HUMAN APPROVAL` | Human authors receive ONLY sanitized `guides/EXTERNAL_AUTHOR_HANDOFF.md` + official skill capability definitions (`N=400`, matching exact partition quotas & diversity). Zero router failure IDs, calibration numbers, or `AUTH-06`/DRR metrics exposed. | `[ ]` Sign `D-DEV-AUTH-01` & record external `authoring_approval_ref`. |
| **2. Blinded Dual Annotation (`D-DEV-ANNOT-01`)** | `PENDING HUMAN APPROVAL` | Two independent annotators (`annotator_a_id != annotator_b_id != author_id`) receive ONLY `(id, prompt)` + official skill catalog via `guides/BLIND_ANNOTATOR_HANDOFF.md`. Author rationale & peer votes withheld. | `[ ]` Assign distinct human actors & authorize blind pass. |
| **3. Independent Adjudication (`D-DEV-ANNOT-01`)** | `PENDING HUMAN APPROVAL` | Distinct fourth actor (`adjudicator_id` pairwise disjoint from author + A + B) resolves all disagreements and `ambiguity_flag == true` cases with `>= 8` char `adjudication_rationale` via `guides/INDEPENDENT_ADJUDICATOR_HANDOFF.md`. Still blinded to router predictions. | `[ ]` Assign fourth actor & sign adjudication completion. |
| **4. Authorized Historical Screening (`D-DEV-OVL-01` & `S02-A05`)** | `PENDING HUMAN APPROVAL` *(Policy: Waivers Disabled)* | Run `--check-historical-overlap` against ONLY the **4 pinned canonical historical dev files** (`phase2_tuning_prompts_frozen_v1`, `development_diagnostic_prompts_v1`, `v2`, `development_validation_prompts_v1`) producing HMAC-signed `TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE` bound to exact candidate `prompts_sha256` & `dispositions_sha256` (with pairwise trigram `>= 0.80` human dispositions). `Suite v4` & `Dev-Extension v1` remain inaccessible. Waivers remain **DISABLED** (`ALLOW_SCREENING_WAIVER = False`) unless separately ratified. | `[ ]` Issue signed `D-DEV-OVL-01` receipt OR ratify waiver policy explicitly. |
| **5. External Trust-Root Custody (`S02-A01`/`S02-A02`)** | `OPERATOR ACTION REQUIRED` | Provision real external HMAC key (`>= 16` bytes, outside repository & `candidate_dir`), pin `governance_bundle.json` SHA-256 and `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json` SHA-256, and run `TrustedSQLitePermissionLedger.initialize_operator_ledger(...)` once in OS-restricted external custody before any evaluation run. | `[ ]` Provision out-of-repo trust root + initialize SQLite ledger anchor. |
| **6. Reusable Dataset Sealing (`--mode seal`)** | `PENDING HUMAN APPROVAL` | Verify `validate_track_b_dev_v1.py --mode seal` exits `0` AND sign external HMAC `TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION` (`trust_domain = "PRODUCTION_HUMAN_TRUST_ANCHOR"`) bound to exact `prompts_sha256`, `labels_sha256`, `dispositions_sha256`, `manifest_sha256`, `protocol_sha256`, and `catalog_sha256`. | `[ ]` Sign reusable seal attestation (`seal_approval_ref`). |
| **7. Single-Use Evaluation Permission (`D-DEV-EVAL-01`)** | `PENDING HUMAN APPROVAL` | Issue single-use HMAC `TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION` binding exact `permission_id`, `sealed_manifest_sha256`, `approved_eval_config_id`, `approved_eval_config_sha256`, `approved_evaluator_id`, and `approved_evaluator_code_sha256` before calling `execute_production_evaluation(...)`. | `[ ]` Issue single-use token only after Items 1–6 pass cleanly. |

---

## 2. Non-Blocking Protocol Clarifications

- **`D-DEV-CLARIFY-01` (`CROSS_PROVIDER_EDGE` `task_count`):** Validator enforces `task_count >= 1` and `len(required_skill_ids) >= 1` uniformly; human operator may optionally confirm whether external sub-tasks are excluded from `task_count`.
- **`Rev2-A1..A5` Optional Enhancements:** (`NDCG@8` secondary metric, catalog semver field, `HARD_TECHNICAL` stratum spread, dual CP confidence upper bound) remain optional amendments requiring explicit approval prior to authoring if adopted.
