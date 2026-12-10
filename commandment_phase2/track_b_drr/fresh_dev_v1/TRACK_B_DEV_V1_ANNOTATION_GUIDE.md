# THE COMMANDMENT — `TRACK_B_DEV_V1` INDEPENDENT ANNOTATION GUIDE

**Status:** `PROPOSED — BLIND LABELING PROTOCOL FOR DUAL ANNOTATORS`  
**Target Artifact:** Separate blind worksheets merged into `track_b_dev_v1_labels.jsonl` per [track_b_dev_v1_label.schema.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/fresh_dev_v1/schemas/track_b_dev_v1_label.schema.json).

---

## 1. Blindness & Setup Rules

1. **Two Independent Annotators (`annotator_a`, `annotator_b`):** Both annotators work **blindly and independently** from one another, from the external author's `author_rationale`, and from **all** router predictions (`Router v4`, `Router v5`, `DRR B0–B2-B`).
2. **Frozen 95-Skill Reference:** Annotators label strictly using the **95 canonical skill IDs** pinned in `skill_metadata_router_v4.json` (SHA-256 `6204ea03...`) and their authoritative `SKILL.md` descriptions.
3. **No Invented Skill IDs:** Any label outside the frozen 95 canonical catalog fails schema validation (`validate_track_b_dev_v1.py`).

---

## 2. Labeling Decisions per Prompt

For each prompt record `(id, prompt)`:

1. **Determine `primary_partition` & `negative_subtype`:**
   - `NEGATIVE_CONTROL` (`required_skill_ids = []`): Prompt can be answered properly by general engineering reasoning/LLM response without invoking a specialized Antigravity skill. Mark `ORDINARY` vs `HARD_TECHNICAL` (`HARD_TECHNICAL` if domain keywords or debugging contexts overlap a skill's topic without needing the skill).
   - `CAPABILITY_GAP` (`required_skill_ids = []`): Prompt explicitly asks for an out-of-scope platform or tool capability that Antigravity lacks.
   - `CROSS_PROVIDER_EDGE` (`len(required_skill_ids) >= 1` typically, or verified multi-cloud/external+supported blend): External provider appears *alongside* at least one supported Antigravity/GCP requirement (or explicitly requires suppressing GCP bleed while keeping non-GCP tool if applicable).
   - `REQUIRED_SINGLE`: Exactly `1` canonical skill is strictly necessary to execute/guide the task (`len == 1`).
   - `REQUIRED_MULTI`: `2` or more distinct canonical skills are strictly necessary (`len >= 2`); independently count distinct sub-tasks (`task_count`).
2. **Select `required_skill_ids` (Minimal Necessary Set):**
   - Include ONLY skills strictly required to fulfill the user's explicit or unambiguously implied task requirements. Do not pad with loosely related skills.
3. **Record `acceptable_alternatives` (Diagnostic Only):**
   - If another canonical skill could plausibly substitute or provide valid secondary help without being strictly required, list it in `acceptable_alternatives` (disjoint from `required_skill_ids`).
   - **Canonical Rule:** `acceptable_alternatives` **does NOT affect** canonical `Macro Recall@8`, `CMSR@8`, or `Required Precision@8` scoring unless a separate human scorer amendment is enacted.
4. **Set `ambiguity_flag` & `rationale`:**
   - Set `ambiguity_flag = true` whenever the prompt wording leaves genuine doubt about skill necessity, partition membership, or sub-task count, and explain concisely in `rationale`.

---

## 3. Handoff to Adjudication

Upon completing independent passes, both `annotator_a` and `annotator_b` submit their signed skill lists (`sorted unique canonical IDs`), partitions, ambiguity flags, and rationales to the Adjudicator without discussing disagreements informally beforehand.
