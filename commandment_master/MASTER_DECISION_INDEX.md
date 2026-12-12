# The Commandment — Master Decision Index

**Document Identifier:** `commandment_master/MASTER_DECISION_INDEX.md`  
**Task Scope:** `MP-P0-02` (`2026-12-12`)  
**Authority Preservation Rule:** This index maps and cross-references canonical authorities (`PROJECT_DECISIONS_AND_GUARDRAILS.md`, `phase1_6_calibration_decision_log_v59.md`, Track B receipts, `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md`, Transition & ERTR registers). It **never replaces, mutates, or self-approves** any governance record.

---

## 1. Enacted & Binding Decisions (`VERIFIED`)

| Decision ID | Controlling Authority | Enacted Substance | Scope / Operational Boundary |
| :--- | :--- | :--- | :--- |
| **`Decision 1.1 – 1.3`** | `PROJECT_DECISIONS_AND_GUARDRAILS.md#L12-27` | Local BM25 + RRF baseline (`k=60`); diagnose before neural pivot; strict fail-open router semantics (`> 50 ms`). | Core charter guardrails (supplemented later by `Track B` `B2-A` & `AMD-D8-C` `< 50 ms` benchmark rule). |
| **`Constraint 2.1 – 2.3`** | `PROJECT_DECISIONS_AND_GUARDRAILS.md#L35-46` | Mandatory `Recall@8 >= 90.0%`, `FPR <= 10.0%`, zero post-hoc target relaxation (`FEASIBILITY_FAILURE` export). | Immutable across all phases. |
| **`Protocol v5 Amendment 1`** | `phase2_protocol_v5_amendment_1_approved.md#L20-49` (`2026-10-29`) | Elevated `CapGap Injection Rate <= 0.0%` (`0` injections) to mandatory disqualifying Gate 3; initially bound `P95 Latency <= 50.0 ms`. | Prospective confirmation & dev qualification (`<= 50 ms` tightened by `AMD-D8-C`). |
| **`Rule 3.1 – 4.3` & §5** | `PROJECT_DECISIONS_AND_GUARDRAILS.md#L52-91` | Zero data leakage; immutable frozen files & SHA-256 manifests; 10-prompt batches; Option B implementation scope; confidence vs distractor separation; stop conditions. | Permanent dataset/execution guardrails. |
| **`AUTH-01` (`2026-10-30`)** | `decision_log_v59.md` §93 (`#L2936-2967`) | Approved Phase 1.6 / Track A research plan (`v56` / `v58` baseline). | Preserved baseline quarantine. |
| **`AUTH-02` (`2026-10-30`)** | `decision_log_v59.md` §94 (`#L2969-3000`) | Incident acknowledgment after Turn 4 Step 268 `Suite v4` exposure. | **Permanent quarantine** of Suites v2–v4; zero access/mining/tuning. |
| **`Dev-Ext v1 Partition` & `AUTH-03`** | `decision_log_v59.md` §95–96 (`#L3003-3096`) | Approved `65/35/25/15/10` (`N=150`) distribution over rejected `60/40/20/20/10`; Option A external commissioning only. | Commissioning packages only; `AUTH-07` execution still `BLOCKED`. |
| **`AUTH-04` (`2026-12-09`)** | `decision_log_v59.md` §97 (`#L3100-3118`) | Enacted Revision 2 methodology and 13 amendments (`AMD-D1-A`..`AMD-D9-A`, including **`AMD-D8-C` strict `P95 < 50.0 ms`** & **`AMD-D8-B` `ceil(p*N)-1`**), branching cleanly from `v56` while preserving canonical `AUTH-01..11` numbering. | Governs Router v5 Track A specs; leaves misnumbered draft `v57` unapproved. |
| **`AUTH-05` (`2026-12-09`)** | `decision_log_v59.md` §98 (`#L3121-3137`) | Isolated Router v5 stdlib implementation & synthetic tests. | Zero modifications to v4 or production hooks. |
| **`AUTH-06` (`2026-12-09`)** | `decision_log_v59.md` §99 (`#L3141-3164`) | Executed `E-0`–`E-6` on historical dev `N=370`; `E1_metadata` (`eligible: true`) became `E5_step_E-1` and contributed to frozen `E6_tau_9_0_full_12_0` (`4ed04983...`, verified `0/42` CapGap); closed Track A. | `AUTH-07..11` remained strictly `NOT AUTHORIZED`. |
| **`Route 6.1` (`DEC-R6-01..11`)** | `ROUTE_6_MATHEMATICAL_DECISIONS.md` (`2026-11-21`) | Enacted Milestone 1 math formulation & audit verification (`53/53` tests). | Separate historical math track (`P0-F08`); Milestone 2 unstarted. |
| **`TRACK-B-AUTH-B0-B2-2026-12-09`** (`D-B1`, `D-B2`) | `track_b_authorization_receipt.json` | Enacted isolated Track B DRR raw-`Q0` gate (`D-B1`) and `B2-A` score-aware integer fusion (`D-B2`) for `B0`–`B2-B`. | Isolated implementation & synthetic tests only. |
| **`TRACK-B-AUTH-HIST-REG-2026-12-09`** | `track_b_historical_regression_auth_receipt.json` | Authorized read-only regression evaluation of `B0`–`B2-B` on `N=370`. | Diagnostic baseline only (`B2-A`: `96.6450%` Macro, `0.6579%` FPR, `0%` CapGap). |
| **`D-DEV-PREP-01` & `D-DEV-PREP-02`** | `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md#L8-9` | Enacted Rev1 (`PREP-01`, superseded for ops) and Rev2 (`PREP-02`: `FDEV-01`–`06`) readiness schemas, guides, empty templates, & validator. | Zero prompts authored; zero corpus runs authorized. |
| **`P0` Formal Closure (`2026-12-12`)** | `sprint_01/P0_CLOSURE_AND_BASELINE_VERIFICATION.md#L9-15` | Closed `P0` under carried exceptions `P0-C01`–`P0-C03` and adopted `P0`–`P9` roadmap framework (`Sprint 01` §1). | Repository checkpoint exceptions carry into next authorized commit. |

---

## 2. Pending Decisions & Open Proposals (`BLOCKED` until explicit human sign-off)

| ID | Register / Source | Proposed Decision Summary | Blocking Condition / Dependency |
| :--- | :--- | :--- | :--- |
| **`P2` Live Host Provisioning** | `sprint_03/HOST_FEASIBILITY_AND_LATENCY_REPORT.md` | Approve isolated OS user / VM, `agy` CLI, or isolated `google-antigravity` SDK environment to test live planner exposure/delivery. | Desktop `44.9.1` hardcodes `os.homedir()/.gemini`; dependency installs unauthorized. |
| **Repo Checkpoint & `.gitignore` Narrow Fix** | `REPO_CHECKPOINT_PROPOSAL.md`, `sprint_01/P0_CLOSURE_AND_BASELINE_VERIFICATION.md` | Carry `P0-C01`–`P0-C03` plus `sprint_01`–`sprint_03`, `README.md`, and master docs into next clean Git checkpoint. | Human Git review & explicit staging authorization. |
| **`D-DEV-PREFLIGHT-01/02` & `FDEV-R2-01..03`** | `sprint_03/governed_eval_launcher_v2.py`, `sprint_03/TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md` | Adopt `governed_eval_launcher_v2.py` (`PREF-01`–`05` & `S02-A01`–`06` implemented) as mandatory launcher, provision external HMAC/SQLite ledger custody, and confirm `ALLOW_SCREENING_WAIVER = False` unless explicitly waived. | Operator custody provisioning & human sign-off (`D-DEV-PREFLIGHT-02`). |
| **`D-DEV-AUTH-01`, `D-DEV-OVL-01`, `D-DEV-ANNOT-01`, `D-DEV-EVAL-01`, `D-DEV-CLARIFY-01`** | `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md#L10-14`, `EVALUATION_MATRIX_REV2.json#L17-61` | Author `400` prompts, run 4-file historical overlap screening, blindly dual-annotate/seal, clarify `CROSS_PROVIDER_EDGE` `task_count`, and run the **pre-frozen 5-cell fresh-dev comparison (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen Router v5`)** on `TRACK_B_DEV_V1`. | Sequential `P5` -> `P6` human gates; `Rev2-A1..A5` amendments also unapproved. (`B1` & `B2-B` remain active fresh-dev comparison candidates, not rejected treatments.) |
| **`Rev2-A1..A5` & `ERTR Rev2-A1..A5`** | `ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL_REV2.md#L12`, `ERTR_DECISION_REGISTER_REV2.md` | Optional `NDCG@8` diagnostic, catalog versioning, `HARD_TECHNICAL` strata balancing, dual cluster CP UCB, clarify split. | Separate human review prior to `D-DEV-AUTH-01` (`P5`). |
| **`R1` / `R2` Offline Research Evaluation** | `RESEARCH_CLOSURE_DECISION_PROPOSAL.md#L26` | Evaluate `R1` (canonical corpus) & `R2` (`BM25F`) vs `B2-A` on sealed `TRACK_B_DEV_V1` (`P6`). | Sealed `TRACK_B_DEV_V1` + 5-cell baseline + valid preflight. |
| **`R3`–`R7` / `D-B3..D-B5` / `ERTR-07`** | `RESEARCH_CLOSURE_DECISION_PROPOSAL.md#L27`, `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md#L15` | Tool-DE schema (`R3`), LER (`R4`), xQuAD (`R5`), candidate gate (`R6`), composition (`R7`), downstream execution (`ERTR-07` in controlled `P8` validation). | Conditional on `P6` (`R1`/`R2`) empirical deficits (`ERTR-07` requires `P7` freeze + explicit `P8` validation authorization). |
| **`AUTH-07`–`10` / `D-B6`–`D-B7`** | `decision_log_v59.md#L3087-3089`, `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md#L16` | Blind qualification on `Dev-Ext v1` (`AUTH-07`) or independent Confirmation Suite v5 (`P7`). | `P6` candidate freeze + independent confirmation authorization. |
| **`AUTH-11`** | `decision_log_v59.md#L3158` | Enable production Antigravity hooks & deploy (`P9`). | Requires `P2` feasibility + `P4` `< 50 ms` runtime + `P7` blind pass + `P8` controlled integrated validation pass. |

---

## 3. Rejected Treatments & Alternatives (`VERIFIED` Closed)

*Note on Historical Status (`P0-R01`):* `E1` (`E1_metadata`) was **historically eligible (`eligible: true`)** in `AUTH-06` and contributed to frozen `E6_tau_9_0_full_12_0` (which preserved `0/42` CapGap, albeit with `+14` negative-control FPs at `9.8684%` FPR). `B1` and `B2-B` remain **proposed fresh-development comparison configurations** in `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json` (on historical `N=370`, they were sub-additive relative to `B2-A`, losing `DEV-DIAG-022`, rather than rejected closures).

| Item | Origin | Evidence for Rejection | Canonical Reference |
| :--- | :--- | :--- | :--- |
| **`60/40/20/20/10` Dev-Ext Allocation** | Early Phase 1.6 draft | Superseded/rejected in favor of `65/35/25/15/10` (`N=150`). | `decision_log_v59.md#L3022-3025` |
| **Track A `E-2` Synonyms** | `AUTH-06` (`N=370`) | `0.0000` recall/gate delta across all `33` fired prompts (`100%` already saturated in `E-0`); `eligible: false`. | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L42, L62` |
| **Track A `E-3` Regex Verb Allowlist + `NMARRF`** | `AUTH-06` (`N=370`) | `0.0000` delta across $w \in \{0.5, 0.8, 1.0\}$; `159/333` rejected by 32-verb allowlist; `eligible: false`. | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L43-45, L63` |
| **Track A `E-4` `68/27` Partitioning (`w=1:1`)** | `AUTH-06` (`N=370`) | `-11.1111 pp` GSD Recall regression (`81.48% -> 70.37%`) from General spoiler boost; `eligible: false`. | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L46, L64` |
| **Rejected Relaxed `E-6` Config `E6_tau_9_0_full_8_0`** | `AUTH-06` (`N=370`) | `23/152` NegFPR (`15.1316% > 10%`) AND `1/42` CapGap (`2.3810% > 0%` on `PH2-075`). *(Frozen `E6_tau_9_0_full_12_0` had `0/42` CapGap.)* | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L49` |
| **Rejected Relaxed `E-6` Config `E6_tau_8_0_full_12_0`** | `AUTH-06` (`N=370`) | `18/152` NegFPR (`11.8421% > 10%`) AND `1/42` CapGap (`2.3810% > 0%`). | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L50` |
| **Rejected Relaxed `E-6` Config `E6_tau_8_0_full_8_0`** | `AUTH-06` (`N=370`) | `25/152` NegFPR (`16.4474% > 10%`) AND `1/42` CapGap (`2.3810% > 0%`). | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L51` |
| **Rejected Relaxed `E-6` Config `E6_tau_7_5_full_12_0`** | `AUTH-06` (`N=370`) | `20/152` NegFPR (`13.1579% > 10%`) AND `1/42` CapGap (`2.3810% > 0%`). | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L52` |
| **Rejected Relaxed `E-6` Config `E6_tau_7_5_full_8_0`** | `AUTH-06` (`N=370`) | `27/152` NegFPR (`17.7632% > 10%`) AND `1/42` CapGap (`2.3810% > 0%`). | `router_v5_auth06_experiment_results.json`, `ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md#L53` |
| **Draft `Decision Log v57`** | Phase 1.6 draft | Misnumbered `AUTH-04`/`AUTH-05..07`; explicitly unapproved when `AUTH-04` branched from `v56`. | `decision_log_v59.md#L3105` |
| **Runtime Dense/Neural Encoders & LLM Judges (Current Horizon)** | `Decision 1.2` / `ERTR DEC2-11` | Violates pure stdlib / local `< 50 ms` constraints without an approved lexical failure pivot diagnosis. | `PROJECT_DECISIONS_AND_GUARDRAILS.md#L18-24`, `ERTR_DECISION_REGISTER_REV2.md#L20` |

---

## 4. Strictly Prohibited Actions (`[VERIFIED]` Active Boundaries)

1. Zero in-place mutation of `the_commandment_router_v4.py` (`71503b3e...`), `the_commandment_router_v5.py` (`979a8fb7...`), `candidate_freeze_manifest_v5.json` (`4ed04983...`), `score_router_v5.py` (`778ba57c...`), `drr_*.py`, `drr_config.json`, or `v56`–`v61` governance records.
2. Zero access, inspection, training, or threshold fitting against Confirmation Suites `v1`–`v4`, `phase1_7_confirmation/*`, `blind_confirmation_*`, `dev_extension_*`, or `WRITEX`.
3. Zero post-hoc relaxation of mandatory thresholds (`Macro Recall@8 >= 90%`, `FPR <= 10%`, `CapGap == 0%`, `P95 < 50 ms`).
4. Zero activation of `.agents/hooks.json` (`enabled: false` must persist until `AUTH-11`).
5. Zero synthetic test trust domains (`SYNTHETIC_UNIT_TEST_ONLY`) or legacy validator self-attestations accepted for real dataset evaluation authorization.
