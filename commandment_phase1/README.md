# The Commandment: Phase 1 Skill Retrieval Benchmark

This package contains the complete, reproducible, local-only skill retrieval benchmark for Google Antigravity. It evaluates how effectively simple lexical and BM25 retrieval baselines can identify relevant agent capabilities from an active library of 97 skills.

---

## 1. Directory Contents

* **`skill_inventory.json`**: Full discovery catalog of all 97 installed skills across global, built-in, and plugin roots. Contains canonical IDs, file paths, SHA-256 hashes, file sizes, headings, and duplicate candidate tracking.
* **`profiles.json`**: Pre-indexed metadata and section body text used by the retrieval engines.
* **`prompts_dev.jsonl`**: 20 development prompts without gold labels.
* **`labels_dev.jsonl`**: Proposed relevance annotations for the 20 development prompts.
* **`prompts_holdout.jsonl`**: 10 held-out evaluation prompts without gold labels.
* **`labels_holdout.jsonl`**: Proposed relevance annotations for the 10 held-out prompts (isolated from development tuning).
* **`dataset_review.md`**: Detailed review document with prompt provenance, technical requirements, and proposed labels for human approval.
* **`build_inventory.py`**: Standard-library Python script to discover and index skills.
* **`create_dataset.py`**: Benchmark dataset generator and stratification script.
* **`retrieval_benchmark.py`**: Standalone evaluation harness implementing 4 retrieval baselines (Exact Term Match, BM25 Metadata, BM25 Full Body, BM25 Full Body + Aliases).
* **`benchmark_results.json`**: Full raw evaluation metrics and per-prompt top-8 candidate logs.
* **`benchmark_report.md`**: Comprehensive synthesis of empirical results, failure modes, and architectural recommendations.

---

## 2. Reproducible Execution Commands

All commands run using Python 3.14 Standard Library with **zero external dependencies**:

### Re-run Skill Inventory Discovery:
```powershell
& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" "d:\Z_shared\Gravity needs\decide\commandment_phase1\build_inventory.py"
```

### Re-generate Benchmark Dataset & Review Document:
```powershell
& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" "d:\Z_shared\Gravity needs\decide\commandment_phase1\create_dataset.py"
```

### Execute Retrieval Benchmark & Evaluation:
```powershell
& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" "d:\Z_shared\Gravity needs\decide\commandment_phase1\retrieval_benchmark.py"
```

---

## 3. Supported Frontmatter Syntax & Limitations

The frontmatter parser in `build_inventory.py` uses a conservative Python standard-library implementation:
* **Supported:**
  * Top-level YAML delimiter `---` at file start.
  * Scalar key-value pairs (`key: value`).
  * Block scalar folded styles (`>`, `>-`, `|`, `|-`).
  * Single and double-quoted strings.
  * Multiline indented scalar continuations.
* **Limitations:**
  * Does not parse nested YAML mappings or inline lists (`[a, b]`).
  * Does not process YAML anchors (`&`, `*`) or custom type tags.

---

## 4. Evaluation Metrics Definitions

* **Recall@k (Required):** Fraction of mandatory required skills present in the top-$k$ retrieved candidates ($k \in \{3, 5, 8\}$).
* **Acceptable Recall@8:** Fraction of acceptable skills (required + valid alternatives) present in top 8.
* **Precision@k:** Fraction of the top-$k$ retrieved skills that are either required or acceptable.
* **MRR (Mean Reciprocal Rank):** $\frac{1}{\text{rank}}$ of the first required skill (or $0$ if not in top 8).
* **False Positive Rate:** Fraction of negative-control prompts (`no_skill_required == True`) whose highest candidate score meets or exceeds the decision threshold ($\tau = 10.0$).
