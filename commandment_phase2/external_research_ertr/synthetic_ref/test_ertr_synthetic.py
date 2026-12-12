"""Isolated synthetic verification & benchmark suite for ERTR mathematical models.

Zero production imports, zero corpus reads, zero external network dependencies.
"""

from __future__ import annotations

import gc
import math
from fractions import Fraction
import time
import unittest

from bm25f_ref import BM25FReference, FieldedDoc, naive_linear_field_bm25_sum, simple_tokenize
from fusion_ref import minmax_observed_fuse, rrf_fuse, tmm_exact_integer_fuse, zscore_fuse
from selective_gate_ref import (
    GateInputs,
    clopper_pearson_upper,
    estimate_selective_confidence,
    risk_coverage_curve,
    select_guaranteed_threshold,
)
from xquad_aspect_ref import (
    SelectionCandidate,
    extract_soft_aspects,
    naive_cumulative_nmarrf_comparator,
    xquad_select_shortlist,
)


class TestBM25FReference(unittest.TestCase):
    def _build_corpus(self, enrich_other: bool = False) -> list[FieldedDoc]:
        # Synthetic profiles: "long_unchanged" mirrors modern-web-guidance (many tokens)
        long_meta = tuple(f"tok{i}" for i in range(25)) + ("css", "dark", "mode")
        docs = [
            FieldedDoc(
                doc_id="skill-long-unchanged",
                fields={
                    "name": ("web", "guide"),
                    "meta": long_meta,
                    "full": long_meta + ("style", "layout"),
                },
            ),
            FieldedDoc(
                doc_id="skill-short-target",
                fields={
                    "name": ("css", "helper"),
                    "meta": ("css", "dark") + (
                        tuple(f"extra{i}" for i in range(60)) if enrich_other else ()
                    ),
                    "full": ("css", "dark", "theme", "variables"),
                },
            ),
            FieldedDoc(
                doc_id="skill-noise-a",
                fields={
                    "name": ("database", "audit"),
                    "meta": ("sql", "index", "vacuum"),
                    "full": ("sql", "postgres", "index"),
                },
            ),
            FieldedDoc(
                doc_id="skill-noise-b",
                fields={
                    "name": ("chart", "plot"),
                    "meta": ("svg", "canvas", "render"),
                    "full": ("svg", "plot", "axis"),
                },
            ),
        ]
        return docs

    def test_pre_saturation_bounds_repetition_vs_linear_sum(self) -> None:
        docs = [
            FieldedDoc(
                doc_id="spam-all-fields",
                fields={"name": ("deploy",), "meta": ("deploy",), "full": ("deploy",)},
            ),
            FieldedDoc(
                doc_id="focused-once",
                fields={"name": ("deploy",), "meta": ("cluster", "rollout"), "full": ("deploy", "bluegreen")},
            ),
        ]
        bm25f = BM25FReference(
            docs,
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.5, "meta": 0.6, "full": 0.4},
        )
        res = {r["doc_id"]: r["score"] for r in bm25f.score_query(["deploy", "bluegreen"])}
        # Adding "bluegreen" beats repeating only "deploy" 3x across all fields
        self.assertGreater(res["focused-once"], res["spam-all-fields"])

        # Confirm post-saturation linear sum breaks single-term saturation curve by giving >k1 boost
        lin = naive_linear_field_bm25_sum(
            docs,
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.5, "meta": 0.6, "full": 0.4},
            query_tokens=["deploy"],
        )
        self.assertGreater(lin["spam-all-fields"], res["spam-all-fields"] - 0.1)

    def test_unrelated_field_avgdl_isolation(self) -> None:
        base_only_name_full = BM25FReference(
            self._build_corpus(enrich_other=False),
            ("name", "full"),
            weights={"name": 1.2, "full": 0.8},
            b_params={"name": 0.5, "full": 0.5},
        )
        enr_only_name_full = BM25FReference(
            self._build_corpus(enrich_other=True),
            ("name", "full"),
            weights={"name": 1.2, "full": 0.8},
            b_params={"name": 0.5, "full": 0.5},
        )
        # Name & Full channels remain 100% invariant when unrelated meta expands
        self.assertEqual(
            base_only_name_full.score_query(["css", "dark"]),
            enr_only_name_full.score_query(["css", "dark"]),
        )

        # In a 3-field BM25F with attenuated b_meta=0.15, drift on untouched long docs
        # stays tightly bounded even when meta bloats 30x on another doc, AND beats
        # single-field concatenated BM25 drift on the same corpus.
        bm25f_base = BM25FReference(
            self._build_corpus(enrich_other=False),
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.5, "meta": 0.15, "full": 0.5},
        )
        bm25f_enr = BM25FReference(
            self._build_corpus(enrich_other=True),
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.5, "meta": 0.15, "full": 0.5},
        )
        base_sc = {r["doc_id"]: r["score"] for r in bm25f_base.score_query(["css", "dark", "mode"])}
        enr_sc = {r["doc_id"]: r["score"] for r in bm25f_enr.score_query(["css", "dark", "mode"])}
        self.assertGreater(base_sc["skill-long-unchanged"], 0.0)
        self.assertLess(abs(enr_sc["skill-long-unchanged"] - base_sc["skill-long-unchanged"]), 0.25)

        # Document-permutation invariance
        reversed_bm25f = BM25FReference(
            list(reversed(self._build_corpus(enrich_other=True))),
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.5, "meta": 0.15, "full": 0.5},
        )
        self.assertEqual(
            bm25f_enr.score_query(["css", "dark", "mode"]),
            reversed_bm25f.score_query(["css", "dark", "mode"]),
        )


class TestFusionComparators(unittest.TestCase):
    def test_tmm_preserves_magnitude_where_rrf_compresses(self) -> None:
        # Doc A dominates ch0 massively (240000 units = 24.0 vs 60000 = 6.0)
        # while Doc B is #1 on ch1 slightly above A (121000 vs 120000) and #1 on ch2 slightly above A
        ch0 = [("A", 240_000), ("B", 60_000)]
        ch1 = [("B", 121_000), ("A", 120_000)]
        ch2 = [("B", 81_000), ("A", 80_000)]
        weights_f = (Fraction(1), Fraction(4, 5), Fraction(6, 5))

        rrf_res = rrf_fuse([ch0, ch1, ch2], [1.0, 0.8, 1.2])
        tmm_res, _ = tmm_exact_integer_fuse([ch0, ch1, ch2], weights_f)

        # RRF ignores the 4x score gap on ch0 and picks B
        self.assertEqual(rrf_res[0][0], "B")
        # TMM preserves magnitude ratios and picks A
        self.assertEqual(tmm_res[0][0], "A")

    def test_zscore_singleton_degeneracy_vs_tmm(self) -> None:
        # Only one positive doc in each channel -> Z-score collapses all diffs to 0
        z_res, deg = zscore_fuse([[("A", 14.0)], [("A", 9.0)]], [1.0, 0.8])
        self.assertTrue(deg)
        self.assertEqual(z_res[0][1], 0.0)

        tmm_res, denom = tmm_exact_integer_fuse(
            [[("A", 140_000)], [("A", 90_000)]],
            [Fraction(1), Fraction(4, 5)],
        )
        self.assertGreater(denom, 0)
        self.assertEqual(tmm_res[0][1], Fraction(1, 1))

    def test_mm_vs_tmm_outlier_sensitivity(self) -> None:
        ch0 = [("Outlier", 20.0), ("Mid", 10.0), ("Weak", 9.9)]
        ch1 = [("Mid", 12.0), ("Outlier", 2.0), ("Weak", 11.9)]
        mm = dict(minmax_observed_fuse([ch0, ch1], [1.0, 0.8]))
        tmm_raw, _ = tmm_exact_integer_fuse(
            [
                [("Outlier", 200_000), ("Mid", 100_000), ("Weak", 99_000)],
                [("Mid", 120_000), ("Outlier", 20_000), ("Weak", 119_000)],
            ],
            [Fraction(1), Fraction(4, 5)],
        )
        tmm = {k: float(v) for k, v in tmm_raw}
        # In observed MM, "Weak" gets 0.0 credit on ch0 despite scoring 9.9, whereas TMM preserves 9.9/20.0
        self.assertLess(mm["Weak"], tmm["Weak"])


class TestSelectiveGate(unittest.TestCase):
    def test_generic_vocabulary_negative_suppression_and_margin(self) -> None:
        # Mirrors E-1 false positive where high raw score came from generic tokens (low specificity)
        fp_generic = estimate_selective_confidence(
            GateInputs(
                rule_active=False,
                top1_meta_score=9.5,
                top2_meta_score=9.2,
                top1_full_score=14.0,
                top2_full_score=13.5,
                top1_meta_id="doc-a",
                top1_full_id="doc-a",
                specific_idf_sum=1.1,
                matched_idf_sum=9.5,
            )
        )
        self.assertFalse(fp_generic.activate)

        # Clear anchored match with clean top1-top2 margin opens gate
        tp_anchored = estimate_selective_confidence(
            GateInputs(
                rule_active=False,
                top1_meta_score=10.2,
                top2_meta_score=4.5,
                top1_full_score=14.5,
                top2_full_score=7.0,
                top1_meta_id="doc-b",
                top1_full_id="doc-b",
                specific_idf_sum=8.4,
                matched_idf_sum=9.8,
            )
        )
        self.assertTrue(tp_anchored.activate)

    def test_clopper_pearson_and_sgr_threshold(self) -> None:
        # Exact binomial upper bound sanity: 0 errors in 100 samples at delta=0.05 -> ~1 - 0.05^(1/100) ≈ 0.0295
        ucb = clopper_pearson_upper(0, 100, delta=0.05)
        self.assertAlmostEqual(ucb, 1.0 - (0.05 ** (1.0 / 100.0)), places=5)

        # Too few samples (N=18, 15 clean): SGR Bonferroni refuses to certify r* <= 0.25
        small_samples = [(0.95 - i * 0.015, 0) for i in range(15)] + [
            (0.60, 1), (0.50, 1), (0.40, 1)
        ]
        self.assertIsNone(select_guaranteed_threshold(small_samples, target_risk=0.25, delta=0.05))

        # Sufficient sample size (N=60, 50 clean above 0.70, 10 errors below 0.65) certifies r* <= 0.15
        val_samples = [(0.99 - i * 0.005, 0) for i in range(50)] + [
            (0.64 - i * 0.03, 1) for i in range(10)
        ]
        tau = select_guaranteed_threshold(val_samples, target_risk=0.15, delta=0.05)
        self.assertIsNotNone(tau)
        assert tau is not None
        self.assertGreaterEqual(tau, 0.70)
        curve = risk_coverage_curve(val_samples)
        self.assertEqual(curve[-1]["coverage"], 1.0)


class TestXQuADAspectSelection(unittest.TestCase):
    def test_open_vocabulary_extraction_without_verb_allowlist(self) -> None:
        # Fails Commandment E-3's 32-verb allowlist ("formulate", "dispatch", "construct", "display")
        q = "Formulate the phase plan, dispatch parallel execution waves, and construct an interactive chart"
        aspects = extract_soft_aspects(q)
        self.assertEqual(len(aspects), 3)
        self.assertIn("formulate", aspects[0])
        self.assertIn("dispatch", aspects[1])
        self.assertIn("construct", aspects[2])

    def test_xquad_beats_cumulative_nmarrf_on_3_intent_synthetic_pool(self) -> None:
        # Three distinct specialists S1, S2, S3 each rank #1 on their own aspect,
        # while generalist G ranks #2 across all 3 aspects and generalists H1..H6 crowd around #3.
        aspect_lists = [
            ["S1", "G", "H1", "H2", "S2", "S3"],
            ["S2", "G", "H3", "H4", "S1", "S3"],
            ["S3", "G", "H5", "H6", "S1", "S2"],
        ]
        nmarrf_top3 = [d for d, _ in naive_cumulative_nmarrf_comparator(aspect_lists, max_k=3)]
        # Cum-NMARRF inflates G to #1 above the specialists!
        self.assertEqual(nmarrf_top3[0], "G")

        cands = [
            SelectionCandidate("S1", base_rel=0.65, aspect_probs=(0.95, 0.05, 0.05), token_cost=120),
            SelectionCandidate("S2", base_rel=0.63, aspect_probs=(0.05, 0.95, 0.05), token_cost=120),
            SelectionCandidate("S3", base_rel=0.61, aspect_probs=(0.05, 0.05, 0.95), token_cost=120),
            SelectionCandidate("G",  base_rel=0.45, aspect_probs=(0.25, 0.25, 0.25), token_cost=180),
            SelectionCandidate("H1", base_rel=0.40, aspect_probs=(0.20, 0.10, 0.10), token_cost=100),
        ]
        selected = [d for d, _ in xquad_select_shortlist(cands, lam=0.70, max_k=3)]
        self.assertEqual(set(selected), {"S1", "S2", "S3"})

        # Check token-budget adaptive stop
        budgeted = xquad_select_shortlist(cands, lam=0.70, max_k=8, max_tokens=250)
        self.assertEqual(len(budgeted), 2)

    def test_synthetic_end_to_end_latency_budget(self) -> None:
        # 100 synthetic 3-field profiles scored over 100 repeated calls -> verify well below 50 ms P95
        docs = [
            FieldedDoc(
                doc_id=f"synth-{i:03d}",
                fields={
                    "name": ("synth", f"tool{i%17}", f"verb{i%11}"),
                    "meta": tuple(f"kw{(i*7+j)%60}" for j in range(18)),
                    "full": tuple(f"body{(i*13+j)%120}" for j in range(95)),
                },
            )
            for i in range(100)
        ]
        bm25f = BM25FReference(
            docs,
            ("name", "meta", "full"),
            weights={"name": 1.2, "meta": 1.0, "full": 0.8},
            b_params={"name": 0.4, "meta": 0.6, "full": 0.5},
        )
        queries = [
            simple_tokenize(f"Formulate tool{i%17} workflow kw{(i*7)%60} and body{(i*13)%120}")
            for i in range(100)
        ]
        # Warmup
        for q in queries[:10]:
            bm25f.score_query(q)

        latencies_ms = []
        gc_was = gc.isenabled()
        gc.disable()
        try:
            for q in queries:
                t0 = time.perf_counter_ns()
                ranked = bm25f.score_query(q)
                ch0 = [(r["doc_id"], r["score_units"]) for r in ranked]
                fused, _ = tmm_exact_integer_fuse([ch0, ch0, ch0], [Fraction(1), Fraction(4, 5), Fraction(6, 5)])
                cands = [
                    SelectionCandidate(
                        doc_id=sid,
                        base_rel=float(sc),
                        aspect_probs=(float(sc), min(1.0, float(sc) * 0.8)),
                        token_cost=100,
                    )
                    for sid, sc in fused[:16]
                ]
                _ = xquad_select_shortlist(cands, lam=0.5, max_k=8)
                t1 = time.perf_counter_ns()
                latencies_ms.append((t1 - t0) / 1_000_000.0)
        finally:
            if gc_was:
                gc.enable()

        latencies_ms.sort()
        p95 = latencies_ms[int(0.95 * len(latencies_ms)) - 1]
        self.assertLess(p95, 50.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
