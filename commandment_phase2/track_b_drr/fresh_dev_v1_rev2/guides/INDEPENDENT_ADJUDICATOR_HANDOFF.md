# `TRACK_B_DEV_V1` — INDEPENDENT ADJUDICATOR & REVIEWER HANDOFF PACKAGE

**Role:** Independent Adjudicator / Pre-Seal Disposition Reviewer  
**Target Outputs:** Final adjudicated labels (`track_b_dev_v1_labels.jsonl`), hash-bound near-duplicate dispositions (`track_b_dev_v1_dispositions.json`), and verified manifest consistency before sealing.  
**Reference Catalog:** Frozen 95 canonical Antigravity skill IDs (`skill_metadata_router_v4.json`, SHA-256 `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e`) and authoritative `SKILL.md` capability scopes.

---

## 1. Independence & Blindness Policy (`FDEV-03` & `FDEV-05`)

### Permitted Inputs (Only After Both Annotators Have Locked Submissions)
- Authored prompt text (`prompt`), provenance metadata, and `author_rationale` (for conflict inspection only).
- Locked independent submissions from `annotator_a` and `annotator_b` (including their partitions, `negative_subtype`, `task_count`, `required_skill_ids`, `acceptable_alternatives`, `ambiguity_flag`, and `rationale`).
- Official `SKILL.md` capability documentation.
- Near-duplicate review pairs (`trigram_jaccard >= 0.80`) surfaced by `validate_track_b_dev_v1.py`.

### Strictly Blinded
- Any router predictions, candidate rankings, scores, or historical corpus failure targets.
- Same-person overlap: Adjudicator MUST be distinct from `author_id`, `annotator_a.annotator_id`, and `annotator_b.annotator_id` whenever `adjudicator_id` is recorded. Operational separation is required because distinct string IDs alone cannot independently verify human separation.

---

## 2. Label Adjudication Rules

1. **When `AGREE_UNANIMOUS` Is Permitted:**
   - `annotator_a` and `annotator_b` MUST agree identically on `primary_partition`, `negative_subtype`, `task_count`, and the canonical set of `required_skill_ids`.
   - Both annotators MUST have `ambiguity_flag == false`, and the final label must match both annotators and set `ambiguity_flag = false`.
   - Whenever an adjudicator or reviewer signs `adjudicator_id` on a unanimous record, that ID must differ from author and both annotators.
2. **When `ADJUDICATED` Is Mandatory:**
   - Any disagreement between `annotator_a` and `annotator_b` on `primary_partition`, `negative_subtype`, `task_count`, or `required_skill_ids`, OR either annotator setting `ambiguity_flag == true`, OR the final canonical label differing from either annotator.
   - For every `ADJUDICATED` record, you MUST provide:
     - Non-empty distinct `adjudicator_id` (matching `^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$`).
     - Concise, auditable `adjudication_rationale` (`>= 5` chars) grounding the resolution in prompt wording and official `SKILL.md` boundaries.
3. **Mandatory Rejection Criterion (`REJECT` / Return for Replacement):**
   - Reject and remove from the dataset any prompt that remains genuinely ambiguous without a clear canonical resolution, contradicts canonical partition definitions, violates author/annotator independence, or causes an exact normalized duplicate collision.
   - Zero `REJECTED` or `PENDING` items may remain before dataset validation in `--mode full` or `--mode seal`.

---

## 3. Near-Duplicate Disposition Rules (`FDEV-02`)

Every pair with `char_trigram_jaccard >= 0.80` (intra-dataset or within an explicitly authorized historical overlap screen) blocks sealing unless EITHER:
- One prompt is rewritten/replaced so `trigram_jaccard < 0.80`, OR
- An explicit disposition entry is recorded in `track_b_dev_v1_dispositions.json` binding:
  - `scope` (`"INTRA_DATASET"` or `"HISTORICAL_OVERLAP"`), sorted `pair_id_a`, `pair_id_b`
  - Exact UTF-8 prompt SHA-256 hashes (`prompt_a_sha256`, `prompt_b_sha256`)
  - `measured_trigram_jaccard` (`>= 0.80`)
  - Distinct `reviewer_id`
  - `decision` (`"KEEP_DISTINCT"` or `"FALSE_POSITIVE_OVERLAP"`) and non-empty `rationale` (`>= 10` chars).

Any subsequent edit to either prompt changes its SHA-256 hash and automatically invalidates (`stale disposition`) seal verification until re-reviewed.

---

## 4. Pre-Seal Validator Gate

Sealing requires passing `validate_track_b_dev_v1.py --mode seal` with a complete manifest locking byte sizes, SHA-256 hashes, record counts, pinned protocol hash, pinned 95-skill catalog hash, dispositions file hash, and verified human authorization references (`D-DEV-AUTH-01`, `D-DEV-ANNOT-01`, seal approval). Status strings alone do not authorize or seal evaluation.
