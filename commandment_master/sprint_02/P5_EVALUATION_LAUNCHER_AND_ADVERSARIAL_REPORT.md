# Workstream B (`P5-LAUNCHER-01`) — Hardened Evaluation Launcher & Adversarial Report

**Implementation:** [governed_eval_launcher.py](file:///D:/Z_shared/Gravity%20needs/decide/commandment_master/sprint_02/governed_eval_launcher.py) (938 lines, Python standard library only)  
**Test Suite:** [test_governed_eval_launcher.py](file:///D:/Z_shared/Gravity%20needs/decide/commandment_master/sprint_02/test_governed_eval_launcher.py) (`11/11 OK`, `0.604s`, exit code `0`)

---

## 1. Closure of `PREF-01` through `PREF-05`

1. **`PREF-01` — Independently Pinned Governance Trust Root (`_verify_trusted_record`, L671–706; `run_governed_evaluation`, L709–938):**
   - Requires externally supplied `hmac_key` (>=16 bytes) and externally pinned `pinned_governance_bundle_sha256` pointing outside `candidate_dir` (`assert_outside_candidate`, L200–205).
   - Verifies canonical JSON HMAC-SHA256 via `hmac.compare_digest` (`compute_canonical_hmac`, L218–221).
   - Explicitly ignores `legacy_validator_output` and `caller_override_authorized` arguments (`L732–733`).
   - Enforces strict `trust_domain` separation: `SYNTHETIC_UNIT_TEST_ONLY` sets `any_synth=True`, guaranteeing `evaluation_authorized=False` (`L927–932`) so synthetic receipts can never escalate to real `evaluation_authorized=True`.
2. **`PREF-02` — Complete Canonical Validation (`_load_and_validate_snapshot`, L273–622; `strict_json_loads`, L165–179):**
   - Rejects duplicate JSON object keys and non-finite constants (`NaN`, `Infinity`, `-Infinity`) via `strict_json_loads`.
   - Validates prompt schema (`PROMPT_REQUIRED_KEYS`), label schema (`LABEL_REQUIRED_KEYS`), partition prefixes (`PARTITION_PREFIX`), four distinct actor identities (`author_id`, `annotator_a.annotator_id`, `annotator_b.annotator_id`, `adjudicator_id`), exact unanimous vs. adjudicated consistency, disjoint `required_skill_ids` / `acceptable_alternatives`, `PRODUCTION_QUOTAS` (`400` total: `60/60/100/100 (>=40 3+ tasks)/50/30`), normalized duplicate prompts, trigram Jaccard >= 0.80 near-duplicates, and disposition SHA-256 reconciliation.
3. **`PREF-03` — Single-Read Immutable Execution Snapshot (`ExecutableDatasetSnapshot`, L148–159):**
   - Reads and SHA-256-hashes prompt, label, disposition, and manifest bytes once (`read_once_bytes_sha256`, L208–215), rejects symlinks and restricted path tokens (`check_safe_path`, L182–197), and constructs deeply immutable frozen dataclasses wrapped in `MappingProxyType` passed straight to `runner_fn(snapshot)` without re-reading disk files.
4. **`PREF-04` — Transactional SQLite Single-Use Permission Consumption (`SQLitePermissionLedger`, L625–668):**
   - Separates reusable seal verification (`TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION`) from single-use permission consumption (`TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION`).
   - Uses `sqlite3` `isolation_level=None`, `PRAGMA synchronous=FULL`, and explicit `BEGIN EXCLUSIVE` transactions inserting `permission_id` (`PRIMARY KEY`) so concurrent callers fail closed via `sqlite3.IntegrityError`.
5. **`PREF-05` — Authenticated Screening Evidence Binding (`L823–855`):**
   - Requires HMAC-verified `TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE` bound simultaneously to `snapshot.prompts_sha256`, `snapshot.dispositions_sha256`, and full `required_historical_files` SHA-256 mapping from the trusted governance bundle—unless superseded by an explicit external human waiver signed inside the pinned seal attestation.

---

## 2. Adversarial Test Matrix (`11/11` Passed)

Verified via `python -B -m unittest discover -s commandment_master/sprint_02 -p test_governed_eval_launcher.py -v` (`Ran 11 tests in 0.604s`, `OK`, `Exit Code: 0`, saved in [WORKSTREAM_B_ADVERSARIAL_TEST_EVIDENCE.txt](file:///D:/Z_shared/Gravity%20needs/decide/commandment_master/sprint_02/WORKSTREAM_B_ADVERSARIAL_TEST_EVIDENCE.txt)):

| Adversarial Vector | Test Case | Result |
|---|---|---|
| Synthetic execution + anti-escalation (`evaluation_authorized=False`) | `test_01_and_10_valid_synthetic_runs_snapshot_and_blocks_real_escalation` | `ok` |
| Forged governance configuration / HMAC | `test_02_forged_governance_configuration_rejected` | `ok` |
| Post-seal dataset byte mutation | `test_03_dataset_mutation_detected_on_raw_bytes` | `ok` |
| Incorrect category / multi-task quotas (`QuotaSpec`) | `test_04_incorrect_category_quotas_rejected` | `ok` |
| Missing annotation roles or actor-role collision | `test_05_missing_annotation_roles_or_role_collision_rejected` | `ok` |
| Duplicate JSON keys & `NaN`/`Infinity` injection | `test_06_duplicate_json_keys_and_nonfinite_values_rejected` | `ok` |
| Missing or mismatched evaluation config SHA-256 | `test_07_missing_or_incorrect_eval_config_hash_rejected` | `ok` |
| Incomplete screening historical hash coverage | `test_08_incomplete_screening_evidence_rejected` | `ok` |
| Permission replay while preserving reusable seal | `test_09_permission_replay_blocked_while_reusable_seal_reusable` | `ok` |
| Concurrent SQLite `BEGIN EXCLUSIVE` race (`8` threads) | `test_10_concurrent_sqlite_permission_consumption_allows_exactly_one` | `ok` |
| Legacy validator `seal_verified=True` & caller override bypass | `test_11_legacy_validator_bypass_and_caller_override_ignored` | `ok` |

---

## 3. Remaining Human Governance Actions

- Provision real production HMAC / external signing key material outside the repository before any live `TRACK_B_DEV_V1` run.
- Approve/sign the pending policy question on complete historical screening vs. external human waiver in the real trust anchor.
- Author and independently annotate real `TRACK_B_DEV_V1` prompts and labels (prohibited in Sprint 02).
