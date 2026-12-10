# Phase 1.2 Label Validation Report: The Commandment

**Target Directory:** `d:\Z_shared\Gravity needs\decide\commandment_phase1\`  
**Dataset Version:** `v1.0.0` (Frozen Label Freeze)  
**Timestamp:** 2026-10-25T00:44:00+05:30  
**Validation Outcome:** **ALL 10 VALIDATION GATES PASSED (100% SOUND)**

---

## 1. Executive Summary & Validation Status

This report certifies the final validation and freeze of the **Commandment Skill Retrieval Benchmark v1** dataset. The v1 labels represent a curated, rigorously audited evaluation set for Antigravity skill retrieval.

* **Development Set:** 20 prompts finalized in [`labels_dev_gold_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_dev_gold_v1.jsonl).
* **Held-Out Set:** 10 prompts finalized in [`labels_holdout_exploratory_v1.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_holdout_exploratory_v1.jsonl) (designated as **Exploratory / De-blinded**).
* **Historical Files:** All original benchmark artifacts ([`labels_dev.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_dev.jsonl), [`labels_holdout.jsonl`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/labels_holdout.jsonl), [`benchmark_results.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_results.json), [`benchmark_report.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/benchmark_report.md)) remain untouched on disk.
* **Manifest:** Complete provenance, file hashes, and limitation records generated in [`dataset_manifest_v1.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/dataset_manifest_v1.json).

---

## 2. Validation Gate Results (Criteria 1–10)

| Gate | Validation Rule | Verification Evidence | Status |
| :---: | :--- | :--- | :---: |
| **1** | **Exact Prompt Counts** | 20 dev prompts, 10 held-out prompts. No missing, extra, or unindexed prompts. | **PASS** |
| **2** | **Valid Requirement Class** | Exactly 1 of `REQUIRED_SKILL`, `NO_SKILL_NEEDED`, or `AMBIGUOUS_OR_UNCERTAIN` per prompt. | **PASS** |
| **3** | **Valid Case Type** | Every prompt assigned at least 1 secondary case type (`single_skill`, `multi_skill`, `no_skill`, `ambiguous_intent`, `capability_gap`, `context_dependent`, `hard_to_retrieve`, `duplicate_or_conflict`). | **PASS** |
| **4** | **100% Skill Resolution** | All 44 distinct referenced skills resolve to packages in `skill_inventory.json`. Zero orphaned references. | **PASS** |
| **5** | **Stable Package Disambiguation** | Duplicate packages (`contextguard`, `retrieving-developer-knowledge`) are mapped to canonical names, source categories, normalized paths, and SHA-256 hashes. Equivalence explicitly documented. | **PASS** |
| **6** | **Incompatibility Scope Separation** | No required skill appears as incompatible for the same task scope. `cookie-debugging` in `HOLD-06` is conceptual fallback in doc scope, but incompatible in live execution scope. | **PASS** |
| **7** | **Historical File Preservation** | SHA-256 hashes of original `labels_dev.jsonl`, `labels_holdout.jsonl`, and `benchmark_results.json` match byte-for-byte. | **PASS** |
| **8** | **Approved Packet Reproduction** | New v1 records faithfully reflect the reviewed decisions from `phase1_label_review.md`. | **PASS** |
| **9** | **Manifest Hash Verification** | SHA-256 hashes of all artifacts verified via automated script [`validate_v1_labels.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/validate_v1_labels.py). | **PASS** |
| **10** | **Integrity Declarations** | Negative-control limitation ($N \ge 29$), Method D invalidation, and held-out exploratory status recorded. | **PASS** |

---

## 3. Two-Tier Taxonomy & Schema Implementation

The dataset strictly enforces the two-tier categorization schema:

```json
{
  "id": "DEV-01",
  "requirement_class": "REQUIRED_SKILL",
  "case_type": "single_skill",
  "required_skills": ["google-cloud-recipe-auth"],
  "acceptable_skills": ["gcloud", "finding-google-skills"],
  "fallback_candidates": [],
  "known_negative_examples": ["chrome-devtools", "gsd-plan-phase"],
  "incompatibility_rules": [],
  "difficulty": "standard",
  "notes": "Authenticating a GCP service account to Cloud Storage requires Google Cloud recipe auth guidance.",
  "stable_target_packages": [ ... ]
}
```

### Requirement Class Distribution:
* **Development Split:**
  - `REQUIRED_SKILL`: 16 prompts (18 required skill annotations)
  - `NO_SKILL_NEEDED`: 2 prompts (`DEV-05`, `DEV-06`)
  - `AMBIGUOUS_OR_UNCERTAIN`: 2 prompts (`DEV-07`, `DEV-08`)
* **Held-Out Split (Exploratory):**
  - `REQUIRED_SKILL`: 6 prompts (8 required skill annotations)
  - `NO_SKILL_NEEDED`: 2 prompts (`HOLD-03`, `HOLD-04`)
  - `AMBIGUOUS_OR_UNCERTAIN`: 2 prompts (`HOLD-05`, `HOLD-06`)

---

## 4. Disambiguation of Duplicate Skill Packages

Two skills in `skill_inventory.json` exist under multiple package installations:

### 1. `retrieving-developer-knowledge` (Content-Identical Packages)
* **Package 1:** `plugin:google-cloud-developer`, path: `C:/Users/jithu/.gemini/config/plugins/google-cloud-developer/skills/retrieving-developer-knowledge/SKILL.md`
* **Package 2:** `plugin:google-developer-knowledge`, path: `C:/Users/jithu/.gemini/config/plugins/google-developer-knowledge/skills/retrieving-developer-knowledge/SKILL.md`
* **Content Equivalence:** Identical SHA-256 hash (`d76d050b26bc7d0ae48906be7c3905cfc4d4fa71661cbdf231fe2786aeb2fe18`).
* **Evaluation Rule:** Either package satisfies the retrieval requirement; both count as valid hits without double-counting.

### 2. `contextguard` (Content-Distinct Packages)
* **Package 1 (Global):** `global`, path: `C:/Users/jithu/.gemini/config/skills/contextguard/SKILL.md`, SHA-256 `efeed00b8b29216ae306a4439055848bb2bf6be3ec7b20e0ffb3390cbfbbcf38`. Standard monitoring interface.
* **Package 2 (Plugin):** `plugin:contextguard`, path: `C:/Users/jithu/.gemini/config/plugins/contextguard/skills/contextguard/SKILL.md`, SHA-256 `dbbe69eb27eeaf6ce12ea1bc8ee0851ec042e4bf1e779a9f24ba2211910a12e2`. Doodle-styled UI variation.
* **Content Distinction:** The prompt `DEV-14` asks to *"Monitor my token window and show my conversation peak usage history"*. Both packages implement `/contextguard status` and `/contextguard history`.
* **Evaluation Rule:** Both packages are listed in `stable_target_packages` as valid fulfilling packages.

---

## 5. Safari Cookie Capability-Gap Diagnostic (`HOLD-06`)

* **Prompt:** *"Users are getting logged out randomly whenever they navigate between subdomains on Safari browsers."*
* **Installed Inventory Reality:** Complete scan of all 97 installed skills confirmed **zero installed skills support Apple Safari live debugging**.
* **Capability Incompatibility Evidence:** [`cookie-debugging/SKILL.md`](file:///C:/Users/jithu/.gemini/config/plugins/chrome-devtools-plugin/skills/cookie-debugging/SKILL.md) specifies Chrome DevTools MCP tools (`list_network_requests`, `get_network_request`, `new_page`, `evaluate_script`) and connects only to Chromium browsers. It cannot attach to or inspect Apple Safari.
* **v1 Representation:**
  - `requirement_class`: `AMBIGUOUS_OR_UNCERTAIN`
  - `case_type`: `capability_gap`
  - `required_skills`: `[]` (Required recall = `N/A`)
  - `fallback_candidates`: `["cookie-debugging", "modern-web-guidance"]` (conceptual reference only)
  - `incompatibility_rules`:
    ```json
    {
      "skill": "cookie-debugging",
      "scope": "live_safari_inspection",
      "reason": "Requires Chrome DevTools MCP connection to a Chromium-based browser; cannot attach to or inspect Apple Safari.",
      "evidence": "cookie-debugging/SKILL.md lines 1-100 rely strictly on Chrome DevTools MCP tools."
    }
    ```
  - **Scoring Protocol:** Surfacing a conceptual fallback candidate is evaluated under a separate capability-gap diagnostic and **never** credited as a functional tool match.

---

## 6. Statistical Negative-Control Limitation

* **Observed Sample Size:** $N=2$ negative controls in Dev (`DEV-05`, `DEV-06`) and $N=2$ in Holdout (`HOLD-03`, `HOLD-04`).
* **Binomial Derivation:**
  To validate a false-positive rate $p \le 10\%$ with 95% confidence ($1 - \alpha = 0.95$):
  $$P(X = 0) = (1 - 0.10)^N \le 0.05 \implies N \ln(0.90) \le \ln(0.05) \implies N \ge \frac{-2.99573}{-0.10536} \approx 28.43 \implies N \ge 29$$
* **Statistical Conclusion:** With $0/2$ errors observed in the current splits, the upper 95% confidence bound is $(1 - 0.05^{1/2}) \approx 77.6\%$ error; pooling $0/4$ errors gives an upper bound of $(1 - 0.05^{1/4}) \approx 52.7\%$.
* **Official Stance:** Achieving a $\le 10\%$ false-positive rate is **unresolved and not statistically validated**. Prior to Phase 2 production router deployment, the negative control suite must be expanded to at least $N \ge 29$ representative non-skill queries.

---

## 7. Artifact Integrity & SHA-256 Ledger

| Artifact File | Role | Status | SHA-256 Hash |
| :--- | :--- | :--- | :--- |
| `skill_inventory.json` | Catalog Source | Source (Preserved) | `6722fedf3388695fe079d2ec5450bc9a168244ff86e30d98c769440e2a284107` |
| `profiles.json` | Profile Source | Source (Preserved) | `fd1001c1177741bc74e9bc61d3a38627ad03ce2b17c42645cac6fcd5ea198c1f` |
| `prompts_dev.jsonl` | Dev Prompts | Source (Preserved) | `73fd2c8d3e61c169c465812df5025123630fd5a22d9179923fa2c130ed2b3517` |
| `prompts_holdout.jsonl` | Holdout Prompts | Source (Preserved) | `7e8c1a037138e2f528d4964d58bd46012b93e1e64c8fdecce83c833da694acd4` |
| `labels_dev.jsonl` | Historical Dev Labels | Preserved Untouched | `3979c63233dc0cdaacc9b878b6af3af84dd96b6aca3f759a0bb987fb68e6c5d9` |
| `labels_holdout.jsonl` | Historical Holdout Labels | Preserved Untouched | `54cb6d18478ac275d304be7fb38786d3c6090b24dcda4805dda5413b690b8e28` |
| `benchmark_results.json` | Historical Benchmark Raw | Preserved Untouched | `92af86bf6a756f3c756b9ec91d2c033b55d5bc41ea5278d453d8a303a257e299` |
| `labels_dev_gold_v1.jsonl` | Frozen v1 Dev Labels | **Created & Frozen** | `c1a7f72cdd0ccbf16e8c7ec9ec95a50afd7b9cc0d519921b16b8ffd2198a2282` |
| `labels_holdout_exploratory_v1.jsonl` | Frozen v1 Holdout Labels | **Created & Frozen** | `6c9df2b07487bb5eafe4769644ea980f040480de74870b3e84e2a591ae19b79a` |
| `dataset_manifest_v1.json` | Dataset Provenance | **Created & Frozen** | *(Dynamic reference in directory)* |

---

## 8. Certification

All 30 benchmark labels have been validated against the installed skill packages, confirmed through code inspection, and stabilized with two-tier taxonomy metadata and stable package identifiers.

**Status: The v1 labels in `labels_dev_gold_v1.jsonl` and `labels_holdout_exploratory_v1.jsonl` are verified, sound, and ready for v1 evaluation.**
