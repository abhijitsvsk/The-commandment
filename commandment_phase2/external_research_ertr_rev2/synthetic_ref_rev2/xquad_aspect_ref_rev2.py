"""Corrective submodular xQuAD & coverage selectors (Revision 2, ERTR-F04 & ERTR-F05).

Fixes ERTR-F04 and ERTR-F05:
- Raises ValueError on invalid inputs or duplicate candidate doc_ids.
- Raises InfeasibleSelectionError if mandatory `locked_ids` exceed `max_k` or `max_tokens`.
- Enforces `max_tokens` strictly across EVERY path: including candidate #1 and `n_aspects == 0`.
- Implements full rule-lock initialization (`S_0`):
  - Places locked candidates in initial selected set deterministically `(-base_rel, doc_id)`,
  - Updates residual uncovered aspect mass `uncovered[i] *= (1 - P(d|a_i))` BEFORE greedy steps,
  - Accounts for locked token_cost and shortlist cardinality,
  - Prevents duplicates cleanly.
- Includes explicit `coverage_objective_select_rev2` for matched ERTR-F07 comparisons.
- Documents exact submodular guarantees vs knapsack (`max_tokens`) non-optimality.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


class InfeasibleSelectionError(ValueError):
    """Raised when mandatory rule locks violate max_k or max_tokens cardinality/budget."""


@dataclass(frozen=True)
class SelectionCandidateRev2:
    doc_id: str
    base_rel: float  # in [0, 1]
    aspect_probs: tuple[float, ...]  # each in [0, 1]
    token_cost: int


def _validate_candidates_and_locks(
    candidates: Sequence[SelectionCandidateRev2],
    locked_ids: Sequence[str],
    max_k: int,
    max_tokens: int | None,
) -> tuple[dict[str, SelectionCandidateRev2], tuple[SelectionCandidateRev2, ...], int]:
    if max_k < 0:
        raise ValueError(f"max_k must be >= 0, got {max_k}")
    if max_tokens is not None and max_tokens < 0:
        raise ValueError(f"max_tokens must be >= 0, got {max_tokens}")
    if not candidates:
        if locked_ids:
            raise InfeasibleSelectionError("locked_ids provided on empty candidate pool")
        return {}, (), 0

    n_aspects = len(candidates[0].aspect_probs)
    by_id: dict[str, SelectionCandidateRev2] = {}
    for c in candidates:
        if c.doc_id in by_id:
            raise ValueError(f"Duplicate candidate doc_id: {c.doc_id!r}")
        if c.token_cost < 0:
            raise ValueError(f"Negative token_cost for {c.doc_id!r}: {c.token_cost}")
        if len(c.aspect_probs) != n_aspects:
            raise ValueError("All candidates must have identical aspect_probs length")
        if not (0.0 <= c.base_rel <= 1.0) or any(not (0.0 <= p <= 1.0) for p in c.aspect_probs):
            raise ValueError(f"Probabilities out of [0, 1] for {c.doc_id!r}")
        by_id[c.doc_id] = c

    unique_locks: list[SelectionCandidateRev2] = []
    seen_lock: set[str] = set()
    for lid in locked_ids:
        if lid not in by_id:
            raise InfeasibleSelectionError(f"Mandatory locked_id missing from candidates: {lid!r}")
        if lid not in seen_lock:
            seen_lock.add(lid)
            unique_locks.append(by_id[lid])

    unique_locks.sort(key=lambda c: (-c.base_rel, c.doc_id))
    if len(unique_locks) > max_k:
        raise InfeasibleSelectionError(
            f"Mandatory locks ({len(unique_locks)}) exceed max_k ({max_k})"
        )
    lock_tokens = sum(c.token_cost for c in unique_locks)
    if max_tokens is not None and lock_tokens > max_tokens:
        raise InfeasibleSelectionError(
            f"Mandatory locks token_cost ({lock_tokens}) exceed max_tokens ({max_tokens})"
        )
    return by_id, tuple(unique_locks), n_aspects


def xquad_select_shortlist_rev2(
    candidates: Sequence[SelectionCandidateRev2],
    aspect_weights: Sequence[float] | None = None,
    *,
    locked_ids: Sequence[str] = (),
    lam: float = 0.55,
    max_k: int = 8,
    min_gain: float = 0.0,
    max_tokens: int | None = None,
) -> list[tuple[str, float]]:
    """Deterministic xQuAD greedy subset selection with strict budgets and rule locks.

    Submodular Note:
    For fixed cardinality `max_k` (with `max_tokens=None` and `min_gain=0.0`), the residual
    set function over remaining `max_k - |S_0|` slots after locking `S_0` is monotone
    submodular, retaining Nemhauser-Wolsey `(1 - 1/e)` optimality relative to `S_0`.
    With heterogeneous `max_tokens` knapsack constraints, unweighted greedy selection DOES NOT
    preserve `(1 - 1/e)` worst-case guarantees.
    """
    if not (0.0 <= lam <= 1.0):
        raise ValueError("lam must be in [0, 1]")
    by_id, locked_cands, n_aspects = _validate_candidates_and_locks(
        candidates, locked_ids, max_k, max_tokens
    )
    if not by_id or max_k == 0:
        return []

    if n_aspects == 0:
        selected: list[tuple[str, float]] = []
        used_tokens = 0
        seen: set[str] = set()
        for lc in locked_cands:
            selected.append((lc.doc_id, round(lc.base_rel, 6)))
            used_tokens += lc.token_cost
            seen.add(lc.doc_id)

        remaining = sorted(
            (c for c in by_id.values() if c.doc_id not in seen),
            key=lambda c: (-c.base_rel, c.doc_id),
        )
        for cand in remaining:
            if len(selected) >= max_k:
                break
            if max_tokens is not None and (used_tokens + cand.token_cost > max_tokens):
                continue
            sc = (1.0 - lam) * cand.base_rel
            if sc < min_gain:
                break
            selected.append((cand.doc_id, round(sc, 6)))
            used_tokens += cand.token_cost
        return selected

    if aspect_weights is None:
        w_asp = [1.0 / n_aspects] * n_aspects
    else:
        if len(aspect_weights) != n_aspects:
            raise ValueError("aspect_weights length mismatch")
        total_w = sum(aspect_weights)
        w_asp = [float(w) / total_w for w in aspect_weights] if total_w > 0 else [1.0 / n_aspects] * n_aspects

    selected = []
    uncovered = [1.0] * n_aspects
    used_tokens = 0
    seen_ids: set[str] = set()

    for lc in locked_cands:
        div_gain = sum(w_asp[i] * lc.aspect_probs[i] * uncovered[i] for i in range(n_aspects))
        sc = (1.0 - lam) * lc.base_rel + lam * div_gain
        selected.append((lc.doc_id, round(sc, 6)))
        used_tokens += lc.token_cost
        seen_ids.add(lc.doc_id)
        for i in range(n_aspects):
            uncovered[i] *= (1.0 - lc.aspect_probs[i])

    remaining = sorted(
        (c for c in by_id.values() if c.doc_id not in seen_ids),
        key=lambda c: c.doc_id,
    )

    while remaining and len(selected) < max_k:
        best_cand: SelectionCandidateRev2 | None = None
        best_score = -1.0
        for cand in remaining:
            if max_tokens is not None and (used_tokens + cand.token_cost > max_tokens):
                continue
            div_gain = sum(w_asp[i] * cand.aspect_probs[i] * uncovered[i] for i in range(n_aspects))
            sc = (1.0 - lam) * cand.base_rel + lam * div_gain
            if best_cand is None or sc > best_score + 1e-12 or (
                abs(sc - best_score) <= 1e-12 and cand.doc_id < best_cand.doc_id
            ):
                best_score = sc
                best_cand = cand

        if best_cand is None or best_score < min_gain:
            break

        selected.append((best_cand.doc_id, round(best_score, 6)))
        used_tokens += best_cand.token_cost
        for i in range(n_aspects):
            uncovered[i] *= (1.0 - best_cand.aspect_probs[i])
        remaining.remove(best_cand)

    return selected


def coverage_objective_select_rev2(
    candidates: Sequence[SelectionCandidateRev2],
    aspect_weights: Sequence[float] | None = None,
    *,
    locked_ids: Sequence[str] = (),
    lam: float = 0.9999,
    max_k: int = 8,
    max_tokens: int | None = None,
) -> list[tuple[str, float]]:
    """Pure deterministic aspect-coverage objective (99.99% coverage + 0.01% base tie-break)."""
    return xquad_select_shortlist_rev2(
        candidates,
        aspect_weights,
        locked_ids=locked_ids,
        lam=lam,
        max_k=max_k,
        min_gain=0.0,
        max_tokens=max_tokens,
    )


def evaluate_set_coverage_objective(
    selected_ids: Sequence[str],
    candidates: Sequence[SelectionCandidateRev2],
    aspect_weights: Sequence[float] | None = None,
    *,
    lam: float = 0.55,
) -> float:
    """Compute exact joint value f(S) for comparator benchmarking."""
    if not candidates:
        return 0.0
    by_id = {c.doc_id: c for c in candidates}
    n_aspects = len(candidates[0].aspect_probs)
    if n_aspects == 0:
        return round((1.0 - lam) * sum(by_id[sid].base_rel for sid in selected_ids), 6)
    w_asp = (
        [1.0 / n_aspects] * n_aspects
        if aspect_weights is None
        else [w / (sum(aspect_weights) or 1.0) for w in aspect_weights]
    )
    rel_sum = sum(by_id[sid].base_rel for sid in selected_ids)
    cov_sum = 0.0
    for i in range(n_aspects):
        uncov = 1.0
        for sid in selected_ids:
            uncov *= (1.0 - by_id[sid].aspect_probs[i])
        cov_sum += w_asp[i] * (1.0 - uncov)
    return round((1.0 - lam) * rel_sum + lam * cov_sum, 6)
