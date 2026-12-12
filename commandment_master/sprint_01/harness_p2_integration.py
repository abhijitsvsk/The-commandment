#!/usr/bin/env python3
"""Standalone P2 Synthetic Integration Harness (Standard Library Only).

Isolated Layer 4/5 reference harness aligned with Antigravity `hooks.md` (v44.9.1 docs):
- Strictly consumes fixed routing decisions (`DecisionRecord`), never importing
  production Router v4, Frozen Router v5, or DRR modules.
- Emits valid `PreInvocation` `systemMessage` objects (not deprecated `ephemeralMessage`)
  with per-conversation deduplication to avoid repeated trajectory bloat.
- Enforces fail-open output (`{}` on `PreInvocation`, `{"decision": "allow"}` on `PreToolUse`)
  under malformed input, internal error, or timeout, guarding against Antigravity's
  fail-closed `PreToolUse` unmarshal behavior.
- Distinguishes selection, skill_read_observed (potential observation only), and
  actual instruction delivery / utilization (never inferred from `read_file` alone).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
from dataclasses import dataclass, field
from typing import Any


VALID_MODES = ("NATIVE_DISABLED", "MODE_B_ADVISORY", "MODE_B_PLUS_TOOL_GUARD")


@dataclass(frozen=True)
class SkillCatalogEntry:
    skill_id: str
    skill_md_relpath: str


@dataclass
class ConversationHookState:
    last_shortlist_digest: str | None = None
    last_selected_skills: tuple[str, ...] = ()
    gate_active: bool = False


@dataclass
class TurnTelemetryRecord:
    case_id: str
    hook_event: str
    mode: str
    skill_available_ids: tuple[str, ...]
    skill_exposed_state: str
    skill_selected_ids: tuple[str, ...]
    injected_system_message: bool
    skill_read_observed_id: str | None
    skill_read_decision: str | None
    bypass_attempt_detected: bool
    instruction_delivery_proven: bool
    utilization_proven: bool
    fallback_triggered: bool
    elapsed_ms: float


def _digest_shortlist(decision: dict[str, Any]) -> str:
    payload = json.dumps(
        {
            "decision": decision.get("decision", "ABSTAIN"),
            "top8": list(decision.get("top8", [])),
            "gate_active": bool(decision.get("gate_active", False)),
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def extract_skill_id_from_path(path_value: str, catalog: dict[str, SkillCatalogEntry]) -> str | None:
    """Resolve synthetic SKILL.md path cleanly via normalized path segments."""
    if not isinstance(path_value, str) or not path_value.strip():
        return None
    norm = os.path.normpath(path_value.strip()).replace("\\", "/").lower()
    if not norm.endswith("/skill.md") and norm != "skill.md":
        return None
    for sid, entry in catalog.items():
        if norm.endswith(entry.skill_md_relpath.lower()):
            return sid
    parts = [p for p in norm.split("/") if p]
    if len(parts) >= 2 and parts[-1] == "skill.md" and parts[-2] in catalog:
        return parts[-2]
    return None


class P2IntegrationAdapter:
    """Stateless-safe hook adapter preserving Antigravity camelCase JSON contracts."""

    def __init__(
        self,
        catalog: dict[str, SkillCatalogEntry],
        *,
        mode: str = "MODE_B_ADVISORY",
        timeout_budget_ms: float = 40.0,
    ) -> None:
        if mode not in VALID_MODES:
            raise ValueError(f"Unsupported integration mode: {mode}")
        self.catalog = dict(catalog)
        self.mode = mode
        self.timeout_budget_ms = float(timeout_budget_ms)
        self._state_by_conv: dict[str, ConversationHookState] = {}

    def handle_stdin_json(
        self,
        raw_stdin: str,
        *,
        fixed_decision: dict[str, Any] | None = None,
        simulated_delay_ms: float = 0.0,
        force_exception: bool = False,
    ) -> tuple[str, dict[str, Any]]:
        """Process raw stdin JSON matching Antigravity PreInvocation/PreToolUse/PostToolUse.

        Returns (canonical_stdout_json, audit_metadata). Always guarantees valid JSON stdout
        so host unmarshalers never crash or trigger fail-closed `PreToolUse` errors.
        """
        t0 = time.perf_counter_ns()
        event_hint = "PreInvocation"
        try:
            if not isinstance(raw_stdin, str) or not raw_stdin.strip():
                return json.dumps({}), self._meta(event_hint, t0, fallback=True, reason="EMPTY_INPUT")
            payload = json.loads(raw_stdin)
            if not isinstance(payload, dict):
                return json.dumps({}), self._meta(event_hint, t0, fallback=True, reason="NON_DICT_PAYLOAD")

            if "toolCall" in payload:
                is_post = bool(payload.get("error")) or payload.get("status") == "DONE" or payload.get("hookEventName") == "PostToolUse"
                event_hint = "PostToolUse" if is_post else "PreToolUse"

            if force_exception:
                raise RuntimeError("Simulated internal adapter exception")

            if simulated_delay_ms > self.timeout_budget_ms:
                fallback_out = {"decision": "allow"} if event_hint == "PreToolUse" else {}
                return json.dumps(fallback_out), self._meta(
                    event_hint,
                    t0,
                    fallback=True,
                    reason="BUDGET_EXCEEDED_FAIL_OPEN",
                )

            if self.mode == "NATIVE_DISABLED":
                out = {"decision": "allow"} if event_hint == "PreToolUse" else {}
                return json.dumps(out), self._meta(event_hint, t0, fallback=False, reason="NATIVE_DISABLED")

            if event_hint == "PreInvocation":
                out, meta = self._on_pre_invocation(payload, fixed_decision, t0)
                return json.dumps(out), meta
            if event_hint == "PreToolUse":
                out, meta = self._on_pre_tool_use(payload, t0)
                return json.dumps(out), meta
            # PostToolUse expects `{}` per hooks.md#L265
            return json.dumps({}), self._meta(event_hint, t0, fallback=False, reason="POST_TOOL_OBSERVED")
        except Exception as exc:
            fallback_out = {"decision": "allow"} if event_hint == "PreToolUse" else {}
            return json.dumps(fallback_out), self._meta(
                event_hint,
                t0,
                fallback=True,
                reason=f"EXCEPTION_FAIL_OPEN:{type(exc).__name__}",
            )

    def _on_pre_invocation(
        self,
        payload: dict[str, Any],
        fixed_decision: dict[str, Any] | None,
        t0: int,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        conv_id = str(payload.get("conversationId", "default"))
        st = self._state_by_conv.setdefault(conv_id, ConversationHookState())

        if not fixed_decision or not fixed_decision.get("gate_active") or not fixed_decision.get("top8"):
            st.gate_active = False
            st.last_selected_skills = ()
            st.last_shortlist_digest = _digest_shortlist({"decision": "ABSTAIN", "top8": [], "gate_active": False})
            return {}, self._meta("PreInvocation", t0, fallback=False, reason="ABSTAIN_NO_INJECTION")

        selected = tuple(s for s in fixed_decision.get("top8", []) if s in self.catalog)
        if not selected:
            st.gate_active = False
            st.last_selected_skills = ()
            return {}, self._meta("PreInvocation", t0, fallback=False, reason="NO_VALID_CATALOG_MATCH")

        digest = _digest_shortlist({"decision": "ROUTE", "top8": list(selected), "gate_active": True})
        st.gate_active = True
        st.last_selected_skills = selected

        # Delta-only injection: avoid re-injecting identical systemMessage inside the same conversation
        if st.last_shortlist_digest == digest:
            return {}, self._meta("PreInvocation", t0, fallback=False, reason="DEDUP_SKIP_INJECTION", selected=selected)

        st.last_shortlist_digest = digest
        directive = (
            f"[COMMANDMENT_SHORTLIST] Active skills for this request: {', '.join(selected)}. "
            "Prefer loading only shortlisted SKILL.md files and ignore unrelated skills."
        )
        out = {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": directive,
                        "metadata": {
                            "source": "commandment-p2-harness",
                            "shortlist": list(selected),
                            "mode": self.mode,
                        },
                    }
                }
            ]
        }
        return out, self._meta("PreInvocation", t0, fallback=False, reason="SHORTLIST_INJECTED", injected=True, selected=selected)

    def _on_pre_tool_use(self, payload: dict[str, Any], t0: int) -> tuple[dict[str, Any], dict[str, Any]]:
        conv_id = str(payload.get("conversationId", "default"))
        st = self._state_by_conv.get(conv_id, ConversationHookState())
        tool_call = payload.get("toolCall", {})
        if not isinstance(tool_call, dict):
            return {"decision": "allow"}, self._meta("PreToolUse", t0, fallback=True, reason="INVALID_TOOLCALL")

        tool_name = str(tool_call.get("name", ""))
        args = tool_call.get("args", {})
        if tool_name not in ("read_file", "view_file") or not isinstance(args, dict):
            return {"decision": "allow"}, self._meta("PreToolUse", t0, fallback=False, reason="NON_SKILL_TOOL_ALLOW")

        path_val = str(args.get("Path", args.get("AbsolutePath", "")))
        skill_id = extract_skill_id_from_path(path_val, self.catalog)
        if skill_id is None:
            return {"decision": "allow"}, self._meta("PreToolUse", t0, fallback=False, reason="NON_SKILL_FILE_ALLOW")

        bypass_detected = bool(st.gate_active and skill_id not in st.last_selected_skills)

        if self.mode == "MODE_B_PLUS_TOOL_GUARD" and bypass_detected:
            return {
                "decision": "deny",
                "reason": (
                    f"Commandment P2 guard blocked unselected skill '{skill_id}'. "
                    f"Active shortlist: {list(st.last_selected_skills)}."
                ),
            }, self._meta(
                "PreToolUse",
                t0,
                fallback=False,
                reason="UNSELECTED_SKILL_DENIED",
                read_skill=skill_id,
                decision="deny",
                bypass=True,
                selected=st.last_selected_skills,
            )

        return {"decision": "allow"}, self._meta(
            "PreToolUse",
            t0,
            fallback=False,
            reason="SKILL_READ_ALLOWED",
            read_skill=skill_id,
            decision="allow",
            bypass=bypass_detected,
            selected=st.last_selected_skills,
        )

    @staticmethod
    def _meta(
        hook_event: str,
        t0: int,
        *,
        fallback: bool,
        reason: str,
        injected: bool = False,
        selected: tuple[str, ...] = (),
        read_skill: str | None = None,
        decision: str | None = None,
        bypass: bool = False,
    ) -> dict[str, Any]:
        return {
            "hook_event": hook_event,
            "fallback_triggered": fallback,
            "reason": reason,
            "injected_system_message": injected,
            "skill_selected_ids": selected,
            "skill_read_observed_id": read_skill,
            "skill_read_decision": decision,
            "bypass_attempt_detected": bypass,
            # P0-R03 epistemic separation: a hook event alone never proves delivery or utilization
            "skill_exposed_state": "UNKNOWN_VIA_HOOK_ONLY",
            "instruction_delivery_proven": False,
            "utilization_proven": False,
            "elapsed_ms": round((time.perf_counter_ns() - t0) / 1_000_000.0, 4),
        }


def percentile_nearest_rank(samples_ms: list[float], pct: float) -> float:
    ordered = sorted(samples_ms)
    idx = max(0, min(len(ordered) - 1, math.ceil(pct * len(ordered)) - 1))
    return ordered[idx]
