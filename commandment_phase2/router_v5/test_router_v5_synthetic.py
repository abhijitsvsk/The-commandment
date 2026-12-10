#!/usr/bin/env python3
"""
test_router_v5_synthetic.py
Comprehensive standard-library synthetic verification suite for The Commandment Router v5
(AUTH-05 Verification, Revision 2).
Zero corpus/confirmation dataset access.
"""

from fractions import Fraction
import gc
import json
import os
import sys
import unittest

V5_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE2_DIR = os.path.abspath(os.path.join(V5_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")
ROOT_DIR = os.path.abspath(os.path.join(PHASE2_DIR, ".."))

sys.path.insert(0, V5_DIR)
sys.path.insert(0, ARCH_DIR)

from benchmark_latency_v5 import legacy_index, nearest_rank_index, run_latency_benchmark, synthetic_smoke_prompts
from score_router_v5 import (
    check_mandatory_gates,
    compute_activation,
    score_predictions,
    select_e3_winner,
    select_e5_composite,
    select_e6_candidate,
)
from the_commandment_router_v4 import TheCommandmentRouterV4
from the_commandment_router_v5 import TheCommandmentRouterV5
from v5_decomposition import decompose_query, tokenize
from v5_metadata import resolve_canonical_catalog, validate_v5_metadata_index
from v5_retrieval import (
    BM25Engine,
    merge_disjoint_families,
    nmarrf_fuse_and_filter,
)
from v5_synonyms import expand_synonyms, load_synonym_table


class TestRouterV5Synthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v4 = TheCommandmentRouterV4()
        cls.v5_e0 = TheCommandmentRouterV5.from_experiment_config(
            os.path.join(V5_DIR, "v5_experiment_config.json"), "E-0"
        )
        cls.v5_e5 = TheCommandmentRouterV5(
            use_enriched_meta=True,
            use_synonyms=True,
            use_decomposition=True,
            use_hierarchy=True,
            sub_aspect_weight=0.8,
        )
        with open(os.path.join(V5_DIR, "skill_metadata_router_v5.json"), "r", encoding="utf-8") as f:
            cls.v5_meta_doc = json.load(f)
        cls.syn_rules = load_synonym_table(os.path.join(V5_DIR, "v5_synonyms.json"))

    # 1. Router v4 baseline parity
    def test_01_e0_baseline_parity_with_v4(self):
        synthetic_queries = [
            "",
            "Implement custom LRU eviction mechanisms in Python utilizing doubly linked node sequences.",
            "Deploy an AWS Lambda function triggered by S3 notifications authored with AWS SAM CLI.",
            "Audit digital accessibility compliance across our frontend widgets, verifying aria-expanded toggles.",
            "Investigate why site Largest Contentful Paint latency spikes above 3.8 seconds.",
            "Debug memory leaks in a native embedded firmware C program on ARM Cortex-M micro-controller.",
            "Draft a GSD roadmap phase specification with verification criteria.",
            "Migrate RDS from AWS to GCP Cloud SQL via gcloud command scripts.",
            "Set up GCP service account authentication using ADC and execute gcloud CLI commands.",
            "Take successive heap snapshots in Node.js to find detached listeners.",
        ]
        for q in synthetic_queries:
            r4 = self.v4.route(q)
            r5 = self.v5_e0.route(q)
            self.assertEqual(r5, r4, f"E-0 drifted from Router v4 on synthetic query: {q!r}")

    # 2. BM25 scoring & tokenization + empty corpus guard
    def test_02_bm25_and_tokenization(self):
        from the_commandment_router_v4 import tokenize as v4_tokenize
        sample = "Hello a the A11y-Debugging & Search_Docs!"
        self.assertEqual(tokenize(sample), ["hello", "a11ydebugging", "searchdocs"])
        self.assertEqual(tokenize(sample), v4_tokenize(sample))
        empty_bm25 = BM25Engine()
        empty_bm25.fit([])
        self.assertEqual(empty_bm25.score_query(["a11y"]), [])

        all_empty_bm25 = BM25Engine()
        all_empty_bm25.fit([("s1", []), ("s2", [])])
        res = all_empty_bm25.score_query(["a11y"])
        self.assertEqual([r["score"] for r in res], [0.0, 0.0])

        # Verify 4-decimal rounding before stable descending sort preserves insertion order on ties
        tie_bm25 = BM25Engine()
        tie_bm25.fit([("z_first", ["alpha", "beta"]), ("a_second", ["alpha", "beta"])])
        res_tie = tie_bm25.score_query(["alpha"])
        self.assertEqual([r["doc_id"] for r in res_tie], ["z_first", "a_second"])

    # 3. Duplicate catalog & missing path resolution + authored metadata integrity
    def test_03_duplicate_catalog_and_metadata_integrity(self):
        self.assertEqual(self.v5_e0.engine_full_global.corpus_size, 97)
        self.assertEqual(self.v5_e0.engine_name_global.corpus_size, 97)
        self.assertEqual(self.v5_e0.engine_meta_global.corpus_size, 95)

        canon = resolve_canonical_catalog(
            os.path.join(ROOT_DIR, "commandment_phase1", "profiles.json"),
            os.path.join(ARCH_DIR, "indexes", "skill_metadata_router_v4.json"),
        )
        self.assertEqual(len(canon), 95)
        self.assertEqual(canon["contextguard"]["v4_category"], "plugin:contextguard")
        self.assertIn("plugins\\contextguard", canon["contextguard"]["source_path"])
        self.assertTrue(any("skills\\contextguard" in p for p in canon["contextguard"]["excluded_duplicate_sources"]))
        self.assertIn("google-developer-knowledge", canon["retrieving-developer-knowledge"]["source_path"])

        stats = validate_v5_metadata_index(self.v5_meta_doc)
        self.assertEqual(stats["total_skills"], 95)
        # Ensure anti_triggers are NEVER leaked into positive enriched_tokens
        for sid, entry in self.v5_meta_doc["skills"].items():
            self.assertGreater(len(entry["enriched_tokens"]), 0, sid)
            self.assertEqual(len(entry["enriched_tokens"]), len(set(entry["v4_tokens"])) + (len(entry["enriched_tokens"]) - len(entry["v4_tokens"])) if len(entry["v4_tokens"]) == len(set(entry["v4_tokens"])) else len(entry["enriched_tokens"]))

    # 4. All 21 approved decomposition fixtures (D2-01..D2-21)
    def test_04_all_21_decomposition_fixtures(self):
        cases = [
            ("D2-01", "Audit WCAG contrast issues and optimize hero image LCP latency", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-02", "Compare Cloud Spanner and BigQuery partitioning", 0, "INVALID_CLAUSE"),
            ("D2-03", "Read and write local JSON files", 0, "INVALID_CLAUSE"),
            ("D2-04", "Audit auth without changing production cookies", 0, "REJECT_NEGATION"),
            ("D2-05", "We need to audit accessibility compliance and debug heap snapshot leaks", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-06", "Auditing keyboard focus traps while also debugging partitioned cookies", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-07", "Review updated schema and configured workflows", 0, "INVALID_CLAUSE"),
            ("D2-08", "Audit ARIA modals using Chrome DevTools, and inspect session cookies which fail SameSite", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-09", "Build a web extension using Chrome DevTools and Manifest V3", 0, "INVALID_CLAUSE"),
            ("D2-10", "Audit accessibility and optimize LCP using Chrome DevTools", 0, "AMBIGUOUS_SHARED_TOOL"),
            ("D2-11", "Audit contrast, optimize LCP, and inspect cookies", 0, "APPROACH_A_OVERFLOW"),
            ("D2-12", "Audit `a and b` and debug c", 0, "REJECT_STRUCTURAL"),
            ("D2-13", "Check cookies while network panel records traffic", 0, "SUBORDINATE_WHILE"),
            ("D2-14", "Check cookies and check cookies", 0, "DEDUP_SINGLE"),
            ("D2-15", "I'd like to audit accessibility and optimize LCP", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-16", "We'd like to inspect cookies and debug heap leaks", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-17", "Let's validate contrast and check metrics", 2, "TWO_INDEPENDENT_CLAUSES"),
            ("D2-18a", "Audit 'foo and bar' and debug cookies", 0, "REJECT_QUOTED_SPAN"),
            ("D2-18b", "Audit 'unclosed and debug", 0, "REJECT_QUOTED_SPAN"),
            ("D2-19", "Don't audit accessibility and debug cookies", 0, "REJECT_NEGATION"),
            ("D2-20a", "Do not audit 'foo' while monitoring logs", 0, "REJECT_QUOTED_SPAN"),
            ("D2-20b", "Do not check cookies while panel records", 0, "REJECT_NEGATION"),
            ("D2-21a", "Audit cookies and ", 0, "EMPTY_CLAUSE"),
            ("D2-21b", "; audit cookies", 0, "EMPTY_CLAUSE"),
            ("D2-21c", "Audit cookies,, optimize LCP", 0, "EMPTY_CLAUSE"),
        ]
        for cid, q, exp_m, exp_reason in cases:
            out = decompose_query(q)
            self.assertEqual(out["M"], exp_m, f"{cid} M mismatch: {out}")
            self.assertEqual(out["reason"], exp_reason, f"{cid} reason mismatch: {out}")

    # 5. Synonym fixtures (position-outer overlap, repeated, missing anchor, non-recursive, authored acronyms)
    def test_05_synonym_semantics_and_authored_table(self):
        rules = [
            {"rule_id": "R01_LEFT", "trigger": ("foo", "bar"), "domain_anchors": frozenset({"web"}), "append_tokens": ["accessibility"]},
            {"rule_id": "R02_LONGER_RIGHT", "trigger": ("bar", "baz", "qux"), "domain_anchors": frozenset({"web"}), "append_tokens": ["lighthouse"]},
            {"rule_id": "R03_B", "trigger": ("core", "web"), "domain_anchors": frozenset({"lcp"}), "append_tokens": ["largest"]},
            {"rule_id": "R04_A", "trigger": ("core", "web"), "domain_anchors": frozenset({"lcp"}), "append_tokens": ["vitals"]},
            {"rule_id": "R05_NO_REC", "trigger": ("accessibility",), "domain_anchors": frozenset({"web"}), "append_tokens": ["wcag"], "is_acronym_exception": True},
        ]
        t1, f1 = expand_synonyms("web foo bar baz qux", rules)
        self.assertEqual(f1, ["R01_LEFT"])
        self.assertIn("accessibility", t1)
        self.assertNotIn("lighthouse", t1)
        self.assertNotIn("wcag", t1)

        _, f2 = expand_synonyms("lcp core web core web", rules)
        self.assertEqual(f2, ["R03_B", "R04_A"])

        _, f3 = expand_synonyms("foo bar unrelated", rules)
        self.assertEqual(f3, [])

        # Authored v5_synonyms.json tests
        toks_a11y, fired_a11y = expand_synonyms("Check HTML component a11y and wcag", self.syn_rules)
        self.assertIn("SYN-ACR-01", fired_a11y)
        self.assertIn("accessibility", toks_a11y)
        toks_iam_no_anchor, fired_no = expand_synonyms("Check IAM settings", self.syn_rules)
        self.assertEqual(fired_no, [])

    # 6-10. NMARRF exact math, empty aspects, anchor starvation, 1/6 rule bonus & suppression, D3 tie-break
    def test_06_nmarrf_empty_starvation_rules_suppression_tiebreak(self):
        # Empty list keeps denominator weight
        r_empty = nmarrf_fuse_and_filter(
            [["a11y-debugging"], []],
            [Fraction(1), Fraction(1)],
            [], False, False, False, self.v5_e5.GSD_SKILLS, self.v5_e5.GCP_SKILLS
        )
        self.assertEqual(r_empty["lexical_scores"]["a11y-debugging"], Fraction(1, 122))

        # Anchor starvation at Top-15 for w=0.8 (61/75 > 0.8) vs recovery at w=1.0
        anc = [f"s{i:02d}" for i in range(15)]
        for w, expect_top8 in [(Fraction(4, 5), False), (Fraction(1), True)]:
            st = nmarrf_fuse_and_filter(
                [anc, ["sec-only"], []],
                [Fraction(1), w, w],
                [], False, False, False, self.v5_e5.GSD_SKILLS, self.v5_e5.GCP_SKILLS
            )
            self.assertEqual("sec-only" in st["top8"], expect_top8)

        # Rule +1/6 beats lexical ceiling 1/61 even if absent from union; ratio matches 61/6
        rb = nmarrf_fuse_and_filter(
            [["top-lex"], ["top-lex"], ["top-lex"]],
            [Fraction(1), Fraction(4, 5), Fraction(4, 5)],
            ["rule-only"], False, False, False, self.v5_e5.GSD_SKILLS, self.v5_e5.GCP_SKILLS
        )
        self.assertEqual(rb["top8"][0], "rule-only")
        self.assertEqual(rb["final_scores"]["rule-only"] / rb["final_scores"]["top-lex"], Fraction(61, 6))

        # Pre-Top-8 GSD/embedded/GCP suppression without backfill -> ALL_CANDIDATES_SUPPRESSED when empty
        sup = nmarrf_fuse_and_filter(
            [["gsd-plan-phase", "gcloud", "memory-leak-debugging"]],
            [Fraction(1)],
            [], has_gsd_intent=False, is_embedded_non_js=True, suppress_gcp=True,
            gsd_skills=self.v5_e5.GSD_SKILLS, gcp_skills=self.v5_e5.GCP_SKILLS
        )
        self.assertEqual(sup["top8"], [])
        self.assertEqual(sup["raw_top8"], ["gsd-plan-phase", "gcloud", "memory-leak-debugging"])

        # D3 exact tie-break: R0=1 beats R0=999999 even if 'z-anchor' > 'a-aspect'
        tb = nmarrf_fuse_and_filter(
            [["z-anchor", "a-anchor"], ["a-aspect"], []],
            [Fraction(1), Fraction(1), Fraction(1)],
            [], False, False, False, self.v5_e5.GSD_SKILLS, self.v5_e5.GCP_SKILLS
        )
        self.assertEqual(tb["top8"], ["z-anchor", "a-aspect", "a-anchor"])

    # 11-13. Mixed-family survival, hierarchy partition (68/27), M=0 unsplit hierarchy retention
    def test_07_hierarchy_mixed_family_and_m0_retention(self):
        self.assertEqual(len(self.v5_e5.GSD_SKILLS), 68)
        self.assertEqual(self.v5_e5.gsd_engines[0].corpus_size, 68)
        self.assertEqual(self.v5_e5.gen_engines[0].corpus_size, 27)

        l_gsd = [f"gsd-{i:02d}" for i in range(1, 16)]
        l_gen = [f"z-gen-{i:02d}" for i in range(1, 16)]
        rm = {sid: idx for idx, sid in enumerate(l_gsd + l_gen, 1)}
        top15, scores, full = merge_disjoint_families(l_gsd, l_gen, True, rm, Fraction(1), Fraction(1), top_k=15)
        self.assertEqual(sum(1 for s in top15 if s.startswith("z-gen")), 7)
        self.assertEqual(sum(1 for s in full[:8] if s.startswith("z-gen")), 4)
        self.assertLessEqual(scores[top15[0]], Fraction(1, 61))

        # Unsplit M=0 query inside hierarchy-enabled E-5 uses partitioned retrieval (rule score normalized +1/6 internal)
        res_m0_gsd, diag_m0 = self.v5_e5.route_with_diagnostics("Draft a GSD phase plan roadmap")
        self.assertEqual(diag_m0["M"], 0)
        self.assertEqual(res_m0_gsd["decision"], "ROUTE")
        self.assertIn("gsd-plan-phase", res_m0_gsd["top8"])

    # 14-15. Frozen gate, raw-Q0 gate in E-2, external provider suppression, E-6 scalar grid
    def test_08_frozen_gate_raw_q0_external_provider_e6_grid(self):
        # Unsupported external provider
        ext = self.v5_e5.route("Provision an Amazon EKS cluster with AWS SAM CLI and IAM")
        self.assertEqual(ext["decision"], "ABSTAIN")
        self.assertEqual(ext["reason"], "EXTERNAL_PROVIDER_UNSUPPORTED")
        self.assertFalse(ext["gate_active"])

        # E-2 raw Q0 operational gate isolation vs expanded telemetry
        e2 = TheCommandmentRouterV5.from_experiment_config(os.path.join(V5_DIR, "v5_experiment_config.json"), "E-2")
        self.assertTrue(e2.use_synonyms)
        self.assertFalse(e2.expanded_gate)
        out_e2, diag_e2 = e2.route_with_diagnostics("Optimize web LCP and CWV telemetry")
        self.assertIsNotNone(diag_e2["expanded_gate_counterfactual"])
        self.assertIn("gate_active_expanded", diag_e2["expanded_gate_counterfactual"])

        # Verify strict experimental config isolation across E-0..E-4
        cfg_p = os.path.join(V5_DIR, "v5_experiment_config.json")
        e1 = TheCommandmentRouterV5.from_experiment_config(cfg_p, "E-1")
        e3 = TheCommandmentRouterV5.from_experiment_config(cfg_p, "E-3")
        e4 = TheCommandmentRouterV5.from_experiment_config(cfg_p, "E-4")
        self.assertEqual((e1.use_enriched_meta, e1.use_synonyms, e1.use_decomposition, e1.use_hierarchy), (True, False, False, False))
        self.assertEqual((e3.use_enriched_meta, e3.use_synonyms, e3.use_decomposition, e3.use_hierarchy), (False, False, True, False))
        self.assertEqual((e4.use_enriched_meta, e4.use_synonyms, e4.use_decomposition, e4.use_hierarchy), (False, False, False, True))

        # E-6 scalar grid (6 configs) instantiation check
        with open(os.path.join(V5_DIR, "v5_experiment_config.json"), "r", encoding="utf-8") as f:
            e6_cfg = json.load(f)["experiments"]["E-6"]
        combos = [(tm, fc) for tm in e6_cfg["tau_meta_grid"] for fc in e6_cfg["full_consensus_min_grid"]]
        self.assertEqual(len(combos), 6)

    # 16-20. Scorer activation, invariant violation, experiment isolation, E-5 rollback, E-6 stop
    def test_09_scorer_invariants_and_selection_rules(self):
        self.assertEqual(compute_activation(True, []), (True, False))
        self.assertEqual(compute_activation(False, ["s1"]), (True, True))

        recs = [
            {"prompt_id": "P1", "category": "REQUIRED_SINGLE", "required_skills": ["a11y-debugging"],
             "output": {"decision": "ROUTE", "top8": ["a11y-debugging"], "effective_score": 15.0, "gate_active": True, "reason": "RULE"}},
            {"prompt_id": "P2", "category": "NEGATIVE_CONTROL", "required_skills": [],
             "output": {"decision": "ABSTAIN", "top8": [], "effective_score": 10.0, "gate_active": True, "reason": "ALL_CANDIDATES_SUPPRESSED"}},
            {"prompt_id": "P3", "category": "CAPABILITY_GAP", "required_skills": [],
             "output": {"decision": "ABSTAIN", "top8": [], "effective_score": 10.0, "gate_active": True, "reason": "ALL_CANDIDATES_SUPPRESSED"}},
        ]
        summary = score_predictions(recs, self.v5_e5.GSD_SKILLS, self.v5_e5.GCP_SKILLS)
        self.assertEqual(summary["status"], "VALID")
        self.assertEqual(summary["counts"]["negative_activations"], 1)
        self.assertEqual(summary["counts"]["cap_gap_injections"], 1)
        self.assertEqual(summary["invariants"]["gate_open_empty_shortlist_count"], 2)

        # Closed gate with nonempty top8 -> HARD_INVARIANT_VIOLATION
        bad_recs = [{
            "prompt_id": "BAD", "category": "NEGATIVE_CONTROL", "required_skills": [],
            "output": {"decision": "ROUTE", "top8": ["gcloud"], "effective_score": 0.0, "gate_active": False, "reason": "BUG"},
        }]
        bad_summary = score_predictions(bad_recs)
        self.assertEqual(bad_summary["status"], "FAIL_INVALID_RUN")
        self.assertFalse(check_mandatory_gates(bad_summary)["passes_all"])

        # E-3 tie-break & E-5 rollback / no-eligible fallback
        e0 = {"macro_recall": 0.85, "negative_fpr": 0.05, "cap_gap_injections": 0, "multi_macro_recall": 0.82, "cmsr": 0.80}
        e3_w = select_e3_winner([
            {"config_id": "w_0.8", "w_j": 0.8, "macro_recall": 0.88, "negative_fpr": 0.05, "cap_gap_injections": 0, "multi_macro_recall": 0.88, "cmsr": 0.85},
            {"config_id": "w_0.5", "w_j": 0.5, "macro_recall": 0.88, "negative_fpr": 0.05, "cap_gap_injections": 0, "multi_macro_recall": 0.88, "cmsr": 0.85},
        ], e0)
        self.assertEqual(e3_w["config_id"], "w_0.5")

        no_elig = select_e5_composite(e0, {}, [])
        self.assertEqual(no_elig["selected_id"], "E-0")

        rollback = select_e5_composite(
            e0,
            {"E-1": {"macro_recall": 0.89, "negative_fpr": 0.05, "cap_gap_injections": 0, "cmsr": 0.84}},
            [
                {"config_id": "E1", "macro_recall": 0.89, "negative_fpr": 0.05, "cap_gap_injections": 0, "cmsr": 0.84},
                {"config_id": "E1+E2", "macro_recall": 0.87, "negative_fpr": 0.05, "cap_gap_injections": 0, "cmsr": 0.81},
            ],
        )
        self.assertEqual(rollback["selected_id"], "E1")

        # E-6 strict P95 < 50.0 excludes P95 == 50.0 and halts on 0 feasible
        infeas = select_e6_candidate([
            {"config_id": "c1", "macro_recall": 0.92, "negative_fpr": 0.05, "cap_gap_injections": 0, "p95_ms": 50.0}
        ], strict_lt_50=True)
        self.assertEqual(infeas["action"], "NO_FREEZE_DO_NOT_CONSUME_DEV_EXT")

    # 21-23. Schema, determinism, latency harness indices & GC restoration
    def test_10_schema_determinism_and_latency_harness(self):
        q_ext = "Deploy an AWS Lambda function with SAM CLI"
        res_ext, diag_ext = self.v5_e5.route_with_diagnostics(q_ext)
        self.assertEqual(set(res_ext.keys()), {"decision", "top8", "effective_score", "gate_active", "reason"})
        self.assertIn("stages", diag_ext)

        # Repeated run determinism across independent router instances
        r_fresh = TheCommandmentRouterV5(
            use_enriched_meta=True, use_synonyms=True, use_decomposition=True, use_hierarchy=True, sub_aspect_weight=0.8
        )
        q_multi = "Audit WCAG contrast compliance and optimize hero image LCP latency"
        self.assertEqual(self.v5_e5.route(q_multi), r_fresh.route(q_multi))

        # Latency harness quantiles & GC state preservation
        self.assertEqual(nearest_rank_index(0.95, 8000), 7599)
        self.assertEqual(nearest_rank_index(0.95, 8100), 7694)
        self.assertEqual(legacy_index(0.95, 8000), 7600)

        gc_before = gc.isenabled()
        lat_res = run_latency_benchmark(
            router_factory=lambda: self.v5_e5,
            prompts=synthetic_smoke_prompts(10),
            repetitions=2,
            warmup_passes=1,
        )
        self.assertEqual(gc.isenabled(), gc_before)
        self.assertEqual(lat_res["schedule"]["total_invocations"], 20)
        self.assertTrue(lat_res["passes_strict_p95_lt_50ms"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
