# AI & Human Annotation Guidelines: Real-World Developer Prompt Corpus

**Project:** The Commandment  
**Document ID:** `REAL_WORLD_CORPUS_ANNOTATION_GUIDELINES.md`  
**Target Catalog:** The Commandment 95-Skill Canonical Routable Catalog  
**Status:** PROPOSED & READY FOR AI-ASSISTED MULTI-LABEL ANNOTATION (AUTH-03b)

---

## 1. Principles of AI-Assisted Multi-Label Skill Annotation

The purpose of annotating this real-world developer corpus is to establish an objective, empirical benchmark for The Commandment skill router. Per user approval under AUTH-03b, the primary annotation workflow is **AI-assisted multi-label reference annotation with independent two-pass AI review and human adjudication of unresolved cases**.

### The Three Golden Rules of Annotation:

> [!CAUTION]
> **Rule 1: Never infer ground truth from past assistant actions.**  
> In historical conversations, the AI assistant may have loaded skills that were unnecessary, hallucinated tools, or failed to load skills that were needed. Annotators (AI or human) must judge the prompt strictly on what the **developer actually requested**, not what the model happened to execute.

> [!IMPORTANT]
> **Rule 2: Standard coding tasks are NEGATIVE CONTROLS, not skill requests.**  
> An autonomous coding agent natively possesses file inspection, editing, terminal command execution, and code analysis capabilities. If a task can be performed using ordinary coding abilities (e.g. "fix this syntax error", "add a DeepSeek provider adapter in Python", "run pytest", "format this markdown file", "build ContextGuard.exe in Node.js"), it **does not require a skill**. It must be labeled `NEGATIVE_CONTROL`. Building an application called ContextGuard is general software engineering; only calling the `/contextguard` command requires the skill.

> [!NOTE]
> **Rule 3: Evaluate isolated prompts against the runtime contract.**  
> At runtime, The Commandment router executes during `PreInvocation` as `route(query_text: str)` without conversational history. If a prompt says `"proceed"`, `"continue"`, or `"fix it"`, the router receives only those words. Annotators must determine whether the isolated query itself contains sufficient information to route, or whether the expected behavior is `ABSTAIN_OR_CLARIFY`.

---

## 2. Standardized Category Definitions

Every prompt must be assigned to exactly one of the five primary categories:

### 2.1 `SINGLE_SKILL`
The prompt explicitly requires exactly one specialized skill from the 95-skill catalog to be accomplished correctly.
- **Criteria:** The developer intent directly references domain-specific workflows or specialized tools provided by a specific skill.
- **Examples:**
  - *"Check my context window usage and show token telemetry via `/contextguard`"* $\rightarrow$ `['contextguard']`
  - *"Create a knowledge graph of this repository using Graphify"* $\rightarrow$ `['graphify']`
  - *"Inspect the Chrome DevTools network tab for failed API requests"* $\rightarrow$ `['chrome-devtools']`
  - *"Authenticate with Google Cloud using Application Default Credentials"* $\rightarrow$ `['google-cloud-recipe-auth']`

### 2.2 `MULTI_SKILL`
The prompt requests an end-to-end task that cannot be satisfied without the active composition of two or more distinct skills from the catalog.
- **Criteria:** Multiple distinct specialized capabilities are jointly required. The Commandment must support multi-skill routing (up to 8 recommended skills).
- **Examples:**
  - *"Audit this web app for accessibility using Chrome DevTools and check modern CSS layout best practices"* $\rightarrow$ `['a11y-debugging', 'modern-web-guidance']`
  - *"Investigate memory leaks in this Node.js webapp and inspect DevTools heap snapshot"* $\rightarrow$ `['chrome-devtools', 'memory-leak-debugging']`
  - *"Write an automated workflow to summarize emails and run on schedule"* $\rightarrow$ `['automation', 'run-workflow']`

### 2.3 `NEGATIVE_CONTROL`
The prompt represents an ordinary software engineering, debugging, documentation, or conversation request that should **NOT** trigger any specialized skill.
- **Criteria:** General programming (Python, JS, SQL, Rust), git operations, code refactoring, test suite runs, building applications, and conversational acknowledgments.
- **Expected Router Output:** Empty shortlist (`[]`).
- **Examples:**
  - *"Implement one useful future feature in Writex: DeepSeek API provider"* $\rightarrow$ `NEGATIVE_CONTROL`
  - *"Add regression tests in pytest for file formatting"* $\rightarrow$ `NEGATIVE_CONTROL`
  - *"Write a python function to parse json lines"* $\rightarrow$ `NEGATIVE_CONTROL`
  - *"git status"* $\rightarrow$ `NEGATIVE_CONTROL`
  - *"Build ContextGuardBox.ps1 and compile C# runner"* $\rightarrow$ `NEGATIVE_CONTROL` (Developing the tool is general coding)

### 2.4 `CAPABILITY_GAP`
The developer explicitly asks for a specialized tool, platform, or capability that is not covered by any of the 95 skills in the catalog.
- **Criteria:** Requests targeting external cloud platforms (AWS SAM, Azure Bicep, Terraform Cloud, Pulumi, Snowflake, Unreal Engine, ROS) or domain-specific tools absent from the inventory.
- **Expected Router Output:** Clean abstention / empty shortlist (`[]`).
- **Examples:**
  - *"Deploy this container to AWS ECS using Fargate and Terraform"* $\rightarrow$ `CAPABILITY_GAP`
  - *"Build a native iOS Swift application with Xcode"* $\rightarrow$ `CAPABILITY_GAP`

### 2.5 `AMBIGUOUS`
The prompt is too fragmented, vague, or under-specified to identify technical intent in isolation.
- **Criteria:** Single-word greetings, accidental inputs, or fragmented phrases.
- **Expected Router Output:** Clean abstention / empty shortlist (`[]`).
- **Examples:**
  - *"h"* $\rightarrow$ `AMBIGUOUS`
  - *"hi"* $\rightarrow$ `AMBIGUOUS`

---

## 3. Two-Pass AI Evaluation Methodology

1. **Pass A (Initial Annotation):**
   - Independent AI evaluator examines prompt and authoritative 95-skill catalog.
   - Evaluates required skills, optional skills, priority, confidence, and justification.
   - Label status: `AI_PROPOSED`.
2. **Pass B (Independent Review Pass):**
   - Second independent AI evaluation without exposure to Pass A labels or router predictions.
   - Evaluates same prompt against catalog with independent justification.
3. **Consensus Reconciliation:**
   - **Full Agreement ($J(S_A, S_B) = 1.0$ and category matches):** Status $\rightarrow$ `AI_CONSENSUS`.
   - **Partial / Disagreement ($J(S_A, S_B) < 1.0$ or category differs):** Status $\rightarrow$ `AI_DISAGREEMENT` / `PENDING_HUMAN_ADJUDICATION`. Recorded in `disagreement_report.jsonl`.
   - Labels are designated `AI_REFERENCE_LABELS`, never confused with independently certified blind ground truth.

---

## 4. Authoritative 95-Skill Canonical Catalog

Annotators must only select skill IDs from this authoritative list:

`a11y-debugging`, `agy-customizations`, `antigravity-guide`, `automation`, `chrome-devtools`, `chrome-extensions`, `contextguard`, `cookie-debugging`, `debug-optimize-lcp`, `finding-google-skills`, `gcloud`, `generative_ui`, `google-antigravity-sdk`, `google-cloud-recipe-auth`, `google-cloud-recipe-onboarding`, `graphify`, `gsd-add-backlog`, `gsd-add-phase`, `gsd-add-tests`, `gsd-add-todo`, `gsd-analyze-dependencies`, `gsd-audit-fix`, `gsd-audit-milestone`, `gsd-audit-uat`, `gsd-autonomous`, `gsd-check-todos`, `gsd-cleanup`, `gsd-code-review`, `gsd-code-review-fix`, `gsd-complete-milestone`, `gsd-debug`, `gsd-discuss-phase`, `gsd-do`, `gsd-docs-update`, `gsd-execute-phase`, `gsd-explore`, `gsd-fast`, `gsd-forensics`, `gsd-health`, `gsd-help`, `gsd-import`, `gsd-insert-phase`, `gsd-intel`, `gsd-join-discord`, `gsd-list-phase-assumptions`, `gsd-list-workspaces`, `gsd-manager`, `gsd-map-codebase`, `gsd-milestone-summary`, `gsd-new-milestone`, `gsd-new-project`, `gsd-new-workspace`, `gsd-next`, `gsd-note`, `gsd-pause-work`, `gsd-plan-milestone-gaps`, `gsd-plan-phase`, `gsd-plant-seed`, `gsd-pr-branch`, `gsd-profile-user`, `gsd-progress`, `gsd-quick`, `gsd-reapply-patches`, `gsd-remove-phase`, `gsd-remove-workspace`, `gsd-research-phase`, `gsd-resume-work`, `gsd-review`, `gsd-review-backlog`, `gsd-scan`, `gsd-secure-phase`, `gsd-session-report`, `gsd-set-profile`, `gsd-settings`, `gsd-ship`, `gsd-stats`, `gsd-thread`, `gsd-ui-phase`, `gsd-ui-review`, `gsd-undo`, `gsd-update`, `gsd-validate-phase`, `gsd-verify-work`, `gsd-workstreams`, `gsheets`, `memory-leak-debugging`, `migrate-workflows`, `modern-web-guidance`, `permissioned-github`, `plugin`, `retrieving-developer-knowledge`, `reverse-engineer-anything`, `run-workflow`, `troubleshooting`, `ui-plugin-navigation`.
