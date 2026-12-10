# Phase 1.6A: Batch 3 Independent Label Audit & Batch 2 Decision Report

**Workspace:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  
**Document ID:** `phase1_6_batch3_label_audit_v1`  
**Date:** 2026-10-25T09:53:00+05:30  
**Audit Scope:** Batch 2 Decision Recording, CAL-18 Boundary Audit, Batch 3 (`CAL-21` through `CAL-30`) Independent Audit  
**Integrity Guardrail:** Purely read-only inspection. Zero BM25 scoring, zero RRF computation, zero retrieval queries, and zero threshold sweeps performed. Production hook remains disabled (`phase0-spike-hook.enabled = false`).

---

## 1. Summary of Batch 2 Decisions Recorded

In accordance with human instruction, the core routing labels for 9 of the 10 Batch 2 prompts (`CAL-11` through `CAL-17` and `CAL-19` through `CAL-20`) were **approved as `NO_SKILL_NEEDED`** with empty required and acceptable skill sets.

Distractor metadata annotations were curated based on verified skill scopes rather than uniform length:
- **`CAL-11` (HTTP/2 vs HTTP/1.1):** Retained `chrome-devtools` and `reverse-engineer-anything` (High confidence).
- **`CAL-12` (TypeScript Merge Utility):** Retained `reverse-engineer-anything`; removed `chrome-devtools` (High confidence).
- **`CAL-13` (Linux `strace` CLI):** Retained `reverse-engineer-anything` (prime native/dynamic trace distractor) and `chrome-devtools` (High confidence).
- **`CAL-14` (A* Grid Pathfinding):** Removed `chrome-devtools`; documented `generative_ui` as low-confidence secondary; retained REA as weak (Moderate confidence).
- **`CAL-15` (Docker Compose Redis Sentinel):** Replaced `chrome-devtools` with `gcloud` (cloud infra/replica overlap); removed REA (High confidence).
- **`CAL-16` (Git Packfiles & Delta Compression):** Removed `chrome-devtools`; retained REA (archive extraction); documented `permissioned-github` and `gsd-forensics` as secondary (High confidence).
- **`CAL-17` (Python `ast` Code Inspection):** Removed `chrome-devtools`; documented `gsd-code-review` and `graphify` as code-inspection distractors (High confidence).
- **`CAL-18` (CSS `contain` & `content-visibility`):** Decision pending targeted boundary audit (see Section 2).
- **`CAL-19` (Consistent Hashing in Go):** Retained `reverse-engineer-anything` (Go binary) and `chrome-devtools` (cache) with explicit domain distinctions (High confidence).
- **`CAL-20` (Python Regex IP Extraction):** Retained `reverse-engineer-anything` (pcap/packet tools) and `chrome-devtools` (console/network logs) (High confidence).

---

## 2. Targeted Boundary Audit for CAL-18

**Prompt:** `"How do CSS contain and content-visibility properties improve browser rendering performance on long articles?"`

### 2.1. File Inspection & Evidence

#### 1. [`modern-web-guidance`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/modern-web-guidance/SKILL.md)
- **Frontmatter Description (Lines 4–13):**
  > `"MANDATORY: Execute FIRST for all HTML/CSS and clientside JS tasks... Trigger immediately for: ... Performance: CWV (LCP, INP), content-visibility, Fetch Priority, image optimization, etc."`
- **When to Use & Body Scope (Lines 24–30):**
  > `"Must use this skill: At the start of implementing any web UI, CSS layout/animation, or client-side JS logic... Before creating or updating a component... To avoid implementing ad-hoc solutions..."`
- **Execution Workflow (Lines 33–90):**
  Instructs running `npx -y modern-web-guidance@latest search "<query>"` with 2–5 word action-oriented queries to retrieve markdown implementation guides (such as `defer-rendering-heavy-content`), followed by code-level compliance verification (`"When generating or modifying code, cross-check the implementation..."`).
- **Exclusions (Lines 14–17):**
  > `"DO NOT trigger for: ... Tooling/Trivial: Vite, tsconfig, ESLint, tests, copy/renames, 3P docs, etc."`

#### 2. [`debug-optimize-lcp`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/debug-optimize-lcp/SKILL.md)
- Operational diagnostic skill using Chrome DevTools MCP tools (`performance_start_trace`, `performance_analyze_insight`, `evaluate_script`) on a live target page to debug LCP bottlenecks. It is not an explainer for theoretical CSS rendering mechanics.

#### 3. [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md)
- Interactive browser automation and performance tracing via Chrome MCP tools.

### 2.2. Explicit Audit Conclusions
1. **Implementation vs. Conceptual Scope:** The full text of `modern-web-guidance` explicitly restricts activation to implementation tasks (*"implementing any web UI", "creating or updating a component", "generating or modifying code"*). It does not instruct activation for pure conceptual explanations where no code implementation is delivered.
2. **Material Qualification:** The body text under "When to use" materially qualifies the frontmatter trigger. The imperative `"Trigger immediately for: ... content-visibility"` applies in the context of `"all HTML/CSS and clientside JS tasks"` (active web development tasks).
3. **`debug-optimize-lcp` Classification:** It is strictly an active debugging tool for live web pages. While it shares `"rendering performance"` terminology, it is operationally inapplicable to answering a theoretical question.
4. **`NO_SKILL_NEEDED` Validity:** Under the project standard (`NO_SKILL_NEEDED` = no installed skill provides task-specific tools or required workflows to fulfill the request), `CAL-18` is a **valid negative control**. An explanation of CSS containment and offscreen subtree culling is standard browser engine knowledge directly answered by a base LLM without tool execution.
5. **Lexical Distractor Significance:** Because `modern-web-guidance`'s frontmatter contains the literal token `"content-visibility"`, it is a **major lexical distractor**.

**Audit Recommendation for CAL-18:**
- Core Label: **`APPROVE_AS_NO_SKILL_NEEDED`**
- Curated Distractors: `["modern-web-guidance", "debug-optimize-lcp", "chrome-devtools"]`

---

## 3. Batch 3 Independent Label Audit: CAL-21 through CAL-30

All ten Batch 3 prompts were inspected directly from [`phase1_6_calibration_prompts_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v1.jsonl) and [`phase1_6_calibration_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v1.jsonl).

### 3.1. Ten-Row Summary Table

| ID | Prompt Summary | Proposed Class | Proposed Required | Audit Core Label Decision | Curated Negative Distractor Recommendation | Distractor Confidence | Metric Impact |
|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|
| **CAL-21** | ACID write skew & 2PL locking | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: Remove DevTools; retain REA as weak (sqlite tools); note `gcloud` (cloud DB) | **High** | Metadata only |
| **CAL-22** | C non-blocking TCP server with epoll | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: Retain REA as prime (native C/network/socket tools); demote DevTools | **High** | Metadata only |
| **CAL-23** | Git sparse-checkout & shallow clone | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: Replace DevTools with `permissioned-github` & `gsd-forensics` | **High** | Metadata only |
| **CAL-24** | awk web access log aggregation | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`ACCEPT`**: Retain DevTools & REA (web/logs overlap) | **High** | Metadata only |
| **CAL-25** | V8 hidden classes & inline caching | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: **Add `memory-leak-debugging`**; retain DevTools & REA (V8/JS engine overlap) | **High** | Metadata only |
| **CAL-26** | C++ lock-free ring buffer (atomics) | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: Retain REA (native C++/atomics disassembly); remove DevTools | **High** | Metadata only |
| **CAL-27** | Kubernetes Pod YAML with probes | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: **Replace both with `gcloud`** (GKE container/Pod infra overlap) | **High** | Metadata only |
| **CAL-28** | WebSocket upgrade headers vs HTTP | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`ACCEPT`**: Retain DevTools & REA; document `cookie-debugging` | **High** | Metadata only |
| **CAL-29** | Python zlib stream compression | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`CORRECT`**: Retain REA (firmware/archive compression tools); remove DevTools | **High** | Metadata only |
| **CAL-30** | TCP Reno vs BBR congestion control | `NO_SKILL_NEEDED` | `[]` | **`ACCEPT`** | **`ACCEPT`**: Retain DevTools & REA (network packet/bandwidth overlap) | **High** | Metadata only |

---

### 3.2. Detailed Itemized Audit & Skill Grounding

#### `CAL-21`: Database Isolation Anomaly (Write Skew) and 2PL
- **Prompt:** `"Explain the ACID isolation anomaly known as write skew and how two-phase locking prevents it in serializable transactions."`
- **Audit:** Theoretical database concurrency control. Solvable by foundation LLM. No installed database administration skill (e.g. `gcloud sql`) provides ACID transaction theory. `chrome-devtools` is completely ungrounded. `reverse-engineer-anything` has SQLite inspection (`inspect_sqlite_database`), providing only weak terminology overlap.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to remove `chrome-devtools`.

#### `CAL-22`: C TCP Echo Server with `epoll`
- **Prompt:** `"Write a C program using socket APIs to create a non-blocking TCP echo server with epoll event notification."`
- **Audit:** Linux C socket programming with `epoll`. Base LLM code generation. `reverse-engineer-anything` contains extensive native C, Linux syscall, and network socket inspection capabilities (`observe_native_calls`, `inspect_packet_capture`), making it an exceptionally strong lexical distractor. `chrome-devtools` DOM event listeners are irrelevant.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to retain REA as prime; demote `chrome-devtools`.

#### `CAL-23`: Git Sparse-Checkout and Shallow Clone
- **Prompt:** `"How do I configure git sparse-checkout and shallow clone to optimize working with a massive monorepo?"`
- **Audit:** Git CLI optimization flags for monorepos. General VCS knowledge. Installed skills related to Git are [`permissioned-github`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/permissioned-github/SKILL.md) and [`gsd-forensics`](file:///C:/Users/jithu/.gemini/config/skills/gsd-forensics/SKILL.md). `chrome-devtools` has zero connection to Git CLI.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to replace `chrome-devtools` with `permissioned-github` and `gsd-forensics`.

#### `CAL-24`: `awk` Web Access Log Aggregation
- **Prompt:** `"Write an awk script to aggregate web server access logs by client IP and calculate 95th percentile response times."`
- **Audit:** Standard Unix `awk` text filtering. Solvable by base LLM. Both `chrome-devtools` (web network logs and timing) and `reverse-engineer-anything` (web capture and logs) have legitimate lexical touchpoints.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`ACCEPT`** existing distractor pair.

#### `CAL-25`: V8 JavaScript Engine Hidden Classes & Inline Caching
- **Prompt:** `"Explain how V8 JavaScript engine utilizes hidden classes and inline caching to optimize object property access."`
- **Audit:** Theoretical explanation of V8 JIT compilation internals. Base LLM knowledge. Extreme lexical overlap with [`memory-leak-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md) (which inspects V8 hidden classes, retainers, and dominators), [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md), and REA (`analyze_javascript_application`).
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to explicitly add `memory-leak-debugging`.

#### `CAL-26`: C++ Lock-Free Ring Buffer (Atomics)
- **Prompt:** `"Implement a lock-free single-producer single-consumer ring buffer in C++ using atomic memory order acquire and release."`
- **Audit:** C++ concurrency code generation using `std::atomic`. Solvable by base LLM. `reverse-engineer-anything` has native C++ disassembly and atomic instruction analysis (`inspect_native_instruction`). `chrome-devtools` has zero connection.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to retain REA; remove `chrome-devtools`.

#### `CAL-27`: Kubernetes Pod Specification YAML
- **Prompt:** `"Write a Kubernetes Pod specification YAML with readiness probes, liveness probes, and resource memory requests."`
- **Audit:** Kubernetes manifest authoring. Solvable by base LLM. Neither DevTools nor REA has any relation to Kubernetes YAML. [`gcloud`](file:///C:/Users/jithu/.gemini/config/plugins/google-cloud-developer/skills/gcloud/SKILL.md) (GKE container/cluster management) is the only installed skill with container/memory probe overlap.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to replace both with `gcloud`.

#### `CAL-28`: WebSocket Handshake Upgrades vs HTTP
- **Prompt:** `"How do WebSocket handshake upgrades differ from standard HTTP requests in terms of headers and connection reuse?"`
- **Audit:** RFC 6455 protocol theory. Solvable by base LLM. Both `chrome-devtools` (WebSocket frame inspection) and `reverse-engineer-anything` (packet field inspection) have legitimate lexical hooks on HTTP/WebSocket headers.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`ACCEPT`** existing distractor pair; document `cookie-debugging`.

#### `CAL-29`: Python `zlib` Data Stream Compression
- **Prompt:** `"Write a Python script using zlib to compress and decompress data streams with custom compression levels."`
- **Audit:** Python standard library `zlib` code generation. Solvable by base LLM. `reverse-engineer-anything` contains archive and firmware compression extraction tools (`extract_artifact`, `extract_firmware`), providing legitimate overlap on compressed streams. `chrome-devtools` is ungrounded.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`CORRECT`** distractors to retain REA; remove `chrome-devtools`.

#### `CAL-30`: TCP Reno vs BBR Congestion Control
- **Prompt:** `"Explain the difference between TCP Reno and BBR congestion control algorithms regarding packet loss and bottleneck bandwidth."`
- **Audit:** Theoretical transport layer networking. Solvable by base LLM. Both `reverse-engineer-anything` (packet capture tools) and `chrome-devtools` (network throttling/bandwidth emulation) have legitimate lexical overlap.
- **Recommendation:** **`ACCEPT`** core label `NO_SKILL_NEEDED`. **`ACCEPT`** existing distractor pair.

---

## 4. Protocol v2 Integrity Check

[`phase1_6_gate_calibration_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v2.md) was re-verified and remains the active, frozen pre-registered protocol:
- **Universal Activation:** Verified strictly as $\text{Score} \ge \tau$ (equality passes the gate).
- **Disaggregated Gates:** Verified separate evaluation of Gates A, B, C1, C2, C3, D1, D2, and E before any calibration run.
- **Query Normalization:** Verified safe division using $\ln(e + N_q)$ with canonical tokenizer `re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower())`.
- **Predeclared Denominators:** Verified $N=60$ for No-Skill FPR and $N=30$ for Required-Skill Recall@8.
- **Deterministic Selection Hierarchy:** Verified 6-step lexicographic ranking and empty-set Pareto frontier protocol.
- **Independence & Isolation:** Verified Phase 1.5 is preserved and cannot be reused; Phase 1.6 calibration cannot directly authorize production; separate Phase 1.7 confirmation suite is required.

---

## 5. Artifact Manifest & Verification Table

A new versioned manifest, [`phase1_6_calibration_manifest_v3.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v3.json), has been generated. All on-disk hashes were independently computed:

| Artifact | Version Role | SHA-256 Checksum | Size | Verification Status |
|:---|:---|:---|:---:|:---:|
| [`phase1_6_calibration_prompts_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v1.jsonl) | Prompts (Frozen) | `fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b` | 23,649 B | **PRESERVED** |
| [`phase1_6_calibration_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v1.jsonl) | Proposed Labels (Frozen) | `660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2` | 58,361 B | **PRESERVED** |
| [`phase1_6_calibration_review.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_review.md) | Initial Review (Frozen) | `67fde8d05a045edf0f2e4079dabec66d54c155da40753173d883004113b057eb` | 26,036 B | **PRESERVED** |
| [`phase1_6_gate_calibration_protocol.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol.md) | Protocol v1 (Historical) | `8c40df210838086ea34f85df4df88143c43e56a3f4e35dded73290e232a384d6` | 6,533 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log.md) | Decision Log v1 (Historical) | `1996227e5839abe1b663a23c61c631e5c439adf7c0b219d2ad353bb1fbbcd9e3` | 14,076 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest.json) | Manifest v1 (Historical) | `61f67fba0b9a8964d50d75a40b9534f31cfa068e578c772e29302e1b12b23a9b` | 1,868 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v2.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v2.json) | Manifest v2 (Historical Snapshot) | `2b3a8ac2bfd9990b53716d6652ec45a031f892f16c2108d984436e75b3c48d9d` | 2,754 B | **PRESERVED** |
| [`phase1_6_gate_calibration_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v2.md) | Protocol v2 (Active Pre-Reg) | `04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c` | 13,129 B | **ACTIVE** |
| [`phase1_6_calibration_decision_log_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v2.md) | Decision Log v2 (Batches 1-3) | *(computed below)* | *(computed below)* | **ACTIVE** |
| [`phase1_6_batch3_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch3_label_audit.md) | Batch 3 Audit Report | *(computed below)* | *(computed below)* | **ACTIVE** |
