# Sprint 02 — Engineering Results & Remaining Blockers

**Workstreams:** `P2-LIVE-01` (Workstream A) & `P5-LAUNCHER-01` (Workstream B)  
**Test Totals:** Workstream A Isolation (`2/2 OK`, `0.857s`) + Sprint 01 Harness (`7/7 OK`, `0.003s`) + Workstream B Adversarial (`11/11 OK`, `0.604s`) — all exit code `0`.

---

## 1. Concise Engineering Results

1. **Preflight & Statistical Discipline Restored:** Sprint 01 manifest verified (`11/11`); prior small-sample `cmd /c` measurements properly reframed as a bottleneck indicator rather than proof of impossibility; strict rule against summing component P95 values enforced by measuring every candidate pipeline end-to-end (`N=100` warm subprocesses; `N=500` warm TCP/in-process).
2. **Windows Hook Latency Measured Empirically (`p2_latency_raw_observations.json`):**
   - `bare_cmd_c_echo`: `P50 = 27.79 ms`, `P95 = 40.29 ms`.
   - `persistent_tcp_loopback_ipc_warm_client`: `P50 = 0.84 ms`, `P95 = 16.65 ms`.
   - Every `cmd /c`-wrapped Python or Node.js hook (`complete_cmd_python_hook_arch_a`: `P95 = 165.51 ms`; `arch_c_delivery`: `P95 = 172.49 ms`; `cmd /c python` IPC client -> daemon: `P95 = 151.36 ms`; `cmd /c node`: `P95 = 195.11 ms`) exceeded 50 ms P95 because of per-invocation shell + interpreter startup cost, proving a daemon behind `cmd /c python` does not fix startup latency.
3. **Architecture Feasibility Verdict:**
   - **Architecture C** (Commandment-managed skill library outside `.agents/` + native `PreInvocation` `systemMessage` delivery) demonstrated non-disclosure of managed skills in `.agents/` scans (`P2` isolation checks) and selected-skill injection in real Windows subprocess hooks (`P2-C2`, `P2-C4`, `P2-C7`), making it the **strongest feasible local-first architecture**, though live host LLM planner acceptance/utilization remains **UNVERIFIED / BLOCKED** without headless `agy`.
   - **Architecture B** (`google.antigravity` SDK) remains **BLOCKED / UNVERIFIED** (SDK not installed; dependency installation prohibited).
4. **Hardened Evaluation Launcher Complete (`governed_eval_launcher.py`):**
   - Closed `PREF-01` through `PREF-05` in pure Python stdlib using `SQLitePermissionLedger` (`BEGIN EXCLUSIVE`), `strict_json_loads`, deeply immutable `ExecutableDatasetSnapshot`, external HMAC governance root verification, canonical schema/quota/role validation, and historical screening hash binding.
   - Passed `11/11` adversarial tests covering forgery, mutation, replay, 8-thread concurrency races, JSON duplication/non-finite floats, screening omission, legacy bypasses, and synthetic-to-real escalation.

---

## 2. Active Blockers

1. **Missing `agy` Headless CLI & Isolated Live Host Profile (`P2` Live LLM Turn Block):** Antigravity 44.9.1 desktop exists, but `agy` CLI is absent and desktop `Antigravity.exe` reads shared global `~/.gemini/config/`. End-to-end live planner utilization/bypass tests (`P2-C1`–`C8` inside a live model turn) remain blocked until an isolated profile or supported CLI/SDK test harness is provisioned.
2. **Windows `cmd /c` + Script Interpreter Spawn Latency (> 50 ms P95):** Tested scripted `cmd /c` hooks measure `151–195 ms` P95. Satisfying `< 50 ms` P95 end-to-end hook latency under `cmd /c` will require eliminating per-turn script interpreter startup (e.g., compiled host client / alternative supported non-`cmd /c` invocation path).
3. **`google-antigravity` SDK Absent:** Blocks empirical evaluation of Architecture B (`LocalAgentConfig`).
4. **Pending Human Governance & Dataset Execution:** Real external signing keys, formal `screening` vs. `waiver` policy decision, and `TRACK_B_DEV_V1` dataset authoring/annotation remain intentionally deferred pending human approval.

---

## 3. Recommended Next Implementation Tasks

1. **Human Review of Sprint 02 Evidence:** Review `p2_latency_raw_observations.json`, Architecture C verdict, and `governed_eval_launcher.py`.
2. **Authorized P2 Isolated Host Test Profile (if desktop automation / SDK env is desired):** Establish an isolated Antigravity user profile / CLI or `google-antigravity` SDK test environment to verify live planner utilization (`read_file` vs. prompt adherence) for Architectures B and C.
3. **P5 Human Governance Provisioning:** Generate real external trust-root keys and complete `TRACK_B_DEV_V1` authoring outside repository boundaries under the new `governed_eval_launcher.py` enforcement path.
