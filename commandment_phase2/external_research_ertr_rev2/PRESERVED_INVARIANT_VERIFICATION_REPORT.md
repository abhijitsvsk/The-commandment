# ERTR REVISION 2 — PRESERVED INVARIANT VERIFICATION REPORT

**Verification Date:** `2026-12-12`  
**Scope:** Cryptographic SHA-256 verification proving that ALL production configurations, router implementations, canonical scorers, Track B DRR `B0–B2-B` code, `TRACK_B_DEV_V1` Rev2 files, AND the entire original Rev1 ERTR archive & artifacts remain **100% byte-identical and untouched**.

---

## 1. Preserved Production, Router, & Governance Checksums (`12 / 12 MATCH`)

| Protected Artifact Path | Verified Expected / Preserved SHA-256 | Observed SHA-256 | Status |
|---|---|---|---|
| `.agents/hooks.json` (`enabled: false`) | `14928F5D5965299C5C78E879A97AECD61AFDFA04CB9906F0EC9A14D52EE8CCAE` | `14928F5D5965299C5C78E879A97AECD61AFDFA04CB9906F0EC9A14D52EE8CCAE` | **`MATCH`** |
| `commandment_phase2/architecture_investigation/the_commandment_router_v4.py` | `71503B3E22805FFFBBC22DFA4558F23D50AB178CA7BE58BC4257020B65C65F51` | `71503B3E22805FFFBBC22DFA4558F23D50AB178CA7BE58BC4257020B65C65F51` | **`MATCH`** |
| `commandment_phase2/router_v5/candidate_freeze_manifest_v5.json` | `4ED04983698E14B5AE6E42A130713FBDCBE2C829204A2DE827B99ED2A4C53743` | `4ED04983698E14B5AE6E42A130713FBDCBE2C829204A2DE827B99ED2A4C53743` | **`MATCH`** |
| `commandment_phase2/router_v5/the_commandment_router_v5.py` | `979A8FB7B98BF8916A3CF960918267D3DC6B0A00715F3E72A3ED6A198A40CE4F` | `979A8FB7B98BF8916A3CF960918267D3DC6B0A00715F3E72A3ED6A198A40CE4F` | **`MATCH`** |
| `commandment_phase2/router_v5/score_router_v5.py` | `778BA57CFC3C0BABE220005B61B7F4FDA3CADCA6C89467EFA43C741EE2E935DC` | `778BA57CFC3C0BABE220005B61B7F4FDA3CADCA6C89467EFA43C741EE2E935DC` | **`MATCH`** |
| `commandment_phase2/track_b_drr/drr_gate.py` | `551FCF2D5B0CAF8BB30933279E1C75816F42C471C686975C8AABEAB721A44BFC` | `551FCF2D5B0CAF8BB30933279E1C75816F42C471C686975C8AABEAB721A44BFC` | **`MATCH`** |
| `commandment_phase2/track_b_drr/drr_fusion.py` | `2D0A514875474EADFFFD07D0F6B9D6088E58700BED3CEA45FB3C5B20A5015651` | `2D0A514875474EADFFFD07D0F6B9D6088E58700BED3CEA45FB3C5B20A5015651` | **`MATCH`** |
| `commandment_phase2/track_b_drr/drr_router.py` | `B04998F254B946535D09698F298BA9F3203331C9EC63DF13CB5AA41C93E938C6` | `B04998F254B946535D09698F298BA9F3203331C9EC63DF13CB5AA41C93E938C6` | **`MATCH`** |
| `commandment_phase2/track_b_drr/drr_config.json` | `18C4FB6D47B044895F02B713D90CAFFD434FE5127AA629221D4FB30D0449D032` | `18C4FB6D47B044895F02B713D90CAFFD434FE5127AA629221D4FB30D0449D032` | **`MATCH`** |
| `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/validate_track_b_dev_v1.py` | `FB4AA017300C268218B3BE70B4519C0B2A07D9699F7E13A87C3634C1B71175C6` | `FB4AA017300C268218B3BE70B4519C0B2A07D9699F7E13A87C3634C1B71175C6` | **`MATCH`** |
| `commandment_phase2/external_research_ertr/ertr_artifact_manifest.json` | `F1CFD607F0EA14C18FB5E90478EA4C88177CC361AFD853D8ADC5929C19B94D63` | `F1CFD607F0EA14C18FB5E90478EA4C88177CC361AFD853D8ADC5929C19B94D63` | **`MATCH`** |
| `COMMANDMENT_ERTR_COMPREHENSIVE_RESEARCH_EXPORT.zip` | `AD1E626C9830AED7F0CF71FA3E128FA1E2D8A7B5A56F87E35C655FD0A01E1F20` | `AD1E626C9830AED7F0CF71FA3E128FA1E2D8A7B5A56F87E35C655FD0A01E1F20` | **`MATCH`** |

---

## 2. Original Rev1 Artifact Tree Integrity (`21 / 21 MATCH`)

Verified all `21` artifact entries enumerated in [ertr_artifact_manifest.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ertr_artifact_manifest.json) individually:
- **`REV1_21_ARTIFACTS_CHECKED = 21`**
- **`MISMATCHES = 0`**

---

## 3. Quarantine & Execution Compliance Statement

- Zero dataset prompts or labels authored.
- Zero historical (`N=370`), fresh (`TRACK_B_DEV_V1`), `Dev-Extension v1`, or confirmation corpus evaluations executed.
- Zero restricted or quarantined datasets accessed or hashed.
- Production hooks in `.agents/hooks.json` remain strictly disabled (`"enabled": false`).
