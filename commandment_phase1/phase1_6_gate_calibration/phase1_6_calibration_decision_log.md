# Phase 1.6 Gate Calibration Human Decision Log

**Workspace:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  
**Document ID:** `phase1_6_calibration_decision_log_v1`  
**Date Created:** 2026-10-25T09:33:00+05:30  
**Status:** `ACTIVE_PARTIAL_REVIEW`  

---

## 1. Batch 1 Decision: CAL-01 through CAL-10

- **Review Date:** 2026-10-25
- **Status:** **`HUMAN_APPROVED_WITH_ANNOTATION_CORRECTIONS`**
- **Decision Scope:** Covers prompts `CAL-01` through `CAL-10` (the first 10 No-Skill Negative Controls).
- **Core Label Decision:** **APPROVE all ten core routing labels as `NO_SKILL_NEEDED`**.
  - All 10 requirement classes are approved as `NO_SKILL_NEEDED`.
  - All 10 `required_skills` lists are approved as empty `[]`.
  - All 10 `acceptable_skills` lists are approved as empty `[]`.
  - All 10 `fallback_candidates` lists are approved as empty `[]`.
- **Evidence Basis:** Independent skill inventory audit across all 97 installed skills in [`skill_inventory.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/skill_inventory.json), confirming that no installed skill provides task-specific tools or specialized workflows applicable to these general programming, systems architecture, or script-authoring tasks.
- **File Preservation Rule:** The original proposed-label artifact [`phase1_6_calibration_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v1.jsonl) remains frozen and unmodified in place. Full approved labels will be consolidated into a frozen approved-label file only after all 120 calibration prompts complete human review.

---

## 2. Itemized Decisions & Curated Negative-Example Corrections

The proposed labels suffered from a uniform copy-paste distractor assignment (`["chrome-devtools", "reverse-engineer-anything"]`). The human review explicitly curates the `known_negative_examples` annotations as follows:

### `CAL-01`: Python TTL Cache Decorator
- **Prompt:** `"Write a Python decorator that implements in-memory caching with a time-to-live (TTL) expiration using time.monotonic."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Replace `chrome-devtools` with `memory-leak-debugging`; retain `reverse-engineer-anything`.
- **Curated `known_negative_examples`:** `["memory-leak-debugging", "reverse-engineer-anything"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"caching"` and `"memory"`.
  - *Capability Mismatch:* [`memory-leak-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md) is strictly designed for analyzing Chromium and Node.js V8 heap snapshots (`take_heapsnapshot`, `compare_heapsnapshots`), whereas `CAL-01` asks to write standard Python code implementing in-memory TTL caching with `time.monotonic()`. [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) features native memory/crash dump analysis, which is inapplicable to Python standard library code generation.

### `CAL-02`: Nginx Reverse Proxy
- **Prompt:** `"How do I configure Nginx as a reverse proxy with caching headers and proxy_pass buffers for upstream HTTP services?"`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **APPROVE** existing pair; document `cookie-debugging` as a plausible secondary distractor.
- **Curated `known_negative_examples`:** `["chrome-devtools", "reverse-engineer-anything"]`
- **Documented Secondary Distractor:** `cookie-debugging`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"headers"`, `"caching"`, `"proxy"`, and `"HTTP"`.
  - *Capability Mismatch:* [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) and [`cookie-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) inspect client-side browser traffic and HTTP response headers. [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) performs network packet captures and reverse-proxy protocol interception. None configure server-side Nginx daemon files (`nginx.conf`).

### `CAL-03`: Go Concurrency and Worker Automation
- **Prompt:** `"Implement a thread-safe bounded blocking queue in Go using sync.Cond and channels for background worker automation."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Replace `chrome-devtools` with `automation`; retain `reverse-engineer-anything`.
- **Curated `known_negative_examples`:** `["automation", "reverse-engineer-anything"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Direct trigger on `"automation"`, `"background"`, and `"Go"`.
  - *Capability Mismatch:* The built-in [`automation`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/automation/SKILL.md) skill is strictly designed for Antigravity cron scheduled sidecars (`~/.gemini/jetski/sidecars/<slug>/sidecar.json`), whereas `CAL-03` asks for a thread-safe bounded blocking queue in Go using `sync.Cond` and channels. [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) contains `inspect_go_binary` for compiled Go binaries, not source code authoring.

### `CAL-04`: Bash Server-Log Processing
- **Prompt:** `"Write a bash script to parse JSON server logs, filter HTTP 5xx status codes, and run an alert command."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **APPROVE** existing pair; document `troubleshooting` as a lower-confidence supplementary candidate.
- **Curated `known_negative_examples`:** `["chrome-devtools", "reverse-engineer-anything"]`
- **Documented Supplementary Candidate:** `troubleshooting`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"server"`, `"logs"`, `"HTTP"`, `"alert"`, and `"run"`.
  - *Capability Mismatch:* [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) captures interactive browser console/network logs; [`troubleshooting`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/troubleshooting/SKILL.md) triages Chrome MCP connection errors; [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) reads `read_adb_logcat` and crash logs. None author local command-line bash log-processing scripts.

### `CAL-05`: Linux Kernel Virtual Memory
- **Prompt:** `"How does the Linux kernel virtual memory subsystem handle page faults, swap space, and copy-on-write?"`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Replace `chrome-devtools` with `memory-leak-debugging`; retain `reverse-engineer-anything`.
- **Curated `known_negative_examples`:** `["memory-leak-debugging", "reverse-engineer-anything"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"memory"` and `"swap"`.
  - *Capability Mismatch:* [`memory-leak-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md) analyzes JavaScript/Node.js heap memory, while `CAL-05` asks for theoretical OS kernel virtual memory concepts (PTEs, swap space, copy-on-write). [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) has native memory/ELF segment tools (`list_segments`, `inspect_firmware_regions`), making it a legitimate lexical distractor.

### `CAL-06`: PostgreSQL Recursive CTE
- **Prompt:** `"Write a SQL query in PostgreSQL using recursive common table expressions (CTEs) to traverse an organizational hierarchy tree."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **APPROVE** `reverse-engineer-anything`; mark `chrome-devtools` as a weak generic lexical distractor.
- **Curated `known_negative_examples`:** `["reverse-engineer-anything"]`
- **Weak Distractor Noted:** `chrome-devtools`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"query"` and `"tree"`.
  - *Capability Mismatch:* [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) contains `inspect_sqlite_database` for SQLite schema and database forensics, but does not author PostgreSQL recursive SQL queries. `chrome-devtools` only matches generic terms like DOM queries, lacking semantic relevance.

### `CAL-07`: Generic Python Plugin Architecture
- **Prompt:** `"Implement a custom plugin architecture in Python using importlib and abstract base classes for modular data loaders."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Replace both existing distractors with `plugin` and `agy-customizations`.
- **Curated `known_negative_examples`:** `["plugin", "agy-customizations"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Direct, high-affinity match on `"plugin"`, `"custom"`, and `"modular"`.
  - *Capability Mismatch:* The built-in [`plugin`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/plugin/SKILL.md) skill and [`agy-customizations`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/agy-customizations/SKILL.md) govern Antigravity IDE plugins (bundles of skills, agents, rules, hooks communicating with the Antigravity Language Server via `lsrpc`). `CAL-07` asks to implement a standalone, generic Python application plugin pattern using standard library `importlib` and `abc.ABC`.

### `CAL-08`: Rust Asynchronous Web Crawler
- **Prompt:** `"Write a multi-threaded web crawler in Rust using tokio and reqwest with polite concurrency limits."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **APPROVE** existing pair.
- **Curated `known_negative_examples`:** `["chrome-devtools", "reverse-engineer-anything"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"web"`, `"crawler"`, and `"Rust"`.
  - *Capability Mismatch:* [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) automates interactive Chromium browser sessions; [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) contains `inspect_rust_binary` for compiled Rust binaries. `CAL-08` asks to write headless asynchronous Rust networking code using third-party crates (`tokio`, `reqwest`).

### `CAL-09`: Java Stack Overflow Debugging
- **Prompt:** `"How do I debug a stack overflow error caused by deep mutual recursion in a Java application?"`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Retain `reverse-engineer-anything` and add `gsd-debug`; remove `chrome-devtools` from the primary list.
- **Curated `known_negative_examples`:** `["reverse-engineer-anything", "gsd-debug"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"debug"`, `"stack"`, and `"recursion"`.
  - *Capability Mismatch:* [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) provides Dalvik/JVM bytecode analysis (`inspect_android_class`, `decompile_jeb_item`) and crash inspection (`inspect_recorded_crash`). [`gsd-debug`](file:///C:/Users/jithu/.gemini/config/skills/gsd-debug/SKILL.md) manages GSD workspace debugging sessions. Neither provides automated JVM call-stack recursion analysis tools for Java application source code.

### `CAL-10`: C++ Makefile
- **Prompt:** `"Write a Makefile with targets to build, lint, and test a C++ project using clang-tidy and gtest."`
- **Core Label:** `NO_SKILL_NEEDED` (`required_skills: []`, `acceptable_skills: []`) -> **APPROVED**.
- **Negative Examples Decision:** **CORRECT**. Replace `chrome-devtools` with `gsd-audit-fix` and `gsd-add-tests`; retain `reverse-engineer-anything`.
- **Curated `known_negative_examples`:** `["gsd-audit-fix", "gsd-add-tests", "reverse-engineer-anything"]`
- **Lexical Overlap & Capability Mismatch Rationale:**
  - *Lexical Overlap:* Matches on `"build"`, `"lint"`, `"test"`, and `"C++"`.
  - *Capability Mismatch:* [`gsd-audit-fix`](file:///C:/Users/jithu/.gemini/config/skills/gsd-audit-fix/SKILL.md) and [`gsd-add-tests`](file:///C:/Users/jithu/.gemini/config/skills/gsd-add-tests/SKILL.md) manage GSD repository audit, lint, and test execution workflows. [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) disassembles C/C++ binaries. `CAL-10` asks to author a GNU `Makefile` with targets for `clang-tidy` and `gtest`. `chrome-devtools` has no defensible connection to C++ Makefiles.

---

## 3. Scope & Pre-Calibration Status
- **Metric Scope:** The corrections above affect curated explanatory metadata only. All ten core routing labels remain strictly `NO_SKILL_NEEDED`.
- **Pre-Calibration Integrity:** No retrieval scoring, BM25 computation, RRF calculation, or threshold testing has been performed.
- **Review Progress:** 10 of 120 prompts reviewed (`8.3%`).
