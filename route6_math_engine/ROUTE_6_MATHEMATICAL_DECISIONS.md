# Route 6.1 Mathematical Decisions & Architectural Record

**Document Version:** 1.1.0  
**Phase:** Route 6.1 Milestone 1 (Controlled Mathematical Engine Implementation and Validation)  
**Date:** 2026-11-21  
**Status:** APPROVED FOR MILESTONE 1  
**Target System:** The Commandment Skill Router (Google Antigravity)  
**Implementation Package:** [`route6_math_engine/`](file:///D:/Z_shared/Gravity%20needs/decide/route6_math_engine/)  

---

## 1. Architectural Decisions Summary

| Decision ID | Area | Status | Mathematical Substance |
|:---:|:---|:---:|:---|
| **DEC-R6-01** | Prior & Background Separation | **ADOPTED** | Strictly separate card-smoothing prior $R(g)$ from negative presence probability $b_{0,g}(L)$. |
| **DEC-R6-02** | Objective Formulation | **ADOPTED** | Bernoulli presence composite log-likelihood ratio with linear absent penalty. |
| **DEC-R6-03** | Parameter Bound Policy | **ADOPTED** | Replace $|X|$ with documented constant bound $\kappa_{\max} = 50.0$ and detect saturation. |
| **DEC-R6-04** | Optimization Algorithm | **ADOPTED** | Coordinate Descent as canonical baseline with in-place intensity maintenance. |
| **DEC-R6-05** | Rank-Dependent Thresholds | **ADOPTED** | Enforce $\lambda_{\text{add}} < \lambda_1$ due to first-selection evidence absorption. |
| **DEC-R6-06** | Companion Recovery Policy | **RESTORED DEFAULT** | Default companion admission restored to $\Delta(B \mid S) > 0$ and $Support(B) \ge 2$. $Support(B) \ge 1$ retained as ablation alternative. |
| **DEC-R6-07** | Field Weighting & Authorship | **ADOPTED** | Versioned positive field weights (`name`: 4.0, `alias`: 3.0, `capability`: 2.0, `description`: 1.0; v1.0.0). |
| **DEC-R6-08** | Full-Rank & Collinearity Detection | **ADOPTED** | Detect linear dependencies via deterministic matrix rank check $\text{rank}(A) < K$ and pairwise cosine similarity. Handle attribution non-identifiability safely. |
| **DEC-R6-09** | Cancellation-Free Support | **ADOPTED** | Compute $\nu_{\text{without}} = \nu_{0,g} + \sum_{c \neq s} \kappa_c Q_c(g)$ to eliminate subtraction cancellation and underflow crash on tiny $\nu_0$. |
| **DEC-R6-10** | Budget Semantics & State Hash | **ADOPTED** | Complete-round budget checks and bitwise-deterministic canonical JSON serialization with SHA256 integrity verification. |
| **DEC-R6-11** | Performance Scope Delineation | **ADOPTED** | Strictly separate isolated math-engine benchmark results from the complete end-to-end PreInvocation path (which includes NL evidence extraction). |

---

## 2. Itemized Decisions & Formulations

### 2.1 DEC-R6-01: Separation of Background Probability $b_{0,g}(L)$ and Card Smoothing $R(g)$
- **Problem in Previous Specification:** The Route 6.0 proposal used the same probability distribution for smoothing skill cards and evaluating negative-prompt presence probability.
- **Why It Was Mathematically Flawed:**
  - Card smoothing $R(g)$ is an authored prior over canonical skill categories: $\sum_{g \in V} R(g) = 1$.
  - Negative prompt presence $b_{0,g}(L) = P(x_g = 1 \mid L, \text{neg})$ is a marginal event probability for each group independently. Its sum across $V$ can exceed $1.0$ (prompts frequently contain multiple common words). Conflating them falsely assumed that groups are mutually exclusive token slots.
- **Equation Changed:**
  - Decoupled into two separate quantities:
    1. $R(g) = \frac{1}{|V|}$ (or training-fold catalog term frequency).
    2. $b_{0,g}(L) = \frac{c_{g, j} + \alpha}{n_j + \alpha + \beta}$ with $\nu_{0,g}(L) = -\ln(1 - b_{0,g}(L))$.

### 2.2 DEC-R6-02: Bernoulli Presence Objective & Linear Absent Penalty
- **Mathematical Form:**
  $$\Lambda(S, \kappa) = \sum_{g \in X} \ln\left(\frac{1 - e^{-\nu_g}}{1 - e^{-\nu_{0,g}}}\right) - \sum_{c \in S} \kappa_c (1 - M_c)$$
  where $M_c = \sum_{g \in X} Q_c(g)$.
- **Why Linear Penalty Arises:**
  For absent groups ($g \notin X$), the log ratio of absent probabilities is:
  $$\ln\frac{e^{-\nu_g}}{e^{-\nu_{0,g}}} = -(\nu_g - \nu_{0,g}) = -\sum_{c \in S} \kappa_c Q_c(g)$$
  Summing over $g \notin X$:
  $$\sum_{g \notin X} Q_c(g) = \sum_{g \in V} Q_c(g) - \sum_{g \in X} Q_c(g) = 1 - M_c$$
  Thus, summing absent groups does **not** require scanning unobserved vocabulary! It collapses into an exact closed-form linear penalty $-\kappa_c(1 - M_c)$.

### 2.3 DEC-R6-03: Parameter Upper Bound Policy $\kappa_{\max}$
- **Problem in Earlier Proposal:** The proposal suggested $0 \le \kappa_c \le |X|$.
- **Why It Was Flawed:**
  - For $|X| = 1$ and a skill with $Q_c(g_1) = 0.5$, optimal $\kappa = 1.366 > 1.0 = |X|$.
  - Clipping to $|X|$ artificially truncated valid interior optima, leaving positive gradient residuals and degrading retrieval scores.
- **Decision:**
  - Set a finite numerical bound $\kappa_{\max} = 50.0$.
  - In IEEE 754 double precision, for $\nu \ge 37.0$, $1 - e^{-\nu} = 1.0$ exactly ($e^{-37} < 10^{-16}$).
  - A component with $M_c = 1.0$ (100% of its probability mass present in $X$) enters the **saturation regime** where the penalty $1 - M_c = 0$, and $\Lambda$ approaches the theoretical maximum monotonically as $\kappa \to \infty$.
  - The optimizer detects when $\kappa^* = \kappa_{\max}$ and tags it `UPPER_BOUND_SATURATED`.

### 2.4 DEC-R6-04: Canonical Optimization Method
- **Decision:** Adopt **Coordinate Descent with in-place intensity maintenance** as the primary deterministic optimizer.
- **Reasons:**
  1. Each coordinate sub-problem is strictly concave and 1-dimensional, solved in $\le 10$ Newton-bisection iterations.
  2. Monotonically increases $\Lambda(S, \kappa)$ on every step without requiring matrix inversion or step-size backtracking.
  3. Completely immune to singular Hessians resulting from identical or collinear skill cards.
  4. In-place intensity maintenance updates $\nu_g$ in $O(|X|)$ time, achieving **$3.89\text{ ms}$** joint solve time for 8 components across 25 groups.
- **Alternative Evaluated:**
  - *Projected Damped Newton (PDN):* Implemented and verified in `math_engine.py` using pure Python Gaussian elimination with partial pivoting. It achieves identical optima to Coordinate Descent within $10^{-4}$ tolerance, serving as an independent cross-algorithm verifier.

### 2.5 DEC-R6-05: Explanation and Policy for Rank-Dependent Thresholds
- **Mathematical Finding:**
  When multiple skills share background-smoothed vocabulary mass ($R(g) > 0$), the first selected skill absorbs the initial log-ratio gain $\ln((1 - e^{-\nu}) / (1 - e^{-\nu_0}))$ across all shared present groups.
  Consequently, subsequent required skills evaluate their marginal additions against an already-elevated evidence intensity baseline.
  Their marginal scores $\Delta$ naturally settle into a lower numerical band ($\Delta \approx 1.5\text{--}3.5$) compared to the first skill ($\Delta_1 \approx 5.8\text{--}15.0$).
- **Policy:**
  - $\lambda_1$: Calibrated against single-skill negative controls to guarantee Negative FPR $\le 10.0\%$.
  - $\lambda_{\text{add}}$: Calibrated on multi-skill prompts to admit secondary/tertiary skills without false positive inflation ($\lambda_{\text{add}} < \lambda_1$).

### 2.6 DEC-R6-06: Companion Recovery Policy (Restored Two-Group Default)
- **Broad-Skill Shielding Phenomenon:**
  A broad skill covering groups $g_1$ and $g_2$ can win Step 1 and reduce the marginal gain of a specialized skill covering $g_2$ below $\lambda_{\text{add}}$, falsely suppressing the specialist.
- **Specification Governance Action:**
  The original specification mandated $Support(B) \ge 2$. Changing this rule to $Support(B) \ge 1$ in the initial Milestone 1 report was an unapproved change.
- **Adopted Policy (Restored Default):**
  If skill $B$ is a declared companion of active skill $A$:
  $$\Delta(B \mid S) > 0.0 \quad \text{and} \quad Support(B) \ge 2$$
  where $c(g, B) \ge 0.5$ on at least two distinct present evidence groups. Evaluated via `CandidateScorer.check_companion_admission(delta, support, min_support=2)`.
- **Ablation Investigation & Empirical Justification:**
  Running $Support(B) \ge 1$ as a comparative ablation revealed a critical security/precision vulnerability:
  1. *Clean Single-Skill Prompt (A only):* Both rules output $\Delta(B \mid A) = 0.0, Support(B) = 0$, rejecting false companion injection.
  2. *Noisy Single-Skill Prompt (A with 1 stray term matching B):* Yields $\Delta(B \mid A) = 3.03 > 0.0$ and $Support(B) = 1$. The one-group ablation $Support(B) \ge 1$ **falsely admits** companion B (unwanted injection). The default rule $Support(B) \ge 2$ **safely rejects** it ($1 < 2$), preventing false activation on single-token lexical noise.
  3. *Multi-Skill Prompt requiring B:* When prompt genuinely requires specialist companion B across two groups, $Support(B) = 2 \ge 2$, successfully recovering B under the default rule.
  Therefore, $Support(B) \ge 2$ is confirmed as the necessary, safe default.

### 2.7 DEC-R6-07: Versioned Field Weighting Policy
- **Decision:** Authored cards are weighted via positive versioned weights:
  $w_{\text{name}} = 4.0, w_{\text{alias}} = 3.0, w_{\text{capability}} = 2.0, w_{\text{description}} = 1.0$ (Version `1.0.0`).
- **Validation:** Strict rejection of negative, zero, non-finite weights, or empty skill cards.

### 2.8 DEC-R6-08: Full-Rank Check, Conditioning Check & Identifiability Handling
- **Deficiency of Pairwise Cosine Similarity:**
  Pairwise cosine similarity $\rho_{ij}$ evaluates only whether two component vectors are proportional. It is fundamentally blind to linear combinations among 3 or more components (e.g. $c_3 = 0.5 c_1 + 0.5 c_2$ exhibits $\rho_{12}=0.49, \rho_{13}=0.86, \rho_{23}=0.86$, yet the component matrix has rank 2 instead of 3).
- **Decision:** Implement deterministic matrix rank and conditioning check via Gaussian elimination with partial pivoting (`compute_matrix_conditioning` and `compute_matrix_rank`) on the $K \times |X|$ component distribution matrix $A$:
  $$A_{i, j} = Q_{c_i}(g_j) \quad \text{for } c_i \in S, g_j \in X$$
  Computes row rank $r$, min/max pivots, and condition proxy $p_{\max} / p_{\min}$ ($\infty$ if rank deficient).
  If $\text{rank}(A) < K$ or $K > |X|$:
  1. Flag `singular_hessian = True` and `rank_deficient = True`.
  2. Record `effective_rank`, `condition_proxy`, and `residuals` in KKT diagnostics.
- **Safe Handling of Attribution Non-Identifiability:**
  When $\text{rank}(A) < K$, the optimization problem has a non-unique optimal solution set (a linear manifold of parameter vectors $\kappa$ achieving identical objective $\Lambda^*$).
  1. *Global Objective Stability:* Coordinate descent converges monotonically to the exact global maximum objective $\Lambda^*(S)$ regardless of component visit order.
  2. *Support Metric Instability:* Per-skill support $Support(s)$ and marginal attribution $c(g, s)$ depend on which coordinate receives intensity first during optimization.
  3. *Policy:* Per-skill support cannot be used to certify or disqualify components when `rank_deficient = True`. Diagnostic warnings are issued to the caller indicating that component attribution within the subset is non-identifiable.

### 2.9 DEC-R6-09: Cancellation-Free Intensity Calculation Across Engine
- **Decision:** Eliminate floating-point subtraction cancellation across both support calculation and joint coordinate descent:
  1. *Per-group support:* Replace $\nu_g - \kappa_s Q_s(g)$ with direct positive re-summation $\nu_{\text{without}} = \nu_{0,g} + \sum_{c \neq s} \kappa_c Q_c(g)$.
  2. *Coordinate descent:* Clamp coordinate removal $\nu_{\text{eff}} = \max(\nu_{0,g}, \nu_{\text{map}} - \kappa_i Q_i(g))$.
- **Why It Was Critical:** On rare groups where $\nu_{0,g} < 10^{-16}$, floating-point subtraction underflowed to $0.0$, causing `log_one_minus_exp_neg(0.0)` or `one_over_expm1(0.0)` to raise a fatal `ValueError`. Guaranteeing $\nu \ge \nu_{0,g} > 0$ unconditionally protects numerical stability.

### 2.10 DEC-R6-10: Complete-Round Budget Semantics & Bitwise Serialization
- **Decision:** Commit selection rounds only after a full candidate pool scan, candidate scoring, acceptance check, joint fitting, and support verification. Halt before initiating a round if the remaining execution budget is insufficient.
- Provide bitwise-reproducible state serialization to canonical sorted JSON and SHA256 checksum generation.

### 2.11 DEC-R6-11: Performance Scope Delineation
- **Decision:** Strictly delineate the isolated mathematical engine latency from the complete end-to-end PreInvocation routing path.
- **Scope Distinction:**
  1. *Mathematical Engine Benchmark:* Evaluates 1D screening, screened greedy selection, joint refits, support checks, and state serialization over pre-extracted group sets $X$.
  2. *Production End-to-End PreInvocation Path:* Must include Natural Language evidence extraction (tokenization, phrase matching, semantic group reduction, aliasing), candidate filtering, math engine, and hook dispatch.
- **Policy:** The isolated math engine running in $32\text{--}46\text{ ms}$ does NOT constitute proof that the production system meets the $50.0\text{ ms}$ P95 target. End-to-end compliance remains unverified until NL evidence extraction is benchmarked in subsequent milestones.
