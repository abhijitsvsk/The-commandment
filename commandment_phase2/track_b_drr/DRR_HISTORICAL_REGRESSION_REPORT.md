# THE COMMANDMENT — TRACK B DRR HISTORICAL REGRESSION REPORT (`N = 370`)

**Authorization Receipt:** [track_b_historical_regression_auth_receipt.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/track_b_historical_regression_auth_receipt.json) (`TRACK-B-AUTH-HIST-REG-2026-12-09`)  
**Frozen Protocol:** [DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL_REV2.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL_REV2.md) (SHA-256 `aa0f0c285c927fde5e0da5281c4db90ab31b87ff4e41a87adc6b76cb9ab15669`)  
**Machine-Readable Results:** [drr_historical_regression_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/historical_regression/drr_historical_regression_results.json) (SHA-256 `d2c09cc79c354c193322bcda41fedf52b2fbaff143679f7f5828794a1f99aaad`)  
**Notice:** Results below evaluate historical regression on the authorized $N=370$ pool only. Per `PROTOCOL.md`, they are **diagnostic/regression evidence only** and **not** independent qualification.

---

## 1. Dataset Reconciliation & Quarantine-Boundary Summary

- **Partition Reconciliation (`80 / 30 / 160 / 100`):** Verified 1:1 prompt–label correspondence and exact SHA-256 checksums across all 8 allowlisted files:
  - `Frozen_Phase2`: **80** (`40` Neg, `15` Single, `10` Multi, `10` CapGap, `5` Cross; $N_{\text{req}} = 25$)
  - `Diagnostic_v1`: **30** (`12` Neg, `8` Single, `4` Multi, `4` CapGap, `2` Cross; $N_{\text{req}} = 12$)
  - `Diagnostic_v2`: **160** (`60` Neg, `48` Single, `24` Multi, `18` CapGap, `10` Cross; $N_{\text{req}} = 72$)
  - `Validation_v1`: **100** (`40` Neg, `30` Single, `15` Multi, `10` CapGap, `5` Cross; $N_{\text{req}} = 45$)
  - **Total:** **$N = 370$**, **$N_{\text{req}} = 154$** (`101` Single, `53` Multi, `152` Neg, `42` CapGap, `22` Cross).
- **Quarantine Compliance:** Zero restricted files (`Dev-Extension v1`, quarantined confirmation suites) were opened, read, hashed, or compared.

---

## 2. Mandatory Parity & Safety Invariant Checks (`370 / 370` Passed)

| Invariant Check | Verified Scope | Observed Mismatches | Status |
|---|---|---|---|
| `B0` vs live Router v4 (`71503b3e...`) 5-key output | All `370` prompts | `0 / 370` | **`PASS`** |
| `B0` vs AUTH-06 `E0_baseline` telemetry 5-key output | All `370` prompts | `0 / 370` | **`PASS`** |
| Cross-cell identical `gate_active` across `B0, B1, B2-A, B2-B` | All `370` prompts (`170` open, `200` closed) | `0 / 370` | **`PASS`** |
| Cross-cell identical internal `gate_reason` (`RULE=121`, `CONSENSUS=39`, `META=10`, `GATE_CLOSED=163`, `EXTERNAL_PROVIDER_UNSUPPORTED=37`) | All `370` prompts | `0 / 370` | **`PASS`** |
| Closed-gate empty shortlist (`not gate_active => top8 == []`) | All `370` prompts × `4` cells (`1,480` checks) | `0` | **`PASS`** |
| Gate-open empty shortlist (`gate_active and len(top8) == 0`) | All `4` cells (`0` occurrences on dev pool) | `0` violations | **`PASS`** |
| Unique cataloged `<= 8` canonical skill IDs & suppressors | All `4` cells (`370` prompts each) | `0` | **`PASS`** |

---

## 3. Aggregate Metrics & Comparison Against `AUTH-06`

All figures use canonical `score_router_v5.py` definitions (`activation = gate_active OR len(top8) > 0`). Exact rational fractions are printed alongside 6-decimal unrounded proportions (`N=370`, `N_req=154`, `Neg=152`, `CapGap=42`, `Cross=22`).

| Metric | `B0` (Orig + RRF) | `B1` (Enriched + RRF) | **`B2-A` (Orig + Score)** | `B2-B` (Enriched + Score) | `AUTH-06 E1` (Unisolated Meta) | `AUTH-06 Frozen E6` |
|---|---|---|---|---|---|---|
| **Macro Recall@8 (`N=154`)** | `74/77` (**0.961039**, 96.1039%) | `445/462` (**0.963203**, 96.3203%) | **`893/924` (0.966450, 96.6450%)** | `445/462` (**0.963203**, 96.3203%) | 0.969697 (96.9697%) | 0.969697 (96.9697%) |
| **Single-Skill Recall (`N=101`)** | `98/101` (0.970297) | `98/101` (0.970297) | `98/101` (0.970297) | `98/101` (0.970297) | 0.980198 | 0.980198 |
| **Multi-Skill Recall (`N=53`)** | `50/53` (0.943396) | `151/159` (0.949686) | **`305/318` (0.959119)** | `151/159` (0.949686) | 0.949686 | 0.949686 |
| **CMSR@8 (`N=53`)** | `48/53` (0.905660) | `49/53` (0.924528) | **`50/53` (0.943396)** | `49/53` (0.924528) | 0.924528 | 0.924528 |
| **Coverage@8 (`N=154`)** | `150/154` (0.974026) | `150/154` (0.974026) | `150/154` (0.974026) | `150/154` (0.974026) | 0.974026 | 0.974026 |
| **Required Precision@8 (`N=154`)** | 0.167208 | 0.168019 | **0.168831** | 0.168019 | 0.168506 | 0.168506 |
| **GSD Recall@8 (`N=9`)** | `22/27` (0.814815) | `22/27` (0.814815) | **`47/54` (0.870370)** | `22/27` (0.814815) | 0.814815 | 0.814815 |
| **Non-GSD Recall@8 (`N=145`)** | 0.970115 | 0.972414 | 0.972414 | 0.972414 | 0.979310 | 0.979310 |
| **Negative-Control FPR (`N=152`)** | **`1/152` (0.006579, 0.6579%)** | **`1/152` (0.006579, 0.6579%)** | **`1/152` (0.006579, 0.6579%)** | **`1/152` (0.006579, 0.6579%)** | `15/152` (**0.098684, 9.8684%**) | `15/152` (**0.098684, 9.8684%**) |
| **Capability-Gap Injection (`N=42`)** | `0/42` (**0.000000**) | `0/42` (**0.000000**) | `0/42` (**0.000000**) | `0/42` (**0.000000**) | `0/42` (0.000000) | `0/42` (0.000000) |
| **CPRR@8 (`N=22`) / GCP Bleed** | `19/22` (0.863636) / `0` | `19/22` (0.863636) / `0` | `19/22` (0.863636) / `0` | `19/22` (0.863636) / `0` | `20/22` (0.909091) / `0` | `20/22` (0.909091) / `0` |
| **Latency P95 (`idx 7732`, ms)** | 7.7268 | 6.2882 | **3.1305** | 9.6791 | 1.0847 | 1.2807 |

*(Exact rational note: `74/77 = 148/154`, `445/462 = (148 + 1/3)/154`, `893/924 = (148 + 5/6)/154`.)*

---

## 4. Constituent Benchmark Breakdown (`Frozen_Phase2=80`, `Diag_v1=30`, `Diag_v2=160`, `Val_v1=100`)

| Constituent Dataset | Metric | `B0` | `B1` | `B2-A` | `B2-B` |
|---|---|---|---|---|---|
| `Frozen_Phase2` (`N=80`, `N_req=25`) | Macro / CMSR / FPR | `1.0000` / `1.0000` / `0/40` | `1.0000` / `1.0000` / `0/40` | `1.0000` / `1.0000` / `0/40` | `1.0000` / `1.0000` / `0/40` |
| `Diagnostic_v1` (`N=30`, `N_req=12`) | Macro / CMSR / FPR | **`11/12` (0.9167)** / `0.7500` / `0/12` | `7/8` (0.8750) / `0.5000` / `0/12` | **`11/12` (0.9167)** / `0.7500` / `0/12` | `7/8` (0.8750) / `0.5000` / `0/12` |
| `Diagnostic_v2` (`N=160`, `N_req=72`) | Macro / CMSR / FPR | `26/27` (0.9630) / `0.8750` / `0/60` | `419/432` (0.9699) / `0.9167` / `0/60` | `419/432` (0.9699) / `0.9167` / `0/60` | `419/432` (0.9699) / `0.9167` / `0/60` |
| `Validation_v1` (`N=100`, `N_req=45`) | Macro / CMSR / FPR | `128/135` (0.9481) / `0.9333` / `1/40` | **`43/45` (0.9556)** / **`1.0000`** / `1/40` | **`43/45` (0.9556)** / **`1.0000`** / `1/40` | **`43/45` (0.9556)** / **`1.0000`** / `1/40` |

---

## 5. Headline Regression Takeaways

1. **Frozen-Gate Isolation Completely Eliminated the `E-1` FPR Spike:** Decoupling enriched retrieval from the frozen raw-`Q0` gate kept `Negative-Control FPR = 1/152 (0.6579%)` and `CapGap = 0/42 (0.0000%)` across all four configurations, preventing all `14` `AUTH-06` `E-1` metadata false positives.
2. **Exact Score-Aware Fusion Alone (`B2-A`) Strictly Dominated:** Replacing RRF with exact magnitude-normalized score fusion on original v4 metadata (`B2-A`) lifted Macro Recall@8 to `96.6450%` (`+0.5411 pp`), Multi-Skill Recall to `95.9119%` (`+1.5723 pp`), CMSR@8 to `94.3396%` (`+3.7736 pp`), and GSD Recall to `87.0370%` (`+5.5556 pp`), with `0` prompt regressions and the lowest P95 latency (`3.1305 ms`).
3. **Sub-Additive Metadata Interaction:** Adding enriched v5 metadata (`B1` or `B2-B`) erased the `DEV-DIAG-022` GSD advantage (losing `gsd-plan-phase` on `Diagnostic_v1`) while adding zero net improvement over `B2-A`.
