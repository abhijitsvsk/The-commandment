# ORIGINAL PROJECT RECONSTRUCTION

**Status Classification:** `VERIFIED` against on-disk earliest project records ([THE_COMMANDMENT_PROJECT_CONTEXT.md](file:///d:/Z_shared/Gravity%20needs/decide/THE_COMMANDMENT_PROJECT_CONTEXT.md), [PROJECT_DECISIONS_AND_GUARDRAILS.md](file:///d:/Z_shared/Gravity%20needs/decide/PROJECT_DECISIONS_AND_GUARDRAILS.md), [phase0_spike/README.md](file:///d:/Z_shared/Gravity%20needs/decide/phase0_spike/README.md), [commandment_phase1/README.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/README.md), [commandment_phase1/build_inventory.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/build_inventory.py), and Git checkpoint `f9f76e8`).

---

## 1. Original Problem Statement & Product Vision (`[VERIFIED]`)

As documented in [THE_COMMANDMENT_PROJECT_CONTEXT.md#L11-L27](file:///d:/Z_shared/Gravity%20needs/decide/THE_COMMANDMENT_PROJECT_CONTEXT.md#L11-L27) (`2026-10-25`), **The Commandment** was conceived as an **autonomous, ultra-low-latency, offline, local-first skill router hook subsystem for Google Antigravity IDE (`Antigravity 2.0 / Language Server hub-2.26.0`)**.

- **Core Problem:** Exposing all `~95–97` installed Antigravity skills (`chrome-devtools`, `gcloud`, `gsheets`, `reverse-engineer-anything`, `gsd-*`, etc.) directly inside every LLM conversation creates three product failures:
  1. **Prompt Context Saturation:** Unnecessary skill descriptions consume thousands of context tokens.
  2. **Degraded Instruction Adherence:** Distractor descriptions confuse the base model and trigger spurious, unrequested tool calls on ordinary coding/math queries.
  3. **Turn Latency:** Larger system/tool context slows first-token response across turns.
- **Intended Product Behavior ("Lexical Firewall"):**
  - Intercept user prompts cleanly prior to planner prompt assembly via Antigravity's `PreInvocation` lifecycle hook (`.agents/hooks.json`).
  - Route genuine skill-needing queries to the **minimal relevant shortlist (`k <= 8`)**.
  - **Abstain cleanly (`[]`)** on general programming, refactoring, conceptual Q&A, math, and shell tasks, as well as unsupported external platforms (`AWS`, `Azure`, `Terraform Cloud`).
  - **Fail-Open Reliability:** Never crash or block normal Antigravity execution if the hook errors or times out.

---

## 2. Intended Users, Workflows & Architectural Constraints

- **Intended Users:** Individual developers and AI engineers using Google Antigravity IDE locally on Windows (`Python 3.14` standard library only — zero PyTorch, zero external APIs, zero remote LLMs, zero vector DBs).
- **Two-Environment Development Workflow (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L102-L122`):**
  1. **Local Execution (Antigravity IDE):** Source-of-truth verifier inspecting exact files/hashes and running local stdlib scripts.
  2. **Strategic Adjudication (ChatGPT / Partner):** Reviews audit reports, resolves semantic boundary rules (e.g., `CAL-41` Option B conceptual vs implementation policy), and authorizes gated phases.

---

## 3. Original Discovery, Indexing, Routing & Integration Mechanisms

| Mechanism | Original Design & Code (`[VERIFIED]`) | Divergence / Unfinished Gap vs Later History |
|---|---|---|
| **Skill Discovery & Indexing** | `commandment_phase1/build_inventory.py` (`L16-119`) scans 4 root classes (`workspace .agents/.agent`, `global ~/.gemini/config/skills`, `builtin`, `plugins/*/skills`) via a custom conservative YAML frontmatter + heading splitter, emitting `skill_inventory.json` (`97` entries) & `profiles.json`. | Static offline snapshot only — zero automatic runtime incremental indexing or deduplication (`contextguard` and `retrieving-developer-knowledge` duplicated `97` vs `95`). |
| **Original Routing & Activation Strategy** | Two-stage lexical design: **Stage 1 Abstention Gate** (BM25 threshold `tau = 9.0` -> refined in v4 to `RULE`, `META >= 9.0`, `CONSENSUS 6.0/12.0` + external-provider filter) followed by **Stage 2 Dual/Tri-Channel BM25 + Canonical RRF (`k=60`)**. | Original decision 1.1 anchored on RRF; later Track B `DRR B2-A` empirically demonstrated score-aware fusion superiority (`+0.54 pp` Macro, `+5.56 pp` GSD), while Phase 1.6 calibration `Gates A–E` failed feasibility (`FEASIBILITY_FAILURE`). |
| **Original Antigravity Integration** | `.agents/hooks.json` invokes `python.exe` on `PreInvocation` (read user turn from `transcriptPath`, emit `injectSteps`) and `PreToolUse` / `PostToolUse`. | Never wired beyond disposable `phase0_spike/spike_hook.py`. Hook remains **disabled (`enabled: false`)**, and `spike_hook.py` measured cold/warm Python spawn e2e P95 at `406.79 ms` (`benchmark_results.json`), violating `<50 ms`! |

---

## 4. Original Implementation Roadmap, Acceptance Criteria & Unfinished Work

- **Original Phase Roadmap (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L74-L82`):**
  - `Phase 0`: Hook spike & fail-open verification -> **COMPLETED** (disposable spike only).
  - `Phase 1`: BM25 dual-retriever baseline -> **COMPLETED**.
  - `Phase 1.5`: Blind Confirmation (`CONF-01..60`, Router v1) -> **COMPLETED / FAILED** (`70%` Neg FPR, `80%` CapGap).
  - `Phase 1.6`: Calibration (`CAL-01..121`, 314 gate configs) -> **COMPLETED / FEASIBILITY FAILURE**.
  - `Phase 1.7`: Independent Blind Confirmation (`v2`, `v3`, `v4`) -> **ALL THREE REJECTED** (`v4` scored `85.07% < 90%` mandatory Recall@8).
  - `Phase 2`: Production C/Python router compilation, hook activation, live telemetry -> **UNSTARTED / BLOCKED** (`AUTH-11`).
- **Original Mandatory Acceptance Criteria (`PROJECT_DECISIONS_AND_GUARDRAILS.md#L33-L47`, unchanged canon):**
  1. `Macro Recall@8 >= 90.0%` over required skills.
  2. `Negative-Control FPR <= 10.0%`.
  3. `Capability-Gap Injection Rate == 0.0%`.
  4. `CPU Runtime Latency P95 <= 50.0 ms` (with fail-open guarantee).
- **Pre-v5/ERTR Unfinished Product Work:** Production adapter connecting router engine to Antigravity hooks without violating 50 ms process startup latency; live dynamic `SKILL.md` index refresh; real Antigravity context suppression (preventing unselected `<skills>` from leaking into model context); live downstream task evaluation.
