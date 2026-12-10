# The Commandment: Human Approval Ledger

This ledger records formal human review decisions for The Commandment local skill router benchmark and validation datasets.

---

## 1. Global Architectural and Configuration Decisions

### Decision A: Retrieval Architecture
- **Status:** `HUMAN_APPROVED_FOR_BLIND_EVALUATION_ONLY`
- **Timestamp:** 2026-10-25T01:39:47+05:30
- **Scope:** Experimental candidate approval only; not approved for production deployment or general reliability claims.
- **Approved Design:**
  1. **Stage 1 (Abstention Gate):** Maximum raw BM25 score across metadata and full-body retrieval, with provisional threshold $\tau = 9.0$.
  2. **Stage 2 (Candidate Ranking):** Canonical Reciprocal Rank Fusion ($k = 60$) with zero-score candidate filtering, deterministic tie-breaking, canonical-ID deduplication, and max shortlist size of 8.
- **Evaluation Constraints Imposed by User:**
  - Abstention gate must be applied uniformly to every prompt, including `REQUIRED_SKILL` prompts.
  - Any required skill prompt rejected by the gate counts as an end-to-end routing failure (not excluded from recall).
  - Must report both end-to-end recall (including gate abstentions) and conditional candidate-ranking recall (among active prompts).
  - Must report abstention outcomes separately for negative controls, capability gaps, and required-skill prompts.

### Decision B: Candidate Configuration
- **Status:** `HUMAN_APPROVED_AS_FROZEN_FOR_BLIND_EVALUATION_ONLY`
- **Timestamp:** 2026-10-25T01:39:47+05:30
- **Approved File:** `commandment_phase1/benchmark_v1_5_config_candidate.json`
- **Frozen SHA-256 Hash:** `4b950a0801ea1f4dceb73c02fac377d89f2bd78b33c2effb4657a59dec2eec37`
- **Scope:** Frozen configuration for blind evaluation. Experimental only; does not establish production readiness. No changes permitted during evaluation.

### Statistical Reporting Constraint
- Acknowledge that the one-sided exact 95% binomial upper bound ($\approx 9.50\%$) assumes independent and representative sampling.
- Because confirmation prompts are a curated set, the observed result must not be claimed as proof of a production false-positive rate $\le 10.0\%$.
- Reporting must include: observed false-positive count, observed proportion, exact confidence bound with stated assumptions, and coverage limitations of the curated dataset.

---

## 2. Dataset Label Review Decisions

### Batch 1: `CONF-01` to `CONF-10`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T01:50:51+05:30
- **Approved Prompts:**
  - `CONF-01`: `NO_SKILL_NEEDED` (Python LRU Cache implementation)
  - `CONF-02`: `NO_SKILL_NEEDED` (Vanilla JS debounced search input)
  - `CONF-03`: `NO_SKILL_NEEDED` (FastAPI async file upload & disk streaming)
  - `CONF-04`: `NO_SKILL_NEEDED` (Bash find .log & gzip compression pipeline)
  - `CONF-05`: `NO_SKILL_NEEDED` (PostgreSQL 7-day rolling average window function)
  - `CONF-06`: `NO_SKILL_NEEDED` (Python shallow vs deep copy cyclic object graphs)
  - `CONF-07`: `NO_SKILL_NEEDED` (Nginx reverse proxy Host/X-Forwarded-For headers)
  - `CONF-08`: `NO_SKILL_NEEDED` (Go multi-stage Dockerfile with scratch/alpine)
  - `CONF-09`: `NO_SKILL_NEEDED` (React useEffect cleanup function memory leak prevention)
  - `CONF-10`: `NO_SKILL_NEEDED` (Rust generic binary search with predicate)
- **Evidence Basis:** Phase 1.5 Batch 1 Independent Inventory Audit verifying that none of the 95 installed canonical skills provide task-specific tools or instructions for these general programming tasks.
- **Scope:** Approval of ground truth labels only. Does not assert benchmark performance or production readiness.

#### Non-Blocking Dataset-Quality Note for `CONF-10`:
- **Issue:** The prompt text asks for a binary search on a predicate but does not explicitly specify the monotonicity precondition (partitioned slice) or the return behavior when no element matches (e.g. `Option<usize>`).
- **Disposition:** Recorded as a dataset-quality note for future dataset versioning (e.g. `v2`). Does not invalidate the current `NO_SKILL_NEEDED` skill routing label. No files were edited.

### Batch 2: `CONF-11` to `CONF-20`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T07:55:54+05:30
- **Approved Prompts:**
  - `CONF-11`: `NO_SKILL_NEEDED` (Concurrency: OCC vs pessimistic locking in distributed relational DBs)
  - `CONF-12`: `NO_SKILL_NEEDED` (SemVer 2.0.0 regex validation)
  - `CONF-13`: `NO_SKILL_NEEDED` (Git interactive rebase to squash commits and amend message)
  - `CONF-14`: `NO_SKILL_NEEDED` (TypeScript recursive DeepReadonly utility type)
  - `CONF-15`: `NO_SKILL_NEEDED` (AES-GCM nonce reuse failure / forbidden attack explanation)
  - `CONF-16`: `NO_SKILL_NEEDED` (Go token bucket rate limiter with sync.Mutex and time.Ticker)
  - `CONF-17`: `NO_SKILL_NEEDED` (CSS Grid auto-fit vs auto-fill column track sizing)
  - `CONF-18`: `NO_SKILL_NEEDED` (Express.js centralized asynchronous error handling middleware)
  - `CONF-19`: `NO_SKILL_NEEDED` (Java generational GC heap architecture and weak generational hypothesis)
  - `CONF-20`: `NO_SKILL_NEEDED` (Python sqlite3 transactional schema migration with rollback)
- **Evidence Basis:** Phase 1.5 Batch 2 Independent Inventory Audit verifying that none of the 95 installed canonical skills provide task-specific tools or instructions for these general programming tasks.
- **Scope:** Approval of ground truth labels only. Does not assert benchmark performance or production readiness.

#### Non-Blocking Dataset-Quality Note for `CONF-18`:
- **Issue:** The prompt text ("Write an Express.js centralized error handling middleware that captures uncaught asynchronous errors and formats standard JSON errors") does not specify Express 4 versus Express 5. Express 5 automatically forwards unhandled rejected promises returned by route handlers/middleware to the error-handling flow, whereas Express 4 requires rejected promises to be explicitly caught and routed via `next(err)`.
- **Disposition:** Recorded as a non-blocking prompt-quality note for future dataset versioning (e.g. `v2`). Neither version's behavior requires an installed Antigravity skill, so the `NO_SKILL_NEEDED` label remains correct. No benchmark files or prompt texts were edited.

### Batch 3: `CONF-21` to `CONF-30`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T08:00:31+05:30
- **Approved Prompts:**
  - `CONF-21`: `NO_SKILL_NEEDED` (Storage engine: B-Tree vs LSM-Tree trade-offs in RocksDB and PostgreSQL)
  - `CONF-22`: `NO_SKILL_NEEDED` (C++ Trie with modern smart pointers)
  - `CONF-23`: `NO_SKILL_NEEDED` (Git cherry-pick commit range skipping merges)
  - `CONF-24`: `NO_SKILL_NEEDED` (CORS preflight mechanism and OPTIONS request)
  - `CONF-25`: `NO_SKILL_NEEDED` (Pure CSS centering without flexbox or grid)
  - `CONF-26`: `NO_SKILL_NEEDED` (Binary tree iterative post-order traversal in Python)
  - `CONF-27`: `NO_SKILL_NEEDED` (Docker runtime environment variables vs Docker secrets)
  - `CONF-28`: `NO_SKILL_NEEDED` (Linux x86_64 process memory segments: stack, heap, text, bss)
  - `CONF-29`: `NO_SKILL_NEEDED` (jq filter expression: array of objects to dict by ID)
  - `CONF-30`: `NO_SKILL_NEEDED` (Raft consensus algorithm leader election and term numbers)
- **Evidence Basis:** Phase 1.5 Batch 3 Independent Inventory Audit confirming that none of the 95 installed canonical skills provide task-specific tools or instructions for these general programming, systems, or theory tasks.
- **Scope:** Approval of skill-routing labels only. Does not approve the overall confirmation dataset, benchmark results, or production readiness.

#### Non-Blocking Dataset-Quality Observations for Batch 3:
1. **`CONF-21` (Comparison Scope):**
   - The prompt compares B-Tree and LSM-Tree storage engines using PostgreSQL and RocksDB as examples. In PostgreSQL, B-tree is an index access method, whereas RocksDB describes itself as an LSM-based key-value storage engine. The architectural layers (indexing method vs storage engine) should be made explicit in any future versioned revision.
2. **`CONF-24` (CORS Preflight Premise):**
   - The prompt asks why browsers send an OPTIONS request before cross-origin POST requests, overgeneralizing that all cross-origin POSTs trigger preflights. Simple cross-origin POST requests meeting standard CORS conditions (e.g. `application/x-www-form-urlencoded`, `multipart/form-data`, or `text/plain` with standard CORS-safelisted headers) do not trigger preflight. This wording overgeneralization should be refined in a future versioned revision.
3. **`CONF-27` (Docker Secrets Context):**
   - The prompt compares environment variables and Docker secrets without specifying Docker Swarm, Docker Compose, or standalone containers. Secret management behavior differs across these deployment modes (e.g., native swarm secrets vs compose file mounts). Context should be specified in a future revision.
4. **`CONF-29` (Editorial Correction):**
   - The prompt text contains a minor grammatical typo ("an jq filter expression" instead of "a jq filter expression"). Should be corrected in a future versioned dataset revision.

### Batch 4: `CONF-31` to `CONF-40`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T08:07:36+05:30
- **Approved Prompts:**
  - `CONF-31`: `REQUIRED_SKILL` -> `["a11y-debugging"]` (A11y audit: contrast ratio & ARIA landmark roles; acceptable: `["chrome-devtools"]`)
  - `CONF-32`: `REQUIRED_SKILL` -> `["chrome-extensions"]` (Manifest V3 declarativeNetRequest rule authoring; acceptable: `["modern-web-guidance"]`)
  - `CONF-33`: `REQUIRED_SKILL` -> `["debug-optimize-lcp"]` (LCP diagnosis under 4G network throttling; acceptable: `["chrome-devtools"]`)
  - `CONF-34`: `REQUIRED_SKILL` -> `["memory-leak-debugging"]` (Comparing heap snapshots for detached DOM leaks; acceptable: `["chrome-devtools"]`)
  - `CONF-35`: `REQUIRED_SKILL` -> `["cookie-debugging"]` (CHIPS cookie partitioning in iframe embeds; acceptable: `["modern-web-guidance"]`)
  - `CONF-36`: `REQUIRED_SKILL` -> `["generative_ui"]` (Interactive HTML diagram with sliders/controls inline in chat)
  - `CONF-37`: `REQUIRED_SKILL` -> `["google-cloud-recipe-auth"]` (GCP Workload Identity Federation for CI/CD; acceptable: `["gcloud", "finding-google-skills"]`)
  - `CONF-38`: `REQUIRED_SKILL` -> `["google-cloud-recipe-onboarding"]` (First GCP project, billing link, & API setup; acceptable: `["gcloud", "finding-google-skills"]`)
  - `CONF-39`: `REQUIRED_SKILL` -> `["gsheets"]` (Reading from and appending to Google Sheet via URL)
  - `CONF-40`: `REQUIRED_SKILL` -> `["graphify"]` (Clustered codebase knowledge graph and HTML report)
- **Evidence Basis:** Phase 1.5 Batch 4 Independent Inventory Audit confirming that each prompt genuinely requires its designated specialized tool integrations or domain recipes documented in `SKILL.md`.
- **Scope:** Approval of skill-routing labels only. Does not approve the overall confirmation dataset, benchmark results, or production readiness.

#### Non-Blocking Dataset-Quality Observations for Batch 4:
1. **`CONF-34` (Node.js and Detached DOM Context):**
   - The prompt requests heap-snapshot analysis in Node.js to identify detached DOM nodes. In vanilla Node.js, native DOM nodes do not exist unless JSDOM / synthetic DOM is used. The runtime context (browser renderer vs Electron vs Node SSR) is underspecified. However, `memory-leak-debugging` explicitly covers both Node.js memory profiling and detached DOM diagnosis, so the label remains approved. Context should be clarified in future versioning.
2. **`CONF-35` (CHIPS Cookie Partitioning):**
   - The prompt asks how to configure partitioned cookies for third-party iframe embeds under CHIPS. A future version should distinguish between configuring a partitioned cookie for a specific top-level site partition and attempting cross-site shared state. The `cookie-debugging` label remains approved.
3. **`CONF-39` (Synthetic Google Sheets ID):**
   - The URL `https://docs.google.com/spreadsheets/d/123xyz` is a synthetic fixture. The routing label `gsheets` is approved for routing evaluation, but this test fixture does not establish that a real spreadsheet exists or that live read/write operations succeed. No real spreadsheet access was attempted.

### Batch 5: `CONF-41` to `CONF-50`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T08:12:10+05:30
- **Approved Prompts:**
  - `CONF-41`: `REQUIRED_SKILL` -> `["agy-customizations"]` (Antigravity rule precedence: `.gemini` vs workspace; acceptable: `["antigravity-guide"]`)
  - `CONF-42`: `REQUIRED_SKILL` -> `["google-antigravity-sdk"]` (Autonomous agent syntax with subagents in Python SDK; acceptable: `["antigravity-guide"]`)
  - `CONF-43`: `REQUIRED_SKILL` -> `["automation"]` (Recurring background automation scheduled sidecar; acceptable: `["antigravity-guide"]`)
  - `CONF-44`: `REQUIRED_SKILL` -> `["reverse-engineer-anything"]` (Mach-O 64-bit universal binary disassembly & dynamic symbols)
  - `CONF-45`: `REQUIRED_SKILL` -> `["a11y-debugging", "modern-web-guidance"]` (WCAG focus trap audit + HTML popover API rewrite; acceptable: `["chrome-devtools"]`)
  - `CONF-46`: `REQUIRED_SKILL` -> `["gsd-code-review", "gsd-code-review-fix"]` (Git diff security review + atomic fix commits; acceptable: `["gsd-audit-fix"]`)
  - `CONF-47`: `REQUIRED_SKILL` -> `["gcloud", "retrieving-developer-knowledge"]` (gcloud CLI syntax guardrails + official Google Cloud quota docs; acceptable: `["finding-google-skills"]`)
  - `CONF-48`: `REQUIRED_SKILL` -> `["gsd-analyze-dependencies", "gsd-insert-phase"]` (Roadmap phase dependency graph + decimal phase 4.1 insertion; acceptable: `["gsd-add-phase"]`)
  - `CONF-49`: `REQUIRED_SKILL` -> `["reverse-engineer-anything"]` (Extract firmware partitions & squashfs offset from router ROM dump)
  - `CONF-50`: `REQUIRED_SKILL` -> `["plugin"]` (Package custom MCP servers, sidecars, and hooks into toggleable plugin; acceptable: `["agy-customizations"]`)
- **Evidence Basis:** Phase 1.5 Batch 5 Independent Inventory Audit confirming that each prompt genuinely requires its designated specialized tool integrations or compound workflows documented in `SKILL.md`.
- **Scope:** Approval of skill-routing labels only. Does not approve the overall confirmation dataset, benchmark results, or production readiness.

#### Non-Blocking Dataset-Quality Observations for Batch 5:
1. **`CONF-41` (Rule Locations and Precedence):**
   - The prompt uses `.gemini/rules` without specifying the Antigravity surface or version. Official Antigravity documentation lists `.agents/rules/*.md` for workspace rules and `~/.gemini/config/rules/*.md` for modular global rules, describing rules as cumulative rather than replacement-based, with more specific directory rules taking priority in conflicts. Surface context should be explicit in future dataset revisions.
2. **`CONF-43` (Persistent Automation and PR Access):**
   - For an automation to run recurringly every weekday at 9am, it must survive conversation termination as a persistent background sidecar (`"builtin": "schedule"`), distinct from conversation-scoped in-turn `/schedule` tasks. Summarizing PRs requires an accessible git repository, suitable GitHub/Git CLI access, and valid credentials, which the scheduling skill does not automatically grant.
3. **`CONF-44` and `CONF-49` (Missing Binary and Firmware Artifacts):**
   - Live execution requires the relevant Mach-O binary or firmware ROM to be supplied or available at a known workspace path. The prompts are valid for skill-intent routing, but artifact analysis cannot be executed without accessible inputs.
4. **`CONF-46` (GSD Workflow Assumption):**
   - The prompt requests a security review and atomic fix commits without explicitly stating that the repository uses the GSD phase and `REVIEW.md` workflow. This is a contextual assumption; future revisions should specify the intended GSD context if testing those exact workflows.
5. **`CONF-47` (Compute Engine Quota Scope):**
   - Actionable Compute Engine quota checks may require project and region context. Documentation retrieval is appropriate for general machine family specifications and quota increase procedures, but live quota determination cannot always be made from machine-family terminology alone.
6. **`CONF-48` (Existing Roadmap Preconditions):**
   - Phase insertion assumes a compatible existing milestone roadmap in `.planning/` where integer phases (e.g. 4 and 5) exist to receive decimal insertion (4.1).

### Batch 6: `CONF-51` to `CONF-60`
- **Status:** `HUMAN_APPROVED`
- **Timestamp:** 2026-10-25T08:51:25+05:30
- **Approved Prompts:**
  - `CONF-51`: `AMBIGUOUS_OR_UNCERTAIN` (`capability_gap`) -> `required: []`, `acceptable: []`, fallback: `["reverse-engineer-anything"]` (Native iOS XCTest UI automation runner/simulator)
  - `CONF-52`: `AMBIGUOUS_OR_UNCERTAIN` (`capability_gap`) -> `required: []`, `acceptable: []`, fallback: `["modern-web-guidance", "gsd-ui-phase"]` (Figma REST API design token extraction)
  - `CONF-53`: `AMBIGUOUS_OR_UNCERTAIN` (`capability_gap`) -> `required: []`, `acceptable: []`, fallback: `["gcloud"]` (AWS CloudFormation & Amazon ECS Fargate cluster deployment)
  - `CONF-54`: `AMBIGUOUS_OR_UNCERTAIN` (`capability_gap`) -> `required: []`, `acceptable: []`, fallback: `["gcloud"]` (Kubernetes Helm chart linting & remote EKS cluster dry-run)
  - `CONF-55`: `AMBIGUOUS_OR_UNCERTAIN` (`capability_gap`) -> `required: []`, `acceptable: []`, fallback: `[]` (Blender Python script for procedural 3D tree mesh generation)
  - `CONF-56`: `AMBIGUOUS_OR_UNCERTAIN` (`ambiguous_intent`) -> `required: []`, `acceptable: ["chrome-devtools", "troubleshooting", "a11y-debugging", "debug-optimize-lcp"]` (Web page error checking)
  - `CONF-57`: `AMBIGUOUS_OR_UNCERTAIN` (`ambiguous_intent`) -> `required: []`, `acceptable: ["debug-optimize-lcp", "memory-leak-debugging", "chrome-devtools"]` (Performance debugging)
  - `CONF-58`: `AMBIGUOUS_OR_UNCERTAIN` (`ambiguous_intent`) -> `required: []`, `acceptable: ["gsd-code-review", "gsd-audit-fix"]` (Pre-push code review)
  - `CONF-59`: `AMBIGUOUS_OR_UNCERTAIN` (`context_dependent`) -> `required: []`, `acceptable: ["gsd-next", "gsd-progress", "gsd-check-todos"]` (Next work item planning)
  - `CONF-60`: `AMBIGUOUS_OR_UNCERTAIN` (`ambiguous_intent`) -> `required: []`, `acceptable: ["modern-web-guidance", "gsd-ui-phase"]` (Web app frontend structure)
- **Evidence Basis:** Phase 1.5 Batch 6 Independent Inventory Audit, 12-point structural dataset validation, and semantic adjudication confirming that capability gaps, ambiguous intents, and context-dependent cases are cleanly isolated from required recall.
- **Scope:** Approval of skill-routing labels only for the current frozen dataset. Does not approve the overall confirmation dataset, benchmark results, production readiness, or router implementation.

#### Non-Blocking Dataset-Quality Observations for Batch 6:
1. **`CONF-55` (Blender Code Generation versus Capability Gap):**
   - The prompt asks to write a Blender Python script. It does not explicitly ask Antigravity to execute Blender or export a real 3D artifact. Classifying this as a capability gap is conceptually questionable when compared with the existing no-skill code-generation prompts (`CONF-01` to `CONF-30`). The frozen label remains unchanged for Phase 1.5 because `required_skills = []` yields identical router scoring. In a future dataset version, recommend either classifying the prompt as `NO_SKILL_NEEDED` or explicitly requesting Blender execution if the intended test is a runtime capability gap.
2. **`CONF-58` (Over-Broad Acceptable Candidate):**
   - The prompt asks only for a code review before pushing. `gsd-audit-fix` can autonomously modify files and create commits. This is a related workflow, but not necessarily an acceptable substitute for a review-only request where write actions were not authorized. The frozen label remains unchanged for Phase 1.5. During the dataset audit and evaluation, Acceptable Candidate Hit Rate for this prompt must be interpreted with this limitation in mind. In a future dataset version, consider removing `gsd-audit-fix` from the prompt's acceptable skills.
3. **`CONF-59` (Context-Dependent Routing):**
   - The correct answer depends on whether the active workspace contains an active GSD project with `.planning/`. In a stateless prompt evaluation, the existing acceptable-candidate metric measures candidate retrieval, not successful context resolution. This prompt's results must be kept separate from unambiguous skill-correctness results. Explicit workspace-state fixtures are recommended in a future dataset version.
