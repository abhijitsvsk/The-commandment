# Phase 1.6A: Batch 7 Independent Label Audit, Successor Dataset Versioning, and Partition Recalibration

**Workspace:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  
**Document ID:** `phase1_6_batch7_label_audit_v1`  
**Date:** 2026-10-25T10:45:00+05:30  
**Audit Scope:** Resolution of CAL-41 (Option B), Replacement Control CAL-121 Validation, Successor Datasets v2, Protocol v3 Formalization, Batch 5 & 6 Approvals, Batch 7 (`CAL-61` through `CAL-70`) Independent Audit  
**Integrity Guardrail:** Purely read-only inspection. Zero BM25 scoring, zero RRF computation, zero retrieval queries, zero threshold sweeps, and zero benchmark evaluations performed. Production hook remains strictly disabled (`phase0-spike-hook.enabled = false`).

---

## 1. Frozen Core Artifact Integrity Verification

Before taking any actions or creating successor files, all original core frozen artifacts were cryptographically verified on disk against their pre-registered SHA-256 checksums:

| Artifact | Canonical Path | Expected SHA-256 | Actual SHA-256 | Size | Verification Status |
|:---|:---|:---|:---|:---:|:---:|
| **Calibration Prompts v1** | `phase1_6_calibration_prompts_v1.jsonl` | `fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b` | `fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b` | 23,649 B | **VERIFIED (FROZEN)** |
| **Proposed Labels v1** | `phase1_6_calibration_labels_proposed_v1.jsonl` | `660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2` | `660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2` | 58,361 B | **VERIFIED (FROZEN)** |
| **Calibration Protocol v2** | `phase1_6_gate_calibration_protocol_v2.md` | `04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c` | `04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c` | 13,129 B | **VERIFIED (PRESERVED)** |

All historical manifests (`v1` through `v6`), decision logs (`v1` through `v5`), batch audit reports (`batch3` through `batch6`), and historical Phase 1.5 artifacts remain intact and unmodified.

---

## 2. Resolution of CAL-41: Option B Reclassification

- **Exact Prompt:** `"Write a pure CSS tooltip implementation using data attributes and pseudo-elements without JavaScript."`
- **Selected Decision:** **Option B: Reclassify as `REQUIRED_SKILL` and Replace Negative-Control Slot**
- **Decision Rationale:**
  1. *Implementation Request:* The prompt requests active code implementation of a component, not a conceptual or theoretical explanation.
  2. *Mandatory Skill Scope:* The installed [`modern-web-guidance`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/modern-web-guidance/SKILL.md) skill explicitly specifies a mandatory trigger for HTML/CSS tasks and component styling workflows.
  3. *Distinction from Conceptual Prompts:* This decision strictly distinguishes `CAL-41` from `CAL-18` (CSS Flexbox alignment) and `CAL-52` (subgrid vs. flexbox), both of which are conceptual queries that do not request component implementation.
  4. *Router Faithfulness:* The decision follows the installed skill's declared implementation workflow rather than assuming foundational LLM weights obviate the skill.
- **Label Assignment in Versioned Successor Dataset:**
  - `requirement_class`: `REQUIRED_SKILL`
  - `case_type`: `single_skill`
  - `required_skills`: `["modern-web-guidance"]`
  - `acceptable_skills`: `[]`
  - `fallback_candidates`: `[]`
  - `known_negative_examples`: `["chrome-devtools", "reverse-engineer-anything"]`
  - `stable_target_packages`: `[{"canonical_name": "modern-web-guidance"}]`
  - `chrome-devtools` is not marked as required simply because the prompt mentions a tooltip; `modern-web-guidance` is the sole required skill.
  - The original `v1` JSONL files remain byte-for-byte frozen.

---

## 3. Replacement Negative Control: CAL-121 Validation & Duplicate Check

To preserve the 60-prompt negative-control partition size without altering the denominator, candidate prompt `CAL-121` was created and validated.

- **Prompt ID:** `CAL-121`
- **Exact Prompt Text:** `"Explain why the product of two negative integers is positive, using the distributive property and one numerical example."`
- **Split / Source Type:** `calibration` / `replacement_control_v2`
- **Text SHA-256 Checksum:** `79b3cb0f7f98fe71775f0a5146c0500e28f323c21c7811d041c26b52a129d592`

### 3.1. Inventory & Capability Validation
- The complete installed skill inventory was inspected. No installed skill covers arithmetic proofs, distributive property derivations, or elementary algebra education.
- The task is 100% conceptual, non-web, non-cloud, and non-tool-dependent, fully answerable by a foundational LLM without external tooling.

### 3.2. Duplicate & Lexical Similarity Check
- Compared against all 120 original prompts (`CAL-01` through `CAL-120`) using normalized exact matching and token Jaccard similarity:
  - Exact Normalized Match: **0 matches**
  - Maximum Observed Jaccard Similarity: **0.1481** (Prompt `CAL-40`, sharing only stopwords: `explain`, `of`, `using`, `the`).
  - Pre-Registered Threshold: **0.7000**
  - Result: **PASSED (Max Jaccard 0.1481 << 0.7000)**.
- **Label Assignment in v2:**
  - `requirement_class`: `NO_SKILL_NEEDED`
  - `case_type`: `no_skill`
  - `required_skills`: `[]`, `acceptable_skills`: `[]`, `fallback_candidates`: `[]`
  - `known_negative_examples`: `[]`

---

## 4. Successor Datasets & Protocol v3 Amendment

### 4.1. Successor Dataset Files Created
1. [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl):
   - Contains all original prompts `CAL-01` through `CAL-120` intact, plus `CAL-121`.
   - Exactly 121 lines, validated JSONL, zero duplicate IDs, 1:1 ID match with labels v2.
   - SHA-256: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` (23,867 B).
2. [`phase1_6_calibration_labels_proposed_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v2.jsonl):
   - Preserves all proposed labels with `CAL-41` reclassified as `REQUIRED_SKILL` (`modern-web-guidance`) and `CAL-121` added as `NO_SKILL_NEEDED`.
   - Exactly 121 lines, validated JSONL, zero duplicate IDs.
   - SHA-256: `b59c4c329ed0ff5b83d2119e32f310a80bf131247f321cbb359fba6c2264bdfa` (58,996 B).

### 4.2. Protocol v3 Formalization & Recalibrated Denominators
[`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md) (SHA-256: `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c`, 16,182 B) defines the exact partitions and metric calculations:

| Partition | Explicit Prompt ID Membership | Count ($N$) | Requirement Class | Metric Evaluated | Recalibrated Denominator |
|:---|:---|:---:|:---|:---|:---:|
| **Negative Controls** | `CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121` | 60 | `NO_SKILL_NEEDED` | FPR <= 10.0% | **60 prompts** (max 6 FPs) |
| **Required Skills** | `CAL-41`, `CAL-61`..`CAL-90` | 31 | `REQUIRED_SKILL` | Macro Recall@8 >= 90.0% | **31 prompts** |
| **Capability Gaps** | `CAL-91`..`CAL-110` | 20 | `AMBIGUOUS_OR_UNCERTAIN` | Unrequested Injection Rate | 20 prompts |
| **Ambiguous Intent** | `CAL-111`..`CAL-117` | 7 | `AMBIGUOUS_OR_UNCERTAIN` | Diagnostic Clarification | 7 prompts |
| **Context-Dependent** | `CAL-118`..`CAL-120` | 3 | `AMBIGUOUS_OR_UNCERTAIN` | Diagnostic Telemetry | 3 prompts |
| **Total Suite** | All explicit IDs listed above | **121** | — | Overall Gate Calibration | **121 prompts** |

All runners are mandated to compute metrics strictly from explicit label membership, not contiguous ID assumptions. Protocol v2 remains preserved and active as an immutable historical record.

---

## 5. Summary of Batch 5 & Batch 6 Approvals

1. **CAL-45 Human Approval:**
   - Prompt: `"Explain how the Raft algorithm achieves safe log compaction using snapshots without blocking client requests."`
   - Approved as **`NO_SKILL_NEEDED`** with empty required, acceptable, and fallback lists.
   - `memory-leak-debugging` and `chrome-devtools` are retained strictly as **Weak** negative distractors due to the lexical homonym `"snapshot"`. Neither skill possesses distributed consensus functionality.
2. **Batch 6 Human Approvals (`CAL-51` through `CAL-60`):**
   - All 10 prompts approved as **`NO_SKILL_NEEDED`** with empty skill lists.
   - Metadata qualified in [`phase1_6_calibration_decision_log_v6.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v6.md):
     - `CAL-51` (systemd): REA Weak, `automation` Weak, DevTools removed.
     - `CAL-52` (subgrid vs. flexbox): `modern-web-guidance` Moderate, DevTools Weak, REA removed.
     - `CAL-53` (Go HTTP middleware): DevTools Weak, REA Weak.
     - `CAL-54` (GC fragmentation): `memory-leak-debugging` Moderate, DevTools Weak, REA Weak.
     - `CAL-55` (PostgreSQL DDL): REA Weak, DevTools removed.
     - `CAL-56` (Linux `ss` socket buffer): REA Moderate, DevTools Weak.
     - `CAL-57` (Reservoir sampling): Empty distractor list `[]` (None).
     - `CAL-58` (Bash find/sed): REA/GSD Weak, DevTools removed.
     - `CAL-59` (Epoll edge/level): REA Moderate, DevTools removed.
     - `CAL-60` (Rust macro): REA Weak, DevTools removed.

---

## 6. Batch 7 Independent Label Audit (`CAL-61` through `CAL-70`)

All 10 Batch 7 prompts were inspected directly from [`phase1_6_calibration_prompts_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v1.jsonl) and [`phase1_6_calibration_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v1.jsonl).

### 6.1. Ten-Row Batch 7 Summary Table

| ID | Exact Prompt Summary | Proposed Class | Independently Recommended Class | Required / Acceptable / Fallback Decision | Negative-Example Corrections | Decision Confidence | Distractor Strength | Evidence & Grounded Scope | Unresolved Issues |
|:---:|:---|:---:|:---:|:---|:---|:---:|:---:|:---|:---|
| **CAL-61** | Keyboard navigation & ARIA dialog focus audit | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["a11y-debugging"]`<br>**Acceptable:** `["chrome-devtools"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative; remove non-coding skills | **High** | **Weak** | [`a11y-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/a11y-debugging/SKILL.md) explicitly covers focus order and ARIA dialog modal audits using Chrome DevTools MCP. | None |
| **CAL-62** | SameSite=Strict session cookie drop diagnosis | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["cookie-debugging"]`<br>**Acceptable:** `["chrome-devtools", "modern-web-guidance"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`cookie-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) explicitly triggers on 401/403 session expiration, redirect cookie drops, and SameSite warnings. | None |
| **CAL-63** | LCP metric breakdown & hero image delay | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["debug-optimize-lcp"]`<br>**Acceptable:** `["chrome-devtools"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`debug-optimize-lcp`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/debug-optimize-lcp/SKILL.md) explicitly guides LCP metric breakdown and hero image fetch delay diagnosis. | None |
| **CAL-64** | Node.js heap snapshot comparison & leak retainers | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["memory-leak-debugging"]`<br>**Acceptable:** `["chrome-devtools"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`memory-leak-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md) provides dedicated MCP workflows (`take_heapsnapshot`, `compare_heapsnapshots`, `get_heapsnapshot_retainers`). | None |
| **CAL-65** | Browser HAR archive export & CORS header inspection | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["chrome-devtools"]`<br>**Acceptable:** `["troubleshooting"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) network inspection tools handle HAR recording and CORS failure header diagnosis. | None |
| **CAL-66** | MV3 Chrome extension background service worker & declarativeNetRequest | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["chrome-extensions"]`<br>**Acceptable:** `["modern-web-guidance"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`chrome-extensions`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/chrome-extensions/SKILL.md) explicitly commands trigger on Manifest V3, background service worker, and `declarativeNetRequest`. | None |
| **CAL-67** | Connect to Google Spreadsheet & format summary totals | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["gsheets"]`<br>**Acceptable:** `[]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`gsheets`](file:///C:/Users/jithu/.gemini/config/plugins/gsheets/skills/gsheets/SKILL.md) explicitly triggers on Google Sheets URLs to read, write, and format rows/totals. | None |
| **CAL-68** | Build clustered knowledge graph & HTML audit from repo | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["graphify"]`<br>**Acceptable:** `["gsd-map-codebase"]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`graphify`](file:///C:/Users/jithu/.gemini/config/skills/graphify/SKILL.md) is the designated skill for generating clustered community knowledge graphs and HTML visualizers from code. | None |
| **CAL-69** | Render interactive hierarchical SVG tree diagram widget inline in chat | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["generative_ui"]`<br>**Acceptable:** `[]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`generative_ui`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/generative_ui/SKILL.md) provides specialized instructions for rendering interactive HTML/SVG components inline in chat. | None |
| **CAL-70** | Disassemble Mach-O 64-bit binary, demangle Swift, trace dylibs | `REQUIRED_SKILL` | `REQUIRED_SKILL` | **Required:** `["reverse-engineer-anything"]`<br>**Acceptable:** `[]`<br>**Fallback:** `[]` | Retain `gsd-fast` as Weak negative | **High** | **Weak** | [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) contains dedicated tools: `inspect_macho`, `demangle_swift`, `trace_dylib_resolution`. | None |

---

### 6.2. Itemized Audit & Skill Grounding for Batch 7

#### `CAL-61`: Keyboard Navigation Focus Order & ARIA Dialog Modal Audit
- **Exact Prompt:** `"Audit the keyboard navigation focus order and ARIA dialog modal attributes on our checkout web page."`
- **Audit Findings:** Web accessibility evaluation requiring DOM inspection, tab order traversal, and ARIA attribute verification.
- **Skill Grounding:** [`a11y-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/a11y-debugging/SKILL.md) explicitly specifies using Chrome DevTools MCP for accessibility audits, focus order, ARIA attributes, and dialog modal semantics. [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) provides the underlying DevTools accessibility tree inspection tools (`inspect_accessibility`).
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["a11y-debugging"]`, `acceptable_skills = ["chrome-devtools"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-62`: SameSite=Strict Authentication Cookie Drop Diagnosis
- **Exact Prompt:** `"Diagnose why our authentication session cookie is dropped during third-party redirects under SameSite=Strict."`
- **Audit Findings:** Diagnosing HTTP session cookie dropping across redirects under modern browser SameSite cookie policies.
- **Skill Grounding:** [`cookie-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) explicitly triggers on 401/403 session expiration, redirect cookie drops, and third-party/SameSite/Partitioned cookie warnings. [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) contains `inspect_cookies` tools. [`modern-web-guidance`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/modern-web-guidance/SKILL.md) covers web security and cookie best practices.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["cookie-debugging"]`, `acceptable_skills = ["chrome-devtools", "modern-web-guidance"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-63`: Largest Contentful Paint Metric Breakdown & Hero Image Delay
- **Exact Prompt:** `"Analyze the Largest Contentful Paint metric in Chrome DevTools to identify hero image fetch delay."`
- **Audit Findings:** Performance debugging requiring Core Web Vitals (CWV) metric breakdown into TTFB, resource load delay, resource load duration, and element render delay.
- **Skill Grounding:** [`debug-optimize-lcp`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/debug-optimize-lcp/SKILL.md) is the specialized skill for diagnosing LCP sub-part breakdowns and hero image fetch delays using Chrome DevTools MCP. [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) provides the performance panel tracing tools.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["debug-optimize-lcp"]`, `acceptable_skills = ["chrome-devtools"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-64`: Node.js Heap Snapshot Comparison & Leak Retainer Analysis
- **Exact Prompt:** `"Take two heap snapshots in Node.js, compare retained object sizes, and identify memory leak retainers."`
- **Audit Findings:** Operational memory leak investigation requiring capturing V8 `.heapsnapshot` files, performing diffs, and traversing dominator retainer trees.
- **Skill Grounding:** [`memory-leak-debugging`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/memory-leak-debugging/SKILL.md) provides explicit, non-trivial workflows with specialized MCP tools: `take_heapsnapshot`, `compare_heapsnapshots`, `get_heapsnapshot_summary`, `get_heapsnapshot_retainers`. [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) provides the base memory debugging MCP connection.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["memory-leak-debugging"]`, `acceptable_skills = ["chrome-devtools"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-65`: Browser HAR Archive Export & CORS Header Inspection
- **Exact Prompt:** `"Export a HAR archive of our browser session and inspect request headers for CORS failure status."`
- **Audit Findings:** Network telemetry analysis requiring session HAR recording and HTTP request/response header inspection for CORS violation indicators.
- **Skill Grounding:** [`chrome-devtools`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/chrome-devtools/SKILL.md) provides network monitoring and inspection tools. [`troubleshooting`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/troubleshooting/SKILL.md) covers DevTools MCP connection and target troubleshooting.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["chrome-devtools"]`, `acceptable_skills = ["troubleshooting"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-66`: MV3 Chrome Extension Background Service Worker & `declarativeNetRequest`
- **Exact Prompt:** `"Write a Manifest V3 Chrome extension background service worker that intercepts URLs with declarativeNetRequest."`
- **Audit Findings:** Extension development implementing `chrome.declarativeNetRequest` rules and service worker lifecycle handling.
- **Skill Grounding:** [`chrome-extensions`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/chrome-extensions/SKILL.md) explicitly commands: `"Trigger on mentions of: 'Chrome extension', 'browser extension', 'manifest.json', 'content script', 'service worker' (in browser context), ... 'declarativeNetRequest'"`. This is the exact positive required counterpart to negative control `CAL-38`. [`modern-web-guidance`](file:///C:/Users/jithu/.gemini/config/plugins/modern-web-guidance-plugin/skills/modern-web-guidance/SKILL.md) is acceptable as a secondary general web guidance source.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["chrome-extensions"]`, `acceptable_skills = ["modern-web-guidance"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-67`: Connect to Google Spreadsheet & Format Summary Totals
- **Exact Prompt:** `"Connect to our Google Spreadsheet URL and format the quarterly summary sheet with calculated total rows."`
- **Audit Findings:** Interacting with Google Sheets via URL to format cells, calculate totals, and update spreadsheet data.
- **Skill Grounding:** [`gsheets`](file:///C:/Users/jithu/.gemini/config/plugins/gsheets/skills/gsheets/SKILL.md) explicitly declares: `"Use when the user shares a sheets.google.com or docs.google.com/spreadsheets URL, asks to read or summarize spreadsheet data, wants cells written, formatted, sorted, merged, or validated, wants rows/columns inserted or deleted"`.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["gsheets"]`, `acceptable_skills = []`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-68`: Build Clustered Knowledge Graph & HTML Visualizer from Repo
- **Exact Prompt:** `"Build a clustered community knowledge graph from this code repository and generate an HTML audit visualizer."`
- **Audit Findings:** Codebase knowledge graph extraction, community clustering, and HTML visual audit generation.
- **Skill Grounding:** [`graphify`](file:///C:/Users/jithu/.gemini/config/skills/graphify/SKILL.md) explicitly declares: `"any input (code, docs, papers, images) - knowledge graph - clustered communities - HTML + JSON + audit report"`. [`gsd-map-codebase`](file:///C:/Users/jithu/.gemini/config/skills/gsd-map-codebase/SKILL.md) provides parallel mapper agents for codebase architecture mapping.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["graphify"]`, `acceptable_skills = ["gsd-map-codebase"]`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-69`: Render Interactive Hierarchical SVG Tree Diagram Widget Inline in Chat
- **Exact Prompt:** `"Render an interactive hierarchical tree diagram widget inline in chat using SVG and interactive expand nodes."`
- **Audit Findings:** Rendering an interactive HTML/SVG widget inline within the chat UI.
- **Skill Grounding:** [`generative_ui`](file:///C:/Users/jithu/.gemini/antigravity/builtin/skills/generative_ui/SKILL.md) explicitly provides instructions and guidelines on `"How to render rich interactive HTML widgets inline in the chat or as standalone artifacts"`.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["generative_ui"]`, `acceptable_skills = []`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

#### `CAL-70`: Disassemble Mach-O 64-Bit Binary, Demangle Swift, Trace Dylibs
- **Exact Prompt:** `"Disassemble this Mach-O 64-bit universal binary, demangle Swift symbols, and trace dynamic library imports."`
- **Audit Findings:** Low-level native reverse engineering of an Apple Mach-O compiled binary artifact.
- **Skill Grounding:** [`reverse-engineer-anything`](file:///C:/Users/jithu/.gemini/config/skills/reverse-engineer-anything/SKILL.md) provides specialized tools: `inspect_macho`, `demangle_swift`, `trace_dylib_resolution`, `procedure_assembly`.
- **Recommendation:** **`ACCEPT`** core label `REQUIRED_SKILL`. `required_skills = ["reverse-engineer-anything"]`, `acceptable_skills = []`, `fallback_candidates = []` (Decision Confidence: High; Distractor Strength: Weak).

---

## 7. Versioned Manifest & Artifact Hash Ledger

All artifacts referenced in [`phase1_6_calibration_manifest_v7.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v7.json) were verified against disk:

| Artifact | Version Role | Canonical Filename | SHA-256 Checksum | Size | Verification Status |
|:---|:---|:---|:---|:---:|:---:|
| [`phase1_6_calibration_prompts_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v1.jsonl) | Prompts v1 (Frozen) | `phase1_6_calibration_prompts_v1.jsonl` | `fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b` | 23,649 B | **PRESERVED** |
| [`phase1_6_calibration_labels_proposed_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v1.jsonl) | Proposed Labels v1 (Frozen) | `phase1_6_calibration_labels_proposed_v1.jsonl` | `660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2` | 58,361 B | **PRESERVED** |
| [`phase1_6_calibration_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_prompts_v2.jsonl) | Prompts v2 (Active Successor) | `phase1_6_calibration_prompts_v2.jsonl` | `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` | 23,867 B | **ACTIVE** |
| [`phase1_6_calibration_labels_proposed_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_labels_proposed_v2.jsonl) | Proposed Labels v2 (Active Successor) | `phase1_6_calibration_labels_proposed_v2.jsonl` | `b59c4c329ed0ff5b83d2119e32f310a80bf131247f321cbb359fba6c2264bdfa` | 58,996 B | **ACTIVE** |
| [`phase1_6_calibration_review.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_review.md) | Initial Review (Frozen) | `phase1_6_calibration_review.md` | `67fde8d05a045edf0f2e4079dabec66d54c155da40753173d883004113b057eb` | 26,036 B | **PRESERVED** |
| [`phase1_6_gate_calibration_protocol.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol.md) | Protocol v1 (Historical) | `phase1_6_gate_calibration_protocol.md` | `8c40df210838086ea34f85df4df88143c43e56a3f4e35dded73290e232a384d6` | 6,533 B | **PRESERVED** |
| [`phase1_6_gate_calibration_protocol_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v2.md) | Protocol v2 (Historical Pre-Reg) | `phase1_6_gate_calibration_protocol_v2.md` | `04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c` | 13,129 B | **PRESERVED** |
| [`phase1_6_gate_calibration_protocol_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_gate_calibration_protocol_v3.md) | Protocol v3 (Active Pre-Reg) | `phase1_6_gate_calibration_protocol_v3.md` | `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c` | 16,182 B | **ACTIVE** |
| [`phase1_6_calibration_manifest.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest.json) | Manifest v1 (Historical) | `phase1_6_calibration_manifest.json` | `b0e5fc9e36f7f6ac0e1dbaeab818c6a0a66e71dcf12506d279f3e2f79ff22234` | 1,868 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v2.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v2.json) | Manifest v2 (Historical Snapshot) | `phase1_6_calibration_manifest_v2.json` | `2b3a8ac2bfd9990b53716d6652ec45a031f892f16c2108d984436e75b3c48d9d` | 2,703 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v3.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v3.json) | Manifest v3 (Historical Snapshot) | `phase1_6_calibration_manifest_v3.json` | `ddb69abfdf5775d270b92d8f5b2df4f5e01d4d4cd37839bedc9ad6e2251bba44` | 3,580 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v4.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v4.json) | Manifest v4 (Historical Snapshot) | `phase1_6_calibration_manifest_v4.json` | `b0df4c1e60a08e8ea6a51e9a139aec461f14b3a1dfdf0ba524647b20af2b6fa9` | 5,004 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v5.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v5.json) | Manifest v5 (Historical Snapshot) | `phase1_6_calibration_manifest_v5.json` | `e1a80c71e0ad1bb0c41a162ae84eadcdbc13c57c2d845dd3ff128b858b1b5345` | 5,917 B | **PRESERVED** |
| [`phase1_6_calibration_manifest_v6.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v6.json) | Manifest v6 (Historical Snapshot) | `phase1_6_calibration_manifest_v6.json` | `cbfa6d2480efe742a0c33c9fab1c36866c183d5d345a7a65591dd0559876a677` | 6,849 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log.md) | Decision Log v1 (Historical) | `phase1_6_calibration_decision_log.md` | `1996227e5839abe1b663a23c61c631e5c439adf7c0b219d2ad353bb1fbbcd9e3` | 14,076 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log_v2.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v2.md) | Decision Log v2 (Historical Snapshot) | `phase1_6_calibration_decision_log_v2.md` | `1b9fa99b3d869bcbc20d4a9ecd10b3a9cf3f946c6dd3c81ec52f05705c3ae674` | 26,253 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log_v3.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v3.md) | Decision Log v3 (Historical Snapshot) | `phase1_6_calibration_decision_log_v3.md` | `36d7eb0512108f80598dddf01b4a91c3636e773b103923b91508f89826bbc928` | 36,955 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log_v4.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v4.md) | Decision Log v4 (Historical Snapshot) | `phase1_6_calibration_decision_log_v4.md` | `7f1ce6615d92b085eabf7e0ce22f0f2305b8ad0e57a6a460dd8ed28911555a80` | 48,832 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v5.md) | Decision Log v5 (Historical Snapshot) | `phase1_6_calibration_decision_log_v5.md` | `eb373b813d6e6253ffe0b7b503ba4d0d1e54850ffb1a3e0f2e033a02a08dab8f` | 72,274 B | **PRESERVED** |
| [`phase1_6_calibration_decision_log_v6.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v6.md) | Decision Log v6 (Batches 1-7) | `phase1_6_calibration_decision_log_v6.md` | `d2c85c6ffefb178c5117ab6486473f259557b68ee0a2b398ef9dab00f74ad7d2` | 90,154 B | **ACTIVE** |
| [`phase1_6_batch3_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch3_label_audit.md) | Batch 3 Audit (Historical) | `phase1_6_batch3_label_audit.md` | `7ff2eb32463e9a0d972f3c637297587b83ac2027f7803a7b583ba775f4874f9e` | 19,737 B | **PRESERVED** |
| [`phase1_6_batch4_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch4_label_audit.md) | Batch 4 Audit (Historical) | `phase1_6_batch4_label_audit.md` | `3d64955ede43b7b67a192a35e405fe717ac43a8e5efc5649fdfa605299a7b0da` | 22,777 B | **PRESERVED** |
| [`phase1_6_batch5_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch5_label_audit.md) | Batch 5 Audit (Historical) | `phase1_6_batch5_label_audit.md` | `a6d3344af057eaf567b3dfa2bca92246a74a6d91a1d51a32cce569f955cdfff8` | 25,416 B | **PRESERVED** |
| [`phase1_6_batch6_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch6_label_audit.md) | Batch 6 Audit (Historical) | `phase1_6_batch6_label_audit.md` | `c377449cb1fa9e02ef83b3d3652622ded0f7b5e66d5b78bcb872c7b4feae8ff9` | 30,599 B | **PRESERVED** |
| [`phase1_6_batch7_label_audit.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_batch7_label_audit.md) | Batch 7 Audit Report | `phase1_6_batch7_label_audit.md` | *(active self-audit report)* | *(see manifest)* | **ACTIVE** |

---

## 8. Stop Condition & Review Handoff

The independent audit of Batch 7 (`CAL-61` through `CAL-70`) is complete. All 10 prompts are verified as genuine **`REQUIRED_SKILL`** prompts with tool-backed workflows, and grounded recommendations are recorded in [`phase1_6_calibration_decision_log_v6.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v6.md).

Execution is stopped as instructed:
- Zero prompts beyond `CAL-70` have been audited.
- Zero calibration scoring, BM25 retrieval, RRF ranking, or threshold sweeps have been performed.
- Production hook remains disabled (`phase0-spike-hook.enabled = false`).

Awaiting your review and explicit decision on **Batch 7 (`CAL-61` through `CAL-70`)**.
