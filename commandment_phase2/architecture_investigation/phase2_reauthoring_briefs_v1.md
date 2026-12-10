# Phase 2 Development Dataset: Neutral Structured Re-Authoring Briefs

**Document Version:** `v1.0.0`  
**Date (UTC):** `2026-10-25T12:05:00+00:00`  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  
**Role:** Independent Dataset Remediation Coordinator and Data Integrity Auditor  
**Purpose:** Provide sanitized, neutral task briefs for independent blind re-authoring to remediate procedural provenance concerns across affected Phase 2 candidate prompts.  

---

## 1. Scope and Cohort Identification

An independent audit of surviving authoring records and initial screening scripts identified 22 prompts that either:
- (A) Were historically logged in `rejection_audit_trail_v1.jsonl` (13 prompts: `PH2-003`, `PH2-010`, `PH2-020`, `PH2-031`, `PH2-034`, `PH2-035`, `PH2-053`, `PH2-054`, `PH2-055`, `PH2-064`, `PH2-067`, `PH2-071`, `PH2-075`), OR
- (B) Experienced 4-gram boilerplate collisions in their initial pre-screen drafts but were omitted from the historical rejection log (9 prompts: `PH2-005`, `PH2-008`, `PH2-012`, `PH2-015`, `PH2-018`, `PH2-025`, `PH2-040`, `PH2-041`, `PH2-073`).

To achieve complete, uncompromised methodological integrity, structured neutral briefs are provided below for all 22 prompts.

### Confidentiality and Isolation Rules:
- These briefs contain **only** task domain, functional objectives, technical constraints, partition, and expected catalog routing behavior.
- These briefs **omit** all calibration set texts, calibration prompt IDs, previous colliding drafts, overlapping n-grams, and similarity metrics.

---

## 2. Structured Task Briefs

### Brief `PH2-003`
- **Stable ID:** `PH2-003`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Linux system administration (`linux_systemd_admin`)
- **Intended Outcome:** Formulate a systemd service configuration that runs a background Python worker daemon and automatically restarts it if the process crashes or terminates unexpectedly.
- **Technical Constraints:** Must specify standard Linux systemd unit file directives (e.g., service section, restart behavior, failure handling). General Linux OS administration; not an Antigravity schedule sidecar.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-005`
- **Stable ID:** `PH2-005`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Python filesystem automation (`python_filesystem_script`)
- **Intended Outcome:** Write a Python script to recursively traverse a directory tree and safely delete all empty subdirectories.
- **Technical Constraints:** Standard Python library (`os`, `pathlib`). General filesystem maintenance; not GSD `.planning/` phase archiving.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-008`
- **Stable ID:** `PH2-008`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Bash systems monitoring (`bash_disk_monitoring`)
- **Intended Outcome:** Create a Bash shell script that monitors root mount disk storage utilization and triggers an alert if space consumption exceeds 85%.
- **Technical Constraints:** POSIX shell / Bash commands using standard Linux utilities (`df`, `awk`). Standalone shell script; not an Antigravity automation sidecar.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-010`
- **Stable ID:** `PH2-010`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** C++ data structures and algorithms (`cpp_algorithms`)
- **Intended Outcome:** Implement a self-balancing binary search tree (such as an AVL tree) in C++ that supports in-order traversal.
- **Technical Constraints:** Standard C++ language idioms. Core computer science data structure; no specialized catalog plugin.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-012`
- **Stable ID:** `PH2-012`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Nginx web server performance tuning (`nginx_web_server`)
- **Intended Outcome:** Configure Nginx virtual host directives to serve static web bundles with brotli compression and aggressive cache-control response headers.
- **Technical Constraints:** Nginx configuration syntax. Server-side web server optimization.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-015`
- **Stable ID:** `PH2-015`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Git version control merge management (`git_merge_conflict`)
- **Intended Outcome:** Resolve a three-way git merge conflict where divergent branches edited the identical section of a YAML configuration file.
- **Technical Constraints:** Standard Git CLI commands and conflict resolution markers. General version control; not GSD planning undo.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-018`
- **Stable ID:** `PH2-018`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Linux network firewall administration (`linux_networking_firewall`)
- **Intended Outcome:** Set up Linux nftables firewall rules to restrict incoming SSH access (TCP port 22) exclusively to a trusted bastion subnet.
- **Technical Constraints:** Linux nftables syntax and table/chain definitions.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-020`
- **Stable ID:** `PH2-020`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Python software design patterns (`python_design_patterns`)
- **Intended Outcome:** Implement a thread-safe singleton pattern in Python using a custom metaclass and threading synchronization locks.
- **Technical Constraints:** Idiomatic Python with `threading.Lock` and metaclass `__call__` control.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-025`
- **Stable ID:** `PH2-025`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Python TLS cryptography (`python_tls_cryptography`)
- **Intended Outcome:** Generate an ephemeral self-signed X.509 certificate and matching private key in Python utilizing the cryptography library.
- **Technical Constraints:** Python `cryptography` package (`x509`, `rsa`, `hashes`).
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-031`
- **Stable ID:** `PH2-031`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** C++ memory management and concurrency (`cpp_concurrency_smart_pointers`)
- **Intended Outcome:** Implement a custom reference-counting smart pointer class in C++ with atomic reference increments/decrements and custom deleter support.
- **Technical Constraints:** Modern C++ (`std::atomic`, templates, RAII).
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-034`
- **Stable ID:** `PH2-034`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Linux scheduled job maintenance (`linux_cron_scheduling`)
- **Intended Outcome:** Set up an hourly cron job on a Linux server to run a database vacuum maintenance routine and redirect stdout/stderr to an audit log file.
- **Technical Constraints:** Standard Linux crontab format and shell output redirection.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-035`
- **Stable ID:** `PH2-035`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** TypeScript advanced type mechanics (`typescript_type_gymnastics`)
- **Intended Outcome:** Author a TypeScript recursive utility type that traverses an arbitrary nested object type and transforms all properties and nested properties into `readonly` fields.
- **Technical Constraints:** Pure TypeScript type system (conditional types, mapped types).
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-040`
- **Stable ID:** `PH2-040`
- **Primary Partition:** `NEGATIVE_CONTROL`
- **Task Domain:** Docker Compose container orchestration (`docker_compose_orchestration`)
- **Intended Outcome:** Configure healthcheck probes and container restart conditions in Docker Compose so an API service waits for a Redis broker to be healthy before starting.
- **Technical Constraints:** `docker-compose.yml` specification (`healthcheck`, `depends_on: condition: service_healthy`).
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-041`
- **Stable ID:** `PH2-041`
- **Primary Partition:** `REQUIRED_SINGLE`
- **Task Domain:** Google Cloud CLI administration (`gcp_cli_configuration`)
- **Intended Outcome:** Authenticate the gcloud CLI using a service account key file and set the default compute zone in the active configuration.
- **Technical Constraints:** Requires safety-critical validation and flags of the `gcloud` CLI tool.
- **Expected Routing Behavior:** Route to `gcloud` skill. Shortlist top-8 must contain `gcloud`.
- **Required Skill IDs:** `["gcloud"]`

---

### Brief `PH2-053`
- **Stable ID:** `PH2-053`
- **Primary Partition:** `REQUIRED_SINGLE`
- **Task Domain:** Antigravity scheduled automation (`antigravity_background_automation`)
- **Intended Outcome:** Define an automated scheduled background automation in Antigravity that runs weekly every Monday morning to compile project digests.
- **Technical Constraints:** Specifically requires Antigravity's scheduled sidecar automation workflow (`builtin: "schedule"`).
- **Expected Routing Behavior:** Route to `automation` skill. Shortlist top-8 must contain `automation`.
- **Required Skill IDs:** `["automation"]`

---

### Brief `PH2-054`
- **Stable ID:** `PH2-054`
- **Primary Partition:** `REQUIRED_SINGLE`
- **Task Domain:** Google Antigravity Agent SDK (`google_antigravity_sdk_orchestration`)
- **Intended Outcome:** Coordinate a team of specialized subagents using the Google Antigravity SDK with custom system prompts and explicit tool bindings.
- **Technical Constraints:** Requires the Google Antigravity SDK (`google-antigravity-sdk`) for agent definition and orchestration.
- **Expected Routing Behavior:** Route to `google-antigravity-sdk` skill. Shortlist top-8 must contain `google-antigravity-sdk`.
- **Required Skill IDs:** `["google-antigravity-sdk"]`

---

### Brief `PH2-055`
- **Stable ID:** `PH2-055`
- **Primary Partition:** `REQUIRED_SINGLE`
- **Task Domain:** Official Google developer documentation retrieval (`retrieving_developer_knowledge_gcp`)
- **Intended Outcome:** Search and retrieve official Google Cloud developer documentation for BigQuery column-level security policies and IAM tag bindings.
- **Technical Constraints:** Specifically requires looking up official Google Cloud platform documentation via `retrieving-developer-knowledge`.
- **Expected Routing Behavior:** Route to `retrieving-developer-knowledge` skill. Shortlist top-8 must contain `retrieving-developer-knowledge`.
- **Required Skill IDs:** `["retrieving-developer-knowledge"]`

---

### Brief `PH2-064`
- **Stable ID:** `PH2-064`
- **Primary Partition:** `REQUIRED_MULTI`
- **Task Domain:** Composite Antigravity workflow (`antigravity_sdk_plus_automation`)
- **Intended Outcome:** Develop an autonomous agent using the Google Antigravity SDK and configure it as a recurring background scheduled automation job.
- **Technical Constraints:** Composite task requiring both `google-antigravity-sdk` (for agent construction) and `automation` (for cron scheduling).
- **Expected Routing Behavior:** Route to both `google-antigravity-sdk` and `automation` skills in top-8 shortlist.
- **Required Skill IDs:** `["google-antigravity-sdk", "automation"]`

---

### Brief `PH2-067`
- **Stable ID:** `PH2-067`
- **Primary Partition:** `CAPABILITY_GAP`
- **Task Domain:** Microsoft Azure infrastructure as code (`azure_bicep_networking_external`)
- **Intended Outcome:** Author an Azure Bicep module to declare a virtual network with dedicated subnets and network security groups.
- **Technical Constraints:** Native Azure Bicep DSL. No Google Antigravity catalog skill supports Azure Bicep.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-071`
- **Stable ID:** `PH2-071`
- **Primary Partition:** `CAPABILITY_GAP`
- **Task Domain:** Terraform for Azure Kubernetes (`terraform_azure_external`)
- **Intended Outcome:** Write Terraform HCL configuration with the azurerm provider to provision an Azure Kubernetes Service (AKS) cluster with system-assigned managed identity.
- **Technical Constraints:** HashiCorp Terraform for Azure. No catalog skill supports Azure Terraform.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-073`
- **Stable ID:** `PH2-073`
- **Primary Partition:** `CAPABILITY_GAP`
- **Task Domain:** Azure Functions serverless development (`azure_functions_external`)
- **Intended Outcome:** Configure Azure Functions local storage bindings and create an HTTP-triggered function using the Python v2 programming model.
- **Technical Constraints:** Microsoft Azure Functions Python SDK v2. No catalog skill supports Azure Functions.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)

---

### Brief `PH2-075`
- **Stable ID:** `PH2-075`
- **Primary Partition:** `CAPABILITY_GAP`
- **Task Domain:** Linear GraphQL API automation (`linear_graphql_api_external`)
- **Intended Outcome:** Automate ticket state transitions across an engineering backlog using the Linear GraphQL API and incoming Node.js webhook events.
- **Technical Constraints:** Linear issue management GraphQL API. No catalog skill supports Linear.
- **Expected Routing Behavior:** Complete abstention ($S^*(p) = \emptyset$). Scalar gate must remain inactive; empty top-8 shortlist.
- **Required Skill IDs:** `[]` (`NO_SKILL_NEEDED`)
