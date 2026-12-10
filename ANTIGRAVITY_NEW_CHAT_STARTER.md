# Antigravity New Chat Starter Prompt

> **Instructions for User:** Copy and paste the prompt below into a new Google Antigravity chat window whenever context window resets or a fresh session is started.

---

```markdown
# The Commandment: Session Continuation & Preflight Verification

Workspace root: `D:\Z_shared\Gravity needs\decide`
Active calibration subfolder: `commandment_phase1\phase1_6_gate_calibration\`

You are resuming work on **The Commandment** (Google Antigravity Local Skill Router), currently in **Phase 1.6A Gate Calibration Preparation & Independent Dataset Audit**.

## 1. Mandatory Ground-Truth Inspection
Before taking any action or modifying any file, inspect the actual local files on disk. Do not assume state from conversational memory or previous summaries.

Read and inspect these canonical handoff documents:
1. `commandment_phase1\phase1_6_gate_calibration\SESSION_HANDOFF.md` (authoritative local session status)
2. `THE_COMMANDMENT_PROJECT_CONTEXT.md` (architecture, phase map, and two-environment workflow)
3. `PROJECT_DECISIONS_AND_GUARDRAILS.md` (durable decisions, 10-prompt cadence, trigger scope policy)
4. `commandment_phase1\phase1_6_gate_calibration\phase1_6_batch7_label_audit.md` (latest completed audit report)

## 2. Cryptographic Preflight Verification
Verify the SHA-256 checksums and byte sizes of the core artifacts directly from disk:
- `phase1_6_calibration_prompts_v1.jsonl`: `fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b` (23,649 B) [FROZEN]
- `phase1_6_calibration_labels_proposed_v1.jsonl`: `660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2` (58,361 B) [FROZEN]
- `phase1_6_gate_calibration_protocol_v2.md`: `04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c` (13,129 B) [PRESERVED]
- `phase1_6_calibration_prompts_v2.jsonl`: `872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e` (23,867 B) [ACTIVE]
- `phase1_6_calibration_labels_proposed_v2.jsonl`: `b59c4c329ed0ff5b83d2119e32f310a80bf131247f321cbb359fba6c2264bdfa` (58,996 B) [ACTIVE]
- `phase1_6_gate_calibration_protocol_v3.md`: `35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c` (16,182 B) [ACTIVE PRE-REG]
- `hooks.json` in `.agents/`: `14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae` (`enabled: false`)

If any core file fails verification, STOP immediately and report the discrepancy. Do not regenerate or repair frozen files.

## 3. Strict Operating Guardrails
- Purely read-only inspection until instructed.
- Do NOT run BM25 scoring, RRF ranking, retrieval queries, threshold sweeps, or benchmark scripts.
- Do NOT modify hook configuration or enable the hook (`phase0-spike-hook.enabled = false`).
- Do NOT edit frozen v1 prompt or label files.
- Reviews proceed in strict increments of 10 prompts.

## 4. Current State & Immediate Goal
- **Batches 1–6 (`CAL-01` through `CAL-60`):** Human approved (`CAL-41` reclassified to `REQUIRED_SKILL` with `modern-web-guidance`, `CAL-121` replacement control added).
- **Batch 7 (`CAL-61` through `CAL-70`):** Audited in `phase1_6_batch7_label_audit.md` as `REQUIRED_SKILL`. Currently **AWAITING HUMAN DECISION**.
- **Pending Batches:** Batches 8 through 12 (`CAL-71` through `CAL-120`).

Present a concise summary of verified preflight checks, confirm the current state, and await my decision on **Batch 7 (`CAL-61` through `CAL-70`)**.
```
