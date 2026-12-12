"""Selective prediction, risk-coverage, and contrastive gating reference.

Grounded in:
- Geifman & El-Yaniv (NeurIPS 2017): Selection with Guaranteed Risk (SGR) via exact
  Clopper-Pearson binomial tail bounds on validation samples.
- Geifman & El-Yaniv (ICML 2019): SelectiveNet risk-coverage trade-off & AURC.
- Contrastive negative-evidence modulation to suppress generic-vocabulary FPs.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence


def clopper_pearson_upper(errors: int, covered: int, delta: float = 0.05) -> float:
    """Exact finite-sample one-sided binomial upper confidence bound at level 1-delta.

    Finds the largest r in [0, 1] such that P(Binomial(covered, r) <= errors) >= delta
    using deterministic binary search (no scipy required).
    """
    if covered <= 0:
        return 1.0
    if errors >= covered:
        return 1.0
    if errors < 0 or not (0.0 < delta < 1.0):
        raise ValueError("Invalid errors or delta")

    def binom_cdf_le(k: int, n: int, p: float) -> float:
        if p <= 0.0:
            return 1.0
        if p >= 1.0:
            return 0.0 if k < n else 1.0
        total = 0.0
        log_p = math.log(p)
        log_q = math.log1p(-p)
        for j in range(k + 1):
            log_pmf = (
                math.lgamma(n + 1)
                - math.lgamma(j + 1)
                - math.lgamma(n - j + 1)
                + j * log_p
                + (n - j) * log_q
            )
            total += math.exp(log_pmf)
        return total

    lo = errors / covered
    hi = 1.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if binom_cdf_le(errors, covered, mid) > delta:
            lo = mid
        else:
            hi = mid
    return hi


@dataclass(frozen=True)
class GateInputs:
    rule_active: bool
    top1_meta_score: float
    top2_meta_score: float
    top1_full_score: float
    top2_full_score: float
    top1_meta_id: str | None
    top1_full_id: str | None
    specific_idf_sum: float
    matched_idf_sum: float


@dataclass(frozen=True)
class GateConfidenceResult:
    kappa: float
    activate: bool
    margin_meta: float
    margin_full: float
    specificity_ratio: float
    consensus: bool


def estimate_selective_confidence(
    inp: GateInputs,
    *,
    tau_kappa: float = 0.72,
    min_specificity: float = 0.50,
    tau_meta_ref: float = 9.0,
    tau_full_ref: float = 12.0,
) -> GateConfidenceResult:
    """Compute bounded deterministic selective confidence kappa(q) in [0, 1].

    Combines:
    1. Bounded channel evidence ratios (meta/9.0 and full/12.0 capped at 1.25).
    2. Winner separation margin against top-2 runner-up (damping ties/hub collisions).
    3. Token specificity ratio (IDF of non-generic tokens / total matched IDF),
       suppressing unanchored generic programming-vocabulary triggers (E-1 pattern).
    """
    margin_meta = max(0.0, inp.top1_meta_score - inp.top2_meta_score)
    margin_full = max(0.0, inp.top1_full_score - inp.top2_full_score)
    consensus = (
        inp.top1_meta_id is not None
        and inp.top1_meta_id == inp.top1_full_id
    )
    specificity = (
        min(1.0, max(0.0, inp.specific_idf_sum / inp.matched_idf_sum))
        if inp.matched_idf_sum > 0.0
        else 0.0
    )

    if inp.rule_active:
        return GateConfidenceResult(
            kappa=1.0,
            activate=True,
            margin_meta=margin_meta,
            margin_full=margin_full,
            specificity_ratio=1.0,
            consensus=consensus,
        )

    meta_ratio = min(1.25, inp.top1_meta_score / tau_meta_ref) if tau_meta_ref > 0 else 0.0
    full_ratio = min(1.25, inp.top1_full_score / tau_full_ref) if tau_full_ref > 0 else 0.0
    rel_margin = min(1.0, (margin_meta / max(inp.top1_meta_score, 1e-9)) * 2.0)

    raw_kappa = (
        0.48 * meta_ratio
        + 0.24 * full_ratio
        + 0.14 * rel_margin
        + 0.14 * (1.0 if consensus else 0.0)
    )
    # Contrastive penalty when matched vocabulary lacks non-generic anchors
    if specificity < min_specificity:
        raw_kappa *= specificity / max(min_specificity, 1e-9)

    kappa = max(0.0, min(1.0, raw_kappa))
    activate = kappa >= tau_kappa and specificity >= min_specificity
    return GateConfidenceResult(
        kappa=round(kappa, 6),
        activate=activate,
        margin_meta=round(margin_meta, 4),
        margin_full=round(margin_full, 4),
        specificity_ratio=round(specificity, 6),
        consensus=consensus,
    )


def risk_coverage_curve(
    samples: Sequence[tuple[float, int]],
) -> list[dict]:
    """Compute exact selective risk-coverage sweep sorted descending by kappa.

    Each sample is (kappa_score, is_error_if_activated in {0, 1}).
    Deterministic tie handling groups identical kappa scores together.
    """
    if not samples:
        return []
    n = len(samples)
    grouped: dict[float, list[int]] = {}
    for kappa, err in samples:
        grouped.setdefault(kappa, []).append(err)

    points: list[dict] = []
    cum_cov = 0
    cum_err = 0
    for tau in sorted(grouped.keys(), reverse=True):
        errs = grouped[tau]
        cum_cov += len(errs)
        cum_err += sum(errs)
        cov = cum_cov / n
        risk = cum_err / cum_cov
        points.append(
            {
                "threshold": tau,
                "covered": cum_cov,
                "errors": cum_err,
                "coverage": round(cov, 6),
                "selective_risk": round(risk, 6),
            }
        )
    return points


def select_guaranteed_threshold(
    validation_samples: Sequence[tuple[float, int]],
    *,
    target_risk: float = 0.05,
    delta: float = 0.05,
) -> float | None:
    """SGR-style threshold selection with Bonferroni adjustment across unique thresholds."""
    curve = risk_coverage_curve(validation_samples)
    if not curve:
        return None
    m_tests = len(curve)
    delta_adj = delta / m_tests
    feasible_tau: float | None = None
    for pt in curve:
        ucb = clopper_pearson_upper(pt["errors"], pt["covered"], delta=delta_adj)
        if ucb <= target_risk:
            feasible_tau = pt["threshold"]  # keep expanding to maximize coverage
    return feasible_tau
