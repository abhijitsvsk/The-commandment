# The Commandment — Router v5 E-6 Bounded Gate Recalibration Report (`AUTH-06`)

**Document Status:** `VERIFIED` (`1 / 6` Configs Feasible on Dev Pool — Freeze Candidate Selected)  
**Composite Architecture Frozen From `E-5`:** `use_enriched_meta = True`, `use_synonyms = False`, `use_decomposition = False`, `use_hierarchy = False` (`consensus_meta_min = 6.0` fixed; zero aspect gating; zero adaptive expansion).  
**Machine-Readable Results:** [router_v5_auth06_experiment_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json)

---

## 1. Bounded 6-Configuration Scalar Grid Results (`N = 370`, `N_req = 154`)

| Config ID | `tau_meta` | `full_cons_min` | Macro@8 (`>= 90%`) | Neg FPR (`<= 10%`) | CapGap (`== 0%`) | P95 (`< 50 ms`) | Feasible? | Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`E6_tau_9_0_full_12_0`** | `9.0` | `12.0` | `96.97%` (`0.969697`) | **`15/152` (`9.87%`)** | **`0/42` (`0.00%`)** | **`1.2807 ms`** | **YES (`1/6`)** | **SELECTED** (unchanged v4 thresholds) |
| **`E6_tau_9_0_full_8_0`** | `9.0` | `8.0` | `96.97%` (`0.969697`) | `23/152` (`15.13%`) | `1/42` (`2.38%`) | `1.2781 ms` | **NO** | Fails FPR & CapGap |
| **`E6_tau_8_0_full_12_0`** | `8.0` | `12.0` | `96.97%` (`0.969697`) | `18/152` (`11.84%`) | `1/42` (`2.38%`) | `1.2319 ms` | **NO** | Fails FPR & CapGap |
| **`E6_tau_8_0_full_8_0`** | `8.0` | `8.0` | `96.97%` (`0.969697`) | `25/152` (`16.45%`) | `1/42` (`2.38%`) | `1.2964 ms` | **NO** | Fails FPR & CapGap |
| **`E6_tau_7_5_full_12_0`** | `7.5` | `12.0` | `97.62%` (`0.976190`) | `20/152` (`13.16%`) | `1/42` (`2.38%`) | `1.2958 ms` | **NO** | Fails FPR & CapGap (`DEV2-092` recovered at cost of safety) |
| **`E6_tau_7_5_full_8_0`** | `7.5` | `8.0` | `97.62%` (`0.976190`) | `27/152` (`17.76%`) | `1/42` (`2.38%`) | `1.2722 ms` | **NO** | Fails FPR & CapGap |

---

## 2. Deterministic Selection & Safety Risk Assessment

1. **Preregistered Selection Rule Result (`select_e6_candidate`):** Exactly 1 of 6 bounded scalar configurations (`E6_tau_9_0_full_12_0`, keeping `tau_meta = 9.0` and `full_consensus_min = 12.0`) satisfies all four mandatory feasibility conditions on the `N=370` Development Pool (`MacroRecall@8 = 96.97%`, `Negative FPR = 9.8684% <= 10.0%`, `CapGap = 0.00%`, `P95 = 1.2807 ms < 50.0 ms`). Action emitted: **`FREEZE_CANDIDATE_FOR_E7`** ([candidate_freeze_manifest_v5.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/candidate_freeze_manifest_v5.json)).
2. **Critical Empirical Tradeoff & Boundary Sensitivity (`VERIFIED`):**
   - Lowering either `tau_meta` (`8.0`/`7.5`) or `full_consensus_min` (`8.0`) immediately breaks **both** safety gates (`11.84%–17.76%` FPR and `1/42 = 2.38%` Capability-Gap Injection on `Frozen_Phase2`!).
   - Under selected `E6_tau_9_0_full_12_0`, `Negative FPR = 15/152 = 9.8684%` leaves only **`0.1316 percentage points` (`< 1` prompt)** below the `10.0%` gate (`16/152 = 10.53%`), driven directly by `E-1`'s broadened `50.83`-token metadata distribution hitting generic software words in negative controls (`8/40 = 20.0%` in `Frozen_Phase2`, `2/12 = 16.7%` in `Diagnostic_v1`, `2/60 = 3.3%` in `Diagnostic_v2`, `3/40 = 7.5%` in `Validation_v1`).
   - All 5 rejected configurations and their full per-prompt telemetry are preserved unaltered for human review. Development feasibility does **not** establish independent qualification; `Dev-Extension v1` (`<= 6/65`) remains strictly untested and unconsumed (`AUTH-07` blocked).
