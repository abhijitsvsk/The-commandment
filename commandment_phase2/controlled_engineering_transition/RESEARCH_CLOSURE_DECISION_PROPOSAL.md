# THE COMMANDMENT — RESEARCH CLOSURE DECISION PROPOSAL

**Date:** `2026-12-12`  
**Status:** `PROPOSED CLOSURE RECORD — FROZEN EXTERNAL LITERATURE SCOPE; PENDING HUMAN REVIEW`  
**Preserved Packages Verified Identical:** `Router v4`, `Frozen Router v5` (`E6_tau_9_0_full_12_0`), `DRR B0–B2-B`, `score_router_v5.py`, `.agents/hooks.json` (`enabled: false`), `ERTR Rev1/Rev2/Rev2-Closure`, `TRACK_B_DEV_V1 Rev2/Rev2-Closure`.

---

## 1. Research Closure Determination

1. **Freeze Broad External Research Scope:** All 14 external research papers, 8 audited external codebases, and 3 isolated ERTR mathematical cycles (`Rev1`, `Rev2`, `Rev2-Closure`) provide sufficient theoretical and empirical grounding. **Zero additional external literature reviews or general research-reference correction cycles are proposed.**
2. **Preserve Historical / Baseline Canon:** `DRR B2-A` remains the sole safe validated historical development reference (`96.6450%` Macro Recall@8, `0.6579%` Neg FPR, `0/42` CapGap, `P95 = 3.1305 ms`). Neither `B2-A` nor `Frozen Router v5` is replaced or modified.
3. **Transition To Governed Engineering Execution (`Two Tracked Workstreams`):**
   - **Workstream A (Infrastructure Hardening — `trusted_eval_preflight.py`):** Hardens dataset sealing and evaluation preflight against `CLOSURE-A01..A04` trust-boundary gaps (raw byte hashing in a single read, mandatory trusted governance pins & config hashes, separation of reusable sealing attestation from single-use atomic execution permission, and strict isolation of synthetic checks).
   - **Workstream B (Isolated Research Engine — `r1_r2_isolated_research.py`):** Provides strictly controlled `B2-A`, `R1`, `R2-Control`, and `R2-Treatment` evaluators outside Router v4/v5/DRR for future post-authorization testing on `TRACK_B_DEV_V1`.

---

## 2. Explicit Human Approval Decisions Required (Unapproved — Zero Silent Enactment)

| Governance Item | Proposal Summary | Current State | Condition to Enact |
|---|---|---|---|
| **D-DEV-PREFLIGHT-01** | Adopt `trusted_eval_preflight.py` trust-boundary separation (reusable seal attestation + single-use atomic execution token + trusted external governance bundle) prior to `D-DEV-EVAL-01`. | **PROPOSED — UNAPPROVED** | Human inspection & sign-off on preflight governance schema & external key/hash custody procedures. |
| **FDEV-R2-02 Screening Rule** | Require complete 4-file historical overlap screening (OR explicit authenticated human waiver inside seal trust anchor) instead of skipping via `executed: false` inside candidate manifest. | **PROPOSED METHODOLOGICAL DECISION — UNAPPROVED** | Explicit human approval prior to enacting `D-DEV-ANNOT-01` / `--mode seal`. |
| **Rev2 Dataset Amendments (`Rev2-A1..A5`)** | Graded `NDCG@8` diagnostic metric, semantic catalog versioning, `HARD_TECHNICAL` spread, Clopper–Pearson safety UCB, `D-DEV-CLARIFY-01` split. | **PROPOSED — UNAPPROVED** | Separate human sign-off before prompt authoring (`D-DEV-AUTH-01`). |
| **`R1` / `R2` Offline Evaluation** | Authorize executing isolated `B2-A`, `R1`, `R2-Control`, `R2-Treatment` comparison ONLY after `TRACK_B_DEV_V1` is sealed and single-use execution permission is issued. | **DEFERRED / UNAPPROVED** | Sealed `TRACK_B_DEV_V1` + valid `eval_authorized` token. |
| **`R3`–`R7` Future Stages** | `Tool-DE` schema (`R3`), LER aspects (`R4`), `xQuAD` (`R5`), candidate-conditioned `R6` gate, `R7` matched execution (`ERTR-07`). | **DEFERRED (OUT OF CURRENT SCOPE)** | Awaits verified `R1`/`R2` evidence & dedicated stage proposals resolving deferred limitations. |
