#!/usr/bin/env python3
"""Comprehensive 5-layer integration tests for Commandment Sprint 03 Vertical Prototype."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

_SPRINT03_DIR = Path(__file__).resolve().parents[1]
if str(_SPRINT03_DIR) not in sys.path:
    sys.path.insert(0, str(_SPRINT03_DIR))

from prototype.cli_demo import run_vertical_demo  # noqa: E402
from prototype.l1_infrastructure import (  # noqa: E402
    DuplicateSkillIdentityError,
    UnsafeSkillPathError,
    scan_managed_catalog,
)
from prototype.l2_knowledge import build_knowledge_index  # noqa: E402
from prototype.l3_intelligence import (  # noqa: E402
    SyntheticDRRB2AAdapter,
    check_drr_b2a_compatibility,
)
from prototype.l4_orchestration import CommandmentOrchestrator, RoutingRequest  # noqa: E402
from prototype.l5_platform import AntigravityHookAdapter, MockAntigravityHost  # noqa: E402


# Build an 8-skill synthetic catalog so BM25 IDF naturally triggers tau_meta=9.0 on targeted prompts
SYNTH_SKILLS = {
    "synth-pdf-ops": (
        "Extract tables merge pages split rotate watermark ocr scanned pdf forms acroform redact",
        "PDF body CANARY-PDF-001",
    ),
    "synth-xlsx-ops": (
        "Excel xlsx workbook spreadsheet formula pivot table cell validation openpyxl range csv",
        "XLSX body CANARY-XLSX-002",
    ),
    "synth-docx-ops": (
        "Word docx document tracked changes paragraph heading comment table redlines",
        "DOCX body CANARY-DOCX-003",
    ),
    "synth-pptx-ops": (
        "PowerPoint pptx presentation slides deck speaker notes layout theme charts",
        "PPTX body CANARY-PPTX-004",
    ),
    "synth-a11y-audit": (
        "Accessibility wcag aria labels screen reader focus order contrast keyboard trap",
        "A11Y body CANARY-A11Y-005",
    ),
    "synth-cookie-check": (
        "Http cookie samesite partitioned httponly secure session expiration header",
        "COOKIE body CANARY-COOKIE-006",
    ),
    "synth-lcp-perf": (
        "Largest contentful paint lcp core web vitals hero image preload render blocking",
        "LCP body CANARY-LCP-007",
    ),
    "synth-mem-leak": (
        "Javascript heap snapshot detached dom allocation timeline memory leak node v8",
        "MEM body CANARY-MEM-008",
    ),
}


def _populate_managed_skills(root_dir: Path, skills: dict[str, tuple[str, str]] = SYNTH_SKILLS) -> None:
    for sid, (desc, body) in skills.items():
        p = root_dir / sid / "SKILL.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"---\nname: {sid}\ndescription: {desc}\n---\n{body}\n", encoding="utf-8")


class TestFiveLayerVerticalPrototype(unittest.TestCase):
    def test_01_cli_demo_executes_end_to_end(self):
        out = run_vertical_demo()
        self.assertEqual(len(out["catalog_ordered_ids"]), 3)
        self.assertFalse(out["drr_b2a_direct_compatible"])
        self.assertEqual(out["adapter_kind"], "SYNTHETIC_B2A_COMPAT_ADAPTER")
        self.assertEqual(len(out["turns"]), 3)

    def test_02_repeated_deterministic_runs_and_ordering(self):
        with tempfile.TemporaryDirectory(prefix="proto_t2_") as tmp:
            mroot = Path(tmp) / "managed"
            _populate_managed_skills(mroot)
            c1 = scan_managed_catalog([(mroot, "synthetic")])
            c2 = scan_managed_catalog([(mroot, "synthetic")])
            self.assertEqual(c1.ordered_ids, tuple(sorted(SYNTH_SKILLS.keys())))
            self.assertEqual(c1.catalog_sha256, c2.catalog_sha256)

            i1 = build_knowledge_index(c1)
            i2 = build_knowledge_index(c2)
            self.assertEqual(i1.index_sha256, i2.index_sha256)

            q = "Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms acroform"
            o1 = SyntheticDRRB2AAdapter(i1).evaluate(q)
            o2 = SyntheticDRRB2AAdapter(i2).evaluate(q)
            self.assertEqual(o1.decision, "ROUTE")
            self.assertEqual(o1.shortlist[0], "synth-pdf-ops")
            self.assertEqual(o1.shortlist, o2.shortlist)
            self.assertEqual(o1.effective_score, o2.effective_score)

    def test_03_catalog_change_detection_and_stale_snapshot_rejection(self):
        with tempfile.TemporaryDirectory(prefix="proto_t3_") as tmp:
            mroot = Path(tmp) / "managed"
            _populate_managed_skills(mroot)
            cat_before = scan_managed_catalog([(mroot, "synthetic")])
            idx = build_knowledge_index(cat_before)
            orch = CommandmentOrchestrator(cat_before, SyntheticDRRB2AAdapter(idx))

            # Modify file on disk without refreshing catalog snapshot
            pdf_file = mroot / "synth-pdf-ops" / "SKILL.md"
            old_txt = pdf_file.read_text(encoding="utf-8")
            pdf_file.write_text(old_txt + "\nTAMPERED_AFTER_SNAPSHOT\n", encoding="utf-8")

            cat_after = scan_managed_catalog([(mroot, "synthetic")])
            self.assertNotEqual(cat_before.catalog_sha256, cat_after.catalog_sha256)

            # Request bound to stale snapshot hash triggers clean DELIVERY_FAILURE fail-open
            dec_stale, rcpt_stale = orch.orchestrate(
                RoutingRequest("r1", "s1", "pdf tables ocr", cat_after.catalog_sha256)
            )
            self.assertEqual(dec_stale.status, "DELIVERY_FAILURE")
            self.assertEqual(dec_stale.reason, "CATALOG_SNAPSHOT_MISMATCH")
            self.assertTrue(dec_stale.fallback_used)

            # Request bound to old snapshot hash detects on-disk content SHA drift on resolution
            q = "Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms acroform"
            dec_drift, rcpt_drift = orch.orchestrate(
                RoutingRequest("r2", "s1", q, cat_before.catalog_sha256)
            )
            self.assertEqual(dec_drift.status, "DELIVERY_FAILURE")
            self.assertEqual(dec_drift.reason, "SKILL_CONTENT_RESOLUTION_FAILED")
            self.assertEqual(rcpt_drift.delivered_skill_ids, ())

    def test_04_missing_selected_content_fails_open(self):
        with tempfile.TemporaryDirectory(prefix="proto_t4_") as tmp:
            mroot = Path(tmp) / "managed"
            _populate_managed_skills(mroot)
            cat = scan_managed_catalog([(mroot, "synthetic")])
            idx = build_knowledge_index(cat)
            orch = CommandmentOrchestrator(cat, SyntheticDRRB2AAdapter(idx))
            # Delete SKILL.md after indexing
            (mroot / "synth-pdf-ops" / "SKILL.md").unlink()
            q = "Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms acroform"
            dec, rcpt = orch.orchestrate(RoutingRequest("r-miss", "s-miss", q, cat.catalog_sha256))
            self.assertEqual(dec.decision, "ABSTAIN")
            self.assertEqual(dec.status, "DELIVERY_FAILURE")
            self.assertTrue(dec.fallback_used)
            self.assertEqual(rcpt.delivered_skill_ids, ())

    def test_05_duplicate_identity_and_native_path_safety_rejected(self):
        with tempfile.TemporaryDirectory(prefix="proto_t5_") as tmp:
            mroot1 = Path(tmp) / "managed_a"
            mroot2 = Path(tmp) / "managed_b"
            _populate_managed_skills(mroot1)
            dup = mroot2 / "alias-dir" / "SKILL.md"
            dup.parent.mkdir(parents=True)
            dup.write_text("---\nname: synth-pdf-ops\ndescription: Duplicate ID test.\n---\nBody.\n", encoding="utf-8")

            with self.assertRaises(DuplicateSkillIdentityError):
                scan_managed_catalog([(mroot1, "a"), (mroot2, "b")], strict_duplicates=True)

            native_bad = Path(tmp) / ".agents" / "skills"
            native_bad.mkdir(parents=True)
            with self.assertRaises(UnsafeSkillPathError):
                scan_managed_catalog([(native_bad, "managed")])

    def test_06_malformed_requests_abstention_errors_and_timeouts(self):
        with tempfile.TemporaryDirectory(prefix="proto_t6_") as tmp:
            mroot = Path(tmp) / "managed"
            _populate_managed_skills(mroot)
            cat = scan_managed_catalog([(mroot, "synthetic")])
            idx = build_knowledge_index(cat)
            router = SyntheticDRRB2AAdapter(idx)
            compat = check_drr_b2a_compatibility(cat)
            self.assertFalse(compat.compatible_with_historical_b2a)
            self.assertTrue(compat.incompatibility_reasons)

            orch = CommandmentOrchestrator(cat, router)
            adapter = AntigravityHookAdapter(orch, timeout_ms=50.0)
            host = MockAntigravityHost(adapter)
            self.assertTrue(host.is_mock_host)

            # Malformed JSON -> fail-open {}
            out_bad, meta_bad = adapter.handle_hook_json("{broken-json")
            self.assertEqual(out_bad, "{}")
            self.assertTrue(meta_bad["fallback_used"])

            # PreToolUse -> unconditional allow fail-open contract
            out_tool, _ = adapter.handle_hook_json(json.dumps({"toolCall": {"name": "read_file", "args": {}}}))
            self.assertEqual(json.loads(out_tool)["decision"], "allow")

            # Clean abstention (ordinary coding prompt) -> no injection, capability_gap_certain=False
            turn_abs = host.simulate_user_turn(
                conversation_id="sess-abs",
                user_input="Write a Python function returning prime numbers up to N",
            )
            self.assertFalse(turn_abs["delivered_instruction_present"])
            self.assertEqual(turn_abs["raw_hook_stdout"], {})
            self.assertIn(turn_abs["routing_status"], ("INTENTIONAL_ABSTAIN", "UNKNOWN_CAPABILITY"))

            # Empty shortlist must NOT claim capability-gap certainty
            out_weak = router.evaluate("Create an excel spreadsheet formula")
            self.assertEqual(out_weak.decision, "ABSTAIN")
            self.assertFalse(out_weak.capability_gap_certain)

            # Simulated timeout -> fail-open TIMEOUT_FAIL_OPEN
            turn_slow = host.simulate_user_turn(
                conversation_id="sess-slow",
                user_input="Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms",
                simulated_delay_ms=65.0,
            )
            self.assertTrue(turn_slow["fallback_used"])
            self.assertEqual(turn_slow["routing_status"], "TIMEOUT_FAIL_OPEN")
            self.assertEqual(turn_slow["raw_hook_stdout"], {})

            # Router exception -> fail-open ROUTING_FAILURE
            class ExplodingRouter:
                adapter_kind = "EXPLODING_TEST_ROUTER"
                is_historical_drr_b2a = False
                def evaluate(self, query_text: str):
                    raise RuntimeError("boom")
            orch_err = CommandmentOrchestrator(cat, ExplodingRouter())
            dec_err, _ = orch_err.orchestrate(RoutingRequest("re", "se", "pdf", cat.catalog_sha256))
            self.assertEqual(dec_err.status, "ROUTING_FAILURE")
            self.assertTrue(dec_err.fallback_used)

    def test_07_session_isolation_and_within_session_deduplication(self):
        with tempfile.TemporaryDirectory(prefix="proto_t7_") as tmp:
            mroot = Path(tmp) / "managed"
            _populate_managed_skills(mroot)
            cat = scan_managed_catalog([(mroot, "synthetic")])
            idx = build_knowledge_index(cat)
            orch = CommandmentOrchestrator(cat, SyntheticDRRB2AAdapter(idx), dedup_within_session=True)
            adapter = AntigravityHookAdapter(orch, timeout_ms=50.0)
            host = MockAntigravityHost(adapter)

            q = "Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms acroform"
            t_s1_first = host.simulate_user_turn(conversation_id="session-A", user_input=q)
            self.assertEqual(t_s1_first["routing_status"], "ROUTED")
            self.assertEqual(t_s1_first["delivered_skill_ids"], ("synth-pdf-ops",))

            # Same session second turn deduplicates already-delivered synth-pdf-ops
            t_s1_second = host.simulate_user_turn(conversation_id="session-A", user_input=q)
            self.assertEqual(t_s1_second["delivered_skill_ids"], ())
            self.assertEqual(t_s1_second["deduplicated_skill_ids"], ("synth-pdf-ops",))

            # Independent session B receives clean first delivery (zero session bleed)
            t_s2_first = host.simulate_user_turn(conversation_id="session-B", user_input=q)
            self.assertEqual(t_s2_first["delivered_skill_ids"], ("synth-pdf-ops",))
            self.assertEqual(t_s2_first["deduplicated_skill_ids"], ())


if __name__ == "__main__":
    unittest.main()
