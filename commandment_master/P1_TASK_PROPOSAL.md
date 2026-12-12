# The Commandment — `P1` Product & Architecture Contracts Task Proposal

**Document Identifier:** `commandment_master/P1_TASK_PROPOSAL.md`  
**Predecessor:** `MP-P0-01` / `MP-P0-02` (`P0_CLOSURE_PROPOSAL.md`)  
**Status:** `PROPOSED NEXT-PHASE TASK BRIEF — NOT AUTHORIZED FOR IMPLEMENTATION YET`

---

## 1. Objective of Phase `P1`

Establish stable **Product and Architecture Contract Specifications** required before starting parallel Phase `P2` (Antigravity Integration Feasibility), Phase `P3` (Skill Infrastructure), and Phase `P5` (Dataset & Evaluation Readiness). Phase `P1` produces **specifications and interface schemas only**—zero router code edits, hook activations, runtime implementation, or corpus experiments.

---

## 2. Core Contract Deliverables Required in `P1`

1. **Lexical Firewall Product Contract (Core Vision Preservation):**
   - Formalize the three protection requirements: context-exposure reduction, distractor/homonym suppression, and deterministic abstention (`[]`) on `NO_SKILL_NEEDED` and `CAPABILITY_GAP` turns.
   - Define the decision tree separating: **(a) Target Mode** (enforced skill exposure control), **(b) Conditional Fallback Scope** (reliable instruction delivery + advisory filtering only if `P2` proves exposure suppression unsupported *and* humans ratify the downgrade). No silent downgrade to advisory hints.
2. **Minimum Viable Product (`v1 MVP`) Definition:**
   - Bound `v1 MVP` strictly to: canonical local skill discovery (`L1`/`L2`), deterministic pure-stdlib routing (`DRR B2-A` as primary candidate pending `P6`/`P7`, without blocking on `R3`–`R7` research), `P4` `< 50.0 ms` fail-open runtime bridge, and verifiable `P8` integrated validation + `ERTR-07` check.
   - Explicitly exclude neural models, cloud calls, and `Route 6.1` from `v1 MVP`.
3. **Platform Integration & Authorization Boundaries (`L5` <-> `L4` & `P2` / `P8` / `P9` Separation):**
   - Specify abstract hook/extension request-response contracts (`prompt_text`, session/turn context -> `shortlist`, `abstention_flag`, `delivery_mode`, `diagnostic_metadata`), enumerating what `P2` must probe in Antigravity (`PreInvocation` context mutability, native `<skills>` list hiding/filtering, `PreToolUse` safety asymmetry).
   - Explicitly separate three execution authorization tiers so zero circular dependency exists between validation and production release (`P0-R04`):
     1. **Disposable-Workspace Integration Feasibility Testing (`P2`):** Sandbox/synthetic probe only; production hooks stay disabled (`"enabled": false`).
     2. **Controlled Integrated Product Validation (`P8`):** Executed after `P7` independent qualification inside an explicit isolated validation workspace/harness under dedicated validation authorization (`not` production deployment), establishing downstream effectiveness (`ERTR-07`) and e2e latency prior to requesting `AUTH-11`.
     3. **Production Deployment (`P9` / `AUTH-11`):** Production workspace hook enablement and live user rollout, authorized strictly *after* `P8` passes.
4. **Stable Conceptual Component Interfaces (`L1`–`L5`):**
   - Lock deterministic data contracts across:
     - `L1 Infrastructure`: canonical `skill_id` resolution, `SKILL.md` path verification, SHA-256 catalog manifest (separating identity hygiene from `R1` retrieval corpus ablation per `P0-F03`).
     - `L2 Knowledge`: versioned metadata profiles & clean `SKILL.md` extraction schema.
     - `L3 Intelligence`: stateless deterministic `route(query_text) -> DecisionRecord` stdlib protocol (`Router v4` / `DRR` contract compatible).
     - `L4 Execution Orchestration`: runtime timeout/circuit-breaker wrapper & local non-sensitive telemetry schema.
     - `L5 Platform Integration`: host adapter contract.
5. **Skill Exposure, Selection, Instruction Delivery, & Utilization Semantics (`P0-R03`):**
   - Require `P1` to separate four distinct concepts and explicitly defer defining their detailed measurable predicates and telemetry schemas to `P1`:
     - **Skill exposure:** Which skill cards are present/visible in planner context.
     - **Router selection:** Which skill IDs (`top8` / shortlist) Commandment emits.
     - **Instruction delivery:** Whether selected skill instructions reach the active planner/execution context.
     - **Actual skill utilization:** Whether the downstream agent actually follows/uses the delivered skill instructions to complete the task.
   - Establish explicitly in `P1` scope that a `read_file(SKILL.md)` event is treated only as a **potential observation**, never conclusive proof of planner-context delivery or actual utilization.
6. **Fail-Open Safety & Error-Handling Contract:**
   - Mandate fail-open abstention (`[]` / allow) on timeout, malformed JSON input, missing catalog/manifest checksum error, or uncaught internal exception—explicitly guarding against host `PreToolUse` fail-closed failure modes (`phase0_spike/fail_open_results.json#L30`).
7. **Latency Measurement Boundaries (`P0-F01` & `P0-R02` Reconciled):**
   - Preserve strict **`P95 < 50.0 ms`** (`AMD-D8-C`) without modifying existing protocols or falsely claiming one call count applies across all populations:
     - *(a) Internal Engine Latency:* Measured per each population's governing benchmark protocol:
       - Track A Dev (`E-0..E-6`, `ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L272`): `80` prompts × `100` reps = `8,000` calls (`P95 = L[7599]`).
       - Track A `E-7` (`Dev-Ext v1`, `AMD-D8-B`, spec `#L273`): `150` prompts × `54` reps = `8,100` calls (`P95 = L[7694]`).
       - `TRACK_B_DEV_V1` (`TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json#L114-115`): `400` prompts × `20` reps = `8,000` calls (`P95 = L[7599]`).
       - Prospective Suite v3+ (`phase2_protocol_v5_amendment_1_approved.md#L46-48`): `80 × 100` or `100 × 80` (`8,000` calls; originally `P95 <= 50.0 ms`, prospectively tightened by `AMD-D8-C` to `< 50.0 ms`).
     - *(b) Process Startup & IPC Overhead:* Measured independently (`P4` runtime engineering).
     - *(c) End-to-End Turn Hook Latency:* Total host invocation round-trip budget (`P1` defines target acceptance protocol for `P8` controlled integrated validation **prior to** `AUTH-11` production release).
8. **Product Acceptance Criteria (`P6` / `P7` / `P8` Gates):**
   - Lock non-relaxable accuracy & safety thresholds (`Macro Recall@8 >= 90.0%`, `Negative FPR <= 10.0%`, `CapGap Injection == 0.0%`, strict `P95 < 50.0 ms`), strictly separating **Fresh Dev (`P6` `TRACK_B_DEV_V1`)**, **Candidate Freeze**, **Independent Blind Confirmation (`P7`)**, and **Controlled Integrated Product Validation (`P8`, including `ERTR-07`)** before **`AUTH-11` (`P9`)**.
