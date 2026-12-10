#!/usr/bin/env python3
"""
test_drr_b0_b2_synthetic.py
Comprehensive synthetic verification suite for Track B DRR B0-B2.
Does NOT read historical, quarantined, or Dev-Extension datasets.
"""

import builtins
from fractions import Fraction
import json
import os
import socket
import subprocess
import sys
import unittest

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE2_DIR = os.path.abspath(os.path.join(THIS_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")
V5_DIR = os.path.join(PHASE2_DIR, "router_v5")
PACK_DIR = os.path.abspath(
    os.path.join(
        r"C:\Users\jithu\.gemini\antigravity\brain\567aa6e5-7874-4e7b-952c-1dc0a5ed466f\scratch\drr_pack"
    )
)

sys.path.insert(0, THIS_DIR)
sys.path.insert(0, ARCH_DIR)
sys.path.insert(0, V5_DIR)

from drr_fusion import score_aware_fusion, to_exact_units
from drr_gate import ImmutableGateEngine
from drr_router import TheCommandmentDRRRouter
from the_commandment_router_v4 import TheCommandmentRouterV4
from the_commandment_router_v5 import TheCommandmentRouterV5


SYNTHETIC_SUITE = [
    # Early provider abstentions
    "Deploy an AWS Lambda function with S3 event triggers using SAM CLI",
    "Provision Azure Cosmos DB and AKS clusters with Azure CLI",
    "Configure Terraform Cloud workspaces and Snowflake warehouse roles",
    # Cross-provider multi-cloud edge (should open)
    "Configure Workload Identity Federation and migrate AWS S3 buckets to GCP Cloud Storage",
    "Integrate Azure Active Directory with GCP BigQuery and Cloud Run",
    # Negative ordinary coding prompts (should keep gate closed)
    "Write a Python function to reverse a binary tree cleanly",
    "How do I sort a list of dictionaries by multiple keys in Python",
    "Explain SQL inner join vs left outer join with small examples",
    "Fix off-by-one bug in my merge sort array indexing helper",
    # Embedded firmware non-JS suppression
    "Debug memory leaks in embedded firmware running on Cortex-M microcontroller",
    # Rule + heap snapshot edge triggering ALL_CANDIDATES_SUPPRESSED (embedded + aws + heap snapshot)
    "aws s3 embedded firmware heap snapshot",
    # Gate open RULE / CONSENSUS / META across diverse single & multi skills
    "How do I optimize my page Largest Contentful Paint image assets?",
    "Check context window token usage via ContextGuard and search Google developer docs",
    "Help me plan a GSD milestone phase and run parallel execution waves",
    "Create a Google Sheet formula and inspect cookies in Chrome DevTools",
    "Inspect Chrome extension manifest v3 declarativeNetRequest side panel rules",
    "Decompile Mach-O binary and inspect strings with reverse engineer tools",
    "Audit WCAG color contrast and aria-expanded accessibility defects",
    "Set up background cron scheduled automation to triage notifications",
    "Write a CSS popover and view transition animation in modern web UI",
    "Set up application default credentials for gcloud storage commands",
    "Analyze knowledge graph clustered communities with graphify",
    "Debug detached DOM nodes causing V8 heap snapshot memory bloat",
    "Verify empty input handling",
    "",
]


class TestTrackBDRRB0B2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v4 = TheCommandmentRouterV4()
        cls.v5_e0 = TheCommandmentRouterV5(use_enriched_meta=False)
        cls.shared_gate = ImmutableGateEngine(
            profiles_97_path=os.path.join(os.path.abspath(os.path.join(PHASE2_DIR, "..")), "commandment_phase1", "profiles.json"),
            v4_metadata_path=os.path.join(ARCH_DIR, "indexes", "skill_metadata_router_v4.json"),
        )
        cls.b0 = TheCommandmentDRRRouter("B0", shared_gate=cls.shared_gate)
        cls.b1 = TheCommandmentDRRRouter("B1", shared_gate=cls.shared_gate)
        cls.b2a = TheCommandmentDRRRouter("B2-A", shared_gate=cls.shared_gate)
        cls.b2b = TheCommandmentDRRRouter("B2-B", shared_gate=cls.shared_gate)
        cls.all_routers = (cls.b0, cls.b1, cls.b2a, cls.b2b)

    def test_01_b0_exact_parity_with_v4_and_v5_e0(self):
        """B0 matches actual Router v4 and Router v5 E0 across all 5 public output keys."""
        for q in SYNTHETIC_SUITE:
            out_v4 = self.v4.route(q)
            out_e0 = self.v5_e0.route(q)
            out_b0 = self.b0.route(q)
            self.assertEqual(out_b0, out_v4, f"B0 != v4 on {q!r}: {out_b0} vs {out_v4}")
            self.assertEqual(out_b0, out_e0, f"B0 != E0 on {q!r}: {out_b0} vs {out_e0}")

    def test_02_identical_gate_activation_and_invariants_across_all_cells(self):
        """B0, B1, B2-A, B2-B must have identical gate_active, schema, uniqueness, and closed=>empty."""
        expected_keys = {"decision", "top8", "effective_score", "gate_active", "reason"}
        valid_ids = self.shared_gate.valid_skill_ids

        for q in SYNTHETIC_SUITE:
            res_map = {r.config_id: r.route_with_diagnostics(q) for r in self.all_routers}
            gate_flags = {cid: res[0]["gate_active"] for cid, res in res_map.items()}
            self.assertEqual(len(set(gate_flags.values())), 1, f"Gate mismatch on {q!r}: {gate_flags}")

            gate_reasons = {cid: res[1]["gate_reason"] for cid, res in res_map.items()}
            self.assertEqual(len(set(gate_reasons.values())), 1, f"Gate reason mismatch on {q!r}: {gate_reasons}")

            for cid, (out, _) in res_map.items():
                self.assertEqual(set(out.keys()), expected_keys)
                self.assertIsInstance(out["gate_active"], bool)
                self.assertIsInstance(out["effective_score"], float)
                self.assertLessEqual(len(out["top8"]), 8)
                self.assertEqual(len(out["top8"]), len(set(out["top8"])), f"Duplicate IDs in {cid}: {out['top8']}")
                for sid in out["top8"]:
                    self.assertIn(sid, valid_ids)
                if not out["gate_active"]:
                    self.assertEqual(out["decision"], "ABSTAIN")
                    self.assertEqual(out["top8"], [])
                else:
                    if not out["top8"]:
                        self.assertEqual(out["decision"], "ABSTAIN")
                        self.assertEqual(out["reason"], "ALL_CANDIDATES_SUPPRESSED")
                    else:
                        self.assertEqual(out["decision"], "ROUTE")

    def test_03_all_candidates_suppressed_branch(self):
        """Verify natural Router v4 ALL_CANDIDATES_SUPPRESSED gate-open empty shortlist branch."""
        q = "aws s3 embedded firmware heap snapshot"
        out_v4 = self.v4.route(q)
        if out_v4["reason"] == "ALL_CANDIDATES_SUPPRESSED":
            self.assertTrue(out_v4["gate_active"])
            self.assertEqual(out_v4["decision"], "ABSTAIN")
            self.assertEqual(out_v4["top8"], [])
            for r in self.all_routers:
                self.assertEqual(r.route(q), out_v4)

        # Controlled synthetic test with pure GCP-only channels when suppress_gcp=True
        # Directly check score_aware_fusion filtering when only GCP/GSD docs appear
        top8, diag = score_aware_fusion(
            [{"doc_id": "gcloud", "score": 10.0}],
            [{"doc_id": "gcloud", "score": 14.0}],
            [{"doc_id": "gcloud", "score": 8.0}],
            intent_skills=(),
            valid_skill_ids=self.shared_gate.valid_skill_ids,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=True,
        )
        self.assertEqual(top8, [])
        self.assertEqual(diag["eligible_count"], 0)
        # Maxima must be computed before suppression
        self.assertEqual(diag["maxima_units"], [100000, 140000, 80000])

    def test_04_oracle_agreement_with_reference_py(self):
        """Compare score_aware_fusion directly against supplied reference.py."""
        if os.path.exists(os.path.join(PACK_DIR, "reference.py")):
            sys.path.insert(0, PACK_DIR)
            import reference as ref

            valid_95 = sorted(self.shared_gate.valid_skill_ids)
            a, b, c, d, z = valid_95[0], valid_95[1], valid_95[2], valid_95[3], valid_95[4]

            fixtures = [
                (
                    [[(a, 20), (b, 10), (a, 2)], [(c, 15)], [(d, 5), (b, 5)]],
                    [z],
                    None,
                ),
                (
                    [[], [(b, 1.0), (a, 1.0)], []],
                    [],
                    None,
                ),
                (
                    [[(a, 12.3456)], [(b, 7.5), (a, 0.0)], [(c, 3.25), (c, 6.5)]],
                    [z, a],
                    {a, c, z},
                ),
                (
                    [[], [], []],
                    [],
                    None,
                ),
            ]
            for ch, rules, allowed in fixtures:
                ref_ids, ref_scores = ref.score_fusion(ch, rules, allowed)
                ref_top8 = ref.emit(True, ref_ids)
                # Convert tuples to dict lists matching BM25Engine output
                dch = [[{"doc_id": s, "score": sc} for s, sc in row] for row in ch]
                our_top8, diag = score_aware_fusion(
                    dch[0],
                    dch[1],
                    dch[2],
                    intent_skills=rules,
                    valid_skill_ids=self.shared_gate.valid_skill_ids,
                    has_gsd_intent=True,
                    is_embedded_non_js=False,
                    suppress_gcp=False,
                )
                if allowed is None:
                    self.assertEqual(our_top8, ref_top8)
                    for sid in our_top8:
                        self.assertEqual(diag["top8_exact_scores"][sid], str(ref_scores[sid]))

    def test_05_score_normalization_duplicates_ties_rules_and_invalid_inputs(self):
        """Verify SPEC.md mathematical edge cases for B2 score-aware fusion."""
        valid = self.shared_gate.valid_skill_ids
        s_a, s_b, s_c = "a11y-debugging", "automation", "chrome-devtools"
        gsd_s = "gsd-plan-phase"
        gcp_s = "gcloud"

        # Last positive duplicate wins AND sets channel max before suppression
        top8, diag = score_aware_fusion(
            [{"doc_id": gcp_s, "score": 20.0}, {"doc_id": s_a, "score": 10.0}, {"doc_id": gcp_s, "score": 2.0}],
            [],
            [],
            intent_skills=(),
            valid_skill_ids=valid,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=True,
        )
        # Last positive gcp_s is 2.0 -> max is 10.0 (s_a), so s_a has z_meta=1 -> S=1/3; gcp_s suppressed AFTER
        self.assertEqual(top8, [s_a])
        self.assertEqual(diag["maxima_units"], [100000, 0, 0])
        self.assertEqual(diag["top8_exact_scores"][s_a], "1/3")

        # Suppressed max must NOT recompute denominator for remaining items
        top8_ns, diag_ns = score_aware_fusion(
            [{"doc_id": gcp_s, "score": 20.0}, {"doc_id": s_a, "score": 10.0}],
            [],
            [],
            intent_skills=(),
            valid_skill_ids=valid,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=True,
        )
        self.assertEqual(top8_ns, [s_a])
        self.assertEqual(diag_ns["maxima_units"], [200000, 0, 0])
        self.assertEqual(diag_ns["top8_exact_scores"][s_a], "1/6")

        # Rule-class priority + within-rule S ordering + rule-only candidate at S=0
        top8_rule, _ = score_aware_fusion(
            [{"doc_id": s_a, "score": 20.0}, {"doc_id": s_b, "score": 5.0}],
            [],
            [],
            intent_skills=(s_c, s_b),
            valid_skill_ids=valid,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=False,
        )
        # s_b & s_c are in rules (s_b has S=1/12 > s_c S=0), followed by non-rule s_a (S=1/3)
        self.assertEqual(top8_rule, [s_b, s_c, s_a])

        # Tie-breaking on full/name channel with no meta rank falls back to skill_id ascending
        top8_tie, _ = score_aware_fusion(
            [],
            [{"doc_id": s_c, "score": 5.0}, {"doc_id": s_a, "score": 5.0}],
            [],
            intent_skills=(),
            valid_skill_ids=valid,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=False,
        )
        self.assertEqual(top8_tie, [s_a, s_c])

        # Unprompted GSD skill filtered even if in intent rules? No, verify unprompted GSD retrieved doc suppressed
        top8_gsd_off, _ = score_aware_fusion(
            [{"doc_id": gsd_s, "score": 15.0}, {"doc_id": s_a, "score": 1.0}],
            [],
            [],
            intent_skills=(),
            valid_skill_ids=valid,
            has_gsd_intent=False,
            is_embedded_non_js=False,
            suppress_gcp=False,
        )
        self.assertEqual(top8_gsd_off, [s_a])

        # Invalid numeric inputs & unknown skill ID rejection
        for bad in (-0.0001, -1, float("nan"), float("inf"), float("-inf"), 0.00001, True):
            with self.assertRaises(ValueError):
                to_exact_units(bad)

        with self.assertRaises(ValueError):
            score_aware_fusion(
                [{"doc_id": "nonexistent-skill-id", "score": 1.0}],
                [],
                [],
                intent_skills=(),
                valid_skill_ids=valid,
                has_gsd_intent=True,
                is_embedded_non_js=False,
                suppress_gcp=False,
            )

    def test_06_gate_metadata_isolation_never_mutated(self):
        """Enriched retrieval B1/B2-B must never mutate frozen gate's original metadata engine."""
        meta_orig_before = list(self.shared_gate.engine_meta_orig.doc_lengths)
        # Run queries across B1 and B2-B that use enriched metadata
        for q in SYNTHETIC_SUITE:
            self.b1.route(q)
            self.b2b.route(q)
        meta_orig_after = list(self.shared_gate.engine_meta_orig.doc_lengths)
        self.assertEqual(meta_orig_before, meta_orig_after)
        self.assertIsNotNone(self.b1.engine_meta_retrieval)
        self.assertIsNot(self.b1.engine_meta_retrieval, self.shared_gate.engine_meta_orig)
        self.assertNotEqual(
            self.shared_gate.engine_meta_orig.avg_doc_len,
            self.b1.engine_meta_retrieval.avg_doc_len,
        )

    def test_07_no_runtime_writes_or_network_during_routing(self):
        """Verify zero file opens/writes and zero socket creations occur inside route()."""
        orig_open = builtins.open
        orig_socket = socket.socket

        def blocked_open(*args, **kwargs):
            raise RuntimeError(f"Forbidden runtime file I/O inside route(): {args[0]!r}")

        def blocked_socket(*args, **kwargs):
            raise RuntimeError("Forbidden runtime network socket inside route()")

        try:
            builtins.open = blocked_open
            socket.socket = blocked_socket
            for r in self.all_routers:
                for q in SYNTHETIC_SUITE[:10]:
                    res = r.route(q)
                    self.assertIn("decision", res)
        finally:
            builtins.open = orig_open
            socket.socket = orig_socket

    def test_08_determinism_across_pythonhashseed(self):
        """All 4 DRR configs and Router v4 produce identical results across PYTHONHASHSEED values."""
        probe_script = (
            "import json, sys\n"
            f"sys.path.insert(0, {THIS_DIR!r})\n"
            f"sys.path.insert(0, {ARCH_DIR!r})\n"
            "from drr_router import TheCommandmentDRRRouter\n"
            "from the_commandment_router_v4 import TheCommandmentRouterV4\n"
            f"prompts = {SYNTHETIC_SUITE[:12]!r}\n"
            "v4 = TheCommandmentRouterV4()\n"
            "routers = [TheCommandmentDRRRouter(c) for c in ('B0','B1','B2-A','B2-B')]\n"
            "payload = {'v4': [v4.route(q) for q in prompts], 'drr': {r.config_id: [r.route(q) for q in prompts] for r in routers}}\n"
            "print(json.dumps(payload, sort_keys=True))\n"
        )
        seen = set()
        for seed in ("0", "1", "42", "20261209"):
            env = os.environ.copy()
            env["PYTHONHASHSEED"] = seed
            out = subprocess.check_output([sys.executable, "-c", probe_script], env=env, text=True).strip()
            seen.add(out)
        self.assertEqual(len(seen), 1)
        data = json.loads(next(iter(seen)))
        self.assertEqual(data["drr"]["B0"], data["v4"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
