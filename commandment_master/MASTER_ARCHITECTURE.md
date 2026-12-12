# The Commandment — Master System Architecture

**Document Identifier:** `commandment_master/MASTER_ARCHITECTURE.md`  
**Task Scope:** `MP-P0-01` (`2026-12-12`)  
**Clarity Mandate:** Original Intended, Current Implemented, and Proposed Target architectures are strictly separated. Proposed components are **NOT** operational.

---

## 1. Original Intended Architecture (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L30-68`, `[VERIFIED]`)

Designed as a synchronous local lexical firewall inside Antigravity's turn lifecycle:

```text
[User Prompt (q)]
       │
       ▼ (PreInvocation hook < 50 ms, fail-open -> [])
[Local Two-Stage Lexical Router]
  ├── Stage 1: Abstention Gate (raw BM25 / consensus / threshold rules)
  │      ├── Fails Gate ──► Shortlist = [] (zero skills exposed)
  │      └── Passes Gate ──► Stage 2: Dual BM25 (Metadata + Full Body)
  │                             + Canonical RRF (k=60) + Suppressors
  │                             ──► Top-k Shortlist (k <= 8)
       │
       ▼
[Antigravity Planner Prompt Assembly]
  └── Intended: Expose / inject ONLY shortlisted skill(s) (or allowlist)
```

- **Key Gap in Original Spec:** Assumed `.agents/hooks.json` could synchronously call a per-turn Python script under `50 ms` and enforce exposure control without specifying a persistent runtime or Antigravity suppression API.

---

## 2. Current Implemented Architecture (`[VERIFIED]` As-Built on Disk)

In reality, **no connected end-to-end pipeline exists**. The codebase consists of disconnected offline engines, manual inventory tooling, untried research modules, and a disabled disposable spike hook:

```text
[Offline Skill Discovery]
  commandment_phase1/build_inventory.py (manual CLI scan)
     ──► profiles.json (97 entries / 95 unique IDs) + skill_metadata_router_v4.json (95)

[Disconnected Offline Routing & Math Islands (Zero Antigravity Hook Caller)]
  ├── commandment_phase2/architecture_investigation/the_commandment_router_v4.py (Frozen Baseline)
  ├── commandment_phase2/router_v5/the_commandment_router_v5.py (Frozen Track A E6 candidate)
  ├── commandment_phase2/track_b_drr/drr_router.py (DRR B0/B1/B2-A/B2-B; B2-A preferred hist dev)
  ├── route6_math_engine/math_engine.py (Route 6.1 Milestone 1 LLR math only; no NL extractor)
  └── commandment_phase2/controlled_engineering_transition/r1_r2_isolated_research.py (Synthetic R1/R2)

[Executable Offline Vertical Prototype (Sprint 03: commandment_master/sprint_03/prototype/)]
  L1 Managed Discovery (outside .agents/.gemini) ──► L2 Isolated BM25 (drr_gate)
     ──► L3 SyntheticDRRB2AAdapter / Canonical PassThrough
     ──► L4 Snapshot-Bound Orchestration + Fail-Open Guard
     ──► L5 AntigravityHookAdapter + MockAntigravityHost (7/7 tests OK; in-process P95 = 3.50 ms)

[Disconnected Antigravity Host Surface (DISABLED / ISOLATION BLOCKED)]
  Antigravity Desktop 44.9.1 (os.homedir()/.gemini hardcoded in dist/paths.js; agy/SDK absent)
     ──(disabled: .agents/hooks.json "enabled": false)──X──► phase0_spike/spike_hook.py
     ├── Does NOT import DRR routers or Sprint 03 prototype
     └── Per-turn cmd /c script spawn measures 150.74-242.70 ms P95 (vs TCP daemon 25.49 ms P95)

[Hardened Evaluation Readiness Tooling (Sprints 02-03)]
  fresh_dev_v1_rev2/validate_track_b_dev_v1.py + sprint_03/governed_eval_launcher_v2.py
  (PREF-01..05 & S02-A01..06 synthetic-verified 6/6 OK; TRACK_B_DEV_V1 holds 0 authored prompts)
```

---

## 3. Proposed Target Architecture (5-Layer System — `PROPOSED / NOT OPERATIONAL`)

Preserves **R1–R7**, **ERTR-07**, and **Route 6.1** distinctions cleanly across five conceptual layers. Runtime execution internals remain open until **P2** determines Antigravity's supported invocation contract (`P0-F05`, `P0-F07`):

```text
┌───────────────────────────────────────────────────────────────────────────┐
│ Layer 5: Platform Integration (OPEN FEASIBILITY IN P2 / RUNTIME IN P4)    │
│  - Antigravity hook / plugin / MCP surface (PreInvocation / PreToolUse?)  │
│  - Exposure control (filtering vs advisory) & fail-open host timeout      │
│  - Instruction delivery verification & non-sensitive local telemetry      │
└────────────────────────────────────▲──────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴──────────────────────────────────────┐
│ Layer 4: Execution Orchestration (CANDIDATE RUNTIME BRIDGE — P4/P8)       │
│  - Runtime transport determined AFTER P2 contract verified (e.g. daemon/  │
│    IPC vs in-process/compiled stdlib wrapper; NOT pre-committed per F05)  │
│  - Strict budget guard (< 50 ms wall-clock), fail-open circuit breaker    │
│  - Downstream ERTR-07 task harness & offline trusted eval runner (P6/P7)  │
└────────────────────────────────────▲──────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴──────────────────────────────────────┐
│ Layer 3: Skill Intelligence (CORE ENGINE + CONDITIONAL R1–R7 — P6)        │
│  - Core Product Baseline: DRR B2-A (ImmutableGateEngine + Exact Integer   │
│    Score-Aware Fusion; retains historical N=370 dev parity/gains)         │
│  - Prioritized Experimental Research: R1 (canonical corpus) & R2 (BM25F)  │
│  - Conditional Research Upgrades: R4 (LER), R5 (xQuAD), R6 (activation),  │
│    R7 (eligible composition) — ONLY if empirically proven > B2-A          │
│  - Separate Historical Artifact: Route 6.1 (LLR/PDN math engine, deferred)│
└────────────────────────────────────▲──────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴──────────────────────────────────────┐
│ Layer 2: Skill Knowledge (CATALOG & STRUCTURED CAPABILITIES — P3 / R3)    │
│  - Canonical skill ID resolution (distinguishing 95 unique skills from    │
│    duplicate plugin paths; separating identity from R1 corpus ablation)   │
│  - Provenance-pinned metadata cards (v4 baseline vs v5 vs optional R3     │
│    Tool-DE capability schema + scoped negative evidence)                  │
└────────────────────────────────────▲──────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴──────────────────────────────────────┐
│ Layer 1: Skill Infrastructure (DISCOVERY, VALIDATION & SEALING — P3/P5)   │
│  - Automated local Skill Inventory sync + SHA-256 integrity checks        │
│  - Fail-closed Dataset Validator & Preflight (Rev2 + trusted_eval_preflight│
│    after resolving P0-F06 trust-root, locking, & structural gaps)         │
└───────────────────────────────────────────────────────────────────────────┘
```

### Layer Boundary & Research Status Notes (`[VERIFIED]`)
1. **No Conflation of `R1–R7` with Production Release:** `R1` and `R2` are prioritized hypotheses scheduled in **P6**, not mandatory prerequisites for `B2-A` v1 deployment (`P0-F03`).
2. **Route 6.1 Preservation (`P0-F08`):** Maintained separately in `route6_math_engine/` as a closed Milestone 1 mathematical architecture rather than merged into `R1–R7`.
3. **Stdlib Production Constraint (`P0-F05`):** All Layer 1–4 runtime routing code remains strictly pure Python standard library.
