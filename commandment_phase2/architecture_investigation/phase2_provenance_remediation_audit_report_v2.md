# Phase 2 Development Dataset: Provenance Remediation and Independent Re-Authoring Audit Report (Version 2)

**Document Version:** `v2.0.0`  
**Date (UTC):** `2026-10-25T12:35:00+00:00`  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)  
**Role:** Independent Experimental-Data Integrity Auditor and Reproducibility Reviewer  
**Status:** `AUDITED_REMEDIATED_SANATIZED_PASSED`  
**Active Manifest:** [`phase1_6_calibration_manifest_v23.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v23.json)  

---

## 1. Executive Summary & Purpose of Revision

This successor report (v2) reconciles and resolves the reporting, classification, and non-disclosure defects identified in Version 1:
1. **Manifest Hash Reconciliation:** Reconciled an apparent reporting discrepancy where Manifest v21 and v22 were accidentally presented with identical SHA-256 strings in a summary table. Independent calculation verified that the on-disk files have distinct byte sizes and cryptographic digests, and all 108 registered artifacts in Manifest v22 pass verification.
2. **Mutually Exclusive Provenance Inventory:** Reconstructed the classification of all 80 Phase 2 prompts into strictly mutually exclusive primary categories, eliminating counting overlaps:
   $$\mathbf{22\ (Independently\ Re\text{-}Authored) + 33\ (Stylistically\ Edited) + 25\ (Unchanged\ Initial\ Draft) = 80}$$
3. **Non-Disclosure Sanitization:** Explicitly recorded that Version 1 contained an inadvertent calibration identifier reference (`[REDACTED_CALIBRATION_ID]`) and pair-level collision mapping. This Version 2 report strictly purges all calibration identifiers, source texts, matching n-grams, and pair-level mappings.
4. **Independent Authoring Attestation:** Formalized the isolation status of the subagent session (`30f36b75-7386-4c86-a5e0-e561dfcdc21c`) as **`SUPPORTED_BY_RETAINED_ATTESTATION`** based on parent invocation records and message exchanges.
5. **Labels Byte-Identical Reconciled:** Verified that proposed labels v2 are byte-identical to v1 because the re-authored prompts strictly preserved intended task semantics and partitions.

---

## 2. Manifest Integrity and Hash Reconciliation

An independent verification of the on-disk manifest files was conducted:

| Manifest | On-Disk Byte Size | On-Disk SHA-256 Digest | Registered Artifacts Count | Validation Outcome |
| :--- | :---: | :--- | :---: | :---: |
| **Manifest v21** | 35,102 | `ddbd6d2e2db371eaf37a2a871ffe9525f79e7cfa902756e118814c95837b6070` | 98 | 98 Passed, 0 Failed |
| **Manifest v22** | 38,179 | `bbf2ca5ddf769687ae8253465db23a162fc9296694871aae603c3d6284f5b7fb` | 108 | 108 Passed, 0 Failed |

### Findings:
- The previous appearance of identical SHA-256 strings in a report table was purely a markdown copy-paste defect; the on-disk JSON artifacts are structurally distinct, independently valid, and correctly recorded.
- Manifest v22 registers Manifest v21 with its exact on-disk size (35,102 bytes) and exact SHA-256 digest (`ddbd6d2e2db371eaf37a2a871ffe9525f79e7cfa902756e118814c95837b6070`).
- Every one of the 108 registered artifacts in Manifest v22 exists on disk and matches its recorded size and checksum.

---

## 3. Reconciled 80-Prompt Provenance Inventory

Every Phase 2 prompt ID (`PH2-001` through `PH2-080`) has been assigned to exactly one mutually exclusive primary category:

| Primary Provenance Category | Count | Description | Prompt IDs Included |
| :--- | :---: | :--- | :--- |
| **`INDEPENDENTLY_REAUTHORED`** | **22** | Candidate prompts that experienced initial 4-gram boilerplate collisions and were independently re-authored by an isolated subagent from sanitized task briefs. | `PH2-003`, `PH2-005`, `PH2-008`, `PH2-010`, `PH2-012`, `PH2-015`, `PH2-018`, `PH2-020`, `PH2-025`, `PH2-031`, `PH2-034`, `PH2-035`, `PH2-040`, `PH2-041`, `PH2-053`, `PH2-054`, `PH2-055`, `PH2-064`, `PH2-067`, `PH2-071`, `PH2-073`, `PH2-075` |
| **`STYLISTICALLY_EDITED`** | **33** | Candidate prompts that never collided on 4-grams in initial screening, but had active-voice imperative adjustments to de-conversationalize developer preambles. | `PH2-002`, `PH2-004`, `PH2-006`, `PH2-007`, `PH2-009`, `PH2-011`, `PH2-013`, `PH2-014`, `PH2-016`, `PH2-017`, `PH2-019`, `PH2-021`, `PH2-022`, `PH2-023`, `PH2-024`, `PH2-026`, `PH2-027`, `PH2-028`, `PH2-029`, `PH2-030`, `PH2-032`, `PH2-033`, `PH2-036`, `PH2-037`, `PH2-038`, `PH2-043`, `PH2-048`, `PH2-049`, `PH2-050`, `PH2-066`, `PH2-068`, `PH2-079`, `PH2-080` |
| **`UNCHANGED_INITIAL_DRAFT`** | **25** | Candidate prompts whose final wording is byte-for-byte identical to the original draft authored prior to screening. | `PH2-001`, `PH2-039`, `PH2-042`, `PH2-044`, `PH2-045`, `PH2-046`, `PH2-047`, `PH2-051`, `PH2-052`, `PH2-056`, `PH2-057`, `PH2-058`, `PH2-059`, `PH2-060`, `PH2-061`, `PH2-062`, `PH2-063`, `PH2-065`, `PH2-069`, `PH2-070`, `PH2-072`, `PH2-074`, `PH2-076`, `PH2-077`, `PH2-078` |
| **`PROVENANCE_UNRESOLVED`** | **0** | Prompts with ambiguous or missing provenance history. | *(None)* |
| **Total Population** | **80** | **Complete Phase 2 Candidate Dataset** | **All 80 Prompts Accounted For** |

$$\text{Check: } 22 + 33 + 25 + 0 = \mathbf{80}$$

---

## 4. Independent Authoring Verification & Isolation Evidence

### 4.1. Supplied Sanitized Briefs Artifact
- **File:** [`phase2_reauthoring_briefs_v1.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_reauthoring_briefs_v1.md)
- **SHA-256 Digest:** `d23a10e9f18d77f6f23a36ea4a9e1e5dae12000d520d34fc2a130a8745265e77` (15,728 bytes)
- **Content Boundary:** Contained solely technical task domains, functional objectives, constraints, and partition definitions. Zero calibration texts, IDs, or matching phrases were present.

### 4.2. Invocation Record and Attestation
- **Subagent Session ID:** `30f36b75-7386-4c86-a5e0-e561dfcdc21c`
- **Invocation Evidence:** Recorded in parent session transcript step 1282 (`invoke_subagent`). The prompt string provided to the subagent contained strictly the transcribed sanitized briefs and explicit instructions barring any file access to calibration or historical draft files.
- **Message Exchanges:** Re-authored outputs were received via system messages at `2026-10-25T10:05:33Z`, `2026-10-25T10:07:27Z`, and `2026-10-25T10:08:35Z`. Feedback messages provided to the subagent contained only aggregate failure notifications and stylistic guidance; no calibration strings or pair mappings were revealed.
- **Formally Assigned Classification:** **`SUPPORTED_BY_RETAINED_ATTESTATION`**  
  *(Classified as attestation rather than independent verification because the subagent runtime directory is isolated within the execution sandbox and not directly inspectable by external unprivileged processes).*

---

## 5. Non-Disclosure Remediation Record

### 5.1. Historical Disclosure Event
- In Version 1 of this report ([`phase2_provenance_remediation_audit_report_v1.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_provenance_remediation_audit_report_v1.md)), a pair-level similarity reference explicitly named a specific calibration prompt identifier (`[REDACTED_CALIBRATION_ID]`).
- In historical artifact [`rejection_audit_trail_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v1.jsonl), calibration prompt texts were recorded under `violating_phase1_6_text`.
- **Status:** These historical records remain preserved as immutable audit evidence. Their existence is documented here to maintain transparency.

### 5.2. Successor Sanitization Guarantee
- In this Version 2 report and all successor adjudication artifacts (including [`phase2_batch1_adjudication_evidence_v3.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_batch1_adjudication_evidence_v3.md) and [`rejection_audit_trail_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/rejection_audit_trail_v2.jsonl)), all calibration identifiers, texts, and pair-level mappings have been completely excised.
- An automated regex scan confirmed that zero calibration identifiers appear in the newly created successor reports.

---

## 6. Reconciled Proposed Labels v2

- **Byte-for-Byte Comparison:** [`phase2_tuning_labels_proposed_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_proposed_v2.jsonl) is byte-for-byte identical to `phase2_tuning_labels_proposed_v1.jsonl` (37,409 bytes, SHA-256: `57543e0c95a0efddf4b558a7ba5d0912e58b14d9169959ce7ebd3b596a8a4875`).
- **Justification:** This identical content is **intentional**. The 22 independently re-authored candidate prompts preserved their intended task semantics and partitions exactly. No ground-truth labels changed.
- **Review Status:** All 80 labels maintain status `PROPOSED_AWAITING_HUMAN_REVIEW`. No labels have been approved or frozen.

---

## 7. Retained Aggregate Screening Results

The final candidate prompt draft ([`phase2_tuning_prompts_draft_v2.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_draft_v2.jsonl), 24,350 bytes, SHA-256: `081c38d6bf65ecda274dce3adf0434de1efe5b6898c56b940ce851895e7e05b2`) is cryptographically tied to the isolated screening evaluation:

- **Total Candidate Prompts:** Exactly 80 prompts (`PH2-001` through `PH2-080`).
- **Partition Quotas:** NEG=40, REQ_SINGLE=15, REQ_MULTI=10, CAP_GAP=10, CROSS_PROV=5 (sum=80).
- **Total Pairwise Comparisons:** $80 \times 121 = 9,680$.
- **Maximum Token Jaccard Observed:** **0.4091** (Ceiling: $< 0.70$).
- **Contiguous 4-Gram Overlaps:** Exactly **0** (Zero).
- **Screening Pass Status:** **PASSED**.

---

## 8. Invariant Confirmations

1. **Production Hook:** Disabled (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json)).
2. **Phase 1.7 Confirmation Suite:** Untouched, offline, and uninspected.
3. **Model & Benchmark Invariant:** Zero BM25 scoring sweeps, RRF rankings, retrieval predictions, parameter sweeps, or benchmarks ran.
4. **Human Review Gate:** No prompts or labels modified or frozen. Batch 1 awaits explicit human adjudication.
