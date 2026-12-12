"""Corrective statistical calibration & estimator module (Revision 2, ERTR-F02).

Explicitly separates five non-interchangeable metrics and denominators:
1. Canonical Negative FPR over ALL negative prompts (neg_activated / N_neg).
2. Canonical Capability-Gap Injection Rate over ALL CapGap prompts (gap_activated / N_gap).
3. Selective Error Conditional on Acceptance over accepted prompts (errors_accepted / N_accepted).
4. Valid-Request Recovery Rate over valid prompts closed by the frozen baseline gate.
5. Incremental False Activation Rate over negative/capgap prompts closed by frozen gate.

Enforces statistical validity scope:
- Exact Clopper-Pearson UCB requires independent Bernoulli observations from a FIXED classifier.
- Never apply naive unit-level Clopper-Pearson across correlated scenario groups or pooled OOF
  CV predictions trained under varying parameters.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence


def clopper_pearson_bounds(errors: int, total: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided/one-sided Clopper-Pearson binomial bounds using log-PMF sum.

    Returns (lower_bound_alpha, upper_bound_alpha) where upper_bound_alpha satisfies:
        P(Binomial(total, upper) <= errors) = alpha  (one-sided 1 - alpha confidence upper bound).
    """
    if total <= 0:
        return (0.0, 1.0)
    if errors < 0 or errors > total:
        raise ValueError(f"errors={errors} must satisfy 0 <= errors <= total={total}")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must be in (0, 1)")

    def binom_cdf_le(k: int, n: int, p: float) -> float:
        if p <= 0.0:
            return 1.0
        if p >= 1.0:
            return 0.0 if k < n else 1.0
        log_p = math.log(p)
        log_q = math.log1p(-p)
        total_prob = 0.0
        for j in range(k + 1):
            lp = (
                math.lgamma(n + 1)
                - math.lgamma(j + 1)
                - math.lgamma(n - j + 1)
                + j * log_p
                + (n - j) * log_q
            )
            total_prob += math.exp(lp)
        return total_prob

    if errors == total:
        upper = 1.0
    else:
        lo, hi = errors / total, 1.0
        for _ in range(64):
            mid = 0.5 * (lo + hi)
            if binom_cdf_le(errors, total, mid) > alpha:
                lo = mid
            else:
                hi = mid
        upper = hi

    if errors == 0:
        lower = 0.0
    else:
        lo, hi = 0.0, errors / total
        for _ in range(64):
            mid = 0.5 * (lo + hi)
            # P(X >= errors) = 1 - P(X <= errors - 1)
            tail_ge = 1.0 - binom_cdf_le(errors - 1, total, mid)
            if tail_ge > alpha:
                hi = mid
            else:
                lo = mid
        lower = lo

    return round(lower, 8), round(upper, 8)


def clopper_pearson_upper(errors: int, total: int, alpha: float = 0.05) -> float:
    return clopper_pearson_bounds(errors, total, alpha=alpha)[1]


@dataclass(frozen=True)
class BinaryOutcomeRecord:
    """Single prompt outcome evaluated under a FIXED candidate and frozen baseline reference."""

    prompt_id: str
    stratum: str  # "NEGATIVE", "CAPABILITY_GAP", "REQUIRED"
    candidate_activated: bool
    frozen_activated: bool
    candidate_error_if_activated: bool  # True if FP on neg/gap, or wrong/incomplete on req


@dataclass(frozen=True)
class SeparatedCalibrationReport:
    negative_total: int
    negative_activations: int
    negative_fpr: float
    negative_cp_ucb_95_iid_only: float

    capgap_total: int
    capgap_activations: int
    capgap_rate: float
    capgap_cp_ucb_95_iid_only: float

    accepted_total: int
    accepted_errors: int
    selective_error_conditional: float | None

    valid_frozen_closed_total: int
    valid_recovered_clean: int
    valid_recovery_rate: float | None

    nonvalid_frozen_closed_total: int
    incremental_false_activations: int
    incremental_false_activation_rate: float | None

    vetoed_frozen_false_activations: int


def compute_separated_metrics(
    records: Sequence[BinaryOutcomeRecord],
    *,
    alpha: float = 0.05,
    assume_iid_fixed_classifier: bool = True,
) -> SeparatedCalibrationReport:
    """Compute all 5 separated statistical estimators without conflating denominators."""
    if not assume_iid_fixed_classifier:
        raise ValueError(
            "Ordinary Clopper-Pearson bounds require i.i.d. single-classifier observations; "
            "for clustered scenarios or CV folds use cluster-level units or held-out freeze."
        )

    negs = [r for r in records if r.stratum == "NEGATIVE"]
    gaps = [r for r in records if r.stratum == "CAPABILITY_GAP"]
    reqs = [r for r in records if r.stratum == "REQUIRED"]
    accepted = [r for r in records if r.candidate_activated]

    neg_act = sum(1 for r in negs if r.candidate_activated)
    gap_act = sum(1 for r in gaps if r.candidate_activated)
    acc_err = sum(1 for r in accepted if r.candidate_error_if_activated)

    req_closed = [r for r in reqs if not r.frozen_activated]
    req_rec = sum(
        1 for r in req_closed if r.candidate_activated and not r.candidate_error_if_activated
    )

    nonval_closed = [r for r in (negs + gaps) if not r.frozen_activated]
    inc_false = sum(1 for r in nonval_closed if r.candidate_activated)

    vetoed_fp = sum(
        1 for r in (negs + gaps) if r.frozen_activated and not r.candidate_activated
    )

    neg_fpr = (neg_act / len(negs)) if negs else 0.0
    gap_rate = (gap_act / len(gaps)) if gaps else 0.0
    sel_err = (acc_err / len(accepted)) if accepted else None
    rec_rate = (req_rec / len(req_closed)) if req_closed else None
    inc_rate = (inc_false / len(nonval_closed)) if nonval_closed else None

    return SeparatedCalibrationReport(
        negative_total=len(negs),
        negative_activations=neg_act,
        negative_fpr=round(neg_fpr, 6),
        negative_cp_ucb_95_iid_only=clopper_pearson_upper(neg_act, len(negs), alpha=alpha),
        capgap_total=len(gaps),
        capgap_activations=gap_act,
        capgap_rate=round(gap_rate, 6),
        capgap_cp_ucb_95_iid_only=clopper_pearson_upper(gap_act, len(gaps), alpha=alpha),
        accepted_total=len(accepted),
        accepted_errors=acc_err,
        selective_error_conditional=round(sel_err, 6) if sel_err is not None else None,
        valid_frozen_closed_total=len(req_closed),
        valid_recovered_clean=req_rec,
        valid_recovery_rate=round(rec_rate, 6) if rec_rate is not None else None,
        nonvalid_frozen_closed_total=len(nonval_closed),
        incremental_false_activations=inc_false,
        incremental_false_activation_rate=round(inc_rate, 6) if inc_rate is not None else None,
        vetoed_frozen_false_activations=vetoed_fp,
    )


def minimum_clean_sample_size(max_ucb: float, alpha: float = 0.05, errors: int = 0) -> int:
    """Smallest N such that clopper_pearson_upper(errors, N, alpha) <= max_ucb."""
    if not (0.0 < max_ucb < 1.0):
        raise ValueError("max_ucb must be in (0, 1)")
    n = max(1, errors + 1)
    while clopper_pearson_upper(errors, n, alpha=alpha) > max_ucb:
        n += 1
        if n > 100_000:
            raise RuntimeError("Exceeded max N=100000")
    return n
