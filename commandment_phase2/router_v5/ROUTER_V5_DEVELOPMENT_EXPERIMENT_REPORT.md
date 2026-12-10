# The Commandment — Router v5 Development Experiment Report (`E-0`..`E-6`, `AUTH-06`)

**Document Status:** `VERIFIED EMPIRICAL DEVELOPMENT RESULTS — NOT QUALIFIED` (`AUTH-06` Complete; `AUTH-07` Blocked)  
**Active Governance:** [phase1_6_calibration_decision_log_v59.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v59.md), [phase1_6_calibration_manifest_v61.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v61.json)  
**Corpus Evaluated:** Verified Historical Development Pool (`N = 370`: `152` negative, `101` single, `53` multi, `42` capability gap, `22` cross provider; `N_req = 154`). Zero quarantined confirmation or `Dev-Extension v1` records accessed.  
**Router v4 Invariant:** SHA-256 `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` unchanged; `.agents/hooks.json` `enabled = false`.

---

## 1. Master Comparison Matrix Across All 14 Executed Configurations (`E-0`..`E-6`)

| Config ID | Macro@8 (`N_req=154`) | vs E-0 ($\Delta$ pp) | Single (`101`) | Multi (`53`) | CMSR (`53`) | Cov (`154`) | GSD (`9`) | NonGSD (`145`) | Neg FPR (`152`) | CapGap (`42`) | CPRR (`22`) | P95 (`7599`, ms) | Legacy P95 (`7600`) | Hard Viol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E0_baseline`** | `0.961039` (**96.10%**) | `0.00` | `97.03%` | `94.34%` | `90.57%` | `97.40%` | `81.48%` | `97.01%` | **`1/152`** (`0.66%`) | `0/42` | `86.36%` | `0.9086` | `0.9094` | `0` |
| **`E1_metadata`** | `0.969697` (**96.97%**) | **`+0.87`** | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | `15/152` (`9.87%`) | `0/42` | `90.91%` | `1.0847` | `1.0864` | `0` |
| **`E2_synonyms`** | `0.961039` (**96.10%**) | `0.00` | `97.03%` | `94.34%` | `90.57%` | `97.40%` | `81.48%` | `97.01%` | `1/152` (`0.66%`) | `0/42` | `86.36%` | `1.4702` | `1.4708` | `0` |
| **`E3_nmarrf_w_0_5`** | `0.961039` (**96.10%**) | `0.00` | `97.03%` | `94.34%` | `90.57%` | `97.40%` | `81.48%` | `97.01%` | `1/152` (`0.66%`) | `0/42` | `86.36%` | `1.1269` | `1.1300` | `0` |
| **`E3_nmarrf_w_0_8`** | `0.961039` (**96.10%**) | `0.00` | `97.03%` | `94.34%` | `90.57%` | `97.40%` | `81.48%` | `97.01%` | `1/152` (`0.66%`) | `0/42` | `86.36%` | `1.1496` | `1.1537` | `0` |
| **`E3_nmarrf_w_1_0`** | `0.961039` (**96.10%**) | `0.00` | `97.03%` | `94.34%` | `90.57%` | `97.40%` | `81.48%` | `97.01%` | `1/152` (`0.66%`) | `0/42` | `86.36%` | `1.1713` | `1.1737` | `0` |
| **`E4_hierarchy`** | `0.954545` (**95.45%**) | `-0.65` | `97.03%` | `92.45%` | `86.79%` | `97.40%` | `70.37%` | `97.01%` | `1/152` (`0.66%`) | `0/42` | `86.36%` | `1.8046` | `1.8055` | `0` |
| **`E5_step_E-1`** | `0.969697` (**96.97%**) | **`+0.87`** | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | `15/152` (`9.87%`) | `0/42` | `90.91%` | `1.0820` | `1.0829` | `0` |
| **`E6_tau_9_0_full_12_0`** *(FROZEN)* | `0.969697` (**96.97%**) | **`+0.87`** | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | **`15/152` (`9.87%`)** | `0/42` | `90.91%` | `1.2807` | `1.2832` | `0` |
| `E6_tau_9_0_full_8_0` | `0.969697` (`96.97%`) | `+0.87` | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | `23/152` (`15.13%`) | `1/42` | `90.91%` | `1.2781` | `1.2784` | `0` |
| `E6_tau_8_0_full_12_0` | `0.969697` (`96.97%`) | `+0.87` | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | `18/152` (`11.84%`) | `1/42` | `90.91%` | `1.2319` | `1.2354` | `0` |
| `E6_tau_8_0_full_8_0` | `0.969697` (`96.97%`) | `+0.87` | `98.02%` | `94.97%` | `92.45%` | `98.05%` | `81.48%` | `97.93%` | `25/152` (`16.45%`) | `1/42` | `90.91%` | `1.2964` | `1.2978` | `0` |
| `E6_tau_7_5_full_12_0` | `0.976190` (`97.62%`) | `+1.52` | `99.01%` | `94.97%` | `92.45%` | `98.70%` | `81.48%` | `98.62%` | `20/152` (`13.16%`) | `1/42` | `90.91%` | `1.2958` | `1.2978` | `0` |
| `E6_tau_7_5_full_8_0` | `0.976190` (`97.62%`) | `+1.52` | `99.01%` | `94.97%` | `92.45%` | `98.70%` | `81.48%` | `98.62%` | `27/152` (`17.76%`) | `1/42` | `90.91%` | `1.2722` | `1.2728` | `0` |

*(Across ALL `14` runs: `gate_open_empty_shortlist = 0`, `cross_provider_gcp_bleed = 0/22`, `family_boundary_miss_count = 0`, `hard_invariant_violations = 0`, `P95 < 50.0 ms` passes cleanly by `>27x` margin. Stage 1 `union` was `1.000000` in all runs except `E4_hierarchy = 0.985931`; Stage 4 `fused_top16` was `0.992424` in `E0`/`E2`/`E3` and `0.989177` in `E1`/`E4`/`E5`/`E6`.)*

---

## 2. Diagnostic Loss & Mechanism Attribution (`VERIFIED` vs `HYPOTHESIS`)

- **Retrieval-Stage, Truncation & Gate Losses (`VERIFIED`):**
  - In `E0`, Stage 3 `raw_union` is **`100.00%`** (`1.000000`), losing `1.30 pp` to Stage 5 Top-8 truncation (`98.70%`) and another `2.60 pp` to `Q_0` gate closure (`96.10%`).
  - In `E1`/`E5`/`E6_tau_9_0_full_12_0`, gate closure drops to `1.95 pp` (`VAL1-057` opens gate via enriched `gsheets` metadata), lifting final Macro Recall@8 to **`96.97%`** (`3` improved, `1` regressed), at the cost of **`+14` negative-control false positives** (`1/152 -> 15/152`).
- **Why `E-2` Synonyms, `E-3` Decomposition & `E-4` Hierarchy Contributed Zero/Negative Gain on Dev Pool (`VERIFIED`):**
  - **`E-2`:** Fired accurately on `33` prompts (`SYN-ACR` & `SYN-PHR`), boosting Stage 1 `name@10` (`11.69% -> 12.34%`), yet `E-0` retrieval was already `100.00%` in Stage 3 union and `Q_0` gate shifts were `0/370` (zero misses recoverable without gate alteration).
  - **`E-3`:** Split `7 / 333` non-abstained prompts (`2.10%`); all `4` baseline Top-8 multi-skill misses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`) triggered `INVALID_CLAUSE` under the conservative D2 grammar (`159/370` total), preventing NMARRF from acting on any missed multi-skill query. Starvation fell `56 -> 55` skills when `w = 1.0`.
  - **`E-4`:** Equal-weight (`w_gsd = w_gen = 1.0`) family merging over uneven disjoint corpora (`68` vs `27`) flooded `34 / 72` Top-8 slots across `9` open GSD prompts with General skills (vs `5 / 72` in `E-0`), evicting `gsd-plan-phase` in `DEV-DIAG-022` (`-11.11 pp` GSD recall).
- **Pre-`AUTH-07` Risk (`HYPOTHESIS` / Extrapolation Warning):** Because `15/152 = 9.8684%` Dev FPR sits `0.13 pp` below the `10.0%` gate (`16/152 = 10.53%`), blind `Dev-Extension v1` (`<= 6/65 = 9.23%`) faces substantial FPR failure risk unless human governance reviews metadata selectivity vs `E-0`'s `0.66%` FPR prior to consuming `Dev-Extension v1`.
