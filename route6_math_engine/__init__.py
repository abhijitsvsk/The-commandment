"""
Route 6.1 Mathematical Engine Package
"""

from .math_engine import (
    log1p_neg,
    prob_to_intensity,
    intensity_to_prob,
    log_one_minus_exp_neg,
    one_over_expm1,
    exp_over_expm1_sq,
    solve_linear_system,
    compute_matrix_rank,
    compute_matrix_conditioning,
    NumericalTolerances,
    DEFAULT_FIELD_WEIGHTS,
    FIELD_WEIGHTS_VERSION,
    BackgroundModel,
    CardSmoother,
    PresenceModel,
    Optimizer,
    CandidateScorer,
    Route6MathEngine,
)

__all__ = [
    "log1p_neg",
    "prob_to_intensity",
    "intensity_to_prob",
    "log_one_minus_exp_neg",
    "one_over_expm1",
    "exp_over_expm1_sq",
    "solve_linear_system",
    "compute_matrix_rank",
    "compute_matrix_conditioning",
    "NumericalTolerances",
    "DEFAULT_FIELD_WEIGHTS",
    "FIELD_WEIGHTS_VERSION",
    "BackgroundModel",
    "CardSmoother",
    "PresenceModel",
    "Optimizer",
    "CandidateScorer",
    "Route6MathEngine",
]
