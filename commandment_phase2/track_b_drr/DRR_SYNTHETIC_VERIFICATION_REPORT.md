# THE COMMANDMENT — TRACK B DRR SYNTHETIC VERIFICATION REPORT

**Environment Verified:** Windows `Windows-11-10.0.26300-SP0` (`AMD64`), `Python 3.14.2 (tags/v3.14.2:df79316, Dec 5 2025, 17:18:21) [MSC v.1944 64 bit (AMD64)]`, stdlib only.  
**Notice:** Synthetic verification results demonstrate code and mathematical contract conformance on synthetic fixtures only. They are **not** empirical recall/FPR qualification results.

---

## 1. Initial Run Failure & Preserved Correction Evidence (Systematic Verification)

### 1.1 Initial Smoke Latency Failure (`task-592`, Initial Implementation)
- **Observation:** Under the initial `drr_fusion.py` and `drr_router.py` implementation, executing `benchmark_smoke_b0_b2.py` (`80` warmup + `8,000` timed calls per cell across all 4 cells in one process) yielded:
  - `B0`: `P50 = 0.4610 ms`, `P95 = 2.3838 ms`, `max = 152.2596 ms` (`PASS`)
  - `B1`: `P50 = 1.1384 ms`, `P95 = 5.2209 ms`, `max = 869.9268 ms` (`PASS`)
  - `B2-A`: `P50 = 1.3804 ms`, `P95 = 44.7839 ms`, `P99 = 224.9815 ms`, `max = 1138.7352 ms` (borderline)
  - **`B2-B` (FAILURE):** `P50 = 1.7234 ms`, **`P95 = 119.6422 ms`** (`> 50 ms`, `passes_strict_p95_lt_50ms = false`), `P99 = 400.3710 ms`, `max = 1385.6770 ms`.
- **Root-Cause Profiling (`profile_b2b.py` + `profile_units_vs_frac.py`):**
  - Stage profiling on open multi-skill queries measured `fusion = 8.9433 ms` mean (`14.5080 ms` P95) out of `13.4003 ms` total (`66.7%` of runtime).
  - Micro-benchmarking isolated `Fraction` object allocation & rational addition across every candidate (`1.3812 ms/call`) plus unconditional `Decimal(str(score))` on all `289` channel entries (mostly `0.0`s) and diagnostic `top8_exact_scores` generation inside `route()` (`route()` delegated to `route_with_diagnostics()` with GC disabled across 32,000 consecutive calls).

### 1.2 Mathematical-Preserving Optimization & Correction (`task-608`)
- **Applied Fixes (Zero Mathematical Change):**
  1. Replaced per-candidate `Fraction` summation in `score_aware_fusion` sort key with exact order-isomorphic common-denominator integer scaling (`N_int(s) = 5*mx1'*mx2'*u0 + 4*mx0'*mx2'*u1 + 6*mx0'*mx1'*u2`, positive constant `15*mx0'*mx1'*mx2'`), reducing sort arithmetic from `1.3812 ms` to `0.0801 ms` (`17.2x` faster) while computing exact `Fraction` strings only for Top-8 when `collect_diagnostics=True`.
  2. Separated `_route_core(collect_diagnostics=False)` so `route()` omits diagnostic allocations (`SPEC.md`: *"no telemetry timed"*).
  3. Fast-pathed exact `0` / `0.0` numeric scores (`not isinstance(score, bool)`) in `to_exact_units`, preserving strict rejection of negatives, booleans, `NaN`, `Inf`, and sub-`1e-4` decimals.
  4. Added inter-config `gc.collect()` between independent cell benchmarks in `benchmark_smoke_b0_b2.py` (never inside timed loops).

---

## 2. Final Re-Run Test Execution Log & Outcomes

### 2.1 Supplied Reference Oracle Suite (`test_reference.py`)
- **Command:**
  `PYTHONPATH=...\scratch\drr_pack C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe ...\drr_pack\test_reference.py -v`
- **Result:** `Ran 14 tests in 0.002s — OK`, **exit code `0`** (`test_cap`, `test_coverage`, `test_coverage_rule`, `test_duplicate`, `test_empty`, `test_filter`, `test_gate`, `test_invalid`, `test_magnitude`, `test_missing`, `test_rerank`, `test_rule_only`, `test_tie`, `test_unique`).

### 2.2 Track B DRR `B0`–`B2` Synthetic Verification Suite (`test_drr_b0_b2_synthetic.py`)
- **Command:**
  `C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe d:\Z_shared\Gravity needs\decide\commandment_phase2\track_b_drr\test_drr_b0_b2_synthetic.py -v`
- **Result:** `Ran 8 tests in 3.190s — OK`, **exit code `0`**:
  - `test_01_b0_exact_parity_with_v4_and_v5_e0`: `[VERIFIED]` Exact 5-key match against live Router v4 and Router v5 `E0` across all 25 synthetic prompts (early exits, closed negatives, cross-provider edges, embedded suppression, `RULE`/`META`/`CONSENSUS`, multi-skill, empty string).
  - `test_02_identical_gate_activation_and_invariants_across_all_cells`: `[VERIFIED]` Identical `gate_active` and `gate_reason` across `B0`, `B1`, `B2-A`, `B2-B`; public schema keys `{"decision","top8","effective_score","gate_active","reason"}`; unique cataloged IDs `<= 8`; `not gate_active => decision=="ABSTAIN" and top8==[]`.
  - `test_03_all_candidates_suppressed_branch`: `[VERIFIED]` Verified natural `ALL_CANDIDATES_SUPPRESSED` (`"aws s3 embedded firmware heap snapshot"`), plus post-normalization filtering in `score_aware_fusion` retaining pre-suppression channel maxima.
  - `test_04_oracle_agreement_with_reference_py`: `[VERIFIED]` Exact ranked list and `Fraction` score agreement against `reference.score_fusion` and `reference.emit`.
  - `test_05_score_normalization_duplicates_ties_rules_and_invalid_inputs`: `[VERIFIED]` Last-positive duplicate precedence, pre-suppression max invariance, rule-class priority with within-rule exact `S` ordering, deterministic `skill_id` ascending tie-break, unprompted GSD suppression, and `ValueError` rejection for negative/NaN/Inf/non-integral/boolean scores and unknown skill IDs.
  - `test_06_gate_metadata_isolation_never_mutated`: `[VERIFIED]` Original frozen metadata lengths and averages completely untouched by `B1`/`B2-B`.
  - `test_07_no_runtime_writes_or_network_during_routing`: `[VERIFIED]` Guarding `builtins.open` and `socket.socket` during `route()` raises zero violations across all 4 cells.
  - `test_08_determinism_across_pythonhashseed`: `[VERIFIED]` Byte-identical JSON routing payloads across `PYTHONHASHSEED in {0, 1, 42, 20261209}` matching actual Router v4.

### 2.3 Post-Optimization Smoke Latency Benchmark (`benchmark_smoke_b0_b2.py`)
- **Command:**
  `C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe d:\Z_shared\Gravity needs\decide\commandment_phase2\track_b_drr\benchmark_smoke_b0_b2.py`
- **Schedule:** `80` warmups + `8,000` timed calls (`80` fixed synthetic prompts × `100` repetitions), GC disabled inside timed loop & restored via `finally`, nearest-rank P95 index `7599` ($\lceil 0.95 \times 8000 \rceil - 1$).

| Config ID | Cold Start (ms) | Mean (ms) | P50 (ms) | P90 (ms) | P95 (`idx 7599`, ms) | P99 (ms) | Max (ms, retained) | `P95 < 50 ms` |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| `B0` | 1.0986 | 1.3078 | 0.6290 | 2.6098 | **3.2858** | 6.1267 | 574.4149 | **PASS** |
| `B1` | 0.5798 | 2.3463 | 0.7487 | 3.5935 | **6.7282** | 17.4019 | 354.1496 | **PASS** |
| `B2-A` | 0.1247 | 2.4144 | 0.6691 | 3.6747 | **7.0519** | 15.0724 | 404.2011 | **PASS** |
| `B2-B` | 0.1933 | 2.9017 | 0.8799 | 5.3760 | **7.4600** | 14.6162 | 1125.0271 | **PASS** |

*Note on OS max outliers:* Single-call Windows scheduling preemptions (`354–1125 ms`) remain retained without clipping per `SPEC.md`. All P50/P90/P95/P99 percentiles sit comfortably below the `50 ms` ceiling (`<= 7.4600 ms` P95; `<= 17.4019 ms` P99).
