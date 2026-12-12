# Workstream B — Actual Antigravity Host Feasibility & Individual-Observation Latency Report

**Host Inspected:** Installed Antigravity Desktop `44.9.1` (`resources/app.asar` package version `2.35.1`)  
**Latency Observations File:** [sprint_03_latency_observations.json](file:///D:/Z_shared/Gravity%20needs/decide/commandment_master/sprint_03/sprint_03_latency_observations.json) (`individual_observations_preserved: true`)  
**Benchmark Script:** [benchmark_sprint_03.py](file:///D:/Z_shared/Gravity%20needs/decide/commandment_master/sprint_03/benchmark_sprint_03.py)

---

## 1. Host Profile Isolation Investigation & Hard Blocker Proof

Direct read-only inspection of the installed Antigravity distribution established that **isolated live host testing cannot be safely guaranteed on this desktop profile without external human provisioning**:

1. **Desktop App Hardcodes `os.homedir()/.gemini` (`resources/app.asar` `dist/paths.js`, `dist/main.js`):**
   - In `dist/paths.js`, `getAppDataDir()` resolves `path.join(os.homedir(), '.gemini', getAppDataDirName())` and `getSettingsPbPath()` resolves `path.join(os.homedir(), '.gemini', 'config', 'config.json')`.
   - `dist/main.js` contains `0` occurrences of `--user-data-dir`, `--gemini_dir`, `geminiDir`, `app_data_dir`, `--profile`, `--headless`, or `.gemini`; only `dist/browserEngine/browserEngine.js` passes `--user-data-dir` to Chromium for browser subagents. Therefore generic Electron/VS Code `--user-data-dir` or `--profile` flags do **not** isolate global `~/.gemini/config/skills/`, plugins, or hooks read by the Antigravity Desktop agent runtime.
2. **Backend Language Server vs. CLI/SDK Availability:**
   - `resources\bin\language_server.exe --help` documents `-gemini_dir=".gemini"`, `-config_dir="config"`, `-app_data_dir="antigravity-ide"`, and `-headless=false`.
   - However, standalone headless Antigravity CLI (`agy`, `%LOCALAPPDATA%\agy\bin`) is **not installed**, `%USERPROFILE%\.gemini\antigravity-cli` is absent, and the `google-antigravity` Python SDK (`https://github.com/google-antigravity/antigravity-sdk-python`) is **not installed** (dependency installation is prohibited during Sprint 03).
3. **Stop Decision Triggered:** Per Sprint 03 authorization rules, live Antigravity Desktop host testing was **stopped** before risking global user `~/.gemini/` state. Existing prototype integration (`MockAntigravityHost`) remains strictly classified as offline synthetic verification.

---

## 2. Exact Human-Assisted Isolation Setup Instructions

To run the planned decisive host experiment (`native discovery baseline`, `selected delivery`, `unselected distractors`, `managed external storage`, `abstention`, `native bypass`, `host recovery`) cleanly later, a human operator should prepare **one** of these isolated environments:

1. **Option 1 (Preferred — Dedicated OS Account / Windows Sandbox / Clean VM):**
   - Create a separate disposable OS user account (so `os.homedir()` / `%USERPROFILE%` points to an isolated home directory) or Windows Sandbox VM with clean `~/.gemini/` containing zero user/global skills or plugins.
   - Stage only synthetic skills in sandbox `<workspace>/.agents/skills/` (baseline) vs. `<workspace>/.commandment/managed_skills/` (Architecture C test) and workspace `.agents/hooks.json` in an isolated repo copy.
2. **Option 2 (Approved Antigravity CLI `agy` Provisioning):**
   - Follow official installation (`https://antigravity.google/docs/cli/reference.md`) in an isolated user profile, authenticate using a dedicated test credential, and configure `~/.gemini/antigravity-cli/settings.json` strictly inside that isolated home directory for headless `agy -p "..."` runs.
3. **Option 3 (Approved Python SDK Environment):**
   - Provision a virtual environment in an isolated workspace and install the official `google-antigravity` SDK (`antigravity_guide/references/sdk.md`) to test `LocalAgentConfig` programmatic leasing and tool exposure directly without workspace hook spawns.

---

## 3. Individual-Observation Latency & Per-Turn Startup Alternatives

**Environment & Schedule (`sprint_03_latency_observations.json`):**
- Platform: `Windows-11-10.0.26300-SP0` (`AMD64`, `Intel64 Family 6 Model 170 Stepping 4, GenuineIntel`)
- Python: `3.14.2` (`C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe`) | Node: `C:\Program Files\nodejs\node.EXE`
- Timer: `time.perf_counter_ns` | Percentile rule: `nearest_rank ceil(p * N) - 1`
- Schedule: `20` warmup + `500` timed iterations for in-process / persistent loopback TCP; `10` warmup + `100` timed iterations for subprocess tests. Every individual warmup time, timed observation, and exit code (`0` non-zero exits across all runs) is stored inside `sprint_03_latency_observations.json`. LLM inference latency is excluded.

| Benchmark Configuration | Timed `N` | Failed Exits | Cold 1st (ms) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `< 50 ms` P95? |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `prototype_in_process_warm_l3_to_l5` | 500 | 0 | 2.7178 | 1.8485 | **3.4972** | 4.8076 | 18.1040 | **Yes** |
| `persistent_loopback_tcp_daemon_client` | 500 | 0 | 10.6442 | 3.2355 | **25.4908** | 32.3197 | 79.7409 | **Yes** |
| `direct_python_default_startup` | 100 | 0 | 63.5417 | 36.9395 | **51.1026** | 197.2293 | 205.5719 | No (marginal) |
| `direct_python_dash_S_startup` | 100 | 0 | 53.9492 | 43.7039 | **188.6571** | 231.2027 | 240.2845 | No |
| `direct_python_dash_S_hook` | 100 | 0 | 70.3533 | 49.6151 | **150.7402** | 222.3590 | 283.1946 | No |
| `cmd_c_python_dash_S_hook` | 100 | 0 | 187.6609 | 68.2726 | **235.5160** | 282.6134 | 349.8641 | No |
| `cmd_c_node_hook` | 100 | 0 | 173.1151 | 83.6219 | **242.6950** | 340.3173 | 410.3991 | No |

### Key Conclusions on Startup Alternatives
1. Core prototype L1–L5 logic itself (`prototype_in_process_warm_l3_to_l5`) executes at `P50 = 1.85 ms`, **`P95 = 3.50 ms`**.
2. A warm persistent local TCP daemon (`persistent_loopback_tcp_daemon_client`) stays comfortably below 50 ms (`P50 = 3.24 ms`, **`P95 = 25.49 ms`**) if Antigravity calls a persistent SDK / HTTP / IPC endpoint directly without per-turn `cmd /c` spawning.
3. Skipping `site.py` (`python -B -S`) under per-turn Windows process creation does **not** achieve `< 50 ms` P95 (`direct_python_dash_S_hook` `P95 = 150.74 ms`; `cmd_c_python_dash_S_hook` `P95 = 235.52 ms`; `cmd_c_node_hook` `P95 = 242.70 ms`). Without a host-supported non-spawning integration interface (SDK/HTTP hook), per-turn Windows script hooks cannot reliably satisfy `< 50 ms` P95.
