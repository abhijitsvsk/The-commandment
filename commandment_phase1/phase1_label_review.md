# The Commandment: Phase 1 Human Label Review Packet (Finalized Schema)

**Target Directory:** `d:\Z_shared\Gravity needs\decide\commandment_phase1\`  
**Review Status:** **REVISED & FINALIZED FOR HUMAN SIGN-OFF**  
**Core Integrity Commitments:**
1. **Preservation of Raw Files:** `labels_dev.jsonl` and `labels_holdout.jsonl` are preserved on disk and will **not** be overwritten until you give final approval.
2. **Exploratory Held-Out Status:** The 10-prompt held-out split is designated as **Exploratory (De-blinded)** because rankings and candidate outputs were inspected during the Phase 1 audit. It is preserved for continuous auditability, but is not presented as a blind test confirmation.
3. **Method D Permanently Invalidated:** Due to `"parking"` vocabulary leakage in `retrieval_benchmark.py`, Method D held-out evaluation is formally invalidated as an unbiased measure of generalization.
4. **Negative Control Limitation:** The current dataset contains only $N=2$ negative controls per split. Statistically, validating a $\le 10\%$ false-positive rate at a 95% confidence level requires $\ge 29$ independent zero-error negative-control trials. This is formally recorded as an unresolved evaluation requirement.

---

## 1. Finalized Evaluation & Label Schema

Every benchmark prompt is annotated with a primary **Requirement Class**, a secondary **Case Type**, and precisely defined candidate skill sets:

```json
{
  "id": "DEV-01",
  "requirement_class": "REQUIRED_SKILL", 
  "case_type": "single_skill",
  "required_skills": ["google-cloud-recipe-auth"],
  "acceptable_skills": ["gcloud", "finding-google-skills"],
  "fallback_candidates": [],
  "known_negative_examples": ["chrome-devtools", "gsd-plan-phase"],
  "incompatible_skills": [],
  "difficulty": "standard",
  "notes": "Authenticating a GCP service account to Cloud Storage requires Google Cloud auth guidance."
}
```

### A. Primary Requirement Class (Mutually Exclusive)
* **`REQUIRED_SKILL`**: A specialized installed skill is genuinely necessary to fulfill the request. Evaluated via Required-Skill Recall (Macro, Micro, Per-Prompt partial credit, All-Required Hit Rate).
* **`NO_SKILL_NEEDED`**: General programming, syntax, factual CS, or conversational queries where no specialized tool is needed. Required Recall is **N/A**; evaluated strictly on **False Positive Trigger Rate** (top score $\ge \theta_{\text{frozen}} = 10.0$).
* **`AMBIGUOUS_OR_UNCERTAIN`**: Tasks with broad or underspecified intent, or tasks with an installed tool capability gap. Required Recall is **N/A**; evaluated on **Acceptable-Candidate Hit Rate@k**. Excluded from false-positive counts.

### B. Secondary Case Type
* `single_skill`: Clear, unambiguous task requiring exactly one specific skill.
* `multi_skill`: Workflow explicitly requiring composition of two or more distinct skills.
* `no_skill`: Negative control where general foundational LLM knowledge suffices.
* `ambiguous_intent`: Broad user request where multiple skills could apply, but user has not specified methodology or scope.
* `capability_gap`: Specific tool request that exceeds the capabilities of installed tools (e.g. Safari browser debugging).
* `context_dependent`: Resolution depends on active project state, session context, or user workflow history.
* `hard_to_retrieve`: Colloquial vocabulary, jargon mismatches, or semantic phrasing distant from skill titles.
* `duplicate_or_conflict`: Target skill has duplicate installations across plugin/global roots, or potential overlap.

### C. Negative Label Definitions
* **`known_negative_examples`**: Specific skills known to be poor or irrelevant recommendations for this prompt (migrated from former `avoid_skills`). Non-exhaustive.
* **`incompatible_skills`**: Skills that directly conflict with explicit task constraints (e.g. Chrome DevTools live automation for a Safari task, or heavy external frameworks when pure standard library is requested). Must cite specific technical incompatibility.
* **`acceptable_skills`**: Skills that can meaningfully help with the task, even when not strictly required.
* **`fallback_candidates`**: Conceptual documentation fallbacks when an active tool capability gap exists (not equivalent to functional tools).

---

## 2. Complete Development Set Review (20 Prompts)

| ID | Prompt Text | Category | Requirement Class | Case Type | Proposed Required Skills | Acceptable Skills | Fallback Candidates | Known Negative Examples | Incompatible Skills |
|---|---|---|---|---|---|---|---|---|---|
| **DEV-01** | *How do I authenticate my service account to access Google Cloud Storage buckets?* | Cloud Auth | `REQUIRED_SKILL` | `single_skill` | `google-cloud-recipe-auth` | `gcloud`, `finding-google-skills` | *(None)* | `chrome-devtools`, `gsd-plan-phase` | *(None)* |
| **DEV-02** | *Audit my web application's buttons, modal focus, and form fields for WCAG accessibility compliance.* | Accessibility | `REQUIRED_SKILL` | `single_skill` | `a11y-debugging` | `chrome-devtools` | *(None)* | `gsd-execute-phase`, `gsheets` | *(None)* |
| **DEV-03** | *Plan phase 3 for building user profile settings and then execute all its plans in waves.* | Planning & Exec | `REQUIRED_SKILL` | `multi_skill` | `gsd-plan-phase`, `gsd-execute-phase` | `gsd-discuss-phase` | *(None)* | `chrome-extensions`, `reverse-engineer-anything` | *(None)* |
| **DEV-04** | *Build a Manifest V3 popup extension with a custom dark-mode toggle following modern CSS standards.* | Frontend / Ext | `REQUIRED_SKILL` | `multi_skill` | `chrome-extensions`, `modern-web-guidance` | `generative_ui` | *(None)* | `gcloud`, `gsd-audit-uat` | *(None)* |
| **DEV-05** | *What is the difference between an abstract class and an interface in TypeScript?* | Programming | `NO_SKILL_NEEDED` | `no_skill` | *(None)* | *(None)* | *(None)* | `gsd-plan-phase`, `chrome-devtools`, `reverse-engineer-anything` | *(None)* |
| **DEV-06** | *Write a pure Python function to compute the Fibonacci sequence up to N with memoization.* | Programming | `NO_SKILL_NEEDED` | `no_skill` | *(None)* | *(None)* | *(None)* | `gsd-debug`, `gsd-fast`, `a11y-debugging` | *(None)* |
| **DEV-07** | *Review the codebase for problems, bugs, and architectural concerns.* | Code Review | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | *(None)* | `gsd-code-review`, `gsd-map-codebase`, `gsd-audit-fix`, `gsd-scan` | *(None)* | `chrome-extensions`, `gsheets` | *(None)* |
| **DEV-08** | *Help me optimize my application performance and reduce overhead.* | Performance | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | *(None)* | `debug-optimize-lcp`, `memory-leak-debugging` | *(None)* | `gsd-undo`, `gsheets` | *(None)* |
| **DEV-09** | *My hero image takes 4.5 seconds to paint on mobile devices and kills my Core Web Vitals score.* | Performance LCP | `REQUIRED_SKILL` | `hard_to_retrieve` | `debug-optimize-lcp` | `chrome-devtools`, `modern-web-guidance` | *(None)* | `reverse-engineer-anything`, `gsheets` | *(None)* |
| **DEV-10** | *Our Node server memory footprint keeps climbing steadily until it crashes with an out of memory error after 6 hours under load.* | Memory Leak | `REQUIRED_SKILL` | `hard_to_retrieve` | `memory-leak-debugging` | `chrome-devtools` | *(None)* | `gcloud`, `gsd-plan-phase` | *(None)* |
| **DEV-11** | *Now run the verification conversational loop for the work we just finished building.* | Verification | `REQUIRED_SKILL` | `single_skill` | `gsd-verify-work` | `gsd-audit-uat` | *(None)* | `gsd-new-project`, `chrome-extensions` | *(None)* |
| **DEV-12** | *Export this spreadsheet data to CSV and format column C as currency in Google Sheets.* | Spreadsheet | `REQUIRED_SKILL` | `single_skill` | `gsheets` | *(None)* | *(None)* | `gcloud`, `chrome-devtools` | *(None)* |
| **DEV-13** | *Reverse engineer this stripped ELF ARM binary to locate the cryptographic validation function.* | Reverse Eng | `REQUIRED_SKILL` | `single_skill` | `reverse-engineer-anything` | *(None)* | *(None)* | `chrome-devtools`, `gsd-plan-phase` | *(None)* |
| **DEV-14** | *Monitor my token window and show my conversation peak usage history.* | Context Monitor | `REQUIRED_SKILL` | `duplicate_or_conflict` | `contextguard` | *(None)* | *(None)* | `gsd-plan-phase`, `gcloud` | *(None)* |
| **DEV-15** | *Create a new plugin bundle containing custom skills, rules, and hooks packaged under a single namespace.* | Plugins | `REQUIRED_SKILL` | `single_skill` | `plugin` | `agy-customizations` | *(None)* | `chrome-extensions`, `gcloud` | *(None)* |
| **DEV-16** | *Disassemble this APK package and extract its AndroidManifest.xml and dex bytecode.* | APK Analysis | `REQUIRED_SKILL` | `hard_to_retrieve` | `reverse-engineer-anything` | *(None)* | *(None)* | `chrome-extensions`, `gcloud` | *(None)* |
| **DEV-17** | *Generate an interactive HTML knowledge graph visualization showing clustered communities from my notes.* | Knowledge Graph | `REQUIRED_SKILL` | `single_skill` | `graphify` | `generative_ui` | *(None)* | `gsheets`, `gcloud` | *(None)* |
| **DEV-18** | *Troubleshoot why our user session cookies are dropped on cross-site redirects and fix the SameSite cookie headers.* | Cookie Auth | `REQUIRED_SKILL` | `single_skill` | `cookie-debugging` | `chrome-devtools`, `troubleshooting` | *(None)* | `gsd-plan-phase`, `gsheets` | *(None)* |
| **DEV-19** | *Explain the loading priority between workspace rules in .agents and global rules in ~/.gemini/config.* | Customizations | `REQUIRED_SKILL` | `single_skill` | `agy-customizations` | `antigravity-guide` | *(None)* | `gsd-plan-phase`, `chrome-devtools` | *(None)* |
| **DEV-20** | *Initialize a brand new software project with deep context gathering and PROJECT.md roadmap.* | Project Init | `REQUIRED_SKILL` | `single_skill` | `gsd-new-project` | *(None)* | *(None)* | `gsd-complete-milestone`, `chrome-extensions` | *(None)* |

---

## 3. Complete Held-Out Set Review (10 Prompts — Exploratory Partition)

| ID | Prompt Text | Category | Requirement Class | Case Type | Proposed Required Skills | Acceptable Skills | Fallback Candidates | Known Negative Examples | Incompatible Skills |
|---|---|---|---|---|---|---|---|---|---|
| **HOLD-01** | *How do I create and manage a scheduled recurring automation task that triggers every Monday morning?* | Automation | `REQUIRED_SKILL` | `single_skill` | `automation` | *(None)* | *(None)* | `gsd-plan-phase`, `chrome-devtools` | *(None)* |
| **HOLD-02** | *Plan a UI design contract specification for the new checkout form and review the visual layout afterwards.* | UI Workflow | `REQUIRED_SKILL` | `multi_skill` | `gsd-ui-phase`, `gsd-ui-review` | `modern-web-guidance` | *(None)* | `gcloud`, `reverse-engineer-anything` | *(None)* |
| **HOLD-03** | *Explain how the TCP three-way handshake works with SYN and ACK packet sequences.* | Networking | `NO_SKILL_NEEDED` | `no_skill` | *(None)* | *(None)* | *(None)* | `chrome-devtools`, `troubleshooting`, `gsd-plan-phase` | *(None)* |
| **HOLD-04** | *Convert this SQL query using IFNULL and GROUP_CONCAT from MySQL to PostgreSQL syntax.* | Database | `NO_SKILL_NEEDED` | `no_skill` | *(None)* | *(None)* | *(None)* | `gcloud`, `gsd-fast` | *(None)* |
| **HOLD-05** | *Check what is left to do in the current project progress.* | Project Status | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | *(None)* | `gsd-progress`, `gsd-check-todos`, `gsd-stats` | *(None)* | `chrome-extensions`, `gsheets` | *(None)* |
| **HOLD-06** | *Users are getting logged out randomly whenever they navigate between subdomains on Safari browsers.* | Cookie Auth | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | *(None)* | *(None)* | `cookie-debugging`, `modern-web-guidance` | `gsd-plan-phase`, `gcloud` | `cookie-debugging` *(incompatible for live Safari execution)* |
| **HOLD-07** | *Turn this freeform thought about adding multi-tenancy into the parking lot.* | Backlog | `REQUIRED_SKILL` | `hard_to_retrieve` | `gsd-add-backlog` | `gsd-note` | *(None)* | `gsd-execute-phase`, `chrome-devtools` | *(None)* |
| **HOLD-08** | *Setup a new Google Cloud project, configure billing, and look up the IAM permissions for BigQuery admin.* | GCP Multi | `REQUIRED_SKILL` | `multi_skill` | `google-cloud-recipe-onboarding`, `retrieving-developer-knowledge` | `gcloud`, `google-cloud-recipe-auth` | *(None)* | `chrome-devtools`, `gsheets` | *(None)* |
| **HOLD-09** | *Look up official Google documentation for Gemini API streaming structured outputs syntax.* | Doc Retrieval | `REQUIRED_SKILL` | `duplicate_or_conflict` | `retrieving-developer-knowledge` | `finding-google-skills` | *(None)* | `chrome-devtools`, `gsd-plan-phase` | *(None)* |
| **HOLD-10** | *Migrate all our legacy workflow files in .gemini to modern SKILL.md format across global config.* | Migration | `REQUIRED_SKILL` | `single_skill` | `migrate-workflows` | `agy-customizations` | *(None)* | `chrome-devtools`, `gsheets` | *(None)* |

---

## 4. Detailed Case Analyses & Diagnostic Protocols

### A. Safari Cookie Debugging (`HOLD-06`) Capability-Gap Diagnostic
* **Explicit Incompatibility:** [`cookie-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) instructions mandate Chrome DevTools MCP tools (`list_network_requests`, `get_network_request`, `new_page`, `evaluate_script`). It connects strictly to Chromium instances; it **cannot attach to or inspect Apple Safari**.
* **Installed Inventory Check:** Comprehensive scan of all 97 installed skills confirmed **zero installed skills provide Safari browser debugging**.
* **Diagnostic Protocol:**
  - `requirement_class`: `AMBIGUOUS_OR_UNCERTAIN`
  - `case_type`: `capability_gap`
  - `required_skills`: `[]` (Required recall = `N/A`)
  - `fallback_candidates`: `["cookie-debugging", "modern-web-guidance"]` (conceptual reference only).
  - `incompatible_skills`: `["cookie-debugging"]` is flagged as incompatible for live execution because running its instructions on Safari will fail.
  - **Diagnostic Scoring:** Surfacing a fallback candidate is evaluated under a separate capability-gap diagnostic and **never** scored as equivalent to finding a functional Safari tool.

### B. Statistical Negative-Control Sample Size Proof
To rigorously evaluate whether a routing threshold guarantees a false-positive rate $p \le 10\%$ ($0.10$) at a 95% confidence level ($1 - \alpha = 0.95$):
$$\text{Binomial Probability of } 0 \text{ errors in } N \text{ trials: } P(X = 0) = (1 - p)^N$$
Setting $(1 - p_{\text{upper}})^N = 0.05$ with $p_{\text{upper}} = 0.10$:
$$N \ln(0.90) \le \ln(0.05) \implies N (-0.10536) \le -2.99573 \implies N \ge \frac{-2.99573}{-0.10536} \approx 28.43$$
$$\therefore N \ge 29 \text{ trials with zero false positives are mathematically required.}$$
* **Current Reality:** Dev has $N=2$ (`DEV-05`, `DEV-06`); Holdout has $N=2$ (`HOLD-03`, `HOLD-04`).
* With $0/2$ errors, the 95% upper bound is $(1 - 0.05^{1/2}) \approx 77.6\%$ error.
* Even pooling $N=4$ ($0/4$), the upper bound is $(1 - 0.05^{1/4}) \approx 52.7\%$ error.
* **Formal Ruling:** The Phase 1 benchmark **cannot validate a $\le 10\%$ false-positive rate**. Recorded as an unresolved evaluation limitation requiring expansion to $N \ge 29$ negative controls before Phase 2 router deployment.

---

## 5. Human Sign-Off Form

Please confirm your approval of this finalized review packet:

```text
# --- PHASE 1.1 REVIEW PACKET SIGN-OFF ---
1. Schema & Taxonomy (Requirement Class + Case Type + Fallback Candidates): [APPROVED / REVISE]
2. Development Set Annotations (DEV-01 to DEV-20): [APPROVED / REVISE]
3. Held-Out Exploratory Annotations (HOLD-01 to HOLD-10): [APPROVED / REVISE]
4. Safari HOLD-06 Capability-Gap Diagnostic Protocol: [APPROVED / REVISE]
5. Negative-Control Sample Size Limitation ($N \ge 29$ required): [APPROVED / REVISE]
```