# Product Readiness, Technical Debt, and Blockers

**Audit Status:** Read-Only Readiness & Risk Assessment (`2026-12-12`)  
**Methodological Rule:** No fabricated percentage-completion figures are reported. Capabilities and gaps are strictly itemized from inspected source code, benchmarks, and governance records.

---

## 1. Completed vs Missing Product Capabilities (`VERIFIED`)

### Completed / Verified Capabilities
- **Deterministic Stdlib Routing Engines (Offline):**
  - `the_commandment_router_v4.py` (frozen production-reference baseline).
  - `the_commandment_router_v5.py` (frozen Track A candidate, non-qualifying).
  - `drr_router.py` / `drr_gate.py` / `drr_fusion.py` (`DRR B0–B2-B`, `B2-A` `3.1305 ms` internal engine P95 on `N=370` historical dev prompts).
- **Local Catalog Inventory Scanner:**
  - `commandment_phase1/build_inventory.py` parses YAML frontmatter (`name`, `description`) across workspace, global, built-in, and plugin skill paths into structured profiles.
- **Controlled Evaluation Governance Tooling (Offline / Isolated):**
  - `fresh_dev_v1_rev2/validate_track_b_dev_v1.py` (structural & quarantine schema checks).
  - `controlled_engineering_transition/trusted_eval_preflight.py` (byte-derived cryptographic sealing + single-use execution token preflight).
  - `controlled_engineering_transition/r1_r2_isolated_research.py` (synthetic-tested `B2-A`/`R1`/`R2` benchmark isolation).

### Missing Product Capabilities
- **Sub-50 ms Antigravity Hook Runtime Bridge:** No persistent daemon, native wrapper, or warm server bridges Antigravity hooks to `drr_router.py` within the mandatory `< 50 ms` P95 wall-clock budget.
- **Active Hook Integration:** `.agents/hooks.json` (`14928f5d...`) remains disabled and targets the obsolete disposable `phase0_spike/spike_hook.py`.
- **Instruction Enforcement / Shortlist Conditioning:** No mechanism hides unselected skills from Antigravity's native discovery or forces loaded `SKILL.md` consumption strictly from router shortlist output.
- **Dynamic Catalog Sync / Watcher:** `build_inventory.py` is manual and has no incremental file watcher, schema migration, or startup auto-refresh.
- **Runtime Telemetry & Downstream Effectiveness Harness:** Zero execution logging of which skills Antigravity actually read (`SKILL.md`), ignored, or succeeded with (`ERTR-07` matched execution harness unbuilt).
- **Installer / CLI Packaging:** No `pyproject.toml`, installer script, cross-platform launcher, version/uninstall workflow, or Antigravity plugin bundle exists.

---

## 2. Unresolved Engineering & Mathematical Defects (`VERIFIED`)

1. **Runtime Process Spawn Bottleneck (`CRITICAL`):**
   - `phase0_spike/benchmark_results.json` measured Python CLI subprocess invocation at `p95 = 406.793 ms` (`median = 145.401 ms`; Node `p95 = 193.505 ms`). Even though `DRR B2-A` takes `3.1305 ms` internally, spawning Python per turn violates the `< 50 ms` P95 ceiling by more than `8x`.
2. **Asymmetric Fail-Closed Risk in Antigravity Hook Host (`HIGH`):**
   - `phase0_spike/fail_open_results.json` demonstrated `PreInvocation` unmarshal failure behaves **fail-open**, whereas `PreToolUse` unmarshal failure behaves **fail-closed** (`blocks tool execution`). Currently `PreToolUse` returns unconditional `{"decision": "allow"}`, leaving unimplemented runtime risk if tool-gating is ever introduced.
3. **Canonical Duplicate Skill Entries in Production-Candidate Index (`HIGH`):**
   - `DRR_FAILURE_ATTRIBUTION_REPORT.md` verified `profiles.json` holds `97` records representing only `95` unique skills (`2` duplicates), inflating DF/IDF counts and wasting candidate shortlist slots. Fixed only in isolated `R1` reference (`r1_r2_isolated_research.py`), NOT in `profiles.json` or DRR.
4. **Deferred Research Edge Cases (`MEDIUM` / Tracked in Transition Register):**
   - `R6` candidate-conditioned gate `rule_active` selects the first candidate rather than an explicit rule target.
   - Metadata-only activation can trigger at confidence `0.74` against the provisional `0.72` threshold.
   - `R6` candidate-margin calculation has quadratic `O(N^2)` complexity relative to candidate set size.
   - `LER` (`R4`) exhibits negation-scope leaks on mixed positive/negative clauses; coverage measures vocabulary overlap rather than positional span semantics.
   - `R6` cross-validation / Clopper-Pearson confidence assumptions remain unverified on correlated scenario pools.
5. **`.gitignore` Gap for Rev2 Templates (`LOW`):**
   - `fresh_dev_v1_rev2/templates/*.template.jsonl` lack `!` exceptions in `.gitignore`, unlike Rev1 templates.

---

## 3. Integration, Research & Dataset Blockers

| Category | Specific Blocker | Evidence / Impact |
| :--- | :--- | :--- |
| **Integration Blockers (`VERIFIED`)** | Zero Antigravity API contract for dynamic skill-list filtering or exclusive shortlist injection | Even an active `PreInvocation` hook can only emit advisory context; unselected skills remain natively discoverable to the agent. |
| **Dataset Blockers (`VERIFIED`)** | `TRACK_B_DEV_V1` contains empty `*.template.jsonl` placeholders (`0` prompts) | `D-DEV-AUTH-01`, `D-DEV-OVL-01`, `D-DEV-ANNOT-01`, `D-DEV-EVAL-01`, and `FDEV-R2-02` waiver/complete-screening policy remain unapproved. |
| **Research Blockers (`VERIFIED`)** | Frozen Router v5 (`Track A`) failed qualification (`PH2-075` CapGap violation under `E-6`); `DRR B2-A` tested ONLY on historical `N=370` | Historical `N=370` dev metrics (`96.6450%` Macro, `0.6579%` FPR) do not constitute independent confirmation (`Suite v5` / `TRACK_B_DEV_V1` required). |
| **Security & Governance Risks (`VERIFIED`)** | Re-using historical `N=370` for threshold tuning creates leakage; untrusted `SKILL.md` prompt injection if catalog sync accepts unvalidated external skills; legacy validator output cannot be trusted for eval sign-off (`FDEV-R2-01`) | Mitigated in design by `trusted_eval_preflight.py`, but unlinked to an end-to-end eval runner yet. |
| **Installation, Maintenance & Commercialization Blockers (`VERIFIED`)** | No packaging, daemon lifecycle manager (start/health/PID/socket cleanup), cross-OS support (`Windows` + `POSIX` verified latency tests), auto-inventory rebuild, or telemetry schema | Blocks external user distribution, SaaS/enterprise packaging, or reliable zero-config updates. |
