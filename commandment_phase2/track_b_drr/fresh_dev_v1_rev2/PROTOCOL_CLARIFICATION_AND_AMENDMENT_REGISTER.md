# `TRACK_B_DEV_V1` — PROTOCOL CLARIFICATION & AMENDMENT REGISTER (REV 2)

This register explicitly separates **(A) Engineering & Infrastructure Corrective Fixes** (`FDEV-01`–`FDEV-06` and schema/doc consistency repairs authorized by the present corrective engineering instruction) from **(B) Methodological / Experimental Amendments** that require explicit human approval before authoring or corpus execution.

---

## Section A — Authorized Infrastructure Corrections (`FDEV-01`–`FDEV-06` & Audit Repairs)

| Item ID | Classification | Summary of Change | Affected Files | Methodological / Scorer Impact |
|---|---|---|---|---|
| **FDEV-01** | Validator & Seal Integrity | Separated CLI/API into `draft`, `full`, `seal`, and `empty-template`; `--mode seal` requires manifest + verified hashes/bytes/counts + pinned protocol hash + verified human seal receipt. | `validate_track_b_dev_v1.py`, `track_b_dev_v1_manifest.schema.json` | None (`0` changes to router, scorer, or population quotas). |
| **FDEV-02** | Duplicate Disposition Enforcement | Added `track_b_dev_v1_dispositions.schema.json`; `J_3 >= 0.80` intra-dataset or authorized historical pairs now block `seal` unless resolved by hash-bound human dispositions (`prompt_a_sha256`, `prompt_b_sha256`, `reviewer_id`, `decision`, `rationale`); stale dispositions rejected. | `validate_track_b_dev_v1.py`, `schemas/track_b_dev_v1_dispositions.schema.json` | Enforces documented Rev1 duplicate-review rule mechanically. |
| **FDEV-03** | Role Separation & Adjudication Logic | Enforced pairwise distinct `author_id`, `annotator_a`, `annotator_b`, `adjudicator_id`; validated nested annotator fields (`additionalProperties: false`, canonical skills, unique items, partition consistency); enforced true consensus check on `AGREE_UNANIMOUS` and required `adjudicator_id` + `adjudication_rationale` on `ADJUDICATED`; documented that ID inequality alone cannot prove human blindness. | `validate_track_b_dev_v1.py`, `schemas/track_b_dev_v1_label.schema.json` | Zero change to canonical scoring semantics. |
| **FDEV-04** | Quarantine & Allowlist Hardening | Historical overlap check now requires signed `--historical-overlap-auth` receipt + `os.path.realpath` exact canonical path resolution + symlink rejection + pinned SHA-256 verification before file open; fail-closed on any violation. | `validate_track_b_dev_v1.py`, `TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md` | Prevents accidental/adversarial restricted-dataset access. |
| **FDEV-05** | Author/Annotator Blindness Hygiene | Split into clean role-specific guides (`EXTERNAL_AUTHOR_HANDOFF.md`, `BLIND_ANNOTATOR_HANDOFF.md`, `INDEPENDENT_ADJUDICATOR_HANDOFF.md`); removed all internal failure IDs, router results, FPR numbers, and internal doc refs. | `guides/*.md` | Protects external authoring independence. |
| **FDEV-06** | Self-Contained Synthetic Suite | Removed test dependence on historical workspace files; bundled read-only references (`references/`) with strict pinned SHA-256 verification; isolated `SyntheticHistoricalAllowlist` blocked from `seal` mode; added adversarial tests for `FDEV-01`–`FDEV-06`. | `test_validate_track_b_dev_v1.py`, `fixtures/*`, `references/*` | Enables clean standalone verification from extracted export ZIP. |
| **CONS-01** | Duplicate JSON Key Rejection | Replaced plain `json.load` / `json.loads` with `object_pairs_hook` rejecting duplicate keys in manifests, dispositions, prompts, labels, and receipts. | `validate_track_b_dev_v1.py` | Prevents key-shadowing manifest/record tampering. |
| **CONS-02** | Label Adjudication Field Alignment | Reconciled Rev1 guide (`adjudication_rationale`) vs Rev1 schema (`rationale` only) by formally specifying optional `adjudication_rationale` in `track_b_dev_v1_label.schema.json` (mandatory whenever `adjudicator_status == "ADJUDICATED"`). | `schemas/track_b_dev_v1_label.schema.json`, `guides/INDEPENDENT_ADJUDICATOR_HANDOFF.md` | Eliminates schema/guide contradiction. |
| **CONS-03** | CLI Mode Flag Reconciliation | Reconciled Rev1 docs referencing `--strict` vs Rev1 code using `--allow-partial` into canonical `--mode {draft,full,seal,empty-template}`. | `validate_track_b_dev_v1.py`, `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md` | Clear single CLI contract across docs and validator. |

---

## Section B — Pending Methodological / Execution Decisions Requiring Human Approval

These items remain **UNAPPROVED / PENDING HUMAN APPROVAL** and are NOT enacted by `FDEV` engineering corrections:

1. **D-DEV-AUTH-01 (Authoring Authorization):** Approve external authoring of `400` prompts using `guides/EXTERNAL_AUTHOR_HANDOFF.md` under pinned `TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md`.
2. **D-DEV-OVL-01 (Historical Overlap Receipt Authorization):** Issue explicit signed historical-overlap screening receipt before running `--check-historical-overlap` against the 4 canonical historical development files.
3. **D-DEV-ANNOT-01 (Dual Blind Annotation, Adjudication & Seal Authorization):** Approve independent blind labeling, adjudication, near-duplicate disposition review, and signing the seal authorization receipt for `validate_track_b_dev_v1.py --mode seal`.
4. **D-DEV-EVAL-01 (5-Cell Evaluation Execution):** Authorize running sealed `TRACK_B_DEV_V1` across frozen `B0`/`v4`, `B1`, `B2-A`, `B2-B`, and `Frozen Router v5`.
5. **D-DEV-CLARIFY-01 (Optional `CROSS_PROVIDER_EDGE` Task-Count Clarifier):** Currently Schema/Validator enforces `task_count >= 1` and `len(required_skill_ids) >= 1` for `CROSS_PROVIDER_EDGE`. Confirm whether external authors should count unsupported external clauses inside `task_count` or only supported routable tasks before authoring starts (kept documented cleanly without altering current validator contract).
