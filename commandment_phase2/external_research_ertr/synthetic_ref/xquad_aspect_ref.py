"""Soft aspect extraction + submodular xQuAD shortlist selector (Santos et al., WWW 2010).

Addresses Track A E-3 failure modes (closed 32-verb allowlist rejecting unseen imperative
verbs and M<=2 hard cliff) and Cum-NMARRF broad-mid-rank inflation by:
1. Extracting open-vocabulary phrase/clause aspects without a verb allowlist.
2. Selecting shortlist candidates greedily using diminishing-returns xQuAD coverage:

   score(d | q, S) = (1 - lam) * P(d|q) + lam * sum_{a in A_q} P(a|q) * P(d|a) * prod_{d_j in S} (1 - P(d_j|a))

3. Enforcing bounded adaptive shortlist stopping via min marginal gain and token cap.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable, Mapping, Sequence


CLAUSE_SPLIT_RE = re.compile(
    r"\s*(?:;|,|(?:\band\s+then\b)|(?:\bthen\b)|(?:\balso\b)|(?:\band\b)|(?:\bplus\b))\s+",
    re.IGNORECASE,
)

FUNCTION_STOP = frozenset({
    "a", "an", "and", "the", "to", "for", "of", "in", "on", "with", "then",
    "also", "please", "help", "me", "my", "our", "can", "you", "need", "want",
    "that", "this", "it", "is", "are", "from", "by", "using", "via",
})


def extract_soft_aspects(
    query_text: str,
    *,
    max_aspects: int = 4,
) -> tuple[tuple[str, ...], ...]:
    """Open-vocabulary multi-intent aspect segmentation without any closed verb list.

    Splits on structural clause boundaries and retains clauses containing >= 2
    content tokens. If a single clause still spans >= 7 content tokens with no
    conjunction, yields non-overlapping local windows as soft sub-aspects.
    """
    raw_clauses = [c.strip() for c in CLAUSE_SPLIT_RE.split(query_text.strip()) if c.strip()]
    aspects: list[tuple[str, ...]] = []
    for cl in raw_clauses:
        toks = [
            t for t in re.findall(r"[a-z0-9]{2,}", cl.lower())
            if t not in FUNCTION_STOP
        ]
        if len(toks) >= 2:
            aspects.append(tuple(toks))

    if not aspects:
        toks = [
            t for t in re.findall(r"[a-z0-9]{2,}", query_text.lower())
            if t not in FUNCTION_STOP
        ]
        return (tuple(toks),) if toks else ()

    # Split overly long single clause softly into half-windows if no multi-clause split fired
    if len(aspects) == 1 and len(aspects[0]) >= 8:
        toks = aspects[0]
        mid = len(toks) // 2
        aspects = [toks[:mid], toks[mid:]]

    # Deduplicate identically tokenized clauses while preserving order
    seen: set[tuple[str, ...]] = set()
    unique: list[tuple[str, ...]] = []
    for asp in aspects:
        if asp not in seen:
            seen.add(asp)
            unique.append(asp)
            if len(unique) >= max_aspects:
                break
    return tuple(unique)


@dataclass(frozen=True)
class SelectionCandidate:
    doc_id: str
    base_rel: float  # calibrated P(d|q) in [0, 1]
    aspect_probs: tuple[float, ...]  # P(d|a_i) in [0, 1] for each aspect
    token_cost: int


def xquad_select_shortlist(
    candidates: Sequence[SelectionCandidate],
    aspect_weights: Sequence[float] | None = None,
    *,
    lam: float = 0.55,
    max_k: int = 8,
    min_gain: float = 0.0,
    max_tokens: int | None = None,
) -> list[tuple[str, float]]:
    """Deterministic greedy xQuAD subset selector with optional marginal/token stops."""
    if not candidates or max_k <= 0:
        return []
    n_aspects = len(candidates[0].aspect_probs)
    if n_aspects == 0:
        ordered = sorted(candidates, key=lambda c: (-c.base_rel, c.doc_id))
        return [(c.doc_id, c.base_rel) for c in ordered[:max_k]]

    if aspect_weights is None:
        w_asp = [1.0 / n_aspects] * n_aspects
    else:
        total_w = sum(aspect_weights) or 1.0
        w_asp = [float(w) / total_w for w in aspect_weights]

    remaining = sorted(candidates, key=lambda c: c.doc_id)
    selected: list[tuple[str, float]] = []
    uncovered = [1.0] * n_aspects
    used_tokens = 0

    while remaining and len(selected) < max_k:
        best_cand: SelectionCandidate | None = None
        best_score = -1.0

        for cand in remaining:
            if max_tokens is not None and selected and (used_tokens + cand.token_cost > max_tokens):
                continue
            div_gain = sum(
                w_asp[i] * cand.aspect_probs[i] * uncovered[i]
                for i in range(n_aspects)
            )
            sc = (1.0 - lam) * cand.base_rel + lam * div_gain
            if best_cand is None or sc > best_score + 1e-12 or (
                abs(sc - best_score) <= 1e-12 and cand.doc_id < best_cand.doc_id
            ):
                best_score = sc
                best_cand = cand

        if best_cand is None or (selected and best_score < min_gain):
            break

        selected.append((best_cand.doc_id, round(best_score, 6)))
        used_tokens += best_cand.token_cost
        for i in range(n_aspects):
            uncovered[i] *= (1.0 - best_cand.aspect_probs[i])
        remaining.remove(best_cand)

    return selected


def naive_cumulative_nmarrf_comparator(
    aspect_rankings: Sequence[Sequence[str]],
    *,
    k_rrf: int = 60,
    max_k: int = 8,
) -> list[tuple[str, float]]:
    """Reproduces the Track A Cum-NMARRF inflation bug on synthetic multi-aspect lists.

    Even when every aspect assigns specialist #1 to a distinct specialist S_i, a single
    broad generalist G appearing at #3 on all M aspects accumulates M/(k+3) > 1/(k+1)
    whenever M >= 2 with k=60 (e.g., 3/63 = 0.0476 > 1/61 = 0.0164).
    """
    scores: dict[str, float] = {}
    m_cnt = len(aspect_rankings)
    for lst in aspect_rankings:
        for rank_idx, doc_id in enumerate(lst, 1):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / m_cnt) / (k_rrf + rank_idx)
    ordered = sorted(scores.keys(), key=lambda s: (-scores[s], s))
    return [(s, round(scores[s], 6)) for s in ordered[:max_k]]
