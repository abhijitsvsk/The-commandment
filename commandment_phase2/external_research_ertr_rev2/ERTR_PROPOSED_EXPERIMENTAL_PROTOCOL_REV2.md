# ERTR PROPOSED EXPERIMENTAL PROTOCOL (REVISION 2)

**Status:** `PROVISIONAL RESEARCH PROPOSAL — REQUIRES EXPLICIT HUMAN REVIEW & AUTHORIZATION BEFORE ANY DATASET OR CORPUS WORK`  
**Supersedes:** `ERTR_PROPOSED_EXPERIMENTAL_PROTOCOL.md` Rev1 (preserving Rev1 untouched as historical record). Replaces Rev1's confounded `B3–B6` numbering completely with provisional research identifiers **`R1`–`R7`**.  
**Preserved Approved Baselines & Protocols:** `Router v4` (`B0`), `Frozen Router v5` (`E6_tau_9_0_full_12_0`), `DRR B0–B2-B`, `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json`, `.agents/hooks.json` (`enabled: false`), and all `AUTH` / quarantine boundaries remain **100% unaltered**.

---

## 1. Reconciliation With Existing Approved Authorizations & Matrix

1. **Pre-Registered 5-Cell Benchmark Remains First (`D-DEV-EVAL-01`):** Before executing any provisional `R1`–`R7` exploration, `TRACK_B_DEV_V1` must first be authorized (`D-DEV-AUTH-01`..`D-DEV-EVAL-01`), populated/sealed via `validate_track_b_dev_v1.py --mode seal`, and evaluated on the frozen 5-cell comparison (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen v5`) per `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json`.
2. **Dataset Amendments Not Auto-Approved:** Proposed ERTR enhancements (`Rev2-A1` graded `2/1/0` `NDCG@8` diagnostic column, `Rev2-A2` semantic catalog versioning, `Rev2-A3` `HARD_TECHNICAL` stratum balancing, `Rev2-A4` exact binomial UCB alongside scenario-group bootstrap, `Rev2-A5` resolving `D-DEV-CLARIFY-01`) remain **UNAPPROVED PROPOSALS**. Zero changes were made to `fresh_dev_v1_rev2/`.
3. **Mandatory Latency Contract Reconciled (`EVALUATION_MATRIX_REV2.json L90, L107`):**
   - **Mandatory Gate Target:** **`P95 < 50.0 ms`** (8,000 timed calls, Python `3.14.2` target / `3.13.5` dev check, `gc.disable()`).
   - **Aspirational Diagnostic Only:** `P95 <= 10.0 ms` and `Neg FPR <= 3.0%` are non-binding diagnostics unless separately escalated by human decision.
4. **Canonical Top-8 Metric vs Operational Injection Split:** All offline router retrieval stages `R1`–`R7` report canonical **Top-8** (`Macro Recall@8`, `CMSR@8`, `Neg FPR <= 10%`, `CapGap == 0%`) identically via frozen `score_router_v5.py`. Adaptive shortlist truncation (`K <= 3..4` or token budget) MUST be evaluated separately as an operational agent-context experiment (`ERTR-07` execution layer), never mixing shortlist truncation into `Recall@8` tables.

---

## 2. Provisional Isolated Research Stages (`R1`–`R7`)

*Note: `R1`–`R7` are provisional research labels and do NOT modify or supersede existing DRR `B0–B2-B` or `E-0–E-7` names.*

| Stage | Provisional Research Scope | Matched Control (Strict Single-Factor Comparison) | Attribution & Evaluation Gate |
|---|---|---|---|
| **`R1`** | **Canonical Retrieval Corpus:** Deduplicate `97 -> 95` duplicate plugin IDs cleanly into 1 record per canonical `skill_id`. | Existing `DRR B2-A` over `97`-entry catalog (same raw-`Q0` frozen gate, same fusion). | Measures pure corpus deduplication effect (`IDF` & `top-8` slot hygiene) with zero scoring or gate changes. |
| **`R2`** | **Pre-Saturation `BM25F`:** Field-isolated pre-saturation scoring (`name`, clean `meta`, `full`) over `R1` canonical corpus. | `R1` post-saturation independent channels (`B2-A` style) under **identical frozen gate & global IDF**. | Verifies elimination of `3x` repetition credit & `avgdl` cross-field coupling (`P95 < 50 ms`). |
| **`R3`** | **Structured Capability Schema:** `Tool-DE`-style `<=20w core`, `when_to_use`, negative `limitations` `anti_terms`, stripped boilerplate. | `R2` over unmodified clean metadata + `full` (same `BM25F` weights & frozen gate). | Measures capability recall lift vs `E-1`-style regressions (`DEV-DIAG-022`) under frozen safety. |
| **`R4`** | **Localized Evidence & Aspect Extraction (`LER`):** Negation-aware protected-span extractor (`aspect_extraction_rev2`) preserving raw `Q_0`. | Unsplit raw `Q_0` under `R2`/`R3` AND comparison vs `v5_decomposition.py`. | Audits aspect precision on `3+`-intent prompts without negation/entity-list loss. |
| **`R5`** | **Coverage-Aware Selection (`xQuAD` vs Fixed Top-8):** `xquad_select_shortlist_rev2` over unified `R4` per-aspect + `R2/R3` global evidence matrix. | Existing `B2-A` score-aware Top-8, `NMARRF`, and pure coverage objective on **identical upstream channel/aspect scores**. | Tests `REQUIRED_MULTI (3+)` `CMSR@8` without hurting `REQUIRED_SINGLE` or `S4`-style noisy aspect splits. |
| **`R6`** | **Independent Activation Research:** Separate evaluation across Calibration Split -> Frozen Held-Out Validation Split testing **3 distinct hypotheses** (`H-ACT-1` Recovery, `H-ACT-2` Veto, `H-ACT-3` Full Replacement) via quantized $\kappa_{\text{eff}}(q)$. | Frozen raw-`Q0` `v4` gate on the **exact same `R1–R5` retriever**. | Reports all 5 separated estimators (`Neg FPR`, `CapGap`, `Selective Err`, `Valid Recovery`, `Inc False Act`); requires independent held-out check (`0` CapGap, valid FPR headroom). |
| **`R7`** | **Evidence-Supported Composition & Execution Study (`ERTR-07`):** Compose **only** `R1`–`R6` stages that individually passed matched ablation; optionally test Top-8 vs adaptive `K<=3..4` in 4-arm matched execution (`No Skills` / `Native Surrogate+Trial` / `Commandment` / `Expert`). | Pre-composition `DRR B2-A` (`TRACK_B_DEV_V1`) & `Native` baseline (`ERTR-07`). | Requires explicit human freeze before any `AUTH-07+` blind confirmation test. |

---

## 3. Valid Calibration & Qualification Statistical Design (`ERTR-F02` Compliance)

1. **No In-Sample or Pooled-CV Clopper–Pearson Claims:**
   - Calibration hyperparameters ($\mathcal{V}_{\text{spec}}$, $\tau_\kappa$, $\lambda$) MUST be fitted strictly on an independent **Calibration Partition** (or external public negative coding prompts disjoint from test scenario groups).
   - Once frozen, **one single fixed threshold $\tau^*$** is evaluated on the held-out **Evaluation Scenario Panel** without peeking.
   - Because scenario variants inside a template group may be correlated, binomial uncertainty on `Neg FPR` and `CapGap` MUST compute **scenario-cluster-level** bounds (`1` representative Bernoulli outcome per cluster for exact i.i.d. CP UCB) alongside paired scenario-group stratified bootstrap (`seed=20261209`, `10,000` draws).
2. **Sample-Size Transparency:** Acknowledge explicitly that at `N = 50` CapGap scenarios, even `0/50` errors corresponds to exact 95% Clopper–Pearson UCB = **`5.82%`** (`min N = 59` needed for `<5%` UCB). Empirical gate checks keep `CapGap == 0 / 50` and `Neg FPR <= 10%` (`TRACK_B_DEV_V1`) as mandatory decision criteria without overstating finite-sample upper confidence precision.
