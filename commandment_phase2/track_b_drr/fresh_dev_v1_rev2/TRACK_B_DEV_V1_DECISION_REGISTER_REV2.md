# THE COMMANDMENT — `TRACK_B_DEV_V1` HUMAN DECISION & AUTHORIZATION REGISTER (REVISION 2)

**Current Enacted Scope:** Corrective infrastructure engineering (`FDEV-01`–`FDEV-06`), Rev2 schemas/guides/templates, tightened validator, and self-contained synthetic verification **ONLY**.  
**Canonical Ledger Status:** `Decision Log v59` / `Manifest v61`, `AUTH-01`–`AUTH-11`, `Router v4`, `Frozen Router v5`, `DRR B0–B2-B`, and historical `N=370` artifacts remain untouched. Pre-correction `fresh_dev_v1/` remains preserved untouched as reference.

| Decision ID | Decision / Scope | Current State | Prerequisite / Conditions to Enact |
|---|---|---|---|
| **D-DEV-PREP-01** | Rev1 readiness infrastructure (`fresh_dev_v1`) | **SUPERSEDED BY REV2 FOR FUTURE EXECUTION (PRESERVED AS REFERENCE)** | Replaced for operational use by `fresh_dev_v1_rev2` after `FDEV-01`–`FDEV-06` audit findings. |
| **D-DEV-PREP-02** | Rev2 corrective dataset infrastructure (`fresh_dev_v1_rev2`, `FDEV-01`–`FDEV-06` + `CONS-01`–`CONS-03`) | **ENACTED (INFRASTRUCTURE & SYNTHETIC VERIFICATION ONLY)** | Self-contained `test_validate_track_b_dev_v1.py` and standalone export ZIP execution pass (`exit = 0`). |
| **D-DEV-AUTH-01** | Authorize external authoring of `400` prompts using `guides/EXTERNAL_AUTHOR_HANDOFF.md` | **PENDING HUMAN APPROVAL** | Authors receive ONLY sanitized `EXTERNAL_AUTHOR_HANDOFF.md` + canonical skill capabilities. |
| **D-DEV-OVL-01** | Issue signed authorization receipt for `--check-historical-overlap` | **PENDING HUMAN APPROVAL** | Receipt must pin only the 4 canonical historical dev files; `Dev-Extension v1` and confirmation suites remain strictly quarantined. |
| **D-DEV-ANNOT-01** | Authorize blind dual annotation (`BLIND_ANNOTATOR_HANDOFF.md`), adjudication (`INDEPENDENT_ADJUDICATOR_HANDOFF.md`), near-duplicate dispositions, and `--mode seal` receipt | **PENDING HUMAN APPROVAL** | Requires pairwise distinct 4-role execution, zero router outputs shared, and `validate_track_b_dev_v1.py --mode seal` `exit = 0`. |
| **D-DEV-EVAL-01** | Authorize executing the pre-frozen 5-cell comparison (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen Router v5`) on sealed `TRACK_B_DEV_V1` | **PENDING HUMAN APPROVAL** | Requires verified sealed manifest under Rev2 (`status == SEALED_FOR_AUTHORIZED_EVALUATION` + verified seal receipt SHA-256). |
| **D-DEV-CLARIFY-01** | Clarify whether `CROSS_PROVIDER_EDGE` `task_count` counts unsupported external sub-requests alongside supported ones | **PENDING CLARIFICATION (NON-BLOCKING)** | Currently `task_count >= 1` and `len(required_skill_ids) >= 1` are enforced uniformly. |
| **D-B3 / D-B4 / D-B5** | Optional `BM25F`, offline capability extraction, `B5` coverage selection | **DEFERRED** | Awaits `TRACK_B_DEV_V1` `B0`–`B2` evidence. |
| **D-B7 / AUTH-07+** | Independent qualification, `Dev-Extension v1`, `AUTH-08`–`11` | **BLOCKED / UNAPPROVED** | Strictly out of scope. |
