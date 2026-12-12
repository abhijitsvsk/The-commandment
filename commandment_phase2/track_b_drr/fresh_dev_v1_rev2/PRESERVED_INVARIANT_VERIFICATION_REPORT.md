# PRESERVED BASELINE & UPSTREAM INVARIANT VERIFICATION REPORT

Verified after completion of `fresh_dev_v1_rev2/` corrective engineering (`2026-12-12`, Python `3.14.2`):

| Component | File / Artifact | Bytes | Verified SHA-256 | Status |
|---|---|---:|---|---|
| Router v4 (closed baseline) | `commandment_phase2/architecture_investigation/the_commandment_router_v4.py` | 20,760 | `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` | UNCHANGED |
| Canonical 95-skill metadata | `commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v4.json` | 48,245 | `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e` | UNCHANGED |
| Frozen Router v5 manifest | `commandment_phase2/router_v5/candidate_freeze_manifest_v5.json` | 3,427 | `4ed04983698e14b5ae6e42a130713fbdcbe2c829204a2de827b99ed2a4c53743` | UNCHANGED |
| AUTH-06 Artifact Manifest | `commandment_phase2/router_v5/experiments_auth06/v5_experiment_artifact_manifest.json` | 7,421 | `f4ce42d638a9824697fff4d1bd17ad5c1bdde061c5f51de1983330ea98e3d5a7` | UNCHANGED |
| DRR `B0–B2-B` Manifest | `commandment_phase2/track_b_drr/drr_implementation_manifest.json` | 3,143 | `d75bcb67b70cc41d0153c754d2cfac32daf78bbef7f52fd0c38b4af5eb75071c` | UNCHANGED |
| Track B Hist Regression Manifest | `commandment_phase2/track_b_drr/historical_regression/drr_historical_regression_artifact_manifest.json` | 3,713 | `b9f5cc070f64af6ac276f71d951bbd74360e9585947efe9a3a010221d99c74f5` | UNCHANGED |
| Pre-correction Rev1 Manifest | `commandment_phase2/track_b_drr/fresh_dev_v1/track_b_dev_v1_artifact_manifest.json` | 4,833 | `f34b04c447c9fe2e2dd38a336acc41f54dc28102ea4c7c05a819c60d0126633b` | UNCHANGED |
| Pre-correction Rev1 ZIP | `COMMANDMENT_TRACK_B_DEV_V1_READINESS_EXPORT.zip` | 112,343 | `bb2ec1e51439042262211c81d40be7b8ce29275cdd40f6a67410b3142d151e2d` | UNCHANGED |
| Disabled Production Hook | `.agents/hooks.json` | 1,077 | `14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae` | UNCHANGED / DISABLED |
| Git Branch / Push Anchor | `main...origin/main` | — | `f9f76e8e96d23d6962e8addcb0d8676a8e37dc2a1` | CLEAN BASELINE + ONLY UNTRACKED `fresh_dev_v1_rev2/` |

- Zero historical prompt files, `Dev-Extension v1`, or quarantined confirmation suites were modified or consumed during Rev2 engineering.
- Canonical `AUTH-01`–`AUTH-11` governance semantics and `Decision Log v59` / `Manifest v61` remain untouched.
