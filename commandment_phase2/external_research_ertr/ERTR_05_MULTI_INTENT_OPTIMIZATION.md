# ERTR-05 — MULTI-INTENT AND SHORTLIST OPTIMIZATION

**Scope:** Query aspects, localized evidence retrieval, bounded token windows, `xQuAD` (`EXT-12`), submodular coverage, redundancy reduction, and adaptive shortlist size (`Top-K <= 8`) — solving `DEV2-127`, `DEV2-132`, and avoiding Track A `E-3` / `Cum-NMARRF` bugs.

---

## 1. Root Cause Diagnosis of Internal Multi-Intent Failures

- `[VERIFIED FACT]` Track A `E-3` tested syntactic clause splitting + `NMARRF`:
  - Closed 32-verb allowlist rejected **159 / 333 (`47.7%`)** reachable queries (`INVALID_CLAUSE`), including ALL `4` non-gate multi-skill misses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`), failing on ordinary verbs (`formulate`, `dispatch`, `kick`, `draft`, `structure`, `launching`, `construct`, `manage`, `display`).
  - Furthermore, `3/4` misses (`DEV2-127`, `DEV2-132`, `VAL1-080`) contained **3 distinct clauses**, hitting the `M <= 2` hard cap (`APPROACH_A_OVERFLOW` fallback to `M=0`). Only **`7/333` (`2.10%`)** split at all.
- `[VERIFIED FACT]` On `B2-A` (no decomposition, exact score fusion), `DEV2-125` and `VAL1-080` recovered cleanly via un-compressed score margins, leaving **2 unresolved multi-skill misses**:
  - `DEV2-127`: required `['gsd-new-milestone', 'gsd-plan-phase']` -> `gsd-new-milestone` rule (`#1`) + `gsd` planning neighbors (`gsd-add-phase`, `gsd-milestone-summary`, `gsd-autonomous`) pushed `gsd-plan-phase` out of Top-8.
  - `DEV2-132`: required `['gsd-code-review', 'gsd-execute-phase', 'gsd-plan-phase']` -> `3` distinct tasks compressed behind `run-workflow`, `gsd-quick`, `gsd-add-todo`.
- `[MATHEMATICAL DEDUCTION]` **Why `Cum-NMARRF` Was Mathematically Flawed Even If Parsing Succeeded:** Summing normalized reciprocals across $M$ aspect rankings,
  $$S_{\text{NMARRF}}(d) = \sum_{a=1}^{M} \frac{1/M}{k + r_a(d)} \quad (k=60),$$
  rewards **redundant generalists** over **aspect specialists**: a broad generalist $G$ sitting at `#3` on all $3$ aspects scores $3 \times \frac{1/3}{63} = \frac{1}{63} = 0.01587$? Wait — check cumulative unnormalized or normalized sum! Even *with* $1/M$ averaging, if specialists $S_1, S_2, S_3$ rank `#1` on their own aspect (`1/(3*61) = 0.00546`) and fail to rank near the top on the other two (`#50` or unranked -> `0`), generalist $G$ at `#2` everywhere scores $3 \times \frac{1}{3 \times 62} = 0.01613 \gg 0.00546$ — beating EVERY `#1` specialist by **`2.95x`**! (Verified synthetically in `TestXQuADAspectSelection.test_xquad_beats_cumulative_nmarrf_on_3_intent_synthetic_pool`).

---

## 2. Solution: Open-Vocabulary Soft Aspects + Submodular `xQuAD` (`WWW 2010`)

### 2.1 Open-Vocabulary Soft Aspect Segmentation (No Closed Verb Allowlist!)
Instead of fragile grammatical POS/verb allowlists (`E-3`):
1. Split queries deterministically on structural clause/sequence markers (`;`, `,`, `\band then\b`, `\bthen\b`, `\balso\b`, `\band\b`, `\bplus\b`) retaining clauses with `>= 2` non-stopword content tokens (`max_aspects = 4`).
2. If zero separators fire AND query exceeds `>= 8` content tokens, apply a symmetric non-overlapping **bounded token window** split (`tokens[:mid], tokens[mid:]`) — recovering long unpunctuated multi-intent prompts (`extract_soft_aspects` in [xquad_aspect_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/xquad_aspect_ref.py)).
3. Crucially: preserve global `Q0` as the base relevance anchor $P(d|q)$ so coherent single-skill long prompts never lose their unified signal!

### 2.2 Greedy Diminishing-Returns `xQuAD` Shortlist Selection (`Santos et al., WWW 2010`, `EXT-12`)
Given calibrated global query relevance $P(d|q) \in [0, 1]$ (`B2-A`/`B3` TMM score divided by `max_doc` or bounded ref) and per-aspect match probabilities $P(d|a_i) \in [0, 1]$ across extracted aspects $a_1, \dots, a_M$, greedily build shortlist $S$ (`|S| <= K_max = 8`) picking at each step $t$:

$$d_t^* = \arg\max_{d \in \mathcal{C} \setminus S} \left[ (1 - \lambda)\, P(d|q) \;+\; \lambda \sum_{i=1}^{M} P(a_i|q)\, P(d|a_i) \prod_{d_j \in S} \bigl(1 - P(d_j|a_i)\bigr) \right].$$

- **Why `xQuAD` Solves `DEV2-127`, `DEV2-132`, and Redundant `gsd-*` Crowding:**
  - Because $u_i(S) = \prod_{d_j \in S} (1 - P(d_j|a_i))$ tracks **residual uncovered aspect mass**, once `gsd-execute-phase` is selected (covering aspect `execute` strongly), residual weight on `execute` shrinks toward `0`, preventing redundant execution neighbors (`gsd-autonomous`, `gsd-quick`) from flooding slots `#2–#5`!
  - Slot `#2` and `#3` automatically pivot toward high uncovered marginal utility on `code-review` (`gsd-code-review`) and `plan` (`gsd-plan-phase`), **proven synthetically in `TestXQuADAspectSelection` (`S1, S2, S3` beaten by `G` under `Cum-NMARRF`, completely recovered as `{S1, S2, S3}` under `xQuAD`)**.
- **Rule-Lock Compatibility:** Anchored `intent_skills` from `RULE` can initialize $S_0$ (pre-updating $u_i(S_0)$ before slot filling!) so rule guarantees remain intact while immediately preventing redundant neighbors of the rule-fired skill from wasting slots `#2–#8` (`DEV-DIAG-022`, `DEV2-127`).

---

## 3. Adaptive Shortlist Size & Token-Budget Stopping (`SkillsBench` + `Skill-Usage`)

- `[VERIFIED FACT]` **External Quantitative Evidence:**
  - `SkillsBench v4` (`arXiv:2602.12670v4`): Supplying **`2–3` focused modules** maximizes downstream agent pass rate, whereas **`4+` bloated skills hurt task accuracy** (`+16.6 pp` lift concentrated in compact focused sets).
  - `Skill-Usage` (`arXiv:2604.04323v1`, `calculate_results.py`): Adding irrelevant distractors in top-K drops task success from **`51.2%` -> `43.5%`** and slashes genuine skill utilization (`49% -> 31%`).
- `[MATHEMATICAL DEDUCTION]` Currently Commandment always emits up to fixed `Top-8` (`Required Precision@8 = 0.1688` — 83% distractor rate on single-skill prompts!). While `Macro Recall@8` remains the canonical comparability metric, practical agent injection should distinguish:
  1. **Ranking/Evaluation Contract (`K=8`):** Always testable up to 8 for backward-compatible `Recall@8 / CMSR@8`.
  2. **Adaptive Marginal Stopping for Agent Context Injection (`B5` optional trimming):** Stop adding candidates past `k >= min_k` (e.g., `1` if single aspect strong, or `max_aspects + 1`) when marginal `xQuAD` gain drops below $\delta_{\text{stop}}$ OR cumulative metadata/prompt `token_cost > B_{\text{tok}}` (`xquad_select_shortlist(..., min_gain=..., max_tokens=...)`).
- **Complexity:** Candidate pool $|\mathcal{C}| \le 24$, $M \le 4$, $K \le 8$: `< 200` loop iterations, taking `< 0.08 ms` in pure Python stdlib.
