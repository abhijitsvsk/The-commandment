# Governance and Authorization Reconciliation

**Audit Status:** Read-Only Analysis (`2026-12-12`)  
**Scope:** Reconciles all enacted, pending, superseded, contradictory, and quarantined governance records across Phase 1, Route 6.1, Router v5 Track A, DRR Track B, `TRACK_B_DEV_V1`, ERTR, and the Controlled Engineering Transition.  
**Boundary Note:** This document records and reconciles existing governance states only; no decision is approved, enacted, or amended here.

---

## 1. Enacted & Approved Decisions (`VERIFIED`)

| Decision / Authorization ID | Authority / Source | Exact Scope Authorized | Key Constraints / Outcomes | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Decisions 1.1 – 1.3** (`PROJECT_DECISIONS_AND_GUARDRAILS.md`) | Core project charter | BM25 + RRF (`k=60`) baseline; diagnose failures before dense/neural pivot; fail-open hook routing `<= 50 ms` | Prohibits blind neural pivot; mandates latency & safety bounds | `VERIFIED` / Baseline Enacted |
| **Constraints 2.1 – 2.3 & Rules 3–4** | `PROJECT_DECISIONS_AND_GUARDRAILS.md` | Mandatory targets (`Recall@8 >= 90%`, `FPR <= 10%`); zero post-hoc threshold relaxation; phase isolation; 10-prompt batching; conceptual vs implementation Option B; confidence vs distractor separation | Permanent guardrails across all phases | `VERIFIED` / Enacted |
| **Phase 1.5 Decisions A/B & Batches 1–6 (`CONF-01..60`)** | `commandment_phase1/human_approval_log.md` | Approved calibration prompt batches 1–6 and rubric refinements | Batch 7+ remained pending prior to Phase 1.6B/Track A pivot | `VERIFIED` / Enacted |
| **`AUTH-01`** (`2026-10-30`) | `phase1_6_calibration_decision_log_v59.md` §93 | Approved Phase 1.6 gate calibration protocol (`v59` / `v61`) | Maintained quarantine of confirmation suites | `VERIFIED` / Enacted |
| **`AUTH-02`** | `phase1_6_calibration_decision_log_v59.md` §94 | Incident containment after Step 268 Turn 4 `Suite v4` exposure | Placed `Suite v4` (`phase1_7_confirmation/`) under permanent quarantine; barred it from tuning decisions | `VERIFIED` / Enacted |
| **Dev-Ext v1 Specification** | `phase1_6_calibration_decision_log_v59.md` §95 | Approved `65/35/25/15/10` (`N=150`) distribution over rejected `60/40/20/20/10` | Commissioning via `AUTH-03` Option A external preparation | `VERIFIED` / Spec Enacted (`AUTH-07` eval `BLOCKED`) |
| **`AUTH-03`** (Option A) | `phase1_6_calibration_decision_log_v59.md` §96 | External commissioning boundary for Dev-Extension v1 | Preserved blind dataset separation | `VERIFIED` / Enacted |
| **`AUTH-04`** (`2026-12-09`) | `phase1_6_calibration_decision_log_v59.md` §97 | Enacted 13 Rev2 amendments (`AMD-D1-A`..`AMD-D9-A` & protocol updates) and branched from `v56` | Explicitly preserved `v56` against misnumbered draft `v57` | `VERIFIED` / Enacted |
| **`AUTH-05`** | `phase1_6_calibration_decision_log_v59.md` §98 | Isolated Router v5 (`the_commandment_router_v5.py`) implementation & unit tests | Zero modifications to Router v4 (`71503b3e...`) or production hooks | `VERIFIED` / Enacted |
| **`AUTH-06`** | `phase1_6_calibration_decision_log_v59.md` §99 | Dev Pool `E-0`–`E-6` evaluation on `N=370` historical dev prompts; froze `E6_tau_9_0_full_12_0` (`4ed04983...`) | Track A closed without qualification (`NegFPR 9.87%` but `PH2-075` CapGap violation under relaxed `E-6`) | `VERIFIED` / Executed & Closed |
| **Route 6.1 Milestone 1 (`DEC-R6-01..11`)** | `route6_math_engine/ROUTE_6_MATHEMATICAL_DECISIONS.md` | Pure stdlib Bernoulli LLR + Coordinate Descent + PDN math engine Milestone 1 (`53/53` tests) | Milestone 2 (NL aspect extractor) never started; unintegrated | `VERIFIED` / Milestone 1 Only |
| **`TRACK-B-AUTH-B0-B2-2026-12-09`** (`D-B1`, `D-B2`) | `commandment_phase2/track_b_drr/track_b_authorization_receipt.json` | Isolated DRR implementation (`drr_router.py`, `drr_gate.py`, `drr_fusion.py`, `drr_config.json`) for `B0`–`B2-B` | Enacted `D-B1` (independent DRR gate) and `D-B2` (`B2-A` score-aware fusion architecture) | `VERIFIED` / Enacted |
| **`TRACK-B-AUTH-HIST-REG-2026-12-09`** | `commandment_phase2/track_b_drr/track_b_historical_regression_auth_receipt.json` | Read-only historical regression check of DRR `B0`–`B2-B` on `N=370` dev prompts | Observed `B2-A`: `96.6450%` Macro, `0.6579%` FPR, `0%` CapGap, `3.1305 ms` P95 (not independent confirmation) | `VERIFIED` / Executed |
| **`D-DEV-PREP-01` & `D-DEV-PREP-02`** | `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md` | Readiness infrastructure, structural/integrity validators (`validate_track_b_dev_v1.py`), empty template schema (`60/60/100/100/50/30`, `N=400`), Rev1/Rev2 closure hardening (`FDEV-01`–`FDEV-06`) | Explicitly excludes prompt authoring, dataset population, or benchmark execution | `VERIFIED` / Infrastructure Enacted |

---

## 2. Pending / Unapproved Decisions & Proposals (`BLOCKED` pending human review)

| Item / Decision ID | Source Artifact | Proposed Action / Meaning | Current Governance Blocker |
| :--- | :--- | :--- | :--- |
| **`AUTH-07`** | `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md` | Evaluate frozen candidate on `Dev-Extension v1` (`N=150`) | `BLOCKED`: Track A closed with CapGap failure on relaxed `E-6`; `AUTH-07` remains unapproved |
| **`AUTH-08` – `AUTH-10`** | Phase 1.6 governance sequence | Evaluate on Confirmation `Suite v5` / blind confirmation | `BLOCKED`: Upstream dev qualification incomplete; confirmation suites quarantined |
| **`AUTH-11`** | Governance charter / Hook policy | Enable `.agents/hooks.json` in Antigravity production runtime | `BLOCKED`: Requires qualified router, solved subprocess latency (`406.79 ms`), and explicit sign-off |
| **`D-B3` – `D-B7`** | Track B DRR governance register | Candidate operational activation, fresh dev qualification, production hook promotion | `BLOCKED`: Pending independent fresh dataset readiness & evaluation |
| **`D-DEV-AUTH-01`, `D-DEV-OVL-01`, `D-DEV-ANNOT-01`, `D-DEV-EVAL-01`, `D-DEV-CLARIFY-01`** | `fresh_dev_v1_rev2` Decision Register & Clarification Register | Authorizing real `TRACK_B_DEV_V1` prompts, historical overlap screening execution, independent dual annotation, running `B2-A` on fresh `N=400`, protocol clarifications | `BLOCKED`: Pending human approval; zero prompts authored |
| **`FDEV-R2-01` – `FDEV-R2-03` & `D-DEV-PREFLIGHT-01`** | `fresh_dev_v1_rev2_closure` & `controlled_engineering_transition` | Binding external human trust anchor, requiring complete historical screening or signed human waiver (`FDEV-R2-02`), single-use atomic execution nonces (`trusted_eval_preflight.py`) | `BLOCKED` / Pending Approval: Implemented only as isolated preflight reference; complete-screening-or-waiver explicitly NOT silently enacted |
| **`ERTR Rev2-A1` – `Rev2-A5`** | `ERTR_DECISION_REGISTER_REV2.md` | Research protocol/dataset refinements (candidate coherence, statistical estimators, matched controls) | `BLOCKED`: Proposed research decisions awaiting human approval |
| **`R1` – `R7` Experimental Ladder** | Controlled Engineering Transition (`r1_r2_isolated_research.py` + `ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL_REV2.md`) | `R1` canonical deduplication, `R2` BM25F (`Control` vs `Treatment`), `R3` structured capability, `R4` localized evidence, `R5` xQuAD/coverage selection, `R6` candidate-conditioned activation, `R7` composition | `BLOCKED`: Provisional research identifiers only (`R1/R2` synthetic ref built; `R3–R7` unbuilt and unapproved for corpus execution) |

---

## 3. Superseded Decisions & Preserved Conflicts / Contradictions (`VERIFIED`)

1. **Draft `v57` Misnumbering (`VERIFIED`):**
   - *Conflict:* Early draft `v57` misnumbered `AUTH-04`/`AUTH-05`–`07`.
   - *Resolution:* `AUTH-04` (`2026-12-09`) explicitly preserved `v56` and branched clean canonical logs into `v58`/`v59` (`b24a55c9...`).
2. **Track A Proposal v2 Internal Conflict (`Approach A` vs `Approach C`) (`VERIFIED`):**
   - *Conflict:* Track A proposal contained incompatible fusion/decomposition options (`Approach A` vs `Approach C`).
   - *Resolution:* Resolved via `AMD-D2-A` in the `AMD-D1-A`–`AMD-D9-A` ballot (`ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md`).
3. **Track A Frozen Gate vs Feasibility Recall Ceiling (`VERIFIED`):**
   - *Conflict:* Track A assumed freezing the v4 activation gate (`E-0`) could reach `>= 90%` recall while feasibility analysis had already projected an `87.50%` recall ceiling under frozen gate semantics.
   - *Empirical Outcome:* `AUTH-06` confirmed the Track A frozen gate could not achieve both `>= 90%` recall and zero CapGap / `<= 10%` FPR (`E-6` relaxed threshold leaked `PH2-075`), motivating Track B's independent DRR gate (`D-B1`).
4. **Dev Pool Population Evolution (`Dev-Ext v1` vs `TRACK_B_DEV_V1`) (`VERIFIED`):**
   - `Dev-Extension v1` (`§95`) specifies `65/35/25/15/10` (`N=150`) to extend Phase 1.6.
   - `TRACK_B_DEV_V1` (`TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md`) specifies `60/60/100/100/50/30` (`N=400`, including 60 multi-intent prompts) for independent Track B fresh evaluation. Both coexist for distinct governance tracks without merging.
5. **Root Context Charter vs Current State Drift (`VERIFIED`):**
   - `THE_COMMANDMENT_PROJECT_CONTEXT.md` still states Phase 1.6A is the active stage and describes the architecture as pure BM25 + RRF without DRR, Route 6, or ERTR. `CHANGELOG.md` (`2026-12-10`) supersedes that operational narrative, while `PROJECT_DECISIONS_AND_GUARDRAILS.md` core KPI bounds remain intact.

---

## 4. Quarantine, Execution & Production Integration Boundaries (`VERIFIED`)

| Boundary | Controlled Assets / Surfaces | Mandatory Restriction | Verification Status |
| :--- | :--- | :--- | :--- |
| **Confirmation Quarantine (`AUTH-02`)** | `phase1_7_confirmation/*` (`40` ignored files), `blind_confirmation_*`, `benchmark_v1_5_confirmation_*`, `dev_extension_*`, `annotation_batches/*` | Zero inspection, hashing, reading, training, threshold fitting, or unapproved execution. | `VERIFIED` (Excluded from audit reads; `.gitignore` rules verified) |
| **Frozen Historical Baselines** | `the_commandment_router_v4.py` (`71503b3e...`), `the_commandment_router_v5.py` (`979a8fb7...`), `candidate_freeze_manifest_v5.json` (`4ed04983...`), `score_router_v5.py` (`778ba57c...`), DRR `B0–B2-B` (`drr_*.py`, `drr_config.json`) | Strictly immutable without explicit successor authorization. | `VERIFIED` (Hashes intact) |
| **Production Integration Lock** | `.agents/hooks.json` (`14928f5d...`, `"enabled": false`) | Production hooks must remain disabled until qualification (`AUTH-11` / `D-B7`) and runtime latency remediation (`406.793 ms` subprocess bottleneck). | `VERIFIED` (Disabled on disk) |
| **Research-to-Corpus Boundary** | `external_research_ertr*`, `controlled_engineering_transition/*`, `fresh_dev_v1_rev2*` | Authorized strictly for synthetic fixtures/unit tests; historical or fresh corpus execution is unauthorized until explicit sign-off (`D-DEV-EVAL-01`, etc.). | `VERIFIED` |
