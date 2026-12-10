# The Commandment — Router v5 E-1 through E-4 Ablation Report (`AUTH-06`)

**Document Status:** `VERIFIED` (`AUTH-06` Isolated Component Ablations on `N = 370`, `N_req = 154`)  
**Telemetry:** [router_v5_auth06_experiment_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json)

---

## 1. Ablation Comparison Summary

| Config | Eligible? | Macro@8 | Single@8 | Multi@8 | CMSR@8 | Neg FPR (`act`) | CapGap (`act`) | P95 (`7599`, ms) | Deltas vs E-0 (`Imp / Reg`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`E0_baseline`** | Ref | `96.10%` (`0.961039`) | `97.03%` | `94.34%` | `90.57%` | `1/152` (`0.66%`) | `0/42` | `0.9086` | Reference |
| **`E1_metadata`** | **YES (`True`)** | **`96.97%`** (`0.969697`) | `98.02%` | `94.97%` | `92.45%` | **`15/152` (`9.87%`)** | `0/42` | `1.0847` | `+3` imp / `-1` reg; `+14` Neg FP |
| **`E2_synonyms`** | **NO (`False`)** | `96.10%` (`0.961039`) | `97.03%` | `94.34%` | `90.57%` | `1/152` (`0.66%`) | `0/42` | `1.4702` | `0` imp / `0` reg |
| **`E3_nmarrf_w_0_5`** | **NO (`False`)** | `96.10%` (`0.961039`) | `97.03%` | `94.34%` | `90.57%` | `1/152` (`0.66%`) | `0/42` | `1.1269` | `0` imp / `0` reg |
| **`E3_nmarrf_w_0_8`** | **NO (`False`)** | `96.10%` (`0.961039`) | `97.03%` | `94.34%` | `90.57%` | `1/152` (`0.66%`) | `0/42` | `1.1496` | `0` imp / `0` reg |
| **`E3_nmarrf_w_1_0`** | **NO (`False`)** | `96.10%` (`0.961039`) | `97.03%` | `94.34%` | `90.57%` | `1/152` (`0.66%`) | `0/42` | `1.1713` | `0` imp / `0` reg |
| **`E4_hierarchy`** | **NO (`False`)** | `95.45%` (`0.954545`) | `97.03%` | `92.45%` | `86.79%` | `1/152` (`0.66%`) | `0/42` | `1.8046` | `0` imp / `-2` reg |

---

## 2. Per-Experiment Scientific Analysis

### E-1 — Metadata Enrichment (`ELIGIBLE`)
- **Measured Gains (`VERIFIED`):** Stage 1 `meta@10` improved from `0.977273` (`97.73%`) to `0.982684` (`98.27%`). End-to-end Macro Recall@8 rose `+0.87 pp` to **`96.97%`**, recovering `DEV2-125`, `VAL1-057` (`gsheets` opened gate), and `VAL1-080` (`generative_ui` entered Top-8), while `CMSR@8` climbed `+1.89 pp` (`90.57% -> 92.45%`) and `CPRR@8` rose `+4.55 pp` (`86.36% -> 90.91%`, `0/22` GCP bleed). Total gate activations rose `170 -> 186 / 370`.
- **Measured Regression & Safety Cost (`VERIFIED`):** `DEV-DIAG-022` lost `gsd-plan-phase` via Top-8 competition, and **Negative-Control FPR spiked `+14` prompts (`1/152 = 0.66%` -> `15/152 = 9.8684%`)**, driven by enriched SKILL.md body vocabulary elevating `top_m_sc >= 9.0` (e.g. `PH2-003` at `21.99`, `PH2-005` at `20.76`) and consensus hits on generic software engineering negative controls (`8/40` in `Frozen_Phase2`, `2/12` in `Diagnostic_v1`, `2/60` in `Diagnostic_v2`, `3/40` in `Validation_v1`). Because `9.8684% <= 10.0%` and `CapGap == 0/42`, `E-1` passed Tier-1 eligibility cleanly, though with minimal safety margin (`0.13 pp`).

### E-2 — Synonym Expansion (`INELIGIBLE`)
- **Measured Telemetry (`VERIFIED`):** Synonym rules fired accurately on **`33 / 370` prompts** (`SYN-ACR-02/03/07/08`, `SYN-PHR-02/05/09/10/11/12/13`), raising Stage 1 `name@10` (`0.116883 -> 0.123377`). Under raw-`Q_0` operational gating (`AMD-D6-B`), `0` queries changed gate state; counterfactual expanded-`Q_0` gate shifts were also **`0 / 370`**.
- **Eligibility Determination:** Because `Stage 1 meta@10` (`0.977273`), `Stage 3 union` (`1.000000`), and `Macro@8` (`96.10%`) did not improve over `E-0` (`0` improvements, `0` regressions, `FPR = 1/152`, `CapGap = 0/42`), `E-2` did not satisfy Tier-1 eligibility (`False`).

### E-3 — Multi-Aspect Retrieval & NMARRF (`INELIGIBLE` Across `w = 0.5, 0.8, 1.0`)
- **Decomposition Distribution (`370` total):**
  - `EXTERNAL_PROVIDER_EARLY_ABSTAIN`: `37` | `INVALID_CLAUSE`: `159` | `NO_SEPARATOR`: `132` | `SUBORDINATE_WHILE`: `11` | `REJECT_NEGATION`: `9` | `REJECT_STRUCTURAL`: `8` | **`TWO_INDEPENDENT_CLAUSES` (`M=2`): `7`** (`PH2-056`, `DEV-DIAG-018`, `DEV2-098`, `DEV2-103`, `DEV2-111`, `DEV2-114`, `DEV2-121`) | `REJECT_SUBORDINATE`: `4` | `APPROACH_A_OVERFLOW`: `1` (`VAL1-081`) | `AMBIGUOUS_SHARED_TOOL`: `1` (`VAL1-067`) | `REJECT_QUOTED_SPAN`: `1` (`PH2-075`).
- **Starvation & Weight Sensitivity:** Across the `6` split prompts producing secondary-only candidates, `w=0.5` and `w=0.8` starved **`56` secondary-only skills** (`1` retained in Top-8), whereas `w=1.0` reduced starvation slightly to **`55` skills** (`2` retained in Top-8). Rule injection fired identically (`121` prompts).
- **Eligibility Determination:** All 4 `E-0` multi-skill misses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`) failed conservative `D2` clause parsing (`INVALID_CLAUSE`), and all 4 gate-closed misses remained closed (`M=0`). Consequently `Multi-Skill Macro Recall@8` remained unchanged at `94.34%` across all weights, making `w = 0.5, 0.8, 1.0` ineligible (`False`). (Tier-2 objective `>= 88.0%` was satisfied numerically by baseline `94.34%`, but `E-3` contributed `+0.00 pp` improvement.)

### E-4 — Hierarchical `68/27` GSD Routing (`INELIGIBLE`)
- **Measured Regression (`VERIFIED`):** `Macro@8` dropped `-0.65 pp` (`96.10% -> 95.45%`), `Multi@8` dropped `-1.89 pp` (`94.34% -> 92.45%`), `CMSR@8` dropped `-3.77 pp` (`90.57% -> 86.79%`), and **`GSD Macro@8` dropped `-11.11 pp` (`81.48% -> 70.37%`)**, while `NonGSD@8` stayed unchanged at `97.01%`, `FPR = 1/152`, `CapGap = 0/42`, and `family_boundary_miss_count = 0`.
- **Root Cause (`VERIFIED` in Telemetry):** Across the `9` open `has_gsd_intent == True` prompts (`72` Top-8 slots), `E-0` allocated **`67` GSD / `5` General** slots; under `E-4`'s equal-weight partition merge (`w_gsd = w_gen = 1.0`), `N=27` General candidates received identical reciprocal rank `1/(60+r)` to `N=68` GSD candidates and flooded **`34` General / `38` GSD** slots, displacing required secondary GSD skills (`DEV-DIAG-022`: `gsd-plan-phase` evicted). Fails both safety/non-regression (`95.45% < 96.10%`) and GSD discrimination objective -> **Ineligible**.
