"""Corrective activation contract & hypothesis separation reference (Revision 2, ERTR-F03).

Fixes ERTR-F03:
- Separates QueryLevelSignals from CandidateConditionedSignals explicitly.
- Fixes non-monotone contradiction (`kappa = 1.0, specificity = 0.49 => activate = False`)
  by defining `effective_confidence` (`0.0` whenever hard-excluded or specificity-ineligible)
  and quantizing to integer `effective_confidence_units` at SCALE=10_000 so calibration
  sweeps and runtime evaluation share the identical activation boundary:
      activate(q) <==> effective_confidence_units >= tau_units (for non-rule paths).
- Implements three non-equivalent architectural hypotheses:
  1. INCREMENTAL_RECOVERY (`H-ACT-1`): frozen OR recovery(q) on frozen-closed queries.
  2. VETO_FILTER (`H-ACT-2`): frozen AND veto_pass(q) on frozen-open queries.
  3. FULL_REPLACEMENT (`H-ACT-3`): replaces META/CONSENSUS with calibrated selective gate
     (still respecting hard provider exclusion & rule bypass).
"""

from __future__ import annotations

from dataclasses import dataclass


GATE_SCALE = 10_000


@dataclass(frozen=True)
class QueryLevelSignals:
    """Signals properties of the query & distribution across top candidates (no single candidate lock)."""

    hard_provider_excluded: bool
    rule_active: bool
    top1_top2_meta_margin: float
    top1_top2_full_margin: float


@dataclass(frozen=True)
class CandidateConditionedSignals:
    """Signals conditioned on a specific leading candidate skill pair (d_meta_1, d_full_1)."""

    top1_meta_id: str | None
    top1_full_id: str | None
    top1_meta_score: float
    top1_full_score: float
    specific_idf_sum: float
    matched_idf_sum: float


@dataclass(frozen=True)
class SelectiveGateDecisionRev2:
    activate: bool
    reason: str
    effective_confidence: float
    effective_confidence_units: int
    raw_unfiltered_score: float
    specificity_ratio: float
    eligible: bool
    consensus: bool


def evaluate_selective_gate_rev2(
    q_sig: QueryLevelSignals,
    c_sig: CandidateConditionedSignals,
    *,
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
    tau_meta_ref: float = 9.0,
    tau_full_ref: float = 12.0,
) -> SelectiveGateDecisionRev2:
    """Evaluate exact quantized monotone selective activation predicate."""
    tau_units = int(round(max(0.0, min(1.0, tau_kappa)) * GATE_SCALE))
    consensus = (
        c_sig.top1_meta_id is not None
        and c_sig.top1_meta_id == c_sig.top1_full_id
    )
    specificity = (
        min(1.0, max(0.0, c_sig.specific_idf_sum / c_sig.matched_idf_sum))
        if c_sig.matched_idf_sum > 0.0
        else 0.0
    )

    # 1. Hard provider exclusion overrides everything including rules and scores
    if q_sig.hard_provider_excluded:
        return SelectiveGateDecisionRev2(
            activate=False,
            reason="HARD_PROVIDER_EXCLUDED",
            effective_confidence=0.0,
            effective_confidence_units=0,
            raw_unfiltered_score=0.0,
            specificity_ratio=round(specificity, 6),
            eligible=False,
            consensus=consensus,
        )

    # 2. High-precision domain intent rules bypass non-rule score calibration
    if q_sig.rule_active:
        return SelectiveGateDecisionRev2(
            activate=True,
            reason="RULE",
            effective_confidence=1.0,
            effective_confidence_units=GATE_SCALE,
            raw_unfiltered_score=1.0,
            specificity_ratio=round(specificity, 6),
            eligible=True,
            consensus=consensus,
        )

    meta_ratio = min(1.25, max(0.0, c_sig.top1_meta_score) / tau_meta_ref) if tau_meta_ref > 0 else 0.0
    full_ratio = min(1.25, max(0.0, c_sig.top1_full_score) / tau_full_ref) if tau_full_ref > 0 else 0.0
    rel_margin = min(
        1.0,
        (max(0.0, q_sig.top1_top2_meta_margin) / max(c_sig.top1_meta_score, 1e-9)) * 2.0,
    )

    raw_score = (
        0.48 * meta_ratio
        + 0.24 * full_ratio
        + 0.14 * rel_margin
        + 0.14 * (1.0 if consensus else 0.0)
    )
    raw_clamped = max(0.0, min(1.0, raw_score))

    # 3. Candidate-eligibility check precedes monotone threshold comparison
    eligible = (c_sig.top1_meta_id is not None or c_sig.top1_full_id is not None) and (
        specificity + 1e-12 >= min_specificity
    )
    if not eligible:
        return SelectiveGateDecisionRev2(
            activate=False,
            reason="INELIGIBLE_LOW_SPECIFICITY",
            effective_confidence=0.0,
            effective_confidence_units=0,
            raw_unfiltered_score=round(raw_clamped, 6),
            specificity_ratio=round(specificity, 6),
            eligible=False,
            consensus=consensus,
        )

    eff_units = int(round(raw_clamped * GATE_SCALE))
    activate = eff_units >= tau_units
    return SelectiveGateDecisionRev2(
        activate=activate,
        reason="SELECTIVE_ACCEPT" if activate else "BELOW_THRESHOLD",
        effective_confidence=round(eff_units / GATE_SCALE, 6),
        effective_confidence_units=eff_units,
        raw_unfiltered_score=round(raw_clamped, 6),
        specificity_ratio=round(specificity, 6),
        eligible=True,
        consensus=consensus,
    )


def apply_activation_hypothesis(
    *,
    mode: str,
    frozen_gate_active: bool,
    q_sig: QueryLevelSignals,
    c_sig: CandidateConditionedSignals,
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
) -> SelectiveGateDecisionRev2:
    """Evaluate one of three non-equivalent activation integration architectures."""
    sel = evaluate_selective_gate_rev2(
        q_sig,
        c_sig,
        tau_kappa=tau_kappa,
        min_specificity=min_specificity,
    )
    if mode == "INCREMENTAL_RECOVERY":
        if q_sig.hard_provider_excluded:
            return sel
        if frozen_gate_active:
            return SelectiveGateDecisionRev2(
                activate=True,
                reason="FROZEN_PRESERVED",
                effective_confidence=1.0,
                effective_confidence_units=GATE_SCALE,
                raw_unfiltered_score=sel.raw_unfiltered_score,
                specificity_ratio=sel.specificity_ratio,
                eligible=True,
                consensus=sel.consensus,
            )
        return SelectiveGateDecisionRev2(
            activate=sel.activate,
            reason="RECOVERED" if sel.activate else sel.reason,
            effective_confidence=sel.effective_confidence,
            effective_confidence_units=sel.effective_confidence_units,
            raw_unfiltered_score=sel.raw_unfiltered_score,
            specificity_ratio=sel.specificity_ratio,
            eligible=sel.eligible,
            consensus=sel.consensus,
        )

    if mode == "VETO_FILTER":
        if not frozen_gate_active or q_sig.hard_provider_excluded:
            return SelectiveGateDecisionRev2(
                activate=False,
                reason="FROZEN_CLOSED_OR_EXCLUDED",
                effective_confidence=0.0,
                effective_confidence_units=0,
                raw_unfiltered_score=sel.raw_unfiltered_score,
                specificity_ratio=sel.specificity_ratio,
                eligible=sel.eligible,
                consensus=sel.consensus,
            )
        if q_sig.rule_active:
            return sel
        return SelectiveGateDecisionRev2(
            activate=sel.activate,
            reason="FROZEN_CONFIRMED" if sel.activate else f"VETOED:{sel.reason}",
            effective_confidence=sel.effective_confidence,
            effective_confidence_units=sel.effective_confidence_units,
            raw_unfiltered_score=sel.raw_unfiltered_score,
            specificity_ratio=sel.specificity_ratio,
            eligible=sel.eligible,
            consensus=sel.consensus,
        )

    if mode == "FULL_REPLACEMENT":
        return sel

    raise ValueError(f"Unknown hypothesis mode: {mode!r}")
