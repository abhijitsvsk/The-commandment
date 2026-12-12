# ERTR MATHEMATICAL SPECIFICATION (REVISION 2)

**Scope:** Formal corrected equations, numerical precision boundaries, statistical estimator separation, budget/lock constraints, and balanced comparator proofs replacing flawed claims in Rev1 `ERTR_MATHEMATICAL_SPECIFICATION.md` (which remains preserved untouched).

---

## 1. Pre-Saturation `BM25F` & Precision Boundary (`ERTR-F08`, `bm25f_ref_rev2.py`)

### 1.1 Canonical Corpus Contract
- Input catalog $\mathcal{D}$ MUST contain $N \ge 1$ documents with non-empty, pairwise-distinct `doc_id` strings (`ValueError` on duplicate or empty IDs). Corpus deduplication is strictly upstream of scoring.
- Documents sort ascending by `doc_id` for total order invariance across input permutations.
- Fields $f \in \mathcal{F}$ require finite weights $w_f \ge 0$ and $b_f \in [0, 1]$. Empty fields ($\sum_{D} dl_f(D) = 0$) receive $\text{avgdl}_f = 1.0$; fields with $w_f = 0$ are excluded from global $df(t)$.

### 1.2 Formulation & Optional Scoped Negative Evidence
$$B_f(D) = (1 - b_f) + b_f \cdot \frac{dl_f(D)}{\text{avgdl}_f}, \qquad \widetilde{tf}(t, D) = \sum_{f \in \mathcal{F} : w_f > 0} \frac{w_f \cdot tf_f(t, D)}{B_f(D)},$$
$$S_{\text{pos}}(Q, D) = \sum_{t \in \text{uniq}(Q)} \ln\!\left(1 + \frac{N - df(t) + 0.5}{df(t) + 0.5}\right) \cdot \frac{\widetilde{tf}(t, D)\,(k_1 + 1)}{k_1 + \widetilde{tf}(t, D)}, \qquad S_{\text{BM25F}}(Q, D) = \max\!\left(0,\; S_{\text{pos}}(Q, D) - \alpha_{\text{neg}}\sum_{t \in \text{uniq}(Q) \cap \text{anti}(D)} \text{idf}(t)\right).$$

### 1.3 Quantization Contract (Explicit Precision Boundary)
- **`[MATHEMATICAL DEDUCTION]`** `BM25F` computation relies on **IEEE-754 64-bit floating-point** logarithms (`math.log`) and floating-point divisions (`tf / B_f`). It is **NOT** end-to-end exact rational arithmetic.
- Only **after** $S_{\text{BM25F}}$ evaluation is each document score quantized deterministically into non-negative integers $u(D) = \operatorname{round}(S_{\text{BM25F}} \times 10^4) \in \mathbb{Z}_{\ge 0}$, enabling exact integer tie-free arithmetic inside downstream fusion. Tie-break: `(-u(D), -anchor_hits(D), D.doc_id)`.

---

## 2. Zero-Floored Observed-Max Integer Fusion (`ERTR-F01`, `fusion_ref_rev2.py`)

### 2.1 Bruch et al. (`arXiv:2210.11934v2`) Normalization Clarification
- **Pure Theoretical Min-Max (`TMM`)** requires *both* fixed corpus-independent bounds $[m_j^{\text{theo}}, M_j^{\text{theo}}]$. For arbitrary-length BM25 queries, $m_j^{\text{theo}} = 0$ holds strictly, while $M_j^{\text{theo}} = +\infty$.
- **What `DRR B2-A` & Rev2 Compute:** **Zero-Floored Observed-Max Convex Combination** ($\tilde{u}_j(d) = u_j(d) / M_j$ where $M_j = \max_d u_j(d) > 0$), avoiding both `MM`'s minimum clipping to `0` and `Z-score`'s `sigma=0` singleton collapse while preserving existing `DRR B2-A` behavior untouched.

### 2.2 Active-Channel Weight Normalization & Within-Query Invariance Proof
Let $W_{\text{active}}(q) = \sum_{j : M_j > 0} w_j$. For common weight denominator $L = \operatorname{lcm}_j b_j$, $M'_j = \max(M_j, 1)$, and $c_j = a_j (L / b_j) \prod_{k \ne j} M'_k$ when $M_j > 0$ (else $0$):
$$N_{\text{int}}(d) = \sum_{j=1}^C c_j u_j(d) \in \mathbb{Z}_{\ge 0}, \qquad S_{\text{norm}}(d) = \frac{N_{\text{int}}(d)}{L \cdot \left(\prod_k M'_k\right) \cdot W_{\text{active}}(q)} \in [0, 1] \cap \mathbb{Q}.$$
**Theorem (Within-Query Rank Invariance):** For any fixed query $q$ with $W_{\text{active}}(q) > 0$, replacing static $W_{\text{all}} = \sum_{j=1}^C w_j$ by $W_{\text{active}}(q)$ multiplies every candidate score $S_{\text{norm}}(d)$ by the strictly positive query constant $W_{\text{all}} / W_{\text{active}}(q) > 0$. Because sort ordering depends strictly on `(sid not in rule_set, -N_int(d), primary_rank(d), d)`—where $N_{\text{int}}(d)$ does not use $W_{\text{active}}(q)$—**100% of within-query rankings and tie-breaks are invariant**, while cross-query calibrated scores no longer attenuate (`0.5` -> `1.0`) when sparse channels emit zero hits.

---

## 3. Five Separated Statistical Estimators & Scope Limits (`ERTR-F02`, `calibration_ref_rev2.py`)

For prompt sets $\mathcal{N}$ (Negative), $\mathcal{G}$ (Capability Gap), $\mathcal{R}$ (Required), fixed candidate predicate $\hat{a}(q) \in \{0, 1\}$, and frozen baseline predicate $a_0(q) \in \{0, 1\}$:

1. **Canonical Negative FPR:** $\widehat{\text{FPR}}_{\text{neg}} = \frac{|\{q \in \mathcal{N} : \hat{a}(q) = 1\}|}{|\mathcal{N}|}$.
2. **Canonical CapGap Injection Rate:** $\widehat{\text{Gap}} = \frac{|\{q \in \mathcal{G} : \hat{a}(q) = 1\}|}{|\mathcal{G}|}$.
3. **Selective Risk Conditional on Acceptance:** $\widehat{R}_{\text{sel}} = \frac{\sum_{q:\hat{a}(q)=1} \ell(q)}{\max(1,\; |\{q : \hat{a}(q)=1\}|)}$ (undefined when zero prompts accepted; **NOT** interchangeable with Negative FPR).
4. **Valid-Request Recovery (`R_closed = {q in R : a_0(q) = 0}`):** $\widehat{\text{Rec}}_{\text{gain}} = \frac{|\{q \in \mathcal{R}_{\text{closed}} : \hat{a}(q) = 1 \wedge \text{hit}(q)\}|}{|\mathcal{R}_{\text{closed}}|}$.
5. **Incremental False Activation (`F_closed = {q in N U G : a_0(q) = 0}`):** $\Delta\widehat{\text{FA}}^+ = \frac{|\{q \in \mathcal{F}_{\text{closed}} : \hat{a}(q) = 1\}|}{|\mathcal{F}_{\text{closed}}|}$.

### Exact Binomial Validity & Sample-Size Feasibility (`alpha = 0.05`)
- **Non-Applicability of Naive Clopper–Pearson:** Exact binomial upper bound $u(e, n, \alpha)$ holds **only** for $n$ independent Bernoulli draws evaluated under **one fixed parameter configuration**. Applying prompt-level CP across `k`-cloned scenario clusters (verified synthetically: 30 clusters × 4 -> `< 90%` coverage vs `95%` nominal) or across pooled out-of-fold CV predictions invalidates the i.i.d. single-classifier assumption.
- **Sample-Size Limits (`[VERIFIED FACT]`):**
  - $N=50$ clean CapGap (`0/50`): `UCB(0.05) = 0.058155` (`> 5%`; requires `N >= 59` to reach `<= 5%` even with `0` errors).
  - $N=120$ negatives (`m=1` held-out check): `0/120 -> 0.024655`, `1/120 -> 0.038921`, `2/120 -> 0.051534` (`> 5%`).
  - Under `m = 20` Bonferroni threshold sweep (`alpha/20 = 0.0025`): `0/120 -> 0.048703`, `1/120 -> 0.066413 > 5%`.

---

## 4. Exact Quantized Activation Contract (`ERTR-F03`, `selective_gate_ref_rev2.py`)

Split signals explicitly into **Query-Level** ($H_{\text{excl}}$, $R_{\text{rule}}$, $\Delta_{\text{meta}, 1-2}$, $\Delta_{\text{full}, 1-2}$) and **Candidate-Conditioned** ($s_{m,1}$, $s_{f,1}$, $d_{m,1}$, $d_{f,1}$, $I_{\text{spec}}$, $I_{\text{all}}$).
Define exact integer quantized effective confidence $u_\kappa(q) \in \{0, \dots, 10^4\}$:
1. If $H_{\text{excl}}$ (`EXTERNAL_PROVIDER_EXCLUDED`) -> $u_\kappa(q) = 0$, $\text{activate} = \text{False}$.
2. Else if $R_{\text{rule}}$ (`RULE`) -> $u_\kappa(q) = 10^4$, $\text{activate} = \text{True}$.
3. Else compute raw clamped score $\tilde{\kappa}_0(q) \in [0, 1]$ and specificity $\text{spec} = I_{\text{spec}} / \max(I_{\text{all}}, 10^{-9})$. If $\text{spec} + 10^{-12} < s_{\min}$ or no valid top-1 candidate exists -> set **$u_\kappa(q) = 0$, $\text{activate} = \text{False}$**. Otherwise $u_\kappa(q) = \operatorname{round}(\tilde{\kappa}_0(q) \times 10^4)$ and $\text{activate}(q) \iff u_\kappa(q) \ge \tau_{\text{units}}$.

Eliminates `kappa = 1.0, activate = False` contract breakdown unconditionally and enforces exact sweep-to-runtime boundary identity across all three hypotheses (`INCREMENTAL_RECOVERY`, `VETO_FILTER`, `FULL_REPLACEMENT`).

---

## 5. Strict Budgeted, Rule-Locked `xQuAD` & Approximation Scope (`ERTR-F04`, `ERTR-F05`)

Given mandatory locked subset $S_0 \subseteq \mathcal{C}$ (deduplicated, ordered `(-base_rel, doc_id)`), cardinality cap $K_{\max} \ge 0$, and token budget $B_{\text{tok}} \in \mathbb{Z}_{\ge 0} \cup \{\infty\}$:
- **Feasibility Conditions:** Raise `InfeasibleSelectionError` if $|S_0| > K_{\max}$ or $\sum_{d\in S_0} \text{cost}(d) > B_{\text{tok}}$.
- **Budget Enforcement Across ALL Paths:** Every non-locked candidate—including the first optional selection AND the $M = 0$ no-aspect fallback—is admitted iff `used_tokens + cost(d) <= B_tok`.
- **Approximation Guarantees Boundary:**
  - **Cardinality-Constrained ($B_{\text{tok}} = \infty$, `min_gain = 0`):** The contracted marginal set objective $f_{S_0}(A) = (1-\lambda)\sum_{d\in A}\text{rel}(d) + \lambda\sum_a w_a \prod_{s\in S_0}(1-P(s|a))\left(1 - \prod_{d\in A}(1-P(d|a))\right)$ remains **monotone submodular** over $A \subseteq \mathcal{C}\setminus S_0$, preserving Nemhauser–Wolsey **$(1 - 1/e) \approx 0.632$ optimality** over the remaining $K_{\max} - |S_0|$ slots.
  - **Knapsack Token-Budgeted ($B_{\text{tok}} < \infty$, heterogeneous `cost(d)`):** Unweighted greedy step selection **DOES NOT** retain the $(1 - 1/e)$ worst-case guarantee (proven explicitly in `test_knapsack_counterexample_where_unweighted_greedy_suboptimal`, where a `60`-token heavy item blocks two `50`-token items totaling higher joint objective under `B_tok = 100`).
