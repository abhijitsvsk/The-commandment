# The Commandment — Router v5 E-0 Baseline Report (`AUTH-06`)

**Document Status:** `VERIFIED` (`AUTH-06` Historical Development Baseline)  
**Scope:** Exact reproduction of [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) (`E0_baseline`) across the verified Historical Development Pool (`N = 370`, `N_req = 154`) + canonical 8,000-invocation Dev latency schedule.  
**Runner & Machine-Readable Output:** [run_router_v5_dev_experiments.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/run_router_v5_dev_experiments.py), [router_v5_auth06_experiment_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json), [telemetry_E0_baseline.jsonl](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/telemetry_E0_baseline.jsonl).

---

## 1. Exact Router v4 Parity Check (`VERIFIED`)

- Executed `TheCommandmentRouterV4.route(q)` and `TheCommandmentRouterV5(E-0).route(q)` side-by-side over all `370` verified prompts comparing `decision`, `top8`, `effective_score`, `gate_active`, and `reason`.
- **Result:** **`370 / 370` exact matches (`0` mismatches)**. Hard invariant violations (`not gate_active and len(top8) > 0`): **`0`** (`status = VALID`).

---

## 2. Aggregate & Constituent Quantitative Results (`E0_baseline`)

| Metric | Unrounded Value | Exact Ratio / Count | Displayed % |
| :--- | :---: | :---: | :---: |
| **Macro Recall@8** | `0.961039` | sum `148.0 / 154` | **96.10%** |
| **Single-Skill Recall@8** | `0.970297` | `98 / 101` | **97.03%** |
| **Multi-Skill Recall@8** | `0.943396` | sum / `53` | **94.34%** |
| **CMSR@8** | `0.905660` | `48 / 53` | **90.57%** |
| **Coverage@8** | `0.974026` | `150 / 154` | **97.40%** |
| **Required Precision@8** | `0.167208` | macro over `154` | **16.72%** |
| **GSD / Non-GSD Recall@8** | `0.814815` / `0.970115` | `9` / `145` | **81.48% / 97.01%** |
| **Negative-Control FPR (`activation`)** | `0.006579` | **`1 / 152`** | **0.66%** |
| **Capability-Gap Injection (`activation`)** | `0.000000` | **`0 / 42`** | **0.00%** |
| **Cross-Provider CPRR@8 / GCP Bleed** | `0.863636` / `0` | `22` / **`0 / 22`** | **86.36% / 0.00%** |
| **Gate Active (total) / Empty Shortlist** | — | `170 / 370` / `0` | **45.95% / 0** |

### Constituent Breakdown (`E0_baseline`)
- **Frozen Phase 2 (`80`):** Macro `100.00%`, Neg FPR `0 / 40` (`0.00%`), CapGap `0 / 10` (`0.00%`).
- **Diagnostic v1 (`30`):** Macro `91.67%`, Neg FPR `0 / 12` (`0.00%`), CapGap `0 / 4` (`0.00%`).
- **Diagnostic v2 (`160`):** Macro `96.30%`, Neg FPR `0 / 60` (`0.00%`), CapGap `0 / 18` (`0.00%`).
- **Validation v1 (`100`):** Macro `94.81%`, Neg FPR `1 / 40` (`2.50%`), CapGap `0 / 10` (`0.00%`).

---

## 3. Seven-Stage Candidate Recall & Latency

| Stage | Unrounded | Displayed % | Latency (`8,000` Dev runs) | Nearest-Rank (ms) | Legacy (ms) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `1_meta_top10` | `0.977273` | **97.73%** | Cold-Start | `29.0704` | — |
| `1_full_top10` | `0.985931` | **98.59%** | Mean | `0.4564` | — |
| `1_name_top10` | `0.116883` | **11.69%** | P50 (`3999` / `4000`) | `0.4294` | `0.4294` |
| `2_dense_empty` | `0.000000` | **0.00%** | P90 (`7199` / `7200`) | `0.7126` | `0.7126` |
| `3_raw_union` | `1.000000` | **100.00%** | **P95 (`7599` / `7600`)** | **`0.9086`** | `0.9094` |
| `4_fused_top16` | `0.992424` | **99.24%** | P99 (`7919` / `7920`) | `1.5937` | `1.5937` |
| `5_raw_top8` / `6_postgate` / `7_final` | `0.987013` / `0.961039` / `0.961039` | **98.70% / 96.10% / 96.10%** | Max (`7999`) | `4.5051` | `4.5051` |

- **Diagnostic Baseline Error Taxonomy (`8` required misses, `1` negative FP):**
  - `4` gate-closed misses (`DEV-DIAG-023`, `DEV2-092`, `VAL1-052`, `VAL1-057`) -> explain exact `0.987013 - 0.961039 = 2.60 pp` gate loss (Stages 5 -> 6).
  - `4` multi-skill Top-8 truncation losses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`).
  - `1` consensus false positive (`VAL1-016`). Zero family boundary misses (`0`).
