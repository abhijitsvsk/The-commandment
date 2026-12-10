# The Commandment — Router v5 AUTH-07 Readiness Report

**Document Status:** `AUTH-06 COMPLETE — AUTH-07 BLOCKED PENDING EXTERNAL DATASET DELIVERY & HUMAN RISK REVIEW`  
**Selected Freeze Candidate:** `E6_tau_9_0_full_12_0` ([candidate_freeze_manifest_v5.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/candidate_freeze_manifest_v5.json))  
**Controlling Governance:** [phase1_6_calibration_decision_log_v59.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v59.md), [phase1_6_calibration_manifest_v61.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v61.json)

---

## 1. Candidate Freeze Status (`VERIFIED` Dev Feasibility — `NOT` Qualified)

Under the preregistered `AUTH-06` selection criteria ([score_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/score_router_v5.py)):
- **Selected Config:** `E6_tau_9_0_full_12_0` (`use_enriched_meta = True`, `use_synonyms = False`, `use_decomposition = False`, `use_hierarchy = False`, `tau_meta = 9.0`, `consensus_meta_min = 6.0`, `full_consensus_min = 12.0`).
- **Observed `N = 370` Dev Pool Performance:**
  - `Macro Recall@8`: **`96.97%`** (`>= 90.0%` pass)
  - `Negative FPR`: **`15 / 152 = 9.8684%`** (`<= 10.0%` pass)
  - `CapGap Injection`: **`0 / 42 = 0.00%`** (`== 0.0%` pass)
  - `P95 Latency`: **`1.2807 ms`** (`< 50.0 ms` strict pass)

---

## 2. Explicit Scientific Advisory & Risk Disclosure Before Consuming `Dev-Extension v1`

1. **Narrow Dev FPR Margin (`VERIFIED`):** Although `E6_tau_9_0_full_12_0` satisfies `FPR <= 10.0%` on the historical Dev Pool (`15/152 = 9.8684%`), `E-1` metadata enrichment increased false positives by **15x** (`1/152 -> 15/152`, specifically `8/40 = 20.0%` in `Frozen_Phase2`), leaving zero practical headroom before blind `Dev-Extension v1` (`<= 6/65 = 9.23%`).
2. **Historical Dev Pool Non-Independence (`VERIFIED`):** Passing `N = 370` does **not** prove independent generalization.
3. **One-Shot Non-Renewable Consumption (`BLOCKED` until `AUTH-07`):** Because `E-7` permanently consumes `Dev-Extension v1` with zero post-run tuning allowed, human governance should review the `15/152` negative-control FPR risk (vs `E-0`'s `1/152` FPR / `96.10%` Dev Macro) before granting **`AUTH-07`**.

---

## 3. Blockers Before `AUTH-07` Execution

- [ ] **External `Dev-Extension v1` Delivery (`AUTH-03`):** Dataset (`N = 150`: `65/35/25/15/10`) is not yet delivered or sealed in workspace.
- [ ] **Human Review of Dev Results & Explicit `AUTH-07` Grant:** Required before running `E-7`.
- **Invariants Preserved:** `AUTH-08..11` strictly **BLOCKED**, quarantined confirmation suites v2–v4 untouched, [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) unchanged (`71503b3e...`), `.agents/hooks.json` `enabled = false`.
