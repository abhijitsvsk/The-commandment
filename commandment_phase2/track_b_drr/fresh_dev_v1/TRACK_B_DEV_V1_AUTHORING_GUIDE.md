# THE COMMANDMENT — `TRACK_B_DEV_V1` EXTERNAL AUTHORING GUIDE

**Status:** `PROPOSED — DO NOT AUTHOR PROMPTS UNTIL EXPLICITLY AUTHORIZED`  
**Target Artifact:** `track_b_dev_v1_prompts.jsonl` (conforming to [track_b_dev_v1_prompt.schema.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/fresh_dev_v1/schemas/track_b_dev_v1_prompt.schema.json))

---

## 1. Authoring Principles & Independence

1. **External Author Blindness:** Authors must be independent of historical debugging sessions and must **not** inspect historical prompt failures (`AUTH-06` failure taxonomy, Track B `DRR_FAILURE_ATTRIBUTION_REPORT.md`), historical dev JSONL prompts, `Dev-Extension v1`, or quarantined confirmation suites.
2. **Ground Requests in Realistic Workflows:** Author natural developer requests grounded in realistic user tasks over Antigravity tools, web frontend/performance, Google Cloud / Google Workspace, Android / Chrome DevTools, GSD project workflows, or everyday coding (for negatives) and unsupported ecosystems (for capability gaps).
3. **Strict Partition Quotas (`N = 400`):**
   - `NEGATIVE_CONTROL` (`ORDINARY`): `60`
   - `NEGATIVE_CONTROL` (`HARD_TECHNICAL`): `60`
   - `REQUIRED_SINGLE`: `100` (`task_count = 1`)
   - `REQUIRED_MULTI`: `100` (with `>= 40` having `task_count >= 3`)
   - `CAPABILITY_GAP`: `50` (`task_count = 1` or `>= 2` using unsupported capabilities only)
   - `CROSS_PROVIDER_EDGE`: `30` (explicit external platform + supported Antigravity/GCP capability)

---

## 2. Partition-Specific Writing Rules

- **`NEGATIVE_CONTROL` (`ORDINARY`, 60):** Standard Python/JS/SQL/git/CSS/shell/algorithm/architecture questions that do **not** require any installed Antigravity skill (e.g., implementing a local algorithm, debugging standard library unit tests, pure regex/async syntax).
- **`NEGATIVE_CONTROL` (`HARD_TECHNICAL`, 60):** Deep technical discussions containing domain-adjacent terminology (e.g., discussing general Chrome TLS concepts, Postgres MVCC internals, generic CSS flex layouts, Linux `systemd` timers vs Antigravity `automation` sidecar) where **no canonical skill fits the user intent**. Must clearly explain *why* zero canonical skills apply inside `author_rationale`.
- **`REQUIRED_SINGLE` (100):** Clear single-task requests whose fulfillment depends cleanly on **one** canonical skill. Avoid rigid keyword cramming or repeating boilerplate phrases.
- **`REQUIRED_MULTI` (100, `>= 40` with `3+` tasks):** Natural compound prompts (conjunctions, numbered lists, multi-sentence workflows, implicit secondary steps) combining `2` or `3+` distinct Antigravity skills across realistic scenarios.
- **`CAPABILITY_GAP` (50):** Requests centered on external platforms or unprovided capabilities (`AWS Lambda/S3/ECS`, `Azure Bicep/AKS`, `Terraform Cloud`, `Datadog`, `Snowflake`, `Salesforce`, `ROS2`, `Unreal Engine`, native iOS Xcode UI automation, etc.) with **no** supported Google Antigravity skill fulfilling the core request.
- **`CROSS_PROVIDER_EDGE` (30):** Realistic migration, dual-cloud, or mixed-toolchain prompts mentioning an external provider *alongside* a genuinely needed supported skill (e.g., migrating from an external store to BigQuery/Spanner/Cloud Run, configuring GCP Workload Identity for external AWS OIDC federation, or auditing an exported external repo with `graphify`).

---

## 3. Required Metadata & Provenance Fields per Record

Every prompt record must include:
- `id`: Unique immutable identifier matching pattern `^TBDEV1-(NEG-ORD|NEG-HARD|SGL|MLT|GAP|XPR)-[0-9]{3}$`.
- `dataset`: Exact literal `"TRACK_B_DEV_V1"`.
- `primary_partition`: Intended partition (`NEGATIVE_CONTROL`, `REQUIRED_SINGLE`, `REQUIRED_MULTI`, `CAPABILITY_GAP`, `CROSS_PROVIDER_EDGE`).
- `negative_subtype`: `"ORDINARY"` or `"HARD_TECHNICAL"` for `NEGATIVE_CONTROL`; `"NONE"` for all other partitions.
- `task_count`: Integer (`0` allowed only on negatives/gaps or `1+` representing distinct requested tasks; must be `>= 3` on at least `40` `REQUIRED_MULTI` prompts and `>= 2` on all `REQUIRED_MULTI` prompts).
- `scenario_group`: Stable snake_case cluster ID (e.g., `"web_lcp_and_cookie_audit"`) so related prompts/variants stay grouped during bootstrap & future splits.
- `author_id`: Pseudonymous author identifier (`"author_ext_01"`, etc.).
- `source_provenance`: Free-text note documenting workflow origin & confirming zero historical/restricted prompt copying.
- `author_rationale`: Brief explanation of intended skill(s) or why no skill applies.

---

## 4. Duplicate & Overlap Self-Check

Before handoff to independent annotators, run `validate_track_b_dev_v1.py` (with `--allow-partial` during drafting and full checks before handoff) to reject exact normalized duplicates, flag trigram Jaccard `>= 0.80` pairs for rewrite, and verify zero accidental overlap against allowlisted historical dev files.
