# The Commandment — Router v5 Synthetic Verification Report

**Document Status:** `AUTH-05 SYNTHETIC VERIFICATION COMPLETE — NO CORPUS EXPERIMENTS EXECUTED`  
**Environment:** Windows 11 AMD64 (`Windows-11-10.0.26300-SP0`), `C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe` (`Python 3.14.2`), standard library only.  
**Data Isolation:** Zero access to historical Dev Pool (`N=370`), `Dev-Extension v1` (`N=150`), real-world corpus, or permanently quarantined Confirmation Suites v2–v4.

---

## 1. Synthetic Verification Commands & Exact Observed Results

### 1.1 Comprehensive Router v5 Verification (`test_router_v5_synthetic.py`)
```text
> C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe "d:\Z_shared\Gravity needs\decide\commandment_phase2\router_v5\test_router_v5_synthetic.py"
test_01_e0_baseline_parity_with_v4 (__main__.TestRouterV5Synthetic.test_01_e0_baseline_parity_with_v4) ... ok
test_02_bm25_and_tokenization (__main__.TestRouterV5Synthetic.test_02_bm25_and_tokenization) ... ok
test_03_duplicate_catalog_and_metadata_integrity (__main__.TestRouterV5Synthetic.test_03_duplicate_catalog_and_metadata_integrity) ... ok
test_04_all_21_decomposition_fixtures (__main__.TestRouterV5Synthetic.test_04_all_21_decomposition_fixtures) ... ok
test_05_synonym_semantics_and_authored_table (__main__.TestRouterV5Synthetic.test_05_synonym_semantics_and_authored_table) ... ok
test_06_nmarrf_empty_starvation_rules_suppression_tiebreak (__main__.TestRouterV5Synthetic.test_06_nmarrf_empty_starvation_rules_suppression_tiebreak) ... ok
test_07_hierarchy_mixed_family_and_m0_retention (__main__.TestRouterV5Synthetic.test_07_hierarchy_mixed_family_and_m0_retention) ... ok
test_08_frozen_gate_raw_q0_external_provider_e6_grid (__main__.TestRouterV5Synthetic.test_08_frozen_gate_raw_q0_external_provider_e6_grid) ... ok
test_09_scorer_invariants_and_selection_rules (__main__.TestRouterV5Synthetic.test_09_scorer_invariants_and_selection_rules) ... ok
test_10_schema_determinism_and_latency_harness (__main__.TestRouterV5Synthetic.test_10_schema_determinism_and_latency_harness) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.551s

OK
(exit_code=0)
```

### 1.2 Coverage Summary Across Section 7 Checklist
- **`VERIFIED` Baseline & BM25:** `E-0` exact parity with [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) across synthetic single, multi, negative, external-provider, GSD, embedded, and cross-provider queries (`test_01`); `tokenize()` bit-equivalence & empty-corpus / 4-decimal tie stability (`test_02`); `97` vs `95` global corpus preservation & canonical `95`-skill `contextguard` / `retrieving-developer-knowledge` dedup (`test_03`).
- **`VERIFIED` Decomposition & Synonyms:** All `21` approved `D2-01`..`D2-21` fixtures including contractions (`i'd`, `we'd`, `let's`, `don't`), actual quotes, overlapping rejectors, and empty clauses (`test_04`); position-outer longest-at-position overlapping synonym resolution, at-most-once firing, OR anchors, non-recursion, and `SYN-ACR-01..12` validation (`test_05`).
- **`VERIFIED` NMARRF, Tie-Break, Rules & Hierarchy:** Empty aspect denominator weight preservation, anchor starvation at `w=0.8` vs recovery at `w=1.0`, `1/6` normalized rule bonus (`61/6` ratio), pre-Top-8 suppressor filtering (`ALL_CANDIDATES_SUPPRESSED`), `AMD-D3-A` `R_0` tie-breaks (`test_06`); disjoint `68/27` partition equal-weight survival (`7 GEN / 8 GSD` in Top-15, `4 GEN / 4 GSD` in Top-8) and `M=0` unsplit hierarchy retention (`test_07`).
- **`VERIFIED` Gating, Scorer, Selection, Schema & Determinism:** External provider suppression, raw-`Q_0` E-2 operational gate isolation, strict `E-0`..`E-4` config isolation, 6-config `E-6` scalar grid (`test_08`); `activation(p) = gate_active(p) OR len(top8(p)) > 0`, `FAIL_INVALID_RUN` violation check, `E-3` tie-break, `E-5` rollback & `E-0` fallback, `E-6` stop rule (`test_09`); public 5-key output schema & repeated-run determinism (`test_10`).

---

## 2. Synthetic 8,000-Invocation Latency Smoke Benchmark (`benchmark_latency_v5.py --synthetic-smoke`)

```json
{
  "environment": {
    "python_executable": "C:\\Users\\jithu\\AppData\\Local\\Programs\\Python\\Python314\\python.exe",
    "python_version": "3.14.2",
    "platform": "Windows-11-10.0.26300-SP0",
    "machine": "AMD64",
    "processor": "Intel64 Family 6 Model 170 Stepping 4, GenuineIntel",
    "cpu_count": 22,
    "single_threaded_loop": true
  },
  "schedule": {
    "prompt_count": 80,
    "warmup_passes": 1,
    "warmup_invocations": 80,
    "repetitions": 100,
    "total_invocations": 8000,
    "gc_disabled_during_timing": true,
    "gc_restored_state": true
  },
  "cold_start_ms": 61.0542,
  "warmup_ms": 79.7932,
  "total_wall_s": 32.8605,
  "throughput_qps": 243.45,
  "mean_ms": 4.1059,
  "nearest_rank_indices": {"p50": 3999, "p90": 7199, "p95": 7599, "p99": 7919, "max": 7999},
  "nearest_rank_ms": {"p50": 1.9894, "p90": 7.7976, "p95": 12.2507, "p99": 32.1574, "max": 664.2522},
  "legacy_indices_supplementary": {"p50": 4000, "p90": 7200, "p95": 7600, "p99": 7920, "max": 7999},
  "legacy_ms_supplementary": {"p50": 1.9894, "p90": 7.8045, "p95": 12.278, "p99": 32.6935, "max": 664.2522},
  "strict_threshold_ms": 50.0,
  "passes_strict_p95_lt_50ms": true
}
```

- **Classification:** **`VERIFIED` Synthetic Latency Smoke (`12.2507 ms < 50.0 ms`, `exit_code = 0`)**. Official `N=8,000` Dev latency and `N=8,100` `E-7` qualification latency remain **`UNVERIFIED`** until `AUTH-06` / `AUTH-07`.
