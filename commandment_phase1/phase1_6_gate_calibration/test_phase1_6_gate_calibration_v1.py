#!/usr/bin/env python3
"""
test_phase1_6_gate_calibration_v1.py
Focused unit test suite using synthetic fixtures for The Commandment Phase 1.6 calibration runner.
Strict zero-leakage: does not access Phase 1.5 data or execute live benchmark scoring.
"""

import math
import unittest
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Synthetic test implementations of the exact protocol formulas
# ---------------------------------------------------------------------------

def evaluate_threshold_gate(score: float, tau: float) -> bool:
    """Universal threshold gate activation: score >= tau."""
    return score >= tau

def evaluate_gate_c1(meta_top_id: str, meta_top_score: float,
                      body_top_id: str, body_top_score: float) -> bool:
    """Gate C1: Top-1 Strict Agreement."""
    if meta_top_score <= 0.0 or body_top_score <= 0.0:
        return False
    return meta_top_id == body_top_id

def evaluate_gate_c2(meta_top3: list[tuple[str, float]],
                      body_top3: list[tuple[str, float]]) -> bool:
    """Gate C2: Top-3 Candidate Set Intersection with score > 0."""
    meta_pos = {doc_id for doc_id, score in meta_top3 if score > 0.0}
    body_pos = {doc_id for doc_id, score in body_top3 if score > 0.0}
    if not meta_pos or not body_pos:
        return False
    return len(meta_pos.intersection(body_pos)) >= 1

def evaluate_gate_c3(meta_score: float, body_score: float,
                      tau_a: float, tau_b: float) -> bool:
    """Gate C3: Conjunctive Independent Thresholds."""
    return (meta_score >= tau_a) and (body_score >= tau_b)

def evaluate_gate_margin(top1_score: float, top2_score: float,
                          tau: float, delta_min: float) -> bool:
    """Gate D1/D2: Absolute threshold and score margin."""
    return (top1_score >= tau) and ((top1_score - top2_score) >= delta_min)

def calculate_norm_score(s_max: float, n_q: int) -> float:
    """Gate E: Zero-division safe query length normalization."""
    return s_max / math.log(math.e + n_q)

def evaluate_gate_e(s_max: float, n_q: int, tau_e: float) -> bool:
    """Gate E: Normalization threshold."""
    return calculate_norm_score(s_max, n_q) >= tau_e

def canonical_rrf(ranked_b: list[tuple[str, float]],
                  ranked_c: list[tuple[str, float]],
                  k_rrf: int = 60, max_k: int = 8) -> list[dict]:
    """Canonical RRF fusion with zero-score exclusion and 4-level tie breaking."""
    b_valid = [(doc_id, score) for doc_id, score in ranked_b if score > 0.0]
    c_valid = [(doc_id, score) for doc_id, score in ranked_c if score > 0.0]

    rank_b = {doc_id: i + 1 for i, (doc_id, _) in enumerate(b_valid)}
    rank_c = {doc_id: i + 1 for i, (doc_id, _) in enumerate(c_valid)}

    all_ids = set(list(rank_b.keys()) + list(rank_c.keys()))
    if not all_ids:
        return []

    results = []
    for did in all_ids:
        score_rrf = 0.0
        rb = rank_b.get(did, None)
        rc = rank_c.get(did, None)
        if rb is not None:
            score_rrf += 1.0 / (k_rrf + rb)
        if rc is not None:
            score_rrf += 1.0 / (k_rrf + rc)

        results.append({
            "doc_id": did,
            "score": score_rrf,
            "rank_b": rb if rb is not None else 999999,
            "rank_c": rc if rc is not None else 999999
        })

    # Tie-breaking: RRF score desc, rank_b asc, doc_id asc
    results.sort(key=lambda x: (-x["score"], x["rank_b"], x["doc_id"]))
    return results[:max_k]

def compute_macro_recall(per_prompt_recalls: list[float], denominator: int = 31) -> float:
    """Compute macro recall over required skill prompts."""
    return sum(per_prompt_recalls) / denominator


class TestCalibrationRunnerUnitTests(unittest.TestCase):
    """Unit tests for calibration runner components using synthetic data."""

    def test_threshold_boundaries(self):
        """Test exact equality passes, lower abstains."""
        self.assertTrue(evaluate_threshold_gate(10.0, 10.0))
        self.assertTrue(evaluate_threshold_gate(10.0001, 10.0))
        self.assertFalse(evaluate_threshold_gate(9.9999, 10.0))
        self.assertFalse(evaluate_threshold_gate(0.0, 10.0))

    def test_gate_c1_strict_agreement(self):
        """Test Gate C1 requires matching top-1 IDs and strictly positive scores."""
        self.assertTrue(evaluate_gate_c1("skill_a", 12.5, "skill_a", 18.2))
        self.assertFalse(evaluate_gate_c1("skill_a", 12.5, "skill_b", 18.2))
        # Non-positive scores must cause abstention
        self.assertFalse(evaluate_gate_c1("skill_a", 0.0, "skill_a", 18.2))
        self.assertFalse(evaluate_gate_c1("skill_a", 12.5, "skill_a", 0.0))

    def test_gate_c2_top3_intersection(self):
        """Test Gate C2 candidate set intersection."""
        meta_top3 = [("s1", 10.0), ("s2", 8.0), ("s3", 5.0)]
        body_top3 = [("s4", 20.0), ("s2", 15.0), ("s5", 10.0)]
        self.assertTrue(evaluate_gate_c2(meta_top3, body_top3))

        # Disjoint
        body_disjoint = [("s4", 20.0), ("s6", 15.0), ("s5", 10.0)]
        self.assertFalse(evaluate_gate_c2(meta_top3, body_disjoint))

        # Zero-score items must not count in intersection
        meta_with_zero = [("s1", 10.0), ("s2", 0.0), ("s3", 0.0)]
        body_with_zero = [("s4", 20.0), ("s2", 0.0), ("s5", 0.0)]
        self.assertFalse(evaluate_gate_c2(meta_with_zero, body_with_zero))

    def test_gate_c3_conjunctive(self):
        """Test Gate C3 conjunctive thresholds."""
        self.assertTrue(evaluate_gate_c3(10.0, 16.0, 10.0, 16.0))
        self.assertTrue(evaluate_gate_c3(11.0, 18.0, 10.0, 16.0))
        self.assertFalse(evaluate_gate_c3(9.9, 20.0, 10.0, 16.0))
        self.assertFalse(evaluate_gate_c3(12.0, 15.9, 10.0, 16.0))

    def test_gate_margin_edge_cases(self):
        """Test Gate D margin calculation including 0-padding for single candidate."""
        # Top 1 meets tau and margin meets delta
        self.assertTrue(evaluate_gate_margin(12.0, 8.0, 10.0, 3.0))
        # Margin insufficient
        self.assertFalse(evaluate_gate_margin(12.0, 10.0, 10.0, 3.0))
        # Top 1 below tau
        self.assertFalse(evaluate_gate_margin(9.0, 4.0, 10.0, 3.0))
        # Only 1 candidate available: second score is 0.0
        self.assertTrue(evaluate_gate_margin(10.0, 0.0, 10.0, 5.0))
        self.assertFalse(evaluate_gate_margin(4.0, 0.0, 10.0, 3.0))

    def test_gate_e_safe_normalization(self):
        """Test Gate E zero-division safety and length dampening."""
        # When n_q = 0: denominator = ln(e + 0) = ln(e) = 1.0 -> norm_score = s_max
        self.assertAlmostEqual(calculate_norm_score(10.0, 0), 10.0, places=5)
        # When n_q > 0: norm_score < s_max
        score_5 = calculate_norm_score(10.0, 5)
        self.assertLess(score_5, 10.0)
        self.assertGreater(score_5, 0.0)

    def test_canonical_rrf_scoring_and_tie_breaking(self):
        """Test Canonical RRF score formula, bounds, and tie-breaking."""
        # Perfect top-1 in both systems: score = 1/61 + 1/61 = 2/61
        b = [("s1", 10.0), ("s2", 5.0)]
        c = [("s1", 20.0), ("s3", 10.0)]
        res = canonical_rrf(b, c, k_rrf=60)
        self.assertEqual(res[0]["doc_id"], "s1")
        self.assertAlmostEqual(res[0]["score"], 2.0 / 61.0, places=6)

        # Tie-break test: identical RRF scores resolved by rank_b
        b_tie = [("sA", 5.0), ("sB", 0.0)]  # sA has rank_b=1
        c_tie = [("sA", 0.0), ("sB", 5.0)]  # sB has rank_c=1
        # RRF for sA: 1/61 + 0; RRF for sB: 0 + 1/61 -> identical score
        res_tie = canonical_rrf(b_tie, c_tie, k_rrf=60)
        self.assertEqual(res_tie[0]["doc_id"], "sA")  # rank_b=1 beats rank_b=999999

    def test_macro_recall_abstention_penalty(self):
        """Test that gate abstention on required-skill prompts receives strict 0.0 recall."""
        # 31 prompts: 28 recall 1.0, 3 abstained (recall 0.0)
        recalls = [1.0] * 28 + [0.0] * 3
        macro = compute_macro_recall(recalls, denominator=31)
        expected = 28.0 / 31.0
        self.assertAlmostEqual(macro, expected, places=5)
        self.assertTrue(macro >= 0.90)  # 28/31 = 90.32% -> Feasible!

        # 4 abstained: 27/31 = 87.1% -> Infeasible!
        recalls_fail = [1.0] * 27 + [0.0] * 4
        macro_fail = compute_macro_recall(recalls_fail, denominator=31)
        self.assertLess(macro_fail, 0.90)

    def test_lexicographical_hierarchy(self):
        """Test selection hierarchy preference order."""
        # Preference: Lowest FPR -> Lowest CapGap Inj -> Highest Recall -> Highest Cov -> Complexity
        complexity_ranks = {
            "GateA": 1, "GateB": 2, "GateE": 3, "GateC1": 4,
            "GateC2": 5, "GateD1": 6, "GateD2": 7, "GateC3": 8
        }
        # Cand 1: FPR=0.05, CapGap=0.10, Recall=0.95
        # Cand 2: FPR=0.05, CapGap=0.05, Recall=0.92 -> Cand 2 wins on CapGap!
        cand1 = {"fpr": 0.05, "cap_gap": 0.10, "recall": 0.95, "coverage": 0.95, "family": "GateA", "id": "A1"}
        cand2 = {"fpr": 0.05, "cap_gap": 0.05, "recall": 0.92, "coverage": 0.95, "family": "GateA", "id": "A2"}
        sort_key = lambda c: (c["fpr"], c["cap_gap"], -c["recall"], -c["coverage"], complexity_ranks[c["family"]], c["id"])
        sorted_cands = sorted([cand1, cand2], key=sort_key)
        self.assertEqual(sorted_cands[0]["id"], "A2")


if __name__ == "__main__":
    unittest.main()
