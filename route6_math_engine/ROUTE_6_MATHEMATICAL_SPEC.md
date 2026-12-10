# Route 6.1 Mathematical Specification: Controlled Bernoulli Presence & Additive Intensity Engine

**Document Version:** 1.1.0  
**Phase:** Route 6.1 Milestone 1 (Controlled Mathematical Engine Implementation and Validation)  
**Date:** 2026-11-21  
**Status:** IMPLEMENTED, ADVERSARIALLY VERIFIED & AUDITED  
**Target System:** The Commandment Skill Router (Google Antigravity)  
**Implementation Package:** [`route6_math_engine/`](file:///D:/Z_shared/Gravity%20needs/decide/route6_math_engine/)  

---

## 1. Executive Summary & Problem Formulation

The Commandment is a deterministic, local-first skill router for Google Antigravity operating within strict operational constraints (local CPU, Python standard library only, single-threaded P95 latency $\le 50.0\text{ ms}$, Macro Recall@8 $\ge 90\%$, Negative FPR $\le 10\%$, Capability-Gap Injection Rate $0\%$).

Previous router generations suffered from structural mathematical failure modes:
1. **Router v1 (BM25 + Monolithic Threshold Gate):** Suffered a $70\%$ FPR on negative controls due to high term concentration on short queries.
2. **Router v4 (Cascaded Dual-Index Consensus):** Achieved safe negative control ($5.33\%$ FPR) and zero capability-gap injection, but failed Macro Recall@8 ($85.07\%$ vs required $90.0\%$) due to frozen full-query $Q_0$ gate abstention ($12.5\%$ structural recall loss).
3. **Router v5 (Multi-Aspect Splitting with Multiplicative Residual Weighting):** Destructive residual discounting $(1 - \text{explained})$ caused secondary and tertiary skills to suffer exponential score decay, suppressing legitimate multi-skill requests.
4. **Previous Route 6.0 Proposal (Conflated Probability Distributions):** Erroneously used one probability distribution simultaneously as a card-smoothing prior and as the negative-prompt group presence probability, creating false coupling between authoring vocabulary and negative-control selectivity.

Route 6.1 resolves these failures by formulating skill routing as an **additive Poisson intensity model evaluated over binary evidence group presence**, creating a strictly concave **composite log-likelihood objective $\Lambda(S, \kappa)$** that cleanly decouples background negative-prompt presence from card smoothing.

---

## 2. Mathematical Notation and Definitions

| Symbol | Mathematical Domain | Description |
|:---|:---:|:---|
| $V$ | $\{g_1, \dots, g_{\|V\|}\}$ | Finite vocabulary of canonical semantic evidence groups. |
| $X$ | $X \subseteq V$ | Set of canonical evidence groups observed in the current prompt ($x_g = 1$). |
| $x_g$ | $\{0, 1\}$ | Binary observation indicator for group $g$ ($x_g = 1 \iff g \in X$). |
| $L$ | $\mathbb{N}_0$ | Effective prompt length (characters or token count). |
| $S$ | $\{c_1, \dots, c_K\}$ | Active set of components (skills, decoys, or companions). |
| $\kappa_c$ | $[0, \kappa_{\max}] \subset \mathbb{R}_{\ge 0}$ | Fitted non-negative intensity parameter for component $c$. |
| $R(g)$ | $\mathbb{R}_{> 0}, \sum_{g \in V} R(g) = 1$ | Normalized prior distribution over $V$ for card smoothing. |
| $b_{0,g}(L)$ | $(0, 1) \subset \mathbb{R}$ | Empirical probability that group $g$ appears in an ordinary negative prompt of length $L$. |
| $\nu_{0,g}(L)$ | $\mathbb{R}_{> 0}$ | Equivalent Poisson background intensity: $\nu_{0,g}(L) = -\ln(1 - b_{0,g}(L))$. |
| $n_c(g)$ | $\mathbb{R}_{\ge 0}$ | Weighted feature count for group $g$ in component $c$: $\sum_f w_f \cdot tf_{c,f}(g)$. |
| $w_f$ | $\mathbb{R}_{> 0}$ | Versioned positive field weights (`name`: 4.0, `alias`: 3.0, `capability`: 2.0, `description`: 1.0). |
| $N_c$ | $\mathbb{R}_{> 0}$ | Total weighted count of component $c$: $\sum_{g \in V} n_c(g)$. |
| $\mu_c$ | $\mathbb{R}_{> 0}$ | Card smoothing strength: $\mu_c = \max(\mu, N_{\min} - N_c)$. |
| $Q_c(g)$ | $(0, 1), \sum_{g \in V} Q_c(g) = 1$ | Smoothed probability distribution of component $c$ over vocabulary $V$. |
| $M_c$ | $[0, 1] \subset \mathbb{R}$ | Fraction of component $c$'s probability mass present in $X$: $\sum_{g \in X} Q_c(g)$. |
| $\nu_g$ | $\mathbb{R}_{> 0}$ | Total intensity on group $g$: $\nu_{0,g}(L) + \sum_{c \in S} \kappa_c Q_c(g)$. |
| $P(x_g=1 \mid S)$ | $(0, 1) \subset \mathbb{R}$ | Marginal group presence probability: $1 - e^{-\nu_g}$. |
| $\Lambda(S, \kappa)$ | $\mathbb{R}$ | Bernoulli presence composite log-likelihood ratio objective. |
| $\Delta(s \mid S)$ | $\mathbb{R}$ | Exact refitted marginal score for adding candidate $s$ to set $S$. |
| $\widetilde{\Delta}(s \mid S)$ | $\mathbb{R}$ | Screening marginal score keeping existing parameters $\kappa_S^*$ fixed. |
| $c(g, s)$ | $\mathbb{R}_{\ge 0}$ | Contribution of component $s$ to group $g$ when $s$ is removed. |
| $Support(s)$ | $\mathbb{N}_0$ | Number of distinct present groups where $c(g, s) \ge \delta$. |

---

## 3. Evidence Representation & Semantic Grouping

### 3.1 Binary Presence Semantics
Each canonical evidence group $g \in V$ is represented strictly as a binary observation:
$$x_g = \begin{cases} 1 & \text{if group } g \text{ is present in the prompt} \\ 0 & \text{otherwise} \end{cases}$$
Repeated mentions of terms belonging to the same semantic evidence group do **not** increment $x_g$. This prevents repetitive developer prompts from artificially inflating likelihood.

### 3.2 Semantic Anti-Aliasing & Phrase Grouping
Aliases, stems, technical synonyms, and grammatical sub-fragments are mapped into canonical group IDs (e.g., `["k8s", "kubernetes", "kubectl"]` map to group `k8s_orchestration`). Two distinct group IDs cannot be assumed statistically independent. Unknown out-of-vocabulary (OOV) tokens are tracked separately in an isolated diagnostic bucket and never enter positive skill support.

---

## 4. Separation of Background Presence Probability and Card Smoothing

The previous Route 6.0 proposal conflated the card-smoothing distribution with the negative-prompt presence probability. Route 6.1 strictly decouples them:

### 4.1 Card-Smoothing Prior $R(g)$
The prior $R(g)$ is a normalized probability distribution defined over the canonical vocabulary $V$:
$$R(g) > 0 \quad \forall g \in V, \qquad \sum_{g \in V} R(g) = 1$$
**Canonical Formulation:** Uniform distribution over canonical groups:
$$R(g) = \frac{1}{|V|}$$
*Justification:* Treats all semantic evidence categories neutrally prior to inspecting skill cards, avoiding bias toward broad categories with large authored inventories.

### 4.2 Background Negative-Prompt Presence Probability $b_{0,g}(L)$
The background probability represents the empirical probability that group $g$ appears in an ordinary negative prompt (non-skill developer prompt) of effective retained length $L$:
$$b_{0,g}(L) = P(x_g = 1 \mid L, \text{negative prompt})$$
**Length-Binned Beta-Binomial Estimator:**
Length is partitioned into disjoint bins $j \in \{[0, 50), [50, 150), [150, 300), [300, 600), [600, \infty)\}$.
For bin $j$:
$$\widehat{b}_{0,g,j} = \frac{c_{g,j} + \alpha}{n_j + \alpha + \beta}$$
where $c_{g,j}$ is the count of negative training prompts in bin $j$ containing group $g$, $n_j$ is the total negative prompts in bin $j$, and $\alpha=0.5, \beta=0.5$ (Jeffreys non-informative prior).

**Guarantees:**
- Finite-sample smoothing guarantees $0 < b_{0,g}(L) < 1$ strictly for all valid inputs without arbitrary epsilon clipping.
- Negative prompt lengths must be non-negative ($L \ge 0$).
- Background statistics are derived **exclusively** from training-fold negative prompts; never from positive prompts or held-out test suites.

### 4.3 Transformation to Equivalent Background Intensity
The empirical probability $b_{0,g}(L)$ is converted into an equivalent Poisson intensity $\nu_{0,g}(L)$:
$$\boxed{\nu_{0,g}(L) = -\ln(1 - b_{0,g}(L))}$$
Numerically evaluated stably as:
$$\nu_{0,g}(L) = -\text{log1p}(-b_{0,g}(L))$$
which satisfies the exact inverse identity:
$$1 - e^{-\nu_{0,g}(L)} = b_{0,g}(L)$$

---

## 5. Skill-Card Probability Distribution Engine

For component $c$ (skill or decoy):
1. **Field-Weighted Feature Counts:**
   $$n_c(g) = \sum_f w_f \cdot tf_{c,f}(g) \ge 0$$
   where $w_f > 0$ are versioned field weights (`name`: 4.0, `alias`: 3.0, `capability`: 2.0, `description`: 1.0; version `1.0.0`).
2. **Total Card Mass:**
   $$N_c = \sum_{g \in V} n_c(g)$$
   *Constraint:* $N_c > 0$. Empty skill cards are treated as fatal build-time errors.
3. **Adaptive Card Smoothing Strength:**
   $$\mu_c = \max(\mu, N_{\min} - N_c)$$
   where $\mu = 1.0, N_{\min} = 10.0$. Short cards ($N_c < 10.0$) receive augmented smoothing mass to prevent probability spikes on sparse authored text.
4. **Smoothed Distribution:**
   $$\boxed{Q_c(g) = \frac{n_c(g) + \mu_c R(g)}{N_c + \mu_c}}$$
5. **Exact Normalization Derivation:**
   $$\sum_{g \in V} Q_c(g) = \frac{\sum_{g \in V} n_c(g) + \mu_c \sum_{g \in V} R(g)}{N_c + \mu_c} = \frac{N_c + \mu_c \cdot 1}{N_c + \mu_c} = 1$$
   *Verification:* Evaluated to within $10^{-9}$ tolerance in code.

---

## 6. Component Intensity Model & Composite Objective

### 6.1 Additive Intensity Formulation
For an active component subset $S \subseteq \mathcal{C}$ with parameters $\kappa_c \ge 0$:
$$\boxed{\nu_g = \nu_{0,g}(L) + \sum_{c \in S} \kappa_c Q_c(g)}$$
The marginal presence probability of group $g$ is:
$$\boxed{P(x_g = 1 \mid S, L) = 1 - e^{-\nu_g}}$$
$$P(x_g = 0 \mid S, L) = e^{-\nu_g}$$

Under the background model ($\kappa_c = 0$ for all $c$):
$$P_0(x_g = 1 \mid L) = 1 - e^{-\nu_{0,g}} = b_{0,g}(L)$$
$$P_0(x_g = 0 \mid L) = e^{-\nu_{0,g}} = 1 - b_{0,g}(L)$$

### 6.2 Bernoulli Presence Composite Log-Likelihood Ratio Derivation
Under the composite likelihood assumption, the log-likelihood ratio of the prompt's binary group vector $x = (x_g)_{g \in V}$ relative to background is:
$$\ln\left(\frac{P(x \mid S, L)}{P_0(x \mid L)}\right) = \sum_{g \in X} \ln\left(\frac{P(x_g = 1 \mid S, L)}{P_0(x_g = 1 \mid L)}\right) + \sum_{g \notin X} \ln\left(\frac{P(x_g = 0 \mid S, L)}{P_0(x_g = 0 \mid L)}\right)$$

1. **Present Groups ($g \in X$):**
   $$\ln\left(\frac{1 - e^{-\nu_g}}{1 - e^{-\nu_{0,g}}}\right)$$
2. **Absent Groups ($g \notin X$):**
   $$\ln\left(\frac{e^{-\nu_g}}{e^{-\nu_{0,g}}}\right) = -\nu_g - (-\nu_{0,g}) = -(\nu_g - \nu_{0,g}) = -\sum_{c \in S} \kappa_c Q_c(g)$$
   Summing over all absent groups $g \notin X$:
   $$\sum_{g \notin X} -(\nu_g - \nu_{0,g}) = -\sum_{c \in S} \kappa_c \sum_{g \notin X} Q_c(g)$$
   Defining the present mass $M_c = \sum_{g \in X} Q_c(g)$ and using $\sum_{g \in V} Q_c(g) = 1$:
   $$\sum_{g \notin X} Q_c(g) = 1 - M_c$$
   $$\sum_{g \notin X} -(\nu_g - \nu_{0,g}) = -\sum_{c \in S} \kappa_c (1 - M_c)$$

Combining present and absent contributions yields the exact composite log-likelihood objective:
$$\boxed{\Lambda(S, \kappa) = \sum_{g \in X} \ln\left(\frac{1 - e^{-\nu_g}}{1 - e^{-\nu_{0,g}}}\right) - \sum_{c \in S} \kappa_c (1 - M_c)}$$

### 6.3 Statistical Characterization
Because developer prompt terms exhibit semantic and syntactic correlations, summing group log-likelihood ratios does not form a strict joint probability distribution. Therefore, $\Lambda(S, \kappa)$ is formally characterized as a **composite log-likelihood score**. All decision boundaries and operating gates are calibrated empirically rather than interpreted as Bayesian posteriors.

---

## 7. Analytic Gradient Derivation

Differentiating $\Lambda(S, \kappa)$ with respect to component intensity $\kappa_c$:
$$\frac{\partial \Lambda}{\partial \kappa_c} = \sum_{g \in X} \frac{\partial}{\partial \kappa_c} \ln(1 - e^{-\nu_g}) - \frac{\partial}{\partial \kappa_c} \sum_{d \in S} \kappa_d (1 - M_d)$$

For each $g \in X$, since $\nu_g = \nu_{0,g} + \sum_{d \in S} \kappa_d Q_d(g)$:
$$\frac{\partial \nu_g}{\partial \kappa_c} = Q_c(g)$$
$$\frac{\partial}{\partial \kappa_c} \ln(1 - e^{-\nu_g}) = \frac{1}{1 - e^{-\nu_g}} \cdot \left(-e^{-\nu_g}\right) \cdot \left(-\frac{\partial \nu_g}{\partial \kappa_c}\right) = \frac{e^{-\nu_g}}{1 - e^{-\nu_g}} Q_c(g) = \frac{Q_c(g)}{e^{\nu_g} - 1}$$

The derivative of the linear penalty term is:
$$\frac{\partial}{\partial \kappa_c} \left(\sum_{d \in S} \kappa_d (1 - M_d)\right) = 1 - M_c$$

Hence:
$$\boxed{\frac{\partial \Lambda}{\partial \kappa_c} = \sum_{g \in X} \frac{Q_c(g)}{e^{\nu_g} - 1} - (1 - M_c)}$$

---

## 8. Analytic Hessian & Strict Concavity

Differentiating $\frac{\partial \Lambda}{\partial \kappa_c}$ with respect to $\kappa_d$:
$$H_{cd} = \frac{\partial^2 \Lambda}{\partial \kappa_c \partial \kappa_d} = \sum_{g \in X} Q_c(g) \frac{\partial}{\partial \kappa_d}\left(\frac{1}{e^{\nu_g} - 1}\right) - 0$$
$$\frac{\partial}{\partial \kappa_d}\left(\frac{1}{e^{\nu_g} - 1}\right) = -\frac{1}{(e^{\nu_g} - 1)^2} \cdot e^{\nu_g} \cdot \frac{\partial \nu_g}{\partial \kappa_d} = -\frac{e^{\nu_g}}{(e^{\nu_g} - 1)^2} Q_d(g)$$

Hence:
$$\boxed{H_{cd} = -\sum_{g \in X} Q_c(g) Q_d(g) \frac{e^{\nu_g}}{(e^{\nu_g} - 1)^2}}$$

### 8.1 Symmetry and Negative Semidefiniteness
1. **Symmetry:** $H_{cd} = H_{dc}$ for all $c, d$.
2. **Negative Semidefiniteness:** For any vector $v \in \mathbb{R}^K$:
   $$v^T H v = \sum_{c=1}^K \sum_{d=1}^K v_c v_d H_{cd} = -\sum_{g \in X} \frac{e^{\nu_g}}{(e^{\nu_g} - 1)^2} \left(\sum_{c=1}^K v_c Q_c(g)\right)^2$$
   Since $\frac{e^{\nu_g}}{(e^{\nu_g} - 1)^2} > 0$ and $\left(\sum_{c=1}^K v_c Q_c(g)\right)^2 \ge 0$ for all $g \in X$:
   $$v^T H v \le 0 \quad \forall v \in \mathbb{R}^K$$
   Therefore, $H$ is negative semidefinite everywhere, and the objective $\Lambda(S, \kappa)$ is **globally concave**.

### 8.2 Singularities, Matrix Rank Deficiency & Safe Attribution Handling
If the component distributions restricted to the present groups $X$ are linearly dependent, $H$ is singular and rank-deficient. Pairwise cosine similarity $\rho_{ij}$ evaluates only whether two component vectors are proportional, and is fundamentally incapable of detecting linear dependencies among three or more components (e.g., $Q_{c_3} = 0.5 Q_{c_1} + 0.5 Q_{c_2}$ produces pairwise cosine similarities well below $0.90$).

**Engine Policy & Rank/Conditioning Check:**
1. **Deterministic Matrix Rank & Conditioning Check:** Let $A \in \mathbb{R}^{K \times |X|}$ be the component distribution matrix restricted to present groups $X$:
   $$A_{i, j} = Q_{c_i}(g_j) \quad \text{for } c_i \in S, g_j \in X$$
   `compute_matrix_conditioning` executes Gaussian elimination with partial pivoting to compute the row-rank $r = \text{rank}(A)$, the maximum pivot $p_{\max}$, the minimum pivot $p_{\min}$, and the condition proxy:
   $$\kappa_{\text{cond}}(A) = \begin{cases} \infty & \text{if } r < \min(K, |X|) \\ \frac{p_{\max}}{p_{\min}} & \text{if } r = \min(K, |X|) \end{cases}$$
2. **Singularity Diagnostics:** If $r < K$ or $K > |X|$:
   - Explicitly tag `singular_hessian = True` and `rank_deficient = True`.
   - Record `effective_rank = r` and `condition_proxy` in KKT diagnostics.
3. **Safe Handling of Attribution Non-Identifiability:**
   When $\text{rank}(A) < K$, an infinite continuum of intensity allocations $\kappa$ achieves the identical optimal objective $\Lambda^*(S)$.
   - *Objective Invariance:* The global maximized score $\Lambda^*$ is invariant to the coordinate optimization sequence.
   - *Attribution Instability:* Individual parameter attributions $\kappa_c$ and per-skill support values $Support(c)$ are unstable and order-dependent.
   - *Handling Rule:* Per-skill support cannot be used to certify or disqualify individual components when `rank_deficient = True`. The entire subset is flagged as an unidentifiable collinear cluster in diagnostic logs.

---

## 9. Bounded Parameter Optimisation & KKT Diagnostics

The optimization problem is:
$$\max_{\kappa \in [0, \kappa_{\max}]^K} \Lambda(S, \kappa)$$

### 9.1 Upper Bound $\kappa_{\max}$ and Saturation Regime
The proposal's previous bound $\kappa_c \le |X|$ was found to clip valid interior optima (e.g., when $|X|=1$ and $Q_c(g_1)=0.5$, optimal $\kappa = 1.366 > 1.0$).
Route 6.1 implements a documented upper bound $\kappa_{\max} = 50.0$.
- When $M_c = 1.0$ (all card probability mass is in $X$), the penalty $1 - M_c = 0$, and the component approaches the saturation asymptote where $P(x_g=1) \to 1.0$.
- At $\nu_g \ge 37.0$, $1 - e^{-\nu_g} = 1.0$ within IEEE 754 double precision ($e^{-37} < 10^{-16}$). The optimizer detects boundary saturation solutions and flags them explicitly.

### 9.2 KKT Optimality Conditions
For box constraints $0 \le \kappa_c \le \kappa_{\max}$, the Karush-Kuhn-Tucker (KKT) projected gradient residual is:
$$r_c = \begin{cases}
\left|\frac{\partial \Lambda}{\partial \kappa_c}\right| & \text{if } 0 < \kappa_c < \kappa_{\max} \text{ (Interior)} \\
\max\left(0, \frac{\partial \Lambda}{\partial \kappa_c}\right) & \text{if } \kappa_c = 0 \text{ (Lower bound)} \\
\left|\min\left(0, \frac{\partial \Lambda}{\partial \kappa_c}\right)\right| & \text{if } \kappa_c = \kappa_{\max} \text{ (Upper bound)}
\end{cases}$$
An optimum is certified `KKT_SATISFIED` if and only if $\max_c r_c \le 10^{-5}$.

---

## 10. Candidate Marginal Scoring & Support Engine

### 10.1 Exact Marginal Score
$$\boxed{\Delta(s \mid S) = \Lambda^*(S \cup \{s\}) - \Lambda^*(S)}$$
Evaluated by full joint refitting on $S \cup \{s\}$.

### 10.2 Candidate Screening Marginal Score
$$\boxed{\widetilde{\Delta}(s \mid S) = \max_{\kappa_s \in [0, \kappa_{\max}]} \Lambda(S \cup \{s\}, (\kappa_S^*, \kappa_s)) - \Lambda(S, \kappa_S^*)}$$
Evaluated by 1D bounded optimization fixing existing parameters $\kappa_S^*$. It satisfies the lower bound guarantee $\widetilde{\Delta}(s \mid S) \le \Delta(s \mid S)$ when $\kappa_S^*$ is optimal for $S$.

**Computational Complexity Comparison:**
- Full exact joint refitting across all candidates in all greedy rounds requires $O(K \cdot C)$ joint multidimensional fits ($\approx 100\text{--}112\text{ ms}$ on local CPU, violating the 50 ms budget).
- Fast-screened greedy selection ranks candidates via $\widetilde{\Delta}(s \mid S)$ (1D fits in $\approx 15\text{ }\mu\text{s}$) and commits only 1 exact joint refit per round ($\approx 32\text{--}43\text{ ms}$ on Python 3.14, $\approx 42\text{--}52\text{ ms}$ on Python 3.13 for selection alone). However, because this benchmark excludes Natural Language evidence extraction, it does not claim compliance with the production end-to-end P95 target ($\le 50.0\text{ ms}$).

### 10.3 Per-Group Evidence Contribution & Support
For a fitted component $s$:
$$\boxed{c(g, s) = \ln\left(\frac{1 - e^{-\nu_g}}{1 - e^{-\nu_{\text{without}}}}\right)}$$
where:
$$\nu_{\text{without}} = \nu_{0,g}(L) + \sum_{c \in S \setminus \{s\}} \kappa_c Q_c(g)$$
**Strict Positivity Guarantee:**
Since $\nu_{0,g}(L) > 0$ and all $\kappa_c Q_c(g) \ge 0$, $\nu_{\text{without}} \ge \nu_{0,g}(L) > 0$ is guaranteed by construction without relying on floating-point subtractions $\nu_g - \kappa_s Q_s(g)$ (which can suffer catastrophic cancellation down to 0 on rare groups).

$$Support(s) = \#\{g \in X : c(g, s) \ge \delta\}$$
Measures the specific present evidence groups uniquely explained by component $s$.

### 10.4 Companion Acceptance Rule API
The engine provides formal evaluation via `check_companion_admission(marginal_delta, support_count, min_support=2)`:
$$\boxed{\Delta(B \mid S) > 0.0 \quad \text{and} \quad Support(B) \ge 2}$$
The default rule $Support(B) \ge 2$ protects against single-token false companion injection on noisy prompts, while the ablation alternative allows $min\_support=1$.

---

## 11. Complete-Round Budget Semantics & Deterministic Serialization

### 11.1 Complete-Round Budgeting
A selection round may commit only after:
1. Complete candidate pool scan.
2. Candidate scoring ($\widetilde{\Delta}$ or $\Delta$).
3. Acceptance threshold check.
4. Joint fitting of selected component.
5. Per-group support check.

If remaining execution budget is insufficient to complete the full round, the router halts before beginning it. Partial or truncated candidate scans are strictly prohibited.

### 11.2 Deterministic State Serialization
The engine provides bitwise-reproducible state serialization via `to_json(indent=None)` and `compute_state_hash()`. All dictionary keys are sorted lexicographically, and floating-point parameters follow IEEE 754 representations, producing identical SHA256 checksums across independent runs.

---

## 12. Known Mathematical & Algorithmic Limitations

1. **Composite Likelihood Nature:** Summing group log ratios ignores dependencies between overlapping phrases (e.g. `docker` and `dockerfile`). Operating thresholds must be calibrated empirically.
2. **First-Selection Smoothing Absorption:** The first selected skill absorbs initial log-ratio gains across all shared background-smoothed groups. Consequently, forward marginals naturally diminish for subsequent skills ($\Delta_1 \gg \Delta_2 \approx \Delta_3$), necessitating rank-dependent thresholds ($\lambda_{\text{add}} < \lambda_1$).
3. **Broad-Skill Shielding:** A broad skill explaining multiple groups can suppress a specialized skill. Mitigated via companion relations ($\Delta(B \mid S) > 0$ and default $Support(B) \ge 2$) and metadata scoping. The one-group rule ($Support(B) \ge 1$) was found during ablation to cause false companion additions on single-skill prompts with stray tokens, confirming that $Support(B) \ge 2$ is required.
4. **Isolated Engine vs Complete PreInvocation Path:** The benchmark measurements in Milestone 1 reflect the mathematical engine alone (screening, joint fitting, support verification, serialization). They exclude Natural Language evidence extraction (tokenization, phrase reduction, synonym aliasing). Meeting the production end-to-end P95 target ($\le 50.0\text{ ms}$) cannot be claimed until NL extraction overhead is measured and integrated.
5. **Empty-Bin Jeffreys Prior Gate Distortion:** In unpopulated length bins ($L < 50$ or $L \ge 600$), the symmetric Jeffreys prior ($\alpha=0.5, \beta=0.5$) defaults to $b_0=0.50$ ($\nu_0 = 0.6931$). On an identical prompt, this causes a 92% score collapse (from $\approx 10.60$ down to $\approx 0.86$), guaranteeing false negative abstention under standard thresholds. An informative empirical Beta prior ($\beta \gg \alpha$) or global length fallback is required in Milestone 2.
6. **Cancellation-Safe Coordinate Descent:** In `optimize_joint_coordinate_descent`, evaluating $\nu_{\text{eff}} = \nu_{\text{map}} - \kappa_i Q_i$ can cancel down to 0 on tiny $\nu_0 \le 10^{-16}$, crashing `one_over_expm1`. Clamping $\nu_{\text{eff}} = \max(\nu_{0,g}, \nu_{\text{map}} - \kappa_i Q_i)$ eliminates cancellation and guarantees $\nu_{\text{eff}} \ge \nu_0 > 0$.
