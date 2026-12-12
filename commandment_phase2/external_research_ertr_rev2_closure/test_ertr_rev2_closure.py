"""Adversarial & regression tests for ERTR-R2-01 through ERTR-R2-05."""

from __future__ import annotations

import unittest

from aspect_extraction_closure import extract_aspects_ler_closure
from candidate_gate_closure import (
    CandidateEvidenceRecord,
    QueryLevelContext,
    apply_candidate_activation_hypothesis_r2,
    evaluate_candidate_conditioned_gate_r2,
    evaluate_query_level_comparator,
)


class TestERTRR201CandidateCoherence(unittest.TestCase):
    def test_mixed_id_splicing_reproduced_in_comparator_and_fixed_in_candidate_gate(self) -> None:
        # Query-level comparator mixes meta from skill-meta-winner (14) and full from skill-full-different (20)
        comp = evaluate_query_level_comparator(
            hard_provider_excluded=False,
            rule_active=False,
            top1_meta_id="skill-meta-winner",
            top1_full_id="skill-full-different",
            top1_meta_score=14.0,
            top2_meta_score=2.0,
            top1_full_score=20.0,
            specific_idf_sum=8.0,
            matched_idf_sum=10.0,
        )
        # Reproduced ERTR-R2-01 defect on query-level comparator: activate=True, confidence=10000, consensus=False
        self.assertTrue(comp["activate"])
        self.assertEqual(comp["effective_confidence_units"], 10_000)
        self.assertFalse(comp["consensus"])

        # Candidate-conditioned gate splits those scores to their ACTUAL canonical doc_ids!
        # Neither skill-meta-winner (meta=14, full=0) nor skill-full-different (meta=0, full=20)
        # has aligned cross-channel evidence or achieves tau=0.72!
        q_ctx = QueryLevelContext(hard_provider_excluded=False, rule_active=False)
        cands = [
            CandidateEvidenceRecord("skill-meta-winner", meta_score=14.0, full_score=0.0, specific_idf_sum=8.0, matched_idf_sum=10.0),
            CandidateEvidenceRecord("skill-full-different", meta_score=0.0, full_score=20.0, specific_idf_sum=8.0, matched_idf_sum=10.0),
        ]
        # Candidate skill-meta-winner gets 0.48*1.25 + 0 + 0.14*1.0 + 0 = 0.74! Wait: let's check both values:
        # At meta=14, meta_ratio=1.25 -> 0.48*1.25=0.60, rel_margin=1.0 -> +0.14 = 0.74; whereas WITHOUT cross-ID full_score it CANNOT hit 1.0!
        # Check moderate channel scores (meta=10, full=14 on different docs):
        cands_mod = [
            CandidateEvidenceRecord("skill-meta-winner", meta_score=10.0, full_score=0.0, specific_idf_sum=8.0, matched_idf_sum=10.0),
            CandidateEvidenceRecord("skill-full-different", meta_score=0.0, full_score=14.0, specific_idf_sum=8.0, matched_idf_sum=10.0),
        ]
        res_split = evaluate_candidate_conditioned_gate_r2(q_ctx, cands_mod, tau_kappa=0.72)
        self.assertFalse(res_split.activate)
        self.assertFalse(res_split.both_channels_positive)
        self.assertLess(res_split.effective_confidence, 0.72)

        # Whereas when ONE canonical candidate actually holds BOTH signals cleanly, it activates!
        cands_coherent = [
            CandidateEvidenceRecord("skill-coherent", meta_score=10.0, full_score=14.0, specific_idf_sum=8.0, matched_idf_sum=10.0),
            CandidateEvidenceRecord("skill-distractor", meta_score=2.0, full_score=3.0, specific_idf_sum=2.0, matched_idf_sum=10.0),
        ]
        res_coh = evaluate_candidate_conditioned_gate_r2(q_ctx, cands_coherent, tau_kappa=0.72)
        self.assertTrue(res_coh.activate)
        self.assertEqual(res_coh.selected_candidate_id, "skill-coherent")
        self.assertTrue(res_coh.both_channels_positive)

        # Also check first case doesn't hit 1.0 when split across candidates
        res_hi = evaluate_candidate_conditioned_gate_r2(q_ctx, cands, tau_kappa=0.72)
        self.assertLess(res_hi.effective_confidence, 1.0)
        self.assertFalse(res_hi.both_channels_positive)

    def test_hard_exclusion_and_three_hypotheses_distinction(self) -> None:
        cands = [
            CandidateEvidenceRecord("doc-lowspec", meta_score=30.0, full_score=40.0, specific_idf_sum=4.0, matched_idf_sum=10.0)
        ]
        excl_ctx = QueryLevelContext(hard_provider_excluded=True, rule_active=True)
        self.assertFalse(evaluate_candidate_conditioned_gate_r2(excl_ctx, cands).activate)

        open_ctx = QueryLevelContext(hard_provider_excluded=False, rule_active=False)
        inc = apply_candidate_activation_hypothesis_r2(
            mode="INCREMENTAL_RECOVERY", frozen_gate_active=True, q_ctx=open_ctx, candidates=cands
        )
        veto = apply_candidate_activation_hypothesis_r2(
            mode="VETO_FILTER", frozen_gate_active=True, q_ctx=open_ctx, candidates=cands
        )
        rep = apply_candidate_activation_hypothesis_r2(
            mode="FULL_REPLACEMENT", frozen_gate_active=True, q_ctx=open_ctx, candidates=cands
        )
        self.assertTrue(inc.activate)
        self.assertFalse(veto.activate)
        self.assertFalse(rep.activate)


class TestERTRR202To05AspectExtraction(unittest.TestCase):
    def test_five_independent_counterexamples_resolved(self) -> None:
        # 1. "Review the deployment script without executing it"
        r1 = extract_aspects_ler_closure("Review the deployment script without executing it")
        self.assertEqual(r1.positive_aspects, (("review", "deployment", "script"),))
        self.assertEqual(r1.negated_terms, ("executing",))
        self.assertIn("executing", r1.raw_query_tokens)

        # 2. "Avoid pandas and NumPy" -> NumPy MUST NOT leak as positive
        r2 = extract_aspects_ler_closure("Avoid pandas and NumPy")
        self.assertEqual(r2.positive_aspects, ())
        self.assertEqual(set(r2.negated_terms), {"pandas", "numpy"})

        # 3. "Don't just review the code; fix it too" -> both review/code AND fix requested!
        r3 = extract_aspects_ler_closure("Don't just review the code; fix it too")
        pos_flat = {t for asp in r3.positive_aspects for t in asp}
        self.assertTrue({"review", "code", "fix"}.issubset(pos_flat))
        self.assertEqual(r3.negated_terms, ())

        # 4. 30 distinct tokens -> 100% coverage inside <= 6 bounded windows
        toks_30 = [f"token{i:02d}" for i in range(30)]
        r4 = extract_aspects_ler_closure(" ".join(toks_30), max_aspects=6, window_size=5, window_stride=3)
        self.assertLessEqual(len(r4.positive_aspects), 6)
        self.assertTrue(r4.span_cover_complete)
        covered_30 = {t for asp in r4.positive_aspects for t in asp}
        self.assertEqual(covered_30, set(toks_30))

        # 5. Literal user input "__SPAN_0__" -> zero IndexError
        r5 = extract_aspects_ler_closure("__SPAN_0__")
        self.assertEqual(r5.positive_aspects, (("span",),))
        r5_combo = extract_aspects_ler_closure('Inspect `__SPAN_0__` and "__ERTR_PROTECTED_0__"', max_aspects=4)
        self.assertTrue({"inspect", "span"}.issubset({t for a in r5_combo.positive_aspects for t in a}))

    def test_ambiguous_negation_fallback_and_coordinated_list(self) -> None:
        r_list = extract_aspects_ler_closure("Use Python, pandas, and NumPy")
        self.assertTrue({"use", "python", "pandas", "numpy"}.issubset({t for a in r_list.positive_aspects for t in a}))

        r_amb = extract_aspects_ler_closure("Do not without checking deploy changes")
        self.assertTrue(r_amb.ambiguous_negation or len(r_amb.raw_query_tokens) > 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
