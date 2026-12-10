# THE COMMANDMENT — `TRACK_B_DEV_V1` HUMAN DECISION & AUTHORIZATION REGISTER

**Current Enacted Scope:** Preparation of protocol, authoring/annotation/adjudication guides, JSON schemas, empty templates, validator script, synthetic validator suite, and frozen pre-evaluation comparison matrix **ONLY**.  
**Canonical Ledger Status:** Track A `Decision Log v59` / `Manifest v61` and `AUTH-01` through `AUTH-11` remain untouched.

| Decision ID | Decision / Scope | Current State | Prerequisite / Conditions to Enact |
|---|---|---|---|
| **D-DEV-PREP-01** | Fresh dataset protocol `TRACK_B_DEV_V1`, schemas, empty templates, validator, and frozen 5-cell evaluation matrix | **ENACTED (SYNTHETIC READINESS ONLY)** | Completed under current user instruction; synthetic validator tests passing. |
| **D-DEV-AUTH-01** | Authorize external authoring of `400` fresh prompts (`60` ord neg, `60` hard neg, `100` single, `100` multi with `>=40` 3+ tasks, `50` cap gap, `30` cross-provider) | **PENDING HUMAN APPROVAL** | Must keep authors independent & blinded to historical failure logs, `Dev-Extension v1`, and quarantined confirmation sets. |
| **D-DEV-ANNOT-01** | Authorize dual blind human annotation and independent adjudication (`agree_unanimous` / `adjudicated`), plus strict validator seal (`--strict`) | **PENDING HUMAN APPROVAL** | Zero router outputs exposed to annotators/adjudicator; `validate_track_b_dev_v1.py` exit `0` + allowlist historical overlap check passed. |
| **D-DEV-EVAL-01** | Authorize executing the pre-registered 5-cell evaluation (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen v5`) on sealed `TRACK_B_DEV_V1` | **PENDING HUMAN APPROVAL** | Requires sealed `TRACK_B_DEV_V1` dataset manifest SHA-256 lock and frozen configuration verification before any corpus call. |
| **D-B3** | Optional canonical BM25F (`95` deduped docs) | **DEFERRED** | Awaits `TRACK_B_DEV_V1` `B0`–`B2` evidence & separate approval. |
| **D-B4 / D-B5** | `B3` offline human-reviewed capability extraction & `B5` coverage selection | **DEFERRED** | Awaits canonical `SKILL.md` offline review & `D-B6` outcomes. |
| **D-B7 / AUTH-07+** | Independent blind qualification design, `Dev-Extension v1`, confirmation (`AUTH-08..10`), production hooks (`AUTH-11`) | **BLOCKED / UNAPPROVED** | Strictly out of scope for `TRACK_B_DEV_V1`. |
