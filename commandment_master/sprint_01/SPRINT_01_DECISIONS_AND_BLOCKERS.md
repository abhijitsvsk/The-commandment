# Sprint 01 Decisions, Remaining Blockers, & Next Task

**Document Identifier:** `commandment_master/sprint_01/SPRINT_01_DECISIONS_AND_BLOCKERS.md`  
**Sprint:** Accelerated Engineering Sprint 01 (`2026-12-12`)

---

## 1. Sprint 01 Technical & Governance Determinations (`VERIFIED`)

1. **Formal `P0` Closure Recorded:** Executed human approval closing `P0` with exceptions `P0-C01` (two `0 B` Rev2 templates untracked), `P0-C02` (`git diff --cached --check` stop condition missed prior to commit `1859233`), and `P0-C03` (post-push closure receipts uncommitted), carried forward to the next authorized checkpoint. Adopted `P0`–`P9` as the planning framework.
2. **`P1` Product & Architecture Contract Locked:** Consolidated into `PRODUCT_AND_ARCHITECTURE_CONTRACT.md` without modifying frozen routers, metrics, or experimental protocols.
3. **Decisive `P2` Platform Discovery Findings (`VERIFIED` on Windows Antigravity `44.9.1`):**
   - Documented `hooks.md` supports ONLY synchronous `type: "command"` via `cmd /c` on Windows (`no HTTP or prompt hooks yet`), and `PreInvocation` output (`injectSteps`, `terminationBehavior`) exposes **no documented `<skills>` exposure-filtering mechanism**.
   - Empirical measurement of bare `cmd /c echo {}` (`39.513 ms` and `46.263 ms` warm P95 across two `N=24` samples) proves that spawning ANY synchronous `type: "command"` hook on Windows consumes `~79–93%` of the `50.0 ms` e2e budget before IPC or `DRR B2-A` (`3.1305 ms`).
   - Built & verified standalone stdlib `P2IntegrationAdapter` (`7/7` unit tests pass in `0.003s`, `0.0194 ms` in-process P95) enforcing nested `systemMessage` delta-dedup, strict fail-open `PreInvocation`/`PreToolUse` JSON outputs, and `P0-R03` observational separation (`read_file` never marks delivery/utilization proven).

---

## 2. Unresolved Blockers & Open Architectural Choices

| Blocker / Open Question | Severity | Evidence | Resolution Path |
| :--- | :---: | :--- | :--- |
| **Antigravity `<skills>` Filtering Support (`UNVERIFIED`)** | **CRITICAL** | Documented `hooks.md` lacks dynamic filtering (`PreToolUse` acts post-exposure); SDK/extension options unprobed | Execute minimal disposable-sandbox `P2` live experiment (`ISOLATED_INTEGRATION_EXPERIMENT_SPEC.md`) **or** inspect Antigravity SDK `LocalAgentConfig` (`P2`) |
| **Windows `cmd /c` Shell Spawn Overhead (`~40–46 ms` P95)** | **CRITICAL** | `SYNTHETIC_HARNESS_TEST_EVIDENCE.txt` (`39.513–46.263 ms` bare `cmd /c` vs `50.0 ms` budget) | Resolve in `P2`/`P4`: test POSIX `sh -c`, SDK in-process leasing, or HTTP hooks (if supported), OR explicitly distinguish engine `< 50 ms` vs Windows shell SLA |
| **`PREF-01..05` Launcher Enforcement Gaps (`P0-F06`)** | **HIGH** | `trusted_eval_preflight.py` lacks OS ledger locking (`#L555`), full Rev2 strata checks (`#L223`), & integrated runner byte handoff | Implement `EVALUATION_READINESS_ACTION_PLAN.md` (`PREF-01..05`) in `P5` |
| **Empty `TRACK_B_DEV_V1` (`0` prompts) & Confirmation Block** | **CRITICAL** | Human approvals `D-DEV-*`, `FDEV-R2-02`, `AUTH-07..11` pending | Parallel `P5` execution upon human sign-off |
| **Deferred Checkpoint Housekeeping (`P0-C01`..`C03`)** | **LOW** | `1859233` omitted two `0 B` Rev2 templates; post-push & Sprint 01 files untracked | Bundle cleanly in the next authorized Git checkpoint |

---

## 3. Recommended Next Engineering Task (For Human Approval)

Run two **parallel, minimal engineering tasks**:
1. **`P2-LIVE-01` (Integration Discovery Decision Task):** Authorize a strictly isolated **disposable-workspace sandbox test** of `ISOLATED_INTEGRATION_EXPERIMENT_SPEC.md` (`P2-C1`–`P2-C8` on 4 synthetic skills using `Antigravity 44.9.1` CLI/IDE + `sdk.md` API inspection), leaving `.agents/hooks.json` disabled globally—to settle empirically: *(i)* native bypass rate under `PreInvocation` `systemMessage`, and *(ii)* whether SDK/HTTP/extension surfaces bypass `cmd /c` shell overhead.
2. **`P5-LAUNCHER-01` (Parallel Offline Preflight Hardening):** Implement `run_governed_eval.py` closing `PREF-01..05` (`OS lock`, `in-memory frozen snapshot`, `Rev2 strata parity`, `screening transcript binding`) with synthetic adversarial tests alongside resolving `D-DEV-PREFLIGHT-01` / `FDEV-R2-02`.
