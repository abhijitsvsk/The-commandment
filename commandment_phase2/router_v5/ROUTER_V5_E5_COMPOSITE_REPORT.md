# The Commandment — Router v5 E-5 Composite Report (`AUTH-06`)

**Document Status:** `VERIFIED` (`AUTH-06` Preregistered Incremental Composition on `N = 370`, `N_req = 154`)  
**Machine-Readable Results:** [router_v5_auth06_experiment_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json), [telemetry_E5_step_E-1.jsonl](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/telemetry_E5_step_E-1.jsonl).

---

## 1. Eligibility Gating Into E-5

Under preregistered Tier-1 eligibility ([score_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/score_router_v5.py)):
- **`E-1` (`E1_metadata`):** **`ELIGIBLE` (`True`)** — `Macro@8 = 96.97% >= 96.10%`, `FPR = 15/152 = 9.87% <= 10.0%`, `CapGap = 0/42`, `Stage 1 meta@10 = 0.982684 > 0.977273`.
- **`E-2` (`E2_synonyms`):** **`INELIGIBLE` (`False`)** — `Stage 1 meta@10`, `Stage 3 union`, and `Macro@8` unchanged vs `E-0` (`0` improvements).
- **`E-3` (`E3_nmarrf_w_*`):** **`INELIGIBLE` (`False`)** — `Multi@8 = 94.34%` unchanged across `{0.5, 0.8, 1.0}`.
- **`E-4` (`E4_hierarchy`):** **`INELIGIBLE` (`False`)** — `Macro@8` regressed (`95.45% < 96.10%`) and `GSD@8` regressed (`70.37% < 81.48%`).

Consequently, per prompt discipline ("Compose only independently eligible interventions in the approved order; do not force all interventions into the final candidate"), **only `E-1` entered sequential `E-5` composition** (`ordered_additions = [("E-1", {"use_enriched_meta": True})]`).

---

## 2. E-5 Step Outcome & Metrics (`E5_step_E-1`)

- **Step Decision:** **`ACCEPT`** (`E5_step_E-1` selected; `mode = COMPOSITE_ACCEPTED`; identical in runtime flags to `E1_metadata`).
- **Observed Metrics vs Tier-2 Objective (`Macro Recall@8 >= 90.0%` on `N_req=154`):**
  - `Macro Recall@8`: **`96.97%` (`0.969697`)** (`+0.87 pp` vs `E-0`; exceeds `>= 90.0%` objective)
  - `Single@8`: **`98.02%` (`99 / 101`)** | `Multi@8`: **`94.97%` (`0.949686`)** | `CMSR@8`: **`92.45%` (`49 / 53`)**
  - `Coverage@8`: **`98.05%` (`151 / 154`)** | `GSD@8`: **`81.48%`** | `NonGSD@8`: **`97.93%`**
  - `Negative FPR`: **`9.87%` (`15 / 152`, unrounded `0.098684`)** | `CapGap`: **`0.00%` (`0 / 42`)**
  - `CPRR@8` / `GCP Bleed`: **`90.91%` / `0 / 22`** | `Hard Violations`: **`0`** | `Boundary Misses`: **`0`**
  - **Latency (`8,000` Dev runs):** Cold-Start `31.5526 ms`, Mean `0.5240 ms`, P50 (`L[3999]`) `0.4880 ms`, **P95 (`L[7599]`) `1.0820 ms`** (legacy `L[7600]`: `1.0829 ms`), P99 (`L[7919]`) `1.6640 ms`, Max (`L[7999]`) `5.3123 ms`.
- **Note on Hierarchy Retention:** Because `D7` was ineligible in `E-4`, `use_hierarchy = False` in `E-5`; therefore all unsplit `M=0` queries in `E-5` retain baseline global `97/95` v4-parity ranking consistent with Spec §6.1.
