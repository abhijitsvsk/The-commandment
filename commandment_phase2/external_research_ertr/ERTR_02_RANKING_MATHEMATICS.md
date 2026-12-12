# ERTR-02 — MATHEMATICAL RANKING AND FUSION

**Scope:** Theoretical and empirical comparison of `BM25F`, Reciprocal Rank Fusion (`RRF`), weighted score fusion (`CC`), Min-Max (`MM`), Theoretical Min-Max (`TMM`), Z-score normalization, parameter sensitivity, tie-breaking, and direct comparison against Commandment `DRR B2-A`.

---

## 1. Theoretical Comparison: Why `B2-A` Strictly Outperformed `B0` (RRF)

- `[VERIFIED FACT]` On the `N=370` historical regression (`DRR_HISTORICAL_REGRESSION_REPORT.md`), changing **only** the fusion operator from `B0` (`rrf_fusion_v4`, `k=60`, weights `(1.0, 0.8, 1.2)`) to `B2-A` (`score_aware_fusion`, weights `(1, 4/5, 6/5)`) improved:
  - Macro Recall@8: `96.1039% -> 96.6450%` (`+0.5411 pp`)
  - Multi-Skill Recall: `94.3396% -> 95.9119%` (`+1.5723 pp`)
  - CMSR@8: `90.5660% -> 94.3396%` (`+3.7736 pp`)
  - GSD Recall@8: `81.4815% -> 87.0370%` (`+5.5556 pp`)
  - Zero regressions across all 370 prompts; P95 latency dropped from `7.7268 ms` to `3.1305 ms`.

### 1.1 Exact Mathematical Isomorphism Between `B2-A` and TMM Convex Combination
- `[MATHEMATICAL DEDUCTION]` **Cormack et al. (`SIGIR 2009`, `EXT-14`)** introduced RRF:
  $$\text{RRF}(d) = \sum_{j=1}^{C} \frac{w_j}{k + r_j(d)}, \quad k = 60.$$
  RRF discards all cardinal magnitude ratios: if document $A$ scores `24.0` and runner-up $B$ scores `6.0` on channel 0 (`4x` gap), RRF maps them to `1/61 = 0.01639` vs `1/62 = 0.01613` — losing 98% of the margin (`0.00026`). A tiny tie on two weaker channels (`1/61 + 1/61` vs `1/62 + 1/62`) easily overrides a `4x` lexical match (verified synthetically in [fusion_ref.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/fusion_ref.py) and `TestFusionComparators.test_tmm_preserves_magnitude_where_rrf_compresses`).
- `[MATHEMATICAL DEDUCTION]` **Bruch, Gai, & Ingber (`ACM TOIS 2023`, `arXiv:2210.11934v2`, `EXT-08`)** prove that Convex Combination (`CC`) outperforms RRF whenever score distributions encode real relevance density, *provided normalization is theoretically anchored*. Inspecting [drr_fusion.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_fusion.py#L161-L253) (`L177-L226`):
  - `to_exact_units(c["score"])` converts rounded 4-decimal BM25 scores into non-negative integers $u_j(d) = \text{round}(s_j(d) \times 10^4)$.
  - Taking theoretical minimum $m_j^{\text{theo}} = 0$ (exact BM25 lower bound) and observed positive channel maximum $M_j = \max_d u_j(d)$, `B2-A` computes:
    $$S_{\text{B2-A}}(d) = \frac{1 \cdot \frac{u_0(d)}{M'_0} + \frac{4}{5}\frac{u_1(d)}{M'_1} + \frac{6}{5}\frac{u_2(d)}{M'_2}}{3} = \frac{5 M'_1 M'_2 u_0(d) + 4 M'_0 M'_2 u_1(d) + 6 M'_0 M'_1 u_2(d)}{15 M'_0 M'_1 M'_2}$$
    when all three channels have hits (and setting $p_j = 0$ when $M_j = 0$).
  - **Result:** `B2-A` IS mathematically **Theoretical Min-Max Convex Combination (`TMM-CC`) with $m^{\text{theo}} = 0$** implemented in **exact common-denominator integer arithmetic**!

### 1.2 Why `B2-A` Avoids Observed Min-Max (`MM`) and `Z-score` Degeneracies
- `[MATHEMATICAL DEDUCTION]` Under **Observed Min-Max (`MM`)**: $\tilde{s}(d) = (s(d) - s_{\min}^+) / (s_{\max} - s_{\min}^+)$. Two severe pathologies occur on sparse Commandment queries:
  1. **Singleton/Constant Collapse:** If only $1$ or $2$ tied documents match a channel (`span = 0`), $\tilde{s}$ is undefined ($0/0$). Clamping to `1.0` gives a weak singleton full credit; clamping to `0.0` erases it.
  2. **Boundary Floor Erasure:** As verified in `TestFusionComparators.test_mm_vs_tmm_outlier_sensitivity`, a document scoring `9.9` (just behind `10.0` outlier `20.0`) gets mapped to `0.000` credit on that channel solely because it happened to be the lowest positive hit in Top-K!
- `[MATHEMATICAL DEDUCTION]` Under **Z-Score Normalization**: $\tilde{s}(d) = (s(d) - \mu_j)/\sigma_j$.
  1. Fails whenever `< 2` distinct scores exist (`sigma_j = 0`, verified in `test_zscore_singleton_degeneracy_vs_tmm`).
  2. Unbounded across channels and flips sign (positive tail matches with $s < \mu_j$ become negative, penalizing hits below unweighted un-matched docs unless re-shifted!).
- **Conclusion:** `B2-A`'s `m_theo = 0` TMM integer formulation (`drr_fusion.py L206-L225`) is theoretically superior to RRF, MM, and Z-score for non-negative sparse BM25 scores (`ADOPT` existing core `B2-A` fusion math!).

---

## 2. Subtlety Audit Inside `B2-A` (`drr_fusion.py` Inspection)

Three important mathematical nuances were verified in [drr_fusion.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_fusion.py#L182-L246):

1. **`[VERIFIED FACT]` Lexicographic Rule Partition (`L221`):** `order = sorted(..., key=lambda sid: (sid not in rules_set, -N_int, ranks_m.get(sid, 999999), sid))`. Rule-matched IDs (`intent_skills`) sort strictly BEFORE all non-rule IDs, sorted internally by `-N_int`. This explains why in `DEV-DIAG-022`, `gsd-execute-phase` (`rule` hit, $S \approx 0.4002$) stayed `#1` ahead of `gsd-milestone-summary` (non-rule hit, $S \approx 0.4617$). Removing this partition blindly could destabilize rule priority; keeping explicit rule-priority slots (`rule` first) is mathematically clean and safe.
2. **`[MATHEMATICAL DEDUCTION]` Denominator Normalization Edge Case when a Channel is Empty ($M_j = 0$):** Notice `L216` divides diagnostic `top8_exact_scores` by fixed `3` (`15 = 3 * 5`) even if `mx2 == 0` (`name` channel had no hits). While ordering `-N_int` is invariant to any positive scalar denominator, comparing fused rational score $S(d)$ *across queries* for gating/calibration requires dividing by the **active weight sum** $\sum_{j : M_j > 0} w_j$ rather than static `3`! Otherwise, missing `name` hits artificially compress all fused scores by `1.8 / 3.0 = 0.60x`.
3. **`[MATHEMATICAL DEDUCTION]` Post-Saturation Independent Channel Sum (`3x` Saturation Bug):** Currently `B2-A` computes 3 **separate** BM25 engines (`meta`, `full`, `name`) and sums their saturated scores afterward:
   $$\text{score}_{\text{linear}}(Q,D) = \sum_{j \in \{m,f,n\}} w_j \sum_{t \in Q} \text{idf}_j(t) \frac{tf_j(t)(k_1+1)}{tf_j(t) + k_1 \cdot \text{norm}_j(D)}.$$
   As **Robertson, Zaragoza, & Taylor (`CIKM 2004`, `EXT-13`)** proved, post-saturation linear combination allows a single repeated/shared keyword appearing in `name` + `meta` + `full` (like `"deploy"` in `test_pre_saturation_bounds_repetition_vs_linear_sum`, or `"gsd-phase"` appearing in `name`, `meta`, and `full`) to collect **up to $3\times$ full BM25 saturation credit** on one query token, overriding documents that match two distinct query terms!

---

## 3. Adapting BM25F (`CIKM 2004`) for Exact Integer Fusion (`B3` Candidate)

- `[MATHEMATICAL DEDUCTION]` **BM25F Pre-Saturation Formulation:**
  Compute length-normalized weighted pseudo-term-frequency BEFORE non-linear saturation:
  $$\widetilde{tf}(t, D) = \sum_{f \in \mathcal{F}} \frac{w_f \cdot tf_f(t, D)}{(1 - b_f) + b_f \cdot \frac{dl_f(D)}{\text{avgdl}_f}},$$
  $$\text{BM25F}(Q, D) = \sum_{t \in Q} \text{idf}_{\text{global}}(t) \cdot \frac{\widetilde{tf}(t, D) \cdot (k_1 + 1)}{k_1 + \widetilde{tf}(t, D)}.$$
- **Why this directly helps Commandment (`Track B` `B3`):**
  1. **Eliminates Triple-Counting on `name`/`meta`/`full` overlaps** (`DEV2-127`, `DEV2-132`): A generic shared token across fields hits diminishing returns on a single TF curve, freeing Top-8 room for multi-term distinct skill matches.
  2. **Per-Field Length Damping ($b_f$):** Setting low $b_{\text{body}} \in [0.15, 0.35]$ and higher $b_{\text{name}} \approx 0.50$, $b_{\text{meta}} \approx 0.55$ isolates `SKILL.md` body variance (`avgdl` shift in `E-1`!) without cross-contaminating name/core-meta normalization (`TestBM25FReference.test_unrelated_field_avgdl_isolation`, verified drift `< 0.25` vs large single-field drift).
  3. **Seamless Exact TMM Integration:** Quantizing `BM25F` into `round(score * 10000)` integers (`score_units`) preserves 100% deterministic integer sorting and can even be fused with exact rule signals via `tmm_exact_integer_fuse` (`fusion_ref.py L56`).
  4. **Latency & Complexity:** Verified `O(|Q| · N · |F|)` in Python 3.13.5 stdlib at **`P95 = 1.599 ms`** (end-to-end with fusion + gating + xQuAD).

---

## 4. Sensitivity & Remaining Limitation Check

- **Rank Tie-Breaking Contract:** Preserved identically: `(sid not in rules_set, -N_int, -anchor_hits / primary_rank, sid)` guaranteeing total permutation invariance regardless of caller document ordering (`test_unrelated_field_avgdl_isolation`).
- **Residual Gap Not Solved by Ranking Alone:** Even perfect `BM25F + TMM` scores one global vector per query $Q_0$. On 3-intent queries (`DEV2-127`, `DEV2-132`), global additive scoring still lacks diminishing-returns diversity across intents unless paired with `ERTR-05` set selection (`xQuAD`).
