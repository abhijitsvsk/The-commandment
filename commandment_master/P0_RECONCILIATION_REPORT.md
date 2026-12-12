# The Commandment — `P0` Reconciliation Report (`P0-F01`–`P0-F08`)

**Document Identifier:** `commandment_master/P0_RECONCILIATION_REPORT.md`  
**Task Scope:** `MP-P0-01` (`2026-12-12`)  
**Scope:** Verifies every finding `P0-F01` through `P0-F08` raised during independent review of `COMMANDMENT_MASTER_PROJECT_STATE_AUDIT_EXPORT.zip` and `COMMANDMENT_CONTROLLED_ENGINEERING_TRANSITION_EXPORT.zip` against canonical source records, documenting resolutions, remaining source contradictions, and `UNVERIFIED` boundaries.

---

## 1. Item-by-Item Finding Reconciliation

### `P0-F01` — Latency Semantics & Boundaries (`VERIFIED`)
- **Audit Inconsistency Found:** `commandment_project_state_audit/` mixed `<= 50 ms` (`GOVERNANCE_RECONCILIATION.md#L13`) and `< 50 ms` (`MASTER_PROJECT_STATE_AUDIT.md#L15`, `CONSOLIDATED_PROJECT_ROADMAP.md#L26`) without reconciling the enacted amendment or separating latency scopes.
- **Canonical Authority Verified:**
  1. `PROJECT_DECISIONS_AND_GUARDRAILS.md#L27`: Runtime hook fail-open violation threshold **`> 50 ms`**.
  2. `phase2_protocol_v5_amendment_1_approved.md#L46` (`2026-10-29`): Enacted **`P95 Latency <= 50.0 ms`** for Gate 4.
  3. `ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L272-273, L293, L304, L333` (`AMD-D8-B`, `AMD-D8-C`), **formally enacted via `AUTH-04`** (`phase1_6_calibration_decision_log_v59.md#L3100-3115`, `2026-12-09`), and carried into `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json#L71, L90, L114-115`: Tightened current experimental benchmark threshold to strict **`P95 < 50.0 ms`** under each population's governing schedule (`80 x 100 = 8,000` Dev `E-0..E-6` `L[7599]`; `150 x 54 = 8,100` `E-7` `Dev-Ext v1` `L[7694]`; `400 x 20 = 8,000` `TRACK_B_DEV_V1` `L[7599]`; `80 x 100` or `100 x 80 = 8,000` Suite v3+, `gc.disable()` restored in `finally`).
- **Mandatory Three-Layer Latency Separation:**
  1. *Internal router latency (`router.route(q)` warm in-process):* `v4 = 2.966 ms`, `E6 = 1.2807 ms`, `DRR B2-A = 3.1305 ms`.
  2. *Process startup latency (`phase0_spike/benchmark_results.json#L2-22`):* `python_startup` cold `82.636 ms` / warm `p95 = 105.291 ms`; `node_startup` cold `110.664 ms` / warm `p95 = 140.329 ms`.
  3. *End-to-end integration latency (`phase0_spike/benchmark_results.json#L93-124`):* `python_e2e_rec` warm `median = 145.401 ms`, **`p95 = 406.793 ms`** (`max = 460.759 ms`); `node_e2e_rec` `p95 = 193.505 ms`. Production end-to-end hook latency on a real router bridge remains **`UNVERIFIED`** (`P4`/`P8`).
- **Resolution Status:** **`RESOLVED`** in `MASTER_PROJECT_CONTEXT.md`, `MASTER_DECISION_INDEX.md`, and `P1_TASK_PROPOSAL.md`.

---

### `P0-F02` — Frozen Router v5 (`E6_tau_9_0_full_12_0`) Status (`VERIFIED`)
- **Audit Inconsistency Found:** Prior audit files (`MASTER_PROJECT_STATE_AUDIT.md#L31`, `GOVERNANCE_RECONCILIATION.md#L22, L34, L55`, `TECHNICAL_DEBT_AND_BLOCKERS.md#L57`) misattributed CapGap failure to the frozen candidate or Track A `E-6` broadly (`"Track A closed with CapGap failure on relaxed E-6"` / `"Frozen Router v5 failed qualification"`).
- **Canonical Authority Verified:**
  - `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L13-15, L48-53, L151-170` & `candidate_freeze_manifest_v5.json#L5-24` (`4ED04983...`, `AUTH-06` in `decision_log_v59.md#L3141-3164`):
    - **Frozen `E6_tau_9_0_full_12_0`** (mechanically equivalent to Baseline + `E-1` metadata + frozen `(9.0, 6.0, 12.0)` gate) **PASSED all 4 historical development feasibility targets** on `N=370`: `Macro Recall@8 = 96.9697%` (`>= 90%`), `NegFPR = 9.8684%` (`15/152 <= 10%`), **`CapGap = 0.0000%` (`0/42`)**, `P95 = 1.2807 ms` (`< 50 ms`).
    - **Only the `5` rejected relaxed `E-6` configurations** (`tau_meta <= 8.0` or `full_consensus_min = 8.0`) failed CapGap (`1/42 = 2.3810%` on `PH2-075`) and NegFPR (`11.8421%–17.7632%`).
    - Why `AUTH-07` was withheld (`BLOCKED`): passing saturated `N=370` dev feasibility is **not** independent confirmation, because `E-1` metadata consumed `93%` of remaining FPR margin (`0.6579% -> 9.8684%`, only `0.1316 pp` below `10%`, narrow `PH2-075` consensus margin).
- **Resolution Status:** **`RESOLVED`** across `MASTER_PROJECT_CONTEXT.md`, `MASTER_COMPONENT_REGISTER.json`, `MASTER_EVIDENCE_INDEX.json`, and `MASTER_BLOCKER_REGISTER.md`.

---

### `P0-F03` — `R1` Deduplication vs. Canonical Identity Management (`VERIFIED`)
- **Audit Inconsistency Found:** `CONSOLIDATED_PROJECT_ROADMAP.md#L13, L22, L56` and `RESEARCH_TO_PRODUCT_MAPPING.md#L15` placed `R1` retrieval corpus deduplication (`97 -> 95`) directly on the mandatory v1 release critical path without empirical Commandment corpus evidence.
- **Canonical Authority Verified:**
  - `DRR_B0_B2_IMPLEMENTATION_REPORT.md#L17-18` & `R1_R2_MATHEMATICAL_AND_CONTROL_SPECIFICATION.md#L10-19`: `profiles.json` holds `97` records for `95` unique IDs (`contextguard` `[0, 86]`, `retrieving-developer-knowledge` `[92, 93]`). `DRR B2-A` achieved its historical `N=370` results (`96.6450%` Macro, `0.6579%` FPR, `0/42` CapGap) using `97/95` with last-positive retention (`drr_fusion.py#L193-199`).
  - `UNRESOLVED_ISSUES_REGISTER.md#L25`: `R1` deduplication alters `df(t)`, `avgdl`, and ranking semantics; its empirical delta over `B2-A` has **only** been tested synthetically (`r1_r2_isolated_research.py`) and remains unmeasured on real corpora.
- **Resolution Status:** **`RESOLVED`** — Separated **canonical skill identity resolution** (`P3` infrastructure knowing the authoritative `SKILL.md` path) from **`R1` retrieval corpus deduplication** (`P6` prioritized hypothesis, NOT a release blocker).

---

### `P0-F04` — Dataset Independence & Development-to-Confirmation Separation (`VERIFIED`)
- **Audit Inconsistency Found:** `CONSOLIDATED_PROJECT_ROADMAP.md#L36` contained a critical typo (`"Capability-Gap Activation <= 10%"` instead of `0%`), and prior audit narrative blurred fresh dev qualification with final confirmation.
- **Canonical Authority Verified:**
  - `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json#L87, L109`: Strictly **`cap_gap_injections == 0`** (`0/50`) and explicitly states `"Track B fresh-dev selection does not authorize production deployment or blind qualification (AUTH-07+)."`.
  - `PROJECT_DECISIONS_AND_GUARDRAILS.md#L52-55` (`Rule 3.1`) & `decision_log_v59.md#L2984-2988` (`AUTH-02`): Suites v1–v4 remain permanently quarantined.
- **Resolution Status:** **`RESOLVED`** — Enforced 3 separate lifecycle gates across `P5`–`P7`: **Selection (`TRACK_B_DEV_V1` fresh dev in `P6`)** -> **Candidate Freeze** -> **Independent Blind Confirmation (`P7`, `AUTH-07+`/`Suite v5`)**. Restored strict `CapGap == 0.0%`.

---

### `P0-F05` — Runtime Architecture Non-Prescription & Stdlib Constraint (`VERIFIED`)
- **Audit Inconsistency Found:** `ANTIGRAVITY_INTEGRATION_AUDIT.md#L29` and `CONSOLIDATED_PROJECT_ROADMAP.md#L24-25` prescribed persistent local daemon/IPC or compiled binary hooks ahead of platform invocation contract verification.
- **Canonical Authority Verified:** `phase0_spike/benchmark_results.json` establishes `python.exe` per-turn CLI spawn (`p95 = 406.793 ms`) cannot satisfy `< 50 ms`, while `ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L19` preserves stdlib-only Python runtime. No Antigravity production daemon contract has been tested or verified (`UNVERIFIED`).
- **Resolution Status:** **`RESOLVED`** — Reclassified daemon/IPC/compiled wrapper strictly as **unverified candidate options** to evaluate in `P4` only *after* `P2` establishes Antigravity's supported invocation surface (`MASTER_ARCHITECTURE.md`, `MASTER_ENGINEERING_ROADMAP.md`).

---

### `P0-F06` — Evaluation Readiness & Preflight End-to-End Limitations (`VERIFIED`)
- **Audit Gap Documented:** `trusted_eval_preflight.py` resolves `CLOSURE-A01..A04` on single-module unit tests, **but remains incomplete as an end-to-end enforcement mechanism** (`UNRESOLVED_ISSUES_REGISTER.md#L22-24`, `FDEV_REV2_CLOSURE_REPORT.md#L26`):
  1. *Governance trust-root authentication:* `expected_sha256`, `governance_config_path`, and `hmac_key` rely on out-of-band external filesystem/key custody (`#L361-376`), without built-in hardware/multi-party root verification inside Python.
  2. *Complete canonical structural validation:* `_load_and_validate_snapshot_from_bytes` (`#L223-301`) checks bijection, uniqueness, roles, canonical `required_skill_ids`, total count `400`, exact dupes, and intra-dataset trigram dispositions, but omits full per-stratum quota checks (`60/60/100/100 (>=40 3+ tasks)/50/30`), full label fields (`acceptable_alternatives`, `task_count`, `adjudication_rationale`, `ambiguity_flag`), and seal `status == SEALED_FOR_AUTHORIZED_EVALUATION` checks enforced by `validate_track_b_dev_v1.py`.
  3. *Immutable executable dataset snapshot:* `ImmutableDatasetSnapshot` (`#L124-138`) returns hashes/counts rather than parsed records passed directly to an integrated runner, leaving a TOCTOU gap if downstream evaluation re-reads disk paths.
  4. *Concurrent-safe execution permission consumption:* Read-check-consume (`#L555-582`) uses non-locked read + `_atomic_write_json` without an OS file lock (`msvcrt.locking`/`fcntl.flock`) or CAS transaction, leaving concurrent-race exposure.
  5. *Trusted screening evidence:* `screened_historical_hashes` (`#L496-504`) binds declared hashes without cryptographic proof binding an executed overlap-scan transcript across the 4 historical files, and `FDEV-R2-02` remains explicitly unapproved (`#L603`: `"PROPOSED_COMPLETE_SCREENING_OR_WAIVER_UNAPPROVED"`).
- **Resolution Status:** **`RESOLVED` (Documented Open)** in `MASTER_COMPONENT_REGISTER.json`, `MASTER_BLOCKER_REGISTER.md`, and `MASTER_ENGINEERING_ROADMAP.md` (`P5`).

---

### `P0-F07` — Integration Evidence vs. Platform Impossibility Claims (`VERIFIED` Hook / `UNVERIFIED` Platform)
- **Audit Overreach Found:** `ANTIGRAVITY_INTEGRATION_AUDIT.md#L12, L33` asserted `"no mechanism prunes or masks non-selected skills"` and `"Antigravity IDE desktop does not expose a documented open API to dynamically remove unselected <skills>"`, exceeding direct observation.
- **Reconciled Status:**
  - `VERIFIED`: `.agents/hooks.json` (`14928F5D...`) sets `"enabled": false`, targets only `phase0_spike/spike_hook.py`, `PreToolUse` returns unconditional `{"decision": "allow"}`, `PreInvocation` test probes use advisory `ephemeralMessage`/`systemMessage`, and `PreToolUse` unmarshal failures fail closed.
  - **`UNVERIFIED`**: Whether Antigravity IDE (`hub-2.26.0` or newer hooks, plugins, MCP, or agent configuration APIs) can enforce dynamic skill exposure filtering or deterministic instruction scoping. Absence of verified filtering in Phase 0 does **not** prove impossibility.
- **Resolution Status:** **`RESOLVED`** — Platform exposure control marked strictly **`UNVERIFIED`** (`P2` investigation objective) in `MASTER_PROJECT_CONTEXT.md` & `MASTER_BLOCKER_REGISTER.md`.

---

### `P0-F08` — Research Nomenclature Preservation (`VERIFIED`)
- **Verification:** Confirmed exact preservation across `ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL_REV2.md#L22-32`, `R1_R2_MATHEMATICAL_AND_CONTROL_SPECIFICATION.md#L47-55`, `ROUTE_6_MATHEMATICAL_DECISIONS.md#L1-8`:
  - `R1`: canonical retrieval corpus (`N=95` deduplicated IDs)
  - `R2`: `BM25F` (`R2-Control` global-IDF post-sat vs `R2-Treatment` pre-sat BM25F)
  - `R3`: structured capability representation
  - `R4`: localized evidence retrieval (`LER`)
  - `R5`: coverage-aware selection (`xQuAD`)
  - `R6`: activation research
  - `R7`: eligible component composition
  - `ERTR-07`: downstream agent effectiveness (4-arm matched execution trial)
  - `Route 6.1`: separate historical mathematical architecture (`route6_math_engine/`, Milestone 1 only)
  - Separate from `Track A` (`E-0..E-7`) and `DRR Track B` (`B0..B2-B`). Zero merging or renumbering performed.
- **Resolution Status:** **`RESOLVED`** across all master documents.

---

## 2. Remaining Source Contradictions & Unresolved Limitations (`[VERIFIED]` / `[UNVERIFIED]`)

1. **`THE_COMMANDMENT_PROJECT_CONTEXT.md` Narrative Drift (`VERIFIED`):** Still labels `Phase 1.6A` active (`L5`) and BM25 + RRF sole architecture; superseded operationally by `CHANGELOG.md` (`2026-12-10`), `Track A` closure, and `DRR Track B`, while `PROJECT_DECISIONS_AND_GUARDRAILS.md` core KPI bounds remain authoritative.
2. **`Decision Log v57` Misnumbering Preserved Offline (`VERIFIED`):** Retained as unapproved historical draft (`decision_log_v59.md#L3105`); canonical `AUTH-01..11` progression runs through `v56 -> v58 -> v59`.
3. **`.gitignore` Template Inconsistency (`VERIFIED`):** `.gitignore#L29-30` whitelists `fresh_dev_v1` empty `.template.jsonl` files, omitting `fresh_dev_v1_rev2/templates/*.template.jsonl` (narrow fix proposed in `REPO_CHECKPOINT_PROPOSAL.md` without modifying `.gitignore` now).
4. **Live Remote GitHub Sync (`UNVERIFIED`):** `origin/main` local tracking ref matches `HEAD` (`f9f76e8e96d23d6962eaddcb0d8676a8e37dc2a1`), but live remote check (`git ls-remote`) was not run under offline read-only constraints.
5. **Cross-Provider `task_count` Semantics (`BLOCKED` / `D-DEV-CLARIFY-01`):** Pending non-blocking human clarification (`TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md#L14`).
6. **Deferred `ERTR` Research Limitations (`DEF-R-01..06`):** Preserved for future `R4`/`R6` stages without additional corrective cycles (`UNRESOLVED_ISSUES_REGISTER.md#L11-16`).
