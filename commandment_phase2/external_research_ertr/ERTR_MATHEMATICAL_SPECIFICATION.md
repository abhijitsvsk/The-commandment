# ERTR MATHEMATICAL SPECIFICATION

**Purpose:** Formal equations, domain definitions, deterministic Python standard-library realizations, complexity bounds, numerical stability analysis, tie-breaking rules, counterexamples, and direct comparison against existing Commandment math (`v4` / `B2-A`). All specifications map 1:1 to isolated verified implementations in [synthetic_ref/](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/external_research_ertr/synthetic_ref/TEST_EVIDENCE.txt).

---

## 1. Field-Isolated Pre-Saturation `BM25F` (`bm25f_ref.py`)

### 1.1 Formulation (`Robertson, Zaragoza, Taylor — CIKM 2004`)
Let catalog $\mathcal{D}$ contain $N = |\mathcal{D}|$ canonical documents sorted ascending by `doc_id`. Partition each document $D$ into disjoint lexical fields $f \in \mathcal{F}$ (e.g., `name`, `core_meta`, `when_triggers`, `body_section`) with weights $w_f \ge 0$ and length-normalization parameters $b_f \in [0, 1]$.

Let:
- $dl_f(D) = |D_f|$ be token count in field $f$ of document $D$.
- $\text{avgdl}_f = \frac{1}{N}\sum_{D \in \mathcal{D}} dl_f(D)$ (if $\sum dl_f = 0$, set $\text{avgdl}_f = 1$).
- $df(t) = \bigl|\{D \in \mathcal{D} : \exists f \in \mathcal{F},\; w_f > 0 \wedge tf_f(t, D) > 0\}\bigr|$.
- $\text{idf}(t) = \ln\!\left(1 + \frac{N - df(t) + 0.5}{df(t) + 0.5}\right)$ (Robertson–Sparck Jones non-negative variant).

For unique query terms $q_i \in Q_0$:
$$B_f(D) = (1 - b_f) + b_f \cdot \frac{dl_f(D)}{\text{avgdl}_f}, \qquad \widetilde{tf}(q_i, D) = \sum_{f \in \mathcal{F}} w_f \cdot \frac{tf_f(q_i, D)}{B_f(D)},$$
$$\text{BM25F}(Q_0, D) = \sum_{q_i \in Q_0} \text{idf}(q_i) \cdot \frac{\widetilde{tf}(q_i, D)\cdot (k_1 + 1)}{k_1 + \widetilde{tf}(q_i, D)}, \quad k_1 = 1.2.$$

### 1.2 Determinism, Fixed-Point Quantization, & Tie-Breaking
- Quantize per-document score into exact integer units at scale $S_{\text{unit}} = 10^4$:
  $$u(D) = \operatorname{round}\bigl(\text{BM25F}(Q_0, D) \times 10^4\bigr) \in \mathbb{Z}_{\ge 0}.$$
- **Deterministic Sort Key:** `(-u(D), -anchor_hits(D), D.doc_id)` where `anchor_hits(D)` counts distinct query tokens hitting `anchor_field="name"`.
- **Complexity:** $O(|Q_0| \cdot N \cdot |\mathcal{F}| + N \log N)$ via matrix scan (`1.1–1.6 ms` P95 for $N=100$), or $O(|Q_0| \cdot \bar{df} \cdot |\mathcal{F}|)$ with inverted posting lists.
- **Why Better Than Existing `v4`/`B2-A`:**
  1. Bounds repeated-term stacking across `name`/`meta`/`full` (`test_pre_saturation_bounds_repetition_vs_linear_sum`).
  2. Isolates `body` `avgdl` shocks via small $b_{\text{body}} \in [0.15, 0.30]$ and dedicated field normalization (`test_unrelated_field_avgdl_isolation`, verified drift `< 0.25` vs large single-field shift).
- **Failure Mode:** If an unrelated boilerplate field gets high $w_f$, it still contributes to `global_df(t)` and $\widetilde{tf}$; therefore keep $w_{\text{body}} \le 0.40$ and strip boilerplate offline.

---

## 2. Exact Integer `TMM` Convex Fusion (`fusion_ref.py` vs `B2-A`)

### 2.1 Formulation (`Bruch et al. — ACM TOIS 2023`, `drr_fusion.py`)
Given $C$ channels returning integer units $u_j(D) \in \mathbb{Z}_{\ge 0}$, rational weights $w_j = a_j / b_j > 0$, theoretical zero floor $m_j^{\text{theo}} = 0$, and observed maxima $M_j = \max_D u_j(D)$, define $M'_j = \max(M_j, 1)$ and $W_{\text{active}} = \sum_{j: M_j > 0} w_j$.
Normalized exact score:
$$S_{\text{TMM}}(D) = \frac{1}{W_{\text{active}}} \sum_{j : M_j > 0} w_j \cdot \frac{u_j(D)}{M'_j}.$$

### 2.2 Common-Denominator Exact Integer Arithmetic
Let $L = \operatorname{lcm}_{j}(b_j)$ and integer channel multipliers:
$$c_j = \begin{cases} 0 & \text{if } M_j = 0, \\ a_j \cdot (L / b_j) \cdot \prod_{k \ne j} M'_k & \text{if } M_j > 0. \end{cases}$$
Then sorting by exact rational $S_{\text{TMM}}(D)$ reduces strictly to sorting by exact Python arbitrary-precision integer:
$$N_{\text{int}}(D) = \sum_{j=1}^{C} c_j \cdot u_j(D), \qquad S_{\text{TMM}}(D) = \frac{N_{\text{int}}(D)}{L \cdot \left(\prod_{k} M'_k\right) \cdot W_{\text{active}}}.$$
**Rule Partition & Tie-Breaking:** `(D not in rule_set, -N_int(D), primary_rank(D), D.doc_id)`.

- **Numerical Stability:** Zero IEEE-754 floating-point drift; handles arbitrary Python bigints (`L * prod(M'_k)` fits ~64-bit for 3 channels of `~200,000` units).
- **Active-Denominator Fix vs `drr_fusion.py L216`:** Using $W_{\text{active}}$ instead of fixed `3` preserves cross-query scale calibration whenever `name` or another sparse channel has zero hits (`M_j = 0`).
- **Counterexample Advantage:** Strictly outperforms RRF (`test_tmm_preserves_magnitude_where_rrf_compresses`), Z-score on singletons (`test_zscore_singleton_degeneracy_vs_tmm`), and Observed MM under boundary outliers (`test_mm_vs_tmm_outlier_sensitivity`).

---

## 3. Selective Confidence Gate & Binomial `SGR` Bound (`selective_gate_ref.py`)

### 3.1 Confidence Estimator $\kappa(q) \in [0, 1]$
Over raw $Q_0$ gate-isolated channels (`meta` score $s_m$, runner-up $s_{m,2}$, `full` score $s_f$, specific non-generic IDF sum $I_{\text{spec}}$, total matched IDF sum $I_{\text{all}}$):
$$\text{spec} = \frac{I_{\text{spec}}}{\max(I_{\text{all}}, 10^{-9})}, \qquad \Delta_{\text{rel}} = \min\!\left(1,\; \frac{2\max(0, s_{m,1} - s_{m,2})}{\max(s_{m,1}, 10^{-9})}\right),$$
$$\kappa_0 = 0.48\min\!\left(1.25, \frac{s_{m,1}}{\tau_m}\right) + 0.24\min\!\left(1.25, \frac{s_{f,1}}{\tau_f}\right) + 0.14\,\Delta_{\text{rel}} + 0.14\,\mathbb{I}[d_{m,1}=d_{f,1}],$$
$$\kappa(q) = \begin{cases} 1.0 & \text{if } \text{rule\_active}, \\ \operatorname{clip}_{[0,1]}\!\left(\kappa_0 \cdot \min\!\left(1, \frac{\text{spec}}{s_{\min}}\right)\right) & \text{otherwise.} \end{cases}$$
Gate opens iff `rule_active` OR (`kappa(q) >= tau_kappa` AND `spec >= s_min`).

### 3.2 Exact Clopper–Pearson Binomial Upper Bound (`SGR`, Geifman & El-Yaniv 2017)
Without `scipy`, for $e$ errors in $c$ covered validation prompts at significance $\delta' = \delta / m$:
$$r^+ = \sup \left\{ r \in [0, 1] : \sum_{j=0}^{e} \binom{c}{j} r^j (1-r)^{c-j} \ge \delta' \right\}$$
computed deterministically to $2^{-64}$ precision via 64-step binary search using `math.lgamma` log-binomial PMFs (`clopper_pearson_upper`, verified exact against analytical `1 - delta^(1/c)` for `e=0`, `c=100`).
- **Complexity:** $O(e \cdot 64)$ scalar steps per threshold; `< 0.5 ms` total calibration sweep offline.
- **Counterexample Refusal:** Correctly returned `None` (`select_guaranteed_threshold`) when `N=18` could not mathematically satisfy $r^+ \le 0.25$ under Bonferroni correction, certifying cleanly once `N=60` provided adequate statistical power (`50` clean points).

---

## 4. Submodular `xQuAD` Multi-Intent Set Selection (`xquad_aspect_ref.py`)

### 4.1 Formulation (`Santos et al. — WWW 2010`)
From soft clause/window splitter (`extract_soft_aspects`, returning $M \in [1, 4]$ open-vocabulary aspects $a_1,\dots,a_M$ with uniform/IDF-normalized prior weights $w_{a_i} = P(a_i|q)$), greedily grow $S \subseteq \mathcal{C}_{24}$ up to $K_{\max} = 8$ (or token/marginal budget) maximizing at step $t$:
$$g(d \mid S) = (1 - \lambda)\, P(d \mid q) + \lambda \sum_{i=1}^{M} w_{a_i}\, P(d \mid a_i)\, \prod_{d_j \in S} \bigl(1 - P(d_j \mid a_i)\bigr).$$
Maintain uncovered residual vector $u_i \leftarrow u_i \cdot (1 - P(d^* \mid a_i))$ incrementally in $O(M)$ per step.
- **Complexity:** Total $O(K_{\max} \cdot |\mathcal{C}| \cdot M) \le 8 \times 24 \times 4 = 768$ float ops (`< 0.08 ms`).
- **Tie-Breaking:** Accept new best only if `score > best_score + 1e-12` or exact tie within `1e-12` broken deterministically by `cand.doc_id < best_cand.doc_id`.
- **Stopping Rule:** Halt if $|S| = K_{\max}$, marginal `best_score < min_gain`, or `used_tokens + d.token_cost > max_tokens` (`|S| >= 1`).

---

## 5. End-to-End Estimated Latency Budget (Stdlib Python 3.13.5 / 3.14)

| Stage | Mathematical Operation | Asymptotic Complexity | Measured Synthetic Latency (`N=100`) | Estimated Production Budget (`N=95..250`) |
|---|---|---|---:|---:|
| 1. Tokenize + Gate Rules + $Q_0$ Guard | Regex + exact set lookup | $O(\|Q\|)$ | `< 0.05 ms` | `~0.08 ms` |
| 2. Pre-Saturation `BM25F` (3–4 fields) | Field term scan + int round | $O(\|Q\|\cdot N \cdot \|\mathcal{F}\|)$ | `~1.0–1.4 ms` | `~1.5–4.0 ms` (inverted index lower) |
| 3. Exact Integer `TMM` Fusion | Bigint `dot` + Timsort | $O(N \log N)$ | `~0.08 ms` | `~0.15 ms` |
| 4. Selective Confidence $\kappa(q)$ | Scalar margin + IDF specificity | $O(\|Q\|)$ | `< 0.02 ms` | `~0.03 ms` |
| 5. Soft Aspects + Greedy `xQuAD` | `max_k <= 8`, pool `<= 24` | $O(K \cdot 24 \cdot M)$ | `~0.05 ms` | `~0.10 ms` |
| **Combined Estimated Pipeline P95** | **Full End-to-End Deterministic Route** | **Bounded Sub-Quadratic** | **`1.599 ms` P95 (`1.873 ms` max)** | **`~2.0–4.5 ms` P95 (vs `50.0 ms` limit)** |
