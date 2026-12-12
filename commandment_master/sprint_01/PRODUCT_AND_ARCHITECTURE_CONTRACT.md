# The Commandment — Consolidated Product & Architecture Contract (`P1`)

**Document Identifier:** `commandment_master/sprint_01/PRODUCT_AND_ARCHITECTURE_CONTRACT.md`  
**Sprint:** Accelerated Engineering Sprint 01 (`2026-12-12`)  
**Governing Authority:** `PROJECT_DECISIONS_AND_GUARDRAILS.md`, `phase1_6_calibration_decision_log_v59.md` (`AUTH-01`–`06`), `TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md`, `P1_TASK_PROPOSAL.md` (`P0-R01`–`R05`).

---

## 1. Original Lexical Firewall Objective & Scope Lock

**The Commandment** is a deterministic, local-first, Python standard-library **lexical firewall** sitting between user turns and Antigravity's agentic skill selection (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L13-26`).

Its four core functional objectives remain unchanged:
1. **Minimize Skill Context Exposure:** Suppress irrelevant installed skills from entering planner consideration on each turn.
2. **Prevent Skill Interference:** Block keyword/homonym collisions on general coding, math, and conceptual prompts.
3. **Select Minimal Relevant Shortlists:** Emit up to `k <= 8` (`top8`) genuinely required skill IDs on skill-bearing requests.
4. **Enforce Clean Abstention & Fail-Open Safety:** Emit empty shortlist (`[]`) on `NO_SKILL_NEEDED`, `CAPABILITY_GAP`, and runtime error/timeout events.

---

## 2. Minimum Viable Product (`v1 MVP`) Boundary

| Dimension | Included in `v1 MVP` | Explicitly Excluded From `v1 MVP` |
| :--- | :--- | :--- |
| **Core Routing Engine** | Pure-stdlib deterministic router (`DRR B2-A` as preferred historical candidate, subject to `P6`/`P7` qualification) | `R3`–`R7` conditional research, `Route 6.1`, neural embeddings, cross-encoders, external LLMs |
| **Skill Knowledge** | Local canonical skill discovery + SHA-256 catalog manifest (`P3` identity hygiene) | `R1` retrieval corpus deduplication unless proven on `P6`, remote marketplaces |
| **Platform Runtime** | Verified low-latency host adapter (`P2` -> `P4`) satisfying fail-open contract and latency target | Blocking production deployment before `P8` integrated validation passes |
| **Evaluation & Gate** | Trusted preflight launcher (`P5`), fresh `TRACK_B_DEV_V1` (`P6`), independent blind confirmation (`P7`), `ERTR-07` (`P8`) | Mutating frozen baselines (`Router v4`, `Frozen v5`, `DRR B0–B2-B`, `score_router_v5.py`) |

---

## 3. Five-Layer Target Architecture & Platform-Independent Interfaces

All runtime components (`L1`–`L4`) execute locally using **Python standard library only**, zero external network I/O during `route()`, and deterministic sorting/arithmetic:

| Layer | Responsibility | Abstract Interface Contract (`v1`) |
| :--- | :--- | :--- |
| **L1: Skill Infrastructure** | Local skill scanning (`workspace`, `global`, `builtin`, `plugins`), canonical ID resolution (without altering `L3` corpus rules unapproved), SHA-256 index pinning | `scan_catalog(roots) -> CatalogSnapshot(catalog_sha256, canonical_skills: dict[str, SkillOrigin], duplicates: list)` |
| **L2: Skill Knowledge** | Read-only parsing of canonical `SKILL.md` frontmatter (`name`, `description`, bodies) & metadata cards | `build_index(CatalogSnapshot) -> KnowledgeIndex(index_sha256, records_by_channel)` |
| **L3: Skill Intelligence** | Stateless deterministic gating + fused lexical ranking (`ImmutableGateEngine` + `score_aware_fusion` or frozen comparator) | `route(query_text: str) -> DecisionRecord{decision: "ROUTE"\|"ABSTAIN", top8: list[str], effective_score: float, gate_active: bool, reason: str}` |
| **L4: Execution Orchestration** | Request normalization, timeout circuit-breaker, fail-open fallback wrapper, non-sensitive local telemetry, offline trusted evaluation runner | `orchestrate(RequestEnvelope) -> ResponseDirective(shortlist, delivery_mode, inject_text, fallback_used, latency_ms)` |
| **L5: Platform Integration** | Host-specific adapter (Antigravity hooks, SDK, or extension surface determined in `P2`) translating `ResponseDirective` into host payload | `adapt_host_event(raw_stdin) -> host_stdout_json` |

---

## 4. Operational Modes & Non-Redefinition Rule

| Mode | Mechanism | Guarantees vs. Risk | Authorization Requirement |
| :--- | :--- | :--- | :--- |
| **Mode A: Enforced Exposure Control (Primary Target)** | Unselected skills prevented from appearing in planner discovery context for that turn | Satisfies full lexical firewall objective (token savings + interference immunity) | Preferred if `P2` verifies host support (`currently UNVERIFIED`) |
| **Mode B: Instruction Delivery + Advisory Filter** | `PreInvocation` injects targeted directive / selected instructions while host `<skills>` remains static | Reduces wrong selection only if planner obeys steering; `<skills>` tokens still consumed; vulnerable to native bypass | Fallback ONLY via explicit human ratification if `P2` proves Mode A unsupported |
| **Mode C: Advisory Recommendation Only** | Passive `systemMessage` hint (`"consider skills: [...]"`) | Weak protection; non-enforcing; **cannot replace lexical firewall without explicit human contract amendment** | Never silently substituted |

---

## 5. Skill Consumption & Telemetry Semantics (`P0-R03` Contract)

Observational telemetry MUST distinguish five separate states (detailed predicate schemas live in `L4` instrumentation for `P2`/`P8`, **without** treating tool calls as proof of model cognition):
1. **`skill_available`:** Installed and enabled in resolved customization roots (`L1`).
2. **`skill_exposed`:** Included in the model's planner system context (`<skills>` block or equivalent).
3. **`skill_selected`:** Returned in `DecisionRecord.top8` with `decision == "ROUTE"`.
4. **`skill_delivered`:** Instructions injected via `injectSteps` or observed loaded into context.
5. **`skill_utilized`:** Actual downstream task execution follows the skill's workflow/constraints.

**Mandatory Epistemic Rule:** A `read_file(SKILL.md)` (`PreToolUse`/`PostToolUse`) event is **only a potential observation** of file access—never conclusive proof of planner-context instruction delivery or actual skill utilization.

---

## 6. Abstention, Capability Gaps, Errors, & Fail-Open Contract

- **`NO_SKILL_NEEDED` (`ABSTAIN`):** `gate_active == False`, `top8 == []`, `L5` emits `{}` (zero prompt injection, zero blocking).
- **`CAPABILITY_GAP` (`ABSTAIN`):** External unsupported provider/tool (`gate_active == False`, `top8 == []`, `reason == "EXTERNAL_PROVIDER_UNSUPPORTED"`).
- **Malformed Input / Timeout / Missing Index / Internal Exception (`FAIL-OPEN`):** Catch unconditionally inside `L4`/`L5`, log hashed error telemetry, return empty shortlist / `{}` on `PreInvocation`, and **never** allow malformed stdout on `PreToolUse` (because Antigravity `PreToolUse` unmarshal failure behaves **fail-closed**, per `phase0_spike/fail_open_results.json#L30`).

---

## 7. Latency Boundaries (`P0-F01` & `P0-R02` Preserved)

| Scope | What Is Measured | Current Approved Benchmark Schedules | Acceptance Target |
| :--- | :--- | :--- | :--- |
| **Internal Router Engine (`L3`)** | Warm in-process `router.route(q)`, `gc.disable()`, `perf_counter_ns()` | Track A Dev: `80 x 100 = 8,000` (`L[7599]`); Track A E-7: `150 x 54 = 8,100` (`L[7694]`); `TRACK_B_DEV_V1`: `400 x 20 = 8,000` (`L[7599]`); Suite v3+: `80 x 100` or `100 x 80 = 8,000` | Strict **`P95 < 50.0 ms`** (`AMD-D8-C`, tightened from `Amend 1` `<= 50.0 ms`) |
| **Host Shell / Client Spawn (`L5`)** | Process creation + shell dispatch (`cmd /c` on Windows) | Measured separately in `P2`/`P4` (`bare cmd /c` baseline: `p95 = 46.263 ms`) | Must not violate e2e turn budget |
| **End-to-End Integration Turn (`L5 + L4 + L3`)** | Wall-clock time from host hook invocation to valid host stdout JSON | Defined in `P4`/`P8` controlled validation harness | Operational budget **`< 50.0 ms`** P95 (`Decision 1.3` fail-open abort trigger if exceeded) |

---

## 8. Product & Qualification Acceptance Criteria

Candidate progression strictly preserves non-circular stage separation (`P0-F04`, `P0-R04`):
1. **Offline Selection (`P6` on fresh `TRACK_B_DEV_V1` `N=400`, zero relaxation):** `Macro Recall@8 >= 90.0%` (`N_req=200`), `Negative FPR <= 10.0%` (`N=120`), `CapGap Injection == 0.0%` (`0/50`), `P95 < 50.0 ms`, `0` hard invariant violations.
2. **Candidate Freeze + Single-Shot Independent Blind Confirmation (`P7`):** Same 4 non-relaxable quantitative gates on held-out confirmation population (`Suite v4` remains permanently quarantined).
3. **Controlled Integrated Product Validation (`P8`, prerequisite TO `AUTH-11`):** Passes `P4` e2e latency (`< 50.0 ms` P95), fail-open verification, non-regression vs native baseline in `ERTR-07` 4-arm comparison, before requesting `AUTH-11` (`P9`).
