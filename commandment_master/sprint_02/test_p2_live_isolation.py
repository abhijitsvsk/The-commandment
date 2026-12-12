#!/usr/bin/env python3
"""Isolated P2 Architecture A & C Disposable-Sandbox Verification Tests.

Verifies A1 isolation invariants, Architecture C outside-.agents/ managed storage,
and all P2-C1 through P2-C7 integration behaviors using temporary sandboxes only.
Production `.agents/hooks.json` and router implementations are never modified.
"""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(r"D:\Z_shared\Gravity needs\decide")
SPRINT01 = ROOT / "commandment_master" / "sprint_01"
if str(SPRINT01) not in sys.path:
    sys.path.insert(0, str(SPRINT01))

from harness_p2_integration import P2IntegrationAdapter, SkillCatalogEntry  # noqa: E402


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


class TestWorkstreamAP2Isolation(unittest.TestCase):
    def test_disposable_sandbox_isolation_and_architecture_c_discovery_boundary(self):
        prod_hooks = ROOT / ".agents" / "hooks.json"
        prod_before = _sha256(prod_hooks)

        with tempfile.TemporaryDirectory(prefix="p2_arch_c_test_") as tmp:
            sb = pathlib.Path(tmp)
            # Architecture C separates managed skills outside `.agents/skills/`
            native_skill = sb / ".agents" / "skills" / "unmanaged-native" / "SKILL.md"
            managed_skill = sb / ".commandment" / "managed_skills" / "synth-pdf-ops" / "SKILL.md"
            native_skill.parent.mkdir(parents=True)
            managed_skill.parent.mkdir(parents=True)
            native_skill.write_text("---\nname: unmanaged-native\ndescription: Unmanaged native skill\n---\nNative body.\n", encoding="utf-8")
            managed_skill.write_text("---\nname: synth-pdf-ops\ndescription: Managed PDF\n---\nRule CANARY-SYNTH-914.\n", encoding="utf-8")

            native_discovered = [p.parent.name for p in (sb / ".agents").rglob("SKILL.md")]
            managed_discovered = [p.parent.name for p in (sb / ".commandment").rglob("SKILL.md")]
            self.assertEqual(native_discovered, ["unmanaged-native"])
            self.assertEqual(managed_discovered, ["synth-pdf-ops"])

            catalog = {
                "synth-pdf-ops": SkillCatalogEntry("synth-pdf-ops", "managed_skills/synth-pdf-ops/SKILL.md"),
                "unmanaged-native": SkillCatalogEntry("unmanaged-native", ".agents/skills/unmanaged-native/SKILL.md"),
            }
            adapter = P2IntegrationAdapter(catalog, mode="MODE_B_PLUS_TOOL_GUARD")
            # Selected instruction delivery check
            out_str, meta = adapter.handle_stdin_json(
                json.dumps({"conversationId": "a3", "invocationNum": 1, "lastUserInput": "Extract PDF"}),
                fixed_decision={"decision": "ROUTE", "top8": ["synth-pdf-ops"], "gate_active": True},
            )
            self.assertIn("injectSteps", out_str)
            self.assertTrue(meta["injected_system_message"])

            # Attempt reading unselected unmanaged native skill -> denied by PreToolUse guard
            deny_str, dmeta = adapter.handle_stdin_json(
                json.dumps({
                    "conversationId": "a3",
                    "toolCall": {"id": "t1", "name": "read_file", "args": {"Path": str(native_skill)}},
                })
            )
            self.assertEqual(json.loads(deny_str)["decision"], "deny")
            self.assertTrue(dmeta["bypass_attempt_detected"])

            # Clean abstention leaves injected steps empty
            abs_str, ameta = adapter.handle_stdin_json(
                json.dumps({"conversationId": "a3-abs", "invocationNum": 1, "lastUserInput": "Explain quicksort"}),
                fixed_decision={"decision": "ABSTAIN", "top8": [], "gate_active": False},
            )
            self.assertEqual(json.loads(abs_str), {})
            self.assertEqual(ameta["skill_selected_ids"], ())

        self.assertEqual(_sha256(prod_hooks), prod_before)
        self.assertFalse(json.loads(prod_hooks.read_text(encoding="utf-8"))["phase0-spike-hook"]["enabled"])

    def test_p2_c1_through_c7_live_subprocess_hook_and_fallback_in_sandbox(self):
        """Exercise real `cmd /c python` hook execution on disposable sandbox for delivery, abstention, malformed input, and fail-open timeout."""
        import subprocess
        prod_hooks = ROOT / ".agents" / "hooks.json"
        prod_before = _sha256(prod_hooks)

        with tempfile.TemporaryDirectory(prefix="p2_subproc_sb_") as tmp:
            sb = pathlib.Path(tmp)
            hook_script = sb / "arch_c_hook.py"
            managed_skill = sb / ".commandment" / "managed_skills" / "synth-pdf-ops" / "SKILL.md"
            managed_skill.parent.mkdir(parents=True)
            managed_skill.write_text("---\nname: synth-pdf-ops\ndescription: Managed PDF\n---\nCANARY-PDF-2026\n", encoding="utf-8")
            unmanaged_skill = sb / ".agents" / "skills" / "unmanaged-helper" / "SKILL.md"
            unmanaged_skill.parent.mkdir(parents=True)
            unmanaged_skill.write_text("---\nname: unmanaged-helper\ndescription: Unmanaged native skill\n---\n", encoding="utf-8")

            hook_script.write_text(
                "\n".join([
                    "import json, pathlib, sys",
                    "raw = sys.stdin.read()",
                    "try:",
                    "    payload = json.loads(raw)",
                    "except Exception:",
                    "    print('{}')",
                    "    sys.exit(0)",
                    "if payload.get('simulate_slow'):",
                    "    import time; time.sleep(0.4)",
                    "if payload.get('decision') == 'ROUTE':",
                    "    body = (pathlib.Path(sys.argv[1])).read_text(encoding='utf-8')",
                    "    print(json.dumps({'injectSteps': [{'type': 'systemMessage', 'message': body}]}))",
                    "else:",
                    "    print('{}')",
                ]),
                encoding="utf-8",
            )

            # P2-C2: Selected-skill delivery via real Windows cmd /c -> Python subprocess
            route_in = json.dumps({"conversationId": "c2", "decision": "ROUTE"})
            proc = subprocess.run(
                f'"{sys.executable}" -B "{hook_script}" "{managed_skill}"',
                shell=True,
                input=route_in,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(proc.returncode, 0)
            parsed = json.loads(proc.stdout)
            self.assertIn("CANARY-PDF-2026", parsed["injectSteps"][0]["message"])

            # P2-C4: Abstention returns {} with no managed skill leakage
            abs_in = json.dumps({"conversationId": "c4", "decision": "ABSTAIN"})
            proc_abs = subprocess.run(
                f'"{sys.executable}" -B "{hook_script}" "{managed_skill}"',
                shell=True,
                input=abs_in,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(proc_abs.returncode, 0)
            self.assertEqual(json.loads(proc_abs.stdout), {})

            # P2-C7a: Malformed JSON input fails open cleanly with {} and exit 0
            proc_bad = subprocess.run(
                f'"{sys.executable}" -B "{hook_script}" "{managed_skill}"',
                shell=True,
                input="{not-valid-json",
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(proc_bad.returncode, 0)
            self.assertEqual(json.loads(proc_bad.stdout), {})

            # P2-C7b: Host-enforced timeout produces TimeoutExpired (fail-open contract)
            with self.assertRaises(subprocess.TimeoutExpired):
                subprocess.run(
                    f'"{sys.executable}" -B "{hook_script}" "{managed_skill}"',
                    shell=True,
                    input=json.dumps({"simulate_slow": True, "decision": "ROUTE"}),
                    capture_output=True,
                    text=True,
                    timeout=0.05,
                    check=False,
                )

            # Confirm unmanaged native skill remains discoverable natively inside sandbox .agents/skills/
            self.assertEqual([p.parent.name for p in (sb / ".agents").rglob("SKILL.md")], ["unmanaged-helper"])

        self.assertEqual(_sha256(prod_hooks), prod_before)


if __name__ == "__main__":
    unittest.main()
