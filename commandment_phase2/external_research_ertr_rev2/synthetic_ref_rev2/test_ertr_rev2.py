"""Expanded adversarial & regression verification suite for ERTR Revision 2.

Covers ERTR-F01 through ERTR-F08, Section 9 aspect extraction, knapsack non-optimality,
and cluster/CV violation of naive Clopper-Pearson bounds.
"""

from __future__ import annotations

from fractions import Fraction
import math
import random
import unittest

from aspect_extraction_rev2 import extract_aspects_ler_rev2
from bm25f_ref_rev2 import (
    BM25FRev2,
    FieldedDocRev2,
    post_saturation_field_bm25_rev2,
    simple_tokenize_rev2,
)
from calibration_ref_rev2 import (
    BinaryOutcomeRecord,
    clopper_pearson_upper,
    compute_separated_metrics,
    minimum_clean_sample_size,
)
from fusion_ref_rev2 import tmm_exact_integer_fuse_rev2
from selective_gate_ref_rev2 import (
    CandidateConditionedSignals,
    QueryLevelSignals,
    apply_activation_hypothesis,
    evaluate_selective_gate_rev2,
)
from shared_evidence_matrix_rev2 import (
    build_adversarial_comparator_suite,
    run_shared_evidence_comparators,
)
from xquad_aspect_ref_rev2 import (
    InfeasibleSelectionError,
    SelectionCandidateRev2,
    evaluate_set_coverage_objective,
    xquad_select_shortlist_rev2,
)


class TestERTRF01FusionMathematics(unittest.TestCase):
    def test_empty_channel_uses_active_weight_sum_not_static(self) -> None:
        ch0 = [("skill-a", 100_000), ("skill-b", 50_000)]
        ch1: list[tuple[str, int]] = []
        weights = (Fraction(1, 1), Fraction(1, 1))

        static_res, _, w_stat = tmm_exact_integer_fuse_rev2(
            [ch0, ch1], weights, use_active_denominator=False
        )
        active_res, _, w_act = tmm_exact_integer_fuse_rev2(
            [ch0, ch1], weights, use_active_denominator=True
        )
        self.assertEqual(w_stat, Fraction(2, 1))
        self.assertEqual(w_act, Fraction(1, 1))
        # Reproduced defect: static denom produces 0.5 instead of 1.0
        self.assertEqual(static_res[0], ("skill-a", Fraction(1, 2)))
        # Fixed active denom yields exact 1.0
        self.assertEqual(active_res[0], ("skill-a", Fraction(1, 1)))
        self.assertEqual(active_res[1], ("skill-b", Fraction(1, 2)))

    def test_within_query_ranking_strictly_invariant_across_denominators(self) -> None:
        rng = random.Random(20261212)
        weights = (Fraction(1, 1), Fraction(4, 5), Fraction(6, 5))
        for _ in range(50):
            ids = [f"doc-{i}" for i in range(10)]
            c0 = [(did, rng.randint(0, 250_000)) for did in ids]
            c1 = [(did, rng.randint(0, 250_000)) for did in ids] if rng.random() > 0.3 else []
            c2 = [(did, rng.randint(0, 250_000)) for did in ids] if rng.random() > 0.3 else []
            r_stat, _, _ = tmm_exact_integer_fuse_rev2(
                [c0, c1, c2], weights, use_active_denominator=False
            )
            r_act, _, _ = tmm_exact_integer_fuse_rev2(
                [c0, c1, c2], weights, use_active_denominator=True
            )
            self.assertEqual([x[0] for x in r_stat], [x[0] for x in r_act])


class TestERTRF02StatisticalCalibration(unittest.TestCase):
    def test_five_separated_estimators_and_negative_fpr_vs_selective_risk(self) -> None:
        # 120 negative prompts: 5 activated by candidate (all FPs), 1 vetoed from frozen
        # 20 capgap prompts: 0 activated
        # 10 required prompts: 8 frozen-open (all ok), 2 frozen-closed (1 recovered cleanly, 1 closed)
        recs = (
            [BinaryOutcomeRecord(f"neg-{i}", "NEGATIVE", True, False, True) for i in range(4)]
            + [BinaryOutcomeRecord("neg-4", "NEGATIVE", True, True, True)]
            + [BinaryOutcomeRecord("neg-veto", "NEGATIVE", False, True, False)]
            + [BinaryOutcomeRecord(f"neg-ok-{i}", "NEGATIVE", False, False, False) for i in range(114)]
            + [BinaryOutcomeRecord(f"gap-{i}", "CAPABILITY_GAP", False, False, False) for i in range(20)]
            + [BinaryOutcomeRecord(f"req-o-{i}", "REQUIRED", True, True, False) for i in range(8)]
            + [BinaryOutcomeRecord("req-rec", "REQUIRED", True, False, False)]
            + [BinaryOutcomeRecord("req-miss", "REQUIRED", False, False, False)]
        )
        rep = compute_separated_metrics(recs, alpha=0.05)
        self.assertEqual(rep.negative_total, 120)
        self.assertEqual(rep.negative_activations, 5)
        self.assertAlmostEqual(rep.negative_fpr, 5 / 120, places=6)
        self.assertEqual(rep.accepted_total, 14)  # 5 neg + 8 req_open + 1 req_rec
        self.assertEqual(rep.accepted_errors, 5)
        # Conditional selective error is 5/14 = 0.357143, NOT canonical negative FPR (0.041667)!
        self.assertAlmostEqual(rep.selective_error_conditional, 5 / 14, places=6)
        self.assertNotAlmostEqual(rep.selective_error_conditional, rep.negative_fpr, places=2)
        self.assertEqual(rep.valid_frozen_closed_total, 2)
        self.assertEqual(rep.valid_recovered_clean, 1)
        self.assertAlmostEqual(rep.valid_recovery_rate, 0.5, places=6)
        self.assertEqual(rep.incremental_false_activations, 4)
        self.assertEqual(rep.nonvalid_frozen_closed_total, 138)  # 118 neg + 20 capgap closed by frozen
        self.assertEqual(rep.vetoed_frozen_false_activations, 1)

    def test_sample_size_feasibility_and_cluster_correlation_anti_coverage(self) -> None:
        # N=50 zero-error capgap UCB > 5.81%
        self.assertGreater(clopper_pearson_upper(0, 50, 0.05), 0.058)
        # Need >= 59 i.i.d. zero-error samples for 95% UCB <= 5%
        self.assertEqual(minimum_clean_sample_size(0.05, alpha=0.05, errors=0), 59)
        # At 2 errors in 120, UCB > 5.0%
        self.assertGreater(clopper_pearson_upper(2, 120, 0.05), 0.05)

        # Explicitly reject invalid usage flag
        with self.assertRaises(ValueError):
            compute_separated_metrics([], assume_iid_fixed_classifier=False)

        # Synthetic cluster-correlated demonstration: 30 independent clusters x 4 cloned prompts (N=120)
        # True event rate p = 0.12. Naive i.i.d. CP over 120 prompts under-covers nominal 95% sharply.
        rng = random.Random(77)
        true_p = 0.12
        covered_naive = 0
        covered_cluster = 0
        trials = 400
        for _ in range(trials):
            cluster_errs = [1 if rng.random() < true_p else 0 for _ in range(30)]
            naive_errs = sum(cluster_errs) * 4
            if clopper_pearson_upper(naive_errs, 120, 0.05) >= true_p:
                covered_naive += 1
            if clopper_pearson_upper(sum(cluster_errs), 30, 0.05) >= true_p:
                covered_cluster += 1
        self.assertLess(covered_naive / trials, 0.90)
        self.assertGreaterEqual(covered_cluster / trials, 0.94)


class TestERTRF03ActivationContract(unittest.TestCase):
    def test_ineligible_specificity_forces_effective_confidence_zero(self) -> None:
        q_sig = QueryLevelSignals(False, False, top1_top2_meta_margin=25.0, top1_top2_full_margin=35.0)
        c_sig = CandidateConditionedSignals("doc-x", "doc-x", 30.0, 40.0, 4.9, 10.0)
        dec = evaluate_selective_gate_rev2(q_sig, c_sig, tau_kappa=0.72, min_specificity=0.50)
        # Contradiction eliminated: raw_unfiltered_score is high, yet effective confidence is 0!
        self.assertGreater(dec.raw_unfiltered_score, 0.9)
        self.assertFalse(dec.eligible)
        self.assertFalse(dec.activate)
        self.assertEqual(dec.effective_confidence, 0.0)
        self.assertEqual(dec.effective_confidence_units, 0)

    def test_three_activation_hypotheses_are_non_equivalent(self) -> None:
        q_sig = QueryLevelSignals(False, False, top1_top2_meta_margin=25.0, top1_top2_full_margin=35.0)
        low_spec = CandidateConditionedSignals("doc-x", "doc-x", 30.0, 40.0, 4.9, 10.0)
        # Suppose frozen gate was OPEN falsely on this query:
        inc = apply_activation_hypothesis(
            mode="INCREMENTAL_RECOVERY", frozen_gate_active=True, q_sig=q_sig, c_sig=low_spec
        )
        veto = apply_activation_hypothesis(
            mode="VETO_FILTER", frozen_gate_active=True, q_sig=q_sig, c_sig=low_spec
        )
        rep = apply_activation_hypothesis(
            mode="FULL_REPLACEMENT", frozen_gate_active=True, q_sig=q_sig, c_sig=low_spec
        )
        self.assertTrue(inc.activate)   # Incremental recovery cannot veto frozen false positives
        self.assertFalse(veto.activate)  # Veto filter vetoes low specificity!
        self.assertFalse(rep.activate)

        # Hard provider exclusion blocks even frozen-open or rule paths
        q_excl = QueryLevelSignals(True, True, 20.0, 20.0)
        self.assertFalse(
            evaluate_selective_gate_rev2(q_excl, low_spec).activate
        )


class TestERTRF04AndF05BudgetAndRuleLocks(unittest.TestCase):
    def test_budget_enforced_across_every_path(self) -> None:
        c100 = SelectionCandidateRev2("S100", 0.90, (0.90,), token_cost=100)
        c100_no = SelectionCandidateRev2("S100", 0.90, (), token_cost=100)
        c10 = SelectionCandidateRev2("S10", 0.50, (0.50,), token_cost=10)
        c0 = SelectionCandidateRev2("S0", 0.40, (0.40,), token_cost=0)

        # 1. Oversized first candidate under 10-token cap -> returns []
        self.assertEqual(xquad_select_shortlist_rev2([c100], max_k=8, max_tokens=10), [])
        # 2. No-aspect branch under 10-token cap -> returns []
        self.assertEqual(xquad_select_shortlist_rev2([c100_no], max_k=8, max_tokens=10), [])
        # 3. Zero budget retains only 0-cost items
        self.assertEqual([d for d, _ in xquad_select_shortlist_rev2([c10, c0], max_k=8, max_tokens=0)], ["S0"])
        # 4. Exact budget accepts exact fit
        self.assertEqual([d for d, _ in xquad_select_shortlist_rev2([c10], max_k=8, max_tokens=10)], ["S10"])

    def test_rule_locks_coverage_budget_and_infeasibility(self) -> None:
        cands = [
            SelectionCandidateRev2("R1", 0.70, (0.98, 0.02, 0.02), token_cost=100),
            SelectionCandidateRev2("R1_dup", 0.85, (0.95, 0.02, 0.02), token_cost=100),
            SelectionCandidateRev2("S2", 0.60, (0.02, 0.95, 0.02), token_cost=100),
            SelectionCandidateRev2("S3", 0.55, (0.02, 0.02, 0.95), token_cost=100),
        ]
        # R1 lock consumes 100 tokens & covers aspect 0 -> remaining budget 200 picks S2, S3 (not R1_dup!)
        res = xquad_select_shortlist_rev2(
            cands, locked_ids=("R1", "R1"), lam=0.65, max_k=3, max_tokens=300
        )
        self.assertEqual(res[0][0], "R1")
        self.assertEqual(set(d for d, _ in res), {"R1", "S2", "S3"})

        # Mandatory locks exceeding budget or max_k raise InfeasibleSelectionError
        with self.assertRaises(InfeasibleSelectionError):
            xquad_select_shortlist_rev2(cands, locked_ids=("R1", "S2"), max_k=3, max_tokens=150)
        with self.assertRaises(InfeasibleSelectionError):
            xquad_select_shortlist_rev2(cands, locked_ids=("R1", "S2"), max_k=1, max_tokens=500)

    def test_knapsack_counterexample_where_unweighted_greedy_suboptimal(self) -> None:
        # Classical unweighted-greedy-vs-knapsack counterexample:
        # Big picks cost 60 (val=0.55); Small1 + Small2 cost 50+50=100 (joint val > 0.55) under budget 100
        big = SelectionCandidateRev2("Big", 0.55, (0.55, 0.55), token_cost=60)
        s1 = SelectionCandidateRev2("Small1", 0.50, (0.90, 0.05), token_cost=50)
        s2 = SelectionCandidateRev2("Small2", 0.50, (0.05, 0.90), token_cost=50)
        greedy = [d for d, _ in xquad_select_shortlist_rev2([big, s1, s2], lam=0.55, max_k=3, max_tokens=100)]
        val_greedy = evaluate_set_coverage_objective(greedy, [big, s1, s2], lam=0.55)
        val_opt = evaluate_set_coverage_objective(["Small1", "Small2"], [big, s1, s2], lam=0.55)
        # Unweighted greedy selects Big first (60 tokens) leaving insufficient budget for Small1+Small2,
        # strictly lower than optimal feasible subset {Small1, Small2} under knapsack budget!
        self.assertEqual(greedy, ["Big"])
        self.assertLess(val_greedy, val_opt)


class TestERTRF07SharedEvidenceMatrix(unittest.TestCase):
    def test_balanced_adversarial_suite_no_cherry_picking(self) -> None:
        scenarios = build_adversarial_comparator_suite()
        outcomes = {s.name: run_shared_evidence_comparators(s) for s in scenarios}

        # S1: Weak-aspect generalist G fools NMARRF & Score-Aware, whereas xQuAD & Coverage recover {S1,S2,S3}
        s1 = outcomes["S1_three_specialists_vs_weak_aspect_generalist"]
        self.assertTrue(s1["xquad_055"]["complete"])
        self.assertTrue(s1["coverage_objective"]["complete"])
        self.assertFalse(s1["score_aware"]["complete"])
        self.assertFalse(s1["nmarrf"]["complete"])

        # S2: Strong true generalist beats noisy specialists under balanced comparators
        s2 = outcomes["S2_strong_true_generalist_vs_weak_specialists"]
        self.assertTrue(s2["score_aware"]["complete"])
        self.assertTrue(s2["xquad_055"]["complete"])

        # S3: Sibling crowding hurts global Score-Aware; diversified methods recover orthogonal specialists
        s3 = outcomes["S3_redundant_sibling_crowding"]
        self.assertFalse(s3["score_aware"]["complete"])
        self.assertTrue(s3["xquad_055"]["complete"])

        # S4: Incorrect aspect split -> Pure Coverage (lam=0.9999) fails to NoiseA while Score-Aware & balanced xQuAD keep UnifiedTrue!
        s4 = outcomes["S4_incorrect_aspect_split_noise_trap"]
        self.assertTrue(s4["score_aware"]["complete"])
        self.assertTrue(s4["xquad_055"]["complete"])
        self.assertFalse(s4["coverage_objective"]["complete"])

        # S5: Mandatory lock lambda-sensitivity: at lam=0.55 S1_dup's high base_rel still wins slot 3;
        # at lam=0.75 (and pure coverage / NMARRF) slot 3 pivots cleanly to S3.
        s5 = outcomes["S5_mandatory_rule_lock_lambda_boundary"]
        self.assertFalse(s5["score_aware"]["complete"])
        self.assertFalse(s5["xquad_055"]["complete"])
        self.assertTrue(s5["xquad_075"]["complete"])
        self.assertTrue(s5["coverage_objective"]["complete"])

        # S6: Honest greedy limitation: moderate generalist (0.52 across all 3 aspects) wins step-1 greedy xQuAD & coverage!
        s6 = outcomes["S6_moderate_generalist_greedy_step1_trap"]
        self.assertFalse(s6["xquad_055"]["complete"])
        self.assertFalse(s6["xquad_075"]["complete"])
        self.assertFalse(s6["coverage_objective"]["complete"])


class TestERTRF08BM25FIsolationAndSection9Aspects(unittest.TestCase):
    def test_duplicate_id_rejected_and_matched_pre_vs_post_saturation(self) -> None:
        d1 = FieldedDocRev2("skill-a", {"name": ("deploy",), "core": ("deploy",), "body": ("deploy",)})
        with self.assertRaises(ValueError):
            BM25FRev2([d1, d1], ("name", "core", "body"), {"name": 1.2, "core": 1.0, "body": 0.8}, {"name": 0.5, "core": 0.5, "body": 0.5})

        d_focus = FieldedDocRev2(
            "skill-focus",
            {"name": ("deploy",), "core": ("canary", "rollout"), "body": ("deploy", "bluegreen")},
            anti_terms=("legacy",),
        )
        docs = [d1, d_focus]
        w = {"name": 1.2, "core": 1.0, "body": 0.8}
        b = {"name": 0.5, "core": 0.5, "body": 0.5}
        bm25f = BM25FRev2(docs, ("name", "core", "body"), w, b)
        post_sat = post_saturation_field_bm25_rev2(docs, ("name", "core", "body"), w, b, ["deploy"], use_global_idf=True)
        pre_res = {r["doc_id"]: r["score"] for r in bm25f.score_query(["deploy", "bluegreen"])}
        self.assertGreater(pre_res["skill-focus"], pre_res["skill-a"])
        # Matched single-term check proves post-saturation over-stacks 3-field repetition
        pre_single = {r["doc_id"]: r["score"] for r in bm25f.score_query(["deploy"])}
        self.assertGreater(post_sat["skill-a"], pre_single["skill-a"])

        # Scoped negative anti-term penalty attenuates conflicting skill safely
        bm_neg = BM25FRev2(docs, ("name", "core", "body"), w, b, alpha_neg=0.8)
        sc_no_neg = {r["doc_id"]: r["score"] for r in bm25f.score_query(["deploy", "legacy"])}
        sc_with_neg = {r["doc_id"]: r["score"] for r in bm_neg.score_query(["deploy", "legacy"])}
        self.assertLess(sc_with_neg["skill-focus"], sc_no_neg["skill-focus"])

    def test_section9_negation_coordinated_lists_quotes_code_and_five_plus_reqs(self) -> None:
        # 1. Exact prompt A: "Do not deploy; only review the changes"
        res_neg = extract_aspects_ler_rev2("Do not deploy; only review the changes")
        self.assertIn("deploy", res_neg.negated_terms)
        self.assertEqual(res_neg.positive_aspects, (("review", "changes"),))
        for pos in res_neg.positive_aspects:
            self.assertNotIn("deploy", pos)
        self.assertIn("deploy", res_neg.raw_query_tokens)

        # 2. Exact prompt B: "Use Python, pandas, and NumPy" -> zero meaningful tokens dropped!
        res_list = extract_aspects_ler_rev2("Use Python, pandas, and NumPy")
        flat_pos = {t for asp in res_list.positive_aspects for t in asp}
        self.assertTrue({"use", "python", "pandas", "numpy"}.issubset(flat_pos))

        # 3. Quoted & backticked inline code spans preserved atomically
        res_q = extract_aspects_ler_rev2('Run `git rebase -i` and inspect "foo, bar; baz" logs')
        self.assertEqual(len(res_q.protected_spans), 2)
        flat_q = {t for asp in res_q.positive_aspects for t in asp}
        self.assertTrue({"git", "rebase", "foo", "bar", "baz", "logs"}.issubset(flat_q))

        # 4. Five+ distinct requirements handled without discarding tail tokens
        res_5 = extract_aspects_ler_rev2(
            "Parse PDF invoices, extract Excel tables, plot SVG charts, audit SQL indexes, then generate changelog"
        )
        flat_5 = {t for asp in res_5.positive_aspects for t in asp}
        self.assertTrue({"pdf", "excel", "svg", "sql", "changelog"}.issubset(flat_5))


if __name__ == "__main__":
    unittest.main(verbosity=2)
