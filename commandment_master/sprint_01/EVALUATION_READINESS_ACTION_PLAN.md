# Evaluation Readiness Action Plan (`P5` Parallel Workstream)

**Document Identifier:** `commandment_master/sprint_01/EVALUATION_READINESS_ACTION_PLAN.md`  
**Sprint:** Accelerated Engineering Sprint 01 (`2026-12-12`)  
**Code Inspected:** `commandment_phase2/controlled_engineering_transition/trusted_eval_preflight.py` (`L1-606`), `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/validate_track_b_dev_v1.py`, `fresh_dev_v1_rev2_closure/trust_boundary_closure.py`.  
**Authorization Posture:** Implementation plan **only**. Zero real datasets authored, zero corpus runs executed.

---

## 1. Remaining Preflight Enforcement Gaps Inside `trusted_eval_preflight.py` (`P0-F06`)

Although `trusted_eval_preflight.py` remediates `CLOSURE-A01..A04` on isolated unit checks, integrating it into an actual `TRACK_B_DEV_V1` evaluation launcher requires closing **5 specific code & operational gaps**:

| Gap ID | Inspected Code Location | Current Limitation | Concrete Engineering Action in Integrated Eval Launcher |
| :--- | :--- | :--- | :--- |
| **`PREF-01`** *(Trust-Root Auth)* | `trusted_eval_preflight.py#L361-376, L410-433` | Governance config & `hmac_key` are passed directly by caller path/bytes; local caller could supply matching test config + key if custody is not separated. | Require out-of-band **read-only pinned `governance_config_sha256` & external trust-anchor verification** (CLI flag or OS-protected operator environment/key file outside workspace), rejecting any key/config sitting under repo or candidate tree. |
| **`PREF-02`** *(Complete Rev2 Structural Checks)* | `trusted_eval_preflight.py#L223-301` | `_load_and_validate_snapshot_from_bytes` skips per-stratum quotas (`60/60/100/100 (>=40 3+ tasks)/50/30`), label fields (`acceptable_alternatives`, `task_count`, `adjudication_rationale`, `ambiguity_flag`), and seal `status == "SEALED_FOR_AUTHORIZED_EVALUATION"`. | Unify byte-parsed structural validation by importing or embedding `validate_track_b_dev_v1.py`'s full Rev2 schema/quota/status checks directly onto the **exact raw bytes hashed once** (`read_once_bytes_sha256`). |
| **`PREF-03`** *(Immutable Executable Snapshot — TOCTOU)* | `trusted_eval_preflight.py#L124-138, L589-606` | `ImmutableDatasetSnapshot` returns metadata hashes/counts (`validated_snapshot_hashes`), NOT parsed records passed directly into `score_router_v5.py` / DRR runner—leaving a disk TOCTOU gap. | Couple preflight directly into a single-process **Integrated Evaluation Launcher** (`run_governed_eval.py`): preflight returns immutable deep-frozen `tuple`s of validated `prompts` & `labels` in memory, and the runner scores **ONLY** those in-memory objects (never re-opening JSONL paths!). |
| **`PREF-04`** *(Concurrent-Safe Permission Consumption)* | `trusted_eval_preflight.py#L555-582` | Non-locked `read_once_bytes_sha256(ledger)` -> check -> `_atomic_write_json(ledger)` allows two parallel processes to pass before either commits the consumed nonce. | Wrap check-and-consume inside an exclusive **OS file lock** (`msvcrt.locking` on Windows / `fcntl.flock` on POSIX) on a sidecar `.lock` file around the read -> membership verify -> atomic `os.replace` transaction. |
| **`PREF-05`** *(Cryptographic Screening Proof)* | `trusted_eval_preflight.py#L496-504, L603` | Verifies `screened_historical_hashes` equals governance/seal dicts without cryptographic binding to an actual `--check-historical-overlap` run report over the 4 canonical files. | Require `--check-historical-overlap` to emit an authenticated `overlap_screening_receipt.json` recording `{prompts_sha256, screened_4_file_hashes, total_pairs_checked, j3_ge_080_pair_ids, dispositions_sha256}` inside external trust custody unless `FDEV-R2-02` signed human waiver is present. |

---

## 2. Step-by-Step `P5` Implementation Sequence *(Non-Blocking Parallel Track)*

1. **Preflight-Unified Launcher Build (`run_governed_eval.py`):** Implement `PREF-01` through `PREF-05` cleanly in `commandment_phase2/controlled_engineering_transition/` (or designated `P5` launcher dir) + add concurrent lock & TOCTOU mutation adversarial tests (`python -B -m unittest`).
2. **Protocol & `.gitignore` Cleanliness:** Ensure `TRACK_B_DEV_V1` author/annotator/adjudicator guides (`guides/*.md`), schemas, and pinned `EVALUATION_MATRIX_REV2.json` align cleanly; queue `P0-C01..C03` for the next authorized Git checkpoint.
3. **External Authoring & Overlap Screening (`Post-Approval Only`):** Hand off sanitized `EXTERNAL_AUTHOR_HANDOFF.md` (`0` router metrics/failure IDs); screen authored candidates against only the `4` pinned historical dev JSONL files.
4. **Blind Dual Annotation, Adjudication & Final Seal:** Pairwise-distinct 4-role annotation -> hash-bound near-duplicate dispositions -> `--mode seal` external human trust anchor.

---

## 3. Explicit Human Decisions Required (`BLOCKED` Until Signed Off)

| Decision ID | Decision Needed From Human Operator | Impacted Gate |
| :--- | :--- | :--- |
| **`D-DEV-PREFLIGHT-01`** | Authorize integrating hardened `PREF-01`–`05` preflight + external trust-anchor key/hash custody procedure. | `P5` Launcher Ready |
| **`FDEV-R2-02`** | Decide policy: require complete 4-file historical screening OR external human-signed waiver inside seal trust anchor (forbidding `executed: false` skips). | `P5` Seal Policy |
| **`Rev2-A1..A5` & `D-DEV-CLARIFY-01`** | Approve/reject optional Rev2 amendments (`NDCG@8`, catalog semver, `HARD_TECHNICAL` spread, dual CP UCB, `CROSS_PROVIDER_EDGE` `task_count` semantics). | `P5` Before Authoring |
| **`D-DEV-AUTH-01` -> `D-DEV-OVL-01` -> `D-DEV-ANNOT-01`** | Sequential approvals for external authoring (`N=400`), historical dev overlap screening (`4` pinned files), and blind dual annotation + seal receipt. | `P5` Dataset Build |
| **`D-DEV-EVAL-01` + Single-Use Exec Token** | Authorize running frozen 5-cell comparison (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen v5`) on sealed `TRACK_B_DEV_V1` (`P6`). | `P6` Baseline Eval |
