# The Commandment — Repository Checkpoint Preparation Proposal

**Document Identifier:** `commandment_master/REPO_CHECKPOINT_PROPOSAL.md`  
**Task Scope:** `MP-P0-01` (`2026-12-12`)  
**Safety Compliance:** Read-only preparation proposal. Zero edits to `.gitignore`, zero `git add`, zero `git commit`, zero `git push` commands executed.

---

## 1. Current Local Repository Baseline (`[VERIFIED]` / Remote `UNVERIFIED`)

- **Branch & Tracking Ref:** `main...origin/main` at commit `f9f76e8e96d23d6962eaddcb0d8676a8e37dc2a1` (`2026-12-10`, 1 local commit, 0 tags; live GitHub sync `UNVERIFIED` offline).
- **Pre-Audit Tracked Surface (`414` files, `0` modified):** Root guardrails/docs (`8`), `commandment_phase1` (`225`), `commandment_phase2` (`164`), `phase0_spike` (`9`), `route6_math_engine` (`8`).
- **Currently Untracked Clean Research & Documentation (`candidate for commit`):**
  - `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/` (excluding `*.pyc` / datasets)
  - `commandment_phase2/track_b_drr/fresh_dev_v1_rev2_closure/`
  - `commandment_phase2/external_research_ertr/` (excluding `__pycache__/`)
  - `commandment_phase2/external_research_ertr_rev2/` (excluding `__pycache__/`)
  - `commandment_phase2/external_research_ertr_rev2_closure/`
  - `commandment_phase2/controlled_engineering_transition/`
  - `commandment_project_state_audit/` (audit record)
  - `commandment_master/` (canonical P0 master documentation & indexes)

---

## 2. Proposed Checkpoint Inclusion vs. Exclusion Register

### 2.1 INCLUDE in Version-Control Checkpoint (Authorized Research, Specs, Tests, Master Docs)
| Path / Tree | Contents Summary | Verification Safety Check |
| :--- | :--- | :--- |
| `commandment_master/` | All 14 `MP-P0-01` canonical docs, registers, & manifest | Contains zero private prompts, secrets, or restricted corpora. |
| `commandment_project_state_audit/` | Preserved read-only audit record (`13` artifacts) | Verified SHA-256 manifest; zero quarantined data. |
| `commandment_phase2/controlled_engineering_transition/` | `trusted_eval_preflight.py`, `r1_r2_isolated_research.py`, tests, specs, manifests | Synthetic fixtures only; stdlib tests `13/13` verified. |
| `commandment_phase2/track_b_drr/fresh_dev_v1_rev2/` & `_closure/` | Rev2 protocol, guides, matrix, schemas, empty templates, validator, `trust_boundary_closure.py`, tests | Zero authored prompts/labels (`0 B` empty JSONL templates). |
| `commandment_phase2/external_research_ertr*/` | Rev1, Rev2, & Closure research reports, math specs, synthetic refs, manifests | Zero third-party repo copies (`*.py` & `.md`/`.json` clean research only). |

### 2.2 STRICTLY EXCLUDE From Version Control (`MUST REMAIN IGNORED`)
| Category | Matching Paths / Patterns | Reason for Mandatory Exclusion |
| :--- | :--- | :--- |
| **Secrets / Private Machine State** | `.env`, `.env.*`, `*.key`, `*.pem`, `*credentials*.json`, `*secrets*.json`, `.agents/`, `.agent-context/` | `.agents/hooks.json` contains machine-specific paths and disabled local hook state. |
| **Quarantined & Blind Datasets (`AUTH-02`)** | `commandment_phase1/phase1_7_confirmation/`, `blind_confirmation_*`, `benchmark_v1_5_confirmation_*`, `dev_extension_commissioning/`, `dev_extension_handoff/`, `annotation_batches/` | Permanently quarantined confirmation & blind datasets must never be exposed. |
| **Raw Prompts, Labels & Prompt Telemetry** | `*.jsonl` (except verified empty `*.template.jsonl`), `real_world_corpus_accounting_ledger.json`, `phase2_batch*_adjudication_evidence_*.md` | Prevents prompt/label corpus leakage into public/shared VCS. |
| **Phase 0 Scratch & Bytecode** | `__pycache__/`, `*.py[cod]`, `phase0_spike/diagnostics.log`, `phase0_spike/test_state.json`, `hooks.json.bak` | Ephemeral build/log artifacts already excluded by `.gitignore`. |
| **Binary Export Bundles** | `*.zip` (all 14 export archives at repo root) | Large redundant binary archives whose exact source files are tracked directly. |

---

## 3. Proposed Narrow `.gitignore` Amendment (Rev2 Empty Templates Only — `UNAPPLIED`)

**Observed `.gitignore` Gap (`[VERIFIED]` at `.gitignore#L27-30`):**
Lines 29–30 explicitly un-ignore the zero-byte Rev1 schema templates:
```gitignore
*.jsonl
# Preserve ONLY the zero-byte empty TRACK_B_DEV_V1 schema templates
!commandment_phase2/track_b_drr/fresh_dev_v1/templates/track_b_dev_v1_prompts.template.jsonl
!commandment_phase2/track_b_drr/fresh_dev_v1/templates/track_b_dev_v1_labels.template.jsonl
```
Because `fresh_dev_v1_rev2/templates/` contains identically zero-record placeholder schemas (`track_b_dev_v1_prompts.template.jsonl` and `track_b_dev_v1_labels.template.jsonl`, while the `.template.json` files there are not ignored), those two Rev2 empty `.template.jsonl` files are currently hidden by `*.jsonl`.

**Proposed 2-Line Narrow `.gitignore` Addition *(Enacted in `MP-P0-02` Prior to Staging)*:**
```gitignore
!commandment_phase2/track_b_drr/fresh_dev_v1_rev2/templates/track_b_dev_v1_prompts.template.jsonl
!commandment_phase2/track_b_drr/fresh_dev_v1_rev2/templates/track_b_dev_v1_labels.template.jsonl
```
*Invariant Verified (`MP-P0-02`):* Both `.template.jsonl` files verified at exactly `0` bytes prior to staging, and zero non-template `*.jsonl` files are included.
