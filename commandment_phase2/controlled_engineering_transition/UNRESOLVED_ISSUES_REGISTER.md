# UNRESOLVED ISSUES & DEFERRED RESEARCH LIMITATIONS REGISTER

**Policy:** External literature review and broad research-reference cycles are **frozen**. The deferred items below are formally logged for their respective future `R4` / `R6` experimental stages **without** launching additional corrective research cycles now.

---

## 1. Deferred Research Limitations (Assigned to `R4` / `R6` Experimental Stages)

| ID | Recorded Technical Limitation | Deferred Target Stage | Notes |
|---|---|---|---|
| **DEF-R-01** | **Candidate-Conditioned Gate Rule-Active Target Selection (`candidate_gate_closure.py`):** Rule-active branch currently returns `candidates[0].doc_id` rather than an explicit rule-matched target skill ID. | **`R6`** (`Independent Activation`) | Does not affect `R1`/`R2` (which keep frozen raw-`Q0` rule targets). |
| **DEF-R-02** | **Metadata-Only Activation at Confidence `0.74` Under `tau = 0.72`:** High metadata-only score + clear winner margin can yield `0.48*1.25 + 0.14 = 0.74 >= 0.72` without `full_score > 0`. | **`R6`** (`Threshold & Eligibility Study`) | Belongs directly to `R6` cross-channel necessity vs sufficiency ablation. |
| **DEF-R-03** | **Quadratic Candidate-Margin Calculation (`O(|C|^2)`):** Per-candidate runner-up margin scans `max_{d' != d}` across candidate records cleanly for `|C| <= 100` but scales quadratically without maintaining top-2 globals `(top1, top2)`. | **`R6`** (Latency / Complexity tuning) | Trivial optimization via top-2 tracking when `R6` is tested. |
| **DEF-R-04** | **LER Negation Scope Failures on Mixed Positive/Negative Requests:** Heuristic English clause/conjunction rules can misclassify complex nested scopes (`"do not ... unless ..."`, long-distance conjunctions). | **`R4`** (`Localized Evidence`) | Mitigated via `ambiguous_negation` + preserved `raw_query_tokens`; deferred to `R4`. |
| **DEF-R-05** | **Vocabulary Coverage vs Positional Coverage in Bounded Windows:** `_cover_all_tokens_bounded_windows` checks set vocabulary membership `set(tokens) <= {covered}` rather than ordinal positional contiguity across repeated identical tokens. | **`R4`** (`Localized Evidence`) | Positional span indices should be checked during `R4` validation. |
| **DEF-R-06** | **Remaining `R6` Statistical Qualification Assumptions:** Single primary-prompt representative selection per correlated scenario cluster (`ERTR-F02` / `R6`), `N=50` CapGap 95% Clopper–Pearson bound (`5.82%`), and out-of-sample split power limits. | **`R6`** (`Qualification Design`) | Explicitly outside current `R1`/`R2` transition. |

---

## 2. Unapproved Governance & Methodological Proposals (Open for Human Decision)

1. **`D-DEV-PREFLIGHT-01` (Workstream A Integration):** External human governance bundle, single-use execution permission atomic ledger, and out-of-band custody of HMAC/pinned SHA-256 trust records remain unapproved operational requirements outside Python code.
2. **`FDEV-R2-02` (Complete 4-File Historical Screening or External Human Waiver):** Proposed seal policy replacing `executed: false` skips remains unapproved until explicit human enactment.
3. **`Rev2-A1..A5` & `D-DEV-CLARIFY-01`:** Proposed dataset amendments remain strictly unapproved; zero real prompts/labels exist.
4. **Canonical `97 -> 95` Catalog Behavior in `R1`:** Note that resolving duplicate IDs (`contextguard`, `retrieving-developer-knowledge`) shifts `df` and drops the last-wins overwrite shortcut in `drr_fusion.py`; empirical magnitude must await authorized `TRACK_B_DEV_V1` evaluation (`R1` vs `B2-A`).
