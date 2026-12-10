# Phase 1.1 Benchmark Integrity Audit: The Commandment

**Audit Target:** Phase 1 Skill Retrieval Benchmark implementation, dataset structure, metric calculations, and reported claims.  
**Files Audited:**
* `retrieval_benchmark.py` (Evaluation harness)
* `benchmark_results.json` (Stored raw benchmark outputs)
* `prompts_dev.jsonl` & `labels_dev.jsonl` (Development split)
* `prompts_holdout.jsonl` & `labels_holdout.jsonl` (Held-out split)
* `skill_inventory.json` & `profiles.json` (Inventory artifacts)
* `dataset_review.md` & `benchmark_report.md` (Summary reports)

**Location:** `d:\Z_shared\Gravity needs\decide\commandment_phase1\`  
**Timestamp:** 2026-10-25T00:36:00+05:30.

---

## 1. Dataset Count and Split Verification

* **Prompt Counts:**
  * `prompts_dev.jsonl`: Exactly 20 distinct prompts (`DEV-01` to `DEV-20`).
  * `labels_dev.jsonl`: Exactly 20 corresponding label objects.
  * `prompts_holdout.jsonl`: Exactly 10 distinct prompts (`HOLD-01` to `HOLD-10`).
  * `labels_holdout.jsonl`: Exactly 10 corresponding label objects.
  * **Total Prompts:** Exactly 30 prompts.
* **ID Alignment:** Perfect 1-to-1 key alignment between prompt files and label files. No orphaned or mismatched identifiers.
* **Duplicate Prompt Check:** Pairwise token Jaccard similarity across all 30 prompts was computed. The maximum pairwise similarity between any two prompts is **< 0.40**. There are zero duplicate or near-duplicate prompt texts across the splits.
* **Omission Check:** All 20 dev prompts and all 10 holdout prompts are evaluated by `retrieval_benchmark.py`. Zero prompts were silently skipped or dropped.

---

## 2. Multi-Skill Metric Framework & Two-Tier Taxonomy

### Flaw Identified in `retrieval_benchmark.py` (Lines 222–224):
In `retrieval_benchmark.py`:
```python
# Lines 222-224:
r_at_3 = len(req_skills.intersection(top_ids[:3])) / len(req_skills) if req_skills else 1.0
r_at_5 = len(req_skills.intersection(top_ids[:5])) / len(req_skills) if req_skills else 1.0
r_at_8 = len(req_skills.intersection(top_ids[:8])) / len(req_skills) if req_skills else 1.0
```

### The Inconsistency:
* When a prompt had `required_skills == []` (prompts `DEV-07`, `DEV-08`, `HOLD-05`, and `HOLD-06`), `if req_skills else 1.0` evaluated to **`1.0`**!
* As a result, the evaluation script credited these ambiguous/mismatch prompts with **100% Recall@3, Recall@5, and Recall@8**, inflating the reported recall numbers.
* Furthermore, a simple Boolean flag failed to distinguish between genuine no-skill queries, ambiguous requests, and tool capability gaps.

---

### The Two-Tier Schema:

#### 1. Primary Requirement Class (Mutually Exclusive)
* **`REQUIRED_SKILL`**: A specialized installed skill is genuinely necessary to fulfill the request. Evaluated via strict Required-Skill Recall metrics. Excluded from False-Positive calculations.
* **`NO_SKILL_NEEDED`**: General programming, syntax, factual CS, or conversational query where no specialized tool is needed. Required Recall is **N/A**; evaluated strictly on **False Positive Trigger Rate** (top score $\ge \theta_{\text{frozen}} = 10.0$).
* **`AMBIGUOUS_OR_UNCERTAIN`**: Tasks with broad or underspecified intent, or tasks with an installed tool capability gap. Required Recall is **N/A**; evaluated on **Acceptable-Candidate Hit Rate@k**. Excluded from false-positive counts.

#### 2. Secondary Case Type
* `single_skill`: Unambiguous task requiring exactly one specific skill.
* `multi_skill`: Explicitly composite workflow requiring two or more distinct skills.
* `no_skill`: Negative control where base LLM capability suffices.
* `ambiguous_intent`: Broad user request where multiple skills could apply (`DEV-07`, `DEV-08`).
* `capability_gap`: Specific tool request exceeding installed tool capabilities (`HOLD-06`).
* `context_dependent`: Resolution depends on active workspace/git state (`HOLD-05`).
* `hard_to_retrieve`: Colloquial terminology or vocabulary distant from skill titles (`DEV-09`, `DEV-10`, `DEV-16`, `HOLD-07`).
* `duplicate_or_conflict`: Target skill has duplicate installations across roots (`DEV-14`, `HOLD-09`).

#### 3. Negative Label Definitions
* **`known_negative_examples`**: Non-exhaustive list of specific skills known to be poor or irrelevant recommendations for the prompt (migrated from former `avoid_skills`).
* **`incompatible_skills`**: Skills that directly conflict with explicit task constraints (e.g. `cookie-debugging` is technically incompatible for live Safari execution).
* **`acceptable_skills`**: Skills that can meaningfully assist with the task without being mandatory.
* **`fallback_candidates`**: Conceptual documentation fallbacks when an active tool capability gap exists.

---

### The Corrected 4-Metric Recall Schema:

1. **Per-Prompt Required-Skill Recall ($r_i$):**
   $$r_i = \frac{|\text{Retrieved@k} \cap \text{Required}_i|}{|\text{Required}_i|}$$
   Assigned linear partial credit (e.g. $0.5$ if $1$ of $2$ required skills is in top-$k$). If $|\text{Required}_i| = 0$, $r_i = \text{N/A}$.

2. **Macro Required-Skill Recall:**
   $$\text{Macro-Recall@k} = \frac{1}{|P_{\text{req}}|} \sum_{i \in P_{\text{req}}} r_i$$
   Average of per-prompt recalls across all prompts where $|\text{Required}_i| > 0$. Unweighted by prompt label counts ($N_{\text{dev}}=16$, $N_{\text{holdout}}=6$).

3. **Micro Required-Skill Recall:**
   $$\text{Micro-Recall@k} = \frac{\sum_{i \in P_{\text{req}}} |\text{Retrieved@k} \cap \text{Required}_i|}{\sum_{i \in P_{\text{req}}} |\text{Required}_i|}$$
   Total retrieved required skills divided by total required skill annotations ($N_{\text{dev}}=18$ skill labels, $N_{\text{holdout}}=8$ skill labels).

4. **All-Required Hit Rate:**
   $$\text{All-Required Rate@k} = \frac{1}{|P_{\text{req}}|} \sum_{i \in P_{\text{req}}} \mathbb{I}(r_i = 1.0)$$
   Fraction of eligible prompts where **100%** of required skills are retrieved in the top $k$ candidates.

---

### Strict Recalculated Results Table:

#### Development Split ($N_{\text{total}}=20$, $N_{\text{eligible}}=16$, Total Required Labels = 18):
*Excluded from required recall: `DEV-05`, `DEV-06` (`NO_SKILL_NEEDED`); `DEV-07`, `DEV-08` (`AMBIGUOUS_OR_UNCERTAIN`).*

| Method | Metric | k = 3 | k = 5 | k = 8 |
| :--- | :--- | :---: | :---: | :---: |
| **Method A: Exact Match** | Macro Recall | 84.38% | 87.50% | 87.50% |
| | Micro Recall | 83.33% (15/18) | 88.89% (16/18) | 88.89% (16/18) |
| | All-Required Hit Rate | 81.25% (13/16) | 87.50% (14/16) | 87.50% (14/16) |
| **Method B: BM25 Meta Only** | Macro Recall | 93.75% | 93.75% | 93.75% |
| | Micro Recall | 94.44% (17/18) | 94.44% (17/18) | 94.44% (17/18) |
| | All-Required Hit Rate | 93.75% (15/16) | 93.75% (15/16) | 93.75% (15/16) |
| **Method C: BM25 Meta + Body** | Macro Recall | **96.88%** | **96.88%** | **96.88%** |
| | Micro Recall | **94.44%** (17/18) | **94.44%** (17/18) | **94.44%** (17/18) |
| | All-Required Hit Rate | **93.75%** (15/16) | **93.75%** (15/16) | **93.75%** (15/16) |
| **Method D: BM25 + Aliases** | Macro Recall | **96.88%** | **96.88%** | **96.88%** |
| | Micro Recall | **94.44%** (17/18) | **94.44%** (17/18) | **94.44%** (17/18) |
| | All-Required Hit Rate | **93.75%** (15/16) | **93.75%** (15/16) | **93.75%** (15/16) |

*Ambiguous Prompts on Dev (`DEV-07`, `DEV-08`) Acceptable Hit Rate:*
* Method A: $k=3 \rightarrow 50\%$, $k=5 \rightarrow 100\%$, $k=8 \rightarrow 100\%$
* Method B: $k=3 \rightarrow 50\%$, $k=5 \rightarrow 100\%$, $k=8 \rightarrow 100\%$
* Method C: $k=3 \rightarrow 100\%$, $k=5 \rightarrow 100\%$, $k=8 \rightarrow 100\%$
* Method D: $k=3 \rightarrow 100\%$, $k=5 \rightarrow 100\%$, $k=8 \rightarrow 100\%$

---

#### Held-Out Split ($N_{\text{total}}=10$, $N_{\text{eligible}}=6$, Total Required Labels = 8) — **Exploratory Partition**:
*Excluded from required recall: `HOLD-03`, `HOLD-04` (`NO_SKILL_NEEDED`); `HOLD-05`, `HOLD-06` (`AMBIGUOUS_OR_UNCERTAIN`).*

> [!IMPORTANT]
> **Exploratory Classification:** Because rankings, individual candidate outputs, and scores for these prompts were exposed and inspected during the Phase 1 benchmark audit, this partition is designated as **Exploratory (De-blinded)**. These numbers are preserved for auditable benchmarking continuity but must **not** be presented as a blind, confirmatory validation of generalization.

| Method | Metric | k = 3 | k = 5 | k = 8 |
| :--- | :--- | :---: | :---: | :---: |
| **Method A: Exact Match** | Macro Recall | 91.67% | 91.67% | 91.67% |
| | Micro Recall | 87.50% (7/8) | 87.50% (7/8) | 87.50% (7/8) |
| | All-Required Hit Rate | 83.33% (5/6) | 83.33% (5/6) | 83.33% (5/6) |
| **Method B: BM25 Meta Only** | Macro Recall | **100.00%** | **100.00%** | **100.00%** |
| | Micro Recall | **100.00%** (8/8) | **100.00%** (8/8) | **100.00%** (8/8) |
| | All-Required Hit Rate | **100.00%** (6/6) | **100.00%** (6/6) | **100.00%** (6/6) |
| **Method C: BM25 Meta + Body** | Macro Recall | 91.67% | 91.67% | 91.67% |
| | Micro Recall | 87.50% (7/8) | 87.50% (7/8) | 87.50% (7/8) |
| | All-Required Hit Rate | 83.33% (5/6) | 83.33% (5/6) | 83.33% (5/6) |
| **Method D: BM25 + Aliases\*** | Macro Recall | *91.67%* | *91.67%* | *91.67%* |
| | Micro Recall | *87.50% (7/8)* | *87.50% (7/8)* | *87.50% (7/8)* |
| | All-Required Hit Rate | *83.33% (5/6)* | *83.33% (5/6)* | *83.33% (5/6)* |

*\*Note on Method D: Formally invalidated as an unbiased benchmark due to alias vocabulary leakage (see Section 4).*

*Ambiguous / Capability-Mismatch Prompts on Holdout (`HOLD-05`, `HOLD-06`):*
* `HOLD-05` (`context_dependent`): `gsd-progress` retrieved at **Rank 1 across all 4 methods** ($100\%$ acceptable hit rate).
* `HOLD-06` (`capability_gap`): Evaluated under separate capability-gap diagnostic. Neither fallback candidate appeared in top 8 (top scores were $<6.5$, successfully suppressed below the $10.0$ routing threshold).

---

## 3. Negative-Control Sample Size & Statistical Power Analysis

* **Mechanism:** In `retrieval_benchmark.py`, line 282, `FROZEN_THRESHOLD = 10.0` was set after observing that `DEV-05` (top score 5.3) and `DEV-06` (top score 6.7) fell below 10.0.
* **Negative Control Sample Size:**
  * Dev Split: $N = 2$ (`DEV-05`, `DEV-06`).
  * Holdout Split: $N = 2$ (`HOLD-03`, `HOLD-04`).
* **Statistical Derivation of Sample Size Requirement:**
  To guarantee with 95% confidence ($1 - \alpha = 0.95$) that the false-positive rate $p$ does not exceed $10\%$ ($p_{\text{upper}} = 0.10$), we calculate the required number of independent trials $N$ yielding zero errors:
  $$P(X = 0) = (1 - p)^N \le 0.05$$
  $$N \ln(1 - 0.10) \le \ln(0.05)$$
  $$N (-0.10536) \le -2.99573 \implies N \ge \frac{-2.99573}{-0.10536} \approx 28.43 \implies N \ge 29$$
  $$\therefore \text{At least 29 independent negative controls with zero false positives are required.}$$
* **Evaluation of Current Dataset:**
  * For $N=2$, observing $0$ errors yields a 95% upper confidence bound of $1 - 0.05^{1/2} \approx 77.6\%$ error.
  * For $N=4$ (pooled), observing $0$ errors yields a 95% upper bound of $1 - 0.05^{1/4} \approx 52.7\%$ error.
* **Audit Conclusion:** The assertion that the system achieves a $\le 10\%$ false-positive rate is **not statistically validated**. This is recorded as an open evaluation limitation requiring test set expansion ($N \ge 29$) prior to production router deployment.

---

## 4. Contamination and Target Leakage in Alias Dictionary (Method D)

* **Code Location:** `retrieval_benchmark.py`, lines 45–65 (`ALIAS_DICTIONARY`).
* **Evidence of Leakage:**
  * `"parking": ["parking-lot", "backlog", "999", "gsd-add-backlog"]` directly matches the vocabulary of held-out prompt **`HOLD-07`** (*"Turn this freeform thought about adding multi-tenancy into the parking lot"*).
  * `"vitals"` and `"oom"` directly match development prompts `DEV-09` and `DEV-10`.
* **Preservation & Invalidation Ruling:**
  * All raw benchmark files (`benchmark_results.json`, `benchmark_report.md`) remain preserved on disk for auditability.
  * However, Method D's held-out results are **permanently invalidated as an unbiased measure of generalization**. Method D is preserved strictly as an exploratory ablation showing the upper-bound potential of synonym expansion.

---

## 5. Duplicate and Identifier Integrity Checks

* **Integrity:** Every required, acceptable, fallback, and avoid skill identifier in `labels_dev.jsonl` and `labels_holdout.jsonl` was validated against `skill_inventory.json`.
* **Result:** **Zero invalid or orphaned skill references.**
* **Duplicate Instances Handled:**
  * `contextguard` exists in both global and plugin roots.
  * `retrieving-developer-knowledge` exists in two plugins.
  * *Verification:* Both instances share identical canonical IDs. In the BM25 index, they collapse cleanly without corrupting candidate ranking.

---

## 6. The Safari Cookie-Debugging Case Resolution (`HOLD-06`)

* **Prompt:** *"Users are getting logged out randomly whenever they navigate between subdomains on Safari browsers."*
* **Capability Incompatibility from Source Inspection:**
  * Inspection of [`cookie-debugging/SKILL.md`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) confirms that the skill is built entirely around the **Chrome DevTools MCP server**.
  * Chrome DevTools MCP connects only to Chromium browsers; it **cannot attach to, inspect, or automate Apple Safari**.
  * An exhaustive search across all 97 installed skills in `skill_inventory.json` confirmed that **zero installed skills provide Safari debugging capabilities**.
* **Diagnostic Protocol (Decision 2):**
  * `requirement_class`: `AMBIGUOUS_OR_UNCERTAIN`.
  * `case_type`: `capability_gap`.
  * `required_skills`: `[]` (Required recall = `N/A`).
  * `fallback_candidates`: `["cookie-debugging", "modern-web-guidance"]` (conceptual reference only).
  * `incompatible_skills`: `["cookie-debugging"]` is flagged as incompatible for live execution because running its instructions on Safari will fail.
  * **Diagnostic Scoring:** Surfacing a fallback candidate is evaluated under a separate capability-gap diagnostic and **never** scored as equivalent to finding a functional Safari tool.

---

## 7. Summary of All Verified Calculation Errors or Inconsistencies

1. **Undefined Recall Handling:** Lines 222–224 assigned `1.0` to prompts with empty required skills, artificially inflating reported Recall@k. Corrected by marking `required_skills == []` as `N/A` and excluding them from recall denominators.
2. **Conflated Negative Controls:** The Boolean `no_skill_required` flag conflated genuine no-skill queries with ambiguous or tool-mismatched queries. Corrected via the two-tier `requirement_class` and `case_type` taxonomy.
3. **Holdout Vocabulary Leakage:** `ALIAS_DICTIONARY` in Method D contained terms derived from held-out prompt `HOLD-07`. Method D held-out evaluation is invalidated.
4. **Overstated Abstention Confidence:** The 0.0% false-positive rate was reported without disclosing that the negative-control sample size was only $N=2$ (dev) and $N=2$ (holdout), which requires $N \ge 29$ for statistical validity.
5. **Precision Labeling:** Reported "Precision" was computed over acceptable skills rather than strictly required skills. While valid, it must be explicitly labeled "Acceptable Precision@k".

---

## 8. Which Results Remain Usable as Preliminary Exploration

* **Skill Inventory Discovery:** Complete and sound (97 skills, 81,399 full-body tokens, 16,339 terms, 100% parse success).
* **Speed & Latency Benchmarks:** Fully verified (in-memory lookup is ~0.20 ms across 97 skills).
* **Methods A, B, and C on Development Data:** The core finding that BM25 achieves $\ge 93.8\%$ to $96.9\%$ Macro Recall@3 on dev prompts with non-empty required skills is verified.
* **Score Separation Dynamic:** The empirical observation that true skill matches score $>12.0$ while general coding prompts score $<9.0$ is verified across the tested prompts.

---

## 9. Which Results Must Be Invalidated or Recalculated

* **Method D Held-Out Results:** Invalidated as an unbiased measure of generalization due to alias target leakage.
* **Held-Out Partition Designation:** Designated as exploratory (de-blinded), not confirmatory.
* **Reported Recall Metrics:** Formally replaced with the strict 4-metric schema (Dev Macro Recall = 96.88%, Micro = 94.44%, All-Req Hit Rate = 93.75%).
* **Unqualified False-Positive Claims:** Retracted; recorded as an unresolved evaluation limitation requiring $N \ge 29$ expansion.

---

## 10. Requirements Before Claiming a Valid Final Benchmark

1. **Human Label Sign-Off:** Review and approval of proposed labels in [`phase1_label_review.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_label_review.md).
2. **Metric Code Patch:** Update `retrieval_benchmark.py` so that prompts with `required_skills == []` are assigned `None` for required-skill recall and excluded from recall averages.
3. **Leakage Isolation:** Define any alias dictionary strictly using domain taxonomy independent of the benchmark prompt phrasing.
4. **Negative Sample Expansion:** Expand negative-control prompts to at least $N \ge 29$ before Phase 2 router deployment to establish a statistically meaningful false-positive threshold.