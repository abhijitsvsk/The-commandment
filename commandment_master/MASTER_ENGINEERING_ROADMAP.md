# The Commandment — Master Engineering Roadmap (`P0`–`P9`)

**Document Identifier:** `commandment_master/MASTER_ENGINEERING_ROADMAP.md`  
**Task Scope:** `MP-P0-01` (`2026-12-12`)  
**Authorization Posture:** Roadmap structure is a **planning artifact only**. Every phase transition (`P1` onward), dataset authoring run, experiment execution, and hook activation requires explicit human authorization.

---

## 1. Master Phase Architecture (`P0`–`P9`)

| Phase | Title | Core Objective & Exit Deliverables | Key Dependencies | Research Classification |
| :---: | :--- | :--- | :--- | :--- |
| **`P0`** | **Master Project Reconciliation** | Reconcile original vision, audit findings (`P0-F01`–`F08`), canonical decisions, research nomenclature, checkpoint scope, and `P1` proposal inside `commandment_master/`. | Audit & Transition exports reviewed | Governance & Docs (`CURRENT`) |
| **`P1`** | **Product & Architecture Contracts** | Lock MVP lexical firewall contract, layer interfaces (L1–L5), latency measurement boundaries (internal vs startup vs e2e), fail-open guarantees, and acceptance criteria. | Human approval of `P0` closure & `P1` prompt | Contract Definition |
| **`P2`** | **Antigravity Integration Feasibility** | Empirically test in a **disposable sandboxed workspace** (hooks disabled globally) what Antigravity supports: skill-exposure filtering vs advisory hints, instruction delivery vs `read_file` observations, invocation mechanics, and failure semantics. | **`P0` + `P1` complete** *(parallel with P5!)* | Platform Discovery (`UNVERIFIED` -> `VERIFIED`) |
| **`P3`** | **Skill Infrastructure** | Harden canonical skill discovery & identity resolution (separating identity hygiene from `R1` corpus experiment), incremental index refresh, and deterministic SHA-256 catalog manifests (zero corpus changes without `P6`). | `P1` Layer 1–2 contracts | Core Infrastructure |
| **`P4`** | **Runtime & Latency Engineering** | Engineer a stdlib-compatible runtime bridge tailored to the **P2-verified Antigravity invocation contract** (without pre-judging transport before `P2`) targeting strict `< 50.0 ms` e2e P95 + fail-open reliability. | **`P2` contract verified** *(no pre-P2 daemon prescription per `P0-F05`)* | Core Runtime |
| **`P5`** | **Dataset & Evaluation Readiness** | Close remaining `P0-F06` preflight limitations, enact human decisions (`FDEV-R2-02`, `D-DEV-AUTH-01`, `D-DEV-OVL-01`, `D-DEV-ANNOT-01`), screen against 4 historical dev files, blindly dual-annotate & seal fresh `TRACK_B_DEV_V1` (`N=400`, development population — NOT confirmation). | **`P0` + `P1` complete** *(independently schedulable alongside P2/P3!)* | Evaluation Infrastructure |
| **`P6`** | **Controlled Routing Experiments** | Execute preregistered 5-cell baseline (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen v5`) on sealed `TRACK_B_DEV_V1` under Matrix Rev2 schedule (`400 x 20 = 8,000`), then test prioritized `R1`/`R2` hypotheses (`B2-A` vs `R1` vs `R2-Control` vs `R2-Treatment`), followed **only if empirically justified** by conditional `R3–R7` ablations. Preserve candidate freeze separation. | `P5` sealed `TRACK_B_DEV_V1` + `D-DEV-EVAL-01` + valid preflight | Experimental Research (`R1/R2` priority; `R3–R7` conditional) |
| **`P7`** | **Independent Qualification** | Freeze a single winning candidate after `P6`; run single-shot blind qualification on external held-out suite (`AUTH-07+` / `D-B6` / `Suite v5`) per that suite's approved schedule (`8,100` for `E-7` or `8,000` for Suite v3+) verifying all 4 mandatory gates (`Macro Recall >= 90%`, `FPR <= 10%`, `CapGap == 0%`, `P95 < 50.0 ms`). | `P6` candidate freeze + blind confirmation auth | Mandatory Gate |
| **`P8`** | **Controlled Integrated Product Validation** | Under explicit isolated validation authorization (**distinct from & prerequisite to `AUTH-11` prod deploy**), connect qualified router into `P4` runtime + `P2` Antigravity test workspace; verify real e2e latency `< 50.0 ms`, fail-open safety, skill exposure/delivery telemetry, and **`ERTR-07` matched 4-arm execution**. | `P3`, `P4`, and `P7` complete *(non-circular gate before `AUTH-11`)* | Controlled Integrated Validation + `ERTR-07` |
| **`P9`** | **Productization & Production Release (`AUTH-11`)** | Grant `AUTH-11` production hook activation ONLY after `P8` passes; clean Git release tagging, installer, upgrade/rollback lifecycle, opt-in safety defaults, and maintenance runbooks. | **`P8` acceptance pass** + explicit `AUTH-11` human approval | Production Release |

---

## 2. Scheduling & Independence Structure (`[VERIFIED]` Dependencies)

```text
          ┌──► [P2: Antigravity Feasibility] ──► [P4: Runtime & Latency] ──┐
          │                                                                 │
[P0] ──► [P1: Contracts] ──► [P3: Skill Infrastructure] ────────────────────┼──► [P8: Integrated Validation & ERTR-07] ──► [P9: Release]
          │                                                                 │
          └──► [P5: TRACK_B_DEV_V1 & Preflight] ──► [P6: B2-A + R1/R2 (+cond R3-R7)] ──► [P7: Freeze & Blind Confirm]
```

### Critical Architectural Rules Encoded in `P0`–`P9`
1. **Parallel Tracks After `P1`:** `P2` (Antigravity host integration feasibility) and `P5` (`TRACK_B_DEV_V1` + preflight closure) have **zero dependency on each other** and should be scheduled independently once `P1` contracts exist.
2. **`R1`/`R2` Non-Blocking Policy (`P0-F03`):** `R1` (canonical corpus deduplication) and `R2` (`BM25F`) are **prioritized experimental hypotheses**, NOT mandatory product release prerequisites. If `DRR B2-A` passes `P6`/`P7`, v1 product release proceeds cleanly without waiting on `R3`–`R7` research.
3. **Separate Development vs. Confirmation (`P0-F04`):** `P6` selects and freezes on fresh dev `TRACK_B_DEV_V1`; `P7` conducts single-shot independent blind confirmation on separate held-out datasets (`Suite v4` remains permanently quarantined).

---

## 3. Current Execution Progress Snapshot (`Sprint 01`–`Sprint 03`, `2026-12-12`)

| Phase | Current Status | Verified Evidence & Remaining Gate |
|---|---|---|
| **`P0`** | **Closed (w/ Exceptions)** | Formal human closure in Sprint 01 carrying exceptions `P0-C01`–`P0-C03` to the next authorized commit. |
| **`P1`** | **Contract Written** | Consolidated in [PRODUCT_AND_ARCHITECTURE_CONTRACT.md](sprint_01/PRODUCT_AND_ARCHITECTURE_CONTRACT.md). |
| **`P2`** | **Partial / Host Blocked** | Sandbox hooks & outside-`.agents/` managed storage verified (`sprint_02`); live host testing halted on Desktop `44.9.1` `os.homedir()/.gemini` coupling + absent `agy`/SDK (`sprint_03/HOST_FEASIBILITY_AND_LATENCY_REPORT.md`). |
| **`P3` / `P4` Slice** | **Offline Prototype Verified** | L1–L5 pure-stdlib prototype (`sprint_03/prototype/` `7/7 OK`), in-process `3.50 ms` P95, persistent TCP daemon `25.49 ms` P95. Live transport binding still awaits `P2` host isolation setup. |
| **`P5`** | **Infra Hardened / Awaiting Human Sign-Off** | `PREF-01`–`05` & `S02-A01`–`06` closed in `governed_eval_launcher_v2.py` (`6/6 OK`); awaiting operator decisions in `TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md`. |
| **`P6`–`P9`** | **Blocked / Unstarted** | Gated sequentially behind `P5` dataset seal (`D-DEV-*`), `P7` confirmation, `P8` validation, and `AUTH-11`. |
