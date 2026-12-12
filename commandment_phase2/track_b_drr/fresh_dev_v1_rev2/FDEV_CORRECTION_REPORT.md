# `TRACK_B_DEV_V1` — CORRECTIVE ENGINEERING REPORT (`FDEV-01`–`FDEV-06` & CONSISTENCY AUDIT)

**Status:** `CORRECTED INFRASTRUCTURE & SYNTHETIC VERIFICATION COMPLETE — NO PROMPTS/LABELS AUTHORED, NO CORPUS EXECUTION, NOT COMMITTED OR PUSHED`  
**Pre-Correction Reference Preserved:** `commandment_phase2/track_b_drr/fresh_dev_v1/` (`track_b_dev_v1_artifact_manifest.json` SHA-256 `f34b04c447c9fe2e2dd38a336acc41f54dc28102ea4c7c05a819c60d0126633b`) and `COMMANDMENT_TRACK_B_DEV_V1_READINESS_EXPORT.zip` (`bb2ec1e51439042262211c81d40be7b8ce29275cdd40f6a67410b3142d151e2d`)  
**Versioned Rev2 Directory:** `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/`

---

## 1. Resolution Summary Across Independent Review Findings (`FDEV-01`–`FDEV-06`)

### FDEV-01 — Dataset Seal Verification
- **Original Defect (`fresh_dev_v1/validate_track_b_dev_v1.py`, lines 424–439):** `--allow-partial` defaulted freely, `--manifest` was optional, and manifest verification checked only `dataset_name`, `canonical_catalog_sha256`, `quarantine_attestation`, and `status == "SEALED_FOR_AUTHORIZED_EVALUATION"` without checking actual data file sizes, hashes, record counts, protocol revision, or human authorization receipts.
- **Rev2 Fix:**
  - Replaced ambiguous flags with explicit `--mode {empty-template,draft,full,seal}`.
  - `draft` and `full` ALWAYS output `seal_verified: false` and `evaluation_authorized: false`.
  - `seal` REQUIRES `--manifest` conforming to `schemas/track_b_dev_v1_manifest.schema.json` (`track_b_dev_v1_dataset_manifest_rev2`), verifies `protocol_revision`, pinned `protocol_sha256`, `canonical_catalog_sha256`, path resolution without symlinks/traversal, exact `bytes`/`sha256`/`record_count` on `prompts_file` and `labels_file`, verified `dispositions_file` integrity, non-`PENDING` approval refs, AND a verified cryptographic seal authorization receipt JSON matching `seal_authorization_receipt_sha256` and `seal_approval_ref`.
- **Adversarial Verification:** `test_02_fdev01_mode_separation_and_cryptographic_seal` (`PASSED`).

### FDEV-02 — Mandatory Duplicate Adjudication
- **Original Defect (`fresh_dev_v1/validate_track_b_dev_v1.py`, lines 360–365, 388–392):** Intra-dataset and historical pairs with `trigram_jaccard >= 0.80` emitted `warnings` while leaving `valid: True`, with no disposition schema or content-hash binding. Moreover, Rev1's `make_synthetic_400` in tests had `70` unintended `J_3 >= 0.80` collisions masked by the warning-only behavior.
- **Rev2 Fix:**
  - Created `schemas/track_b_dev_v1_dispositions.schema.json` (`track_b_dev_v1_dispositions_rev2`) binding `scope` (`INTRA_DATASET` | `HISTORICAL_OVERLAP`), lexically sorted `(pair_id_a, pair_id_b)`, UTF-8 `prompt_a_sha256`, `prompt_b_sha256`, `measured_trigram_jaccard >= 0.8`, `reviewer_id`, `decision` (`KEEP_DISTINCT` | `FALSE_POSITIVE_OVERLAP`), and `rationale` (`>= 10` chars).
  - Unresolved `J_3 >= 0.80` pairs, prompt edits changing either hash (`stale disposition`), or orphaned dispositions whose `J_3` dropped below `0.80` all fail `--mode seal`.
  - Exact normalized duplicates continue failing in all active modes (`draft`, `full`, `seal`).
- **Adversarial Verification:** `test_04_fdev02_near_duplicate_blocks_seal_until_hash_bound_disposition` (`PASSED`), and `make_synthetic_400` updated with SHA-256-seeded tokens yielding zero false `J_3 >= 0.80` collisions.

### FDEV-03 — Annotation & Adjudication Integrity
- **Original Defect (`fresh_dev_v1/validate_track_b_dev_v1.py`, lines 233–249; `track_b_dev_v1_label.schema.json`, lines 58–86):** Checked only top-level `annotator_a.annotator_id != annotator_b.annotator_id`, left nested annotator objects unconstrained (`additionalProperties` missing, `primary_partition` without enum, `required_skill_ids` lacking `uniqueItems` or canonical/disjoint validation), did not check agreement truth on `AGREE_UNANIMOUS`, and omitted `adjudication_rationale` from the JSON schema even though the Rev1 adjudication guide referenced it.
- **Rev2 Fix:**
  - Enforced pairwise distinct IDs across `author_id`, `annotator_a.annotator_id`, `annotator_b.annotator_id`, and `adjudicator_id` (whenever present).
  - Enforced full strict validation (`ANNOTATOR_REQUIRED_KEYS` exact match, canonical 95 skills, disjointness, subtype/`task_count` partition invariants) inside BOTH `annotator_a` and `annotator_b`.
  - Required `AGREE_UNANIMOUS` to match identical `(primary_partition, negative_subtype, task_count, set(required_skill_ids))` across `annotator_a`, `annotator_b`, AND the final canonical label with `ambiguity_flag == False` across all three.
  - Required `adjudicator_id` and `adjudication_rationale` for all `ADJUDICATED` records, blocked `ambiguity_flag == True` from `seal` mode, and explicitly emitted `governance_notice` in validator output and handoff guides stating that distinct string IDs alone cannot independently prove human blindness or operational separation.
- **Adversarial Verification:** `test_05_fdev03_role_separation_and_adjudication_truthfulness` (`PASSED`).

### FDEV-04 — Historical Overlap Security
- **Original Defect (`fresh_dev_v1/validate_track_b_dev_v1.py`, lines 253–270):** `verify_allowlisted_historical_paths` authorized files by `os.path.basename()` alone, lacked explicit historical-overlap authorization receipt verification, did not check symlinks or path traversal explicitly before opening, and allowed arbitrary directories holding files with matching basenames.
- **Rev2 Fix:**
  - Historical overlap screening now requires a signed `--historical-overlap-auth` JSON receipt (`TRACK_B_DEV_V1_HISTORICAL_OVERLAP_AUTHORIZATION`, `approved == True`, non-pending `approval_ref`, approved canonical filenames).
  - Rejects `..` path traversal, restricted path tokens (`dev_extension`, `confirmation`, `writex`, `quarantine`, `blind_qual`, `fresh_dev_v1`), and ANY symlink component (`_has_symlink_component`).
  - Resolves via `os.path.realpath()` and requires exact equality to canonical `commandment_phase2/architecture_investigation/<filename>` plus pinned SHA-256 verification BEFORE opening file contents. Fails closed (`PermissionError`) on any discrepancy.
- **Adversarial Verification:** `test_06_fdev04_fdev06_quarantine_allowlist_and_synthetic_isolation` (`PASSED`).

### FDEV-05 — External Authoring & Role Blindness Hygiene
- **Original Defect (`fresh_dev_v1/TRACK_B_DEV_V1_AUTHORING_GUIDE.md`, line 10; `TRACK_B_DEV_V1_PROPOSED_PROTOCOL.md`, line 34):** Authoring guide referenced internal research files (`AUTH-06` failure taxonomy, `DRR_FAILURE_ATTRIBUTION_REPORT.md`), and external handoff materials were not isolated cleanly by role.
- **Rev2 Fix:**
  - Created three clean, strictly role-separated guides under `fresh_dev_v1_rev2/guides/`:
    - `EXTERNAL_AUTHOR_HANDOFF.md`
    - `BLIND_ANNOTATOR_HANDOFF.md`
    - `INDEPENDENT_ADJUDICATOR_HANDOFF.md`
  - Scrubbed all internal failure IDs (`PH2-*`, `DEV2-*`, `VAL1-*`, `DEV-DIAG-*`), router metrics/FPR rates, and internal report names from external-facing guides while explicitly separating **Permitted Inputs** vs **Strictly Blinded** items.
- **Adversarial Verification:** `test_07_fdev05_role_handoff_guides_blindness_hygiene` (`PASSED`).

### FDEV-06 — Self-Contained Synthetic Reproducibility
- **Original Defect (`fresh_dev_v1/test_validate_track_b_dev_v1.py`, lines 210–212; `validate_track_b_dev_v1.py`, lines 25–30):** Test suite read directly from `../../architecture_investigation/phase2_tuning_prompts_frozen_v1.jsonl` and relied on workspace-relative catalog path lookup, preventing standalone verification inside an unpacked readiness package.
- **Rev2 Fix:**
  - Removed all reads of historical repo files from `test_validate_track_b_dev_v1.py`; synthetic historical overlap tests now operate on temporary `TemporaryDirectory` files authorized via `SyntheticHistoricalAllowlist`, which is strictly rejected (`PermissionError`) by `validate_dataset(..., mode="seal")`.
  - Bundled read-only reference files (`skill_metadata_router_v4.json`, `score_router_v5.py`, `candidate_freeze_manifest_v5.json`, `drr_config.json`) in `fresh_dev_v1_rev2/references/` with automatic bundled catalog resolution and pinned SHA-256 verification.
- **Adversarial Verification:** `test_06_*`, `test_09_*`, and isolated temp-directory execution from extracted `COMMANDMENT_TRACK_B_DEV_V1_READINESS_REV2_EXPORT.zip` (`PASSED`).

---

## 2. Additional Consistency Audit Findings & Repairs (`CONS-01`–`CONS-03`)

1. **`CONS-01` Duplicate JSON Key Vulnerability:** Standard `json.loads()` / `json.load()` silently overwrites earlier duplicate keys, allowing key-shadowing tampering of manifests or JSONL records. Fixed across all parsing paths via `strict_json_loads(..., object_pairs_hook=_reject_duplicate_keys_hook)` (tested in `test_08_cons01_duplicate_json_key_rejection`).
2. **`CONS-02` Adjudication Field & Nested Schema Mismatch:** Rev1 `TRACK_B_DEV_V1_ADJUDICATION_GUIDE.md` L15 required `adjudication_rationale`, which did not exist in Rev1 `track_b_dev_v1_label.schema.json` or `LABEL_OPTIONAL_KEYS`, and Rev1 nested `annotator_a` / `annotator_b` schemas lacked `additionalProperties: false`, `primary_partition` enums, `negative_subtype`, `task_count`, `uniqueItems`, and `rationale`. Fixed uniformly in Rev2 label schema, validator, fixtures, and adjudicator handoff.
3. **`CONS-03` CLI Flag Contradiction (`--strict` vs `--allow-partial`):** Reconciled Rev1 docs referencing `--strict` against Rev1 code using `--allow-partial` by standardizing on `--mode {empty-template,draft,full,seal}` across validator, protocol Rev2, decision register, and handoff docs.
4. **Clarification Flagged Without Silent Methodology Change (`D-DEV-CLARIFY-01`):** For `CROSS_PROVIDER_EDGE`, Rev2 preserves `task_count >= 1` and `len(required_skill_ids) >= 1` while formally logging in `PROTOCOL_CLARIFICATION_AND_AMENDMENT_REGISTER.md` whether unsupported external provider sub-clauses count toward `task_count` for human confirmation before authoring begins.

---

## 3. Synthetic & Regression Verification Summary (Python `3.14.2`)

| Suite | Scope | Command | Exit Code | Result |
|---|---|---|---:|---|
| Rev2 Validator (`fresh_dev_v1_rev2/test_validate_track_b_dev_v1.py`) | `FDEV-01`–`FDEV-06`, `CONS-01`–`CONS-03` | `python test_validate_track_b_dev_v1.py -v` | `0` | `9 / 9 OK` (`14.818s`) |
| Preserved Rev1 Validator (`fresh_dev_v1/test_validate_track_b_dev_v1.py`) | Pre-correction Rev1 untouched check | `python fresh_dev_v1/test_validate_track_b_dev_v1.py -v` | `0` | `6 / 6 OK` (`1.704s`) |
| DRR `B0–B2-B` Suite (`test_drr_b0_b2_synthetic.py`) | Track B sealed router invariants | `python test_drr_b0_b2_synthetic.py -v` | `0` | `8 / 8 OK` (`2.117s`) |
| Router v5 Suite (`test_router_v5_synthetic.py`) | Frozen Router v5 intact | `python test_router_v5_synthetic.py -v` | `0` | `10 / 10 OK` (`0.799s`) |
