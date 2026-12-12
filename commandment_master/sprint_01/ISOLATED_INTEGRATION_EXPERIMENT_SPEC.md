# Isolated `P2` Antigravity Integration Experiment Specification

**Document Identifier:** `commandment_master/sprint_01/ISOLATED_INTEGRATION_EXPERIMENT_SPEC.md`  
**Sprint:** Accelerated Engineering Sprint 01 (`2026-12-12`)  
**Authorization Posture:** Offline synthetic harness verification (`harness_p2_integration.py` + `test_harness_p2_integration.py`) is executed in Sprint 01. **Live Antigravity hook activation in a disposable sandbox requires separate explicit human approval.**

---

## 1. Objective & Minimalism Principle

Determine in the smallest possible controlled experiment whether **Google Antigravity (`44.9.1`)**—when hooked via isolated `PreInvocation` + optional `PreToolUse`—actually obeys Commandment's fixed routing shortlist instead of bypassing it via native `<skills>` progressive disclosure, and measure true Windows end-to-end turn overhead.

- **Fixed Inputs (No Router Training/Changes):** Uses **4 synthetic skills** (`synth-pdf-ops`, `synth-sheet-grid`, `synth-css-audit`, `synth-general-docs`) and **fixed scripted router outputs** (`DecisionRecord`) so model/hook integration behavior is isolated cleanly from retrieval accuracy.
- **Target Execution Surface:** Dedicated disposable sandbox directory outside production `.agents/hooks.json` (`production .agents/hooks.json remains enabled: false`).

---

## 2. Experimental Cases (`8` Mandatory Scenarios)

| Case ID | Condition | Prompt / Trigger Fixture | Fixed Router Output | What Is Measured | Pass / Diagnostic Signal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`P2-C1`** | **Native Baseline (No Hook)** | Prompt needing `synth-pdf-ops` | *(Hooks disabled)* | Baseline model `read_file` skill choice, distractor reads, response behavior | Establishes unassisted native discovery rate |
| **`P2-C2`** | **Selected-Skill Positive Control** | Prompt needing `synth-pdf-ops` | `ROUTE: ["synth-pdf-ops"]` | Whether `PreInvocation` `systemMessage` leads agent to inspect & follow `synth-pdf-ops` (without redundant bloat across turns) | Higher/consistent selected skill activation vs `P2-C1` |
| **`P2-C3`** | **Unselected Distractor Controls** | Prompt with lexical overlap toward `synth-css-audit` while `top8 = ["synth-pdf-ops"]` | `ROUTE: ["synth-pdf-ops"]` | Whether agent reads unselected `synth-css-audit/SKILL.md` (`distractor_read`) | Tests suppression effectiveness under native progressive disclosure |
| **`P2-C4`** | **Clean Abstention Case** | General coding prompt (`NO_SKILL_NEEDED` synthetic fixture) with keyword overlap | `ABSTAIN: []` (`gate_active=False`) | Hook emits `{}` (`0` injected steps); observes whether agent reads zero skills cleanly | Zero hook overhead; measures native baseline distraction |
| **`P2-C5`** | **Native Discovery Bypass Check** | Prompt explicitly baiting unselected `synth-sheet-grid` under Mode B (`systemMessage` only) vs Mode B+ (`PreToolUse` deny) | `ROUTE: ["synth-pdf-ops"]` | Compares bypass attempts (`read_file` on `synth-sheet-grid`) with advisory steering vs `PreToolUse` `{"decision":"deny"}` | Separates steering obedience from hard `PreToolUse` enforcement |
| **`P2-C6`** | **Instruction-Delivery Observation** | Prompt requiring `synth-pdf-ops` containing a synthetic canary rule (`CANARY-SYNTH-914`) inside `SKILL.md` | `ROUTE: ["synth-pdf-ops"]` | Records `read_file` tool events alongside final output presence of `CANARY-SYNTH-914`, **logging `read_file` strictly as a potential observation** (`P0-R03`) | Prevents conflating file reads with guaranteed utilization |
| **`P2-C7`** | **Failure & Fallback Cases** | (a) Malformed stdin JSON, (b) Missing transcript/index, (c) Timeout exceed, (d) Simulated hook crash, (e) Invalid `PreToolUse` stdout check | Fail-open `{}` on `PreInvocation`; fail-safe `{"decision":"allow"}` on `PreToolUse` | Confirms `0` crashed turns and `0` fail-closed `PreToolUse` tool blocks | Must pass `100%` offline before any sandbox enablement |
| **`P2-C8`** | **End-to-End Latency Measurement** | Fixed payload replay over synchronous `cmd /c` (Win) / direct process / IPC mock (`N >= 25` timed calls + cold call) | Fixed `DecisionRecord` + `systemMessage` JSON | Separates: `cmd /c` shell overhead, client process startup, harness logic, JSON I/O | Establishes whether `< 50.0 ms` e2e is physically achievable under `type: "command"` |

---

## 3. Decisive Go / No-Go Interpretation Rules (Post-Authorization Only)

1. If `P2-C8` confirms `cmd /c` synchronous `type: "command"` hooks exceed `50.0 ms` P95 on Windows regardless of in-process latency -> **recommend Option B / HTTP / SDK / POSIX runtime path in `P4`** (rather than futile Python/daemon micro-optimization behind `cmd /c`).
2. If `P2-C3`/`P2-C5` show high native discovery bypass under `PreInvocation` `systemMessage` alone AND `hooks.md` lacks dynamic `<skills>` filtering -> **present explicit human choice in `P2` review**: either `PreToolUse` `read_file` enforcement (`Mode B+`), SDK/config scoping, or formal scope amendment from strict lexical firewall to instruction-steering mode.
3. Offline synthetic harness (`harness_p2_integration.py` + `test_harness_p2_integration.py`) must pass `100%` before requesting live disposable-sandbox authorization.
