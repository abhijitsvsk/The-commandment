"""
route6_math_engine/math_engine.py
=================================
Route 6.1 Deterministic Mathematical Engine for The Commandment Skill Router.

This engine implements the verified mathematical specification of Route 6.1:
1. Evidence representation and canonical vocabulary management.
2. Separation of background negative-prompt presence probability b0(L) and card-smoothing prior R(g).
3. Field-weighted skill-card feature count smoothing Qc(g) with versioned field weights.
4. Component intensity model nu_g = nu_0,g + sum_c kappa_c Qc(g).
5. Bernoulli presence composite log-likelihood score Lambda(S, kappa) and direct presence probability calculation.
6. Analytic gradient and Hessian computation with symmetry and negative semidefiniteness guarantees.
7. Bounded one-dimensional and multi-dimensional concave optimization.
8. Rigorous KKT condition diagnostics, boundary saturation detection, and collinearity / singular Hessian reporting.
9. Exact and fast-screening candidate marginal evaluations.
10. Per-group semantic evidence support calculation with numerically guaranteed non-negative differences.
11. Complete-round budget semantics for deterministic greedy selection.
12. Full operation counting and bitwise-deterministic state serialization.

Pure Python standard library implementation. No third-party dependencies.
"""

import math
import json
import hashlib
from typing import Dict, List, Set, Tuple, Optional, Any, Sequence, Union


# ============================================================================
# Section 1: Centralized Numerical Tolerances & Constants
# ============================================================================

class NumericalTolerances:
    """Centralized, documented numerical tolerances for the Route 6.1 engine."""
    tol_g: float = 1e-7          # Stationarity gradient tolerance for 1D and joint solvers
    tol_x: float = 1e-7          # Step size / coordinate displacement tolerance
    tol_f: float = 1e-9          # Objective change tolerance
    tol_kkt: float = 1e-5        # Maximum residual threshold for KKT optimality certification
    tol_pivot: float = 1e-11     # Singularity pivot threshold in Gaussian elimination
    tol_prob_sum: float = 1e-9   # Probability distribution sum-to-1 tolerance
    tol_collinear: float = 1e-7  # Collinearity detection threshold (1.0 - cosine_similarity)

    def to_dict(self) -> Dict[str, float]:
        return {
            "tol_g": self.tol_g,
            "tol_x": self.tol_x,
            "tol_f": self.tol_f,
            "tol_kkt": self.tol_kkt,
            "tol_pivot": self.tol_pivot,
            "tol_prob_sum": self.tol_prob_sum,
            "tol_collinear": self.tol_collinear,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, float]) -> "NumericalTolerances":
        t = cls()
        t.tol_g = float(d.get("tol_g", t.tol_g))
        t.tol_x = float(d.get("tol_x", t.tol_x))
        t.tol_f = float(d.get("tol_f", t.tol_f))
        t.tol_kkt = float(d.get("tol_kkt", t.tol_kkt))
        t.tol_pivot = float(d.get("tol_pivot", t.tol_pivot))
        t.tol_prob_sum = float(d.get("tol_prob_sum", t.tol_prob_sum))
        t.tol_collinear = float(d.get("tol_collinear", t.tol_collinear))
        return t


# Default field weights for authored skill cards (Version 1.0.0)
DEFAULT_FIELD_WEIGHTS: Dict[str, float] = {
    "name": 4.0,
    "alias": 3.0,
    "capability": 2.0,
    "description": 1.0,
}
FIELD_WEIGHTS_VERSION: str = "1.0.0"


# ============================================================================
# Section 2: Numerically Stable Mathematical Helper Functions
# ============================================================================

def log1p_neg(p: float) -> float:
    """
    Compute ln(1 - p) stably for p in [0, 1).
    Raises ValueError if p is outside [0, 1).
    """
    if not (0.0 <= p < 1.0):
        raise ValueError(f"Probability p must be in [0, 1), got {p}")
    return math.log1p(-p)


def prob_to_intensity(b0: float) -> float:
    """
    Convert background presence probability b0 in (0, 1) to equivalent Poisson intensity:
    nu0 = -ln(1 - b0) = -log1p(-b0)
    """
    if not (0.0 < b0 < 1.0):
        raise ValueError(f"Background probability b0 must be strictly in (0, 1), got {b0}")
    return -math.log1p(-b0)


def intensity_to_prob(nu: float) -> float:
    """
    Convert Poisson intensity nu >= 0 to presence probability:
    p = 1 - exp(-nu) = -expm1(-nu)
    """
    if nu < 0.0:
        raise ValueError(f"Intensity nu must be nonnegative, got {nu}")
    if nu == 0.0:
        return 0.0
    if nu >= 37.0:
        return 1.0
    return -math.expm1(-nu)


def log_one_minus_exp_neg(x: float) -> float:
    """
    Compute ln(1 - e^(-x)) stably for x > 0.
    - For large x (x >= 37.0): 1 - e^(-x) ~ 1 - eps, so ln(1 - eps) ~ -e^(-x).
    - For tiny x (x < 1e-15 or when expm1 underflows): 1 - e^(-x) ~ x, so ln(x) is exact.
    - For moderate x: ln(-expm1(-x)).
    """
    if x <= 0.0:
        raise ValueError(f"Input x must be strictly positive, got {x}")
    if x >= 37.0:
        return -math.exp(-x)
    if x < 1e-15:
        return math.log(x)
    val = -math.expm1(-x)
    if val <= 0.0:
        return math.log(x)
    return math.log(val)


def one_over_expm1(x: float) -> float:
    """
    Compute 1 / (e^x - 1) stably for x > 0.
    - When x >= 37.0, 1 / (e^x - 1) ~ e^(-x).
    """
    if x <= 0.0:
        raise ValueError(f"Input x must be strictly positive, got {x}")
    if x >= 37.0:
        return math.exp(-x)
    em1 = math.expm1(x)
    if em1 <= 0.0:
        return 1.0 / x
    return 1.0 / em1


def exp_over_expm1_sq(x: float) -> float:
    """
    Compute e^x / (e^x - 1)^2 stably for x > 0.
    - For moderate x: (1 + expm1(x)) / (expm1(x)^2).
    - For large x (x >= 37.0): e^(-x).
    - For tiny x: ~ 1 / x^2.
    """
    if x <= 0.0:
        raise ValueError(f"Input x must be strictly positive, got {x}")
    if x >= 37.0:
        return math.exp(-x)
    em1 = math.expm1(x)
    if em1 <= 0.0:
        return 1.0 / (x * x)
    return (1.0 + em1) / (em1 * em1)


# ============================================================================
# Section 3: Small Dense Linear System Solver (Pure Python Standard Library)
# ============================================================================

def solve_linear_system(A: List[List[float]], b: List[float], eps: float = 1e-11) -> Optional[List[float]]:
    """
    Solve A x = b for dense square matrix A using Gaussian elimination
    with partial row pivoting. Pure Python standard library implementation.
    Returns None if matrix is singular (pivot < eps) or dimensions mismatch.
    """
    n = len(b)
    if n == 0:
        return []
    if len(A) != n or any(len(row) != n for row in A):
        raise ValueError(f"Matrix A dimensions ({len(A)}x{len(A[0]) if A else 0}) do not match vector b length ({n})")

    # Create augmented matrix [A | b]
    M = [[float(A[i][j]) for j in range(n)] + [float(b[i])] for i in range(n)]

    for col in range(n):
        # Find pivot
        max_val = abs(M[col][col])
        pivot_row = col
        for row in range(col + 1, n):
            val = abs(M[row][col])
            if val > max_val:
                max_val = val
                pivot_row = row

        if max_val < eps:
            return None  # Singular or rank-deficient

        # Swap rows
        if pivot_row != col:
            M[col], M[pivot_row] = M[pivot_row], M[col]

        pivot = M[col][col]
        # Eliminate below
        for row in range(col + 1, n):
            factor = M[row][col] / pivot
            for j in range(col, n + 1):
                M[row][j] -= factor * M[col][j]

    # Back substitution
    x = [0.0] * n
    for row in range(n - 1, -1, -1):
        s = M[row][n]
        for col in range(row + 1, n):
            s -= M[row][col] * x[col]
        x[row] = s / M[row][row]

    return x


def compute_matrix_conditioning(
    matrix: Sequence[Sequence[float]],
    tol: float = 1e-9
) -> Dict[str, Any]:
    """
    Compute deterministic row-rank and pivot conditioning proxy of a real matrix
    using Gaussian elimination with partial pivoting.
    Deterministic, pure Python standard library.
    """
    K = len(matrix)
    if K == 0:
        return {"rank": 0, "is_full_rank": True, "min_pivot": 0.0, "max_pivot": 0.0, "condition_proxy": 1.0}
    M = len(matrix[0])
    if M == 0:
        return {"rank": 0, "is_full_rank": True, "min_pivot": 0.0, "max_pivot": 0.0, "condition_proxy": 1.0}
    if any(len(row) != M for row in matrix):
        raise ValueError("All rows in matrix must have identical length")

    mat = [list(row) for row in matrix]
    rank = 0
    row = 0
    pivots: List[float] = []

    for col in range(M):
        if row >= K:
            break
        # Find pivot in current column
        max_val = abs(mat[row][col])
        pivot_row = row
        for r in range(row + 1, K):
            val = abs(mat[r][col])
            if val > max_val:
                max_val = val
                pivot_row = r
        if max_val < tol:
            continue
        # Swap rows
        if pivot_row != row:
            mat[row], mat[pivot_row] = mat[pivot_row], mat[row]
        pivot = mat[row][col]
        pivots.append(abs(pivot))
        # Eliminate below
        for r in range(row + 1, K):
            factor = mat[r][col] / pivot
            for c in range(col, M):
                mat[r][c] -= factor * mat[row][c]
        rank += 1
        row += 1

    max_p = max(pivots) if pivots else 0.0
    if rank < min(K, M):
        min_p = 0.0
        cond = float("inf")
    else:
        min_p = min(pivots) if pivots else 0.0
        cond = (max_p / min_p) if min_p > 0.0 else float("inf")

    return {
        "rank": rank,
        "is_full_rank": rank == min(K, M),
        "min_pivot": min_p,
        "max_pivot": max_p,
        "condition_proxy": cond
    }


def compute_matrix_rank(matrix: Sequence[Sequence[float]], tol: float = 1e-9) -> int:
    """
    Compute row-rank of a real matrix using Gaussian elimination with partial pivoting.
    Deterministic, pure Python standard library.
    """
    return int(compute_matrix_conditioning(matrix, tol=tol)["rank"])


# ============================================================================
# Section 4: Background Presence Model
# ============================================================================

class BackgroundModel:
    """
    Estimates and provides length-conditioned group-presence probabilities
    b0,g(L) = P(x_g = 1 | L, negative prompt) and their equivalent intensities nu0,g(L).
    
    Guarantees:
    - 0 < b0,g(L) < 1 strictly for all valid inputs via finite-sample Bayesian smoothing.
    - No conflation with card-smoothing prior R(g).
    """

    def __init__(
        self,
        vocabulary: Sequence[str],
        length_bins: Optional[Sequence[Tuple[int, int]]] = None,
        alpha: float = 0.5,
        beta: float = 0.5,
        default_b0: float = 0.001
    ):
        self.vocabulary = list(vocabulary)
        self.vocab_set = set(self.vocabulary)
        if not self.vocab_set:
            raise ValueError("Vocabulary cannot be empty")
        
        self.length_bins = list(length_bins) if length_bins is not None else [
            (0, 50),
            (50, 150),
            (150, 300),
            (300, 600),
            (600, 1_000_000)
        ]
        self.alpha = float(alpha)
        self.beta = float(beta)
        if self.alpha <= 0.0 or self.beta <= 0.0:
            raise ValueError(f"Smoothing pseudo-counts must be positive, got alpha={alpha}, beta={beta}")
        
        self.default_b0 = float(default_b0)
        if not (0.0 < self.default_b0 < 1.0):
            raise ValueError(f"default_b0 must be in (0, 1), got {default_b0}")

        # Bin stats: bin_idx -> {'n': int, 'counts': {group: int}}
        self.bin_stats: Dict[int, Dict[str, Any]] = {
            i: {"n": 0, "counts": {}} for i in range(len(self.length_bins))
        }

    def _get_bin_index(self, length: int) -> int:
        if length < 0:
            raise ValueError(f"Prompt length must be non-negative, got {length}")
        for idx, (low, high) in enumerate(self.length_bins):
            if low <= length < high:
                return idx
        return len(self.length_bins) - 1

    def fit_negative_prompts(self, negative_prompts: Sequence[Tuple[int, Set[str]]]) -> None:
        """
        Fit from training-fold negative prompts: list of (prompt_length, present_groups_set).
        """
        for bin_idx in self.bin_stats:
            self.bin_stats[bin_idx] = {"n": 0, "counts": {}}

        for length, groups in negative_prompts:
            if length < 0:
                raise ValueError(f"Negative prompt length must be non-negative, got {length}")
            bin_idx = self._get_bin_index(length)
            self.bin_stats[bin_idx]["n"] += 1
            b_counts = self.bin_stats[bin_idx]["counts"]
            for g in groups:
                if g in self.vocab_set:
                    b_counts[g] = b_counts.get(g, 0) + 1

    def get_b0(self, group: str, length: int) -> float:
        """
        Compute b0,g(L) using Beta-Binomial smoothing:
        (c_{g, j} + alpha) / (n_j + alpha + beta)
        
        Guaranteed: 0 < b0 < 1 strictly for all valid inputs because alpha > 0, beta > 0,
        c_gj >= 0, and n_j >= c_gj.
        """
        bin_idx = self._get_bin_index(length)
        stats = self.bin_stats[bin_idx]
        n_j = stats["n"]
        c_gj = stats["counts"].get(group, 0)

        if n_j == 0:
            # Fallback to prior expectation: alpha / (alpha + beta)
            b0 = self.alpha / (self.alpha + self.beta)
        else:
            b0 = (c_gj + self.alpha) / (n_j + self.alpha + self.beta)

        return b0

    def get_nu0(self, group: str, length: int) -> float:
        """Compute nu0,g(L) = -ln(1 - b0,g(L))."""
        b0 = self.get_b0(group, length)
        return prob_to_intensity(b0)

    def get_nu0_vector(self, groups: Sequence[str], length: int) -> Dict[str, float]:
        """Compute background intensities for a sequence of groups."""
        return {g: self.get_nu0(g, length) for g in groups}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "vocabulary": list(self.vocabulary),
            "length_bins": [list(b) for b in self.length_bins],
            "alpha": self.alpha,
            "beta": self.beta,
            "default_b0": self.default_b0,
            "bin_stats": {
                str(k): {"n": v["n"], "counts": dict(sorted(v["counts"].items()))}
                for k, v in sorted(self.bin_stats.items())
            }
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "BackgroundModel":
        model = cls(
            vocabulary=d["vocabulary"],
            length_bins=[(b[0], b[1]) for b in d["length_bins"]],
            alpha=d["alpha"],
            beta=d["beta"],
            default_b0=d["default_b0"]
        )
        for k_str, stat in d.get("bin_stats", {}).items():
            k = int(k_str)
            if k in model.bin_stats:
                model.bin_stats[k] = {"n": stat["n"], "counts": dict(stat.get("counts", {}))}
        return model


# ============================================================================
# Section 5: Card Smoother & Distribution Engine
# ============================================================================

class CardSmoother:
    """
    Computes smoothed skill-card probability distributions:
    Q_c(g) = (n_c(g) + mu_c * R(g)) / (N_c + mu_c)
    where:
    - R(g) is a normalized card-smoothing prior over V.
    - n_c(g) = sum_f w_f * tf_{c, f}(g)
    - N_c = sum_{g in V} n_c(g)
    - mu_c = max(mu, N_min - N_c)
    """

    def __init__(
        self,
        vocabulary: Sequence[str],
        prior_R: Optional[Dict[str, float]] = None,
        mu: float = 1.0,
        N_min: float = 10.0,
        tolerance: float = 1e-9
    ):
        self.vocabulary = list(vocabulary)
        self.vocab_set = set(self.vocabulary)
        self.V_size = len(self.vocabulary)
        if self.V_size == 0:
            raise ValueError("Vocabulary cannot be empty")
        
        self.mu = float(mu)
        self.N_min = float(N_min)
        self.tolerance = float(tolerance)
        if self.mu <= 0.0 or self.N_min <= 0.0:
            raise ValueError(f"mu and N_min must be positive, got mu={mu}, N_min={N_min}")

        if prior_R is None:
            # Uniform prior over canonical vocabulary
            uniform_val = 1.0 / self.V_size
            self.R = {g: uniform_val for g in self.vocabulary}
        else:
            self.R = {g: float(prior_R.get(g, 0.0)) for g in self.vocabulary}
            total_r = sum(self.R.values())
            if abs(total_r - 1.0) > self.tolerance:
                raise ValueError(f"Card smoothing prior R must sum to 1.0, got {total_r}")
            for g, val in self.R.items():
                if val <= 0.0:
                    raise ValueError(f"Prior R({g}) must be strictly positive, got {val}")

    @staticmethod
    def compute_feature_counts(
        authored_fields: Dict[str, Dict[str, float]],
        field_weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """
        Compute weighted feature counts n_c(g) = sum_f w_f * tf_{c, f}(g).
        Validates that field weights are positive, explicit, and versioned.
        """
        weights = DEFAULT_FIELD_WEIGHTS if field_weights is None else field_weights
        for f, w in weights.items():
            if w <= 0.0 or not math.isfinite(w):
                raise ValueError(f"Field weight for '{f}' must be strictly positive and finite, got {w}")

        feature_counts: Dict[str, float] = {}
        for field_name, term_counts in authored_fields.items():
            w = weights.get(field_name, 1.0)
            for group, count in term_counts.items():
                if count < 0.0:
                    raise ValueError(f"Term count for group '{group}' in field '{field_name}' must be non-negative, got {count}")
                feature_counts[group] = feature_counts.get(group, 0.0) + w * count

        return feature_counts

    def smooth_card(self, feature_counts: Dict[str, float]) -> Dict[str, float]:
        """
        Compute smoothed distribution Q_c(g) for a component.
        Empty skill cards or non-positive total counts raise ValueError.
        """
        for g, count in feature_counts.items():
            if count < 0.0:
                raise ValueError(f"Feature count for '{g}' must be non-negative, got {count}")

        N_c = sum(feature_counts.get(g, 0.0) for g in self.vocabulary)
        if N_c <= 0.0:
            raise ValueError("Empty skill card: total feature count N_c must be strictly positive")

        mu_c = max(self.mu, self.N_min - N_c)
        denom = N_c + mu_c

        Q_c: Dict[str, float] = {}
        for g in self.vocabulary:
            n_cg = feature_counts.get(g, 0.0)
            Q_c[g] = (n_cg + mu_c * self.R[g]) / denom

        total_q = sum(Q_c.values())
        if abs(total_q - 1.0) > self.tolerance:
            raise ValueError(f"Smoothed distribution Q_c sum {total_q} deviates from 1.0 beyond tolerance")

        return Q_c

    def to_dict(self) -> Dict[str, Any]:
        return {
            "vocabulary": list(self.vocabulary),
            "prior_R": dict(sorted(self.R.items())),
            "mu": self.mu,
            "N_min": self.N_min,
            "tolerance": self.tolerance,
            "field_weights_version": FIELD_WEIGHTS_VERSION,
            "default_field_weights": dict(sorted(DEFAULT_FIELD_WEIGHTS.items()))
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "CardSmoother":
        return cls(
            vocabulary=d["vocabulary"],
            prior_R=d.get("prior_R"),
            mu=d.get("mu", 1.0),
            N_min=d.get("N_min", 10.0),
            tolerance=d.get("tolerance", 1e-9)
        )


# ============================================================================
# Section 6: Presence Model (Composite Likelihood, Gradient, Hessian)
# ============================================================================

class PresenceModel:
    """
    Computes composite log-likelihood score Lambda, analytic gradient, analytic Hessian,
    direct presence probabilities P(x_g = 1 | S), and full binary presence log-likelihoods.
    """

    def __init__(self):
        self.eval_objective_count = 0
        self.eval_gradient_count = 0
        self.eval_hessian_count = 0

    def compute_presence_probabilities(
        self,
        X: Sequence[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, float]:
        """
        Compute marginal presence probability for each group:
        P(x_g = 1 | S, L) = 1 - e^(-nu_g) = -expm1(-nu_g)
        where nu_g = nu_0,g + sum_{c in S} kappa_c * Q_c(g).
        """
        probs: Dict[str, float] = {}
        for g in X:
            nu_0g = nu0[g]
            nu_g = nu_0g + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(components, kappas))
            probs[g] = intensity_to_prob(nu_g)
        return probs

    def compute_full_binary_log_likelihood(
        self,
        V: Sequence[str],
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> float:
        """
        Compute unsimplified complete binary presence/absence log-likelihood ratio:
        sum_{g in X} ln( (1 - e^(-nu_g)) / (1 - e^(-nu_0g)) )
        + sum_{g not in X} ln( e^(-nu_g) / e^(-nu_0g) )
        """
        val = 0.0
        for g in V:
            nu_0g = nu0[g]
            nu_g = nu_0g + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(components, kappas))
            if g in X:
                val += (log_one_minus_exp_neg(nu_g) - log_one_minus_exp_neg(nu_0g))
            else:
                val += (-(nu_g - nu_0g))
        return val

    def compute_objective(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> float:
        """
        Evaluate composite log-likelihood score Lambda(S, kappa):
        Lambda(S, kappa) = sum_{g in X} [ ln(1 - e^(-nu_g)) - ln(1 - e^(-nu_0,g)) ]
                           - sum_{c in S} kappa_c * (1 - M_c)
        where M_c = sum_{g in X} Q_c(g).
        """
        self.eval_objective_count += 1
        K = len(components)
        if len(kappas) != K:
            raise ValueError(f"Components length {K} does not match kappas length {len(kappas)}")

        # Linear penalty term: sum_c kappa_c * (1 - M_c)
        penalty = 0.0
        for c, k in zip(components, kappas):
            if k < 0.0:
                raise ValueError(f"Intensity kappa_{c} must be non-negative, got {k}")
            Q_c = Q_matrix[c]
            M_c = sum(Q_c.get(g, 0.0) for g in X)
            penalty += k * (1.0 - M_c)

        # Present groups log ratio
        present_log_ratio = 0.0
        for g in X:
            nu_0g = nu0[g]
            nu_g = nu_0g + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(components, kappas))
            log_num = log_one_minus_exp_neg(nu_g)
            log_den = log_one_minus_exp_neg(nu_0g)
            present_log_ratio += (log_num - log_den)

        return present_log_ratio - penalty

    def compute_gradient(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> List[float]:
        """
        Analytic gradient dLambda / dkappa_c:
        dLambda / dkappa_c = sum_{g in X} Q_c(g) / (e^(nu_g) - 1) - (1 - M_c)
        """
        self.eval_gradient_count += 1
        K = len(components)
        if len(kappas) != K:
            raise ValueError(f"Components length {K} does not match kappas length {len(kappas)}")

        nu_map = {
            g: nu0[g] + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(components, kappas))
            for g in X
        }
        inv_expm1_map = {g: one_over_expm1(nu_map[g]) for g in X}

        grad = [0.0] * K
        for i, c in enumerate(components):
            Q_c = Q_matrix[c]
            M_c = sum(Q_c.get(g, 0.0) for g in X)
            term_present = sum(Q_c.get(g, 0.0) * inv_expm1_map[g] for g in X)
            grad[i] = term_present - (1.0 - M_c)

        return grad

    def compute_hessian(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> List[List[float]]:
        """
        Analytic Hessian matrix H_{cd} = d^2 Lambda / (dkappa_c dkappa_d):
        H_{cd} = -sum_{g in X} Q_c(g) Q_d(g) * e^(nu_g) / (e^(nu_g) - 1)^2
        """
        self.eval_hessian_count += 1
        K = len(components)
        if len(kappas) != K:
            raise ValueError(f"Components length {K} does not match kappas length {len(kappas)}")

        w_map = {}
        for g in X:
            nu_g = nu0[g] + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(components, kappas))
            w_map[g] = exp_over_expm1_sq(nu_g)

        H = [[0.0] * K for _ in range(K)]
        for i in range(K):
            c_i = components[i]
            Q_i = Q_matrix[c_i]
            for j in range(i, K):
                c_j = components[j]
                Q_j = Q_matrix[c_j]
                val = -sum(Q_i.get(g, 0.0) * Q_j.get(g, 0.0) * w_map[g] for g in X)
                H[i][j] = val
                H[j][i] = val  # Symmetry

        return H


# ============================================================================
# Section 7: Bounded Concave Optimizers (1D and Multi-D)
# ============================================================================

class Optimizer:
    """
    Solves box-constrained concave maximization:
    max_{kappa in [0, kappa_max]^K} Lambda(S, kappa)
    
    Provides:
    - 1D Bounded Solver (Hybrid Bracketed Newton-Raphson + Bisection).
    - Multi-D Coordinate Descent (Monotonic, deterministic, singular-safe).
    - Multi-D Projected Damped Newton with Armijo line search.
    - KKT condition verification, collinearity detection, and boundary saturation diagnostics.
    """

    def __init__(
        self,
        presence_model: PresenceModel,
        kappa_max: float = 50.0,
        tolerances: Optional[NumericalTolerances] = None,
        max_iter_1d: int = 50,
        max_iter_joint: int = 100
    ):
        self.model = presence_model
        self.kappa_max = float(kappa_max)
        self.tolerances = tolerances if tolerances is not None else NumericalTolerances()
        self.tol_g = self.tolerances.tol_g
        self.tol_x = self.tolerances.tol_x
        self.tol_f = self.tolerances.tol_f
        self.max_iter_1d = int(max_iter_1d)
        self.max_iter_joint = int(max_iter_joint)

        self.solve_1d_count = 0
        self.solve_joint_count = 0
        self.linear_solve_count = 0

    def _eval_1d_derivatives(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        Q_c: Dict[str, float],
        M_c: float,
        k: float
    ) -> Tuple[float, float]:
        """Fast single-pass computation of 1D gradient and Hessian."""
        self.model.eval_gradient_count += 1
        self.model.eval_hessian_count += 1
        g_val = -(1.0 - M_c)
        h_val = 0.0
        for g in X:
            q = Q_c.get(g, 0.0)
            if q > 0.0:
                nu_g = nu0[g] + k * q
                inv = one_over_expm1(nu_g)
                w = exp_over_expm1_sq(nu_g)
                g_val += q * inv
                h_val -= (q * q) * w
        return g_val, h_val

    def optimize_1d(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        component: str,
        Q_c: Dict[str, float],
        kappa_init: float = 0.0
    ) -> Tuple[float, float, Dict[str, Any]]:
        """
        Solve 1D bounded problem: max_{kappa in [0, kappa_max]} Lambda({component}, kappa).
        Returns (kappa_opt, lambda_opt, diagnostics).
        """
        self.solve_1d_count += 1
        comp_list = [component]
        Q_mat = {component: Q_c}
        M_c = sum(Q_c.get(g, 0.0) for g in X)

        # Check gradient at lower bound 0.0
        g_0, _ = self._eval_1d_derivatives(X, nu0, Q_c, M_c, 0.0)
        if g_0 <= 0.0:
            val_0 = self.model.compute_objective(X, nu0, comp_list, [0.0], Q_mat)
            return 0.0, val_0, {
                "converged": True,
                "iterations": 0,
                "boundary": "lower_zero",
                "grad": g_0,
                "kkt_residual": max(0.0, g_0)
            }

        # Check gradient at upper bound kappa_max
        g_max, _ = self._eval_1d_derivatives(X, nu0, Q_c, M_c, self.kappa_max)
        if g_max >= 0.0:
            val_max = self.model.compute_objective(X, nu0, comp_list, [self.kappa_max], Q_mat)
            return self.kappa_max, val_max, {
                "converged": True,
                "iterations": 0,
                "boundary": "upper_saturation",
                "grad": g_max,
                "kkt_residual": abs(min(0.0, g_max))
            }

        # Unique root of dLambda/dkappa = 0 exists in (0, kappa_max)
        low = 0.0
        high = self.kappa_max
        k = max(low, min(high, float(kappa_init)))
        if k <= low or k >= high:
            k = 0.5 * (low + high)

        iters = 0
        final_g = g_0
        while iters < self.max_iter_1d:
            iters += 1
            g, H = self._eval_1d_derivatives(X, nu0, Q_c, M_c, k)
            final_g = g
            if abs(g) < self.tol_g or (high - low) < self.tol_x:
                break

            # Update bracket
            if g > 0.0:
                low = k
            else:
                high = k

            # Try Newton step: Delta k = -g / H
            step_accepted = False
            if H < -1e-12:
                newton_k = k - g / H
                if low < newton_k < high:
                    k = newton_k
                    step_accepted = True

            # If Newton leaves bracket or step rejected, use bisection
            if not step_accepted:
                k = 0.5 * (low + high)

        val = self.model.compute_objective(X, nu0, comp_list, [k], Q_mat)
        return k, val, {
            "converged": iters < self.max_iter_1d,
            "iterations": iters,
            "boundary": "interior",
            "grad": final_g,
            "kkt_residual": abs(final_g)
        }

    def check_kkt(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Verify Karush-Kuhn-Tucker (KKT) stationarity and complementarity for box-constrained
        maximization: max_{kappa in [0, kappa_max]^K} Lambda(S, kappa).
        
        Also detects singular Hessians and collinear component pairs on X.
        """
        grad = self.model.compute_gradient(X, nu0, components, kappas, Q_matrix)
        residuals = []
        bound_statuses = []

        for c, k, g in zip(components, kappas, grad):
            if k <= 1e-9:
                res = max(0.0, g)
                bound_statuses.append("LOWER_BOUND")
            elif k >= self.kappa_max - 1e-9:
                res = abs(min(0.0, g))
                bound_statuses.append("UPPER_BOUND")
            else:
                res = abs(g)
                bound_statuses.append("INTERIOR")
            residuals.append(res)

        max_residual = max(residuals) if residuals else 0.0
        is_satisfied = max_residual <= self.tolerances.tol_kkt

        # Check for pairwise collinearity among active components on present groups X
        K = len(components)
        X_sorted = sorted(X)
        collinear_pairs = []
        for i in range(K):
            c_i = components[i]
            norm_i = math.sqrt(sum(Q_matrix[c_i].get(g, 0.0) ** 2 for g in X))
            for j in range(i + 1, K):
                c_j = components[j]
                norm_j = math.sqrt(sum(Q_matrix[c_j].get(g, 0.0) ** 2 for g in X))
                if norm_i > 0 and norm_j > 0:
                    dot = sum(Q_matrix[c_i].get(g, 0.0) * Q_matrix[c_j].get(g, 0.0) for g in X)
                    cos_sim = dot / (norm_i * norm_j)
                    if cos_sim >= 1.0 - self.tolerances.tol_collinear:
                        collinear_pairs.append({
                            "comp_a": c_i,
                            "comp_b": c_j,
                            "cosine_similarity": cos_sim
                        })

        # Deterministic matrix rank and conditioning check of component distributions restricted to observed groups X
        if K > 0 and len(X_sorted) > 0:
            comp_matrix = [
                [Q_matrix[c].get(g, 0.0) for g in X_sorted]
                for c in components
            ]
            cond_diag = compute_matrix_conditioning(comp_matrix, tol=self.tolerances.tol_pivot)
            effective_rank = cond_diag["rank"]
            condition_proxy = cond_diag["condition_proxy"]
        else:
            effective_rank = 0
            condition_proxy = 1.0

        is_rank_deficient = (effective_rank < K)
        is_singular = len(collinear_pairs) > 0 or is_rank_deficient or (K > len(X))

        return {
            "kkt_satisfied": is_satisfied,
            "max_residual": max_residual,
            "residuals": residuals,
            "gradients": grad,
            "bound_statuses": bound_statuses,
            "singular_hessian": is_singular,
            "rank_deficient": is_rank_deficient,
            "effective_rank": effective_rank,
            "condition_proxy": condition_proxy,
            "collinear_pairs": collinear_pairs
        }

    def optimize_joint_coordinate_descent(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        Q_matrix: Dict[str, Dict[str, float]],
        kappas_init: Optional[Sequence[float]] = None
    ) -> Tuple[List[float], float, Dict[str, Any]]:
        """
        Coordinate Descent for joint optimization.
        Monotonically improves Lambda, perfectly stable under singular or collinear Hessians.
        Periodically resynchronizes nu_map to eliminate any floating-point accumulation drift.
        """
        self.solve_joint_count += 1
        K = len(components)
        if K == 0:
            return [], 0.0, {"converged": True, "iterations": 0}

        kappas = [0.0] * K if kappas_init is None else [max(0.0, min(self.kappa_max, float(k))) for k in kappas_init]
        prev_val = self.model.compute_objective(X, nu0, components, kappas, Q_matrix)

        def recompute_nu_map(current_k: List[float]) -> Dict[str, float]:
            return {
                g: nu0[g] + sum(current_k[j] * Q_matrix[components[j]].get(g, 0.0) for j in range(K))
                for g in X
            }

        nu_map = recompute_nu_map(kappas)
        iters = 0
        converged = False

        while iters < self.max_iter_joint:
            iters += 1
            max_delta_k = 0.0

            # Periodically re-sync nu_map every 10 iterations to eliminate drift
            if iters % 10 == 0:
                nu_map = recompute_nu_map(kappas)

            for i in range(K):
                c_i = components[i]
                Q_i = Q_matrix[c_i]
                ki_old = kappas[i]

                # nu_eff without component i (clamped to nu0 to eliminate subtraction cancellation on tiny nu0)
                nu_eff = {g: max(nu0[g], nu_map[g] - ki_old * Q_i.get(g, 0.0)) for g in X}

                # Optimize 1D for coordinate i
                k_opt, _, _ = self.optimize_1d(X, nu_eff, c_i, Q_i, kappa_init=ki_old)
                diff = abs(k_opt - ki_old)
                if diff > max_delta_k:
                    max_delta_k = diff

                delta_k = k_opt - ki_old
                if delta_k != 0.0:
                    for g in X:
                        nu_map[g] += delta_k * Q_i.get(g, 0.0)
                kappas[i] = k_opt

            curr_val = self.model.compute_objective(X, nu0, components, kappas, Q_matrix)
            val_diff = curr_val - prev_val
            prev_val = curr_val

            if max_delta_k < self.tol_x or abs(val_diff) < self.tol_f:
                converged = True
                break

        # Final re-sync
        nu_map = recompute_nu_map(kappas)
        final_val = self.model.compute_objective(X, nu0, components, kappas, Q_matrix)
        kkt_diag = self.check_kkt(X, nu0, components, kappas, Q_matrix)

        return kappas, final_val, {
            "converged": converged,
            "iterations": iters,
            "method": "coordinate_descent",
            "kkt": kkt_diag
        }

    def optimize_joint_projected_newton(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        Q_matrix: Dict[str, Dict[str, float]],
        kappas_init: Optional[Sequence[float]] = None,
        damping: float = 1e-4
    ) -> Tuple[List[float], float, Dict[str, Any]]:
        """
        Projected Damped Newton with Armijo backtracking line search.
        Quadratic convergence near interior optimum, with fallback regularization for singular cases.
        """
        self.solve_joint_count += 1
        K = len(components)
        if K == 0:
            return [], 0.0, {"converged": True, "iterations": 0}

        kappas = [0.0] * K if kappas_init is None else [max(0.0, min(self.kappa_max, float(k))) for k in kappas_init]
        curr_val = self.model.compute_objective(X, nu0, components, kappas, Q_matrix)

        iters = 0
        converged = False

        while iters < self.max_iter_joint:
            iters += 1
            grad = self.model.compute_gradient(X, nu0, components, kappas, Q_matrix)
            H = self.model.compute_hessian(X, nu0, components, kappas, Q_matrix)

            # Check KKT stationarity
            kkt_check = self.check_kkt(X, nu0, components, kappas, Q_matrix)
            if kkt_check["kkt_satisfied"] and kkt_check["max_residual"] < self.tol_g:
                converged = True
                break

            # Add damping to negative Hessian (-H + lambda * I)
            A = [[-H[i][j] + (damping if i == j else 0.0) for j in range(K)] for i in range(K)]
            self.linear_solve_count += 1
            step = solve_linear_system(A, grad, eps=self.tolerances.tol_pivot)

            if step is None or any(not math.isfinite(s) for s in step):
                # Fallback to gradient ascent step if Hessian solve fails
                step = [grad[i] for i in range(K)]

            # Armijo backtracking line search along projected step
            dir_deriv = sum(step[i] * grad[i] for i in range(K))
            alpha = 1.0
            step_accepted = False
            best_k = kappas
            best_v = curr_val
            c1 = 1e-4

            for _ in range(25):
                cand_k = [max(0.0, min(self.kappa_max, kappas[i] + alpha * step[i])) for i in range(K)]
                cand_val = self.model.compute_objective(X, nu0, components, cand_k, Q_matrix)
                target_val = curr_val + c1 * alpha * max(0.0, dir_deriv)

                if cand_val > target_val or (dir_deriv <= 0 and cand_val > curr_val + 1e-15):
                    best_k = cand_k
                    best_v = cand_val
                    step_accepted = True
                    break
                alpha *= 0.5

            if not step_accepted:
                break

            max_delta = max(abs(best_k[i] - kappas[i]) for i in range(K))
            kappas = best_k
            curr_val = best_v

            if max_delta < self.tol_x:
                converged = True
                break

        final_kkt = self.check_kkt(X, nu0, components, kappas, Q_matrix)
        return kappas, curr_val, {
            "converged": converged or final_kkt["kkt_satisfied"],
            "iterations": iters,
            "method": "projected_damped_newton",
            "kkt": final_kkt
        }

    def optimize_joint(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        Q_matrix: Dict[str, Dict[str, float]],
        kappas_init: Optional[Sequence[float]] = None
    ) -> Tuple[List[float], float, Dict[str, Any]]:
        """
        Canonical joint optimizer: runs Coordinate Descent as default robust baseline.
        Deterministic, monotonic, and numerically guaranteed.
        """
        return self.optimize_joint_coordinate_descent(X, nu0, components, Q_matrix, kappas_init)


# ============================================================================
# Section 8: Candidate Marginal Evaluator & Support Engine
# ============================================================================

class CandidateScorer:
    """
    Computes:
    1. Exact refitted marginal score: Delta(s | S) = Lambda*(S U {s}) - Lambda*(S)
    2. Fixed-parameter candidate screening score: Delta_tilde(s | S)
    3. Per-group contribution: c(g, s)
    4. Distinct evidence group support: Support(s) = #{g in X : c(g, s) >= delta}
    5. Complete-round budgeted greedy selection step.
    """

    def __init__(self, optimizer: Optimizer, default_delta: float = 0.5):
        self.optimizer = optimizer
        self.model = optimizer.model
        self.default_delta = float(default_delta)

    def exact_marginal(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        candidate: str,
        Q_matrix: Dict[str, Dict[str, float]],
        fitted_kappas_S: Optional[Sequence[float]] = None
    ) -> Tuple[float, float, List[float], Dict[str, Any]]:
        """
        Exact marginal score:
        Delta(candidate | S) = Lambda*(S U {candidate}) - Lambda*(S)
        
        Returns:
        (delta_exact, lambda_star_new, new_kappas, diagnostics)
        """
        if len(S) == 0:
            lambda_star_S = 0.0
        else:
            if fitted_kappas_S is not None:
                lambda_star_S = self.model.compute_objective(X, nu0, S, fitted_kappas_S, Q_matrix)
            else:
                _, lambda_star_S, _ = self.optimizer.optimize_joint(X, nu0, S, Q_matrix)

        new_S = list(S) + [candidate]
        init_k = (list(fitted_kappas_S) + [0.0]) if fitted_kappas_S is not None else None

        new_kappas, lambda_star_new, diag = self.optimizer.optimize_joint(X, nu0, new_S, Q_matrix, init_k)
        delta_exact = lambda_star_new - lambda_star_S

        return delta_exact, lambda_star_new, new_kappas, diag

    def screening_marginal(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        fitted_kappas_S: Sequence[float],
        candidate: str,
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Tuple[float, float, Dict[str, Any]]:
        """
        Cheaper candidate screening marginal keeping existing parameters fixed:
        Delta_tilde(s | S) = max_{kappa_s} Lambda(S U {s}, (kappa_S*, kappa_s)) - Lambda(S, kappa_S*)
        """
        lambda_star_S = self.model.compute_objective(X, nu0, S, fitted_kappas_S, Q_matrix)

        nu_eff = {
            g: nu0[g] + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(S, fitted_kappas_S))
            for g in X
        }

        k_s, _, diag = self.optimizer.optimize_1d(X, nu_eff, candidate, Q_matrix[candidate])

        combined_S = list(S) + [candidate]
        combined_k = list(fitted_kappas_S) + [k_s]
        lambda_screening = self.model.compute_objective(X, nu0, combined_S, combined_k, Q_matrix)

        delta_tilde = lambda_screening - lambda_star_S
        return delta_tilde, k_s, diag

    def per_group_contributions(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        kappas: Sequence[float],
        component: str,
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, float]:
        """
        Per-group contribution c(g, s) when component s is removed fixing all other parameters:
        c(g, s) = ln( (1 - e^(-nu_g)) / (1 - e^(-nu_without)) )
        where nu_without = nu_0g + sum_{c in S, c != s} kappa_c * Q_c(g).
        
        Guaranteed: nu_without >= nu_0g > 0 by direct summation, eliminating subtraction cancellation.
        """
        if component not in S:
            raise ValueError(f"Component '{component}' is not in active set S={S}")

        c_gs: Dict[str, float] = {}
        for g in X:
            nu_0g = nu0[g]
            nu_g = nu_0g + sum(k * Q_matrix[c].get(g, 0.0) for c, k in zip(S, kappas))
            other_intensity = sum(
                k * Q_matrix[c].get(g, 0.0)
                for c, k in zip(S, kappas)
                if c != component
            )
            nu_without = nu_0g + other_intensity

            log_num = log_one_minus_exp_neg(nu_g)
            log_den = log_one_minus_exp_neg(nu_without)
            diff = log_num - log_den
            c_gs[g] = max(0.0, diff)

        return c_gs

    def compute_support(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        kappas: Sequence[float],
        component: str,
        Q_matrix: Dict[str, Dict[str, float]],
        delta: Optional[float] = None
    ) -> int:
        """Support(s) = #{g in X : c(g, s) >= delta}."""
        threshold = self.default_delta if delta is None else float(delta)
        c_map = self.per_group_contributions(X, nu0, S, kappas, component, Q_matrix)
        count = sum(1 for c_val in c_map.values() if c_val >= threshold)
        return count

    def check_round_budget(
        self,
        elapsed_ms: float,
        budget_ms: float,
        estimated_next_round_cost_ms: float
    ) -> bool:
        """
        Complete-round budget check: returns True if sufficient budget remains
        to complete an entire candidate scan + joint fit round.
        """
        return (elapsed_ms + estimated_next_round_cost_ms) <= budget_ms

    def check_companion_admission(
        self,
        marginal_delta: float,
        support_count: int,
        min_support: int = 2
    ) -> bool:
        """
        Evaluate companion acceptance rule:
        Default (Authoritative): delta > 0.0 and support >= 2
        Ablation: delta > 0.0 and support >= min_support
        """
        return marginal_delta > 0.0 and support_count >= min_support


# ============================================================================
# Section 9: Top-Level Unified Mathematical Engine Facade
# ============================================================================

class Route6MathEngine:
    """
    Unified Route 6.1 Mathematical Engine.
    Encapsulates BackgroundModel, CardSmoother, PresenceModel, Optimizer, and CandidateScorer.
    Provides complete state reporting, operation counts, and bitwise deterministic serialization.
    """

    def __init__(
        self,
        vocabulary: Sequence[str],
        prior_R: Optional[Dict[str, float]] = None,
        mu: float = 1.0,
        N_min: float = 10.0,
        kappa_max: float = 50.0,
        default_delta: float = 0.5,
        default_b0: float = 0.001,
        tolerances: Optional[NumericalTolerances] = None
    ):
        self.vocabulary = list(vocabulary)
        self.tolerances = tolerances if tolerances is not None else NumericalTolerances()
        self.background_model = BackgroundModel(
            self.vocabulary,
            default_b0=default_b0
        )
        self.card_smoother = CardSmoother(
            self.vocabulary,
            prior_R=prior_R,
            mu=mu,
            N_min=N_min,
            tolerance=self.tolerances.tol_prob_sum
        )
        self.presence_model = PresenceModel()
        self.optimizer = Optimizer(
            self.presence_model,
            kappa_max=kappa_max,
            tolerances=self.tolerances
        )
        self.scorer = CandidateScorer(
            self.optimizer,
            default_delta=default_delta
        )

    # Top-level unified facade methods
    def get_nu0(self, group: str, length: int) -> float:
        return self.background_model.get_nu0(group, length)

    def smooth_card(self, feature_counts: Dict[str, float]) -> Dict[str, float]:
        return self.card_smoother.smooth_card(feature_counts)

    def compute_feature_counts(
        self,
        authored_fields: Dict[str, Dict[str, float]],
        field_weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        return self.card_smoother.compute_feature_counts(authored_fields, field_weights)

    def evaluate_objective(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> float:
        return self.presence_model.compute_objective(X, nu0, components, kappas, Q_matrix)

    def evaluate_presence_prob(
        self,
        X: Sequence[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, float]:
        return self.presence_model.compute_presence_probabilities(X, nu0, components, kappas, Q_matrix)

    def optimize_1d(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        component: str,
        Q_c: Dict[str, float],
        kappa_init: float = 0.0
    ) -> Tuple[float, float, Dict[str, Any]]:
        return self.optimizer.optimize_1d(X, nu0, component, Q_c, kappa_init)

    def optimize_joint(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        Q_matrix: Dict[str, Dict[str, float]],
        kappas_init: Optional[Sequence[float]] = None
    ) -> Tuple[List[float], float, Dict[str, Any]]:
        return self.optimizer.optimize_joint(X, nu0, components, Q_matrix, kappas_init)

    def exact_marginal(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        candidate: str,
        Q_matrix: Dict[str, Dict[str, float]],
        fitted_kappas_S: Optional[Sequence[float]] = None
    ) -> Tuple[float, float, List[float], Dict[str, Any]]:
        return self.scorer.exact_marginal(X, nu0, S, candidate, Q_matrix, fitted_kappas_S)

    def screening_marginal(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        fitted_kappas_S: Sequence[float],
        candidate: str,
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Tuple[float, float, Dict[str, Any]]:
        return self.scorer.screening_marginal(X, nu0, S, fitted_kappas_S, candidate, Q_matrix)

    def compute_support(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        kappas: Sequence[float],
        component: str,
        Q_matrix: Dict[str, Dict[str, float]],
        delta: Optional[float] = None
    ) -> int:
        return self.scorer.compute_support(X, nu0, S, kappas, component, Q_matrix, delta)

    def per_group_contributions(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        S: Sequence[str],
        kappas: Sequence[float],
        component: str,
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, float]:
        return self.scorer.per_group_contributions(X, nu0, S, kappas, component, Q_matrix)

    def check_companion_admission(
        self,
        marginal_delta: float,
        support_count: int,
        min_support: int = 2
    ) -> bool:
        """Evaluate companion acceptance rule with default min_support=2."""
        return self.scorer.check_companion_admission(marginal_delta, support_count, min_support)

    def check_kkt(
        self,
        X: Set[str],
        nu0: Dict[str, float],
        components: Sequence[str],
        kappas: Sequence[float],
        Q_matrix: Dict[str, Dict[str, float]]
    ) -> Dict[str, Any]:
        return self.optimizer.check_kkt(X, nu0, components, kappas, Q_matrix)

    def get_operation_counts(self) -> Dict[str, int]:
        """Return counts of all mathematical operations executed by the engine."""
        return {
            "eval_objective_count": self.presence_model.eval_objective_count,
            "eval_gradient_count": self.presence_model.eval_gradient_count,
            "eval_hessian_count": self.presence_model.eval_hessian_count,
            "solve_1d_count": self.optimizer.solve_1d_count,
            "solve_joint_count": self.optimizer.solve_joint_count,
            "linear_solve_count": self.optimizer.linear_solve_count
        }

    def reset_operation_counts(self) -> None:
        """Reset operation counters."""
        self.presence_model.eval_objective_count = 0
        self.presence_model.eval_gradient_count = 0
        self.presence_model.eval_hessian_count = 0
        self.optimizer.solve_1d_count = 0
        self.optimizer.solve_joint_count = 0
        self.optimizer.linear_solve_count = 0

    # Deterministic serialization methods
    def to_dict(self) -> Dict[str, Any]:
        """Serialize complete engine configuration and model state to deterministic dictionary."""
        return {
            "engine_version": "6.1.0",
            "vocabulary": list(self.vocabulary),
            "tolerances": self.tolerances.to_dict(),
            "background_model": self.background_model.to_dict(),
            "card_smoother": self.card_smoother.to_dict(),
            "optimizer": {
                "kappa_max": self.optimizer.kappa_max,
                "max_iter_1d": self.optimizer.max_iter_1d,
                "max_iter_joint": self.optimizer.max_iter_joint
            },
            "scorer": {
                "default_delta": self.scorer.default_delta
            },
            "operation_counts": self.get_operation_counts()
        }

    def to_json(self, indent: Optional[int] = 2) -> str:
        """
        Serialize complete engine state to canonical, bitwise-deterministic JSON.
        Keys are sorted deterministically.
        """
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Route6MathEngine":
        """Reconstruct engine instance from dictionary."""
        tolerances = NumericalTolerances.from_dict(d.get("tolerances", {}))
        bg_d = d.get("background_model", {})
        smoother_d = d.get("card_smoother", {})
        opt_d = d.get("optimizer", {})
        scorer_d = d.get("scorer", {})

        engine = cls(
            vocabulary=d["vocabulary"],
            prior_R=smoother_d.get("prior_R"),
            mu=smoother_d.get("mu", 1.0),
            N_min=smoother_d.get("N_min", 10.0),
            kappa_max=opt_d.get("kappa_max", 50.0),
            default_delta=scorer_d.get("default_delta", 0.5),
            default_b0=bg_d.get("default_b0", 0.001),
            tolerances=tolerances
        )
        if "bin_stats" in bg_d:
            engine.background_model = BackgroundModel.from_dict(bg_d)
        return engine

    @classmethod
    def from_json(cls, json_str: str) -> "Route6MathEngine":
        """Reconstruct engine instance from JSON string."""
        return cls.from_dict(json.loads(json_str))

    def compute_state_hash(self) -> str:
        """Compute bitwise reproducible SHA256 checksum of canonical serialized state."""
        canonical_str = self.to_json(indent=None)
        return hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()
