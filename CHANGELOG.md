# CHANGELOG — The Commandment Skill Router

All notable architectural specifications, mathematical engines, sealed implementations, controlled experiments, failed interventions, dataset infrastructure, and governance milestones are recorded in this repository checkpoint (`2026-12-12`).

> **Data-Governance & Quarantine Notice:** This public GitHub checkpoint preserves approved specifications, stdlib Python 3.14.2 router/validator implementations, authored skill metadata/synonyms, isolated research/preflight references, synthetic test suites, aggregate metrics, manifests, audit records, and canonical master documentation. All raw historical prompt/label JSONL files, local prompt telemetry (`telemetry_*.jsonl`, `telemetry_drr_*.jsonl`), `Dev-Extension v1`, `WRITEX` batches, quarantined Confirmation Suites (`v1`–`v4`), third-party external repositories, local hook/session files (`.agents/`, `.agent-context/`), binary `.zip` archives, bytecode/caches (`__pycache__/`, `*.pyc`), and credentials/secrets are strictly excluded via `.gitignore`.

---

## [`Sprint 03` — Five-Layer Vertical Prototype, Host Isolation Study & Launcher v2 Hardening] — 2026-12-12

### Added (`commandment_master/sprint_03/`)
- **Executable Five-Layer Vertical Slice (`commandment_master/sprint_03/prototype/`):** Implemented pure Python stdlib L1–L5 prototype (`l1_infrastructure.py`, `l2_knowledge.py`, `l3_intelligence.py`, `l4_orchestration.py`, `l5_platform.py`, `cli_demo.py`) reusing untouched `drr_gate.tokenize`, `ImmutableBM25Engine`, and `drr_fusion.score_aware_fusion` via explicitly labeled `SyntheticDRRB2AAdapter` alongside read-only `CanonicalDRRB2APassThrough` and `MockAntigravityHost`. Integration suite `test_prototype_vertical.py` passed (`7/7 OK`).
- **Actual Antigravity Host Feasibility & Latency Evidence (`HOST_FEASIBILITY_AND_LATENCY_REPORT.md`, `sprint_03_latency_observations.json`):** Inspected installed Antigravity `44.9.1` (`resources/app.asar` `dist/paths.js`, `dist/main.js`) verifying `os.homedir()/.gemini` resolution without desktop CLI isolation flags and absence of `agy` CLI / `google-antigravity` SDK; stopped live desktop experiments and documented human isolation setups. Captured full individual latency observations (`0` failed exits): in-process L1–L5 `P95 = 3.4972 ms`, persistent TCP daemon `P95 = 25.4908 ms`, per-turn `cmd /c python -B -S` `P95 = 235.5160 ms`.
- **Hardened Evaluation Launcher v2 (`governed_eval_launcher_v2.py`):** Closed `S02-A01`–`S02-A06` via process-bound `OperatorTrustRoot`, HMAC-anchored SQLite `TrustedSQLitePermissionLedger`, pre-dispatch authorization separation, `REGISTERED_EVALUATORS` callable SHA-256 verification, hard-pinned 4-file canonical historical screening (`ALLOW_SCREENING_WAIVER = False`), and complete Rev2 disposition validation. Adversarial suite `test_governed_eval_launcher_v2.py` passed (`6/6 OK`, including 4-process `subprocess.Popen` SQLite concurrency race).
- **Human Readiness Decision Sheet (`TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md`):** Consolidated sequential operator sign-offs required before `TRACK_B_DEV_V1` authoring, annotation, screening, sealing, and `P6` evaluation.

---

## [`Sprint 01` & `Sprint 02` — `P0` Closure, `P1` Contracts, Isolated `P2` Sandbox & Launcher v1] — 2026-12-12

### Added (`commandment_master/sprint_01/`, `commandment_master/sprint_02/`)
- **`P0` Formal Closure & `P1` Product Contract (`sprint_01/`):** Recorded formal human `P0` closure (carrying exceptions `P0-C01`–`P0-C03`) and consolidated the `P1` lexical firewall contract (`PRODUCT_AND_ARCHITECTURE_CONTRACT.md`) alongside synthetic `P2` harness checks (`test_harness_p2_integration.py`: `7/7 OK`) and `EVALUATION_READINESS_ACTION_PLAN.md` (`PREF-01`–`05`).
- **`P2-LIVE-01` Isolation & Architecture Comparison (`sprint_02/`):** Verified Architecture C external `.commandment/managed_skills/` discovery separation and real `cmd /c python` subprocess fail-open contracts inside ephemeral temp sandboxes (`test_p2_live_isolation.py`: `2/2 OK`), identifying per-invocation script startup (`151.36–195.11 ms` P95) vs. warm persistent loopback TCP (`16.65 ms` P95). Marked `P2-LIVE-01` partial pending live host isolation.
- **Hardened Evaluation Launcher v1 (`sprint_02/governed_eval_launcher.py`):** Implemented pure stdlib single-read `ExecutableDatasetSnapshot`, `strict_json_loads`, `PRODUCTION_QUOTAS`, external HMAC verification, and transactional `SQLitePermissionLedger` (`test_governed_eval_launcher.py`: `11/11 OK`).

---

## [`MP-P0-01` / `MP-P0-02` — Master Project Reconciliation & Preserved Research] — 2026-12-12

### Added & Reconciled (`commandment_master/`, `commandment_project_state_audit/`, & Pre-P1 Artifacts)
- **Canonical Master Documentation System (`commandment_master/`):** Reconciled original Antigravity lexical firewall vision (`MASTER_PROJECT_CONTEXT.md`), separated Original vs. Current vs. 5-Layer Proposed Target architecture (`MASTER_ARCHITECTURE.md`), established proposed `P0`–`P9` master engineering roadmap (`MASTER_ENGINEERING_ROADMAP.md`, with `P2` and `P5` independently schedulable after `P1`), and compiled component/evidence/decision/blocker registers (`MASTER_COMPONENT_REGISTER.json`, `MASTER_EVIDENCE_INDEX.json`, `MASTER_DECISION_INDEX.md`, `MASTER_BLOCKER_REGISTER.md`).
- **Independent Audit & Final Reconciliation (`P0_RECONCILIATION_REPORT.md`, `P0_FINAL_CORRECTIONS_REPORT.md`):**
  - Preserved strict `P95 < 50.0 ms` (`AMD-D8-C` / `TRACK_B_DEV_V1`) while separating internal `route()` latency, process startup latency, e2e integration latency, and population-specific benchmark schedules (`8,000` vs `8,100` calls).
  - Reconciled Frozen Router v5 (`E6_tau_9_0_full_12_0`) verified historical `0/42` CapGap (`AUTH-06`) vs. 5 rejected relaxed `E-6` configurations, retained `E1` historical eligibility and `B1`/`B2-B` as active fresh-dev comparators, and preserved `R1`–`R7` / `ERTR-07` / `Route 6.1` nomenclature.
- **Preserved Research & Infrastructure Packages:**
  - `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/` & `fresh_dev_v1_rev2_closure/`: `TRACK_B_DEV_V1` Rev2 readiness protocol (`N=400`, zero authored prompts), empty `0 B` JSONL schema templates (narrow `.gitignore` exceptions applied), and `trust_boundary_closure.py`.
  - `commandment_phase2/external_research_ertr/`, `external_research_ertr_rev2/`, & `external_research_ertr_rev2_closure/`: Closed external literature/repository research syntheses and isolated synthetic references (`BM25F`, fusion, budget/rule-locked `xQuAD`, LER aspect extraction, selective/candidate gates).
  - `commandment_phase2/controlled_engineering_transition/`: Isolated Workstream A `trusted_eval_preflight.py` (`CLOSURE-A01..A04` synthetic checks, recording 5 open end-to-end enforcement limitations) and Workstream B `r1_r2_isolated_research.py` (`R1`/`R2` synthetic controls; empirical retrieval deltas untested).
  - `commandment_project_state_audit/`: Preserved read-only state audit baseline.

### Unresolved Blockers & Non-Claims Notice
- **No Production Integration or Independent Qualification Claimed:** `.agents/hooks.json` remains strictly disabled (`"enabled": false`, targeting disposable `phase0_spike/spike_hook.py` only); Antigravity skill-filtering capabilities (`P2`) and non-CLI low-latency integration (`P4`) remain `UNVERIFIED`; `TRACK_B_DEV_V1` remains empty (`0` prompts) pending `D-DEV-AUTH-01`–`D-DEV-EVAL-01` & preflight hardening (`P5`); and zero candidate (`Router v4`, `Frozen Router v5`, or `DRR B2-A`) has passed fresh independent blind confirmation (`P7`).
- **Pending Human Closures & Next Phase:** `P0_CLOSURE_PROPOSAL.md` and `P1_TASK_PROPOSAL.md` await formal human review prior to starting Phase `P1`.

---

## [Track B — `TRACK_B_DEV_V1` Dataset Readiness] — 2026-12-09

### Added
- **Isolated Fresh Development Protocol & Guides (`commandment_phase2/track_b_drr/fresh_dev_v1/`):**
  - `TRACK_B_DEV_V1_PROPOSED_PROTOCOL.md`: Defines $N = 400$ stratified fresh development population (`60` ordinary negative controls, `60` hard technical negative controls, `100` single-skill, `100` multi-skill with $\ge 40$ expressing $3+$ distinct tasks, `50` capability gaps, `30` cross-provider), scenario-group clustering (`seed=20261209`, 10,000 paired scenario-group bootstrap draws), quarantine rules, and selection criteria.
  - `TRACK_B_DEV_V1_AUTHORING_GUIDE.md`, `TRACK_B_DEV_V1_ANNOTATION_GUIDE.md`, `TRACK_B_DEV_V1_ADJUDICATION_GUIDE.md`: Separate blinded authoring, dual independent annotators over the frozen `95` canonical skills (`6204ea03...`), diagnostic-only `acceptable_alternatives`, and adjudicator rejection/sealing rules.
  - `TRACK_B_DEV_V1_EVALUATION_MATRIX.json`: Pre-frozen 5-cell comparison matrix (`B0` / Router v4, `B1`, `B2-A`, `B2-B`, `Frozen Router v5` `E6_tau_9_0_full_12_0`) with pinned SHA-256 hashes and $400 \times 20 = 8,000$ nearest-rank latency protocol (`idx 7599`).
  - `TRACK_B_DEV_V1_DECISION_REGISTER.md` & `track_b_dev_v1_artifact_manifest.json` (`15/15` verified entries).
- **JSON Schemas, Empty Templates, Validator & Synthetic Tests:**
  - Strict schemas (`schemas/*.schema.json`) and zero-record templates (`templates/track_b_dev_v1_prompts.template.jsonl` `0 B`, `templates/track_b_dev_v1_labels.template.jsonl` `0 B`, `templates/track_b_dev_v1_dataset_manifest.template.json`).
  - Standard-library validator `validate_track_b_dev_v1.py` enforcing canonical 95 skill IDs, 1:1 prompt–label bijection, exact normalized duplicate rejection, character 3-gram Jaccard $\ge 0.80$ near-duplicate flagging, strict $N=400$ quotas (including $\ge 40$ $3+$-task multi-skill), and strict allowlist enforcement on optional historical dev overlap checks (`PermissionError` on any restricted/confirmation/`Dev-Extension v1` path).
  - Synthetic validator test suite `test_validate_track_b_dev_v1.py` (`6/6` passing, exit `0`, zero warnings).

---

## [Track B — DRR `B0`–`B2-B` Implementation & Historical Regression] — 2026-12-09

### Architecture & Mathematics (`commandment_phase2/track_b_drr/`)
- **Frozen Gate–Retrieval Separation (`drr_gate.py`, `drr_config.json`):** `ImmutableGateEngine` evaluates Router v4's frozen raw-$Q_0$ gate **once** (`GateSnapshot`), preserving exact ordered `97` full/name (`fd1001c1...`) and `95` metadata (`6204ea03...`) indexes, duplicate-rank retention, early external-provider suppression, `GSD_SKILLS` / embedded non-JS guardrails, and output branches (`EXTERNAL_PROVIDER_UNSUPPORTED`, `GATE_CLOSED`, `ALL_CANDIDATES_SUPPRESSED`, `ROUTE`).
- **Exact Rational / Order-Isomorphic Integer Score-Aware Fusion (`drr_fusion.py`, `drr_router.py`):**
  - Retains **last positive occurrence** per canonical skill ID across ordered `(meta, full, name)` channels; converts 4-decimal scores via `Decimal(str(x)) * 10000` rejecting negative, NaN, Inf, boolean, and sub-$10^{-4}$ inputs; computes pre-suppression channel maxima $m_0, m_1, m_2$.
  - Ranks candidates using exact arbitrary-precision common-denominator integer scaling:
    $$N_{\mathrm{int}}(s) = \mathbb{1}_{m_0>0}\cdot 5 m_1' m_2' u_0(s) + \mathbb{1}_{m_1>0}\cdot 4 m_0' m_2' u_1(s) + \mathbb{1}_{m_2>0}\cdot 6 m_0' m_1' u_2(s), \qquad D = 15 m_0' m_1' m_2' > 0,$$
    which is strictly order-isomorphic to $S(s) = \frac{1}{3} \sum w_c \frac{u_c(s)}{m_c}$ with weights $(1, 4/5, 6/5)$, sorting by `(s not in rules_set, -N_int(s), meta_rank or 999999, s)` before post-normalization suppression and unique Top-8 truncation.
  - Formally proved and verified (`DRR_EXACT_INTEGER_EQUIVALENCE_AUDIT.md`: `8/8` edge-case families + `500/500` randomized differential trials against oracle `reference.py`; initial `B2-B` per-candidate `Fraction` smoke failure `P95 = 119.6422 ms` resolved to `7.4600 ms`, preserving outlier telemetry without unsupported OS/GC causation claims).

### Authorized Historical Regression (`N = 370`, `TRACK-B-AUTH-HIST-REG-2026-12-09`)
Reconciled partition counts (`Frozen_Phase2 = 80`, `Diagnostic_v1 = 30`, `Diagnostic_v2 = 160`, `Validation_v1 = 100`; $N_{\text{req}} = 154$: `101` single, `53` multi, `152` negative, `42` cap-gap, `22` cross-provider) under frozen Protocol Rev2 (`aa0f0c28...`):

| Config | Gate & Meta & Fusion | Macro Recall@8 | Multi Recall | CMSR@8 | GSD Recall | Neg FPR (`152`) | CapGap (`42`) | P95 (`idx 7732`, ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`B0`** | Orig gate, Orig meta, RRF | `0.961039` (`74/77`) | `0.943396` (`50/53`) | `0.905660` (`48/53`) | `0.814815` (`22/27`) | **`0.6579%` (`1`)** | **`0.0000%` (`0`)** | 7.7268 |
| **`B1`** | Orig gate, Enriched meta, RRF | `0.963203` (`445/462`) | `0.949686` | `0.924528` (`49/53`) | `0.814815` | **`0.6579%` (`1`)** | **`0.0000%` (`0`)** | 6.2882 |
| **`B2-A`** | **Orig gate, Orig meta, Score-aware** | **`0.966450` (`893/924`)** | **`0.959119`** | **`0.943396` (`50/53`)** | **`0.870370` (`47/54`)** | **`0.6579%` (`1`)** | **`0.0000%` (`0`)** | **3.1305** |
| **`B2-B`** | Orig gate, Enriched meta, Score-aware | `0.963203` (`445/462`) | `0.949686` | `0.924528` (`49/53`) | `0.814815` | **`0.6579%` (`1`)** | **`0.0000%` (`0`)** | 9.6791 |

- **Key Regression Findings (`DRR_HISTORICAL_REGRESSION_REPORT.md`, `DRR_FACTORIAL_ANALYSIS_REPORT.md`, `DRR_FAILURE_ATTRIBUTION_REPORT.md`, `DRR_LATENCY_REPORT.md`):**
  - `B0` matched live Router v4 (`71503b3e...`) and `AUTH-06` `E0_baseline` identically (`370/370`); all 4 cells held identical gate states/reasons (`370/370`), eliminating **14/14** `AUTH-06 E-1` metadata false positives (`0.6579%` vs `9.8684%`).
  - `B2-A` recovered both `DEV2-125` (`+gsd-execute-phase`) and `VAL1-080` (`+generative_ui`) with **zero regressions** and strictly dominated `B1` / `B2-B`. Adding enriched metadata (`B1`, `B2-B`) regressed `DEV-DIAG-022` (`-gsd-plan-phase`, `-0.50`), yielding a sub-additive interaction **`(B2-B − B1) − (B2-A − B0) = -5/924 (-0.5411 pp)`** macro recall (`-2/53 = -3.7736 pp` CMSR).
  - Non-gate misses `DEV2-127` and `DEV2-132` and the 5 gate-closed misses remained unresolved without capability/coverage stages. `B2-A` designated preferred historical research configuration (not a freeze or qualification claim).

---

## [Track A — Router v5 (`AUTH-04`–`AUTH-06`) & Closure] — 2026-12-09

### Specification & Implementation (`commandment_phase2/router_v5/`)
- Enacted `AUTH-04` (`Decision Log v59`, `Manifest v61`, preserving `v56`/`v58`) and `AUTH-05` isolated Python 3.14.2 stdlib implementation covering all `13` Revision 2 amendments (`AMD-D1-A`–`AMD-D9-A`): Okapi BM25, `50–80` token `SKILL.md`-grounded metadata (`skill_metadata_router_v5.json`), conservative decomposition (`v5_decomposition.py`), non-recursive domain-scoped synonyms (`v5_synonyms.py`, `v5_synonyms.json`), exact rational NMARRF ($k=60$, `1/6` rule bonus, deterministic `R0` tie-break), equal-weight `68/27` GSD partitioning, and canonical scorer/benchmark (`score_router_v5.py`, `benchmark_latency_v5.py`). Synthetic verification: `test_router_v5_synthetic.py` `10/10` passing.

### `AUTH-06` Development Experiments (`E-0`–`E-6`, $N = 370$) & Failed Approaches (`ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md`)
- **`E-0` Baseline Parity:** `370/370` exact parity with Router v4 (`96.1039%` Macro Recall@8, `1/152 = 0.6579%` Neg FPR, `0/42` CapGap, `0.9086 ms` P95).
- **Failed / Rejected Track A Interventions:**
  - **`E-2` Synonyms (`0.0000` delta, REJECTED):** Fired on `33` prompts (`31/31` required already in `E-0` Top-8), shifting distractors only.
  - **`E-3` Decomposition + NMARRF (`0.0000` delta across $w \in \{0.5, 0.8, 1.0\}$, REJECTED):** Closed 32-verb allowlist rejected `159/333` prompts (`INVALID_CLAUSE`, including all 4 non-gate multi-skill misses `DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`); only `7/333` (`2.10%`) split ($M=2$).
  - **`E-4` Equal-Weight `68/27` Hierarchy (`-11.1111 pp` GSD drop, REJECTED):** General skills surged from `5/72` to `34/72` Top-8 slots, displacing `gsd-plan-phase` (`DEV-DIAG-022`) and `gsd-execute-phase` (`VAL1-083`).
  - **`E-1` Metadata + `E-6` Gate Calibration:** `E-1` raised Macro Recall to `96.9697%` (`+0.8658 pp`) at the cost of **`+14` Negative FPs (`15/152 = 9.8684%`)** via generic `SKILL.md` vocabulary (`12/14`) and global BM25 `avgdl` shift `17.8737 -> 50.8316` (`2/14`: `DEV2-017`, `PH2-003`). All `5` relaxed `E-6` gate thresholds failed BOTH safety gates (`18–27/152` FPR; `1/42 = 2.3810%` CapGap on `PH2-075`).
- **Frozen Candidate & Closure:** `E6_tau_9_0_full_12_0` (`candidate_freeze_manifest_v5.json`, `4ed04983...`) preserved unmodified; Track A closed with forensic taxonomy (`router_v5_auth06_failure_taxonomy.json`). `AUTH-07` (`Dev-Extension v1`) remains `BLOCKED`.

---

## [Earlier Milestones — Route 6.1 & Router v4 Baseline] — Prior Phases

- **Route 6.1 Math Engine (`route6_math_engine/`):** Milestone 1 Poisson/multinomial LLR mathematical engine, conditioning/rank checks, KKT checks, and `53/53` audit tests verified; Milestone 2 remains unstarted (`Route 5` closed).
- **Router v4 Baseline (`commandment_phase2/architecture_investigation/the_commandment_router_v4.py`, `71503b3e...`):** Cascaded hybrid BM25 + domain intent rules + dual-index consensus gate (`tau_meta=9.0`, `full_consensus_min=12.0`) + external provider suppression; `85.07%` Macro Recall@8 on closed Confirmation Suite v4 (`< 90%` mandatory target); closed and preserved immutable.

---

## Current Authorization Status & Outstanding Work

- **Enacted Approvals:** `AUTH-01`–`AUTH-06` (`Decision Log v59`, `Manifest v61`); Track B isolated `B0`–`B2` (`TRACK-B-AUTH-B0-B2-2026-12-09`) and historical regression (`TRACK-B-AUTH-HIST-REG-2026-12-09`); `TRACK_B_DEV_V1` readiness preparation (`D-DEV-PREP-01`).
- **Production Hooks:** Disabled (`phase0-spike-hook.enabled = false`).
- **Pending Human Decisions (`BLOCKED` Until Approved):**
  1. `D-DEV-AUTH-01`, `D-DEV-ANNOT-01`, `D-DEV-EVAL-01`: Authoring, blind dual annotation/adjudication, and 5-cell evaluation on fresh `TRACK_B_DEV_V1` ($N=400$).
  2. `D-B3` (BM25F), `D-B4` (`B3` offline human-reviewed capability extraction), `D-B5` (`B5` coverage selection).
  3. `AUTH-07`–`AUTH-11` (`Dev-Extension v1`, independent blind qualification design `D-B7`, confirmation, production hook enablement).
