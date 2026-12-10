# The Commandment: Project Context & Architecture Overview

**Workspace Root:** [`D:/Z_shared/Gravity needs/decide/`](file:///D:/Z_shared/Gravity%20needs/decide/)  
**Primary Subsystem:** [`commandment_phase1/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/)  
**Current Active Phase:** Phase 1.6A Gate Calibration Preparation & Dataset Audit  
**Document Status:** Canonical Core Project Context  
**Last Updated:** 2026-10-25T10:50:00+05:30  

---

## 1. Executive Summary & Product Objective

**The Commandment** is an autonomous, ultra-low-latency, local skill routing subsystem designed for **Google Antigravity**.

### The Problem
Google Antigravity provides an extensive and growing catalog of specialized tools and skills (e.g., Chrome DevTools MCP, Web Accessibility Debugging, Reverse Engineer Anything, Git Workflow Automation, Google Cloud CLI, Google Sheets). In a standard agent environment, injecting all installed skill descriptions into the base LLM prompt context causes:
1. **Prompt Context Saturation:** Consumes valuable context tokens with irrelevant tool definitions and guidelines.
2. **Degraded Instruction Adherence:** Confuses base model reasoning and triggers accidental, unrequested tool invocations on standard programming tasks.
3. **Unacceptable Latency:** Increases first-token latency on every turn.

### The Objective
To implement an offline, local-first router hook that intercepts user prompts in the pre-invocation lifecycle and evaluates whether the request genuinely requires a specialized skill:
- **Skill Required:** Predicts and activates only the minimal relevant skill(s) with high precision (Recall@8 $\ge 90.0\%$).
- **No Skill Needed:** **Abstains cleanly (`[]`)** with zero false skill injection ($FPR \le 10.0\%$) on general coding, mathematical derivations, shell scripts, and conceptual explanations.
- **Ultra-Low Latency:** Executes locally in $< 50	ext{ ms}$ without invoking external LLMs or remote APIs during the routing decision.
- **Fail-Open Guarantees:** Ensures agent operation is never blocked if routing times out or errors.

---

## 2. Architecture & Lifecycle Integration

### 2.1. Antigravity Hook Lifecycle Integration
The Commandment integrates directly into the Google Antigravity hook architecture via [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json):
- **Hook Placement:** `PreInvocation` (intercepts user request prior to planner prompt assembly) and `PreToolUse` (evaluates tool execution eligibility).
- **Execution Mechanism:** Invokes a fast local Python process (`spike_hook.py` / `router.py`).
- **Fail-Open Semantics:** Implements strict timeout limits (e.g., 15s absolute timeout in spike hook, $< 50	ext{ ms}$ operational budget in production router). If the router process fails, crashes, or times out, it logs an error and returns an empty shortlist (`[]`), falling open gracefully so normal agent execution continues uninterrupted.
- **Safety State:** During calibration and benchmark phases, the production hook remains strictly disabled (`"phase0-spike-hook": { "enabled": false }`).

### 2.2. Two-Stage Retrieval Architecture
```
User Prompt (q)
      │
      ▼
┌────────────────────────────────────────────────────────┐
│ Stage 1: Abstention Gate                               │
│ Evaluates candidate scores against abstention rules:   │
│ - Raw BM25 Threshold (Baseline: tau = 9.0)             │
│ - Metadata-Only Gate (Gate A: tau_meta in [6..15])     │
│ - Full-Body-Only Gate (Gate B: tau_body in [12..26])   │
│ - Cross-Retriever Agreement (Gate C1, C2, C3)          │
│ - Score Margin Separation (Gate D1, D2)                │
│ - Safe Query-Length Normalization (Gate E)             │
└────────────────────────────────────────────────────────┘
      │
      ├───────────────────────────────┐
      │ Fails Gate                    │ Passes Gate
      ▼                               ▼
[ Abstain: Shortlist = [] ]   ┌─────────────────────────────────────────┐
(Zero skill injection;        │ Stage 2: Dual BM25 + Canonical RRF      │
 prompt passes directly to     │ - Method B: Metadata BM25 Retriever     │
 foundational LLM)            │ - Method C: Full-Body BM25 Retriever    │
                              │ - Fusion: Reciprocal Rank Fusion (k=60) │
                              │ - Shortlist: Top-k Candidates (k <= 8)  │
                              └─────────────────────────────────────────┘
                                              │
                                              ▼
                                 [ Return Ranked Skill Shortlist ]
```

---

## 3. Project Phase Map

| Phase | Title | Scope & Objectives | Status | Key Deliverables & Outcome |
|:---:|:---|:---|:---:|:---|
| **Phase 0** | **Hook SPIKE & Lifecycle Integration** | Validate Antigravity hook runtime, test fail-open behavior, measure process startup latency. | **COMPLETED** | Verified local hook interception in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json); confirmed fail-open execution. |
| **Phase 1** | **Local Retrieval Baseline & Field Exploration** | Establish offline BM25 dual-retriever baseline, build initial 60-prompt dev/holdout datasets, explore BM25 parameters ($k_1, b$) and RRF fusion ($k=60$). | **COMPLETED** | Proved dual-retriever BM25 + RRF outperforms single retrievers on required-skill ranking. |
| **Phase 1.5** | **Blind Confirmation Benchmark** | Execute single authorized blind run on frozen 60-prompt holdout suite (`CONF-01`..`CONF-60`) to evaluate Phase 1 baseline under production-like conditions. | **COMPLETED** *(Archived)* | Measured high conditional recall (94.7%), but revealed critical failure mode: 70% false-positive rate on negative controls and 80% injection on capability gaps under baseline $	au = 9.0$. Concluded raw BM25 threshold is unviable for production. |
| **Phase 1.6** | **Gate Calibration Study** | Design, pre-register, and execute a calibration experiment over an expanded 121-prompt calibration suite to identify a viable abstention gate architecture. | **ACTIVE** *(Phase 1.6A)* | Pre-registered Protocol v3; versioned Datasets v2; completed human audit of Batches 1–6 (approved) and Batch 7 (audited, awaiting approval); zero scoring performed. |
| **Phase 1.7** | **Independent Confirmation Benchmark** | Freeze winning gate configuration from Phase 1.6 and evaluate in a single, blind execution over a brand-new, unseen confirmation suite. | **UPCOMING** *(Mandatory Gate)* | Required prior to any production router deployment or hook activation. |
| **Phase 2** | **Production Router Implementation** | Compile winning gate + RRF retriever into optimized local C/Python router, enable Antigravity hook, monitor live telemetry. | **PLANNED** | Production deployment. |

---

## 4. Stable Project Principles

1. **BM25 / RRF is the Primary Architectural Path:**  
   The project remains committed to lightweight, local BM25 indexing and Reciprocal Rank Fusion. Neural embeddings, cross-encoders, or LLM-as-a-judge classifiers will only be considered if Phase 1.6 empirically proves that all local gate families fail, and after that failure is thoroughly diagnosed.
2. **Strict Separation of Calibration and Confirmation (Zero Leakage):**  
   Datasets used for confirmation (Phase 1.5) are permanently consumed and must never be used for parameter tuning. Datasets used for calibration (Phase 1.6) cannot serve as confirmation evidence. An untouched Phase 1.7 confirmation suite is mandatory.
3. **Immutable Frozen Datasets & Versioned Successors:**  
   Once frozen, dataset and protocol files are never edited in place. Any necessary reclassifications or replacements (such as `CAL-41` and `CAL-121`) are executed via clean versioned successors (`v2`, `v3`) with full cryptographic verification.
4. **Ten-Prompt Review Pace:**  
   Human review and independent label audits proceed in strict 10-prompt batches. No batch may be approved or evaluated without independent inspection against actual on-disk prompts and full installed skill documentation.
5. **Separation of Label Confidence from Distractor Strength:**  
   Review metadata must maintain strict separation between the agent's confidence in the core routing label (High/Medium/Low) and the lexical distractor strength (None/Weak/Moderate/Strong) of known negative examples.
6. **Safety & Hook Isolation:**  
   The production hook remains disabled (`phase0-spike-hook.enabled = false`) throughout Phase 1.6 and Phase 1.7.

---

## 5. Two-Environment Collaboration Workflow

The project is developed through a paired collaboration between two AI environments:

```
┌──────────────────────────────────────────────┐       ┌──────────────────────────────────────────────┐
│            Google Antigravity IDE            │       │               ChatGPT / Web AI               │
│               (Local Execution)              │       │           (Strategic Adjudication)           │
├──────────────────────────────────────────────┤       ├──────────────────────────────────────────────┤
│ - Reads exact on-disk files & directory state│       │ - Analyzes policy implications & trade-offs  │
│ - Runs local python scripts & test suites    │       │ - Adjudicates ambiguous boundary cases       │
│ - Cryptographically verifies SHA-256 hashes  │ ◄───► │ - Reviews audit reports & recommendations    │
│ - Maintains JSON schemas & manifest ledgers  │       │ - Formulates explicit approval decisions     │
│ - Enforces strict local stop conditions      │       │ - Designs pre-registered benchmark protocols │
└──────────────────────────────────────────────┘       └──────────────────────────────────────────────┘
```

### Collaboration Protocol
- **Antigravity (Local Agent):** Acts as the source-of-truth verifier. Never assumes state from memory; reads files directly from disk, verifies checksums, generates itemized audit reports, and halts execution when human decisions are required.
- **ChatGPT (Strategic Partner):** Acts as the rigorous methodological adjudicator. Reviews audit reports, resolves semantic boundary questions (e.g., legacy CSS vs. modern web guidance in `CAL-41`), and provides versioned instructions.
- **Durable Markdown Handoffs:** All state transitions, approvals, protocol amendments, and hashes are logged into versioned Markdown and JSON artifacts on disk, allowing work to resume seamlessly in any new session.
