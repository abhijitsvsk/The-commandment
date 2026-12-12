# Consolidated Project Roadmap (Evidence-Based)

**Audit Status:** Read-Only Proposed Roadmap (`2026-12-12`)  
**Policy Note:** Every future execution step below requires explicit human governance authorization before enactment. Completing `R3`–`R7` research stages is **NOT** a prerequisite for shipping an independently qualified `DRR B2-A` v1 product.

---

## 1. Strategic Architecture Separation

To eliminate scope creep and resolve the disconnect between offline research and runnable software, future work divides into **two decoupled planes**:

1. **Product & Qualification Critical Path (Minimum Viable Qualified Product):**
   - `Catalog Hygiene (R1 Deduplication)` -> `TRACK_B_DEV_V1 Dataset Build & Dual Annotation` -> `Independent B2-A Evaluation via Trusted Preflight` -> `Persistent Local Daemon Hook Bridge (< 50 ms P95)` -> `Antigravity Integration & Downstream Effectiveness Study` -> `Packaging & Release`.
2. **Parallel / Deferred Experimental Track (`R2`–`R7` Research):**
   - Runs purely in isolated research benchmarks *after* `TRACK_B_DEV_V1` baselines are established. Never blocks v1 product delivery unless `B2-A` fails fresh qualification on a specific error slice (e.g., multi-intent recall).

---

## 2. Workstream Breakdown & Dependency Structure

### Track 1 — Essential Product Engineering *(Can start runtime prototyping independently of dataset completion)*
1. **Catalog Deduplication & Integrity Pipeline:** Port canonical duplicate-ID rejection (`97 -> 95` fix from `r1_r2_isolated_research.py`) into `build_inventory.py` / catalog builder; expose deterministic catalog SHA-256 checksums.
2. **Sub-50 ms Persistent Hook Runtime:** Replace per-turn Python spawning (`p95 = 406.793 ms`) with either:
   - *(Option A)* Long-lived local Unix socket / Windows named-pipe / localhost HTTP daemon + ultra-thin native/Node/C client stub, OR
   - *(Option B)* Compiled native binary / Rust-style launcher executing only pure inference.
   - Verify end-to-end `PreInvocation` wall-clock P95 `< 50 ms` and strict fail-open behavior (`timeout <= 30–40 ms`).
3. **Production Adapter Contract:** Connect real `DRRRouter` (keeping `drr_config.json` & frozen baselines immutable until promoted) to an adapter distinct from `phase0_spike/spike_hook.py`.

### Track 2 — Dataset Preparation *(Prerequisite for Independent Qualification)*
1. **Governance Decisions:** Human sign-off on `D-DEV-AUTH-01` (authoring), `FDEV-R2-02` (complete historical screening vs signed human waiver), `D-DEV-OVL-01`, `D-DEV-ANNOT-01`, and `.gitignore` fix for Rev2 templates.
2. **Authorized Historical Overlap Screening:** Screen proposed `N=400` (`60/60/100/100/50/30`) against quarantined corpora via trusted offline operator without leaking dev/test prompts.
3. **Independent Dual Annotation & Sealing:** Annotate candidate prompts, compute inter-annotator agreement (`kappa`), generate cryptographic dataset seal + human trust anchor.

### Track 3 — Independent Qualification *(Critical Gate)*
1. **Preflight-Enforced Evaluation:** Execute `trusted_eval_preflight.py` (single-use nonce + byte-hashed validation) before evaluating frozen `Router v4` (`71503b3e...`), frozen `Router v5` (`4ed04983...`), and `DRR B2-A` (`B0–B2-B` controls) on sealed `TRACK_B_DEV_V1`.
2. **Mandatory Empirical Gate Check:** Verify `Macro Recall@8 >= 90%`, `Negative FPR <= 10%`, `Capability-Gap Activation <= 10%` (strict zero-relaxation rule), and latency compliance.
3. **Confirmation Suite Gate:** Only if `TRACK_B_DEV_V1` passes, authorize single-shot blind confirmation under `AUTH-08`–`10` / `D-B6`.

### Track 4 — Antigravity Integration & Downstream Effectiveness (`ERTR-07`)
1. **Consumption Mechanism Verification:** Confirm whether Antigravity supports dynamic skill list injection/suppression via plugin/hook payload, or remains advisory-only context injection (`ANTIGRAVITY_INTEGRATION_AUDIT.md`).
2. **Execution Telemetry (Local-Only):** Capture non-sensitive structured logs (router decision, confidence/margin, selected IDs, latency, hook timeout/fail-open events, and whether agent subsequently read `SKILL.md`).
3. **Matched Downstream Evaluation (`ERTR-07`):** Compare four arms on reproducible coding tasks: *(1) No skills*, *(2) Native Antigravity discovery*, *(3) The Commandment (`B2-A`)*, *(4) Expert-selected skills* — measuring task completion rate, context token count, and latency overhead.

### Track 5 — Experimental Research (`R2`–`R7` — Independent / Post-Baseline)
- **`R2` (`BM25F` Matched Control):** Evaluate `R2-Control` vs `R2-Treatment` vs `B2-A` once `TRACK_B_DEV_V1` is sealed.
- **`R3`–`R6`:** Address only evidenced deficits (structured capability fields, mixed-negation `LER`, budget-safe `xQuAD` diversification, candidate-conditioned `R6` recovery/veto). Promote individually only upon beating `B2-A` on matched runs.

### Track 6 — Distribution & Release Preparation
1. **Packaging & Lifecycle:** Package Antigravity plugin/extension + background daemon manager + CLI (`install`, `status`, `reindex`, `doctor`, `uninstall`), pinning clean Git commits/tags (`main` sync + audit export archival).

---

## 3. Critical Path Diagram (`VERIFIED` Dependencies)

```text
[Catalog Deduplication (R1 Hygiene)] ──┐
[Governance: FDEV-R2-02 + D-DEV-*] ────┼─► [TRACK_B_DEV_V1 Screening & Annotation]
                                       │               │
                                       │               ▼
                                       │   [Trusted Preflight + Seal]
                                       │               │
                                       ▼               ▼
[Daemon Runtime Bridge (< 50 ms P95)] ───► [Independent B2-A Eval + Blind Confirm]
                                                       │
                                                       ▼
                                           [Antigravity Hook Activation (AUTH-11)]
                                                       │
                                                       ▼
                                           [ERTR-07 Execution Eval] ──► [v1 Packaging]

Parallel (Non-Blocking for v1): [R2 BM25F] -> [R3..R6 Selective Upgrades]
```
