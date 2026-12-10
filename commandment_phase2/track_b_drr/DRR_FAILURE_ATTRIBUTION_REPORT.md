# THE COMMANDMENT — TRACK B DRR FAILURE ATTRIBUTION REPORT (`N = 370`)

**Source Evidence:** [drr_historical_regression_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/historical_regression/drr_historical_regression_results.json) & local telemetry `telemetry_drr_{B0,B1,B2-A,B2-B}.jsonl`.  
**Governance Compliance:** Attribution findings are reported strictly diagnostically; zero threshold/weight tuning or retries were executed.

---

## 1. Track A Non-Gate Multi-Skill Misses (`4` Benchmark Prompts)

In Track A (`E-0`–`E-3`), all `4` open multi-skill misses failed regex decomposition (`INVALID_CLAUSE`) and lost secondary skills during RRF Top-8 truncation. Here is how sealed `B0`–`B2-B` (with **no** query decomposition or synonyms) performed on each:

| Prompt ID | Dataset | Required Skills | `B0` (Orig + RRF) | `B1` (Enriched + RRF) | **`B2-A` (Orig + Score)** | `B2-B` (Enriched + Score) | Attribution |
|---|---|---|---|---|---|---|---|
| **`DEV2-125`** | `Diagnostic_v2` | `['gsd-execute-phase', 'gsd-plan-phase']` | **MISS `gsd-execute-phase`** (`1/2`) | **PASS** (`2/2`, `#2`) | **PASS** (`2/2`, **`#3`**, $S=527809/1580415$) | **PASS** (`2/2`, `#2`, $S=3/5$) | **Resolved by score preservation OR enriched metadata.** In `B0`, RRF rank reciprocals drowned `gsd-execute-phase` behind flat GSD rank-neighbors; `B2-A` preserved its high exact normalized BM25 magnitude into `#3`. |
| **`VAL1-080`** | `Validation_v1` | `['generative_ui', 'google-antigravity-sdk', 'plugin']` | **MISS `generative_ui`** (`2/3`) | **PASS** (`3/3`) | **PASS** (`3/3`) | **PASS** (`3/3`) | **Resolved by score preservation OR enriched metadata.** Exact BM25 magnitude normalization (`B2-A`) promoted `generative_ui` directly into Top-8 without enriched tokens. |
| **`DEV2-127`** | `Diagnostic_v2` | `['gsd-new-milestone', 'gsd-plan-phase']` | **MISS `gsd-plan-phase`** (`1/2`) | **MISS `gsd-plan-phase`** (`1/2`) | **MISS `gsd-plan-phase`** (`1/2`) | **MISS `gsd-plan-phase`** (`1/2`) | **Unresolved without B3/B5.** `gsd-new-milestone` rule (`S=3/5`) dominates while `67` other `gsd-*` planning/milestone skills crowd slots `#2–#8` on unigrams (`gsd-add-phase`, `gsd-milestone-summary`, `gsd-autonomous`). |
| **`DEV2-132`** | `Diagnostic_v2` | `['gsd-code-review', 'gsd-execute-phase', 'gsd-plan-phase']` | **MISS `gsd-code-review`, `gsd-plan-phase`** (`1/3`) | **MISS both** (`1/3`) | **MISS both** (`1/3`) | **MISS both** (`1/3`) | **Unresolved without B3/B5.** Single-query BM25 lacks multi-requirement capability alignment (`DEV2-132` expresses 3 distinct tasks; rule fired only `gsd-execute-phase`). |

---

## 2. Track A Enriched-Metadata Regressions & Gains

### 2.1 `DEV-DIAG-022` (`REQUIRED_MULTI`, `Diagnostic_v1`): Why `B2-A` Succeeded Where `B1` and `B2-B` Regressed
- **Required Skills:** `['gsd-plan-phase', 'gsd-execute-phase']` (`rule_active = True`, rule fired `gsd-execute-phase` only).
- **`B0` (`Orig + RRF`):** Kept `gsd-plan-phase` at **`#5`** (`['gsd-execute-phase', 'gsd-milestone-summary', 'gsd-autonomous', 'gsd-add-phase', 'gsd-plan-phase', ...]`).
- **`B2-A` (`Orig + Score`):** Promoted `gsd-plan-phase` from **`#5` to `#3`**: rule-matched `gsd-execute-phase` anchored `#1` (`16451/41105` $\approx 0.4002$), followed by non-rule top candidates `#2 gsd-milestone-summary` (`9539458541/20659948470` $\approx 0.4617$) and `#3 gsd-plan-phase` (`531893/1256535` $\approx 0.4233$), outperforming `gsd-add-phase` (`#4`) and `gsd-autonomous` (`#5`).
- **`B1` & `B2-B` (`Enriched`):** Injecting enriched `SKILL.md` tokens raised competitor GSD workflows (`gsd-insert-phase`, `gsd-session-report`, `gsd-forensics`, `gsd-fast`, `gsd-stats`) into `#4–#8`, **displacing required `gsd-plan-phase` out of Top-8** under both RRF (`B1`) and Score-Aware Fusion (`B2-B`).

### 2.2 All `14` Track A `E-1` Newly Activated Negative Controls (`100%` Eliminated)
Across all `14` prompts where Track A `E-1` triggered false negative activations (`DEV-DIAG-004`, `DEV-DIAG-007`, `DEV2-010`, `DEV2-017`, `PH2-003`, `PH2-005`, `PH2-017`, `PH2-028`, `PH2-032`, `PH2-034`, `PH2-036`, `PH2-040`, `VAL1-010`, `VAL1-011`):
- **DRR Status (`B0`, `B1`, `B2-A`, `B2-B`):** **`14 / 14` = `GATE_CLOSED` (`activation = False`)**. Freezing the raw-`Q0` original gate cleanly blocks enriched-metadata contamination from ever opening the gate (`FPR = 1/152 = 0.6579%` vs `15/152 = 9.8684%`).

### 2.3 Remaining Gate-Closed Misses & `PH2-075` Capability Gap
- **Gate-Closed Required Misses (`5` total across `370`):**
  - `VAL1-057` (`REQUIRED_SINGLE`: `['gsheets']`), `DEV2-156` (`CROSS_PROVIDER_EDGE`: `['google-cloud-recipe-onboarding', 'retrieving-developer-knowledge']`), `DEV-DIAG-023` (`REQUIRED_MULTI`: `['reverse-engineer-anything', 'troubleshooting']`), `DEV2-092` (`REQUIRED_SINGLE`: `['gcloud']`), and `VAL1-052` (`REQUIRED_SINGLE`: `['chrome-devtools']`).
  - Because `B0`–`B2-B` intentionally keep the frozen v4 raw-`Q0` gate unchanged (`D-B1`), all `5` remain `GATE_CLOSED` (accounting for the `-0.3247 pp` recall gap relative to `AUTH-06` `E-1`, in exchange for eliminating `14` false positives). Recovering these safely belongs to calibrated `B3`/`B6` gate research only after `D-B4`/`D-B6`.
- **`PH2-075` (`CAPABILITY_GAP`):** Remains `GATE_CLOSED` (`0/42 = 0.0000%` CapGap) across all `4` DRR cells, compared with `1/42` instability in relaxed Track A `E-6`.
