# THE COMMANDMENT — `TRACK_B_DEV_V1` ADJUDICATION & SEALING GUIDE

**Status:** `PROPOSED — REQUIRED BEFORE SEALING TRACK_B_DEV_V1`

---

## 1. Adjudication Workflow

The independent Adjudicator receives the authored prompt file plus blind submissions from `annotator_a` and `annotator_b`, while remaining **blinded to all router predictions** (`Router v4`, `v5`, `DRR B0–B2-B`).

1. **Exact Agreement (`AGREE_UNANIMOUS`):**
   - If `annotator_a` and `annotator_b` agree identically on `primary_partition`, `negative_subtype` (if negative), `required_skill_ids`, and neither raises `ambiguity_flag`, record `adjudicator_status = "AGREE_UNANIMOUS"`.
2. **Disagreement or Ambiguity (`ADJUDICATED` vs `REJECTED`):**
   - Compare both rationales against the authoritative `SKILL.md` capability boundaries of each candidate skill.
   - If the prompt text clearly establishes one canonical resolution without distorting wording, resolve `primary_partition` and `required_skill_ids`, document the decision in `adjudication_rationale`, and set `adjudicator_status = "ADJUDICATED"`.
   - **Mandatory Rejection Criterion (`REJECTED` / Replace Before Seal):** Reject and return to external authoring any prompt that is unresolvably ambiguous, misclassified across negative vs capability gap without a clean fix, violates independence, fails duplicate/trigram Jaccard `< 0.80` review, or creates a contradictory ground-truth label.
3. **Final Sealed State (`ADJUDICATED` or `AGREE_UNANIMOUS` Only):**
   - Zero `"PENDING"` or `"REJECTED"` records may remain inside the sealed `track_b_dev_v1_labels.jsonl`.

---

## 2. Pre-Seal Integrity Checklist

Before generating and signing `track_b_dev_v1_dataset_manifest.json`:

1. Run `validate_track_b_dev_v1.py` in strict full-dataset mode (`N = 400`, exact stratum quotas, `>= 40` `REQUIRED_MULTI` prompts with `task_count >= 3`, canonical 95-skill catalog check, zero exact duplicates, resolved/zero flagged `J_3 >= 0.80` collisions).
2. Run `--check-historical-overlap` against ONLY the 4 allowlisted historical dev prompt files (`1a8f8239...`, `4e48b02b...`, `155b57ba...`, `91cbe0d4...`); reject or rewrite any overlapping prompt.
3. Verify zero access occurred to `Dev-Extension v1` or quarantined confirmation suites.
4. Compute exact SHA-256 hashes of `track_b_dev_v1_prompts.jsonl` and `track_b_dev_v1_labels.jsonl`, lock `status = "SEALED_FOR_AUTHORIZED_EVALUATION"`, and await separate evaluation execution approval.
