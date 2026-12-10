#!/usr/bin/env python3
"""
drr_fusion.py
Isolated retrieval metadata store and exact RRF / score-aware fusion for Track B DRR B0-B2.

Implements SPEC.md (revision 1):
- Legacy RRF (k=60, weights 1.0/0.8/1.2, +0.5 rule bonus) for B0 / B1.
- Exact rational normalized score fusion for B2-A / B2-B:
  * Retain last positive occurrence per canonical skill ID per ordered channel.
  * Convert 4-decimal rounded BM25 scores to exact integer units via Decimal(str(score))*10000.
  * Reject negative, non-finite, or non-integral units and unknown skill IDs.
  * Compute per-channel maxima over retained positive scores BEFORE suppression.
  * Order candidates using exact integer common-denominator numerator equivalent to
    S = (1*z_meta + 4/5*z_full + 6/5*z_name) / 3 = N_int / (15 * m0' * m1' * m2').
  * Apply suppressors/filters AFTER scoring & normalization (normalization never recomputed).
  * Rank eligible candidates by (sid not in rules, -S[sid], meta_rank or 999999, sid).
"""

from decimal import Decimal
from fractions import Fraction
import json

from drr_gate import GCP_SKILLS, GSD_SKILLS, ImmutableBM25Engine, file_sha256


CHANNEL_WEIGHTS = (Fraction(1), Fraction(4, 5), Fraction(6, 5))


def to_exact_units(score: float | int | str | Decimal) -> int:
    """Convert a 4-decimal non-negative finite score to exact integer units."""
    if isinstance(score, bool):
        raise ValueError("Boolean score is invalid")
    if isinstance(score, (int, float)) and score == 0:
        return 0
    d = Decimal(str(score)) * 10000
    if not d.is_finite() or d < 0 or d != d.to_integral_value():
        raise ValueError(f"Invalid rounded BM25 score: {score!r}")
    return int(d)


def load_enriched_metadata_engine(
    v5_metadata_path: str,
    valid_skill_ids: frozenset[str],
    expected_sha256: str | None = None,
) -> tuple[ImmutableBM25Engine, str]:
    """Load frozen v5 enriched metadata into a separate immutable BM25 engine."""
    actual_sha = file_sha256(v5_metadata_path)
    if expected_sha256 and actual_sha != expected_sha256:
        raise ValueError(
            f"v5 metadata SHA-256 mismatch: expected {expected_sha256}, got {actual_sha}"
        )
    with open(v5_metadata_path, "r", encoding="utf-8") as f:
        skills = json.load(f)["skills"]
    if len(skills) != 95:
        raise ValueError(f"Expected 95 canonical skills in enriched metadata, got {len(skills)}")
    unknown = set(skills.keys()) - valid_skill_ids
    if unknown:
        raise ValueError(f"Unknown skill IDs in enriched metadata: {sorted(unknown)}")
    docs_enriched = [(sid, list(info["enriched_tokens"])) for sid, info in skills.items()]
    return ImmutableBM25Engine(docs_enriched, k1=1.2, b=0.75), actual_sha


def _is_eligible(
    sid: str,
    *,
    has_gsd_intent: bool,
    is_embedded_non_js: bool,
    suppress_gcp: bool,
) -> bool:
    if not has_gsd_intent and sid in GSD_SKILLS:
        return False
    if is_embedded_non_js and sid == "memory-leak-debugging":
        return False
    if suppress_gcp and sid in GCP_SKILLS:
        return False
    return True


def rrf_fusion_v4(
    res_m: tuple[dict, ...] | list[dict],
    res_f: tuple[dict, ...] | list[dict],
    res_n: tuple[dict, ...] | list[dict],
    *,
    intent_skills: tuple[str, ...] | list[str],
    valid_skill_ids: frozenset[str],
    has_gsd_intent: bool,
    is_embedded_non_js: bool,
    suppress_gcp: bool,
    k: int = 60,
    collect_diagnostics: bool = True,
) -> tuple[list[str], dict | None]:
    """Exact Router v4 RRF fusion + suppression + unique Top-8."""
    for s in intent_skills:
        if s not in valid_skill_ids:
            raise ValueError(f"Unknown skill ID in intent_skills: {s!r}")

    rank_m: dict[str, int] = {}
    for i, c in enumerate(res_m, 1):
        sid = c["doc_id"]
        if sid not in valid_skill_ids:
            raise ValueError(f"Unknown skill ID in metadata channel: {sid!r}")
        if c["score"] > 0:
            rank_m[sid] = i

    rank_f: dict[str, int] = {}
    for i, c in enumerate(res_f, 1):
        sid = c["doc_id"]
        if sid not in valid_skill_ids:
            raise ValueError(f"Unknown skill ID in full channel: {sid!r}")
        if c["score"] > 0:
            rank_f[sid] = i

    rank_n: dict[str, int] = {}
    for i, c in enumerate(res_n, 1):
        sid = c["doc_id"]
        if sid not in valid_skill_ids:
            raise ValueError(f"Unknown skill ID in name channel: {sid!r}")
        if c["score"] > 0:
            rank_n[sid] = i

    intent_set = set(intent_skills)
    all_sids = set(rank_m.keys()) | set(rank_f.keys()) | set(rank_n.keys()) | intent_set

    rrf_list = []
    for sid in all_sids:
        if not has_gsd_intent and sid in GSD_SKILLS:
            continue
        if is_embedded_non_js and sid == "memory-leak-debugging":
            continue
        sc = 0.0
        rm = rank_m.get(sid)
        rf = rank_f.get(sid)
        rn = rank_n.get(sid)
        if rm:
            sc += 1.0 / (k + rm)
        if rf:
            sc += 0.8 / (k + rf)
        if rn:
            sc += 1.2 / (k + rn)
        if sid in intent_set:
            sc += 0.5
        rrf_list.append((sid, sc, rm if rm else 999999))

    rrf_list.sort(key=lambda x: (-x[1], x[2], x[0]))
    shortlist = [x[0] for x in rrf_list]
    if suppress_gcp:
        shortlist = [s for s in shortlist if s not in GCP_SKILLS]

    unique_shortlist = list(dict.fromkeys(shortlist))
    if not collect_diagnostics:
        return unique_shortlist[:8], None

    diag = {
        "union_count": len(all_sids),
        "eligible_count": len(unique_shortlist),
        "fusion_mode": "rrf",
    }
    return unique_shortlist[:8], diag


def score_aware_fusion(
    res_m: tuple[dict, ...] | list[dict],
    res_f: tuple[dict, ...] | list[dict],
    res_n: tuple[dict, ...] | list[dict],
    *,
    intent_skills: tuple[str, ...] | list[str],
    valid_skill_ids: frozenset[str],
    has_gsd_intent: bool,
    is_embedded_non_js: bool,
    suppress_gcp: bool,
    collect_diagnostics: bool = True,
) -> tuple[list[str], dict | None]:
    """
    Exact rational score-aware fusion per SPEC.md and reference.py:
    - Last positive occurrence retained per ID in each ordered channel.
    - Max computed over retained positive scores BEFORE suppression.
    - Uses exact common-denominator integer weights (5*mx1*mx2, 4*mx0*mx2, 6*mx0*mx1)
      over positive channel maxima, mathematically order-isomorphic to
      S = (1*z_m + (4/5)*z_f + (6/5)*z_n) / 3 = N_int / (15 * mx0' * mx1' * mx2').
    - Applies filters AFTER scoring/normalization and emits unique Top-8.
    """
    rules_set = set(intent_skills)
    for sid in rules_set:
        if sid not in valid_skill_ids:
            raise ValueError(f"Unknown skill ID in intent_skills: {sid!r}")

    channels = (res_m, res_f, res_n)
    maps: list[dict[str, int]] = []
    ranks_m: dict[str, int] = {}

    for ch_idx, ch in enumerate(channels):
        m: dict[str, int] = {}
        for i, c in enumerate(ch, 1):
            sid = c["doc_id"]
            if sid not in valid_skill_ids:
                raise ValueError(f"Unknown skill ID in retrieval channel: {sid!r}")
            v = to_exact_units(c["score"])
            if v:
                m[sid] = v
                if ch_idx == 0:
                    ranks_m[sid] = i
        maps.append(m)

    m0, m1, m2 = maps
    ids = set(rules_set) | m0.keys() | m1.keys() | m2.keys()
    mx0 = max(m0.values(), default=0)
    mx1 = max(m1.values(), default=0)
    mx2 = max(m2.values(), default=0)

    nz0 = mx0 if mx0 else 1
    nz1 = mx1 if mx1 else 1
    nz2 = mx2 if mx2 else 1
    p0 = 5 * nz1 * nz2 if mx0 else 0
    p1 = 4 * nz0 * nz2 if mx1 else 0
    p2 = 6 * nz0 * nz1 if mx2 else 0
    denom = 15 * nz0 * nz1 * nz2

    order = sorted(
        ids,
        key=lambda sid: (
            sid not in rules_set,
            -(p0 * m0.get(sid, 0) + p1 * m1.get(sid, 0) + p2 * m2.get(sid, 0)),
            ranks_m.get(sid, 999999),
            sid,
        ),
    )

    filtered = [
        sid
        for sid in order
        if _is_eligible(
            sid,
            has_gsd_intent=has_gsd_intent,
            is_embedded_non_js=is_embedded_non_js,
            suppress_gcp=suppress_gcp,
        )
    ]
    unique_top8 = list(dict.fromkeys(filtered))[:8]
    if not collect_diagnostics:
        return unique_top8, None

    top8_exact_scores = {
        s: str(Fraction(p0 * m0.get(s, 0) + p1 * m1.get(s, 0) + p2 * m2.get(s, 0), denom))
        for s in unique_top8
    }
    diag = {
        "union_count": len(ids),
        "eligible_count": len(filtered),
        "maxima_units": [mx0, mx1, mx2],
        "top8_exact_scores": top8_exact_scores,
        "fusion_mode": "score_aware",
    }
    return unique_top8, diag
