# The Commandment — Master Project Context

**Document Identifier:** `commandment_master/MASTER_PROJECT_CONTEXT.md`  
**Task Scope:** `MP-P0-01` — Master Documentation and Reconciliation (`2026-12-12`)  
**Canonical Authority Notice:** Consolidates canonical project records without modifying or superseding `PROJECT_DECISIONS_AND_GUARDRAILS.md`, `Decision Log v59`, `Manifest v61`, `TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md`, or existing router baselines.

---

## 1. Original Product Vision (`[VERIFIED]`)

**The Commandment** was conceived as a deterministic, local-first, standard-library **lexical firewall** for **Google Antigravity** (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L13-26`, `PROJECT_DECISIONS_AND_GUARDRAILS.md#L12-27`).

Injecting every installed skill description directly into Antigravity's planner prompt induces three structural failure modes (`THE_COMMANDMENT_PROJECT_CONTEXT.md#L16-19`):
1. **Prompt Context Saturation:** Unneeded tool definitions and instructions consume context tokens.
2. **Degraded Instruction Adherence:** Irrelevant or homonymous skill cards trigger accidental invocations or distract core reasoning on general tasks.
3. **Unnecessary Latency:** Larger prompt assembly slows first-token response across turns.

### Core Lexical Firewall Objectives (`[VERIFIED]`)
- **Reduce Unnecessary Skill Context Exposure:** Suppress unneeded skills from active prompt consideration.
- **Reduce Irrelevant Skill Interference:** Block homonym and distractor collisions from corrupting base reasoning.
- **Select a Minimal Relevant Skill Shortlist:** Emit up to `k <= 8` (or adaptive product contract in future phases) genuinely required skills (`Recall@8 >= 90.0%`).
- **Abstain Cleanly (`[]`):** Return an empty shortlist on non-skill prompts (`Negative FPR <= 10.0%`) and unsupported capability gaps (`CapGap Injection == 0.0%`).
- **Preserve Fail-Open Safety:** Never stall or crash normal Antigravity execution on timeouts, malformed inputs, missing indexes, or hook errors (`Decision 1.3`).
- **Maintain Local-First Stdlib Constraints:** Pure Python standard library (`Python 3.14`), zero external network calls, zero runtime ML/vector databases inside routing.

---

## 2. Control Semantics Distinction (`[VERIFIED]` / Integration `[UNVERIFIED]`)

To prevent silent product drift, Commandment separates three distinct integration modes:

| Mode | Mechanism | Firewall Protection Achieved | Current Verification Status |
| :--- | :--- | :--- | :--- |
| **1. Advisory Recommendation** | `PreInvocation` `ephemeralMessage` / `systemMessage` hint asking the LLM to consider/ignore skills while all skills remain in native prompt discovery. | Partial / Weak — relies on LLM obedience; does not prevent token saturation or unrequested `read_file` / native bypass. | `VERIFIED` as spike mechanism (`phase0_spike/spike_hook.py#L90-147`), currently **disabled & unwired** to routers. |
| **2. Reliable Instruction Delivery** | Ensuring instructions (`SKILL.md`) for selected skills are deterministically delivered and actually read/applied during task execution (`ERTR-07`). | Ensures positive adherence once selected, but still requires exposure control to suppress distractors. | `UNVERIFIED` — no consumption enforcement or downstream telemetry exists yet. |
| **3. Enforced Skill Exposure Control (True Lexical Firewall)** | Preventing unselected skills from entering planner context or gating unauthorized skill reads/activations before prompt assembly. | **Full original firewall objective** (token savings + interference immunity + deterministic scoping). | `UNVERIFIED` — Antigravity host API support for dynamic `<skills>` suppression is **unknown**, not disproven (`P0-F07`). |

**Policy Invariant:** **The Commandment must NOT be silently redefined as an advisory recommendation engine** unless P2 Antigravity Integration Feasibility demonstrates that enforced exposure control is unsupported by the host platform and human governance approves a scoped contract revision.

---

## 3. Verified Current Project State (`2026-12-12`)

- **Offline Deterministic Routing (`[VERIFIED]`):**
  - `Router v4` (`71503b3e...`): Frozen production-reference baseline (`85.07%` Macro Recall@8 on Suite v4).
  - `Frozen Router v5` (`E6_tau_9_0_full_12_0`, `4ed04983...`): Track A frozen candidate; passed all 4 historical dev feasibility criteria (`96.97%` Macro Recall@8, `9.87%` NegFPR, `0/42` CapGap, `1.2807 ms` P95), withheld from `AUTH-07` (`BLOCKED`) due to slim `0.1316 pp` FPR headroom (`+14` metadata FPs).
  - `DRR Track B` (`B0–B2-B`, `drr_router.py`): Preferred historical dev configuration **`B2-A`** achieved `96.6450%` Macro Recall@8, `0.6579%` NegFPR (`1/152`), `0/42` CapGap, `3.1305 ms` internal P95 on `N=370` historical dev prompts (`TRACK-B-AUTH-HIST-REG-2026-12-09`). Independent confirmation remains **pending**.
- **Evaluation & Dataset Infrastructure (`[VERIFIED]`):**
  - `TRACK_B_DEV_V1` Rev2/Closure (`fresh_dev_v1_rev2/`, `fresh_dev_v1_rev2_closure/`) and Controlled Transition (`trusted_eval_preflight.py`, `r1_r2_isolated_research.py`) are joined by Sprint 02/03 hardened evaluation launchers (`sprint_02/governed_eval_launcher.py` `11/11 OK` & `sprint_03/governed_eval_launcher_v2.py` `6/6 OK`), closing `PREF-01`–`05` and `S02-A01`–`06` on synthetic suites with HMAC-anchored SQLite single-use ledgers and out-of-caller trust roots. `TRACK_B_DEV_V1` templates continue to hold **`0` authored prompts** pending human sign-off (`TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md`).
- **Vertical Prototype & Live Antigravity Host Status (`[VERIFIED]`):**
  - **Executable Offline Five-Layer Prototype (`sprint_03/prototype/`):** Pure stdlib L1–L5 vertical slice passes `7/7` integration tests on managed external skill roots via `SyntheticDRRB2AAdapter` and explicit `MockAntigravityHost` (`P50 = 1.85 ms`, `P95 = 3.50 ms` warm in-process; `P95 = 25.49 ms` persistent TCP loopback daemon).
  - **Live Antigravity Host Still Disconnected (`BLOCKED / UNVERIFIED`):** `.agents/hooks.json` (`14928F5D...`) remains `"enabled": false`. Direct inspection of Antigravity Desktop `44.9.1` (`resources/app.asar` `dist/paths.js`, `dist/main.js`) confirmed `os.homedir()/.gemini` resolution without CLI isolation flags, while `agy` CLI and `google-antigravity` SDK are absent. Per-turn Windows script hooks (`python -B -S` / `cmd /c` / `node`) measured `150.74–242.70 ms` P95, exceeding `< 50 ms`.

---

## 4. Non-Negotiable Constraints & Operating Principles (`[VERIFIED]`)

1. **Mandatory Qualification Gates (`AMD-D8-C` / `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json#L84-90`):**
   - Required-Skill Macro Recall@8 `>= 90.0%`
   - Negative-Control FPR `<= 10.0%`
   - Capability-Gap Injection Rate `== 0.0%` (strictly zero false activations)
   - Router P95 Latency `< 50.0 ms` (`AMD-D8-C`; prospectively tightened from `Amendment 1#L46`'s `<= 50.0 ms`)
   - Zero post-hoc threshold relaxation (`Constraint 2.3`).
2. **Quarantine & Leakage Isolation (`AUTH-02`, `Rule 3.1`):** Confirmation Suites v1–v4 remain permanently quarantined; `TRACK_B_DEV_V1` is a fresh development population for selection, distinct from candidate freeze and independent blind confirmation (`P0-F04`).
3. **Production Freeze:** Zero modifications to Router v4, Frozen Router v5, DRR `B0–B2-B`, `score_router_v5.py`, approved governance logs (`v59`/`v61`), or disabled `.agents/hooks.json` without explicit human authorization.
