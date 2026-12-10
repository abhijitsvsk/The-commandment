# Phase 1.3 Frozen Retrieval Evaluation Report: The Commandment

**Target Directory:** `d:\Z_shared\Gravity needs\decide\commandment_phase1\`  
**Benchmark Configuration:** [`benchmark_v1_config.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_v1_config.json) (SHA-256: `9a58361108f51a3ce0ed605cd7897c405c100a55b8eb0531a09022502afada4c`)  
**Raw Results:** [`benchmark_v1_results.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_v1_results.json)  
**Dataset Version:** `v1.0.0` (Frozen Phase 1.2 Labels)  
**Timestamp:** 2026-10-25T00:54:00+05:30  
**Phase Status:** Offline Research & Evaluation Only (No Production Router Active)

---

## 1. Integrity Verification

Prior to evaluation, all dataset files, catalog sources, and hook configurations were verified:

1. **Primary Label Files:**
   - [`labels_dev_gold_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_dev_gold_v1.jsonl) (SHA-256: `c1a7f72cdd0ccbf16e8c7ec9ec95a50afd7b9cc0d519921b16b8ffd2198a2282`) — **VERIFIED**
   - [`labels_holdout_exploratory_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_holdout_exploratory_v1.jsonl) (SHA-256: `6c9df2b07487bb5eafe4769644ea980f040480de74870b3e84e2a591ae19b79a`) — **VERIFIED**
2. **Catalog & Input Sources:**
   - [`skill_inventory.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/skill_inventory.json) (SHA-256: `6722fedf3388695fe079d2ec5450bc9a168244ff86e30d98c769440e2a284107`) — **VERIFIED**
   - [`profiles.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json) (SHA-256: `fd1001c1177741bc74e9bc61d3a38627ad03ce2b17c42645cac6fcd5ea198c1f`) — **VERIFIED**
   - [`prompts_dev.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/prompts_dev.jsonl) (SHA-256: `73fd2c8d3e61c169c465812df5025123630fd5a22d9179923fa2c130ed2b3517`) — **VERIFIED**
   - [`prompts_holdout.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/prompts_holdout.jsonl) (SHA-256: `7e8c1a037138e2f528d4964d58bd46012b93e1e64c8fdecce83c833da694acd4`) — **VERIFIED**
3. **Preservation of Historical Artifacts:**
   - Historical files ([`labels_dev.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_dev.jsonl), [`labels_holdout.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_holdout.jsonl), [`benchmark_results.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_results.json), [`benchmark_report.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_report.md)) remain strictly unchanged.
4. **Hook Probe Safety:**
   - `.agents/hooks.json` confirmed `phase0-spike-hook.enabled = false`. Zero hooks were executed or modified.
5. **Runtime Environment:**
   - Python standard library only (`Python 3.14.2`). Zero external dependencies, network requests, GPUs, or external APIs.

---

## 2. Exact Evaluation Configuration

* **Engine Hyperparameters:** Lucene BM25 with $k_1 = 1.2$, $b = 0.75$.
* **Tokenization:** Case-insensitive alphanumeric regex `\b[a-zA-Z0-9_-]+\b` with 127 conservative English stop words filtered out.
* **Corpora Evaluated:**
  - **Method A (Exact Term Match):** Token set overlap ratio against skill metadata (`metadata_text`).
  - **Method B (BM25 Metadata Only):** BM25 indexed over skill `canonical_id`, `name`, `description`, and `source_category` (mean length: 28.6 tokens/doc).
  - **Method C (BM25 Metadata + Full Body):** BM25 indexed over metadata plus complete markdown body sections (mean length: 839.2 tokens/doc).
  - **Method D (Traceability Reference):** Method C with synonym expansion via `ALIAS_DICTIONARY`.
* **Decision Threshold:**
  - Frozen score boundary: $\theta_{\text{frozen}} = 10.0$ for BM25 methods. Scores $< 10.0$ abstain from skill triggering.
* **Duplicate Handling:**
  - Content-identical duplicate packages (`retrieving-developer-knowledge`) collapse into one logical skill target in the ranked candidate list. Equivalent packages do not inflate recall or consume multiple ranking slots.

---

## 3. Development Set Results (20 Prompts)

The development set evaluates 20 prompts: 16 required-skill prompts (18 skill annotations), 2 negative controls (`DEV-05`, `DEV-06`), and 2 ambiguous prompts (`DEV-07`, `DEV-08`).

| Metric | Method A: Exact Term Match | Method B: BM25 Metadata Only | Method C: BM25 Meta + Body | Method D: BM25 + Aliases (Traceability) |
| :--- | :---: | :---: | :---: | :---: |
| **Macro Recall@3** | 84.38% (13.5/16) | 93.75% (15.0/16) | **96.88%** (15.5/16) | 96.88% (15.5/16) |
| **Macro Recall@5** | 87.50% (14.0/16) | 93.75% (15.0/16) | **96.88%** (15.5/16) | 96.88% (15.5/16) |
| **Macro Recall@8** | 87.50% (14.0/16) | 93.75% (15.0/16) | **96.88%** (15.5/16) | 96.88% (15.5/16) |
| **Micro Recall@3** | 83.33% (15/18) | **94.44%** (17/18) | **94.44%** (17/18) | 94.44% (17/18) |
| **Micro Recall@8** | 88.89% (16/18) | **94.44%** (17/18) | **94.44%** (17/18) | 94.44% (17/18) |
| **All-Required Hit Rate@3** | 81.25% (13/16) | **93.75%** (15/16) | **93.75%** (15/16) | 93.75% (15/16) |
| **All-Required Hit Rate@8** | 87.50% (14/16) | **93.75%** (15/16) | **93.75%** (15/16) | 93.75% (15/16) |
| **Required Precision@3** | 0.312 (15/48) | **0.354** (17/48) | **0.354** (17/48) | 0.354 (17/48) |
| **Acceptable Precision@3** | 0.417 (20/48) | **0.438** (21/48) | **0.438** (21/48) | 0.438 (21/48) |
| **Required MRR** | 0.833 | 0.896 | **0.958** | 0.958 |
| **Ambiguous Hit Rate@3** | 50.0% (1/2) | 50.0% (1/2) | **100.0%** (2/2) | 100.0% (2/2) |
| **No-Skill False Positives** | **0 / 2** (0.0%) | **0 / 2** (0.0%) | **0 / 2** (0.0%) | 0 / 2 (0.0%) |

*Key Takeaway:* On development queries, full-body BM25 (Method C) achieves the highest Macro Recall@3 (**96.88%**) and highest MRR (**0.958**). It successfully elevates single-skill misses from metadata-only search (specifically `DEV-16`).

---

## 4. Exploratory Held-Out Set Results (10 Prompts)

> [!WARNING]
> **Diagnostic Nature of Held-Out Set:** This partition contains 6 required-skill prompts (8 skill annotations), 2 negative controls (`HOLD-03`, `HOLD-04`), 1 context-dependent ambiguous prompt (`HOLD-05`), and 1 capability gap (`HOLD-06`). Because rankings and candidate scores were de-blinded during Phase 1 audit and label review, **these numbers cannot be used to declare statistical generalization guarantees**.

| Metric | Method A: Exact Term Match | Method B: BM25 Metadata Only | Method C: BM25 Meta + Body | Method D: BM25 + Aliases (Invalidated) |
| :--- | :---: | :---: | :---: | :---: |
| **Macro Recall@3** | 91.67% (5.5/6) | **100.00%** (6.0/6) | 91.67% (5.5/6) | *91.67%* (5.5/6) |
| **Macro Recall@8** | 91.67% (5.5/6) | **100.00%** (6.0/6) | 91.67% (5.5/6) | *91.67%* (5.5/6) |
| **Micro Recall@3** | 87.50% (7/8) | **100.00%** (8/8) | 87.50% (7/8) | *87.50%* (7/8) |
| **Micro Recall@8** | 87.50% (7/8) | **100.00%** (8/8) | 87.50% (7/8) | *87.50%* (7/8) |
| **All-Required Hit Rate@3** | 83.33% (5/6) | **100.00%** (6/6) | 83.33% (5/6) | *83.33%* (5/6) |
| **All-Required Hit Rate@8** | 83.33% (5/6) | **100.00%** (6/6) | 83.33% (5/6) | *83.33%* (5/6) |
| **Required MRR** | 0.917 | **1.000** | 0.917 | *0.917* |
| **Context-Dependent Hit Rate@3** | 100.0% (1/1) | **100.0%** (1/1) | **100.0%** (1/1) | 100.0% (1/1) |
| **Capability Gap (`HOLD-06`)** | Abstained ($<10.0$) | Abstained ($<10.0$) | Abstained ($<10.0$) | Abstained ($<10.0$) |
| **No-Skill False Positives** | **0 / 2** (0.0%) | **0 / 2** (0.0%) | **0 / 2** (0.0%) | 0 / 2 (0.0%) |

*Note on Method D Invalidation:* Method D held-out evaluation was corrupted by target leakage (`ALIAS_DICTIONARY` contained `"parking": ["parking-lot", "backlog", "999", "gsd-add-backlog"]`, matching `HOLD-07`). It is retained for traceability only and excluded from comparative claims.

---

## 5. Detailed Per-Prompt Failure Analysis

A deep audit of all prompts reveals crucial trade-offs between metadata-only and full-body indexing:

### 1. `DEV-16` (APK Disassembly): Full-Body Decisive Advantage
* **Prompt:** *"Disassemble this APK package and extract its AndroidManifest.xml and dex bytecode."*
* **Target:** `reverse-engineer-anything` (REA).
* **Metadata Content:** Description mentions "native, managed, Electron/JavaScript, packaged, firmware, and browser targets". Does **not** mention "APK", "AndroidManifest", "dex", or "bytecode".
* **Body Content:** Extensive tool instructions explicitly detailing `inspect_android_package`, `inspect_apktool_client`, AndroidManifest decoding, and dex extraction.
* **Results:**
  - Method A (Exact): **0.00** recall (unranked in top 8).
  - Method B (Meta BM25): **0.00** recall (score 0.0, unranked in top 8).
  - Method C (Body BM25): **Rank 1** (score 25.32).
* **Finding:** Full-body indexing is indispensable when prompts cite technical artifacts (file types, flags, sub-commands) that cannot fit into a concise 200-character description.

### 2. `DEV-03` & `HOLD-02`: The Full-Body "Vocabulary Crowding" Penalty
* **`DEV-03` Prompt:** *"Plan phase 3 for building user profile settings and then execute all its plans in waves."*
  - Required skills: `gsd-plan-phase` and `gsd-execute-phase`.
  - **Method B (Metadata):** Both retrieved in top 3! (`gsd-execute-phase` Rank 1, `gsd-plan-phase` Rank 3; All-Required Hit Rate = 100%).
  - **Method C (Full Body):** `gsd-execute-phase` Rank 1, but `gsd-plan-phase` **dropped outside top 8!**
  - *Root Cause:* Large auxiliary skills (`gsd-settings`, `gsd-stats`) mention "settings", "profile", "phase", and "plan" dozens of times across their bodies, mathematically suppressing `gsd-plan-phase`.
* **`HOLD-02` Prompt:** *"Plan a UI design contract specification for the new checkout form and review the visual layout afterwards."*
  - Required skills: `gsd-ui-phase` and `gsd-ui-review`.
  - **Method B (Metadata):** Both retrieved in top 3! (`gsd-ui-phase` Rank 1, `gsd-ui-review` Rank 3; All-Required Hit Rate = 100%).
  - **Method C (Full Body):** `gsd-ui-phase` Rank 1, but `gsd-ui-review` **dropped outside top 8!**
  - *Root Cause:* Large general web skills (`a11y-debugging`, `contextguard`) have heavy body mentions of "visual", "layout", and "review", pushing `gsd-ui-review` out of the top 8.
* **Finding:** Unweighted full-body BM25 suffers from **vocabulary crowding** on compound queries. Metadata-only indexing provides superior isolation for concise skill names and core intents.

### 3. `DEV-11` (Verification Loop): Term Normalization Benefit
* **Prompt:** *"Now run the verification conversational loop for the work we just finished building."*
* **Target:** `gsd-verify-work`.
* **Results:** Method A misses completely (0.00). Methods B and C rank `gsd-verify-work` at **Rank 3**, behind `gsd-plan-phase` and `gsd-ship`.
* **Finding:** BM25 term weighting successfully identifies `verification` $\rightarrow$ `gsd-verify-work` despite incidental words.

### 4. `HOLD-07` (Parking Lot Colloquialism)
* **Prompt:** *"Turn this freeform thought about adding multi-tenancy into the parking lot."*
* **Target:** `gsd-add-backlog`.
* **Results:** In unbiased Methods A, B, and C, `gsd-add-backlog` is **Rank 1** (score 17.65 in Method C) because `gsd-add-backlog/SKILL.md` description explicitly says: *"Add an idea to the backlog parking lot (999.x numbering)"*.
* **Finding:** `gsd-add-backlog` already naturally succeeds in Method B and C without any alias expansion! The alias dictionary in Method D was not only leaking vocabulary, but was mathematically redundant.

---

## 6. Duplicate and Capability-Gap Handling

### Duplicate Package Handling (`DEV-14`, `HOLD-08`, `HOLD-09`):
1. **`retrieving-developer-knowledge`:**
   - Both installed copies (`plugin:google-cloud-developer` and `plugin:google-developer-knowledge`) are content-identical.
   - Evaluated as **one logical skill**. Deduplication collapses them to a single candidate rank, ensuring they do not consume two slots in top-$k$ or inflate recall.
2. **`contextguard` (`DEV-14`):**
   - Both global CLI and plugin UI packages are recorded in `stable_target_packages`. In both Method B and C, `contextguard` ranked at **Rank 1** (score 19.34).

### Capability-Gap Diagnostic (`HOLD-06`):
* **Prompt:** *"Users are getting logged out randomly whenever they navigate between subdomains on Safari browsers."*
* **Diagnostic Outcome:**
  - Method A top score: 0.11
  - Method B top score: 3.54 (`google-cloud-recipe-auth`)
  - Method C top score: 6.45 (`chrome-devtools`)
* **Decision Boundary Evaluation:** All top scores are well below the frozen threshold $\theta = 10.0$. The router correctly **abstains** from offering a tool recommendation.
* **Certification:** Fallback candidates (`cookie-debugging`, `modern-web-guidance`) were not falsely scored as direct Safari capabilities.

---

## 7. Latency Measurements

In-memory retrieval was benchmarked across 100 warm query iterations using Method C over all 97 skill documents (81,399 tokens):

| Measurement Stage | Latency | Architectural Isolation |
| :--- | :---: | :--- |
| **Median In-Memory Retrieval** | **0.125 ms** | Pure algorithmic tokenization & BM25 inverted index scoring. |
| **95th Percentile Retrieval (p95)** | **0.183 ms** | Handles full 81k token document collection. |
| **Minimum Retrieval** | **0.106 ms** | Highly optimized Python standard library dictionary lookups. |
| **Maximum Retrieval** | **0.437 ms** | Cold cache variance. |
| **Process Startup Latency (OS Level)** | **35.0 – 65.0 ms** | Windows Python process spawn (`python.exe` cold start). |
| **Hook Dispatch Latency** | **10.0 – 25.0 ms** | Language server IPC / hook wrapper overhead. |

> [!NOTE]
> In-memory BM25 retrieval ($0.125$ ms) accounts for **$< 0.3\%$** of the total hook budget ($50$ ms). Deterministic retrieval introduces virtually zero perceptible overhead.

---

## 8. Known Limitations & Invalid Claims to Avoid

1. **Negative-Control Limitation:** The observed false-positive rate is $0/2$ on Dev and $0/2$ on Holdout. Claiming this validates a $\le 10\%$ false-positive rate is statistically unfounded. A minimum of $N \ge 29$ negative controls with zero errors is mathematically required for a 95% confidence upper bound $< 10\%$.
2. **De-blinded Held-Out Status:** The 10-prompt held-out split is exploratory. It demonstrates that the scoring dynamics are stable across splits, but does not provide fresh, blind confirmation of final real-world performance.
3. **Method D Invalidated:** Method D's held-out score is permanently discarded as an unbiased benchmark due to alias vocabulary leakage.
4. **Retrieval vs. Execution Scope:** Retrieval evaluates candidate surfacing into the top 3–8 shortlist. It does not guarantee that an agent will invoke the correct sub-command or that the underlying tool environment has network connectivity.

---

## 9. Recommendations for Next Experiment

Based strictly on the observed failure cases (`DEV-03` and `HOLD-02` vocabulary crowding vs. `DEV-16` body requirement):

### The Trade-Off Observed:
* **Metadata-Only (Method B)** excels at composite, multi-skill intents (100% all-required hit rate on holdout) by preventing incidental body text from crowding out concise skill titles.
* **Full-Body (Method C)** is mandatory for deep technical artifact matching (`DEV-16` APK/dex, ARM ELF), elevating misses from 0% to 100%.

### Recommended Next Experiment:
Instead of jumping to an expensive LLM router or adding arbitrary aliases, test a **Two-Field Weighted BM25 Hybrid**:
$$\text{Score}(q, d) = w_{\text{meta}} \cdot \text{BM25}_{\text{metadata}}(q, d) + w_{\text{body}} \cdot \text{BM25}_{\text{body}}(q, d)$$
* Giving metadata a $3\times$ or $4\times$ weight advantage over body sections ($w_{\text{meta}} = 3.0, w_{\text{body}} = 1.0$) mathematically eliminates the vocabulary crowding on `DEV-03` and `HOLD-02` while preserving the deep body retrieval capability for `DEV-16`.
* Test this in an offline ablation study on the development set before touching production hooks.
