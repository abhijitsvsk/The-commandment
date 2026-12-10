# THE COMMANDMENT — `TRACK_B_DEV_V1` PROPOSED FRESH DEVELOPMENT PROTOCOL

**Status:** `PROPOSED — REQUIRES HUMAN APPROVAL BEFORE PROMPT AUTHORING OR EXECUTION`  
**Starting Specification:** Track B `PROTOCOL.md` (`d45a16bcc5e80734d5ade99bf37d533305f8fa2be58681ba4fbb965f093ace57`)  
**Dataset Name:** `TRACK_B_DEV_V1`  
**Important Boundary:** This protocol establishes fresh development dataset design, quarantine rules, scorer rules, and proposed evaluation criteria. **Actual prompt authoring, labeling, and corpus runs require separate explicit human authorization.** Historical $N=370$ regression (`B2-A` preferred research candidate) is not qualification and does not freeze a production candidate.

---

## 1. Population Stratification (`N = 400`, `N_req = 200`)

`TRACK_B_DEV_V1` is a practical fresh development budget ($N=400$, not a formal statistical power calculation) partitioned across six strata:

| Primary Partition | Subtype / Constraint | Count ($N$) | Macro Recall Denom? | Notes |
|---|---|---:|---|---|
| `NEGATIVE_CONTROL` | `ORDINARY` (general non-skill coding/writing/math/prose) | **60** | No (`FPR` pool) | Non-confusable ordinary requests (`activation == False` desired). |
| `NEGATIVE_CONTROL` | `HARD_TECHNICAL` (technical discussions/debugging near skill domains where no routable skill applies) | **60** | No (`FPR` pool & hard-neg subgroup) | Scored in both aggregate `FPR / 120` and standalone hard-negative `FPR / 60`. |
| `REQUIRED_SINGLE` | `task_count == 1`, `len(required_skill_ids) == 1` | **100** | Yes (`N=100` Single) | Covers broad canonical skills without repeating scenario templates. |
| `REQUIRED_MULTI` | `len(required_skill_ids) >= 2`; **at least 40** with `task_count >= 3` (`3+` distinct tasks) | **100** | Yes (`N=100` Multi, `CMSR / 100`) | Explicitly tests multi-intent recall & completion without regex-parser brittleness. |
| `CAPABILITY_GAP` | Supported capability absent (e.g., AWS, Azure, Terraform Cloud, Salesforce, Snowflake, ROS2, UE5, etc.) | **50** | No (`Gap / 50`) | Strict target: **`0 / 50` (`0.0%`) injection** across all evaluated configurations. |
| `CROSS_PROVIDER_EDGE` | Mixed external provider + supported GCP/non-GCP required workflow (`len(required_skill_ids) >= 1`) | **30** | No (`CPRR@8` & GCP Bleed) | Evaluates multi-cloud exception accuracy without false GCP bleed. |
| **Total Population** | | **400** | **`200` (`N_req`)** | Aggregate negatives = `120`; Required = `200`; CapGap = `50`; Cross = `30`. |

---

## 2. Diversity, Skill Coverage & Independence Rules

1. **Scenario Grouping (`scenario_group`):** Every prompt belongs to an explicit `scenario_group` identifier linking conceptually related workflow contexts or author templates. Related variants stay within one `scenario_group` so future dataset splits keep entire groups strictly in either development or independent qualification (zero scenario leakage across splits).
2. **Skill Coverage Breadth:**
   - All `95` canonical skills (pinned via `skill_metadata_router_v4.json`, SHA-256 `6204ea03...`) are eligible targets.
   - Authoring targets minimum breadth across underrepresented Track A categories (the `87` zero-count real-world skills and non-GSD skills), avoiding artificial over-concentration on rule-matched GSD prompts alone.
   - Across `REQUIRED_SINGLE` (`100`) and `REQUIRED_MULTI` (`100`), no single `skill_id` may exceed an authoring soft cap of `12` required appearances unless independently justified in provenance review.
3. **Independence & Anti-Cherry-Picking:**
   - **No historical failure targeting:** External authors must write from realistic user tasks and canonical `SKILL.md` capability scopes—**never** by phrasing adversarial patches for historical `370` misses (`DEV2-127`, `DEV2-132`, `VAL1-057`, `DEV-DIAG-022`) or known Track A negative FPs (`PH2-003`, `DEV2-017`, `PH2-075`).
   - **Role Separation:** External author $\neq$ Annotator A $\neq$ Annotator B $\neq$ Adjudicator. Annotators and adjudicator remain strictly blinded to router outputs (`v4`, `v5`, `B0`–`B2-B`) during labeling and sealing.
   - **Diagnostic vs Canonical Labels:** `acceptable_alternatives` may be logged in labels for diagnostic analysis ONLY and **must never** count toward canonical `Macro Recall@8` or `CMSR@8` without a separate approved scorer amendment.

---

## 3. Duplicate Detection, Quarantine & Separation

1. **Intra-Dataset Duplicate & Near-Duplicate Control (`validate_track_b_dev_v1.py`):**
   - **Exact normalized text:** Lowercase, collapse whitespace and punctuation boundaries (`" ".join(re.findall(r"[a-z0-9]+", text.lower()))`); exact collisions across any two records in `TRACK_B_DEV_V1` are **REJECTED before seal**.
   - **Character 3-gram Jaccard (`>= 0.80`):** Let $T_3(s)$ be the set of distinct 3-character contiguous substrings of space-collapsed lowercase text $s$. Any pair with $J_3(s_a, s_b) = |T_3(s_a) \cap T_3(s_b)| / |T_3(s_a) \cup T_3(s_b)| \ge 0.80$ is flagged for mandatory human review before seal.
2. **Permitted Historical Overlap Check Only (Strict Allowlist):**
   - Future overlap screening may compare `TRACK_B_DEV_V1` **only** against the 4 explicitly authorized historical development prompt files (`phase2_tuning_prompts_frozen_v1.jsonl`, `development_diagnostic_prompts_v1.jsonl`, `development_diagnostic_prompts_v2.jsonl`, `development_validation_prompts_v1.jsonl`) pinned by exact SHA-256 hashes.
3. **Hard Quarantine Prohibition:**
   - **NEVER** read, inspect, hash, compare against, or consume quarantined confirmation suites (`v1`–`v4`, `WRITEX`) or `Dev-Extension v1` during authoring, validation, overlap checking, or selection.

---

## 4. Proposed Scoring, Bootstrap & Latency Methodology

1. **Canonical Scorer Preserved (`score_router_v5.py`):**
   - `activation(p) = gate_active(p) OR (len(top8(p)) > 0)`; `hard_violation = (not gate_active(p)) AND (len(top8(p)) > 0)`.
   - Per-prompt `recall(p) = |required(p) intersect top8(p)| / |required(p)|`; `Macro Recall@8` = mean over `200` required prompts; `CMSR@8` = fraction of `100` multi-skill prompts with `required.issubset(top8)`; `FPR = negative_activations / 120` (also report `HARD_TECHNICAL / 60` and `ORDINARY / 60` separately); `Gap = gap_injections / 50`; `CPRR@8` & `GCP Bleed` over `30` cross-provider prompts.
   - `Required Precision@8` reported as diagnostic only (canonical `required_skill_ids` are not exhaustive relevance sets).
2. **Paired Scenario-Group Bootstrap (Descriptive Intervals Only):**
   - Resample distinct `scenario_group` clusters with replacement (`10,000` draws, fixed `seed = 20261209`), recomputing prompt-weighted metric deltas across draws, and reporting `2.5`th / `97.5`th nearest-rank percentiles strictly as descriptive uncertainty summaries (no p-value significance testing or multiple-comparison inference claims). Empty bootstrap strata invalidate the run.
3. **Frozen Evaluation Matrix & Selection Criteria ([TRACK_B_DEV_V1_EVALUATION_MATRIX.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/fresh_dev_v1/TRACK_B_DEV_V1_EVALUATION_MATRIX.json)):**
   - Evaluates five pre-frozen configurations side-by-side: **`B0`** (verified equivalent to Router v4), **`B1`**, **`B2-A`** (preferred research candidate from historical regression), **`B2-B`**, and **`Frozen Router v5`** (`E6_tau_9_0_full_12_0`). No adaptive tuning or new parameter grids.
   - DRR cell eligibility gates (per `PROTOCOL.md`): exact `B0` gate parity, `0` hard invariants, `gap == 0`, `FPR <= 10%`, `P95 < 50 ms`, `Macro Recall >= 90%`, `>= +0.5 pp` gain over matched control with non-decreasing single/multi/CMSR; tie-break: highest exact `Macro Recall` → `CMSR` → lower `FPR` → fewer added components → lexical `config_id`. Report `3% FPR` and `10 ms P95` as aspirational diagnostics only.
   - Latency schedule: Python `3.14.2`, warmup all `400` prompts once, timed run = **`400` sorted prompts × `20` repetitions = `8,000` timed `.route()` calls** (`perf_counter_ns()`, GC disabled/restored in `finally`, nearest-rank `P95` index `7599`, all outliers retained).
