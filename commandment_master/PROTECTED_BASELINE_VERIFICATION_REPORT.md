# The Commandment — Protected Baseline Verification Report (`MP-P0-02`)

**Document Identifier:** `commandment_master/PROTECTED_BASELINE_VERIFICATION_REPORT.md`  
**Task Scope:** `MP-P0-02` (`2026-12-12`)

## 1. Immutable Protected Artifacts Checksum Verification (`19 / 19 MATCH`)

| Protected Artifact | Bytes | Observed SHA-256 | Baseline Status |
|---|---:|---|---|
| `.agents/hooks.json` | 1,077 | `14928F5D5965299C5C78E879A97AECD61AFDFA04CB9906F0EC9A14D52EE8CCAE` | **MATCH** |
| `commandment_phase2/architecture_investigation/the_commandment_router_v4.py` | 20,760 | `71503B3E22805FFFBBC22DFA4558F23D50AB178CA7BE58BC4257020B65C65F51` | **MATCH** |
| `commandment_phase2/router_v5/the_commandment_router_v5.py` | 32,481 | `979A8FB7B98BF8916A3CF960918267D3DC6B0A00715F3E72A3ED6A198A40CE4F` | **MATCH** |
| `commandment_phase2/router_v5/candidate_freeze_manifest_v5.json` | 3,427 | `4ED04983698E14B5AE6E42A130713FBDCBE2C829204A2DE827B99ED2A4C53743` | **MATCH** |
| `commandment_phase2/router_v5/score_router_v5.py` | 12,338 | `778BA57CFC3C0BABE220005B61B7F4FDA3CADCA6C89467EFA43C741EE2E935DC` | **MATCH** |
| `commandment_phase2/track_b_drr/drr_router.py` | 7,325 | `B04998F254B946535D09698F298BA9F3203331C9EC63DF13CB5AA41C93E938C6` | **MATCH** |
| `commandment_phase2/track_b_drr/drr_gate.py` | 20,317 | `551FCF2D5B0CAF8BB30933279E1C75816F42C471C686975C8AABEAB721A44BFC` | **MATCH** |
| `commandment_phase2/track_b_drr/drr_fusion.py` | 8,786 | `2D0A514875474EADFFFD07D0F6B9D6088E58700BED3CEA45FB3C5B20A5015651` | **MATCH** |
| `commandment_phase2/track_b_drr/drr_config.json` | 2,460 | `18C4FB6D47B044895F02B713D90CAFFD434FE5127AA629221D4FB30D0449D032` | **MATCH** |
| `route6_math_engine/math_engine.py` | 55,956 | `D0FEAB4461B7F583AF038F58DFE69D40AC31028B89555BF6FBE908C454B1C410` | **MATCH** |
| `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/validate_track_b_dev_v1.py` | 59,597 | `FB4AA017300C268218B3BE70B4519C0B2A07D9699F7E13A87C3634C1B71175C6` | **MATCH** |
| `commandment_phase2/track_b_drr/fresh_dev_v1_rev2_closure/trust_boundary_closure.py` | 15,927 | `CF389A7360878E6CF6671DCB0D0C764AD67A4E05D769FB2278CA74B899A9D5CB` | **MATCH** |
| `commandment_phase2/controlled_engineering_transition/trusted_eval_preflight.py` | 27,615 | `16394A227AD64CE8D25DF984618441851C98E87B91CA128CEE9AFF188485D064` | **MATCH** |
| `commandment_phase2/controlled_engineering_transition/r1_r2_isolated_research.py` | 18,695 | `DB0C695D5FF22274C9BCCC5F2551EBEC3067179E90AD47CCECCE0EB9D4AB1BFA` | **MATCH** |
| `COMMANDMENT_CONTROLLED_ENGINEERING_TRANSITION_EXPORT.zip` | 31,831 | `FE0695144884C067D97FCD98677C7420BEB5379F783EBF666F707C9978AAD847` | **MATCH** |
| `COMMANDMENT_MASTER_PROJECT_STATE_AUDIT_EXPORT.zip` | 42,948 | `4C9DCBC71060D51A3F013274C3E660A06B6EA47295622F1590007114C80E478C` | **MATCH** |
| `PROJECT_DECISIONS_AND_GUARDRAILS.md` | 8,519 | `61B39D3459B030C2000FB49AF4DCF36BD52FD2F065F510DB6ED39D040E839B0A` | **MATCH** |
| `commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v59.md` | 428,584 | `B24A55C9E910D9D6E103E84B5EE91A7A9BC8F7E9D1898D28AC8ED6FBB782E267` | **MATCH** |
| `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json` | 5,634 | `F52D27C49D45217E97184E8798D7DC969BA4BCAE60BCE73E6E91F400DC47EB83` | **MATCH** |

## 2. Authorized `MP-P0-02` Repository Checkpoint Modifications

| Modified Tracked File | Bytes | Observed SHA-256 | Authorization Scope |
|---|---:|---|---|
| `.gitignore` | 2,300 | `D72013D7792D35F57022F396DD68059704067C0F07CBF7CC5ADFFD6FCB5A5E29` | **Authorized in `MP-P0-02`** |
| `CHANGELOG.md` | 14,817 | `FA5949546255C51C07B34A56BED5A04C9A5C13DABF0EDB5CE3471C1E2B85816B` | **Authorized in `MP-P0-02`** |

## 3. Boundary Compliance Summary (`VERIFIED`)

- Zero edits to Router v4, Frozen Router v5, DRR `B0–B2-B`, `score_router_v5.py`, `.agents/hooks.json` (`enabled: false`), governance decision logs, or datasets.
- Zero quarantined datasets (`phase1_7_confirmation/*`, `blind_confirmation_*`, `dev_extension_*`, `annotation_batches/*`) accessed, opened, or staged.
