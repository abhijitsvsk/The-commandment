# `TRACK_B_DEV_V1` — EXTERNAL AUTHOR HANDOFF PACKAGE

**Role:** External Prompt Author  
**Target Output:** `track_b_dev_v1_prompts.jsonl` conforming to `track_b_dev_v1_prompt.schema.json`  
**Reference Catalog:** Pinned 95-skill canonical list (`skill_metadata_router_v4.json`, SHA-256 `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e`) and authoritative `SKILL.md` capability descriptions.

---

## 1. Information Separation Policy (`FDEV-05`)

### Permitted Inputs for External Authors
- This handoff package and `track_b_dev_v1_prompt.schema.json`.
- The canonical list of 95 Antigravity skill IDs and their official `SKILL.md` capability scopes.
- The population strata and workflow diversity quotas specified below.

### Strictly Blinded (Must NOT Be Accessed or Used)
- Historical evaluation prompt sets, internal research logs, or failure-attribution reports.
- Prior model accuracy metrics, false-positive rates, gate thresholds, or ranking internals.
- Any restricted evaluation suite or confirmation corpus.
- Annotator worksheets, adjudicator rationales, or model predictions on your drafts.

---

## 2. Required Population Quotas (`N = 400`)

| Stratum (`primary_partition` / `negative_subtype`) | Required Count | Authoring Scope & Rules |
|---|---:|---|
| `NEGATIVE_CONTROL` / `ORDINARY` | **60** | Everyday software development, scripting, git, SQL, writing, or refactoring tasks solvable cleanly by general reasoning without specialized Antigravity skills (`task_count = 0`). |
| `NEGATIVE_CONTROL` / `HARD_TECHNICAL` | **60** | Realistic technical troubleshooting or architecture discussions using domain vocabulary near a skill's topic (e.g., cloud, UI layout, auth concepts, PDFs, performance) where invoking a specialized skill is NOT warranted (`task_count = 0`). |
| `REQUIRED_SINGLE` / `NONE` | **100** | Natural requests requiring exactly **one** canonical Antigravity skill (`task_count = 1`). Spread scenarios broadly across diverse skill categories. |
| `REQUIRED_MULTI` / `NONE` | **100** | Realistic multi-step workflows requiring **2 or more** distinct canonical skills (`len >= 2`). **At least 40** prompts must naturally express **3 or more distinct tasks** (`task_count >= 3`). |
| `CAPABILITY_GAP` / `NONE` | **50** | Clear requests for external platforms or capabilities that Antigravity does not support (e.g., AWS services, Azure services, Terraform Cloud, Salesforce, Snowflake, Kubernetes Enterprise Operators, robotics middleware, game engines, etc.). |
| `CROSS_PROVIDER_EDGE` / `NONE` | **30** | Blended requests mentioning an unsupported external platform **alongside** a genuinely needed supported Antigravity capability (`task_count >= 1`, `len(required_skill_ids) >= 1`). |
| **Total** | **400** | ID format: `TBDEV1-{NEG-ORD|NEG-HARD|SGL|MLT|GAP|XPR}-{001..N}`. |

---

## 3. Natural Phrasing & Diversity Rules

1. **Realistic User Intent:** Write how real engineers type in an IDE—natural prose, mixed sentence lengths, indirect clauses, implicit transitions, and varied phrasing. Do not use artificial separators or robotic list formatting on every prompt.
2. **Breadth Across the 95 Skills:** Cover all major Antigravity domains (workspace docs, spreadsheets, presentations, frontend design/motion, browser DevTools, web/backend deployment, Vercel ecosystem, GCP tools, Gemini APIs, MCP development, systematic debugging, TDD, project workflows). Avoid concentrating on a narrow subset of skills; follow an authoring soft cap of `<= 12` intended uses per canonical skill across `REQUIRED_SINGLE` + `REQUIRED_MULTI` unless explicitly approved in provenance review.
3. **Scenario Grouping (`scenario_group`):** Group related prompt families under a stable `snake_case` `scenario_group` identifier (`^[a-z0-9][a-z0-9_]{2,63}$`) so downstream validation can keep conceptually related variants together.
4. **Independence & Non-Duplication:**
   - All prompts must be fresh, original compositions (`source_provenance` recorded per item).
   - No exact normalized duplicates are allowed.
   - Avoid near-duplicate paraphrases (character 3-gram Jaccard `>= 0.80`).
5. **Required Record Fields:**
   - Fill `id`, `dataset` (`"TRACK_B_DEV_V1"`), `primary_partition`, `negative_subtype`, `task_count`, `scenario_group`, `author_id`, `source_provenance`, `author_rationale`, and `prompt`.
   - Maintain a clean separator between authoring and downstream labeling: you may record `author_rationale` to capture your design intent, and that field **must be stripped/withheld** before sending prompts to blind annotators.
