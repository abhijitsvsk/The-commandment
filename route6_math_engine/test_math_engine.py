"""
route6_math_engine/test_math_engine.py
======================================
Comprehensive Test Suite for Route 6.1 Mathematical Engine.

Covers all mandatory verification areas specified in Sections 13, 20, and 21:
- A: Distribution tests (Sums to 1, short/long cards, field weights, invalid card rejection)
- B: Background-model tests (Bijection, length dependence, negative length validation, smoothing)
- C: Likelihood tests (Independent first-principles derivation, direct presence prob, zero kappa, empty X)
- D: Derivative tests (Analytic gradient & Hessian vs finite differences, symmetry, negative semidefiniteness)
- E: Optimisation tests (1D & Joint vs dense grid, KKT conditions, boundary saturation, singular & collinear cards, Newton vs CD)
- F: Multi-skill stress tests (Symmetric 1-group & 2-group recalculations, 2/3/4-skill overlap, broad-skill shielding, companions, decoys, multiple specialists, near-identical cards, one-distinctive-group failure, shared generic & provider vocabulary)
- G: Numerical stability tests (Extremes, small nu0 non-crash in contributions, tiny x log_one_minus_exp_neg, NaN/Inf guards)
- H: Serialization & Budget tests (Deterministic JSON roundtrip, state hash reproducibility, complete-round budget semantics)
- I: Performance benchmarks (Stage latencies, operation counts, cold vs warm)
"""

import unittest
import math
import random
import time
import sys
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(base_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from route6_math_engine.math_engine import (
    log1p_neg,
    prob_to_intensity,
    intensity_to_prob,
    log_one_minus_exp_neg,
    one_over_expm1,
    exp_over_expm1_sq,
    solve_linear_system,
    compute_matrix_rank,
    compute_matrix_conditioning,
    NumericalTolerances,
    DEFAULT_FIELD_WEIGHTS,
    FIELD_WEIGHTS_VERSION,
    BackgroundModel,
    CardSmoother,
    PresenceModel,
    Optimizer,
    CandidateScorer,
    Route6MathEngine,
)


# ============================================================================
# Section A: Distribution Tests
# ============================================================================

class TestDistribution(unittest.TestCase):
    def setUp(self):
        self.vocab = [f"group_{i:03d}" for i in range(50)]
        self.smoother = CardSmoother(self.vocab, mu=1.0, N_min=10.0)

    def test_prior_sums_to_one(self):
        """Card smoothing prior R(g) must sum to 1.0 within tolerance."""
        total = sum(self.smoother.R.values())
        self.assertAlmostEqual(total, 1.0, places=9)
        for g, val in self.smoother.R.items():
            self.assertGreater(val, 0.0)

    def test_skill_card_sums_to_one(self):
        """Every smoothed skill card Q_c(g) must sum to 1.0 within tolerance."""
        counts = {"group_000": 5.0, "group_001": 3.0, "group_002": 2.0}
        Q = self.smoother.smooth_card(counts)
        self.assertAlmostEqual(sum(Q.values()), 1.0, places=9)
        for g, val in Q.items():
            self.assertGreater(val, 0.0)

    def test_short_card_smoothing(self):
        """Short cards (N_c < N_min) receive boosted smoothing strength mu_c = N_min - N_c."""
        short_counts = {"group_000": 2.0}  # N_c = 2.0 < 10.0 => mu_c = 8.0
        Q = self.smoother.smooth_card(short_counts)
        self.assertAlmostEqual(sum(Q.values()), 1.0, places=9)
        expected_g0 = (2.0 + 8.0 * (1.0 / 50.0)) / 10.0
        self.assertAlmostEqual(Q["group_000"], expected_g0, places=7)

    def test_long_card_smoothing(self):
        """Long cards (N_c >= N_min) receive baseline smoothing strength mu_c = mu."""
        long_counts = {f"group_{i:03d}": 1.0 for i in range(25)}  # N_c = 25 >= 10 => mu_c = 1.0
        Q = self.smoother.smooth_card(long_counts)
        self.assertAlmostEqual(sum(Q.values()), 1.0, places=9)
        expected_g0 = (1.0 + 1.0 * (1.0 / 50.0)) / 26.0
        self.assertAlmostEqual(Q["group_000"], expected_g0, places=7)

    def test_field_weighted_feature_counts(self):
        """Field weights are positive, versioned, and correctly aggregate authored fields."""
        authored = {
            "name": {"group_000": 1.0},
            "alias": {"group_000": 1.0, "group_001": 2.0},
            "capability": {"group_001": 1.0},
            "description": {"group_002": 3.0}
        }
        counts = CardSmoother.compute_feature_counts(authored)
        # Expected: group_000: 4.0*1 + 3.0*1 = 7.0
        # group_001: 3.0*2 + 2.0*1 = 8.0
        # group_002: 1.0*3 = 3.0
        self.assertAlmostEqual(counts["group_000"], 7.0)
        self.assertAlmostEqual(counts["group_001"], 8.0)
        self.assertAlmostEqual(counts["group_002"], 3.0)

        # Invalid field weights rejected
        with self.assertRaises(ValueError):
            CardSmoother.compute_feature_counts(authored, {"name": -1.0})
        with self.assertRaises(ValueError):
            CardSmoother.compute_feature_counts(authored, {"name": 0.0})

    def test_empty_card_rejected(self):
        """Empty skill cards must raise ValueError."""
        with self.assertRaises(ValueError):
            self.smoother.smooth_card({})
        with self.assertRaises(ValueError):
            self.smoother.smooth_card({"group_000": 0.0, "group_001": 0.0})

    def test_negative_count_rejected(self):
        """Negative feature counts must raise ValueError."""
        with self.assertRaises(ValueError):
            self.smoother.smooth_card({"group_000": -1.0})

    def test_invalid_prior_rejected(self):
        """Priors not summing to 1.0 or containing non-positive elements must be rejected."""
        with self.assertRaises(ValueError):
            CardSmoother(self.vocab, prior_R={"group_000": 0.5})
        bad_prior = {g: 1.0 / 50.0 for g in self.vocab}
        bad_prior["group_000"] = -0.1
        with self.assertRaises(ValueError):
            CardSmoother(self.vocab, prior_R=bad_prior)


# ============================================================================
# Section B: Background-Model Tests
# ============================================================================

class TestBackgroundModel(unittest.TestCase):
    def setUp(self):
        self.vocab = ["git", "docker", "auth", "k8s", "python"]
        self.bg = BackgroundModel(self.vocab, alpha=0.5, beta=0.5, default_b0=0.01)

    def test_relationship_b0_and_nu0(self):
        """Verify exact bijection: nu0 = -ln(1 - b0) and b0 = 1 - exp(-nu0)."""
        for b0 in [0.0001, 0.001, 0.01, 0.05, 0.2, 0.5, 0.9, 0.99]:
            nu0 = prob_to_intensity(b0)
            reconstructed_b0 = intensity_to_prob(nu0)
            self.assertAlmostEqual(b0, reconstructed_b0, places=9)

    def test_length_dependence(self):
        """Verify that prompts of different lengths are mapped to distinct length bins."""
        neg_prompts = [
            (25, {"git"}),
            (30, {"git"}),
            (40, set()),
            (450, {"auth"}),
            (500, {"auth"}),
        ]
        self.bg.fit_negative_prompts(neg_prompts)

        b0_short = self.bg.get_b0("git", 25)
        self.assertAlmostEqual(b0_short, 2.5 / 4.0, places=7)

        b0_long = self.bg.get_b0("git", 450)
        self.assertAlmostEqual(b0_long, 0.5 / 3.0, places=7)
        self.assertNotEqual(b0_short, b0_long)

    def test_negative_length_rejected(self):
        """Negative prompt length must raise ValueError."""
        with self.assertRaises(ValueError):
            self.bg.get_b0("git", -1)
        with self.assertRaises(ValueError):
            self.bg.fit_negative_prompts([(-5, {"git"})])

    def test_unseen_group_smoothing(self):
        """Unseen groups must receive strictly positive, finite probability, never 0."""
        self.bg.fit_negative_prompts([(20, {"git"})])
        b0_unseen = self.bg.get_b0("k8s", 20)
        self.assertGreater(b0_unseen, 0.0)
        self.assertLess(b0_unseen, 1.0)
        nu0_unseen = self.bg.get_nu0("k8s", 20)
        self.assertTrue(math.isfinite(nu0_unseen))
        self.assertGreater(nu0_unseen, 0.0)

    def test_unseen_prompt_length_behavior(self):
        """Empty bins fallback gracefully to prior expectation."""
        b0 = self.bg.get_b0("python", 100)
        expected = 0.5 / (0.5 + 0.5)
        self.assertAlmostEqual(b0, expected, places=7)


# ============================================================================
# Section C: Likelihood Tests (First-Principles Verification)
# ============================================================================

class TestLikelihood(unittest.TestCase):
    def setUp(self):
        self.vocab = ["g1", "g2", "g3"]
        self.model = PresenceModel()
        self.nu0 = {"g1": 0.01, "g2": 0.02, "g3": 0.03}
        self.Q = {
            "c1": {"g1": 0.6, "g2": 0.3, "g3": 0.1},
            "c2": {"g1": 0.1, "g2": 0.7, "g3": 0.2}
        }

    def _manual_full_likelihood(self, X, components, kappas):
        val = 0.0
        for g in self.vocab:
            nu_0g = self.nu0[g]
            nu_g = nu_0g + sum(k * self.Q[c][g] for c, k in zip(components, kappas))
            if g in X:
                val += math.log((1.0 - math.exp(-nu_g)) / (1.0 - math.exp(-nu_0g)))
            else:
                val += (- (nu_g - nu_0g))
        return val

    def test_first_principles_identity(self):
        """
        Verify that simplified Lambda(S, kappa) exactly equals the complete binary
        presence/absence log-likelihood ratio across various subsets X.
        """
        test_subsets = [
            set(),
            {"g1"},
            {"g2"},
            {"g1", "g2"},
            {"g1", "g2", "g3"}
        ]
        test_kappas = [
            [0.0, 0.0],
            [1.5, 0.0],
            [0.0, 2.3],
            [1.2, 3.4],
            [5.0, 10.0]
        ]
        for X in test_subsets:
            for k in test_kappas:
                manual = self._manual_full_likelihood(X, ["c1", "c2"], k)
                engine = self.model.compute_objective(X, self.nu0, ["c1", "c2"], k, self.Q)
                self.assertAlmostEqual(manual, engine, places=9)

    def test_full_binary_log_likelihood_method(self):
        """Verify the explicit method compute_full_binary_log_likelihood."""
        X = {"g1", "g2"}
        k = [2.0, 1.5]
        full_ll = self.model.compute_full_binary_log_likelihood(self.vocab, X, self.nu0, ["c1", "c2"], k, self.Q)
        obj = self.model.compute_objective(X, self.nu0, ["c1", "c2"], k, self.Q)
        self.assertAlmostEqual(full_ll, obj, places=9)

    def test_direct_presence_probabilities(self):
        """Verify direct presence probability evaluation P(x_g = 1 | S)."""
        probs = self.model.compute_presence_probabilities(["g1", "g2"], self.nu0, ["c1"], [2.0], self.Q)
        # nu_g1 = 0.01 + 2.0 * 0.6 = 1.21 => 1 - exp(-1.21)
        expected_p_g1 = 1.0 - math.exp(-1.21)
        self.assertAlmostEqual(probs["g1"], expected_p_g1, places=7)

    def test_zero_kappa_yields_zero_objective(self):
        """At kappa = 0 for all components, Lambda(S, 0) must identically equal 0.0."""
        for X in [set(), {"g1"}, {"g1", "g2", "g3"}]:
            val = self.model.compute_objective(X, self.nu0, ["c1", "c2"], [0.0, 0.0], self.Q)
            self.assertAlmostEqual(val, 0.0, places=12)

    def test_all_groups_absent(self):
        """When X is empty, Lambda(S, kappa) = -sum_c kappa_c."""
        val = self.model.compute_objective(set(), self.nu0, ["c1", "c2"], [2.0, 3.0], self.Q)
        self.assertAlmostEqual(val, -5.0, places=9)


# ============================================================================
# Section D: Derivative Tests (Analytic vs Central Finite Differences)
# ============================================================================

class TestDerivatives(unittest.TestCase):
    def setUp(self):
        random.seed(42)
        self.vocab = [f"g{i}" for i in range(10)]
        self.model = PresenceModel()
        self.nu0 = {g: 0.005 + 0.002 * i for i, g in enumerate(self.vocab)}
        self.components = ["c1", "c2", "c3"]
        self.Q = {}
        for c in self.components:
            raw = [random.uniform(0.1, 2.0) for _ in self.vocab]
            tot = sum(raw)
            self.Q[c] = {g: r / tot for g, r in zip(self.vocab, raw)}
        self.X = {"g0", "g2", "g5", "g8"}

    def test_gradient_finite_difference(self):
        """Compare analytic gradient against central finite differences."""
        eps = 1e-6
        for kappas in [
            [0.5, 1.2, 0.8],
            [2.0, 0.1, 4.5],
            [10.0, 15.0, 8.0]
        ]:
            analytic_grad = self.model.compute_gradient(self.X, self.nu0, self.components, kappas, self.Q)
            fd_grad = []
            for i in range(len(self.components)):
                k_plus = list(kappas)
                k_minus = list(kappas)
                k_plus[i] += eps
                k_minus[i] = max(0.0, k_minus[i] - eps)
                actual_eps = k_plus[i] - k_minus[i]

                f_plus = self.model.compute_objective(self.X, self.nu0, self.components, k_plus, self.Q)
                f_minus = self.model.compute_objective(self.X, self.nu0, self.components, k_minus, self.Q)
                fd = (f_plus - f_minus) / actual_eps
                fd_grad.append(fd)

            for i in range(len(self.components)):
                self.assertAlmostEqual(analytic_grad[i], fd_grad[i], places=4)

    def test_hessian_finite_difference(self):
        """Compare analytic Hessian against finite differences of the analytic gradient."""
        eps = 1e-6
        kappas = [1.5, 2.5, 0.8]
        analytic_H = self.model.compute_hessian(self.X, self.nu0, self.components, kappas, self.Q)

        K = len(self.components)
        fd_H = [[0.0] * K for _ in range(K)]
        for j in range(K):
            k_plus = list(kappas)
            k_minus = list(kappas)
            k_plus[j] += eps
            k_minus[j] -= eps
            g_plus = self.model.compute_gradient(self.X, self.nu0, self.components, k_plus, self.Q)
            g_minus = self.model.compute_gradient(self.X, self.nu0, self.components, k_minus, self.Q)
            for i in range(K):
                fd_H[i][j] = (g_plus[i] - g_minus[i]) / (2.0 * eps)

        for i in range(K):
            for j in range(K):
                self.assertAlmostEqual(analytic_H[i][j], fd_H[i][j], places=4)

    def test_hessian_symmetry_and_negative_semidefiniteness(self):
        """Verify Hessian is strictly symmetric and negative semidefinite (v^T H v <= 0)."""
        kappas = [0.8, 1.4, 3.2]
        H = self.model.compute_hessian(self.X, self.nu0, self.components, kappas, self.Q)
        K = len(self.components)

        for i in range(K):
            for j in range(K):
                self.assertAlmostEqual(H[i][j], H[j][i], places=12)

        for _ in range(50):
            v = [random.uniform(-1.0, 1.0) for _ in range(K)]
            quad = sum(v[i] * H[i][j] * v[j] for i in range(K) for j in range(K))
            self.assertLessEqual(quad, 1e-9)


# ============================================================================
# Section E: Optimisation Tests
# ============================================================================

class TestOptimizer(unittest.TestCase):
    def setUp(self):
        self.model = PresenceModel()
        self.optimizer = Optimizer(self.model, kappa_max=50.0)
        self.nu0 = {"g1": 0.005, "g2": 0.01, "g3": 0.02}
        self.Q = {
            "c1": {"g1": 0.7, "g2": 0.2, "g3": 0.1},
            "c2": {"g1": 0.1, "g2": 0.8, "g3": 0.1}
        }
        self.X = {"g1", "g2"}

    def test_1d_against_dense_grid(self):
        """Compare 1D bounded optimizer to exhaustive dense grid search."""
        k_opt, val_opt, diag = self.optimizer.optimize_1d(self.X, self.nu0, "c1", self.Q["c1"])
        self.assertTrue(diag["converged"])

        grid_k = [i * (50.0 / 5000.0) for i in range(5001)]
        grid_vals = [
            self.model.compute_objective(self.X, self.nu0, ["c1"], [k], {"c1": self.Q["c1"]})
            for k in grid_k
        ]
        best_grid_idx = max(range(len(grid_vals)), key=lambda i: grid_vals[i])
        best_grid_k = grid_k[best_grid_idx]
        best_grid_val = grid_vals[best_grid_idx]

        self.assertAlmostEqual(k_opt, best_grid_k, delta=0.02)
        self.assertGreaterEqual(val_opt, best_grid_val - 1e-5)

    def test_joint_against_dense_grid_2d(self):
        """Compare 2D joint optimizer against 2D grid search."""
        k_opt, val_opt, diag = self.optimizer.optimize_joint(self.X, self.nu0, ["c1", "c2"], self.Q)
        self.assertTrue(diag["converged"])
        self.assertTrue(diag["kkt"]["kkt_satisfied"])

        grid_vals = []
        for i in range(101):
            k1 = i * 0.1
            for j in range(101):
                k2 = j * 0.1
                v = self.model.compute_objective(self.X, self.nu0, ["c1", "c2"], [k1, k2], self.Q)
                grid_vals.append((v, k1, k2))
        max_grid_val, g_k1, g_k2 = max(grid_vals, key=lambda item: item[0])

        self.assertAlmostEqual(k_opt[0], g_k1, delta=0.15)
        self.assertAlmostEqual(k_opt[1], g_k2, delta=0.15)
        self.assertGreaterEqual(val_opt, max_grid_val - 1e-4)

    def test_kkt_conditions_at_optimum(self):
        """Verify KKT conditions hold strictly at computed joint optimum."""
        k_opt, _, diag = self.optimizer.optimize_joint(self.X, self.nu0, ["c1", "c2"], self.Q)
        kkt = self.optimizer.check_kkt(self.X, self.nu0, ["c1", "c2"], k_opt, self.Q)
        self.assertTrue(kkt["kkt_satisfied"])
        self.assertLess(kkt["max_residual"], 1e-5)

    def test_boundary_saturation_detection(self):
        """When M_c == 1.0 (all mass is in X), component hits upper saturation bound."""
        Q_sat = {"g1": 1.0, "g2": 0.0, "g3": 0.0}
        k_opt, val_opt, diag = self.optimizer.optimize_1d({"g1"}, self.nu0, "c_sat", Q_sat)
        self.assertEqual(k_opt, self.optimizer.kappa_max)
        self.assertEqual(diag["boundary"], "upper_saturation")

    def test_zero_lower_bound_optimum(self):
        """When present groups have zero support in component, optimal kappa is 0.0."""
        Q_unrelated = {"g1": 0.0, "g2": 0.5, "g3": 0.5}
        k_opt, val_opt, diag = self.optimizer.optimize_1d({"g1"}, self.nu0, "c_unrelated", Q_unrelated)
        self.assertEqual(k_opt, 0.0)
        self.assertEqual(val_opt, 0.0)
        self.assertEqual(diag["boundary"], "lower_zero")

    def test_singular_and_identical_cards_collinearity_detection(self):
        """When two identical cards are present, collinearity and singular Hessian are explicitly detected."""
        Q_dup = {"c1": self.Q["c1"], "c1_dup": dict(self.Q["c1"])}
        k_opt, val_opt, diag = self.optimizer.optimize_joint(self.X, self.nu0, ["c1", "c1_dup"], Q_dup)
        self.assertTrue(math.isfinite(val_opt))
        kkt = diag["kkt"]
        self.assertTrue(kkt["singular_hessian"])
        self.assertEqual(len(kkt["collinear_pairs"]), 1)
        self.assertAlmostEqual(kkt["collinear_pairs"][0]["cosine_similarity"], 1.0, places=5)

        k_single, val_single, _ = self.optimizer.optimize_1d(self.X, self.nu0, "c1", self.Q["c1"])
        self.assertAlmostEqual(sum(k_opt), k_single, delta=0.05)
        self.assertAlmostEqual(val_opt, val_single, places=5)

    def test_projected_damped_newton_vs_coordinate_descent(self):
        """Verify that Projected Damped Newton converges to the same optimum as Coordinate Descent."""
        k_cd, val_cd, _ = self.optimizer.optimize_joint_coordinate_descent(self.X, self.nu0, ["c1", "c2"], self.Q)
        k_pn, val_pn, _ = self.optimizer.optimize_joint_projected_newton(self.X, self.nu0, ["c1", "c2"], self.Q)

        self.assertAlmostEqual(val_cd, val_pn, places=4)
        for i in range(2):
            self.assertAlmostEqual(k_cd[i], k_pn[i], delta=0.05)


# ============================================================================
# Section F: Multi-Skill Tests & Counterexamples
# ============================================================================

class TestMultiSkill(unittest.TestCase):
    def setUp(self):
        self.model = PresenceModel()
        self.optimizer = Optimizer(self.model, kappa_max=50.0)
        self.scorer = CandidateScorer(self.optimizer, default_delta=0.5)

    def test_symmetric_recalculation_one_group(self):
        """
        Independent recomputation of forward marginal values on 1-unique-group symmetric setup:
        |V| = 100, b0 = 0.01, 4 skills with count 5 on unique group.
        Recalculates reported sequence: First ~ 5.83, Second ~ 2.80, Third ~ 2.39, Fourth ~ 2.11.
        All distributions strictly normalized to 1.0.
        """
        vocab = [f"g{i}" for i in range(100)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        cards = {f"skill_{i}": smoother.smooth_card({f"g{i}": 5.0}) for i in range(1, 5)}
        X = {"g1", "g2", "g3", "g4"}
        nu0 = {g: prob_to_intensity(0.01) for g in X}

        deltas = []
        selected = []
        fitted_k = None
        for i in range(1, 5):
            cand = f"skill_{i}"
            d, val, new_k, _ = self.scorer.exact_marginal(X, nu0, selected, cand, cards, fitted_k)
            deltas.append(d)
            selected.append(cand)
            fitted_k = new_k

        # Selection 1 absorbs smoothing gain across all groups
        self.assertAlmostEqual(deltas[0], 5.83, delta=0.25)
        self.assertAlmostEqual(deltas[1], 2.80, delta=0.25)
        self.assertAlmostEqual(deltas[2], 2.39, delta=0.25)
        self.assertAlmostEqual(deltas[3], 2.11, delta=0.25)

    def test_symmetric_recalculation_two_groups(self):
        """
        Independent recomputation of forward marginal values on 2-unique-groups symmetric setup:
        |V| = 100, b0 = 0.01, 4 skills with count 5 on each of 2 unique groups (|X| = 8).
        Recalculates reported sequence: Selection 1 = 15.1461, Selection 2 = 5.9911,
        Selection 3 = 6.6189, Selection 4 = 6.5822.
        """
        vocab = [f"g{i}" for i in range(100)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        cards = {
            f"skill_{i}": smoother.smooth_card({f"g{2*i-1}": 5.0, f"g{2*i}": 5.0})
            for i in range(1, 5)
        }
        X = {f"g{i}" for i in range(1, 9)}
        nu0 = {g: prob_to_intensity(0.01) for g in X}

        deltas = []
        selected = []
        fitted_k = None
        for i in range(1, 5):
            cand = f"skill_{i}"
            d, val, new_k, _ = self.scorer.exact_marginal(X, nu0, selected, cand, cards, fitted_k)
            deltas.append(d)
            selected.append(cand)
            fitted_k = new_k

        # Exact calculated marginals match reported table in Validation Report Section 1.2
        self.assertAlmostEqual(deltas[0], 15.1461, places=3)
        self.assertAlmostEqual(deltas[1], 5.9911, places=3)
        self.assertAlmostEqual(deltas[2], 6.6189, places=3)
        self.assertAlmostEqual(deltas[3], 6.5822, places=3)

    def test_isolated_two_group_vs_eight_group_marginal_distinction(self):
        """
        Resolve and verify Finding 1: distinguish isolated 2-group calculation (~10.08 / 8.55)
        from 8-group prompt evaluation (15.15).
        
        1. Isolated 2-group prompt: |X| = 2 (only target groups g1, g2 present).
           With b0 = 0.01: Lambda* = 8.5527, kappa* = 5.2871.
           With b0 = 0.005: Lambda* = 9.9380, kappa* = 5.2982 (~10.08 hand calculation).
        2. Simultaneous 8-group prompt: |X| = 8 (all 4 skills required).
           Target skill places Q = 0.000909 on the 6 other groups.
           At kappa* = 50.0 (saturation), the 6 groups gain +10.118 log-ratio vs -4.182 absent penalty,
           creating a net +5.936 boost: 9.210 + 5.936 = 15.1461.
        """
        vocab = [f"g{i}" for i in range(100)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        card = smoother.smooth_card({"g1": 5.0, "g2": 5.0})

        # 1. Isolated 2-group evaluation (|X| = 2)
        X_iso = {"g1", "g2"}
        nu0_iso_01 = {g: prob_to_intensity(0.01) for g in X_iso}
        k_iso_01, v_iso_01, _ = self.optimizer.optimize_1d(X_iso, nu0_iso_01, "s1", card)
        self.assertAlmostEqual(v_iso_01, 8.5527, places=3)
        self.assertAlmostEqual(k_iso_01, 5.2871, places=3)

        nu0_iso_005 = {g: prob_to_intensity(0.005) for g in X_iso}
        k_iso_005, v_iso_005, _ = self.optimizer.optimize_1d(X_iso, nu0_iso_005, "s1", card)
        self.assertAlmostEqual(v_iso_005, 9.9380, places=3)
        self.assertAlmostEqual(k_iso_005, 5.2982, places=3)

        # 2. Simultaneous 8-group prompt (|X| = 8)
        X_multi = {f"g{i}" for i in range(1, 9)}
        nu0_multi = {g: prob_to_intensity(0.01) for g in X_multi}
        k_multi, v_multi, diag_multi = self.optimizer.optimize_1d(X_multi, nu0_multi, "s1", card)
        self.assertAlmostEqual(v_multi, 15.1461, places=3)
        self.assertAlmostEqual(k_multi, 50.0, places=3)  # Hits kappa_max upper saturation bound
        self.assertEqual(diag_multi["boundary"], "upper_saturation")

        # Proves the exact difference: 15.1461 - 8.5527 = 6.5934 (due to 6 extra present groups in X)
        self.assertAlmostEqual(v_multi - v_iso_01, 6.5934, places=3)

    def test_three_and_four_skill_overlap(self):
        """Stress test: 3 and 4 overlapping required skills with shared chain boundary groups."""
        vocab = [f"g{i}" for i in range(20)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        # Chain overlap:
        # s1: g1, g2
        # s2: g2, g3
        # s3: g3, g4
        # s4: g4, g5
        cards = {
            "s1": smoother.smooth_card({"g1": 5.0, "g2": 3.0}),
            "s2": smoother.smooth_card({"g2": 3.0, "g3": 5.0}),
            "s3": smoother.smooth_card({"g3": 3.0, "g4": 5.0}),
            "s4": smoother.smooth_card({"g4": 3.0, "g5": 5.0}),
        }
        X = {"g1", "g2", "g3", "g4", "g5"}
        nu0 = {g: prob_to_intensity(0.005) for g in X}

        selected = []
        fitted_k = None
        for cand in ["s1", "s2", "s3", "s4"]:
            d, _, new_k, _ = self.scorer.exact_marginal(X, nu0, selected, cand, cards, fitted_k)
            self.assertGreater(d, 0.5)
            selected.append(cand)
            fitted_k = new_k

        self.assertEqual(len(selected), 4)

    def test_broad_skill_shielding_counterexample(self):
        """
        Reproduce and investigate the broad-skill shielding phenomenon:
        Skill A (broad) vs Specialist B. Specialist is shielded under lambda_add >= 2.0.
        Companion recovery ablation: recovers B with positive delta and support >= 1.
        Negative control prompt does NOT admit companion.
        """
        X = {"g1", "g2"}
        nu0 = {"g1": prob_to_intensity(0.004), "g2": prob_to_intensity(0.004)}
        Q_mat = {
            "skill_broad": {"g1": 0.16, "g2": 0.015},
            "skill_spec": {"g1": 0.005, "g2": 0.19}
        }

        k_A, lambda_A, _ = self.optimizer.optimize_1d(X, nu0, "skill_broad", Q_mat["skill_broad"])
        k_B, lambda_B, _ = self.optimizer.optimize_1d(X, nu0, "skill_spec", Q_mat["skill_spec"])

        self.assertAlmostEqual(lambda_A, 4.71, delta=0.1)
        self.assertAlmostEqual(lambda_B, 4.02, delta=0.1)
        self.assertGreater(lambda_A, lambda_B)

        delta_B_given_A, lambda_AB, kappas_AB, _ = self.scorer.exact_marginal(
            X, nu0, ["skill_broad"], "skill_spec", Q_mat, fitted_kappas_S=[k_A]
        )
        self.assertAlmostEqual(delta_B_given_A, 1.18, delta=0.15)

        support_B = self.scorer.compute_support(X, nu0, ["skill_broad", "skill_spec"], kappas_AB, "skill_spec", Q_mat, delta=0.5)
        self.assertEqual(support_B, 1)

        # One-group ablation: recovers B
        self.assertTrue((delta_B_given_A > 0.0) and (support_B >= 1))
        # Default two-group rule requires Support(B) >= 2; on this 1-group specialist fixture it is not admitted
        self.assertFalse((delta_B_given_A > 0.0) and (support_B >= 2))

        # Single-skill negative control: prompt only has g1
        X_single = {"g1"}
        nu0_single = {"g1": prob_to_intensity(0.004)}
        kA_s, _, _ = self.optimizer.optimize_1d(X_single, nu0_single, "skill_broad", Q_mat["skill_broad"])
        delta_B_single, _, kAB_single, _ = self.scorer.exact_marginal(
            X_single, nu0_single, ["skill_broad"], "skill_spec", Q_mat, [kA_s]
        )
        support_B_single = self.scorer.compute_support(
            X_single, nu0_single, ["skill_broad", "skill_spec"], kAB_single, "skill_spec", Q_mat, delta=0.5
        )
        self.assertEqual(delta_B_single, 0.0)
        self.assertEqual(support_B_single, 0)

    def test_companion_two_group_default_and_false_addition_fixtures(self):
        """
        Verify default companion rule Support(B) >= 2 vs ablation Support(B) >= 1.
        Demonstrates that Support >= 2 protects against false companion additions
        on single-skill prompts with stray/noisy terms, while Support >= 1 falsely admits them.
        Also verifies legitimate recovery when companion has >= 2 supported groups.
        """
        vocab = [
            "gcloud_cli", "gcloud_config", "auth_sa_key", "auth_iam_roles",
            "docker_build", "docker_compose"
        ] + [f"other_{i}" for i in range(94)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)

        card_A = smoother.smooth_card({"gcloud_cli": 6.0, "gcloud_config": 5.0})
        card_B = smoother.smooth_card({"auth_sa_key": 5.0, "auth_iam_roles": 5.0})
        card_C = smoother.smooth_card({"docker_build": 6.0, "docker_compose": 5.0})
        cards = {"A_gcloud": card_A, "B_auth": card_B, "C_docker": card_C}

        # Fixture 1: Clean Single-Skill Prompt (A only)
        X1 = {"gcloud_cli", "gcloud_config"}
        nu0_1 = {g: prob_to_intensity(0.005) for g in X1}
        kA1, _, _ = self.optimizer.optimize_1d(X1, nu0_1, "A_gcloud", cards["A_gcloud"])
        dB1, _, kAB1, _ = self.scorer.exact_marginal(X1, nu0_1, ["A_gcloud"], "B_auth", cards, [kA1])
        supp_B1 = self.scorer.compute_support(X1, nu0_1, ["A_gcloud", "B_auth"], kAB1, "B_auth", cards, delta=0.5)
        self.assertEqual(dB1, 0.0)
        self.assertEqual(supp_B1, 0)
        # Both rules reject
        self.assertFalse(dB1 > 0 and supp_B1 >= 2)
        self.assertFalse(dB1 > 0 and supp_B1 >= 1)

        # Fixture 2: Noisy Single-Skill Prompt with 1 Stray Term matching B
        X2 = {"gcloud_cli", "gcloud_config", "auth_sa_key"}
        nu0_2 = {g: prob_to_intensity(0.005) for g in X2}
        kA2, _, _ = self.optimizer.optimize_1d(X2, nu0_2, "A_gcloud", cards["A_gcloud"])
        dB2, _, kAB2, _ = self.scorer.exact_marginal(X2, nu0_2, ["A_gcloud"], "B_auth", cards, [kA2])
        supp_B2 = self.scorer.compute_support(X2, nu0_2, ["A_gcloud", "B_auth"], kAB2, "B_auth", cards, delta=0.5)
        self.assertGreater(dB2, 0.0)
        self.assertEqual(supp_B2, 1)
        # CRITICAL FINDING:
        # Default rule (Support >= 2) REJECTS false companion (PROTECTED)
        self.assertFalse(dB2 > 0 and supp_B2 >= 2)
        # Ablation rule (Support >= 1) FALSELY ADMITS companion (UNWANTED INJECTION)
        self.assertTrue(dB2 > 0 and supp_B2 >= 1)

        # Fixture 3: Multi-Skill Prompt with Unrelated Real Skills (A + C)
        X3 = {"gcloud_cli", "gcloud_config", "docker_build", "docker_compose"}
        nu0_3 = {g: prob_to_intensity(0.005) for g in X3}
        kA3, _, _ = self.optimizer.optimize_1d(X3, nu0_3, "A_gcloud", cards["A_gcloud"])
        dC3, _, kAC3, _ = self.scorer.exact_marginal(X3, nu0_3, ["A_gcloud"], "C_docker", cards, [kA3])
        dB3, _, kACB3, _ = self.scorer.exact_marginal(X3, nu0_3, ["A_gcloud", "C_docker"], "B_auth", cards, kAC3)
        supp_B3 = self.scorer.compute_support(X3, nu0_3, ["A_gcloud", "C_docker", "B_auth"], kACB3, "B_auth", cards, delta=0.5)
        self.assertEqual(dB3, 0.0)
        self.assertEqual(supp_B3, 0)
        self.assertFalse(dB3 > 0 and supp_B3 >= 2)
        self.assertFalse(dB3 > 0 and supp_B3 >= 1)

        # Fixture 4: Genuine Multi-Skill Prompt requiring Companion B (2 supported groups)
        X4 = {"gcloud_cli", "gcloud_config", "auth_sa_key", "auth_iam_roles"}
        nu0_4 = {g: prob_to_intensity(0.005) for g in X4}
        kA4, _, _ = self.optimizer.optimize_1d(X4, nu0_4, "A_gcloud", cards["A_gcloud"])
        dB4, _, kAB4, _ = self.scorer.exact_marginal(X4, nu0_4, ["A_gcloud"], "B_auth", cards, [kA4])
        supp_B4 = self.scorer.compute_support(X4, nu0_4, ["A_gcloud", "B_auth"], kAB4, "B_auth", cards, delta=0.5)
        self.assertGreater(dB4, 0.0)
        self.assertEqual(supp_B4, 2)
        # Default rule (Support >= 2) successfully recovers B!
        self.assertTrue(dB4 > 0 and supp_B4 >= 2)

    def test_three_linearly_dependent_components_rank_and_identifiability(self):
        """
        Verify that pairwise cosine similarity fails to detect a 3-component linear dependency,
        while deterministic matrix rank check correctly detects rank deficiency.
        Also verify safe handling: objective value is invariant, but per-skill support
        is unstable under coordinate permutation.
        """
        X = {"g1", "g2", "g3", "g4"}
        nu0 = {g: prob_to_intensity(0.01) for g in X}

        # 3 linearly dependent components where no pair is nearly identical:
        # c3 = 0.5 * c1 + 0.5 * c2
        Q1 = {"g1": 0.40, "g2": 0.10, "g3": 0.05, "g4": 0.05, "g_rest": 0.40}
        Q2 = {"g1": 0.10, "g2": 0.40, "g3": 0.05, "g4": 0.05, "g_rest": 0.40}
        Q3 = {"g1": 0.25, "g2": 0.25, "g3": 0.05, "g4": 0.05, "g_rest": 0.40}
        Q_mat = {"c1": Q1, "c2": Q2, "c3": Q3}

        # 1. Verify pairwise cosine similarities are well below 1.0 (no pair is nearly identical)
        for a, b in [("c1", "c2"), ("c1", "c3"), ("c2", "c3")]:
            dot = sum(Q_mat[a][g] * Q_mat[b][g] for g in X)
            na = math.sqrt(sum(Q_mat[a][g] ** 2 for g in X))
            nb = math.sqrt(sum(Q_mat[b][g] ** 2 for g in X))
            cos_sim = dot / (na * nb)
            self.assertLess(cos_sim, 0.90)

        # 2. Verify deterministic matrix rank check detects rank deficiency
        diag = self.optimizer.check_kkt(X, nu0, ["c1", "c2", "c3"], [1.0, 1.0, 1.0], Q_mat)
        self.assertTrue(diag["singular_hessian"])
        self.assertTrue(diag["rank_deficient"])
        self.assertEqual(diag["effective_rank"], 2)
        # Pairwise collinearity list is empty because no pair is identical
        self.assertEqual(len(diag["collinear_pairs"]), 0)

        # 3. Safe handling: verify objective value is invariant under coordinate order
        k_123, val_123, _ = self.optimizer.optimize_joint_coordinate_descent(X, nu0, ["c1", "c2", "c3"], Q_mat)
        k_312, val_312, _ = self.optimizer.optimize_joint_coordinate_descent(X, nu0, ["c3", "c1", "c2"], Q_mat)
        self.assertAlmostEqual(val_123, val_312, places=4)

        # 4. Instability of per-skill support under non-identifiable collinearity
        supp_123 = {c: self.scorer.compute_support(X, nu0, ["c1", "c2", "c3"], k_123, c, Q_mat) for c in ["c1", "c2", "c3"]}
        supp_312 = {c: self.scorer.compute_support(X, nu0, ["c3", "c1", "c2"], k_312, c, Q_mat) for c in ["c3", "c1", "c2"]}

        # In order [c1, c2, c3], c3 gets zero intensity and 0 support
        self.assertEqual(supp_123["c3"], 0)
        self.assertGreater(supp_123["c1"], 0)
        self.assertGreater(supp_123["c2"], 0)

        # In order [c3, c1, c2], c3 gets all intensity and support, while c1 and c2 get 0
        self.assertGreater(supp_312["c3"], 0)
        self.assertEqual(supp_312["c1"], 0)
        self.assertEqual(supp_312["c2"], 0)

    def test_near_identical_cards_collinearity(self):
        """Near-identical cards (ill-conditioned Hessian) are flagged as collinear."""
        vocab = ["g1", "g2", "g3"]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        c1 = smoother.smooth_card({"g1": 10.0, "g2": 2.0})
        c2 = smoother.smooth_card({"g1": 9.999, "g2": 2.001})
        cards = {"c1": c1, "c2": c2}
        X = {"g1", "g2"}
        nu0 = {g: 0.01 for g in X}

        k_opt, val_opt, diag = self.optimizer.optimize_joint(X, nu0, ["c1", "c2"], cards)
        self.assertTrue(diag["kkt"]["singular_hessian"])

    def test_one_distinctive_group_weak_signal_abstention(self):
        """One distinctive group with very weak signal correctly yields small score below gate."""
        vocab = [f"g{i}" for i in range(50)]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        weak_card = smoother.smooth_card({"g0": 0.1})  # highly smoothed, very low mass on g0
        cards = {"weak_skill": weak_card}
        X = {"g0"}
        nu0 = {"g0": prob_to_intensity(0.01)}
        k_opt, val_opt, _ = self.optimizer.optimize_1d(X, nu0, "weak_skill", weak_card)
        # Score must be very small (< 0.5) so that standard gate threshold (e.g. 2.0) abstains
        self.assertLess(val_opt, 0.5)

    def test_shared_generic_and_provider_vocabulary(self):
        """Presence of shared generic vocabulary does not falsely inflate specialist support."""
        vocab = ["generic_code", "generic_file", "gcp_cloud", "gcp_bigquery", "docker_container"]
        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        bigquery_skill = smoother.smooth_card({"gcp_cloud": 3.0, "gcp_bigquery": 6.0, "generic_code": 1.0})
        docker_skill = smoother.smooth_card({"docker_container": 6.0, "generic_file": 1.0})
        cards = {"bigquery": bigquery_skill, "docker": docker_skill}

        # Prompt only has generic tokens
        X_generic = {"generic_code", "generic_file"}
        nu0_gen = {g: prob_to_intensity(0.05) for g in X_generic}
        _, val_bq, _ = self.optimizer.optimize_1d(X_generic, nu0_gen, "bigquery", bigquery_skill)
        _, val_dk, _ = self.optimizer.optimize_1d(X_generic, nu0_gen, "docker", docker_skill)
        # Generic prompt yields score below single-skill admission threshold (lambda_1 >= 2.0)
        self.assertLess(val_bq, 2.0)
        self.assertLess(val_dk, 2.0)

    def test_decoy_suppression(self):
        """A decoy matching unroutable capability reduces false skill selection."""
        X = {"g_unrelated", "g_generic"}
        nu0 = {g: 0.01 for g in X}
        Q_mat = {
            "skill_real": {"g_unrelated": 0.01, "g_generic": 0.30},
            "decoy_out_of_catalog": {"g_unrelated": 0.60, "g_generic": 0.35}
        }
        k_decoy, val_decoy, _ = self.optimizer.optimize_1d(X, nu0, "decoy_out_of_catalog", Q_mat["decoy_out_of_catalog"])
        k_real, val_real, _ = self.optimizer.optimize_1d(X, nu0, "skill_real", Q_mat["skill_real"])

        self.assertGreater(val_decoy, val_real)
        delta_real, _, _, _ = self.scorer.exact_marginal(X, nu0, ["decoy_out_of_catalog"], "skill_real", Q_mat, [k_decoy])
        self.assertLess(delta_real, 0.5)


# ============================================================================
# Section G: Numerical Tests (Edge Cases & Safety Guards)
# ============================================================================

class TestNumericalStability(unittest.TestCase):
    def test_per_group_contributions_tiny_nu0_non_crash(self):
        """Fix verification: per_group_contributions must NEVER crash on tiny nu0 (e.g. 1e-17)."""
        model = PresenceModel()
        opt = Optimizer(model)
        scorer = CandidateScorer(opt)
        X = {"g"}
        nu0 = {"g": 1e-17}
        Q = {"s1": {"g": 1.0}}
        # This crashed with ValueError in the prior implementation
        c_map = scorer.per_group_contributions(X, nu0, ["s1"], [1.0], "s1", Q)
        self.assertIn("g", c_map)
        self.assertTrue(math.isfinite(c_map["g"]))
        self.assertGreaterEqual(c_map["g"], 0.0)

    def test_coordinate_descent_tiny_nu0_cancellation_safety(self):
        """Fix verification: optimize_joint_coordinate_descent must NEVER crash on tiny nu0 (e.g. 1e-17)."""
        model = PresenceModel()
        opt = Optimizer(model)
        X = {"g1"}
        nu0 = {"g1": 1e-17}
        cards = {"s1": {"g1": 1.0}}
        # Initial kappa = 10.0 caused nu_map - ki_old * Q to cancel down to 0.0, crashing one_over_expm1
        k, v, diag = opt.optimize_joint_coordinate_descent(X, nu0, ["s1"], cards, kappas_init=[10.0])
        self.assertTrue(math.isfinite(v))
        self.assertEqual(len(k), 1)
        self.assertTrue(math.isfinite(k[0]))
        self.assertGreater(k[0], 0.0)

    def test_prob_extremes(self):
        """Ensure prob_to_intensity handles small and large probabilities cleanly."""
        self.assertAlmostEqual(prob_to_intensity(1e-10), 1e-10, places=9)
        self.assertAlmostEqual(prob_to_intensity(0.5), math.log(2.0), places=9)
        with self.assertRaises(ValueError):
            prob_to_intensity(0.0)
        with self.assertRaises(ValueError):
            prob_to_intensity(1.0)
        with self.assertRaises(ValueError):
            prob_to_intensity(-0.1)

    def test_intensity_extremes(self):
        """Ensure intensity_to_prob handles 0, tiny, and huge intensities without overflow."""
        self.assertEqual(intensity_to_prob(0.0), 0.0)
        self.assertAlmostEqual(intensity_to_prob(1e-10), 1e-10, places=9)
        self.assertEqual(intensity_to_prob(100.0), 1.0)
        with self.assertRaises(ValueError):
            intensity_to_prob(-1.0)

    def test_log_one_minus_exp_neg(self):
        """Verify stable computation of ln(1 - e^(-x)) across extreme scales."""
        self.assertAlmostEqual(log_one_minus_exp_neg(1.0), math.log(1.0 - math.exp(-1.0)), places=9)
        self.assertAlmostEqual(log_one_minus_exp_neg(1e-8), math.log(1e-8), delta=1e-5)
        # Extremely small x down to 1e-300
        val_tiny = log_one_minus_exp_neg(1e-50)
        self.assertAlmostEqual(val_tiny, math.log(1e-50), places=7)
        # Large x >= 37.0 => -exp(-x)
        val_large = log_one_minus_exp_neg(50.0)
        self.assertTrue(math.isfinite(val_large))
        self.assertAlmostEqual(val_large, -math.exp(-50.0), places=15)

    def test_derivatives_at_large_intensities(self):
        """Ensure no overflow in one_over_expm1 and exp_over_expm1_sq at large x."""
        self.assertAlmostEqual(one_over_expm1(100.0), math.exp(-100.0))
        self.assertAlmostEqual(exp_over_expm1_sq(100.0), math.exp(-100.0))
        self.assertTrue(math.isfinite(one_over_expm1(700.0)))
        self.assertTrue(math.isfinite(exp_over_expm1_sq(700.0)))

    def test_compute_matrix_rank_exactness(self):
        """Verify deterministic matrix rank calculation on full-rank, singular, and edge matrices."""
        # Full rank 3x3
        m_full = [
            [1.0, 0.0, 0.0],
            [0.0, 2.0, 0.0],
            [0.0, 0.0, 3.0]
        ]
        self.assertEqual(compute_matrix_rank(m_full), 3)

        # Rank deficient 3x3 (row 3 is sum of row 1 and row 2)
        m_dep = [
            [1.0, 2.0, 3.0],
            [4.0, 5.0, 6.0],
            [5.0, 7.0, 9.0]
        ]
        self.assertEqual(compute_matrix_rank(m_dep), 2)

        # 3x4 with 2 independent rows
        m_rect = [
            [1.0, 0.0, 1.0, 0.0],
            [0.0, 1.0, 0.0, 1.0],
            [2.0, 3.0, 2.0, 3.0]
        ]
        self.assertEqual(compute_matrix_rank(m_rect), 2)

        # Empty matrix
        self.assertEqual(compute_matrix_rank([]), 0)
        self.assertEqual(compute_matrix_rank([[]]), 0)

    def test_compute_matrix_conditioning_and_validation(self):
        """Verify conditioning check, pivot tracking, and rectangular input validation."""
        # 1. Full-rank well-conditioned 3x3
        m_good = [
            [2.0, 0.0, 0.0],
            [0.0, 2.0, 0.0],
            [0.0, 0.0, 2.0]
        ]
        cond_good = compute_matrix_conditioning(m_good)
        self.assertEqual(cond_good["rank"], 3)
        self.assertTrue(cond_good["is_full_rank"])
        self.assertAlmostEqual(cond_good["condition_proxy"], 1.0)

        # 2. Singular matrix
        m_sing = [
            [1.0, 2.0, 3.0],
            [2.0, 4.0, 6.0],
            [0.0, 1.0, 1.0]
        ]
        cond_sing = compute_matrix_conditioning(m_sing)
        self.assertEqual(cond_sing["rank"], 2)
        self.assertFalse(cond_sing["is_full_rank"])
        self.assertEqual(cond_sing["condition_proxy"], float("inf"))

        # 3. Irregular matrix raises ValueError
        m_bad = [
            [1.0, 2.0, 3.0],
            [4.0, 5.0]
        ]
        with self.assertRaises(ValueError):
            compute_matrix_conditioning(m_bad)
        with self.assertRaises(ValueError):
            compute_matrix_rank(m_bad)

    def test_matrix_rank_scaling_and_multi_dependency(self):
        """Benchmark and stress: 16x100 matrix with multiple linear dependencies executes in < 5 ms."""
        K = 16
        M = 100
        random.seed(42)
        mat = [[random.random() for _ in range(M)] for _ in range(K - 2)]
        # Add 2 dependent rows
        row14 = [0.5 * mat[0][j] + 0.5 * mat[1][j] for j in range(M)]
        row15 = [0.3 * mat[2][j] + 0.7 * mat[3][j] for j in range(M)]
        mat.extend([row14, row15])

        t0 = time.perf_counter()
        diag = compute_matrix_conditioning(mat)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        self.assertEqual(diag["rank"], 14)
        self.assertFalse(diag["is_full_rank"])
        self.assertLess(elapsed_ms, 15.0)  # Generous threshold, typically < 1 ms

    def test_empty_bin_prior_distortion_and_short_prompt_abstention(self):
        """
        Mathematical proof for Finding 5: Jeffreys prior (alpha=0.5, beta=0.5) in unpopulated
        length bins (e.g. Bin 0 [0, 50)) defaults to b0=0.50, causing a 92% score collapse
        and guaranteeing false negative abstention on short prompts.
        """
        vocab = [f"g{i}" for i in range(100)]
        bg = BackgroundModel(vocab)
        # Empty Bin 0 [0, 50)
        nu0_bin0 = {"g1": bg.get_nu0("g1", 20), "g2": bg.get_nu0("g2", 20)}
        self.assertEqual(bg.get_b0("g1", 20), 0.50)

        # Populated Bin 1 [50, 150) with 138 training negatives
        bg.fit_negative_prompts([(100, {"g10"})] * 138)
        nu0_bin1 = {"g1": bg.get_nu0("g1", 100), "g2": bg.get_nu0("g2", 100)}
        self.assertAlmostEqual(bg.get_b0("g1", 100), 0.5 / 139.0, places=5)

        smoother = CardSmoother(vocab, mu=1.0, N_min=10.0)
        card = smoother.smooth_card({"g1": 5.0, "g2": 5.0})
        opt = Optimizer(PresenceModel())

        _, v_bin0, _ = opt.optimize_1d({"g1", "g2"}, nu0_bin0, "s1", card)
        _, v_bin1, _ = opt.optimize_1d({"g1", "g2"}, nu0_bin1, "s1", card)

        # Populated bin achieves normal signal (~10.60)
        self.assertGreater(v_bin1, 10.0)
        # Empty bin suffers severe collapse (< 1.0)
        self.assertLess(v_bin0, 1.0)
        # Score ratio is < 0.10 (over 90% score loss due strictly to empty-bin prior)
        self.assertLess(v_bin0 / v_bin1, 0.10)

    def test_check_companion_admission_api(self):
        """Verify check_companion_admission helper on CandidateScorer and Route6MathEngine."""
        vocab = ["g1", "g2", "g3"]
        engine = Route6MathEngine(vocab)
        # Clean rejection: delta <= 0
        self.assertFalse(engine.check_companion_admission(0.0, 2))
        self.assertFalse(engine.check_companion_admission(-1.0, 3))
        # Default rule requires support >= 2
        self.assertFalse(engine.check_companion_admission(3.5, 1))  # support 1 < 2 -> REJECTED
        self.assertTrue(engine.check_companion_admission(3.5, 2))   # support 2 >= 2 -> ADMITTED
        self.assertTrue(engine.check_companion_admission(3.5, 3))   # support 3 >= 2 -> ADMITTED
        # Ablation rule allows min_support=1
        self.assertTrue(engine.check_companion_admission(3.5, 1, min_support=1))


# ============================================================================
# Section H: Serialization & Budget Tests
# ============================================================================

class TestSerializationAndBudget(unittest.TestCase):
    def test_deterministic_serialization_round_trip(self):
        """Verify bitwise-reproducible state serialization to JSON and round-trip reconstruction."""
        vocab = ["g1", "g2", "g3"]
        engine = Route6MathEngine(vocab, default_delta=0.4, kappa_max=45.0)
        engine.background_model.fit_negative_prompts([(20, {"g1"}), (80, {"g2"})])

        json_str1 = engine.to_json()
        hash1 = engine.compute_state_hash()

        # Reconstruct from JSON
        engine2 = Route6MathEngine.from_json(json_str1)
        json_str2 = engine2.to_json()
        hash2 = engine2.compute_state_hash()

        self.assertEqual(json_str1, json_str2)
        self.assertEqual(hash1, hash2)
        self.assertEqual(engine2.vocabulary, vocab)
        self.assertEqual(engine2.scorer.default_delta, 0.4)
        self.assertEqual(engine2.optimizer.kappa_max, 45.0)

    def test_complete_round_budget_semantics(self):
        """Verify complete-round budget checks."""
        engine = Route6MathEngine(["g1", "g2"])
        # If elapsed is 40ms, budget is 50ms, next round cost estimate is 15ms => reject round!
        can_commit = engine.scorer.check_round_budget(elapsed_ms=40.0, budget_ms=50.0, estimated_next_round_cost_ms=15.0)
        self.assertFalse(can_commit)

        # If elapsed is 10ms, budget is 50ms, next round is 15ms => accept round!
        can_commit2 = engine.scorer.check_round_budget(elapsed_ms=10.0, budget_ms=50.0, estimated_next_round_cost_ms=15.0)
        self.assertTrue(can_commit2)


# ============================================================================
# Section I: Performance Tests & Operational Counts
# ============================================================================

class TestPerformance(unittest.TestCase):
    def test_microbenchmarks_and_operation_counts(self):
        """Measure cold and warm execution latencies and operation counts."""
        vocab = [f"group_{i:03d}" for i in range(100)]
        engine = Route6MathEngine(vocab)

        random.seed(123)
        cards = {}
        for s in range(20):
            c_name = f"skill_{s}"
            cnts = {f"group_{random.randint(0, 99):03d}": random.uniform(1.0, 5.0) for _ in range(5)}
            cards[c_name] = engine.card_smoother.smooth_card(cnts)

        X = {f"group_{i:03d}" for i in range(15)}
        nu0 = {g: 0.005 for g in X}

        # Cold execution
        t0 = time.perf_counter()
        k_1d, v_1d, _ = engine.optimizer.optimize_1d(X, nu0, "skill_0", cards["skill_0"])
        cold_time_1d = (time.perf_counter() - t0) * 1000.0

        # Warm execution across all 20 skills
        t1 = time.perf_counter()
        scores = []
        for s in range(20):
            c_name = f"skill_{s}"
            k, v, _ = engine.optimizer.optimize_1d(X, nu0, c_name, cards[c_name])
            scores.append((v, c_name))
        warm_time_20 = (time.perf_counter() - t1) * 1000.0

        # Joint fit top 4 skills
        scores.sort(reverse=True)
        top4 = [s[1] for s in scores[:4]]
        t2 = time.perf_counter()
        k_joint, v_joint, diag_joint = engine.optimizer.optimize_joint(X, nu0, top4, cards)
        joint_time_4 = (time.perf_counter() - t2) * 1000.0

        counts = engine.get_operation_counts()

        self.assertLess(warm_time_20, 50.0)
        self.assertLess(joint_time_4, 30.0)
        self.assertTrue(diag_joint["converged"])
        self.assertGreater(counts["solve_1d_count"], 0)
        self.assertGreater(counts["eval_objective_count"], 0)


if __name__ == "__main__":
    unittest.main()
