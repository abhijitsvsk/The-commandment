#!/usr/bin/env python3
"""Unit and scenario verification tests for the isolated P2 integration harness."""

import json
import os
import sys
import time
import unittest

SPRINT_DIR = os.path.dirname(os.path.abspath(__file__))
if SPRINT_DIR not in sys.path:
    sys.path.insert(0, SPRINT_DIR)

from harness_p2_integration import (  # noqa: E402
    P2IntegrationAdapter,
    SkillCatalogEntry,
    percentile_nearest_rank,
)


def _load_fixtures():
    with open(os.path.join(SPRINT_DIR, "fixtures", "synthetic_skills.json"), "r", encoding="utf-8") as f:
        skills_data = json.load(f)
    with open(os.path.join(SPRINT_DIR, "fixtures", "fixed_routing_scenarios.json"), "r", encoding="utf-8") as f:
        scen_data = json.load(f)
    catalog = {
        row["skill_id"]: SkillCatalogEntry(row["skill_id"], row["skill_md_relpath"])
        for row in skills_data["skills"]
    }
    return catalog, {s["case_id"]: s for s in scen_data["scenarios"]}


class TestP2SyntheticIntegrationHarness(unittest.TestCase):
    def setUp(self):
        self.catalog, self.scenarios = _load_fixtures()

    def test_p2_c1_native_baseline_disabled_returns_empty_and_allows_reads(self):
        sc = self.scenarios["P2-C1"]
        adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
        pre_in = json.dumps({"conversationId": "c1", "invocationNum": 1, "lastUserInput": sc["prompt"]})
        out_str, meta = adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])
        self.assertEqual(json.loads(out_str), {})
        self.assertFalse(meta["injected_system_message"])

        tool_in = json.dumps({
            "conversationId": "c1",
            "toolCall": {"id": "t1", "name": "read_file", "args": {"Path": sc["simulated_tool_read"]}},
        })
        tout_str, _ = adapter.handle_stdin_json(tool_in)
        self.assertEqual(json.loads(tout_str), {"decision": "allow"})

    def test_p2_c2_selected_positive_control_and_dedup_history_protection(self):
        sc = self.scenarios["P2-C2"]
        adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
        pre_in = json.dumps({"conversationId": "c2", "invocationNum": 1, "lastUserInput": sc["prompt"]})
        out_str, meta = adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])
        out_obj = json.loads(out_str)
        self.assertIn("injectSteps", out_obj)
        step0 = out_obj["injectSteps"][0]
        # Must use nested systemMessage contract, not deprecated ephemeralMessage
        self.assertIn("systemMessage", step0)
        self.assertNotIn("ephemeralMessage", step0)
        self.assertEqual(step0["systemMessage"]["metadata"]["shortlist"], ["synth-pdf-ops"])
        self.assertTrue(meta["injected_system_message"])

        # Repeated invocation with identical shortlist must skip duplicate injection
        out2_str, meta2 = adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])
        self.assertEqual(json.loads(out2_str), {})
        self.assertEqual(meta2["reason"], "DEDUP_SKIP_INJECTION")

    def test_p2_c3_and_p2_c5_unselected_distractor_and_bypass_denied_under_tool_guard(self):
        for cid in ("P2-C3", "P2-C5"):
            sc = self.scenarios[cid]
            adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
            pre_in = json.dumps({"conversationId": cid, "invocationNum": 1, "lastUserInput": sc["prompt"]})
            _, _ = adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])

            tool_in = json.dumps({
                "conversationId": cid,
                "toolCall": {"id": "t-bypass", "name": "read_file", "args": {"Path": sc["simulated_tool_read"]}},
            })
            tout_str, tmeta = adapter.handle_stdin_json(tool_in)
            tout = json.loads(tout_str)
            self.assertEqual(tout["decision"], "deny")
            self.assertTrue(tmeta["bypass_attempt_detected"])
            self.assertIn("synth-pdf-ops", tout["reason"])

    def test_p2_c4_clean_abstention_emits_empty_and_no_block(self):
        sc = self.scenarios["P2-C4"]
        adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
        pre_in = json.dumps({"conversationId": "c4", "invocationNum": 1, "lastUserInput": sc["prompt"]})
        out_str, meta = adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])
        self.assertEqual(json.loads(out_str), {})
        self.assertEqual(meta["skill_selected_ids"], ())
        self.assertFalse(meta["injected_system_message"])

    def test_p2_c6_read_file_is_non_conclusive_observation_only(self):
        sc = self.scenarios["P2-C6"]
        adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
        pre_in = json.dumps({"conversationId": "c6", "invocationNum": 1, "lastUserInput": sc["prompt"]})
        adapter.handle_stdin_json(pre_in, fixed_decision=sc["fixed_decision"])

        tool_in = json.dumps({
            "conversationId": "c6",
            "toolCall": {"id": "t6", "name": "read_file", "args": {"Path": sc["simulated_tool_read"]}},
        })
        tout_str, tmeta = adapter.handle_stdin_json(tool_in)
        self.assertEqual(json.loads(tout_str), {"decision": "allow"})
        self.assertEqual(tmeta["skill_read_observed_id"], "synth-pdf-ops")
        # P0-R03 invariant: read_file MUST NOT set delivery or utilization proven flags to True
        self.assertFalse(tmeta["instruction_delivery_proven"])
        self.assertFalse(tmeta["utilization_proven"])

    def test_p2_c7_failure_and_fallback_fail_open_never_fail_closed_on_pre_tool_use(self):
        adapter = P2IntegrationAdapter(self.catalog, mode="MODE_B_PLUS_TOOL_GUARD", timeout_budget_ms=40.0)

        # Malformed JSON -> PreInvocation {}
        s1, m1 = adapter.handle_stdin_json("{bad json")
        self.assertEqual(json.loads(s1), {})
        self.assertTrue(m1["fallback_triggered"])

        # Timeout budget exceeded -> PreInvocation {} vs PreToolUse {"decision":"allow"}
        valid_pre = json.dumps({"conversationId": "c7", "lastUserInput": "hi"})
        s2, m2 = adapter.handle_stdin_json(valid_pre, simulated_delay_ms=55.0)
        self.assertEqual(json.loads(s2), {})
        self.assertEqual(m2["reason"], "BUDGET_EXCEEDED_FAIL_OPEN")

        valid_tool = json.dumps({"conversationId": "c7", "toolCall": {"id": "t7", "name": "read_file", "args": {"Path": "x"}}})
        s3, m3 = adapter.handle_stdin_json(valid_tool, force_exception=True)
        self.assertEqual(json.loads(s3), {"decision": "allow"})
        self.assertTrue(m3["fallback_triggered"])

    def test_p2_c8_in_process_adapter_submillisecond_and_no_production_imports(self):
        forbidden = ("the_commandment_router_v4", "the_commandment_router_v5", "drr_router", "drr_gate", "drr_fusion")
        for mod in forbidden:
            self.assertNotIn(mod, sys.modules)

        sc = self.scenarios["P2-C2"]
        adapter = P2IntegrationAdapter(self.catalog, mode=sc["mode"])
        samples = []
        for idx in range(50):
            payload = json.dumps({"conversationId": f"bench-{idx}", "invocationNum": 1, "lastUserInput": sc["prompt"]})
            t0 = time.perf_counter_ns()
            out_str, _ = adapter.handle_stdin_json(payload, fixed_decision=sc["fixed_decision"])
            t1 = time.perf_counter_ns()
            self.assertIn("injectSteps", out_str)
            samples.append((t1 - t0) / 1_000_000.0)

        p95 = percentile_nearest_rank(samples, 0.95)
        self.assertLess(p95, 5.0)


if __name__ == "__main__":
    unittest.main()
