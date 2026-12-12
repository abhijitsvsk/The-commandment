# THE COMMANDMENT — EXTERNAL RESEARCH AND TECHNOLOGY REVIEW (ERTR)
## MASTER RESEARCH REPORT

**Date:** `2026-12-12`  
**Role:** Principal Research Engineer Execution Deliverable  
**Runtime Audited:** Python `3.13.5` (local execution environment; target runtime `Python 3.14.2` stdlib compatibility preserved)  
**Production & Quarantine Integrity:** **100% PRESERVED.** Zero changes to `.agents/hooks.json` (`enabled: false`), `Router v4`, `Frozen Router v5`, `DRR B0–B2-B`, `validate_track_b_dev_v1.py`, `score_router_v5.py`, or any restricted datasets (`phase1_7_confirmation`, `Dev-Extension v1`, `WRITEX`).

---

## 1. Executive Summary & Synthesis Across All Seven Workstreams

Across **14 external papers**, **8 audited source repositories** (read-only outside project tree in `D:\Z_shared\Gravity needs\_ertr_external_repos\`), and Commandment's verified internal records (`Router v4`, Track A `E-0..E-6` closure, Track B `DRR B0..B2-B`, `TRACK_B_DEV_V1` Rev2), this review establishes **why Commandment's earlier failures occurred mathematically** and derives a unified, pure-stdlib deterministic roadmap to resolve them without violating safety or the `<50 ms` latency cap:

1. **Why `DRR B2-A` Succeeded (`ERTR-02`, `[VERIFIED FACT]` + `[MATHEMATICAL DEDUCTION]`):** Replacing RRF (`B0`, `96.10%` Macro, `81.48%` GSD) with exact integer common-denominator normalization (`B2-A`, `96.65%` Macro, `94.34%` CMSR, `87.04%` GSD, `P95 = 3.13 ms`) works because `B2-A` is mathematically isomorphic to **Theoretical Min-Max Convex Combination (`TMM-CC`) with $m^{\text{theo}}=0$** (`Bruch et al., ACM TOIS 2023`). Unlike RRF (which flattens `4x` lexical margins into `1/61 vs 1/62`) and unlike Min-Max / Z-score (which collapse on sparse singleton hits), `B2-A` preserves cardinal evidence scale deterministically.
2. **Why `E-1` Poisoned Safety & How `BM25F` + `Tool-DE` Fix It (`ERTR-01`, `ERTR-04`, `[VERIFIED FACT]` + `[MATHEMATICAL DEDUCTION]`):** Track A `E-1` raised NegFPR **15x** (`0.66% -> 9.87%`) through two measured pathologies: `12/14` generic unigram triggers (`python`, `path`, `start`, `css`) + `2/14` BM25 `avgdl` inflation (`17.87 -> 50.83`) boosting untouched long cards (`DEV2-017`, `PH2-003`). Structuring profiles into **`Tool-DE`-style facets** (`<=20w core`, `when_to_use`, negative `limitations` anti-terms) scored via **Robertson's pre-saturation `BM25F` (`CIKM 2004`)** over a **single unified deduplicated index** (eliminating `E-4`'s `-11.11 pp` `68/27` partition distortion and bounding field-length drift `< 0.25`) cleanly resolves both issues.
3. **Why Static Thresholds Trapped `E-6` & How Selective Prediction Recovers Safe Misses (`ERTR-03`, `[VERIFIED FACT]` + `[MATHEMATICAL DEDUCTION]`):** No audited external skill retriever (save `SkillFlow`'s LLM two-pass fail-closed `selector.py L148`) calibrates negative abstention. Adapting **Geifman & El-Yaniv's `SGR` (`NeurIPS 2017`) / `SelectiveNet` (`ICML 2019`)** yields a bounded deterministic score $\kappa(q) \in [0, 1]$ incorporating **`top1 - top2` winner margin** and **non-generic IDF specificity ratio**, thresholded by exact **Clopper–Pearson binomial upper bounds** so `5` raw-`Q0` gate misses (`VAL1-057`, `DEV2-156`, `DEV-DIAG-023`, `DEV2-092`, `VAL1-052`) can be safely targeted *without* re-opening `PH2-075` (`1/42` CapGap) or `E-1`'s `14` generic negatives.
4. **Why `E-3` & `Cum-NMARRF` Failed Multi-Intent Prompts & How `xQuAD` Solves Them (`ERTR-05`, `[VERIFIED FACT]` + `[MATHEMATICAL DEDUCTION]`):** `E-3`'s closed 32-verb allowlist rejected `159/333` queries (`47.7%`), dropping every 3-task prompt (`DEV2-127`, `DEV2-132`, `VAL1-080`). Replacing grammatical allowlists with **open-vocabulary clause/window segmentation** plus **greedy submodular `xQuAD` (`Santos et al., WWW 2010`)** decrements covered intent mass incrementally—recovering distinct specialists `{S1, S2, S3}` where `Cum-NMARRF` promotes redundant rank-2/3 generalists—while honoring **`SkillsBench`/`Skill-Usage` parsimony (`2–3` focused skills > `4+` distractors)**.
5. **Dataset Readiness & Execution Evaluation (`ERTR-06`, `ERTR-07`):** `TRACK_B_DEV_V1` Rev2 infrastructure is sound; 5 targeted protocol amendments (`Rev2-A1..A5`, notably Clopper–Pearson safety UCBs replacing collapsed `0/50` bootstrap intervals, `SKILLRET`-style graded `NDCG@8` diagnostics, and closing `D-DEV-CLARIFY-01`) are recommended before authoring. A **4-arm matched execution benchmark** (`No skills` / `Native Antigravity` / `Commandment` / `Expert`) is specified, openly flagging the proprietary Antigravity IDE desktop automation gap (`Arm B` requires either a disclosed `gemini-cli` surrogate or paired interactive host trials).

---

## 2. Epistemic Classification Summary

| Category | Examples in ERTR Package |
|---|---|
| **`[VERIFIED FACT]`** | All commit hashes, file paths, line citations (`drr_fusion.py L161-253`, `selector.py L148`, `bm25_search.py`), Track A / DRR historical metrics (`B2-A 96.65%`, `E-1 14 FPs`), `arxiv_metadata.xml` dates/versions, `synthetic_ref` `10/10` unit test output (`0.147s`, exit `0`), and `p95 = 1.599 ms` synthetic microbenchmark. |
| **`[MATHEMATICAL DEDUCTION]`** | Isomorphism of `B2-A` with `TMM-CC (m_theo=0)`; RRF `4x` margin collapse proof; `E-1` `avgdl` shift arithmetic on untouched `modern-web-guidance`; `Cum-NMARRF` `3/62 > 1/61` generalist inflation theorem; `0/50` bootstrap interval collapse vs Clopper–Pearson `5.81%` UCB. |
| **`[HYPOTHESIS]`** | That `BM25F` + `Tool-DE` facets (`B3`/`B4`), contrastive $\kappa(q)$ (`B4`), and soft-aspect `xQuAD` (`B5`) will solve `DEV2-127`, `DEV2-132`, and the `5` raw-`Q0` gate misses on unseen `TRACK_B_DEV_V1` at `ClopperPearsonUCB <= 5%`. |
| **`[UNAVAILABLE]`** | `skillsbench` sparse promisor files (`02_condition_bars.py`, `STATE_OF_SKILLS.md`, `skill-pollution-trial-summary.md`); proprietary desktop Antigravity IDE prompt/orchestrator internals; external HF `50k` pools/model weights (intentionally un-downloaded); quarantined suites (`phase1_7_confirmation`, `Dev-Extension v1`, `WRITEX`). |
| **`[UNTESTED PROPOSAL]`** | Staged candidate ladder `B3–B6`, `TRACK_B_DEV_V1` Rev2 amendments `Rev2-A1..A5`, and the `ERTR-07` 4-arm matched Docker/interactive execution trial. |

---

## 3. Synthetic Verification & Latency Evidence (`Python 3.13.5`)

Isolated pure-stdlib modules (`0` production imports, `0` corpus reads) were authored and verified in [TEST_EVIDENCE.txt](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/TEST_EVIDENCE.txt):
- **`unittest` Suite:** `10 / 10` tests **PASSED (`OK`, exit code `0`, `0.147s`)** verifying:
  - BM25F pre-saturation bounds vs linear post-saturation sum & `< 0.25` field-isolation stability + document-permutation invariance.
  - Exact integer TMM vs RRF compression, Z-score singleton collapse, and Observed MM outlier clipping.
  - Selective $\kappa(q)$ suppression of generic FPs + exact Clopper–Pearson SGR bounds (`N=18` insufficient power refusal vs `N=60` clean certification).
  - Open-vocabulary clause splitting (no verb allowlist) + `xQuAD` recovery of `{S1, S2, S3}` over `Cum-NMARRF` generalist inflation + token-budget stopping.
- **Synthetic Full-Pipeline Timing (`100` 3-field profiles × `100` queries, `gc.disable()`, `perf_counter_ns`):** **`p50 = 1.126 ms`, `p95 = 1.599 ms`, `p99 = 1.840 ms`, `max = 1.873 ms`** (well below `50.0 ms`).

---

## 4. Deliverable Index (`commandment_phase2/external_research_ertr/`)

1. Master Synthesis: [ERTR_MASTER_RESEARCH_REPORT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_MASTER_RESEARCH_REPORT.md)
2. Machine Source Registry: [ERTR_SOURCE_REGISTRY.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_SOURCE_REGISTRY.json)
3. Repo Audit: [ERTR_REPOSITORY_AUDIT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_REPOSITORY_AUDIT.md)
4. Workstream 1 (Retrieval Architecture): [ERTR_01_SKILL_RETRIEVAL.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_01_SKILL_RETRIEVAL.md)
5. Workstream 2 (Ranking Math & Fusion): [ERTR_02_RANKING_MATHEMATICS.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_02_RANKING_MATHEMATICS.md)
6. Workstream 3 (Activation Safety & SGR): [ERTR_03_ACTIVATION_SAFETY.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_03_ACTIVATION_SAFETY.md)
7. Workstream 4 (Capability Schema): [ERTR_04_CAPABILITY_REPRESENTATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_04_CAPABILITY_REPRESENTATION.md)
8. Workstream 5 (Multi-Intent & xQuAD): [ERTR_05_MULTI_INTENT_OPTIMIZATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_05_MULTI_INTENT_OPTIMIZATION.md)
9. Workstream 6 (Dataset & `TRACK_B_DEV_V1` Rev2): [ERTR_06_DATASET_METHODOLOGY.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_06_DATASET_METHODOLOGY.md)
10. Workstream 7 (Agent Effectiveness & 4-Arm Study): [ERTR_07_AGENT_EFFECTIVENESS.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_07_AGENT_EFFECTIVENESS.md)
11. Mathematical Specification: [ERTR_MATHEMATICAL_SPECIFICATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_MATHEMATICAL_SPECIFICATION.md)
12. Architecture Matrix: [ERTR_ARCHITECTURE_COMPARISON.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_ARCHITECTURE_COMPARISON.md)
13. Formal Decision Register (`ADOPT`/`ADAPT`/`DEFER`/`REJECT`): [ERTR_DECISION_REGISTER.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_DECISION_REGISTER.md)
14. Proposed Experimental Protocol (`B3–B6` & `ERTR-07`): [ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL.md)
15. Isolated Synthetic Reference Implementations & Evidence:
    - [bm25f_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/bm25f_ref.py)
    - [fusion_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/fusion_ref.py)
    - [selective_gate_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/selective_gate_ref.py)
    - [xquad_aspect_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/xquad_aspect_ref.py)
    - [test_ertr_synthetic.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/test_ertr_synthetic.py)
    - [TEST_EVIDENCE.txt](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/TEST_EVIDENCE.txt)
16. Cryptographic Manifest & Safe Export: `ertr_artifact_manifest.json` & [COMMANDMENT_ERTR_COMPREHENSIVE_RESEARCH_EXPORT.zip](file:///d:/Z_shared/Gravity%20needs/decide/COMMANDMENT_ERTR_COMPREHENSIVE_RESEARCH_EXPORT.zip)

---

## 5. Next Action Required (Independent Human Stop Gate)

No production code, router weights, hook settings, dataset templates, or experimental evaluations have been altered or executed. Proceed only after independent human review approves `DEC-08` (Rev2 amendments), `D-DEV-AUTH-01`..`D-DEV-EVAL-01`, and the staged `B3`–`B6` authorization sequence.
