"""Layer 5 — Platform Integration: offline Antigravity contract adapter & explicit MockHost."""

from __future__ import annotations

import json
from typing import Any

from .l4_orchestration import CommandmentOrchestrator, DeliveryReceipt, RoutingDecision, RoutingRequest


class AntigravityHookAdapter:
    """Translates L4 RoutingDecision/DeliveryReceipt into documented Antigravity hook JSON contracts.

    Supports PreInvocation (`injectSteps` / `{}`) and PreToolUse (`allow` / `deny` for explicit
    policy simulation). Never modifies `.agents/hooks.json` or live Antigravity settings.
    """

    def __init__(self, orchestrator: CommandmentOrchestrator, *, timeout_ms: float = 50.0) -> None:
        self.orchestrator = orchestrator
        self.timeout_ms = float(timeout_ms)
        self._req_counter = 0

    def handle_hook_json(
        self,
        raw_stdin: str,
        *,
        simulated_delay_ms: float = 0.0,
    ) -> tuple[str, dict[str, Any]]:
        try:
            payload = json.loads(raw_stdin)
            if not isinstance(payload, dict):
                raise ValueError("Hook payload must be a JSON object")
        except Exception as exc:
            # Documented fail-open safety: PreInvocation emits {}, PreToolUse emits allow
            return "{}", {
                "hook_error": True,
                "error": str(exc),
                "fallback_used": True,
                "host_contract": "FAIL_OPEN_EMPTY",
            }

        # Distinguish PreToolUse payload (`toolCall`) vs PreInvocation payload (`lastUserInput`)
        if "toolCall" in payload and isinstance(payload["toolCall"], dict):
            return json.dumps({"decision": "allow"}), {
                "event": "PreToolUse",
                "decision": "allow",
                "fallback_used": False,
            }

        session_id = str(payload.get("conversationId", "")).strip()
        query_text = payload.get("lastUserInput")
        if not session_id or not isinstance(query_text, str):
            return "{}", {
                "hook_error": True,
                "error": "Missing conversationId or string lastUserInput",
                "fallback_used": True,
                "host_contract": "FAIL_OPEN_EMPTY",
            }

        self._req_counter += 1
        req = RoutingRequest(
            request_id=f"req-{self._req_counter:06d}",
            session_id=session_id,
            query_text=query_text,
            catalog_sha256=self.orchestrator.catalog.catalog_sha256,
            timeout_ms=self.timeout_ms,
        )
        decision, receipt = self.orchestrator.orchestrate(req, simulated_delay_ms=simulated_delay_ms)
        meta = {
            "event": "PreInvocation",
            "decision": decision,
            "receipt": receipt,
            "fallback_used": decision.fallback_used,
        }
        if decision.decision == "ROUTE" and receipt.combined_injection_text:
            hook_out = {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": receipt.combined_injection_text,
                        }
                    }
                ]
            }
            return json.dumps(hook_out), meta
        return "{}", meta


class MockAntigravityHost:
    """Explicit synthetic Mock Host for verifying L1-L5 end-to-end delivery, abstention & fallback.

    Clearly identified as `is_mock_host=True`: proves hook adapter & delivery mechanics ONLY,
    NOT live Antigravity Desktop / CLI LLM planner utilization.
    """

    host_kind = "MOCK_ANTIGRAVITY_HOST_NOT_LIVE_IDE"
    is_mock_host = True

    def __init__(self, adapter: AntigravityHookAdapter) -> None:
        self.adapter = adapter
        self.turn_history: list[dict[str, Any]] = []

    def simulate_user_turn(
        self,
        *,
        conversation_id: str,
        user_input: str,
        simulated_delay_ms: float = 0.0,
    ) -> dict[str, Any]:
        raw_req = json.dumps({"conversationId": conversation_id, "lastUserInput": user_input})
        stdout_json, meta = self.adapter.handle_hook_json(raw_req, simulated_delay_ms=simulated_delay_ms)
        parsed = json.loads(stdout_json)
        injected_steps = parsed.get("injectSteps", [])
        delivered_text = ""
        if injected_steps:
            delivered_text = str(injected_steps[0]["systemMessage"]["systemMessage"])
        dec: RoutingDecision | None = meta.get("decision")
        rcpt: DeliveryReceipt | None = meta.get("receipt")
        record = {
            "host_kind": self.host_kind,
            "is_mock_host": True,
            "conversation_id": conversation_id,
            "raw_hook_stdout": parsed,
            "delivered_instruction_present": bool(delivered_text),
            "delivered_skill_ids": rcpt.delivered_skill_ids if rcpt else (),
            "deduplicated_skill_ids": rcpt.deduplicated_skill_ids if rcpt else (),
            "routing_status": dec.status if dec else "FAIL_OPEN_ERROR",
            "fallback_used": bool(meta.get("fallback_used")),
        }
        self.turn_history.append(record)
        return record
