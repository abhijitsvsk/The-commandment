"""Corrective exact integer fusion reference (Revision 2, ERTR-F01 & ERTR-F07).

Fixes ERTR-F01:
- Computes `active_weight_sum = sum(w_j for w_j, mx_j in zip(weights, maxima) if mx_j > 0)`
  so inactive/empty channels never pull active normalized magnitudes down by `1 / |C|`.
- Preserves exact integer ranking numerator `num_by_id` and proves within-query rank
  ordering invariance between static `sum(weights)` and `active_weight_sum` denominators.
- Clearly distinguishes Bruch et al. (arXiv:2210.11934v2) pure fixed theoretical bounds
  (TMM with known closed upper bound) from zero-floored observed-maximum scaling (`min=0, max=obs`).
"""

from __future__ import annotations

from fractions import Fraction
import math
from typing import Sequence


def tmm_exact_integer_fuse_rev2(
    channels_units: Sequence[Sequence[tuple[str, int]]],
    weights: Sequence[Fraction],
    *,
    rule_ids: Sequence[str] = (),
    use_active_denominator: bool = True,
) -> tuple[list[tuple[str, Fraction]], int, Fraction]:
    """Exact rational fusion using zero lower bound and per-channel observed positive maxima.

    Returns (ordered_pairs, common_denom, effective_weight_sum):
      ordered_pairs: list of (doc_id, exact Fraction score in [0, 1])
      common_denom: L * prod(nz_maxima)
      effective_weight_sum: active weight sum (if use_active_denominator=True) or static sum(weights)
    """
    if len(channels_units) != len(weights) or not channels_units:
        raise ValueError("Need at least one channel and matching weights")
    if any(w <= 0 for w in weights):
        raise ValueError("All channel weights must be strictly positive Fractions")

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
    active_w_sum = sum((w for w, mx in zip(weights, maxima) if mx > 0), Fraction(0, 1))
    static_w_sum = sum(weights, Fraction(0, 1))
    eff_w_sum = active_w_sum if (use_active_denominator and active_w_sum > 0) else static_w_sum

    if not all_ids:
        return [], 1, eff_w_sum

    w_lcm = 1
    for w in weights:
        w_lcm = math.lcm(w_lcm, w.denominator)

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
        coeffs.append(w.numerator * (w_lcm // w.denominator) * other_prod)

    num_by_id = {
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

    if active_w_sum == 0:
        out = [(sid, Fraction(0, 1)) for sid in ordered]
        return out, denom, Fraction(0, 1)

    out = [(sid, Fraction(num_by_id[sid], denom) / eff_w_sum) for sid in ordered]
    return out, denom, eff_w_sum


def rrf_fuse_rev2(
    channels_units: Sequence[Sequence[tuple[str, int]]],
    weights: Sequence[float],
    *,
    k: int = 60,
    rule_ids: Sequence[str] = (),
) -> list[tuple[str, float]]:
    """Weighted Reciprocal Rank Fusion over strictly positive ranked channels."""
    if len(channels_units) != len(weights) or not channels_units:
        raise ValueError("Invalid channels or weights")
    rule_set = set(rule_ids)
    ranks: list[dict[str, int]] = []
    all_ids: set[str] = set(rule_set)
    for ch in channels_units:
        # Sort stably by (-units, doc_id) in case pre-ranked order omitted zero-filtered ties
        pos_items = sorted(((sid, u) for sid, u in ch if u > 0), key=lambda x: (-x[1], x[0]))
        r_map = {}
        for rk, (sid, _) in enumerate(pos_items, 1):
            r_map[sid] = rk
            all_ids.add(sid)
        ranks.append(r_map)

    primary_rank = ranks[0] if ranks else {}
    scores: dict[str, float] = {}
    for sid in all_ids:
        sc = 0.0
        for r_map, w in zip(ranks, weights):
            rk = r_map.get(sid)
            if rk is not None:
                sc += float(w) / (k + rk)
        scores[sid] = sc

    ordered = sorted(
        all_ids,
        key=lambda sid: (sid not in rule_set, -scores[sid], primary_rank.get(sid, 999_999), sid),
    )
    return [(sid, round(scores[sid], 8)) for sid in ordered]
