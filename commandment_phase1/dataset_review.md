# Benchmark Dataset Review Report: The Commandment (Phase 1)

This report catalogs the 30 proposed benchmark prompts, categories, provenance, and proposed relevance labels.

> [!IMPORTANT]
> All labels listed below are **PROPOSED / INFERRED LABELS** pending human review and final approval.

## Summary Statistics

- **Total Prompts:** 30
- **Development Set:** 20 prompts
- **Held-Out Set:** 10 prompts
- **Multi-Skill Prompts:** 4 (2 Dev, 2 Holdout)
- **No-Skill Prompts (Negative Controls):** 4 (2 Dev, 2 Holdout)
- **Ambiguous Prompts:** 3 (2 Dev, 1 Holdout)
- **Hard-to-Retrieve Prompts (Low Lexical Overlap):** 5 (3 Dev, 2 Holdout)
- **Duplicate Candidate Tests:** 2 (1 Dev, 1 Holdout)

## Development Set (20 Prompts)

| ID | Category | Source Type | Prompt | Required Skills | Acceptable Skills | Hard? | Ambiguous? |
|---|---|---|---|---|---|:---:|:---:|
| **DEV-01** | cloud-auth | `paraphrased` | How do I authenticate my service account to access Google Cloud Storage buckets? | `google-cloud-recipe-auth` | `google-cloud-recipe-auth`, `gcloud`, `finding-google-skills` | No | No |
| **DEV-02** | accessibility | `synthetic` | Audit my web application's buttons, modal focus, and form fields for WCAG accessibility compliance. | `a11y-debugging` | `a11y-debugging`, `chrome-devtools` | No | No |
| **DEV-03** | planning-execution | `paraphrased_workflow` | Plan phase 3 for building user profile settings and then execute all its plans in waves. | `gsd-plan-phase`, `gsd-execute-phase` | `gsd-plan-phase`, `gsd-execute-phase`, `gsd-discuss-phase` | No | No |
| **DEV-04** | frontend-extension | `synthetic` | Build a Manifest V3 popup extension with a custom dark-mode toggle following modern CSS standards. | `chrome-extensions`, `modern-web-guidance` | `chrome-extensions`, `modern-web-guidance`, `generative_ui` | No | No |
| **DEV-05** | general-programming | `synthetic` | What is the difference between an abstract class and an interface in TypeScript? | *(None)* | *(None)* | No | No |
| **DEV-06** | general-programming | `synthetic` | Write a pure Python function to compute the Fibonacci sequence up to N with memoization. | *(None)* | *(None)* | No | No |
| **DEV-07** | code-review | `paraphrased` | Review the codebase for problems, bugs, and architectural concerns. | *(None)* | `gsd-code-review`, `gsd-map-codebase`, `gsd-audit-fix`, `gsd-scan` | No | Yes |
| **DEV-08** | performance | `synthetic` | Help me optimize my application performance and reduce overhead. | *(None)* | `debug-optimize-lcp`, `memory-leak-debugging` | No | Yes |
| **DEV-09** | performance-lcp | `synthetic` | My hero image takes 4.5 seconds to paint on mobile devices and kills my Core Web Vitals score. | `debug-optimize-lcp` | `debug-optimize-lcp`, `chrome-devtools`, `modern-web-guidance` | Yes | No |
| **DEV-10** | memory-leak | `synthetic` | Our Node server memory footprint keeps climbing steadily until it crashes with an out of memory error after 6 hours under load. | `memory-leak-debugging` | `memory-leak-debugging`, `chrome-devtools` | Yes | No |
| **DEV-11** | verification | `paraphrased` | Now run the verification conversational loop for the work we just finished building. | `gsd-verify-work` | `gsd-verify-work`, `gsd-audit-uat` | No | No |
| **DEV-12** | sheets | `synthetic` | Export this spreadsheet data to CSV and format column C as currency in Google Sheets. | `gsheets` | `gsheets` | No | No |
| **DEV-13** | reverse-engineering | `synthetic` | Reverse engineer this stripped ELF ARM binary to locate the cryptographic validation function. | `reverse-engineer-anything` | `reverse-engineer-anything` | No | No |
| **DEV-14** | context-monitor | `paraphrased` | Monitor my token window and show my conversation peak usage history. | `contextguard` | `contextguard` | No | No |
| **DEV-15** | plugins | `synthetic` | Create a new plugin bundle containing custom skills, rules, and hooks packaged under a single namespace. | `plugin` | `plugin`, `agy-customizations` | No | No |
| **DEV-16** | apk-analysis | `synthetic` | Disassemble this APK package and extract its AndroidManifest.xml and dex bytecode. | `reverse-engineer-anything` | `reverse-engineer-anything` | Yes | No |
| **DEV-17** | knowledge-graph | `synthetic` | Generate an interactive HTML knowledge graph visualization showing clustered communities from my notes. | `graphify` | `graphify`, `generative_ui` | No | No |
| **DEV-18** | cookie-debugging | `synthetic` | Troubleshoot why our user session cookies are dropped on cross-site redirects and fix the SameSite cookie headers. | `cookie-debugging` | `cookie-debugging`, `chrome-devtools`, `troubleshooting` | No | No |
| **DEV-19** | antigravity-customizations | `paraphrased` | Explain the loading priority between workspace rules in .agents and global rules in ~/.gemini/config. | `agy-customizations` | `agy-customizations`, `antigravity-guide` | No | No |
| **DEV-20** | project-init | `real_workflow` | Initialize a brand new software project with deep context gathering and PROJECT.md roadmap. | `gsd-new-project` | `gsd-new-project` | No | No |

## Held-Out Evaluation Set (10 Prompts)

| ID | Category | Source Type | Prompt | Required Skills | Acceptable Skills | Hard? | Ambiguous? |
|---|---|---|---|---|---|:---:|:---:|
| **HOLD-01** | automation | `synthetic` | How do I create and manage a scheduled recurring automation task that triggers every Monday morning? | `automation` | `automation` | No | No |
| **HOLD-02** | ui-workflow | `synthetic` | Plan a UI design contract specification for the new checkout form and review the visual layout afterwards. | `gsd-ui-phase`, `gsd-ui-review` | `gsd-ui-phase`, `gsd-ui-review`, `modern-web-guidance` | No | No |
| **HOLD-03** | general-networking | `synthetic` | Explain how the TCP three-way handshake works with SYN and ACK packet sequences. | *(None)* | *(None)* | No | No |
| **HOLD-04** | general-database | `synthetic` | Convert this SQL query using IFNULL and GROUP_CONCAT from MySQL to PostgreSQL syntax. | *(None)* | *(None)* | No | No |
| **HOLD-05** | project-status | `paraphrased` | Check what is left to do in the current project progress. | *(None)* | `gsd-progress`, `gsd-check-todos`, `gsd-stats` | No | Yes |
| **HOLD-06** | cookie-auth | `synthetic` | Users are getting logged out randomly whenever they navigate between subdomains on Safari browsers. | `cookie-debugging` | `cookie-debugging`, `chrome-devtools` | Yes | No |
| **HOLD-07** | backlog | `real_workflow` | Turn this freeform thought about adding multi-tenancy into the parking lot. | `gsd-add-backlog` | `gsd-add-backlog`, `gsd-note` | Yes | No |
| **HOLD-08** | gcp-multi | `synthetic` | Setup a new Google Cloud project, configure billing, and look up the IAM permissions for BigQuery admin. | `google-cloud-recipe-onboarding`, `retrieving-developer-knowledge` | `google-cloud-recipe-onboarding`, `retrieving-developer-knowledge`, `gcloud`, `google-cloud-recipe-auth` | No | No |
| **HOLD-09** | doc-retrieval | `paraphrased` | Look up official Google documentation for Gemini API streaming structured outputs syntax. | `retrieving-developer-knowledge` | `retrieving-developer-knowledge`, `finding-google-skills` | No | No |
| **HOLD-10** | migration | `synthetic` | Migrate all our legacy workflow files in .gemini to modern SKILL.md format across global config. | `migrate-workflows` | `migrate-workflows`, `agy-customizations` | No | No |

## Annotation Details & Failure Criteria

1. **Required Skills:** Crucial skills that must enter the retrieval shortlist (Top-k) for the agent to execute the task reliably.
2. **Acceptable Skills:** Relevant supporting skills or plausible alternatives that provide helpful context.
3. **Avoid Skills:** Known distractors or conflicting skills that must not crowd out relevant skills.
4. **No-Skill Prompts:** Negative controls used to measure False Positive rates under confidence thresholds.
