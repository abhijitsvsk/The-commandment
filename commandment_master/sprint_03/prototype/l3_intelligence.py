"""Layer 3 — Skill Intelligence: DRR B2-A compatibility check & synthetic adapter.

Strictly preserves untouched `drr_router.py`, `drr_gate.py`, `drr_fusion.py`, Router v4,
and Frozen Router v5. Because `TheCommandmentDRRRouter` / `ImmutableGateEngine` hardcodes
97 profiles, 95 canonical v4 metadata records, and pinned production file SHA-256 digests
(`drr_gate.py` L224-250), small synthetic catalogs are incompatible directly with
`ImmutableGateEngine`. We report that exact incompatibility explicitly and provide
`SyntheticDRRB2AAdapter` reusing untouched `tokenize`, rule detectors, and `score_aware_fusion`
from `drr_gate` / `drr_fusion` without misrepresenting it as historical DRR B2-A.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Protocol

from .l1_infrastructure import CatalogSnapshot
from .l2_knowledge import KnowledgeIndex


_REPO_ROOT = Path(__file__).resolve().parents[3]
_DRR_DIR = _REPO_ROOT / "commandment_phase2" / "track_b_drr"
if str(_DRR_DIR) not in sys.path:
    sys.path.insert(0, str(_DRR_DIR))

from drr_fusion import score_aware_fusion  # noqa: E402
from drr_gate import GSD_SKILLS, ImmutableGateEngine  # noqa: E402
from drr_router import TheCommandmentDRRRouter  # noqa: E402


@dataclass(frozen=True)
class DRRCompatibilityReport:
    compatible_with_historical_b2a: bool
    catalog_skill_count: int
    required_historical_profile_count: int
    required_historical_meta_count: int
    incompatibility_reasons: tuple[str, ...]
    recommended_adapter: str


@dataclass(frozen=True)
class IntelligenceOutcome:
    decision: str  # "ROUTE" | "ABSTAIN"
    status_kind: str  # "ROUTED" | "INTENTIONAL_ABSTAIN" | "UNKNOWN_CAPABILITY"
    shortlist: tuple[str, ...]
    effective_score: float
    gate_active: bool
    reason: str
    adapter_kind: str
    is_historical_drr_b2a: bool
    capability_gap_certain: bool
    diagnostics: dict[str, object]


class SkillRouterProtocol(Protocol):
    adapter_kind: str
    is_historical_drr_b2a: bool

    def evaluate(self, query_text: str) -> IntelligenceOutcome: ...


def check_drr_b2a_compatibility(catalog: CatalogSnapshot) -> DRRCompatibilityReport:
    """Determine whether untouched TheCommandmentDRRRouter('B2-A') can run directly on `catalog`."""
    reasons: list[str] = []
    if len(catalog.ordered_ids) != 95:
        reasons.append(
            f"drr_gate.ImmutableGateEngine (L242-243) requires exactly 95 canonical skills; catalog has {len(catalog.ordered_ids)}."
        )
    reasons.append(
        "drr_gate.ImmutableGateEngine (L224-241) pins profiles.json (97 rows) and skill_metadata_router_v4.json SHA-256 digests."
    )
    reasons.append(
        "BM25 IDF scales as ln(1 + (N - df + 0.5)/(df + 0.5)), so thresholds (9.0, 6.0, 12.0) calibrated at N=95 behave differently on tiny catalogs."
    )
    return DRRCompatibilityReport(
        compatible_with_historical_b2a=False if len(catalog.ordered_ids) != 95 else False,
        catalog_skill_count=len(catalog.ordered_ids),
        required_historical_profile_count=97,
        required_historical_meta_count=95,
        incompatibility_reasons=tuple(reasons),
        recommended_adapter="SyntheticDRRB2AAdapter",
    )


class SyntheticDRRB2AAdapter:
    """Explicitly labeled synthetic routing adapter compatible with small managed catalogs.

    Reuses untouched `drr_gate.ImmutableGateEngine.check_external_provider_suppression`,
    `drr_gate.ImmutableGateEngine.detect_intent_rules`, `drr_gate.tokenize`, and
    `drr_fusion.score_aware_fusion` while clearly declaring `is_historical_drr_b2a = False`.
    """

    adapter_kind = "SYNTHETIC_B2A_COMPAT_ADAPTER"
    is_historical_drr_b2a = False

    def __init__(
        self,
        index: KnowledgeIndex,
        *,
        tau_meta: float = 9.0,
        consensus_meta_min: float = 6.0,
        full_consensus_min: float = 12.0,
    ) -> None:
        self.index = index
        self.tau_meta = float(tau_meta)
        self.consensus_meta_min = float(consensus_meta_min)
        self.full_consensus_min = float(full_consensus_min)

    def evaluate(self, query_text: str) -> IntelligenceOutcome:
        if not isinstance(query_text, str) or not query_text.strip():
            return IntelligenceOutcome(
                decision="ABSTAIN",
                status_kind="INTENTIONAL_ABSTAIN",
                shortlist=(),
                effective_score=0.0,
                gate_active=False,
                reason="EMPTY_OR_INVALID_QUERY",
                adapter_kind=self.adapter_kind,
                is_historical_drr_b2a=self.is_historical_drr_b2a,
                capability_gap_certain=False,
                diagnostics={"catalog_sha256": self.index.catalog_sha256},
            )

        if not self.index.ordered_ids:
            return IntelligenceOutcome(
                decision="ABSTAIN",
                status_kind="UNKNOWN_CAPABILITY",
                shortlist=(),
                effective_score=0.0,
                gate_active=False,
                reason="EMPTY_MANAGED_CATALOG",
                adapter_kind=self.adapter_kind,
                is_historical_drr_b2a=self.is_historical_drr_b2a,
                capability_gap_certain=False,
                diagnostics={"catalog_sha256": self.index.catalog_sha256},
            )

        from drr_gate import GCP_SKILLS, tokenize

        text_lower = query_text.lower()
        q_tok = tokenize(query_text)
        suppress_gcp = ImmutableGateEngine.check_external_provider_suppression(text_lower)
        raw_intent_skills = ImmutableGateEngine.detect_intent_rules(text_lower)
        # Keep only rules matching IDs present in this managed synthetic catalog
        intent_skills = tuple(sid for sid in raw_intent_skills if sid in self.index.skill_ids)
        non_gcp_rules = [s for s in intent_skills if s not in GCP_SKILLS]

        if suppress_gcp and not non_gcp_rules:
            return IntelligenceOutcome(
                decision="ABSTAIN",
                status_kind="INTENTIONAL_ABSTAIN",
                shortlist=(),
                effective_score=0.0,
                gate_active=False,
                reason="EXTERNAL_PROVIDER_UNSUPPORTED",
                adapter_kind=self.adapter_kind,
                is_historical_drr_b2a=self.is_historical_drr_b2a,
                capability_gap_certain=False,
                diagnostics={
                    "suppress_gcp": suppress_gcp,
                    "raw_rule_hits": raw_intent_skills,
                    "matched_catalog_rules": intent_skills,
                },
            )

        res_m = self.index.engine_meta.score_query(q_tok)
        res_f = self.index.engine_full.score_query(q_tok)
        top_m_sc = res_m[0]["score"] if res_m else 0.0
        top_f_sc = res_f[0]["score"] if res_f else 0.0
        top1_m = res_m[0]["doc_id"] if res_m else None
        top1_f = res_f[0]["doc_id"] if res_f else None

        is_embedded_non_js = (
            any(w in text_lower for w in ["embedded", "firmware", "cortex", "microcontroller", "micro-controller"])
            and not any(w in text_lower for w in ["javascript", "node", "v8", "browser"])
        )
        has_gsd_intent = any(
            k in text_lower
            for k in ["gsd", "milestone", "roadmap", "task wave", "task waves", "execution plan", "plan-phase", "execute-phase"]
        )

        rule_active = len(intent_skills) > 0
        meta_active = top_m_sc >= self.tau_meta
        consensus_active = (
            (top1_m is not None)
            and (top1_m == top1_f)
            and (top_m_sc >= self.consensus_meta_min)
            and (top_f_sc >= self.full_consensus_min)
        )

        if is_embedded_non_js and top1_m == "memory-leak-debugging":
            meta_active = False
            consensus_active = False
        if not has_gsd_intent and top1_m in GSD_SKILLS:
            meta_active = False
            consensus_active = False

        gate_active = rule_active or meta_active or consensus_active
        if not gate_active:
            status_kind = "INTENTIONAL_ABSTAIN" if (top_m_sc == 0.0 and top_f_sc == 0.0) else "UNKNOWN_CAPABILITY"
            return IntelligenceOutcome(
                decision="ABSTAIN",
                status_kind=status_kind,
                shortlist=(),
                effective_score=float(top_m_sc),
                gate_active=False,
                reason="GATE_CLOSED",
                adapter_kind=self.adapter_kind,
                is_historical_drr_b2a=self.is_historical_drr_b2a,
                # Do NOT infer capability-gap certainty from an empty shortlist / closed lexical gate
                capability_gap_certain=False,
                diagnostics={
                    "top_m_sc": top_m_sc,
                    "top_f_sc": top_f_sc,
                    "top1_m": top1_m,
                    "top1_f": top1_f,
                },
            )

        res_n = self.index.engine_name.score_query(q_tok)
        top8, f_diag = score_aware_fusion(
            res_m,
            res_f,
            res_n,
            intent_skills=intent_skills,
            valid_skill_ids=self.index.skill_ids,
            has_gsd_intent=has_gsd_intent,
            is_embedded_non_js=is_embedded_non_js,
            suppress_gcp=suppress_gcp,
            collect_diagnostics=True,
        )
        if not top8:
            return IntelligenceOutcome(
                decision="ABSTAIN",
                status_kind="UNKNOWN_CAPABILITY",
                shortlist=(),
                effective_score=float(top_m_sc),
                gate_active=True,
                reason="ALL_CANDIDATES_SUPPRESSED",
                adapter_kind=self.adapter_kind,
                is_historical_drr_b2a=self.is_historical_drr_b2a,
                capability_gap_certain=False,
                diagnostics={"fusion": f_diag},
            )

        gate_reason = "RULE" if rule_active else ("CONSENSUS" if consensus_active else "META")
        eff = max(top_m_sc, 15.0 if rule_active else top_f_sc)
        return IntelligenceOutcome(
            decision="ROUTE",
            status_kind="ROUTED",
            shortlist=tuple(top8),
            effective_score=float(eff),
            gate_active=True,
            reason=gate_reason,
            adapter_kind=self.adapter_kind,
            is_historical_drr_b2a=self.is_historical_drr_b2a,
            capability_gap_certain=False,
            diagnostics={
                "rule_active": rule_active,
                "meta_active": meta_active,
                "consensus_active": consensus_active,
                "fusion": f_diag,
            },
        )


class CanonicalDRRB2APassThrough:
    """Read-only compatibility wrapper around unmodified `TheCommandmentDRRRouter('B2-A')`.

    Intended strictly when a caller explicitly operates on the pinned historical 95/97
    production catalog; does NOT alter DRR or evaluate restricted corpora.
    """

    adapter_kind = "CANONICAL_DRR_B2A_PASSTHROUGH"
    is_historical_drr_b2a = True

    def __init__(self, config_path: str | None = None) -> None:
        self._router = TheCommandmentDRRRouter("B2-A", config_path=config_path)

    def evaluate(self, query_text: str) -> IntelligenceOutcome:
        out, diag = self._router.route_with_diagnostics(query_text)
        shortlist = tuple(out.get("top8", []))
        decision = str(out["decision"])
        reason = str(out["reason"])
        status_kind = (
            "ROUTED"
            if decision == "ROUTE"
            else ("UNKNOWN_CAPABILITY" if reason == "ALL_CANDIDATES_SUPPRESSED" else "INTENTIONAL_ABSTAIN")
        )
        return IntelligenceOutcome(
            decision=decision,
            status_kind=status_kind,
            shortlist=shortlist,
            effective_score=float(out["effective_score"]),
            gate_active=bool(out["gate_active"]),
            reason=reason,
            adapter_kind=self.adapter_kind,
            is_historical_drr_b2a=True,
            capability_gap_certain=False,
            diagnostics=diag,
        )
