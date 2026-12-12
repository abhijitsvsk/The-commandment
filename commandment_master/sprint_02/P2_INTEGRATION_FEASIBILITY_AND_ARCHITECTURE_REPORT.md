# Workstream A (`P2-LIVE-01`) — Integration Feasibility & Architecture Report

**Scope:** Disposable-sandbox Antigravity integration experiments, platform interface verification, and reproducible Windows latency characterization (`run_p2_isolated_benchmarks.py`, `test_p2_live_isolation.py`, `p2_latency_raw_observations.json`).

---

## 1. Platform & Environment Boundaries (Observed vs. Blocked)

Inspection of the local workstation without modifying global configuration or installing packages established:

| Capability / Component | Observed Status | Evidence / Impact |
|---|---|---|
| Antigravity Desktop (`C:\Users\jithu\AppData\Local\Programs\antigravity\version`) | Installed (`44.9.1`) | `Antigravity.exe`, `resources/bin/language_server.exe`, `app.asar` present. Loads user `~/.gemini/config/` globally, preventing safe isolated live-GUI automation without risking global workspace state. |
| Antigravity CLI (`agy`) | **Absent** | No `agy` executable or `bin/antigravity.cmd` found in installation folder. Automated isolated headless LLM turns (`agy -p`) cannot execute on this host (**BLOCKED / UNVERIFIED**). |
| Hook Execution Contract (`agy-customizations/docs/hooks.md`) | **Verified (Docs)** | Supports `PreInvocation` (`injectSteps`, `terminationBehavior`) and `PreToolUse` (`allow`/`deny`) via Windows `cmd /c <command>`. No HTTP/prompt hook type; no dynamic `<skills>` list pruning field exists. |
| Antigravity Python SDK (`google.antigravity`) | **Not Installed** | Checked `anaconda3/python.exe` and `Python314/python.exe`; module absent, and package installation is prohibited (**BLOCKED / UNVERIFIED** for `LocalAgentConfig` live testing). |
| Windows Hook Process Runtime (`cmd /c`, Python 3.14, Node.js, TCP loopback) | **Testable & Executed** | Tested inside `tempfile.TemporaryDirectory()` sandboxes cleanly with zero impact on production `.agents/hooks.json`. |

---

## 2. A1 & A2 — Disposable Workspace Isolation and `P2-C1`–`P2-C7` Execution

- **A1 Sandbox Isolation (`run_p2_isolated_benchmarks.py` & `test_p2_live_isolation.py`):**
  - Production `.agents/hooks.json` stayed byte-identical (`SHA-256: 14928F5D5965299C5C78E879A97AECD61AFDFA04CB9906F0EC9A14D52EE8CCAE`, `enabled: false`) before and after all runs.
  - Ephemeral temporary directories (`tempfile.TemporaryDirectory`) were created and automatically deleted (`sandbox_created_and_removed: true`).
  - Outside-`.agents/` managed storage (`.commandment/managed_skills/synth-pdf-ops/SKILL.md`) stayed completely invisible to `.agents/` directory scans (`native_agents_discovered: ["synth-native-unmanaged"]`, `commandment_managed_outside_agents: ["synth-pdf-ops"]`).
- **A2 `P2-C1`–`P2-C7` Test Execution (`WORKSTREAM_A_ISOLATION_TEST_EVIDENCE.txt`):**
  - `test_p2_live_isolation.py`: **`2/2 OK` (`0.857s`, exit code `0`)**, exercising real Windows `cmd /c python` subprocess hook execution inside a temporary sandbox for:
    - `P2-C2`: Selected managed-skill `SKILL.md` body injection via `injectSteps` / `systemMessage` containing synthetic marker `CANARY-PDF-2026`.
    - `P2-C3` / `P2-C5`: `PreToolUse` `deny` interception when accessing an unselected native skill path.
    - `P2-C4`: Clean abstention emitting `{}` with zero managed skill leakage.
    - `P2-C7`: Malformed JSON input returning `{}` exit `0` fail-open, and bounded subprocess `TimeoutExpired` handling.
- **Consumption Semantics Boundary:** Subprocess `injectSteps` delivery proves **hook output / delivery formatting** at the adapter-to-host boundary. Because headless `agy` LLM execution is unavailable here, **planner attention / actual LLM skill utilization** inside a live model turn remains **UNVERIFIED / BLOCKED** on this workstation.

---

## 3. A3 — Integration Architecture Investigation

### Architecture A: Native Hook-Based Selected-Instruction Injection
- **Status:** Tested at adapter & subprocess hook boundary; live host LLM turn behavior **UNVERIFIED**.
- **Critical Limitation:** Because Antigravity has no dynamic `<skills>` registry-filtering field in `PreInvocation` (`hooks.md`), native skills stored under `.agents/skills/` continue to appear in native skill metadata discovery. `PreToolUse` can block explicit `read_file` calls, but cannot revoke already-injected prompt-level skill descriptions without relocating managed skills outside native discovery paths.

### Architecture B: SDK / `LocalAgentConfig`
- **Status:** **BLOCKED / UNVERIFIED** — `google.antigravity` SDK is not installed in either Python interpreter (`anaconda3` or `Python314`), and installing dependencies is prohibited under Sprint 02 boundaries. Cannot be tested empirically until SDK packages exist in an authorized environment.

### Architecture C: Commandment-Managed Skill Library (Outside `.agents/`) + Native Delivery Interface
- **Status:** **Strongest feasible architecture** for filesystem/hook isolation; partial empirical verification (`P2` hook runtime & `.agents/` discovery separation **VERIFIED**; live host LLM turn delivery/fallback **UNVERIFIED / BLOCKED**).
- **Six Required Investigation Questions:**
  1. **Can native discovery be avoided for managed skills?** **VERIFIED (filesystem contract):** Storing managed skills under `.commandment/managed_skills/` keeps `.agents/` discovery globs completely blind to them.
  2. **Can selected instructions reach the planner reliably?** **Partially verified:** `cmd /c python` `PreInvocation` cleanly emits valid `{"injectSteps": [{"systemMessage": ...}]}` payload containing full managed `SKILL.md` contents (`P2-C2`); live LLM acceptance of `systemMessage` by Antigravity 44.9.1 remains **UNVERIFIED** without `agy` CLI.
  3. **Do unselected managed skills remain undisclosed?** **VERIFIED** at discovery/injection layers — unselected `.commandment/managed_skills/` paths never enter `.agents/` scans or `injectSteps`.
  4. **Does abstention avoid unnecessary exposure?** **VERIFIED** — abstention returns `{}` with zero injected content (`P2-C4`).
  5. **Does native host fallback remain available?** **Partially verified:** Fail-open `{}` on timeout/error leaves native unmanaged `.agents/skills/` operational (`unmanaged-helper` remained natively discoverable in sandbox tests).
  6. **Do existing unmanaged skills interfere?** **YES (Architectural Risk):** Any skill left inside `.agents/skills/` or `~/.gemini/` bypasses Commandment management during native discovery unless also guarded via `PreToolUse` or migrated into managed storage.

---

## 4. A4 — Reproducible Latency Measurements (`p2_latency_raw_observations.json`)

**Environment & Schedule:**
- OS: `Windows-11-10.0.26300-SP0` | Hook Python: `Python314\python.exe` | Timer: `time.perf_counter_ns` | Percentile rule: `nearest_rank ceil(p * N) - 1`.
- Subprocess runs: `10` warmup + `100` timed warm iterations (complete end-to-end invocations; never summed from parts).
- In-process / persistent warm IPC runs: `20` warmup + `500` timed iterations.
- **Note:** All figures represent hook / runtime overhead only; LLM/host reasoning latency is excluded.

| Benchmark Configuration | `N` (Warm) | Cold (ms) | Min (ms) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | Mean (ms) | `< 50 ms` P95? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `bare_cmd_c_echo` | 100 | 70.2650 | 22.3528 | 27.7850 | **40.2939** | 131.7536 | 185.0222 | 31.9875 | Yes (bare shell) |
| `direct_python_startup` | 100 | 39.1622 | 26.4104 | 32.4258 | **48.8080** | 110.0854 | 149.8108 | 36.4387 | Marginal (no code) |
| `direct_python_hook_arch_a` | 100 | 62.2951 | 39.5725 | 50.6357 | **105.2953** | 180.3732 | 192.5382 | 58.9797 | No |
| `complete_cmd_python_hook_arch_a` | 100 | 106.9434 | 68.4250 | 84.1562 | **165.5094** | 278.0147 | 540.6393 | 100.3250 | No |
| `complete_cmd_python_hook_arch_c_delivery` | 100 | 159.3769 | 68.8822 | 86.6911 | **172.4917** | 312.0086 | 319.1139 | 102.4725 | No |
| `complete_cmd_python_ipc_client_to_daemon` | 100 | 192.9265 | 74.1330 | 84.4385 | **151.3598** | 296.8626 | 335.6669 | 95.7397 | No |
| `complete_cmd_node_hook` | 100 | 102.0044 | 70.5480 | 98.4814 | **195.1051** | 352.2285 | 381.1826 | 116.7387 | No |
| `persistent_tcp_loopback_ipc_warm_client` | 500 | 4.5548 | 0.3839 | 0.8428 | **16.6491** | 24.4588 | 26.7761 | 6.2010 | Yes (persistent client) |
| `in_process_p2_adapter_only` | 500 | 0.0734 | 0.0108 | 0.0117 | **0.0282** | 0.0446 | 0.2355 | 0.0153 | Yes (in-process logic) |

**Key Empirical Finding:** A persistent Python daemon reachable over loopback TCP (`P50 = 0.84 ms`, `P95 = 16.65 ms`) does **not** achieve sub-50 ms integration if invoked via `cmd /c python` (`P50 = 84.44 ms`, `P95 = 151.36 ms`), because `cmd /c` plus per-invocation Python interpreter startup dominates the wall time. Neither bare `cmd /c` (`P95 = 40.29 ms`) nor Windows loopback IPC (`P95 = 16.65 ms`) proves Windows impossibility; rather, avoiding per-turn `cmd /c <script-interpreter>` spawn is the engineering bottleneck if Antigravity enforces end-to-end hook latency under 50 ms.

---

## 5. A5 — Feasibility Classification & Strongest Recommendation

| Architecture | Classification | Scope Notes |
|---|---|---|
| **Architecture A** (Native hook injection only) | **Advisory behavior only** (under native discovery) / **Selected-instruction delivery demonstrated** (subprocess contract) | Does not hide unselected `.agents/skills/` descriptions; `PreToolUse` guards `read_file` only. |
| **Architecture B** (SDK / `LocalAgentConfig`) | **Insufficient evidence** (`BLOCKED / UNVERIFIED`) | `google.antigravity` package not installed; prohibited from installing dependencies in Sprint 02. |
| **Architecture C** (Commandment-managed external library + delivery hook) | **Selected-instruction delivery demonstrated** (hook & filesystem isolation verified; live host LLM turn & enforced exposure end-to-end **Insufficient evidence** until tested against a live Antigravity runtime) | Strongest feasible local-first architecture for true non-disclosure of managed skills without undocumented core modifications. |

**Recommendation:** Advance **Architecture C** for P2 live runtime verification once a headless/isolated Antigravity invocation path or SDK workspace is available, paired with a latency engineering check for non-`cmd /c`-script invocation (or verified `cmd /c` native C/compiled minimal IPC forwarder evaluated strictly within stdlib/host constraints).
