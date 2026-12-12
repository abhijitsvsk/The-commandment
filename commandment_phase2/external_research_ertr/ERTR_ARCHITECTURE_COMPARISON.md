# ERTR ARCHITECTURE COMPARISON

**Objective:** Unified structural comparison across internal Commandment architectures (`Router v4`, `Frozen v5 E6`, `DRR B2-A`), audited external systems (`SkillRouter`, `SKILLRET`, `SkillFlow`, `Tool-DE`, `Skill-Usage`), and the proposed **Track B Candidate (`B3–B6` Synthesis)**.

---

## 1. Cross-System Architecture Matrix

| System / Version | Index / Schema | Multi-Signal Fusion | Abstention / Safety Gate | Multi-Intent Shortlist | Dependency & Runtime Budget | Measured / Published Strengths & Flaws |
|---|---|---|---|---|---|---|
| **Commandment `Router v4` (`B0`)** | Separate `meta` (`avgdl=17.9`), `full`, `name` BM25 (`k1=1.2, b=0.75`) | RRF (`k=60`, `w=(1.0, 0.8, 1.2)`) | Frozen `Q0` (`RULE`, `META>=9.0`, `CONSENSUS 6/12`), ext-provider block | None (single `Q0` query) | Pure Python stdlib; `P95 ~ 0.9–7.7 ms` | Strong safety (`0.66%` FPR, `0%` CapGap); loses multi-intent/GSD tails via RRF (`81.48%` GSD). |
| **Commandment `Frozen v5 E6`** | Enriched unigram `meta` (`avgdl=50.83`), `full`, `name` | RRF (`k=60`) (`E-2/E-3/E-4` rejected) | `E-1` contaminated `META>=9.0`, `CONSENSUS 6/12` | Rejected (`E-3` 32-verb cliff failed `98%`) | Pure Python stdlib; `P95 = 1.28 ms` | Marginal `+0.87 pp` recall at **15x FPR spike (`9.87%`)** & `PH2-075` consensus fragility. |
| **Commandment `DRR B2-A`** *(Current Best Internal)* | Isolated clean `v4` `meta`, `full`, `name` | **Exact Rational `TMM-CC`** (`(1, 4/5, 6/5)`, integer `N_int`) | **Immutable Raw-`Q0` `v4` Gate** (`ImmutableGateEngine`) | Single global query (needs `B3/B5`) | Pure Python stdlib; **`P95 = 3.13 ms`** | Eliminated all 14 `E-1` FPs (`0.66%` FPR), lifted Macro to `96.65%` & GSD to `87.04%`; misses 5 gate-closed + `DEV2-127/132`. |
| **SkillRouter** (`2603.22455v5`) | Dense + sparse full `SKILL.md` (`50k` HF pool) | Neural cross-encoder reranker | **None** | Single-query ranking | PyTorch/GPU neural models (`>>50 ms` CPU) | Proved full-body necessity (`37–44 pp` drop without body); unsafe OOD behavior. |
| **SKILLRET** (`2605.05726v3`) | 4 retrievers + Qwen3-0.6B/8B reranker | Listwise softmax (`true_v - false_v`) | **None** | Multi-skill `Comp@10` objective (neural) | GPU LLM/Embedding inference | Best-in-class `[21,60]` 4-source hard-neg mining & graded `2/1/0` qrels. |
| **SkillFlow** (`2504.06188v3`) | Structural section splitter (`YAML/prose/code`) + `SectionSearcher` | Cross-encoder reranker | **Two-Pass Fail-Closed LLM Selector** (`selector.py L148`) | Multi-section aspect coverage | Hybrid BM25 + GPU neural + LLM calls | Only repo with fail-closed selector; section-aware indexing directly fits `BM25F`. |
| **Skill-Usage** (`2604.04323v1`) | SQLite FTS5 `bm25(10,5,cw)` + dense + offline LLM refinement | RRF (`1/(60+r)`) | **None** | Fixed top-K injection (`43.5%` w/ distractors) | SQLite + embedding server + Harbor | Proved distractor Top-K bloat drops utilization (`49% -> 31%`) & pass rate (`-7.7 pp`). |
| **Tool-DE** (`2510.22670v1`) | Faceted schema (`<=20w desc`, `when_to_use`, `limitations`, `tags`) | BM25 or dense similarity | Implicit negative text (`limitations`) | Single-query retrieval | Offline LLM generation + BM25/dense | Blueprint for non-bloated `B4` discriminative skill profiles + negative scope fields. |
| **Proposed `Track B Synthesis` (`B3–B6`)** | 4-field `BM25F` (`name`, `core_action`, `when`, `body`, small `b_body`) + deduplicated canonical catalog + anti-terms | Exact Integer **`BM25F` + `TMM-CC`** (active denominator) | Raw-`Q0` + **Contrastive `kappa(q)`** (margin + IDF specificity) calibrated via **`SGR` binomial UCB** | Open-vocab clause/window aspects + **Greedy Submodular `xQuAD`** + token cap | **Pure Python 3.14 stdlib**; synthetic **`P95 = 1.60 ms`** | Targets all remaining failure modes (`DEV2-127/132`, 5 gate-closed misses, generic FP suppression) while preserving `<50 ms` & `0%` CapGap. |

---

## 2. Structural Gap Closure Map

| Unresolved `B2-A` / Track A Failure | Why Existing System Struggled | Proposed Architectural Mechanism | Expected Impact Class |
|---|---|---|---|
| `14` `E-1` negative-control FPs + `PH2-075` consensus fragility | Unweighted prose dump shifted `avgdl` (`17.87->50.83`) and generic unigrams (`python`, `query`) crossed static `(9.0, 6.0, 12.0)` | Field-isolated `BM25F` (`b_body <= 0.25`) + contrastive IDF specificity ratio & winner margin $\kappa(q)$ + `SGR` UCB threshold selection | Eliminates `avgdl` contagion + separates anchored skills from generic prose overlaps |
| `5` gate-closed misses (`VAL1-057`, `DEV2-156`, `DEV-DIAG-023`, `DEV2-092`, `VAL1-052`) | Rigid scalar floor `tau_meta=9.0` rejected `gsheets` / `chrome-devtools` despite strong specificity & winner margin | `SGR`-calibrated composite $\kappa(q)$ unlocks high-margin, high-specificity queries safely without touching `PH2-075` | Recovers valid gate-blocked requests while certifying `ClopperPearsonUCB <= 5%` |
| `DEV2-127`, `DEV2-132` (`3`-intent / `gsd` crowding misses) | 32-verb allowlist rejected `formulate`/`kick`/`structure`; `Cum-NMARRF` inflated redundant neighbors | Open-vocab clause/window segmentation + `xQuAD` greedy coverage decrementing covered `gsd` intent | Promotes complementary skills (`gsd-plan-phase`, `gsd-code-review`) over redundant neighbors |
| Corpus `97` vs `95` duplicate plugin bias (`contextguard`, `retrieving-developer-knowledge`) | Dual plugin entries inflated `df` slightly & skewed candidate ranks | Canonical 1-per-ID catalog build in future governed catalog revision | Clean IDF estimation and non-redundant shortlist slots |
| `Top-8` context bloat (`Required Precision@8 = 16.9%`) | Static `[:8]` emits 7 distractors on 1-skill prompts | Optional adaptive `xQuAD` marginal/token stopping (`<= 3..4` for runtime injection; keep `[:8]` for comparability metrics) | Directly mitigates `Skill-Usage` `-7.7 pp` distractor pass-rate penalty |
