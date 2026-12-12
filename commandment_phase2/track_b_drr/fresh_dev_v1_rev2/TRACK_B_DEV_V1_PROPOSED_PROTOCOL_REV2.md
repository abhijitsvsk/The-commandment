# THE COMMANDMENT — `TRACK_B_DEV_V1` PROPOSED FRESH DEVELOPMENT PROTOCOL (REVISION 2)

**Status:** `PROPOSED REVISION 2 — CORRECTED INFRASTRUCTURE; AUTHORING & EVALUATION REQUIRE HUMAN APPROVAL`  
**Baseline Heritage:** Track B `PROTOCOL.md` (`d45a16bcc5e80734d5ade99bf37d533305f8fa2be58681ba4fbb965f093ace57`), superseding `fresh_dev_v1` protocol deficiencies `FDEV-01`–`FDEV-06` while keeping `fresh_dev_v1` untouched as pre-correction reference.  
**Dataset Name:** `TRACK_B_DEV_V1`

---

## 1. Population Stratification (`N = 400`, `N_req = 200`)

Unchanged from Rev1 approved research budget (not a formal power calculation):

| Primary Partition | Subtype / Constraint | Count ($N$) | Macro Recall Denom? | Notes |
|---|---|---:|---|---|
| `NEGATIVE_CONTROL` | `ORDINARY` (general non-skill coding/writing/math/prose) | **60** | No (`FPR` pool) | Expected `activation == false`, `task_count == 0`, `required_skill_ids == []`. |
| `NEGATIVE_CONTROL` | `HARD_TECHNICAL` (technical discussions near skill domains, no skill required) | **60** | No (`FPR` pool & hard-neg subgroup) | Scored in aggregate `FPR / 120` and standalone hard-negative `FPR / 60`. |
| `REQUIRED_SINGLE` | `task_count == 1`, `len(required_skill_ids) == 1` | **100** | Yes (`N=100` Single) | Covers broad canonical skills without repeating scenario templates. |
| `REQUIRED_MULTI` | `len(required_skill_ids) >= 2`; **>= 40** with `task_count >= 3` (`3+` distinct tasks) | **100** | Yes (`N=100` Multi, `CMSR / 100`) | Explicitly tests multi-intent recall & complete recovery. |
| `CAPABILITY_GAP` | External/unsupported capability absent from Antigravity | **50** | No (`Gap / 50`) | Strict requirement: `0 / 50` (`0.0%`) capability-gap injection. |
| `CROSS_PROVIDER_EDGE` | Blended external provider + supported Antigravity capability (`len(required_skill_ids) >= 1`, `task_count >= 1`) | **30** | No (`CPRR@8` & GCP Bleed) | Measures cross-provider required recall and GCP bleed suppression. |
| **Total Population** | | **400** | **`200` (`N_req`)** | Aggregate negatives = `120`; Required = `200`; CapGap = `50`; Cross = `30`. |

---

## 2. Role Separation, Blindness & Governance (`FDEV-03` & `FDEV-05`)

1. **Separated Handoff Packages (`guides/`):**
   - `EXTERNAL_AUTHOR_HANDOFF.md`: Contains ONLY quotas, diversity guidance, schema rules, and canonical `SKILL.md` references. Contains zero historical failure IDs, router metrics, FPR outcomes, or `AUTH-06`/DRR failure logs.
   - `BLIND_ANNOTATOR_HANDOFF.md`: Annotators A and B receive ONLY `(id, prompt)` and official skill references. Authors' `author_rationale`, intended partition/skills, peer annotator outputs, and router predictions are strictly withheld.
   - `INDEPENDENT_ADJUDICATOR_HANDOFF.md`: Adjudicator reviews disagreements and `ambiguity_flag` items only after both independent annotations are locked, still strictly blinded to all router outputs.
2. **Programmatic vs Operational Limits (`FDEV-03`):**
   - `validate_track_b_dev_v1.py` enforces pairwise distinct non-empty IDs (`author_id`, `annotator_a.annotator_id`, `annotator_b.annotator_id`, and `adjudicator_id` whenever present), schema-level canonical skill validation, unanimous agreement verification for `AGREE_UNANIMOUS`, and mandatory `adjudicator_id` + `adjudication_rationale` for `ADJUDICATED` (and whenever `ambiguity_flag == true`).
   - Because string ID equality cannot prove human independence or blindness by itself, operational access control and human sign-off are mandatory alongside validator checks.
3. **Diagnostic vs Canonical Labels:**
   - `acceptable_alternatives` (disjoint from `required_skill_ids`) is logged for diagnostic insight ONLY and NEVER alters canonical `Macro Recall@8`, `CMSR@8`, or `Required Precision@8` without a separately enacted scorer amendment.

---

## 3. Validation Modes & Cryptographic Seal Contract (`FDEV-01` & `FDEV-02`)

`validate_track_b_dev_v1.py` strictly separates lifecycle states via `--mode`:

1. `--mode empty-template`: Verifies zero-byte empty JSONL templates, empty dispositions template, and `TEMPLATE_UNSEALED` manifest.
2. `--mode draft`: Structural, schema, canonical-skill, partition-consistency, duplicate, and role-separation validation on partial drafts (`1..400` prompts). Explicitly marks `seal_verified: false` and never certifies evaluation readiness.
3. `--mode full`: Enforces complete `N = 400` population strata quotas (`60 / 60 / 100 / 100 (>=40 3+ tasks) / 50 / 30`) and 1:1 bijection without certifying authorization or cryptographic seal integrity (`seal_verified: false`).
4. `--mode seal`: Mandatory gate before authorized evaluation. Requires `--manifest` AND verifies:
   - Manifest schema (`track_b_dev_v1_dataset_manifest_rev2`), `status == "SEALED_FOR_AUTHORIZED_EVALUATION"`, `canonical_catalog_sha256` match, `protocol_revision == "TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2"`, and exact `protocol_sha256`.
   - Exact byte sizes, SHA-256 hashes, and record counts of prompts JSONL, labels JSONL, and dispositions JSON.
   - Mandatory non-placeholder human approval references (`authoring_approval_ref`, `annotation_approval_ref`, `seal_approval_ref`) plus verified cryptographic seal authorization receipt (`seal_authorization_receipt_path` / `seal_authorization_receipt_sha256`) granting `seal_authorized: true`. Status strings alone NEVER authorize sealing.
   - Zero unresolved or stale `trigram_jaccard >= 0.80` pairs (`FDEV-02`): every intra-dataset or authorized historical near-duplicate pair must have a matching disposition in `dispositions_file` bound to exact current UTF-8 `prompt_a_sha256` and `prompt_b_sha256`, `reviewer_id`, `decision`, and `rationale`. Any stale or unused disposition fails sealing.

---

## 4. Historical Overlap & Quarantine Security (`FDEV-04`)

1. **Strict Authorization Required:** Historical overlap screening (`--check-historical-overlap`) is disabled unless supplied with a verified signed JSON authorization receipt (`--historical-overlap-auth <receipt.json>`) explicitly authorizing historical development comparison for `TRACK_B_DEV_V1`.
2. **Canonical Path + Pinned SHA-256 Enforcement:** Candidate paths are rejected BEFORE opening if any path component is a symlink (`islink`), contains traversal or escapes outside `commandment_phase2/architecture_investigation/`, contains restricted substrings (`confirmation`, `writex`, `dev_extension`, `blind`, `quarantine`), or does not resolve via `os.path.realpath` to one of the 4 pinned canonical files:
   - `phase2_tuning_prompts_frozen_v1.jsonl` (`1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70`)
   - `development_diagnostic_prompts_v1.jsonl` (`4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530`)
   - `development_diagnostic_prompts_v2.jsonl` (`155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12`)
   - `development_validation_prompts_v1.jsonl` (`91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481`)
   Verification hashes the resolved file BEFORE reading lines; mismatch fails closed (`PermissionError`).
3. **Synthetic Isolation Guarantee (`FDEV-06`):** Unit tests inject an explicit `SyntheticHistoricalAllowlist` object scoped solely to temporary test directories; `seal` mode explicitly rejects synthetic allowlists so test harnesses can never bypass production authorization controls.

---

## 5. Preserved Scoring, Bootstrap & Latency Methodology

- Unchanged experimental contract (`score_router_v5.py`, SHA-256 `778ba57cfc3c0babe220005b61b7f4fda3cadca6c89467efa43c741ee2e935dc`):
  - `activation(p) = gate_active(p) OR (len(top8(p)) > 0)`; `hard_violation = (not gate_active(p)) AND (len(top8(p)) > 0)`.
  - Stratified scenario-group bootstrap: `10,000` draws, fixed `seed = 20261209`, nearest-rank `2.5`th/`97.5`th descriptive CIs.
  - Five pre-frozen cells (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen Router v5` `E6_tau_9_0_full_12_0`) pinned in `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json`.
  - Latency schedule: Python `3.14.2`, warmup `400` prompts once, timed loop `400` sorted prompts × `20` repetitions = `8,000` `.route()` calls, `perf_counter_ns()`, `gc.disable()` restored in `finally`, nearest-rank `P95` index `7599`, all outliers retained, strict `P95 < 50.0 ms`.
