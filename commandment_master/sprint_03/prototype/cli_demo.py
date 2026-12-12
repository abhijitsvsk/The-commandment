#!/usr/bin/env python3
"""Standalone executable entry point demonstrating all 5 Commandment prototype layers."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import tempfile

_SPRINT03_DIR = Path(__file__).resolve().parents[1]
if str(_SPRINT03_DIR) not in sys.path:
    sys.path.insert(0, str(_SPRINT03_DIR))

from prototype.l1_infrastructure import scan_managed_catalog  # noqa: E402
from prototype.l2_knowledge import build_knowledge_index  # noqa: E402
from prototype.l3_intelligence import (  # noqa: E402
    SyntheticDRRB2AAdapter,
    check_drr_b2a_compatibility,
)
from prototype.l4_orchestration import CommandmentOrchestrator  # noqa: E402
from prototype.l5_platform import AntigravityHookAdapter, MockAntigravityHost  # noqa: E402


SYNTHETIC_DEMO_SKILLS = {
    "synth-pdf-ops": (
        "---\n"
        "name: synth-pdf-ops\n"
        "description: Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms.\n"
        "---\n"
        "# Synthetic PDF Operations\n"
        "Use deterministic PDF page parsing and verify output page counts. CANARY-S03-PDF.\n"
    ),
    "synth-spreadsheet-audit": (
        "---\n"
        "name: synth-spreadsheet-audit\n"
        "description: Audit Excel xlsx formulas, pivot ranges, CSV imports, and cell validation.\n"
        "---\n"
        "# Synthetic Spreadsheet Audit\n"
        "Validate formula dependencies cleanly. CANARY-S03-XLSX.\n"
    ),
    "synth-a11y-check": (
        "---\n"
        "name: synth-a11y-check\n"
        "description: Accessibility wcag contrast keyboard focus aria labels screen reader audit.\n"
        "---\n"
        "# Synthetic A11y Check\n"
        "Check contrast ratios and ARIA landmarks. CANARY-S03-A11Y.\n"
    ),
}


def run_vertical_demo() -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="cmd_s03_demo_") as tmp:
        managed_root = Path(tmp) / "managed_skills"
        for sid, content in SYNTHETIC_DEMO_SKILLS.items():
            p = managed_root / sid / "SKILL.md"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")

        # L1: Discover & snapshot
        catalog = scan_managed_catalog([(managed_root, "managed_synthetic")])
        # L2: Build isolated knowledge index
        index = build_knowledge_index(catalog)
        # L3: Compatibility check + explicitly labeled synthetic adapter
        compat = check_drr_b2a_compatibility(catalog)
        router = SyntheticDRRB2AAdapter(index)
        # L4 & L5: Orchestrator + offline Antigravity adapter + explicit MockHost
        orchestrator = CommandmentOrchestrator(catalog, router)
        adapter = AntigravityHookAdapter(orchestrator, timeout_ms=50.0)
        mock_host = MockAntigravityHost(adapter)

        turns = [
            mock_host.simulate_user_turn(
                conversation_id="demo-s1",
                user_input="Extract tables, merge pages, OCR scanned PDF forms, split and watermark PDF",
            ),
            mock_host.simulate_user_turn(
                conversation_id="demo-s1",
                user_input="Explain bubble sort time complexity in O(n^2)",
            ),
            mock_host.simulate_user_turn(
                conversation_id="demo-s2",
                user_input="Provision AWS S3 bucket and Terraform IAM policy for EC2",
            ),
        ]

        return {
            "catalog_ordered_ids": list(catalog.ordered_ids),
            "catalog_sha256": catalog.catalog_sha256,
            "index_sha256": index.index_sha256,
            "drr_b2a_direct_compatible": compat.compatible_with_historical_b2a,
            "adapter_kind": router.adapter_kind,
            "turns": [
                {
                    "host_kind": t["host_kind"],
                    "conversation_id": t["conversation_id"],
                    "routing_status": t["routing_status"],
                    "delivered_skill_ids": list(t["delivered_skill_ids"]),
                    "delivered_instruction_present": t["delivered_instruction_present"],
                }
                for t in turns
            ],
            "diagnostic_events_count": len(orchestrator.events),
        }


if __name__ == "__main__":
    print(json.dumps(run_vertical_demo(), indent=2))
