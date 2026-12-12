# ERTR-06 — DATASET AND EVALUATION METHODOLOGY

**Scope:** Independent annotation, semantic leakage prevention, scenario separation, hard negatives, capability equivalence, benchmark revision pinning, statistical uncertainty, reproducibility, and evidence-backed audit of `TRACK_B_DEV_V1` Revision 2 (`fresh_dev_v1_rev2/`).

**Governance Constraint Honored:** Zero dataset rows were populated or modified; existing `fresh_dev_v1_rev2/` validator and protocols remain byte-identical.

---

## 1. Audit of `TRACK_B_DEV_V1` Revision 2 (`validate_track_b_dev_v1.py`, Protocol Rev2)

`[VERIFIED FACT]` Inspecting `fresh_dev_v1_rev2/TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2.md`, `TRACK_B_DEV_V1_DECISION_REGISTER_REV2.md`, and `validate_track_b_dev_v1.py` confirms strong engineering remediations over Rev1 (`FDEV-01`..`FDEV-06`):
- **Quota Rigor (`N=400`, `N_req=200`):** Explicitly allocates `60 ORDINARY` + `60 HARD_TECHNICAL` negative controls, `100 REQUIRED_SINGLE`, `100 REQUIRED_MULTI` (`>= 40` with `3+` tasks!), `50 CAPABILITY_GAP`, and `30 CROSS_PROVIDER_EDGE`.
- **Cryptographic Seal & Quarantine Gate (`FDEV-01`, `FDEV-04`, `FDEV-06`):** Enforces SHA-256 manifest pins, mandatory non-placeholder `seal_authorization_receipt` (`seal_authorized: true`), blocks symlinks/traversal/`confirmation`/`writex`/`dev_extension` paths *before opening*, verifies pinned 4 historical dev file SHA-256 digests prior to overlap check, and bars synthetic allowlists in `seal` mode.
- **Role Separation (`FDEV-03`, `FDEV-05`):** Enforces pairwise distinct `author_id`, `annotator_a`, `annotator_b`, `adjudicator_id`, sanitized handoff guides excluding Track A / DRR failure logs, and hash-bound near-duplicate dispositions (`trigram_jaccard >= 0.80` bound to UTF-8 `prompt_a_sha256` & `prompt_b_sha256`).
- **Bootstrap Reproducibility:** Uses fixed-seed (`20261209`) stratified scenario-group bootstrap (`10,000` draws) via frozen `score_router_v5.py`.

---

## 2. External Best Practices Compared Against Commandment Rev2

| Methodology Dimension | External Benchmark Best Practice | Current `TRACK_B_DEV_V1` Rev2 State | Gap / Evidence-Backed Amendment Proposal |
|---|---|---|---|
| **Capability Equivalence & Graded Qrels** | `SKILLRET` (`skillret/eval.py L116`) assigns graded relevance `2 = seed`, `1 = substitutable alternative`, `0 = irrelevant` for `NDCG@10` + strict `Comp@10`. | Logs `acceptable_alternatives` diagnostically ONLY (disjoint from `required_skill_ids`), excluded from primary Recall/CMSR. | **AMEND (Diagnostic Enhancement, Rev2-A1):** Keep primary `Macro Recall@8` & `CMSR@8` strict, and add deterministic **Graded Equivalence NDCG@8** (`2=required`, `1=acceptable_alternative`) + `RelaxedCoverage@8` as secondary diagnostic columns in `score_router_v5` reporting wrappers. Clarify annotator rubric distinguishing *essential* vs *substitutable* alternatives cleanly. |
| **Artifact / Catalog Versioning & Drift Control** | `SkillsBench` (`docs/dataset-versioning.md`) hashes POSIX-sorted relative paths (`task_digest`); `SKILLRET` HF head shifted `6,660 -> 6,006` skills silently across versions. | Rev2 pins `canonical_catalog_sha256` and `protocol_sha256` in `--mode seal`. | **AMEND (Versioning Policy, Rev2-A2):** Formalize explicit `semantic_version` (`MAJOR.MINOR.PATCH`) increment rules whenever canonical `SKILL.md` profiles change (`profiles_97` deduplicated `97 -> 95` fix, new skills added, or prompt text refined) so cross-revision numbers are never conflated. |
| **Hard-Negative Construction & Confusable Clustering** | `SKILLRET` mines rank `[21, 60]` near-misses; `Skill-Usage` adds domain-matched distractors; `ToolRet` emphasizes confusable same-domain APIs. | Reserves `60 HARD_TECHNICAL` negatives without explicit stratum quotas across domains. | **AMEND (Authoring Guidance, Rev2-A3):** Add optional balanced distribution target inside `EXTERNAL_AUTHOR_HANDOFF.md` ensuring `HARD_TECHNICAL` spans major Commandment cluster keywords (`gsd`/agile planning discussions without tool intent, `python`/`nodejs`/`css` dev Q&A, `aws`/`gcp` conceptual questions) so negative robustness isn't concentrated on one domain. |
| **Finite-Sample Statistical Uncertainty on Low-Count Safety Bounds** | `SGR` (`Geifman & El-Yaniv 2017`): Bootstrap intervals on **`0/50` CapGap** or **`1/120` NegFPR** collapse to `[0.0, 0.0]`! Exact **Clopper–Pearson one-sided upper confidence bound** (`delta=0.05`) gives true worst-case bound (`0/50 -> 5.81%`, `0/120 -> 2.47%`). | Uses stratified scenario-group bootstrap (`2.5/97.5` percentiles) for all metrics. | **AMEND (Dual Statistical Reporting, Rev2-A4):** Retain scenario-group bootstrap for recall/multi-intent metrics, AND report exact **Clopper–Pearson 95% upper confidence bounds** for low-event binary safety indicators (`Neg FPR / 120`, `HardTech FPR / 60`, `CapGap / 50`), preventing `0/50` bootstrap collapse `[0%, 0%]` from masking finite-sample uncertainty. |
| **Cross-Provider Schema Clarification (`D-DEV-CLARIFY-01`)** | `ToolRet` & `SkillFlow` cleanly separate unsupported vs supported sub-tasks inside composite prompts. | `D-DEV-CLARIFY-01` explicitly notes ambiguity in `CROSS_PROVIDER_EDGE` `task_count`. | **AMEND (Close `D-DEV-CLARIFY-01`, Rev2-A5):** Split into `supported_task_count >= 1` and `unsupported_task_count >= 1` (keeping `task_count == supported_task_count + unsupported_task_count`) so multi-intent supported skills inside blended prompts aren't miscounted against unsupported external clauses. |
| **Semantic Leakage & Blindness Verification** | `SkillsBench` / `SkillRouter` rely on fresh independent authoring + audit logs. | Programmatic ID distinctness + manual handoff separation (`GOVERNANCE_NOTICE`). | **DOCUMENT HONESTLY (No Fake Tech Fix):** Keep Rev2's explicit statement that string-ID checks cannot mathematically prove human isolation; pair with signed attestation receipts and post-seal overlap screening (`trigram_jaccard` + optional semantic cosine check **after** blind authoring closes). |

---

## 3. Summary Verdict on `TRACK_B_DEV_V1` Rev2 Readiness

- `[VERIFIED FACT]` Rev2 infrastructure (`validate_track_b_dev_v1.py`, cryptographic seal checks, quarantine regex+realpath guards) is structurally sound and safe to execute once human approvals (`D-DEV-AUTH-01`, `D-DEV-OVL-01`, `D-DEV-ANNOT-01`, `D-DEV-EVAL-01`) are issued.
- The 5 targeted amendments (`Rev2-A1`..`Rev2-A5`, **especially Clopper–Pearson UCB on `0/50` CapGap & `D-DEV-CLARIFY-01` schema split**) require small documentation/metric extensions and strictly enhance scientific rigor without altering the `N=400` stratified budget or violating dataset quarantine.
