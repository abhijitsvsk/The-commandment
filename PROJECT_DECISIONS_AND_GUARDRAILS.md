# The Commandment: Durable Decisions & Guardrails

**Workspace Root:** [`D:/Z_shared/Gravity needs/decide/`](file:///D:/Z_shared/Gravity%20needs/decide/)  
**Document Status:** Canonical Architectural Decisions & Operating Guardrails  
**Last Updated:** 2026-10-25T10:50:00+05:30  
**Authority:** Immutable Engineering Policy for The Commandment Subsystem  

---

## 1. Architectural Decisions

### Decision 1.1: BM25 + Canonical RRF as the Primary Path
- **Decision:** The Commandment employs a local, two-stage lexical retrieval architecture:
  - **Stage 1 (Abstention Gate):** Evaluates candidate BM25 score metrics against pre-registered threshold/margin/agreement rules. If the gate fails, the router outputs an empty candidate shortlist (`[]`) and terminates.
  - **Stage 2 (Candidate Ranking):** Dual BM25 indexing (Method B: Skill Metadata, Method C: Skill Full Body) combined via **Reciprocal Rank Fusion (RRF)** with canonical constant $k = 60$.
- **Rationale:** Established in Phase 1 and confirmed in Phase 1.5. Dual-retriever RRF consistently outperforms single-retriever baselines on required-skill ranking while executing in under 20 milliseconds locally with zero external network or GPU dependencies.

### Decision 1.2: Diagnose Before Considering Alternative Architectures
- **Decision:** The project will NOT pivot to dense embeddings, vector databases, small language model classifiers, or LLM-as-a-judge architectures during Phase 1.6.
- **Rule:** Alternative architectures will only be entertained if:
  1. The complete Phase 1.6 gate calibration experiment finishes across all registered candidate gate families (Gates A through E).
  2. Zero candidate configurations satisfy the pre-registered dual feasibility targets.
  3. A formal failure diagnosis is conducted and documented, pinpointing why lexical separation failed.
- **Rationale:** Premature architectural pivots introduce runtime dependencies, memory bloat, and latency penalties before exhausting the mathematical and calibration limits of fast local lexical gating.

### Decision 1.3: Fail-Open Runtime Safety
- **Decision:** The router hook operates under strict fail-open semantics. If any exception, syntax error, missing index, or latency budget violation ($> 50\text{ ms}$) occurs, the router catches the error, logs telemetry to disk, outputs an empty shortlist (`[]`), and allows the user query to pass directly to the base LLM unhindered.

---

## 2. Quantitative Targets & Feasibility Constraints

To prevent subjective or post-hoc threshold selection, candidate gates must simultaneously satisfy two pre-registered feasibility constraints:

### Constraint 2.1: No-Skill False-Positive Rate ($FPR_{\text{no\_skill}} \le 10.0\%$)
- **Denominator:** Exactly $N_{\text{no-skill}} = 60$ validated negative-control prompts (`CAL-01`..`CAL-40`, `CAL-42`..`CAL-60`, `CAL-121`).
- **Target:** $FPR \le 10.0\%$ (strictly $\le 6$ false-positive skill activations out of 60 negative controls).
- **Accounting:** Any gate activation that produces a non-empty shortlist on a `NO_SKILL_NEEDED` prompt counts as a false positive.

### Constraint 2.2: End-to-End Required-Skill Macro Recall@8 ($\text{Recall@8} \ge 90.0\%$)
- **Denominator:** Exactly $N_{\text{required}} = 31$ validated required-skill prompts (`CAL-41`, `CAL-61`..`CAL-90`).
- **Target:** Macro-averaged Recall@8 $\ge 90.0\%$ across all 31 prompts.
- **Accounting:** Any gate-induced abstention on a `REQUIRED_SKILL` prompt is strictly counted as an end-to-end recall failure ($0.0$).

### Constraint 2.3: Failure Protocol (Zero Post-Hoc Relaxation)
If no candidate configuration meets both feasibility constraints, the benchmark runner must declare `FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS`. Thresholds or targets will NOT be relaxed post-hoc to manufacture an apparent success. The runner must export the non-dominated Pareto frontier across ($FPR$, Recall@8, Capability-Gap Injection Rate, Coverage) for subsequent architectural revision.

---

## 3. Dataset Hygiene & Phase Separation

### Rule 3.1: Strict Phase Separation (Zero Data Leakage)
- **Phase 1.5 Confirmation Suite:** Permanently consumed historical evaluation artifact (`CONF-01` through `CONF-60`). It must never be used for parameter tuning, calibration, or re-confirmation.
- **Phase 1.6 Calibration Suite:** Exploratory calibration suite (`CAL-01` through `CAL-121`). Results on this suite represent parameter tuning, not statistical confirmation.
- **Mandatory Phase 1.7 Confirmation Suite:** The winning gate configuration from Phase 1.6 must be frozen and validated in a single, blind execution over a brand-new, unseen Phase 1.7 confirmation suite before production deployment.

### Rule 3.2: Immutable Frozen Files & Successor Versioning
- **Policy:** Files marked as frozen (e.g., `phase1_6_calibration_prompts_v1.jsonl`, `phase1_6_calibration_labels_proposed_v1.jsonl`, `phase1_6_gate_calibration_protocol_v2.md`) are immutable baselines. They are never modified in place.
- **Versioned Successors:** When label reclassifications, prompt replacements, or protocol amendments are necessary (e.g., `CAL-41` reclassification and `CAL-121` replacement), they are executed via explicit versioned successor files (`prompts_v2.jsonl`, `labels_proposed_v2.jsonl`, `protocol_v3.md`).
- **Integrity Tracking:** Every versioned file must have its SHA-256 hash and byte size recorded in an updated, versioned JSON manifest (`manifest_v1` through `manifest_v7`).

---

## 4. Human Review & Audit Protocols

### Rule 4.1: Ten-Prompt Review Cadence
- Dataset review proceeds in strict, sequential 10-prompt batches.
- No batch may be marked as human-approved without independent audit against on-disk prompts and full local `SKILL.md` documentation.
- The assistant must stop execution after auditing each 10-prompt batch and await explicit human adjudication before proceeding to the next batch.

### Rule 4.2: Skill-Trigger Scope Policy (Conceptual vs. Implementation)
- **Conceptual Inquiries:** If a prompt asks for an explanation, architecture comparison, or theoretical overview without requesting code generation or component implementation (e.g., `CAL-18` Flexbox alignment, `CAL-52` subgrid vs. flexbox, `CAL-45` Raft consensus), the task is classified as **`NO_SKILL_NEEDED`**. Installed skills with keyword overlap are documented as negative distractors.
- **Implementation Tasks:** If a prompt requests active code implementation of a component or feature, and an installed skill explicitly declares a mandatory trigger for that domain (e.g., `CAL-41` pure CSS tooltip implementation vs. `modern-web-guidance`), the prompt is classified as **`REQUIRED_SKILL`** (Option B policy).
- **Lexical Homonym Collisions:** Keyword collisions (such as `"snapshot"` in Raft distributed consensus vs. V8 heap snapshots in `memory-leak-debugging`) do not warrant routing. Such occurrences are classified as `NO_SKILL_NEEDED` with the conflicting skills documented as **Weak** negative distractors.

### Rule 4.3: Separation of Confidence from Distractor Strength
All audit reports and decision ledgers must maintain a strict separation between:
- **Decision Confidence (High / Medium / Low):** The degree of certainty that the assigned core requirement class (`NO_SKILL_NEEDED`, `REQUIRED_SKILL`, `AMBIGUOUS_OR_UNCERTAIN`) is correct.
- **Distractor Strength (None / Weak / Moderate / Strong):** The degree of lexical or conceptual overlap between the prompt text and an unneeded skill's documentation.

---

## 5. Mandatory Stop Conditions

Antigravity and ChatGPT must halt execution immediately upon encountering any of the following triggers:

1. **Hash Verification Failure:** Any core frozen artifact (`prompts_v1`, `labels_v1`, `protocol_v2`) or active successor artifact does not match its expected SHA-256 hash on disk.
2. **Missing Canonical Artifact:** Any file referenced in the active manifest is missing from the local filesystem.
3. **Unresolved Boundary Conflict:** A semantic tension between a skill's trigger instructions and the project's routing definitions that requires a strategic policy choice (e.g., `CAL-41`).
4. **Batch Boundary Reached:** The completion of an authorized 10-prompt audit batch.
5. **Unauthorized Execution:** Any request to execute calibration scoring, BM25 retrieval sweeps, or production hook activation before full 121-prompt human label approval is completed.
