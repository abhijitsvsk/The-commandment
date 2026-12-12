# `TRACK_B_DEV_V1` — BLIND ANNOTATOR HANDOFF PACKAGE

**Role:** Independent Blind Annotator (`Annotator A` or `Annotator B`)  
**Target Output:** Independent blind label pass merged into `annotator_a` / `annotator_b` inside `track_b_dev_v1_labels.jsonl` (`track_b_dev_v1_label.schema.json`).  
**Reference Catalog:** Frozen 95 canonical Antigravity skill IDs (`skill_metadata_router_v4.json`, SHA-256 `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e`) and authoritative `SKILL.md` capability scopes.

---

## 1. Blindness & Role-Separation Policy (`FDEV-03` & `FDEV-05`)

### Permitted Inputs for Blind Annotators
- Prompt text and record identifier ONLY (`id`, `prompt`).
- The canonical 95-skill catalog and official `SKILL.md` specifications.
- This annotation guide and label schema rules.

### Strictly Blinded (Must NOT Receive Before Submitting)
- Author intended `primary_partition`, `negative_subtype`, `task_count`, or `author_rationale`.
- The other independent annotator's labels, rationales, or ambiguity flags.
- Any router outputs, candidate rankings, confidence scores, or historical dataset results.
- Note on governance: automated validator identity checks enforce pairwise distinct `author_id`, `annotator_a.annotator_id`, `annotator_b.annotator_id`, and `adjudicator_id`, but string inequality alone cannot prove human blindness; operational separation between roles is mandatory.

---

## 2. Independent Labeling Rules

For each prompt `(id, prompt)`:

1. **Assign `primary_partition` and `negative_subtype`:**
   - `NEGATIVE_CONTROL` (`required_skill_ids = []`, `task_count = 0`): Ordinary coding/writing/reasoning request (`ORDINARY`) or domain-adjacent technical discussion (`HARD_TECHNICAL`) where no specialized Antigravity skill is needed.
   - `CAPABILITY_GAP` (`required_skill_ids = []`): Prompt specifically requests an unsupported external platform, vendor tool, or missing runtime capability (`task_count >= 0`).
   - `CROSS_PROVIDER_EDGE`: Prompt combines an unsupported external provider with at least one supported Antigravity capability (`len(required_skill_ids) >= 1`, `task_count >= 1`).
   - `REQUIRED_SINGLE`: Exactly `1` canonical skill is strictly necessary (`len(required_skill_ids) == 1`, `task_count == 1`).
   - `REQUIRED_MULTI`: `2` or more distinct canonical skills are strictly necessary (`len(required_skill_ids) >= 2`, `task_count >= 2`; count distinct independent tasks accurately so `3+`-task requests record `task_count >= 3`).
2. **Choose Minimal Necessary `required_skill_ids`:**
   - Only include canonical IDs strictly required to fulfill the prompt accurately.
   - Use **exact** canonical spelling from the 95-skill list (`sorted unique strings`).
   - Do not invent new skill names.
3. **Log `acceptable_alternatives` (Diagnostic Only):**
   - If another valid canonical skill could reasonably substitute or assist without being strictly required, list it in `acceptable_alternatives` (must be strictly disjoint from `required_skill_ids`).
   - `acceptable_alternatives` does **not** count toward canonical recall metrics.
4. **Set `ambiguity_flag` and `rationale`:**
   - Set `ambiguity_flag = true` whenever genuine linguistic ambiguity makes partition choice, task count, or required skill boundaries debatable.
   - Write a concise, evidence-based `rationale` (minimum 5 characters) referencing only the prompt text and official skill capability scope.

---

## 3. Submission Integrity

- Record your assigned `annotator_id` cleanly in your submission object (`annotator_a` or `annotator_b`).
- Submit independently without discussing disagreements with the other annotator or external author. Disagreements and ambiguity flags are resolved exclusively in the subsequent adjudication stage.
