"""Deterministic score fusion comparators (RRF, TMM Convex, Min-Max, Z-Score).

Implements the exact comparative equations analyzed in:
- Cormack, Clarke, Buttcher (SIGIR 2009): Reciprocal Rank Fusion (RRF, k=60).
- Bruch, Gai, Ingber (ACM TOIS 2023, arXiv:2210.11934): Convex Combination with
  Theoretical Min-Max (TMM), Min-Max (MM), and Z-score normalization, plus exact
  integer common-denominator arithmetic matching TMM-with-zero-floor ordering.
"""

from __future__ import annotations

from fractions import Fraction
import math
from typing import Mapping, Sequence


def rrf_fuse(
    ranked_lists: Sequence[Sequence[tuple[str, int]]],
    weights: Sequence[float],
    *,
    k: int = 60,
    rule_ids: Sequence[str] = (),
    rule_bonus: float = 0.5,
) -> list[tuple[str, float]]:
    """Weighted Reciprocal Rank Fusion over strictly positive score channels."""
    if len(ranked_lists) != len(weights):
        raise ValueError("ranked_lists and weights must have equal length")
    scores: dict[str, float] = {}
    rule_set = set(rule_ids)
    all_ids = set(rule_set)
    ranks: list[dict[str, int]] = []
    for ch in ranked_lists:
        r_map: dict[str, int] = {}
        for rank_idx, (doc_id, sc_units) in enumerate(ch, 1):
            if sc_units > 0:
                r_map[doc_id] = rank_idx
                all_ids.add(doc_id)
        ranks.append(r_map)

    primary_rank = ranks[0] if ranks else {}
    for doc_id in all_ids:
        total = rule_bonus if doc_id in rule_set else 0.0
        for r_map, w in zip(ranks, weights):
            rk = r_map.get(doc_id)
            if rk is not None:
                total += float(w) / (k + rk)
        scores[doc_id] = total

    ordered = sorted(
        scores.keys(),
        key=lambda sid: (-scores[sid], primary_rank.get(sid, 999_999), sid),
    )
    return [(sid, scores[sid]) for sid in ordered]


def tmm_exact_integer_fuse(
    channels_units: Sequence[Sequence[tuple[str, int]]],
    weights: Sequence[Fraction],
    *,
    rule_ids: Sequence[str] = (),
) -> tuple[list[tuple[str, Fraction]], int]:
    """Exact rational TMM convex combination with zero floor (min_theo = 0).

    For channel j with weight w_j = a_j / b_j and non-negative integer scores u_{j}(d),
    and observed positive maximum M_j = max_d u_j(d) (or M_j' = max(M_j, 1)):

        S(d) = sum_j w_j * (u_j(d) / M_j') / sum_j w_j

    Computed identically via common denominator D = (lcm_j b_j) * prod_j M_j'
    so sorting uses pure integer multiplication with zero floating-point drift.
    """
    if len(channels_units) != len(weights) or not channels_units:
        raise ValueError("Need at least one channel and matching weights")

    rule_set = set(rule_ids)
    maps: list[dict[str, int]] = []
    primary_rank: dict[str, int] = {}
    all_ids: set[str] = set(rule_set)

    for ch_idx, ch in enumerate(channels_units):
        m: dict[str, int] = {}
        for pos, (doc_id, u) in enumerate(ch, 1):
            if u < 0:
                raise ValueError(f"Negative score unit {u} for {doc_id}")
            if u > 0:
                m[doc_id] = u
                all_ids.add(doc_id)
                if ch_idx == 0:
                    primary_rank[doc_id] = pos
        maps.append(m)

    maxima = [max(m.values(), default=0) for m in maps]
    nz_maxima = [mx if mx > 0 else 1 for mx in maxima]

    w_lcm = 1
    for w in weights:
        w_lcm = math.lcm(w_lcm, w.denominator)
    w_sum = sum(weights)
    if w_sum <= 0:
        raise ValueError("Sum of weights must be positive")

    denom = w_lcm * math.prod(nz_maxima)
    coeffs: list[int] = []
    for j, w in enumerate(weights):
        if maxima[j] == 0:
            coeffs.append(0)
            continue
        other_prod = 1
        for k, nz in enumerate(nz_maxima):
            if k != j:
                other_prod *= nz
        # (w.numerator * (w_lcm // w.denominator)) * other_prod
        coeffs.append(w.numerator * (w_lcm // w.denominator) * other_prod)

    num_by_id: dict[str, int] = {
        sid: sum(coeffs[j] * maps[j].get(sid, 0) for j in range(len(maps)))
        for sid in all_ids
    }

    ordered = sorted(
        all_ids,
        key=lambda sid: (
            sid not in rule_set,
            -num_by_id[sid],
            primary_rank.get(sid, 999_999),
            sid,
        ),
    )
    out = [
        (sid, Fraction(num_by_id[sid], denom) / w_sum)
        for sid in ordered
    ]
    return out, denom


def minmax_observed_fuse(
    channels_scores: Sequence[Sequence[tuple[str, float]]],
    weights: Sequence[float],
) -> list[tuple[str, float]]:
    """Observed Min-Max (MM) linear fusion over positive candidate sets."""
    maps: list[dict[str, float]] = []
    all_ids: set[str] = set()
    for ch in channels_scores:
        m = {doc_id: float(sc) for doc_id, sc in ch if sc > 0.0}
        maps.append(m)
        all_ids.update(m.keys())

    norm_maps: list[dict[str, float]] = []
    for m in maps:
        if not m:
            norm_maps.append({})
            continue
        lo = min(m.values())
        hi = max(m.values())
        span = hi - lo
        if span <= 0.0:
            # Degeneracy when singleton or constant ties: map all positive hits to 1.0
            norm_maps.append({k: 1.0 for k in m})
        else:
            norm_maps.append({k: (v - lo) / span for k, v in m.items()})

    w_sum = sum(weights)
    scores = {
        sid: sum(float(w) * nm.get(sid, 0.0) for w, nm in zip(weights, norm_maps)) / w_sum
        for sid in all_ids
    }
    ordered = sorted(all_ids, key=lambda sid: (-scores[sid], sid))
    return [(sid, scores[sid]) for sid in ordered]


def zscore_fuse(
    channels_scores: Sequence[Sequence[tuple[str, float]]],
    weights: Sequence[float],
) -> tuple[list[tuple[str, float]], bool]:
    """Z-score fusion across positive candidate sets, returning degeneracy flag."""
    maps: list[dict[str, float]] = []
    all_ids: set[str] = set()
    for ch in channels_scores:
        m = {doc_id: float(sc) for doc_id, sc in ch if sc > 0.0}
        maps.append(m)
        all_ids.update(m.keys())

    degenerate = False
    z_maps: list[dict[str, float]] = []
    for m in maps:
        vals = list(m.values())
        if len(vals) < 2:
            degenerate = True
            z_maps.append({k: 0.0 for k in m})
            continue
        mean_v = sum(vals) / len(vals)
        var_v = sum((v - mean_v) ** 2 for v in vals) / len(vals)
        std_v = math.sqrt(var_v)
        if std_v <= 1e-12:
            degenerate = True
            z_maps.append({k: 0.0 for k in m})
        else:
            z_maps.append({k: (v - mean_v) / std_v for k, v in m.items()})

    scores = {
        sid: sum(float(w) * zm.get(sid, 0.0) for w, zm in zip(weights, z_maps))
        for sid in all_ids
    }
    ordered = sorted(all_ids, key=lambda sid: (-scores[sid], sid))
    return [(sid, scores[sid]) for sid in ordered], degenerate
