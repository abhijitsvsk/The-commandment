"""Layer 4 — Execution & Orchestration: request binding, content verification, isolation, and receipts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import os
import time
from typing import Any

from .l1_infrastructure import CatalogSnapshot, safe_resolve_child
from .l3_intelligence import SkillRouterProtocol


@dataclass(frozen=True)
class RoutingRequest:
    request_id: str
    session_id: str
    query_text: str
    catalog_sha256: str
    timeout_ms: float = 50.0


@dataclass(frozen=True)
class RoutingDecision:
    request_id: str
    session_id: str
    decision: str  # "ROUTE" | "ABSTAIN"
    status: str  # "ROUTED" | "INTENTIONAL_ABSTAIN" | "UNKNOWN_CAPABILITY" | "ROUTING_FAILURE" | "DELIVERY_FAILURE" | "TIMEOUT_FAIL_OPEN"
    selected_skill_ids: tuple[str, ...]
    effective_score: float
    gate_active: bool
    adapter_kind: str
    is_historical_drr_b2a: bool
    reason: str
    capability_gap_certain: bool
    catalog_sha256: str
    latency_ms: float
    fallback_used: bool


@dataclass(frozen=True)
class DeliveryReceipt:
    request_id: str
    session_id: str
    delivered_skill_ids: tuple[str, ...]
    deduplicated_skill_ids: tuple[str, ...]
    instruction_payloads: tuple[dict[str, str], ...]
    combined_injection_text: str
    receipt_sha256: str
    status: str


@dataclass(frozen=True)
class DiagnosticEvent:
    timestamp_utc: str
    request_id: str
    session_id: str
    query_sha256: str
    catalog_sha256: str
    status: str
    adapter_kind: str
    latency_ms: float
    detail: str


class CommandmentOrchestrator:
    """Stateless L3 wrapper enforcing session isolation, integrity checks, deduplication, and fail-open timeouts."""

    def __init__(
        self,
        catalog: CatalogSnapshot,
        router: SkillRouterProtocol,
        *,
        dedup_within_session: bool = True,
    ) -> None:
        self.catalog = catalog
        self.router = router
        self.dedup_within_session = dedup_within_session
        # Session-isolated set of delivered (skill_id, content_sha256) pairs
        self._delivered_by_session: dict[str, set[tuple[str, str]]] = {}
        self.events: list[DiagnosticEvent] = []

    def _log_event(self, req: RoutingRequest, status: str, latency_ms: float, detail: str) -> None:
        q_hash = hashlib.sha256(req.query_text.encode("utf-8", errors="replace")).hexdigest().lower()
        self.events.append(
            DiagnosticEvent(
                timestamp_utc=datetime.now(timezone.utc).isoformat(),
                request_id=req.request_id,
                session_id=req.session_id,
                query_sha256=q_hash,
                catalog_sha256=req.catalog_sha256,
                status=status,
                adapter_kind=self.router.adapter_kind,
                latency_ms=round(latency_ms, 4),
                detail=detail,
            )
        )

    def _fail_open(
        self,
        req: RoutingRequest,
        *,
        status: str,
        reason: str,
        latency_ms: float,
        detail: str,
    ) -> tuple[RoutingDecision, DeliveryReceipt]:
        self._log_event(req, status, latency_ms, detail)
        dec = RoutingDecision(
            request_id=req.request_id,
            session_id=req.session_id,
            decision="ABSTAIN",
            status=status,
            selected_skill_ids=(),
            effective_score=0.0,
            gate_active=False,
            adapter_kind=self.router.adapter_kind,
            is_historical_drr_b2a=self.router.is_historical_drr_b2a,
            reason=reason,
            capability_gap_certain=False,
            catalog_sha256=self.catalog.catalog_sha256,
            latency_ms=round(latency_ms, 4),
            fallback_used=True,
        )
        rcpt = DeliveryReceipt(
            request_id=req.request_id,
            session_id=req.session_id,
            delivered_skill_ids=(),
            deduplicated_skill_ids=(),
            instruction_payloads=(),
            combined_injection_text="",
            receipt_sha256=hashlib.sha256(b"").hexdigest().lower(),
            status=status,
        )
        return dec, rcpt

    def orchestrate(
        self,
        req: RoutingRequest,
        *,
        simulated_delay_ms: float = 0.0,
    ) -> tuple[RoutingDecision, DeliveryReceipt]:
        t0 = time.perf_counter_ns()

        if not isinstance(req.session_id, str) or not req.session_id.strip():
            return self._fail_open(
                req,
                status="ROUTING_FAILURE",
                reason="INVALID_SESSION_ID",
                latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                detail="Missing non-empty session_id",
            )

        if req.catalog_sha256 != self.catalog.catalog_sha256:
            return self._fail_open(
                req,
                status="DELIVERY_FAILURE",
                reason="CATALOG_SNAPSHOT_MISMATCH",
                latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                detail=f"Request snapshot {req.catalog_sha256} != active {self.catalog.catalog_sha256}",
            )

        if req.timeout_ms <= 0:
            return self._fail_open(
                req,
                status="TIMEOUT_FAIL_OPEN",
                reason="TIMEOUT_BUDGET_EXHAUSTED",
                latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                detail="Non-positive timeout_ms budget",
            )

        if simulated_delay_ms > 0:
            time.sleep(simulated_delay_ms / 1000.0)

        try:
            outcome = self.router.evaluate(req.query_text)
        except Exception as exc:
            return self._fail_open(
                req,
                status="ROUTING_FAILURE",
                reason="ROUTER_EXCEPTION_FAIL_OPEN",
                latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                detail=f"Router failure: {type(exc).__name__}: {exc}",
            )

        elapsed_after_route = (time.perf_counter_ns() - t0) / 1_000_000.0
        if elapsed_after_route > req.timeout_ms:
            return self._fail_open(
                req,
                status="TIMEOUT_FAIL_OPEN",
                reason="TIMEOUT_BUDGET_EXCEEDED",
                latency_ms=elapsed_after_route,
                detail=f"Elapsed {elapsed_after_route:.3f}ms > {req.timeout_ms:.3f}ms",
            )

        if outcome.decision != "ROUTE" or not outcome.shortlist:
            dec = RoutingDecision(
                request_id=req.request_id,
                session_id=req.session_id,
                decision="ABSTAIN",
                status=outcome.status_kind,
                selected_skill_ids=(),
                effective_score=outcome.effective_score,
                gate_active=outcome.gate_active,
                adapter_kind=outcome.adapter_kind,
                is_historical_drr_b2a=outcome.is_historical_drr_b2a,
                reason=outcome.reason,
                capability_gap_certain=outcome.capability_gap_certain,
                catalog_sha256=self.catalog.catalog_sha256,
                latency_ms=round(elapsed_after_route, 4),
                fallback_used=False,
            )
            rcpt = DeliveryReceipt(
                request_id=req.request_id,
                session_id=req.session_id,
                delivered_skill_ids=(),
                deduplicated_skill_ids=(),
                instruction_payloads=(),
                combined_injection_text="",
                receipt_sha256=hashlib.sha256(b"").hexdigest().lower(),
                status=outcome.status_kind,
            )
            self._log_event(req, outcome.status_kind, elapsed_after_route, outcome.reason)
            return dec, rcpt

        session_seen = self._delivered_by_session.setdefault(req.session_id, set())
        unique_selected = tuple(dict.fromkeys(outcome.shortlist))
        delivered_ids: list[str] = []
        deduped_ids: list[str] = []
        payloads: list[dict[str, str]] = []
        blocks: list[str] = []

        for sid in unique_selected:
            entry = self.catalog.entries_by_id.get(sid)
            if entry is None:
                return self._fail_open(
                    req,
                    status="DELIVERY_FAILURE",
                    reason="SELECTED_SKILL_NOT_IN_SNAPSHOT",
                    latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                    detail=f"Selected ID {sid!r} missing from snapshot",
                )
            try:
                safe_path = safe_resolve_child(entry.resolved_path, entry.root_path)
                if not os.path.isfile(safe_path):
                    raise FileNotFoundError(f"Missing SKILL.md on disk: {safe_path}")
                with open(safe_path, "rb") as f:
                    raw_now = f.read()
                sha_now = hashlib.sha256(raw_now).hexdigest().lower()
                if sha_now != entry.content_sha256:
                    raise ValueError(f"SHA-256 drift for {sid}: expected {entry.content_sha256}, got {sha_now}")
                text_now = raw_now.decode("utf-8", errors="strict")
            except Exception as exc:
                return self._fail_open(
                    req,
                    status="DELIVERY_FAILURE",
                    reason="SKILL_CONTENT_RESOLUTION_FAILED",
                    latency_ms=(time.perf_counter_ns() - t0) / 1_000_000.0,
                    detail=f"Delivery resolution error for {sid}: {exc}",
                )

            key = (sid, sha_now)
            if self.dedup_within_session and key in session_seen:
                deduped_ids.append(sid)
                continue

            delivered_ids.append(sid)
            payloads.append({"canonical_id": sid, "content_sha256": sha_now, "instruction": text_now})
            blocks.append(f"[COMMANDMENT_SKILL:{sid} sha256={sha_now[:12]}]\n{text_now.strip()}")

        final_elapsed = (time.perf_counter_ns() - t0) / 1_000_000.0
        if final_elapsed > req.timeout_ms:
            return self._fail_open(
                req,
                status="TIMEOUT_FAIL_OPEN",
                reason="DELIVERY_TIMEOUT_EXCEEDED",
                latency_ms=final_elapsed,
                detail=f"Delivery exceeded budget: {final_elapsed:.3f}ms > {req.timeout_ms:.3f}ms",
            )

        for p in payloads:
            session_seen.add((p["canonical_id"], p["content_sha256"]))

        combined = "\n\n".join(blocks)
        receipt_sha = hashlib.sha256(combined.encode("utf-8")).hexdigest().lower()
        dec = RoutingDecision(
            request_id=req.request_id,
            session_id=req.session_id,
            decision="ROUTE",
            status="ROUTED",
            selected_skill_ids=unique_selected,
            effective_score=outcome.effective_score,
            gate_active=True,
            adapter_kind=outcome.adapter_kind,
            is_historical_drr_b2a=outcome.is_historical_drr_b2a,
            reason=outcome.reason,
            capability_gap_certain=False,
            catalog_sha256=self.catalog.catalog_sha256,
            latency_ms=round(final_elapsed, 4),
            fallback_used=False,
        )
        rcpt = DeliveryReceipt(
            request_id=req.request_id,
            session_id=req.session_id,
            delivered_skill_ids=tuple(delivered_ids),
            deduplicated_skill_ids=tuple(deduped_ids),
            instruction_payloads=tuple(payloads),
            combined_injection_text=combined,
            receipt_sha256=receipt_sha,
            status="DELIVERED" if delivered_ids else "DEDUP_SKIPPED",
        )
        self._log_event(req, "ROUTED", final_elapsed, f"selected={list(unique_selected)} delivered={delivered_ids}")
        return dec, rcpt
