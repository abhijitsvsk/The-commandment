"""Genuinely Candidate-Conditioned Selective Gate Closure (ERTR-R2-01).

Fixes ERTR-R2-01 in Rev2 `selective_gate_ref_rev2.py`:
- Retains the Rev2 query-level comparator (`evaluate_query_level_comparator`) as an explicit
  reference comparator so mixed-ID score splicing (`skill-meta-winner` + `skill-full-different`)
  remains directly comparable.
- Implements `evaluate_candidate_conditioned_gate_r2` which scores EACH canonical candidate
  skill `d` using STRICTLY evidence belonging to that same canonical `doc_id`:
    (meta(q, d), full(q, d), specific_idf(q, d), matched_idf(q, d))
  with per-candidate separation margins against runner-up `max_{d' != d} score(q, d')`.
- Preserves hard exclusions (`HARD_PROVIDER_EXCLUDED`) and separates INCREMENTAL_RECOVERY,
  VETO_FILTER, and FULL_REPLACEMENT cleanly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


GATE_SCALE = 10_000


@dataclass(frozen=True)
class QueryLevelContext:
    hard_provider_excluded: bool
    rule_active: bool


@dataclass(frozen=True)
class CandidateEvidenceRecord:
    """All evidence signals tied strictly to ONE canonical skill doc_id."""

    doc_id: str
    meta_score: float
    full_score: float
    specific_idf_sum: float
    matched_idf_sum: float


@dataclass(frozen=True)
class CandidateGateOutcome:
    activate: bool
    reason: str
    selected_candidate_id: str | None
    effective_confidence: float
    effective_confidence_units: int
    raw_unfiltered_score: float
    specificity_ratio: float
    eligible: bool
    both_channels_positive: bool


def evaluate_query_level_comparator(
    *,
    hard_provider_excluded: bool,
    rule_active: bool,
    top1_meta_id: str | None,
    top1_full_id: str | None,
    top1_meta_score: float,
    top2_meta_score: float,
    top1_full_score: float,
    specific_idf_sum: float,
    matched_idf_sum: float,
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
    tau_meta_ref: float = 9.0,
    tau_full_ref: float = 12.0,
) -> dict:
    """Preserved Rev2 query-level comparator demonstrating mixed-ID score splicing."""
    tau_units = int(round(max(0.0, min(1.0, tau_kappa)) * GATE_SCALE))
    consensus = top1_meta_id is not None and top1_meta_id == top1_full_id
    specificity = min(1.0, max(0.0, specific_idf_sum / matched_idf_sum)) if matched_idf_sum > 0 else 0.0
    if hard_provider_excluded:
        return {"activate": False, "effective_confidence_units": 0, "consensus": consensus}
    if rule_active:
        return {"activate": True, "effective_confidence_units": GATE_SCALE, "consensus": consensus}

    meta_ratio = min(1.25, max(0.0, top1_meta_score) / tau_meta_ref) if tau_meta_ref > 0 else 0.0
    full_ratio = min(1.25, max(0.0, top1_full_score) / tau_full_ref) if tau_full_ref > 0 else 0.0
    rel_margin = min(1.0, (max(0.0, top1_meta_score - top2_meta_score) / max(top1_meta_score, 1e-9)) * 2.0)
    raw = max(0.0, min(1.0, 0.48 * meta_ratio + 0.24 * full_ratio + 0.14 * rel_margin + 0.14 * (1.0 if consensus else 0.0)))
    eligible = (top1_meta_id is not None or top1_full_id is not None) and (specificity + 1e-12 >= min_specificity)
    eff_units = int(round(raw * GATE_SCALE)) if eligible else 0
    return {
        "activate": eligible and eff_units >= tau_units,
        "effective_confidence_units": eff_units,
        "consensus": consensus,
    }


def evaluate_candidate_conditioned_gate_r2(
    q_ctx: QueryLevelContext,
    candidates: Sequence[CandidateEvidenceRecord],
    *,
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
    tau_meta_ref: float = 9.0,
    tau_full_ref: float = 12.0,
) -> CandidateGateOutcome:
    """Score each candidate using strictly same-ID evidence, choosing max eligible candidate."""
    if not (0.0 <= tau_kappa <= 1.0):
        raise ValueError("tau_kappa must be in [0, 1]")
    tau_units = int(round(tau_kappa * GATE_SCALE))

    if q_ctx.hard_provider_excluded:
        return CandidateGateOutcome(
            activate=False,
            reason="HARD_PROVIDER_EXCLUDED",
            selected_candidate_id=None,
            effective_confidence=0.0,
            effective_confidence_units=0,
            raw_unfiltered_score=0.0,
            specificity_ratio=0.0,
            eligible=False,
            both_channels_positive=False,
        )

    if q_ctx.rule_active:
        return CandidateGateOutcome(
            activate=True,
            reason="RULE",
            selected_candidate_id=candidates[0].doc_id if candidates else None,
            effective_confidence=1.0,
            effective_confidence_units=GATE_SCALE,
            raw_unfiltered_score=1.0,
            specificity_ratio=1.0,
            eligible=True,
            both_channels_positive=True,
        )

    if not candidates:
        return CandidateGateOutcome(
            activate=False,
            reason="NO_CANDIDATES",
            selected_candidate_id=None,
            effective_confidence=0.0,
            effective_confidence_units=0,
            raw_unfiltered_score=0.0,
            specificity_ratio=0.0,
            eligible=False,
            both_channels_positive=False,
        )

    # Validate unique canonical candidate IDs (zero cross-ID contamination)
    seen: set[str] = set()
    for c in candidates:
        if not c.doc_id or c.doc_id in seen:
            raise ValueError(f"Duplicate or empty canonical candidate doc_id: {c.doc_id!r}")
        seen.add(c.doc_id)

    sorted_cands = sorted(candidates, key=lambda c: c.doc_id)
    evaluated: list[tuple[CandidateEvidenceRecord, int, float, float, bool, bool]] = []

    for c in sorted_cands:
        # Runner-up competitors EXCLUDING candidate c itself
        other_metas = [o.meta_score for o in sorted_cands if o.doc_id != c.doc_id]
        best_other_meta = max(other_metas, default=0.0)
        cand_meta_margin = max(0.0, c.meta_score - best_other_meta)

        specificity = (
            min(1.0, max(0.0, c.specific_idf_sum / c.matched_idf_sum))
            if c.matched_idf_sum > 0.0
            else 0.0
        )
        both_pos = c.meta_score > 0.0 and c.full_score > 0.0
        meta_ratio = min(1.25, max(0.0, c.meta_score) / tau_meta_ref) if tau_meta_ref > 0 else 0.0
        full_ratio = min(1.25, max(0.0, c.full_score) / tau_full_ref) if tau_full_ref > 0 else 0.0
        rel_margin = min(1.0, (cand_meta_margin / max(c.meta_score, 1e-9)) * 2.0)

        # Notice: cross-channel bonus requires candidate c itself to align strongly on BOTH channels!
        aligned_agreement = 1.0 if (c.meta_score >= 6.0 and c.full_score >= 6.0) else 0.0
        raw_sc = max(
            0.0,
            min(1.0, 0.48 * meta_ratio + 0.24 * full_ratio + 0.14 * rel_margin + 0.14 * aligned_agreement),
        )
        eligible = (specificity + 1e-12 >= min_specificity) and (c.meta_score > 0.0 or c.full_score > 0.0)
        eff_units = int(round(raw_sc * GATE_SCALE)) if eligible else 0
        evaluated.append((c, eff_units, raw_sc, specificity, eligible, both_pos))

    # Deterministic selection of best candidate (eligible-first, -eff_units, -meta_score, doc_id)
    best_c, best_units, best_raw, best_spec, best_elig, best_both = sorted(
        evaluated,
        key=lambda item: (not item[4], -item[1], -item[0].meta_score, item[0].doc_id),
    )[0]

    activate = best_elig and (best_units >= tau_units)
    reason = "SELECTIVE_ACCEPT" if activate else ("INELIGIBLE_LOW_SPECIFICITY" if not best_elig else "BELOW_THRESHOLD")
    return CandidateGateOutcome(
        activate=activate,
        reason=reason,
        selected_candidate_id=best_c.doc_id,
        effective_confidence=round(best_units / GATE_SCALE, 6),
        effective_confidence_units=best_units,
        raw_unfiltered_score=round(best_raw, 6),
        specificity_ratio=round(best_spec, 6),
        eligible=best_elig,
        both_channels_positive=best_both,
    )


def apply_candidate_activation_hypothesis_r2(
    *,
    mode: str,
    frozen_gate_active: bool,
    q_ctx: QueryLevelContext,
    candidates: Sequence[CandidateEvidenceRecord],
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
) -> CandidateGateOutcome:
    """Explicitly separate INCREMENTAL_RECOVERY, VETO_FILTER, and FULL_REPLACEMENT."""
    sel = evaluate_candidate_conditioned_gate_r2(
        q_ctx, candidates, tau_kappa=tau_kappa, min_specificity=min_specificity
    )
    if mode == "INCREMENTAL_RECOVERY":
        if q_ctx.hard_provider_excluded:
            return sel
        if frozen_gate_active:
            return CandidateGateOutcome(
                activate=True,
                reason="FROZEN_PRESERVED",
                selected_candidate_id=sel.selected_candidate_id,
                effective_confidence=1.0,
                effective_confidence_units=GATE_SCALE,
                raw_unfiltered_score=sel.raw_unfiltered_score,
                specificity_ratio=sel.specificity_ratio,
                eligible=True,
                both_channels_positive=sel.both_channels_positive,
            )
        return CandidateGateOutcome(
            activate=sel.activate,
            reason="RECOVERED" if sel.activate else sel.reason,
            selected_candidate_id=sel.selected_candidate_id,
            effective_confidence=sel.effective_confidence,
            effective_confidence_units=sel.effective_confidence_units,
            raw_unfiltered_score=sel.raw_unfiltered_score,
            specificity_ratio=sel.specificity_ratio,
            eligible=sel.eligible,
            both_channels_positive=sel.both_channels_positive,
        )

    if mode == "VETO_FILTER":
        if not frozen_gate_active or q_ctx.hard_provider_excluded:
            return CandidateGateOutcome(
                activate=False,
                reason="FROZEN_CLOSED_OR_EXCLUDED",
                selected_candidate_id=sel.selected_candidate_id,
                effective_confidence=0.0,
                effective_confidence_units=0,
                raw_unfiltered_score=sel.raw_unfiltered_score,
                specificity_ratio=sel.specificity_ratio,
                eligible=sel.eligible,
                both_channels_positive=sel.both_channels_positive,
            )
        if q_ctx.rule_active:
            return sel
        return CandidateGateOutcome(
            activate=sel.activate,
            reason="FROZEN_CONFIRMED" if sel.activate else f"VETOED:{sel.reason}",
            selected_candidate_id=sel.selected_candidate_id,
            effective_confidence=sel.effective_confidence,
            effective_confidence_units=sel.effective_confidence_units,
            raw_unfiltered_score=sel.raw_unfiltered_score,
            specificity_ratio=sel.specificity_ratio,
            eligible=sel.eligible,
            both_channels_positive=sel.both_channels_positive,
        )

    if mode == "FULL_REPLACEMENT":
        return sel

    raise ValueError(f"Unknown hypothesis mode: {mode!r}")
