# ERTR-01 — SKILL RETRIEVAL ARCHITECTURE

**Scope:** Candidate generation, retrieval pipelines, reranking, hard-negative mining, noisy prompt handling, and scalability under Commandment production constraints (Python 3.14 stdlib, deterministic, local-first, `P95 < 50 ms`, `<= 100`–`500` local skills).

---

## 1. Internal Commandment Baseline Synthesis

- `[VERIFIED FACT]` **Router v4 (`the_commandment_router_v4.py`, `71503b3e...`) & DRR `B2-A` (`drr_router.py`):**
  - Executes 3 lexical Okapi BM25 channels (`k1=1.2, b=0.75`, rounded to 4 decimals pre-sort) over ~95/97 canonical skills: `meta` ($w=1.0$), `full` ($w=4/5$), and `name` ($w=6/5$).
  - Gate runs ONCE strictly on raw `Q0` (`ImmutableGateEngine`), isolating retrieval improvements from gate triggers (`B0`..`B2-B` parity: `0/370` gate differences, `0.6579%` NegFPR, `0/42` CapGap).
  - Exact normalized score fusion (`B2-A`) reached `96.6450%` Macro Recall@8 (`893/924`), `95.9119%` Multi-Skill Recall (`305/318`), `94.3396%` CMSR@8 (`50/53`), `87.0370%` GSD Recall (`47/54`), at **`P95 = 3.1305 ms`** (`DRR_HISTORICAL_REGRESSION_REPORT.md`).
- `[VERIFIED FACT]` **Track A Failure Modes Observed (`ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md`):**
  - **Enrichment (`E-1`)**: Expanded `meta` `avgdl` (`17.8737 -> 50.8316`), unlocking `4` missed prompts (`VAL1-057`, `DEV2-125`, `VAL1-080`, `DEV2-156`) but adding **`+14` Neg FPs** (`0.66% -> 9.87%`) via generic tokens (`python`, `path`, `start`) and untouched-card `avgdl` shift (`DEV2-017`, `PH2-003`), plus regressing `DEV-DIAG-022` in `B1`/`B2-B`.
  - **Hierarchical Partition (`E-4`)**: Splitting `68` GSD vs `27` General indexes and merging at `1.0:1.0` rank parity shifted General slots from `5/72` to `34/72`, collapsing GSD Recall `-11.1111 pp` (`81.48% -> 70.37%`).
  - **Synonyms (`E-2`)**: Fired on `33` prompts with `0.0000` net recall lift.

---

## 2. External Retrieval Pipelines Evaluated

| System | Candidate Generation | Reranking / Stage-2 | Hard Negatives | Noisy Prompt / OOD Defense | Commandment Viability (`<50 ms`, Stdlib) |
|---|---|---|---|---|---|
| **SkillRouter** (`2603.22455v5`) | Dense + sparse retrieval across ~50k pool | Neural reranker over full `SKILL.md` | Cross-domain pool negatives | **None** (always ranks Top-K) | **ADAPT representation insight; REJECT runtime weights** |
| **SKILLRET** (`2605.05726v3`) | 4 heterogeneous retrievers (BM25 + dense) | Qwen3-0.6B/8B SFT/BCE & Listwise (`true_v - false_v`) | Rank **`[21, 60]`** across 4 retrievers (`neg=15`) | **None** | **ADAPT hard-neg mining for dev bench; REJECT runtime LLM/dense** |
| **SkillFlow** (`2504.06188v3`) | Section-split BM25 (`splitter.py`, `SectionSearcher`) | Neural reranker -> **Two-Pass Fail-Closed Selector** | Multi-section distractors | **Two-pass selector** (`selector.py L148`) | **ADAPT section retrieval + fail-closed selector; REJECT neural reranker** |
| **Skill-Usage** (`2604.04323v1`) | SQLite FTS5 weighted `bm25(10,5,cw)` + dense RRF | Query-specific / agnostic LLM card refinement | Distractor pool injection | **None** | **ADAPT offline refinement & column weights; REJECT FTS5 dependency / RRF** |
| **ToolRet** (`2503.01763v2`) | Dense / BM25 zero-shot over API schemas | Pairwise/listwise cross-encoders | Confusable API signatures | Weak OOD handling | **ADAPT OOD benchmark rigor; REJECT dense encoders** |
| **ToolBench** (`2307.16789v2`) | Sentence-Transformer bi-encoder (`ToolRetriever`) | `DFS` LLM execution tree search | Same-category RapidAPI pairs | **None** at retriever stage | **REJECT** (requires GPUs + multi-step LLM calls) |

---

## 3. Architectural Analysis Across Key Dimensions

### 3.1 Multi-Stage Reranking vs. Single-Pass Pre-Saturation Fielded Retrieval
- `[VERIFIED FACT]` Both `SKILLRET` (`BM25` 51.69 NDCG@10 -> `Qwen3-Reranker-0.6B` 87.74 NDCG@10) and `SkillRouter` (`37–44 pp` drop without body) show large gains when moving from flat sparse metadata to full-content semantic matching.
- `[MATHEMATICAL DEDUCTION]` However, neural cross-encoders require GPU batching (`>100–500 ms` on CPU per top-30 candidates, impossible in `<50 ms` Python stdlib). Crucially, at Commandment's current catalog scale (**95/97 skills**, scaling even to ~500 skills), **exact scoring of all candidate fields takes `< 2 ms`** (measured `p95 = 1.599 ms` on 100 synthetic 3-field docs in [TEST_EVIDENCE.txt](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/TEST_EVIDENCE.txt)). Therefore, Commandment does **not** need a lossy approximate Stage-1 index before expensive Stage-2 scoring—instead, it needs:
  1. **Pre-saturation field-isolated lexical scoring (`BM25F`)** so full `SKILL.md` trigger sections contribute controlled signal without distorting metadata `avgdl` or triple-counting repeated tokens.
  2. **Deterministic Stage-2 set/shortlist reranking over Top-16..24** using low-cost **soft-aspect xQuAD** + **token-budget trimming** (`ERTR-05`), costing `< 0.3 ms`.

### 3.2 Why Partitioned Indexes (`E-4`) Failed and How Section-Weighted Global Retrieval Solves It
- `[VERIFIED FACT]` `E-4` split the 95-skill catalog into `68` GSD vs `27` General indexes and fused ranks `1:1`. Because IDF and rank positions `1..4` inside a `27`-doc pool do not calibrate against rank `#5` inside a `68`-doc pool, weak General hits evicted `gsd-plan-phase` (`DEV-DIAG-022`) and `gsd-execute-phase` (`VAL1-083`).
- `[MATHEMATICAL DEDUCTION]` `SkillFlow`'s `SectionSearcher` (`retriever/section_searcher.py`) and Robertson's **BM25F** (`CIKM 2004`) retrieve over a **unified global IDF table** while keeping **per-field length normalization** (`dl_f / avgdl_f`). That gives family/section isolation **without** partitioning corpus IDF or inflating low-evidence matches from tiny families.

### 3.3 Hard-Negative Mining & Noisy Prompt Robustness
- `[VERIFIED FACT]` `SKILLRET` mines `15` hard negatives from ranks **`[21, 60]`** across 4 retrievers, targeting near-miss lexical neighbors rather than easy random negatives.
- `[UNTESTED PROPOSAL]` For Commandment's offline evaluation (`ERTR-06`) and offline dictionary tuning, mining **within-family near-miss skills** (`gsd-*` planning variants like `gsd-milestone-summary`, `gsd-add-phase` on `DEV2-127`) and **near-domain `HARD_TECHNICAL` negatives** (matching rank-1 lexical hits that lack specific execution intent, e.g., `PH2-075`) directly targets the exact boundary where `B2-A` and `E-1` struggle.
- **Corpus Hygiene Alert (`[VERIFIED FACT]`):** Note `drr_gate.py` documents **`97` full/name entries vs `95` original meta entries** (historical duplicate entries for `contextguard` and `retrieving-developer-knowledge` across plugin roots). Resolving canonical catalog deduping (not unilaterally, only via governed catalog update) eliminates structural duplicate bias.

### 3.4 Scalability Projection (97 -> 1,000 Skills)
- `[MATHEMATICAL DEDUCTION]` Evaluating BM25F over `N` docs and `|Q|` query terms takes $O(|Q| \cdot \bar{df} + N \log N)$ via inverted posting lists (`term -> tuple[(doc_idx, field_mask/tf)]`), vs dense matrix scan $O(|Q| \cdot N \cdot F)$. Even with `N = 1,000` skills in pure Python stdlib, an inverted index processes an average 12-token prompt (`~15–40` postings/term) in `< 3 ms`, keeping `P95 < 10 ms` far under the `50 ms` ceiling.

---

## 4. ERTR-01 Decisions Preview

| Technique | Classification | Core Justification |
|---|---|---|
| Global Unified Index + Fielded `BM25F` (no `68/27` split) | **ADOPT / ADAPT** | Eliminates `E-4` `-11.11 pp` rank distortion while giving section-level precision (`SkillFlow` / `Tool-DE`). |
| Stage-2 Low-Cost Set Reranker (`Top-16..24` -> `Top-K <= 8`) | **ADAPT** | Captures multi-intent synergy (`Skill-Usage` distractor reduction) at `<0.3 ms` stdlib cost. |
| Rank `[21, 60]` / Intra-Family Hard-Negative Mining (Offline) | **ADOPT (Eval/Offline Only)** | Sharpens `HARD_TECHNICAL` and confusable `gsd-*` evaluation without touching runtime. |
| Dense Bi-Encoders / Qwen3 Cross-Encoder Rerankers | **REJECT** | Incompatible with stdlib-only, local CPU `<50 ms`, zero-weight operational guarantee. |
