# Antigravity Integration Feasibility Report (`P2` Discovery)

**Document Identifier:** `commandment_master/sprint_01/ANTIGRAVITY_INTEGRATION_FEASIBILITY_REPORT.md`  
**Sprint:** Accelerated Engineering Sprint 01 (`2026-12-12`)  
**Mode:** Read-only local + authoritative documentation inspection (zero `.agents/hooks.json` edits or live hook activation).

---

## 1. Inspected Platform Baseline (`VERIFIED`)

| Surface | Verified Artifact / Version | Authority Source |
| :--- | :--- | :--- |
| **Installed Desktop App** | Antigravity **`44.9.1`** (`C:\Users\jithu\AppData\Local\Programs\antigravity\Antigravity.exe` + `version` file) | Inspected directly on disk |
| **Antigravity CLI (`agy`)** | Binary not registered on shell `PATH` in this workspace session (`CLI` configured via `~/.gemini/antigravity-cli/settings.json`) | `agy --version` check; `antigravity_guide/references/cli.md#L42` |
| **Official Built-in Customization Docs** | `hooks.md` (`L1-429`), `skills.md` (`L1-70`), `plugins.md` (`L1-112`), `json_configs.md` (`L1-118`), `rules.md` (`L1-40`), `agy-customizations/SKILL.md` (`L1-109`), `sdk.md` (`L1-94`) | Local built-in skill docs (`antigravity.google/docs/*` web search consistent) |
| **Phase 0 Spike Implementation** | `.agents/hooks.json` (`14928F5D...`, `"enabled": false`) + `phase0_spike/spike_hook.py`, `spike_hook.js`, `test_fail_open.py`, `benchmark_results.json`, `fail_open_results.json` | Verified in workspace |

---

## 2. Documented Capabilities vs. Observed Behavior vs. Gaps

### 2.1 Hook Events & Synchronous Process Contract
- **Documented (`hooks.md#L69-107, L127-140, L426-429`):**
  - Supports 6 lifecycle events: `SessionStart`, `PreInvocation`, `PostInvocation`, `PreToolUse`, `PostToolUse`, `Stop`.
  - **Handler Transport Limit:** **ONLY `type: "command"` is supported** (`hooks.md#L428`: *"no HTTP or prompt hooks yet"*); handlers run **synchronously** (`cmd /c` on Windows, `sh -c` on Unix, working dir = folder containing `hooks.json`).
  - Stdin receives camelCase JSON (`conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath`, `modelName`, `lastUserInput`, `hookEventName`, `cwd`, plus event fields); stdout emits JSON.
- **Observed Behavior (`phase0_spike/` + Host Shell Probe):**
  - Phase 0 confirmed stdin/stdout JSON contract and fail-open behavior on `PreInvocation` vs **fail-closed unmarshal behavior on `PreToolUse`** (`fail_open_results.json#L30`).
  - **`python_e2e_rec` warm `p95 = 406.793 ms`**, `node_e2e_rec p95 = 193.505 ms`, `python_startup warm p95 = 105.291 ms` (`benchmark_results.json`).
  - **New Decisive Empirical Check (`P0-F05` Test):** Measuring bare Windows **`cmd /c echo {}`** (`N=24` warm runs, zero Python/Node/router work) gave `cold = 33.497 ms`, `warm p50 = 28.962 ms`, **`p95 = 46.263 ms`**, `max = 51.819 ms`!
  - **Architectural Consequence:** On Windows with `type: "command"` hooks spawning `cmd /c` synchronously per turn, **even a zero-millisecond persistent daemon leaves `< 4 ms` of margin below `50.0 ms`** before client executable startup, IPC pipe latency, JSON parsing, or `DRR B2-A` (`3.1305 ms`).

### 2.2 Skill Discovery, Progressive Disclosure, & Static Filtering
- **Documented (`agy-customizations/SKILL.md#L39-98`, `skills.md#L1-61`, `json_configs.md#L1-118`, `plugins.md#L86-112`):**
  - Antigravity scans workspace ancestor `.agents/` / `.agents/skills.json`, `~/.gemini/config/`, built-in skills, and plugins (`plugin.json` + `config.json`).
  - **Progressive Disclosure:** At startup/turn assembly, **only skill `name` and `description`** are injected into planner context; full `SKILL.md` is loaded on demand.
  - Static filtering (`include_only`, `exclude` in `skills.json`/`plugins.json`, `"enabled": false` in `config.json`) operates at **discovery/configuration load time**, not dynamically per user prompt (`json_configs.md#L76-85`).

### 2.3 Dynamic Per-Turn Context Injection vs. Exposure Control
- **Documented `PreInvocation` Output (`hooks.md#L312-349`):**
  - Supported keys: `injectSteps` (`systemMessage`, `userMessage`, `errorMessage`, deprecated `ephemeralMessage`) and `terminationBehavior` (`"terminate"` or `""`).
  - **Zero documented `PreInvocation` output fields filter, hide, or mask installed `<skills>` cards for a single turn.**
  - **Context Bloat Hazard (`antigravity.google` live search + `hooks.md#L330`):** Documented `systemMessage` steps **persist in conversation history across turns**, risking trajectory bloat if emitted redundantly every turn.
- **`PreToolUse` Read Gating (`hooks.md#L183-240`):**
  - Supports `"decision": "allow" | "deny" | "ask" | "force_ask"` and `"overwrite"`. Can match `read_file|view_file` (`spike_hook.py#L149-170`) and deny unapproved `SKILL.md` file reads mid-turn—**only after** skill descriptions have already been exposed in planner context, and subject to `PreToolUse` unmarshal fail-closed risk.
- **Alternative Invocation Surfaces (`sdk.md#L1-94`, `plugins.md`):**
  - Plugins support stdio `mcp_config.json` servers (long-lived processes, but expose agent-called tools—not pre-invocation planner interception).
  - Antigravity Python SDK (`google-antigravity` PyPI package using a bundled runtime binary) exposes `LocalAgentConfig` & `CapabilitiesConfig`—whether external SDK leasing enables curated skill lists per task is **`UNVERIFIED`**.

---

## 3. Epistemic Classification Matrix (`P0-F07` Compliant)

| Claim / Capability | Epistemic Status | Evidence Basis |
| :--- | :---: | :--- |
| Hooks run synchronously via `cmd /c` on Windows with JSON stdin/stdout | **`VERIFIED` (Documented)** | `agy-customizations/docs/hooks.md#L127-147, L428-429` |
| `bare cmd /c` overhead on Windows already consumes `~46.3 ms` P95 | **`VERIFIED` (Measured)** | Isolated local Windows timing (`24` warm calls, `p95 = 46.263 ms`) |
| Per-turn `python.exe` CLI hook breaks `50 ms` (`406.793 ms` P95) | **`VERIFIED` (Measured)** | `phase0_spike/benchmark_results.json#L98` |
| Documented `PreInvocation` JSON contract has NO `<skills>` filter key | **`VERIFIED` (Documented)** | `hooks.md#L312-349` |
| Undocumented host flags / extension internals / SDK skill-filtering capabilities | **`UNVERIFIED`** | Neither tested nor proven impossible without `P2` probe / SDK inspection |
| Persistent daemon solves `< 50 ms` Windows hook latency | **`REFUTED ASSUMPTION`** *(for `cmd /c` hooks)* / **`UNVERIFIED`** *(for HTTP/SDK/POSIX)* | `cmd /c p95 = 46.263 ms` precedes client/IPC/router cost |
| `PreInvocation` `systemMessage` alone prevents native `<skills>` bypass | **`UNVERIFIED` (Hypothesis)** | Must be tested in `ISOLATED_INTEGRATION_EXPERIMENT_SPEC.md` |

---

## 4. Technical Plausibility Verdict

1. **Strict Zero-Exposure Lexical Firewall via `hooks.json` `PreInvocation` Alone:** **NOT plausible under current documented `hooks.md` schemas**, because no hook output field removes unselected skill descriptions from progressive disclosure context, and **on Windows `cmd /c` command-hook spawning (`46.263 ms` P95) structurally leaves insufficient budget for `< 50.0 ms` e2e hook turnaround**.
2. **Revised Architectural Viability Options (`Require P2 Experiment + Human Direction`):**
   - **Path A (Hybrid Advisory + `PreToolUse` Guardrail):** Feasible *functionally* via `PreInvocation` (`systemMessage` delta-only injection) + strict fail-safe `PreToolUse` (`read_file`), IF the P2 micro-experiment shows native bypass drops sharply and either POSIX/non-`cmd /c` transport meets `< 50.0 ms` e2e or latency SLAs separate engine latency from Windows shell hooks.
   - **Path B (SDK / Plugin Runtime Surface):** Test whether `google-antigravity` SDK or HTTP/extension hooks (when shipped) bypass `cmd /c` and allow per-session curated `skills.json` / `LocalAgentConfig` scoping.
