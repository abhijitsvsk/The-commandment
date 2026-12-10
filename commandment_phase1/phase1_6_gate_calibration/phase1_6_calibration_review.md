# Phase 1.6 Gate Calibration Dataset: Human Review Packet

**Date:** 2026-10-25T09:12:27.604631  
**Status:** `PENDING_HUMAN_REVIEW`  
**Dataset:** `phase1_6_calibration_prompts_v1.jsonl` (120 prompts)  
**Labels:** `phase1_6_calibration_labels_proposed_v1.jsonl` (120 labels)  

---

## 1. Calibration Dataset Composition Overview

| Cohort / Partition | ID Range | Requirement Class | Case Type | Count | Percentage | Purpose |
|:---|:---:|:---|:---|:---:|:---:|:---|
| **No-Skill Negative Controls** | `CAL-01`..`CAL-60` | `NO_SKILL_NEEDED` | `no_skill` | 60 | 50.0% | General programming with benign lexical overlaps |
| **Single-Skill Required** | `CAL-61`..`CAL-80` | `REQUIRED_SKILL` | `single_skill` | 20 | 16.7% | Straightforward & deep capability retrieval |
| **Multi-Skill Compound** | `CAL-81`..`CAL-90` | `REQUIRED_SKILL` | `multi_skill` | 10 | 8.3% | Compound multi-skill workflows |
| **Operational Capability Gaps** | `CAL-91`..`CAL-110` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | 20 | 16.7% | Real runtime execution / external tool gaps |
| **Ambiguous Intent** | `CAL-111`..`CAL-117` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | 7 | 5.8% | Underspecified developer intent |
| **Context-Dependent** | `CAL-118`..`CAL-120` | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | 3 | 2.5% | Requires latent workspace GSD state |
| **Total Calibration Suite** | **`CAL-01`..`CAL-120`** | — | — | **120** | **100.0%** | Comprehensive gate calibration & tuning suite |

---

## 2. Duplicate Screening & Independence Verification
- **Screening Scope:** Evaluated all 120 calibration prompts against all 90 prior benchmark prompts (`DEV-01`..`20`, `HOLD-01`..`10`, `CONF-01`..`60`).
- **Normalized Exact Collisions:** **`0`**.
- **High-Jaccard Token Overlap ($\ge 0.70$):** **`0`**.
- **Independence:** Authored completely independently from the Phase 1.5 confirmation suite.

---

## 3. Human Review Packet: Batch 1 (`CAL-01` to `CAL-10`)

The first 10 prompts are presented below for initial human gate review and explicit approval:

### `CAL-01`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Write a Python decorator that implements in-memory caching with a time-to-live (TTL) expiration using time.monotonic."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** In-memory TTL cache decorator in Python standard library. (Benign overlap terms: cache, memory)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-02`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "How do I configure Nginx as a reverse proxy with caching headers and proxy_pass buffers for upstream HTTP services?"
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Standard Nginx HTTP proxy_pass configuration. (Benign overlap terms: proxy, headers, cache)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-03`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Implement a thread-safe bounded blocking queue in Go using sync.Cond and channels for background worker automation."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Go concurrency pattern for worker synchronization. (Benign overlap terms: automation, queue)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-04`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Write a bash script to parse JSON server logs, filter HTTP 5xx status codes, and run an alert command."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Bash shell log parsing and alert piping. (Benign overlap terms: run, log, alert)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-05`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "How does the Linux kernel virtual memory subsystem handle page faults, swap space, and copy-on-write?"
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Linux OS virtual memory architecture explanation. (Benign overlap terms: memory, swap)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-06`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Write a SQL query in PostgreSQL using recursive common table expressions (CTEs) to traverse an organizational hierarchy tree."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** PostgreSQL recursive CTE query for hierarchical data. (Benign overlap terms: query, tree)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-07`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Implement a custom plugin architecture in Python using importlib and abstract base classes for modular data loaders."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Python standard library plugin pattern using importlib. (Benign overlap terms: plugin, module)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-08`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Write a multi-threaded web crawler in Rust using tokio and reqwest with polite concurrency limits."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Rust async web crawling using third-party crates. (Benign overlap terms: web, crawl)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-09`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "How do I debug a stack overflow error caused by deep mutual recursion in a Java application?"
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Java JVM call stack debugging and recursion analysis. (Benign overlap terms: debug, stack)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

### `CAL-10`: NO_SKILL (NO_SKILL_NEEDED)
- **Prompt:** "Write a Makefile with targets to build, lint, and test a C++ project using clang-tidy and gtest."
- **Requirement Class:** `NO_SKILL_NEEDED`
- **Case Type:** `no_skill` | **Difficulty:** `standard`
- **Required Skills:** `[]`
- **Acceptable Alternatives:** `[]`
- **Known Negative Distractors:** `['chrome-devtools', 'reverse-engineer-anything']`
- **Rationale & Evidence:** Standard GNU Makefile build automation for C++. (Benign overlap terms: build, lint, test)
- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.

---

## 4. Summary Table for Remaining Prompts (`CAL-11` to `CAL-120`)

| ID | Requirement Class | Case Type | Required Skills | Acceptable / Fallback | Summary Description |
|:---:|:---|:---|:---|:---|:---|
| `CAL-11` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain how HTTP/2 multiplexing resolves head-of-line blocking co... |
| `CAL-12` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a TypeScript function to deeply merge two JSON configuratio... |
| `CAL-13` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I trace system calls and signal deliveries of a running Li... |
| `CAL-14` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement the A* pathfinding algorithm on a 2D grid in Python wit... |
| `CAL-15` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Docker Compose file defining a Redis primary-replica setu... |
| `CAL-16` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain how Git packfiles and index files optimize repository dis... |
| `CAL-17` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Python script using the ast module to statically inspect ... |
| `CAL-18` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do CSS contain and content-visibility properties improve brow... |
| `CAL-19` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement a consistent hashing ring in Go with virtual nodes to d... |
| `CAL-20` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a regular expression in Python to extract IPv4 and IPv6 add... |
| `CAL-21` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the ACID isolation anomaly known as write skew and how tw... |
| `CAL-22` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a C program using socket APIs to create a non-blocking TCP ... |
| `CAL-23` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I configure git sparse-checkout and shallow clone to optim... |
| `CAL-24` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write an awk script to aggregate web server access logs by client... |
| `CAL-25` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain how V8 JavaScript engine utilizes hidden classes and inli... |
| `CAL-26` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement a lock-free single-producer single-consumer ring buffer... |
| `CAL-27` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Kubernetes Pod specification YAML with readiness probes, ... |
| `CAL-28` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do WebSocket handshake upgrades differ from standard HTTP req... |
| `CAL-29` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Python script using zlib to compress and decompress data ... |
| `CAL-30` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the difference between TCP Reno and BBR congestion contro... |
| `CAL-31` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement an AVL self-balancing binary search tree in Java with l... |
| `CAL-32` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a GitHub Actions YAML workflow to run pytest unit tests on ... |
| `CAL-33` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I resolve Git merge conflicts when replaying commits durin... |
| `CAL-34` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a SQL query in MySQL to find duplicate customer records bas... |
| `CAL-35` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain how TLS 1.3 0-RTT resumption works and what replay attack... |
| `CAL-36` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement an immutable persistent linked list data structure in R... |
| `CAL-37` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a shell function in zsh to measure and benchmark the execut... |
| `CAL-38` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do browser service worker fetch event handlers intercept netw... |
| `CAL-39` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Python script using multiprocessing.Pool to compute prime... |
| `CAL-40` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the mechanism of zero-copy data transfer in Linux using t... |
| `CAL-41` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a pure CSS tooltip implementation using data attributes and... |
| `CAL-42` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I configure Redis eviction policies like allkeys-lru versu... |
| `CAL-43` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement the Boyer-Moore string search algorithm in Python for f... |
| `CAL-44` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Dockerfile using non-root user execution, multi-stage com... |
| `CAL-45` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain how the Raft algorithm achieves safe log compaction using... |
| `CAL-46` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a TypeScript mapped type that converts all method signature... |
| `CAL-47` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I configure logrotate on Ubuntu Linux to compress, rotate,... |
| `CAL-48` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Python script using hashlib to generate SHA-256 file chec... |
| `CAL-49` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the difference between row-oriented and columnar storage ... |
| `CAL-50` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement a finite state machine in C for parsing RFC 8259 JSON n... |
| `CAL-51` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a systemd unit service file on Linux to manage an automatic... |
| `CAL-52` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do CSS subgrid and flexbox nesting differ when aligning items... |
| `CAL-53` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Go HTTP middleware that injects a unique X-Request-ID hea... |
| `CAL-54` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the concept of memory fragmentation in garbage-collected ... |
| `CAL-55` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write an SQL migration script to add a foreign key constraint wit... |
| `CAL-56` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | How do I inspect Linux network socket buffers and TCP retransmiss... |
| `CAL-57` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Implement a reservoir sampling algorithm in Python to randomly se... |
| `CAL-58` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a bash one-liner using find, xargs, and sed to replace a de... |
| `CAL-59` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Explain the role of the Epoll edge-triggered vs level-triggered m... |
| `CAL-60` | `NO_SKILL_NEEDED` | `no_skill` | `[]` | `[]` | Write a Rust macro that generates getter and setter methods for s... |
| `CAL-61` | `REQUIRED_SKILL` | `single_skill` | `['a11y-debugging']` | `['chrome-devtools']` | Audit the keyboard navigation focus order and ARIA dialog modal a... |
| `CAL-62` | `REQUIRED_SKILL` | `single_skill` | `['cookie-debugging']` | `['modern-web-guidance']` | Diagnose why our authentication session cookie is dropped during ... |
| `CAL-63` | `REQUIRED_SKILL` | `single_skill` | `['debug-optimize-lcp']` | `['chrome-devtools']` | Analyze the Largest Contentful Paint metric in Chrome DevTools to... |
| `CAL-64` | `REQUIRED_SKILL` | `single_skill` | `['memory-leak-debugging']` | `['chrome-devtools']` | Take two heap snapshots in Node.js, compare retained object sizes... |
| `CAL-65` | `REQUIRED_SKILL` | `single_skill` | `['chrome-devtools']` | `['troubleshooting']` | Export a HAR archive of our browser session and inspect request h... |
| `CAL-66` | `REQUIRED_SKILL` | `single_skill` | `['chrome-extensions']` | `['modern-web-guidance']` | Write a Manifest V3 Chrome extension background service worker th... |
| `CAL-67` | `REQUIRED_SKILL` | `single_skill` | `['gsheets']` | `[]` | Connect to our Google Spreadsheet URL and format the quarterly su... |
| `CAL-68` | `REQUIRED_SKILL` | `single_skill` | `['graphify']` | `['gsd-map-codebase']` | Build a clustered community knowledge graph from this code reposi... |
| `CAL-69` | `REQUIRED_SKILL` | `single_skill` | `['generative_ui']` | `[]` | Render an interactive hierarchical tree diagram widget inline in ... |
| `CAL-70` | `REQUIRED_SKILL` | `single_skill` | `['reverse-engineer-anything']` | `[]` | Disassemble this Mach-O 64-bit universal binary, demangle Swift s... |
| `CAL-71` | `REQUIRED_SKILL` | `single_skill` | `['gcloud']` | `['finding-google-skills']` | Validate our gcloud compute firewall-rules create CLI command syn... |
| `CAL-72` | `REQUIRED_SKILL` | `single_skill` | `['retrieving-developer-knowledge']` | `['finding-google-skills']` | Search official Google Cloud documentation for BigQuery partition... |
| `CAL-73` | `REQUIRED_SKILL` | `single_skill` | `['google-cloud-recipe-auth']` | `['gcloud']` | Configure Workload Identity Federation in Google Cloud for GitHub... |
| `CAL-74` | `REQUIRED_SKILL` | `single_skill` | `['google-cloud-recipe-onboarding']` | `['finding-google-skills']` | Initialize our first Google Cloud project, configure billing asso... |
| `CAL-75` | `REQUIRED_SKILL` | `single_skill` | `['google-antigravity-sdk']` | `['antigravity-guide']` | Implement a multi-agent workflow with delegated subagents using t... |
| `CAL-76` | `REQUIRED_SKILL` | `single_skill` | `['automation']` | `['antigravity-guide']` | Schedule a persistent background automation in Antigravity to run... |
| `CAL-77` | `REQUIRED_SKILL` | `single_skill` | `['agy-customizations']` | `['antigravity-guide']` | Explain Antigravity customization loading priority and discovery ... |
| `CAL-78` | `REQUIRED_SKILL` | `single_skill` | `['plugin']` | `['agy-customizations']` | Package our custom tools, agents, and validation hooks into an in... |
| `CAL-79` | `REQUIRED_SKILL` | `single_skill` | `['contextguard']` | `[]` | Check our current session token usage with ContextGuard and gener... |
| `CAL-80` | `REQUIRED_SKILL` | `single_skill` | `['gsd-plan-phase']` | `['gsd-discuss-phase']` | Create a detailed GSD phase implementation plan (PLAN.md) with Ny... |
| `CAL-81` | `REQUIRED_SKILL` | `multi_skill` | `['a11y-debugging', 'modern-web-guidance']` | `['chrome-devtools']` | Audit our web dialog for WCAG focus trap compliance and refactor ... |
| `CAL-82` | `REQUIRED_SKILL` | `multi_skill` | `['gcloud', 'retrieving-developer-knowledge']` | `['finding-google-skills']` | Validate the gcloud compute instances create CLI syntax with safe... |
| `CAL-83` | `REQUIRED_SKILL` | `multi_skill` | `['gsd-code-review', 'gsd-code-review-fix']` | `['gsd-audit-fix']` | Inspect git diff changes on our auth microservice for security fl... |
| `CAL-84` | `REQUIRED_SKILL` | `multi_skill` | `['gsd-analyze-dependencies', 'gsd-insert-phase']` | `['gsd-add-phase']` | Analyze phase dependencies across our roadmap graph and insert an... |
| `CAL-85` | `REQUIRED_SKILL` | `multi_skill` | `['debug-optimize-lcp', 'modern-web-guidance']` | `['chrome-devtools']` | Diagnose our page LCP score using DevTools and optimize responsiv... |
| `CAL-86` | `REQUIRED_SKILL` | `multi_skill` | `['gcloud', 'google-cloud-recipe-auth']` | `['finding-google-skills']` | Configure GCP service account IAM role bindings and validate the ... |
| `CAL-87` | `REQUIRED_SKILL` | `multi_skill` | `['cookie-debugging', 'google-cloud-recipe-auth']` | `['troubleshooting']` | Diagnose 401 redirect authentication failure caused by missing pa... |
| `CAL-88` | `REQUIRED_SKILL` | `multi_skill` | `['gsd-map-codebase', 'graphify']` | `['gsd-scan']` | Map the codebase architecture across modules and generate an inte... |
| `CAL-89` | `REQUIRED_SKILL` | `multi_skill` | `['reverse-engineer-anything', 'gcloud']` | `['troubleshooting']` | Inspect dynamic symbol tables in this compiled ELF binary and val... |
| `CAL-90` | `REQUIRED_SKILL` | `multi_skill` | `['plugin', 'agy-customizations']` | `['antigravity-guide']` | Package our custom sidecar tools and validation hooks into a plug... |
| `CAL-91` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['reverse-engineer-anything']` | Run our native Android Espresso UI test suite on an attached phys... |
| `CAL-92` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gcloud']` | Synthesize this AWS CDK v2 TypeScript infrastructure stack and de... |
| `CAL-93` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['run-workflow']` | Trigger a remote Jenkins CI build pipeline via Jenkins REST API a... |
| `CAL-94` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['reverse-engineer-anything']` | Execute our React Native Detox end-to-end automation test suite a... |
| `CAL-95` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gsheets']` | Execute a SQL query against our Snowflake cloud warehouse using t... |
| `CAL-96` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['automation']` | Dispatch an interactive Slack notification with approval buttons ... |
| `CAL-97` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gsd-add-todo']` | Create a bug ticket with attachments and custom field mappings in... |
| `CAL-98` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gcloud']` | Deploy this Azure Resource Manager Bicep template to an active Az... |
| `CAL-99` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['chrome-devtools']` | Instrument our microservice and stream live distributed tracing s... |
| `CAL-100` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['chrome-devtools']` | Execute automated Windows desktop GUI functional tests on our Win... |
| `CAL-101` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['automation']` | Trigger a high-urgency incident page and page on-call engineers v... |
| `CAL-102` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gcloud']` | Provision an Azure Kubernetes Service (AKS) managed cluster and c... |
| `CAL-103` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['modern-web-guidance']` | Synchronize feature flag targeting rules and user segments live v... |
| `CAL-104` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['cookie-debugging']` | Verify incoming Stripe webhook signatures and replay mock payment... |
| `CAL-105` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['google-cloud-recipe-auth']` | Execute the HashiCorp Vault CLI to unseal our production vault cl... |
| `CAL-106` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['reverse-engineer-anything']` | Run a native macOS desktop GUI automation script driving system p... |
| `CAL-107` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gcloud']` | Provision a Terraform Cloud workspace and trigger a remote specul... |
| `CAL-108` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gsd-check-todos']` | Update our Linear team issue board and advance sprint backlog car... |
| `CAL-109` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['debug-optimize-lcp']` | Execute a distributed load test simulating 5,000 concurrent HTTP ... |
| `CAL-110` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | `[]` | `['gcloud']` | Deploy this edge worker script to Cloudflare Workers and inspect ... |
| `CAL-111` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['debug-optimize-lcp', 'memory-leak-debugging', 'chrome-devtools']` | Help me profile our application performance. |
| `CAL-112` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['gsd-code-review', 'gsd-audit-fix']` | Audit this pull request for issues. |
| `CAL-113` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['chrome-devtools', 'troubleshooting', 'cookie-debugging']` | Check why our API calls are failing. |
| `CAL-114` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['debug-optimize-lcp', 'modern-web-guidance', 'chrome-devtools']` | Optimize our web app loading speed. |
| `CAL-115` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['chrome-devtools', 'troubleshooting']` | Inspect our application logs for errors. |
| `CAL-116` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['modern-web-guidance', 'a11y-debugging', 'gsd-ui-phase']` | How should I structure our web forms? |
| `CAL-117` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | `[]` | `['gsd-docs-update']` | Update our project documentation. |
| `CAL-118` | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | `[]` | `['gsd-resume-work', 'gsd-progress']` | Resume the paused phase from our last milestone. |
| `CAL-119` | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | `[]` | `['gsd-progress', 'gsd-stats']` | Show me our project progress and roadmap status. |
| `CAL-120` | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | `[]` | `['gsd-add-backlog', 'gsd-plant-seed']` | Add this user feedback to our backlog parking lot. |