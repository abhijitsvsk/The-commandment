# ERTR MANDATORY EXTERNAL REPOSITORY SOURCE AUDIT

**Audit Date:** `2026-12-12`  
**Audit Root Outside Production Tree:** `D:\Z_shared\Gravity needs\_ertr_external_repos\`  
**Security Posture:** Read-only static inspection ONLY. Zero external `install` scripts, `pip install`, binaries, downloaded weights, or third-party runtime code were executed; zero third-party code was copied into Commandment modules.

---

## 1. Repository Inventory & Provenance Verification

| # | Repository | URL | Branch | Verified Commit Hash | Commit Date | License Verification | Audit Scope |
|---|---|---|---|---|---|---|---|
| 1 | `SkillRouter` | `https://github.com/zhengyanzhao1997/SkillRouter.git` | `main` | `2f0c69fe6786bfee6312a1ab5d5f69abdc6bd245` | `2026-06-25 10:43:17 +0800` | `MIT` (`LICENSE` verified) | Complete inspected `src/*`, `data/eval_core/*`, `manifests/*` |
| 2 | `SKILLRET` | `https://github.com/ThakiCloud/SKILLRET.git` | `main` | `0cc508e6bfcfff1fe6352d90ff5957ba38a64bba` | `2026-09-26 01:28:14 +0900` | `Apache-2.0` declared in `README.md` (`L5`, `L264`); **no root `LICENSE` file** | `skillret/*`, `taxonomy_create/*`, `train/reranker-ft/train.py`, `configs/*` |
| 3 | `skill-flow` | `https://github.com/IBPA/skill-flow.git` | `main` | `6c2402deed3bf57e5f26ea77da4825d0f45dcfa` | `2026-09-24 21:04:49 -0700` | `Apache-2.0` (`LICENSE` verified) | `retriever/*`, `selector/*`, `query_gen/*`, `analysis/*`, `benchmark/agents/*` |
| 4 | `skillsbench` | `https://github.com/benchflow-ai/skillsbench.git` | `main` | `c4fd665ad7221c9071263668fd77adf6ad3703d7` | `2026-12-09 10:13:32 +0000` | `Apache-2.0` (`LICENSE` verified) | Partial sparse checkout: `README.md`, `docs/{dataset-versioning,harnesses/*,instruction-guidelines}`, `01_pareto_vector.py` |
| 5 | `Skill-Usage` | `https://github.com/UCSB-NLP-Chang/Skill-Usage.git` | `main` | `03446d16f7b659ccc93ac5bd512f62e9b7fabb45` | `2026-04-07 20:49:10 -0700` | `MIT` in `pyproject.toml`; **no root `LICENSE` file** | `search_server/*`, `scripts/*`, `experiments/configs/skillsbench/claude.yaml` |
| 6 | `tool-retrieval-benchmark` (`ToolRet`) | `https://github.com/mangopy/tool-retrieval-benchmark.git` | `main` | `c4181d914a227134705ecb6bab13fbd92ccd2938` | `2025-12-22 10:44:24 +0800` | `Apache-2.0` (`LICENSE` verified) | `toolret/{config.py, encode.py, eval.py}` |
| 7 | `Tool-DE` | `https://github.com/EIT-NLP/Tool-DE.git` | `main` | `7ac8eac8215efc4d743e0b0247a3b94577d02d28` | `2026-03-02 20:32:14 +0800` | `Apache-2.0` (`LICENSE` verified) | `tool_de/*`, `example/eval-BM25.py` |
| 8 | `ToolBench` | `https://github.com/OpenBMB/ToolBench.git` | `master` | `d56fdd89faf8c91fa135090b212bb9057ee5cfc2` | `2025-05-21 23:46:57 +0800` | `Apache-2.0` (`LICENSE` verified) | `preprocess/preprocess_retriever_data.py`, `toolbench/retrieval/*`, `DFS.py` |

---

## 2. Detailed Code-Level Audits & Paper-vs-Code Findings

### 2.1 `SkillRouter` (`zhengyanzhao1997/SkillRouter`)
- `[VERIFIED FACT]` **Architecture (`src/pipeline.py`, `src/retriever.py`, `src/reranker.py`):** Hybrid dense/sparse candidate retrieval paired with heavy neural cross-encoder/embedding reranking; externalized 50k skill pool lives in HuggingFace via `manifests/public_assets.json`.
- `[VERIFIED FACT]` **Ablation Signal (`arXiv:2603.22455v5` + `src/`):** Removing full `SKILL.md` procedural body and retaining metadata-only yields massive retrieval degradation (`37–44 pp` drop reported across benchmarks), confirming that shallow name+summary cards cannot match full task-execution phrasing.
- `[VERIFIED FACT]` **Safety Gap:** Evaluated primarily as a ranking problem (`Recall@K`, `NDCG@K`) over in-domain positive tasks; contains **no** negative-control abstention calibration comparable to Commandment's `NEGATIVE_CONTROL` / `CAPABILITY_GAP` safety gate.
- **Availability Limit:** `[UNAVAILABLE]` External HuggingFace pools and model weights not fetched; source inspection relies on repository code and `data/eval_core/manifest.json` + `tasks.jsonl`.

### 2.2 `SKILLRET` (`ThakiCloud/SKILLRET`)
- `[VERIFIED FACT]` **License Discrepancy:** `README.md` (`L5`, `L264`) asserts Apache-2.0, but **no root `LICENSE` file** exists in the inspected commit `0cc508e6...`.
- `[VERIFIED FACT]` **Graded Multi-Level Evaluation (`skillret/eval.py`):** Implements multi-grade relevance (`2 = seed primary skill`, `1 = functionally substitutable alternative`, `0 = irrelevant`) for `NDCG@10` alongside `Completeness@10` (`Comp@10`: all required multi-skill targets retrieved). Notice direct analogy to Commandment's diagnostic `acceptable_alternatives` concept.
- `[VERIFIED FACT]` **4-Retriever Hard-Negative Mining & Listwise Softmax (`train/reranker-ft/train.py`, `configs/qwen3-reranker-0.6b-sft-bce-4src-neg15.yaml`):**
  - Samples `15` hard negatives drawn from ranks **`[21, 60]`** across 4 retrievers (`BM25`, dense/sparse teachers), plus rank-weighted listwise training (`ListwiseRerankerTrainer`: log-probability difference `true_v - false_v` with soft uniform target over multiple positive seed skills).
- `[VERIFIED FACT]` **Corpus Drift Note (`README.md`):** Current HF head dataset reports `6,006` skills and `4,392` queries (`BM25` 51.69 NDCG@10 / 44.56 Comp@10 vs `SKILLRET-Embedding-8B` 86.44 / 88.11 vs `Reranker-0.6B` 87.74 / 88.96), shifted vs earlier preprint snapshot (`6,660` skills) — demonstrating why Commandment must pin exact immutable manifest hashes.
- **Commandment Relevance:** Training Qwen3-0.6B/8B violates Python-stdlib `<50 ms` CPU constraint (`REJECT` for runtime); graded equivalence qrels and rank-band hard-negative sampling directly inform offline `TRACK_B_DEV_V1` hardness engineering (`ADAPT` for `ERTR-06`).

### 2.3 `skill-flow` (`IBPA/skill-flow`, `arXiv:2504.06188v3`)
- `[VERIFIED FACT]` **Section-Aware Representation (`retriever/splitter.py`, `retriever/section_searcher.py`):** Splits `SKILL.md` explicitly into structural sections (YAML frontmatter `name`/`description`, Markdown prose sections, and code blocks) rather than flattening everything into one unigram bag. Multi-section indexing (`t17` `SectionSearcher`) and `MultiSearch` (`retriever/multi_search.py`) avoid single-field `avgdl` dilution across bloated code blocks.
- `[VERIFIED FACT]` **Two-Pass Fail-Closed Selection (`selector/selector.py`, `L148` & `L243`):** Only repository among all 8 audited external codebases implementing an explicit fail-closed abstention/gating pass (`selector.py L148` rejects empty/unsupported candidate sets rather than forcing a guess).
- `[VERIFIED FACT]` **Empirical Agent Impact (`analysis/results/t3,t5,t16..t20`, `benchmark/agents/gemini_injection_agent.py`):** Reported task pass lift `9.2% -> 16.4%` (`+78.3%` relative) vs zero-gain naive retrieval, while also documenting an `84.1%` oracle upper bound and noisy prompt degradation on Terminal-Bench (`70.1%` skill usage yet `+0` net pass gain on mismatched skill sets).

### 2.4 `skillsbench` (`benchflow-ai/skillsbench`, `arXiv:2602.12670v4`)
- `[VERIFIED FACT]` **Audit Scope Caveat (Important!):** Sparse/promisor git fetch succeeded cleanly on `LICENSE`, `README.md`, `docs/dataset-versioning.md`, `docs/harnesses/README.md`, `docs/harnesses/skill-invocation-surfaces.md`, `docs/instruction-guidelines.md`, and `docs/paper-figures/scripts/01_pareto_vector.py`, but encountered promisor read errors on `02_condition_bars.py`, `STATE_OF_SKILLS.md`, and `skill-pollution-trial-summary.md`. Unread files are marked `[UNAVAILABLE]` and excluded.
- `[VERIFIED FACT]` **Execution-Surface Mechanics (`docs/harnesses/skill-invocation-surfaces.md`):** Documents exact runtime differences across coding-agent harnesses (`claude-code`, `opencode`, `openhands`, `codex-cli`, `gemini-cli`) — specifically how skill discovery metadata vs full `SKILL.md` reading is triggered (`Skill()` tool call vs filesystem `read_file` vs system prompt injection).
- `[VERIFIED FACT]` **Immutable Versioning (`docs/dataset-versioning.md`):** Computes canonical `task_digest` using POSIX-sorted relative paths hashed deterministically with SHA-256 — strong validation reference for `ERTR-06`.
- `[VERIFIED FACT]` **Published Findings (`arXiv:2602.12670v4` / `01_pareto_vector.py`):** On `v4` (`33.9% -> 50.5%`, `+16.6 pp`), curated `2–3` focused skill modules outperform `4+` bloated/unfocused skill bundles (token overhead + distracting instructions degrade pass rate).

### 2.5 `Skill-Usage` (`UCSB-NLP-Chang/Skill-Usage`, `arXiv:2604.04323v1`)
- `[VERIFIED FACT]` **License Check:** `MIT` specified in `pyproject.toml`; no root `LICENSE` file in commit `03446d16...`.
- `[VERIFIED FACT]` **SQLite FTS5 BM25 Field Weights & RRF Server (`search_server/bm25_search.py`, `http_server.py`):**
  - `bm25_search.py` runs SQLite FTS5 weighted column scoring `bm25(10.0, 5.0, content_weight)` weighting `name` (`10x`) and `description` (`5x`) strongly over body text — an instructive multi-field contrast to Commandment's unweighted `E-1` metadata dump, though still FTS5-specific (not pre-saturation BM25F).
  - `http_server.py` (`L105`) uses standard RRF (`1 / (60 + rank)`) to combine sparse and dense retrievers — which inherits the exact same RRF rank-compression limitation `B2-A` already fixed!
- `[VERIFIED FACT]` **Query-Aware vs Query-Agnostic Refinement (`scripts/query_specific_refinement.py`, `query_agnostic_refinement.py`):** Offline LLM metadata enrichment / anti-noise cleanup parallels Commandment offline capability prep, though Commandment strictly bars LLM runtime execution.
- `[VERIFIED FACT]` **Verified Distractor Degradation (`calculate_results.py`, `check_skill_usage.py`, `arXiv:2604.04323v1`):** Evaluates agent skill reads via `ReadFile` tool-call tracing (`check_skill_usage.py`). Shows exact pass-rate drop as retrieval distraction rises: **`force_loaded` `55.4%` -> `curated` `51.2%` (`49%` skill load rate) -> `curated_w_distractors` `43.5%` (`31%` load rate)**! Directly validates `ERTR-05` shortlist parsimony (`Top-K` bloat hurts both context budget and skill utilization).

### 2.6 `ToolRet` (`mangopy/tool-retrieval-benchmark`, `arXiv:2503.01763v2`)
- `[VERIFIED FACT]` **Evaluation Harness (`toolret/eval.py`, `toolret/encode.py`, `toolret/config.py`):** Benchmarks dozens of embedding/reranking models across multi-domain tool/API retrieval splits using standard `NDCG@K` and `Recall@K` (`pytrec_eval`). Highlights extreme vulnerability of naive retrievers to domain shift and schema/prose format variance — reinforcing why `TRACK_B_DEV_V1` must test out-of-distribution `HARD_TECHNICAL` negatives and unseen phrasings rather than trusting `N=370` saturated dev accuracy.

### 2.7 `Tool-DE` (`EIT-NLP/Tool-DE`, `arXiv:2510.22670v1`)
- `[VERIFIED FACT]` **Structured Field Representation (`tool_de/ToolRank.py`, `tool_de/config.py`, `tool_de/utils.py`, `example/eval-BM25.py`):**
  - Instead of stuffing long undifferentiated markdown prose into one metadata string, `Tool-DE` structures documentation around four concise discriminative facets: (1) `function_description` ($\le 20$ words), (2) `when_to_use` (positive trigger conditions), (3) `limitations` (explicit negative scope / anti-triggers), and (4) `tags`.
  - `[VERIFIED FACT]` Evaluated with BM25 (`example/eval-BM25.py`) and neural rankers (`tool_de/eval.py`). Structured `when_to_use` + `limitations` directly explains **both** why `E-1` failed (zero negative scope separation, uncapped prose) **and** how to construct offline discriminative representations in Track B `B3/B4`.

### 2.8 `ToolBench` (`OpenBMB/ToolBench`, `arXiv:2307.16789v2`)
- `[VERIFIED FACT]` **Paper-vs-Code Discrepancy Found (`toolbench/retrieval/api_evaluator.py`, `L221`):** Inspection of `api_evaluator.py` confirms Sentence-Transformers evaluator logic (`train.py`, `preprocess/preprocess_retriever_data.py`) built for neural bi-encoder training over RapidAPI JSON schemas + `DFS.py` depth-first execution tree search (`ToolDFSDecoder`).
- `[VERIFIED FACT]` Confirms massive runtime overhead (dense bi-encoder + LLM-driven DFS branching) completely unsuitable for Commandment's `<50 ms` deterministic pre-execution routing gate (`REJECT` for architecture), while `preprocess_retriever_data.py` in-batch hard-negative pairing mirrors standard IR contrast lessons.
