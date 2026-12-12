# ANTIGRAVITY INTEGRATION AUDIT

**Audit Scope:** Verification of actual runtime coupling between Commandment artifacts and Google Antigravity IDE (`[VERIFIED]` on disk; zero live hook activation or `.agents/hooks.json` modification performed).

---

## 1. Point-by-Point Integration Audit Findings

| Integration Question | Verified Determination | Exact Source & Artifact Evidence (`[VERIFIED]`) |
|---|---|---|
| **1. Is skill selection actually enforced?** | **NO (`[VERIFIED]`)** | `.agents/hooks.json` (`14928F5D...`, `L3`) sets `"enabled": false`. Even inside `phase0_spike/spike_hook.py` (`L149-170`), `PreToolUse` unconditionally returns `{"decision": "allow"}` — it logs `Path` and `IsSkillFile` telemetry without ever blocking non-shortlisted skills. |
| **2. Do unselected skills remain discoverable?** | **YES (`[VERIFIED]`)** | Antigravity IDE natively injects `<skills>` metadata frontmatter (`Available skills:` list) directly into planner context independent of any disabled Commandment hook. No mechanism prunes or masks non-selected skills from native discovery. |
| **3. Is routing output advisory or operational?** | **ADVISORY ONLY (and currently unwired) (`[VERIFIED]`)** | `the_commandment_router_v4.py` (`L418-424`) and `drr_router.py` (`L155-161`) emit a Python `dict` (`{"decision", "top8", ...}`). `spike_hook.py` (`L90-147`) only supports hardcoded `injectSteps` (`ephemeralMessage` / `systemMessage` text hints) and **does not import any Commandment router**. |
| **4. Can native Antigravity skill discovery bypass the router?** | **YES (`[VERIFIED]`)** | Completely. With hooks disabled, Antigravity routes 100% via native discovery; even with an active `PreInvocation` `ephemeralMessage` hint, the base model can still ignore the hint or `read_file` any installed skill on disk (`skillsbench` `skill-invocation-surfaces.md`). |
| **5. Are hooks implemented and currently disabled?** | **PARTIALLY IMPLEMENTED (spike only) & DISABLED (`[VERIFIED]`)** | `.agents/hooks.json` (`L2-35`) configures `phase0-spike-hook` pointing to `phase0_spike/spike_hook.py`, explicitly set to **`"enabled": false`**. Zero production router hook script exists (`commandment_phase2` has zero hook adapter code). |
| **6. Are selected skill instructions actually loaded?** | **UNVERIFIED / UNMEASURED (`[VERIFIED]` gap)** | Antigravity loads `SKILL.md` only when the agent decides to invoke `read_file`. Commandment's offline routers only output skill ID strings (`top8`); whether an injected hint causes the live model to `read_file` selected skills is **unmeasured**. |
| **7. Does execution telemetry exist?** | **PHASE 0 SPIKE LOGGING ONLY (`[VERIFIED]`)** | `phase0_spike/spike_hook.py` logs privacy-hashed event JSON lines (`diagnostics.log`, gitignored). No telemetry correlates router outputs with Antigravity tool calls or task success. |
| **8. Has downstream task effectiveness been measured?** | **NO (`[VERIFIED]`)** | Zero controlled task-completion benchmarks compare No-Skills vs Native Antigravity vs Commandment vs Expert-Selected skills (`ERTR-07` remains `DEFERRED`). |

---

## 2. Critical Architectural Mismatch Discovered in Phase 0 Benchmarks (`[VERIFIED]`)

Inspection of [phase0_spike/benchmark_results.json](file:///d:/Z_shared/Gravity%20needs/decide/phase0_spike/benchmark_results.json) (`L2-125`) and [phase0_spike/fail_open_results.json](file:///d:/Z_shared/Gravity%20needs/decide/phase0_spike/fail_open_results.json) (`L27-31`) exposes **two unsupported integration assumptions**:

1. **Subprocess Spawn Latency Violates `<50 ms` Budget (`[VERIFIED]`):**
   - In-process `route()` benchmarks (`v4 = 2.966 ms`, `DRR B2-A = 3.1305 ms`) measure **warm resident Python functions** without OS process startup.
   - Executing the hook via CLI spawn per `.agents/hooks.json` (`"command": "python.exe spike_hook.py"`) measured **`python_startup` cold `82.636 ms`, warm `p95 = 105.291 ms`**, and full **`python_e2e_rec` warm `median = 145.401 ms`, `p95 = 406.793 ms`** (`8.1x` OVER the `50.0 ms` limit!). Even `node_e2e_rec` had `p95 = 193.505 ms`.
   - *Implication:* Real production deployment under `<50 ms` requires either a **persistent local daemon/IPC sidecar** called by a tiny native client OR compiling a sub-5 ms native binary hook—plain `python.exe` per-turn invocation cannot satisfy `P95 < 50 ms` on Windows.
2. **Host Unmarshal Failure Semantics Asymmetry (`[VERIFIED]`):**
   - `fail_open_results.json L27-31`: On malformed stdout, **`PreInvocation` fails open** (`{}`), whereas **`PreToolUse` fails closed** inside the Antigravity language server! Any production `PreToolUse` hook bug could halt agent tool calls.
3. **Host Control Surface Opacity (`[VERIFIED]`):**
   - Antigravity IDE desktop does not expose a documented open API to dynamically remove unselected `<skills>` entries from the built-in system prompt per turn via `PreInvocation` alone; verifying whether `PreInvocation` `injectSteps` guidance suffices against distractor pollution requires `ERTR-07` matched execution testing.
