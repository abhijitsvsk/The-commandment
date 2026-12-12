# CURRENT SYSTEM ARCHITECTURE & EXECUTION FLOW

**Status:** Reconstructed strictly from on-disk source code ([.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json), [phase0_spike/spike_hook.py](file:///d:/Z_shared/Gravity%20needs/decide/phase0_spike/spike_hook.py), [commandment_phase1/build_inventory.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/build_inventory.py), [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py), [drr_router.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_router.py), and [r1_r2_isolated_research.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/controlled_engineering_transition/r1_r2_isolated_research.py)).

---

## 1. Stage-by-Stage Execution Path Verification

| Stage | Status Today | Actual Entry Point / Mechanism (`[VERIFIED]`) | Operational Gap / Disconnection |
|---|---|---|---|
| **1. User Prompt -> Host Interception** | **DISABLED / DISCONNECTED** | `.agents/hooks.json` registers `PreInvocation` -> `python.exe phase0_spike/spike_hook.py`, with **`"enabled": false`**. | Disabled for safety; spawns fresh Python (`e2e p95 = 406.79 ms` in `benchmark_results.json`), failing `<50 ms` if invoked cold per turn. |
| **2. Request Handling** | **SIMULATED ONLY** | `spike_hook.py L53-85` parses stdin JSON (`transcriptPath`), hashes last `USER_EXPLICIT` turn. | Does **NOT** extract raw prompt text to pass into `TheCommandmentRouterV4` or `TheCommandmentDRRRouter`. |
| **3. Skill Discovery & Indexing** | **STATIC / MANUAL** | `commandment_phase1/build_inventory.py` generates static JSON (`97` entries / `95` IDs). Meta indexes v4 (`17.87`w) / v5 (`50.83`w) offline. | Not dynamically refreshed on skill install/uninstall; `profiles.json` retains `2` duplicate plugin entries. |
| **4. Routing & Activation** | **IMPLEMENTED IN ISOLATION ONLY** | `the_commandment_router_v4.py` (baseline), `the_commandment_router_v5.py` (frozen E6), `drr_router.py` (`B0–B2-B`, preferred `B2-A`), `r1_r2_isolated_research.py` (`R1/R2` synthetic only). | Never imported by `spike_hook.py`; zero end-to-end production adapter exists (`PreInvocation` JSON -> Router -> `injectSteps`). |
| **5. Shortlist Generation** | **IMPLEMENTED IN ISOLATION ONLY** | Emits `{"decision", "top8", "effective_score", "gate_active", "reason"}` (`[:8]`). | Advisory JSON dict only; never persisted into agent runtime or trimmed for token efficiency. |
| **6. Antigravity Consumption** | **MISSING** | Only tested via `spike_hook.py` Probe B (`ephemeralMessage` / `systemMessage` verification tokens). | Native Antigravity `<skills>` list remains visible to LLM regardless of router output (`PreToolUse` returns unconditional `allow`). |
| **7. Downstream Task Execution** | **UNMEASURED** | Zero end-to-end coding benchmarks executed with live Commandment routing vs No-Skills / Native / Expert arms. | Proposed `ERTR-07` protocol exists on paper only (`DEFERRED`). |

---

## 2. Three Architectural Diagrams (Do Not Conflate)

### 2.1 Diagram A — Original Intended Architecture (`THE_COMMANDMENT_PROJECT_CONTEXT.md`)
```
[User Prompt]
     |
     v
[Antigravity PreInvocation Hook (.agents/hooks.json)] --(timeout / fail-open)--> [Empty [] / Base LLM]
     |
     v
[Fast Local Router (<50 ms, stdlib)]
  +--> Stage 1: Abstention Gate (BM25 threshold / consensus / rules) --(closed)--> [[]]
  +--> Stage 2: Meta + Full BM25 + Canonical RRF (k=60, <=8 skills)
     |
     v
[Minimal Shortlist Injected / Distractors Filtered] --> [Antigravity Execution & Task Completion]
```

### 2.2 Diagram B — Current Implemented System on Disk Today (Disconnected Layers)
```
LIVE AGENT PATH (Production Antigravity):
[User Prompt] ---> [Native Antigravity <skills> Progressive Disclosure] ---> [Base LLM + read_file(SKILL.md)]
                         ^
                         | (DISABLED: enabled = false)
[.agents/hooks.json] --> [phase0_spike/spike_hook.py] (Probe B/C telemetry ONLY; NO router imported!)

OFFLINE RESEARCH / EVALUATION ISLANDS (Disconnected from Live Hook):
[commandment_phase1/build_inventory.py] --> [profiles.json (97) / v4_meta (95)]
                                                  |
    +---------------------+-----------------------+-----------------------+
    v                     v                                               v
[Router v4 (Frozen)]  [Router v5 Track A (Frozen E6)]            [DRR B0..B2-B (B2-A Best Hist)]
(Failed Conf v4 85%)  (9.87% FPR, AUTH-07 Blocked)               (Dev Pool Only; Fresh N=400 Blocked)

ISOLATED PREFLIGHT & SYNTHETIC PROTOTYPES (No Corpus Access):
[route6_math_engine] (Milestone 1 only)  |  [trusted_eval_preflight.py]  |  [r1_r2_isolated_research.py]
```

### 2.3 Diagram C — Proposed Staged Research Architecture (`R1`–`R7`, Provisional & Unapproved)
```
[Validated Canonical 95-ID Corpus (R1)] + [Tool-DE Faceted Schema + Anti-Terms (R3, Future)]
     |
     v
[Frozen Raw-Q0 / Independently Calibrated R6 Gate] --(Hard Ext Provider / Ineligible)--> [ABSTAIN []]
     | (Open)
     v
[Pre-Saturation BM25F (R2)] + [LER Aspects (R4, Future)] --> [Exact Integer Observed-Max Fusion]
     |
     v
[Submodular Rule-Locked xQuAD Shortlist (R5, Future)] --> Canonical Top-8 Eval / Operational Trim (R7 Execution)
```
