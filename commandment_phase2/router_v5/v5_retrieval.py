#!/usr/bin/env python3
"""
v5_retrieval.py
Okapi BM25 engine, exact v4 baseline channel RRF, partitioned 68/27 GSD merge
(AMD-D7-A), Top-15 per-aspect channel fusion (AMD-D4-A), exact rational NMARRF
with 1/6 normalized rule bonus (AMD-D1-A), and exact D3 tie-breaking (AMD-D3-A).
"""

from collections import Counter
from fractions import Fraction
import math


class BM25Engine:
    """Okapi BM25 matching Router v4 exactly (k1=1.2, b=0.75, round4 pre-sort)."""

    def __init__(self, k1: float = 1.2, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_ids: list[str] = []
        self.doc_lengths: list[int] = []
        self.avg_doc_len: float = 0.0
        self.corpus_size: int = 0
        self.idf: dict[str, float] = {}
        self.doc_term_freqs: list[Counter] = []

    def fit(self, documents: list[tuple[str, list[str]]]):
        self.doc_ids = [doc_id for doc_id, _ in documents]
        self.corpus_size = len(documents)
        self.doc_lengths = [len(tokens) for _, tokens in documents]
        self.avg_doc_len = (
            sum(self.doc_lengths) / self.corpus_size if self.corpus_size > 0 else 0.0
        )

        df = Counter()
        self.doc_term_freqs = []
        for _, tokens in documents:
            tf = Counter(tokens)
            self.doc_term_freqs.append(tf)
            for term in tf.keys():
                df[term] += 1

        self.idf = {}
        for term, freq in df.items():
            self.idf[term] = math.log(1.0 + (self.corpus_size - freq + 0.5) / (freq + 0.5))

    def score_query(self, query_tokens: list[str]) -> list[dict]:
        scores = [0.0] * self.corpus_size
        q_freq = Counter(query_tokens)

        for term in q_freq.keys():
            if term not in self.idf:
                continue
            q_idf = self.idf[term]
            for i in range(self.corpus_size):
                tf = self.doc_term_freqs[i].get(term, 0)
                if tf > 0:
                    doc_len = self.doc_lengths[i]
                    numerator = tf * (self.k1 + 1.0)
                    denominator = tf + self.k1 * (
                        1.0 - self.b + self.b * (doc_len / self.avg_doc_len)
                    )
                    scores[i] += q_idf * (numerator / denominator)

        results = [
            {"doc_id": self.doc_ids[i], "score": round(scores[i], 4)}
            for i in range(self.corpus_size)
        ]
        results.sort(key=lambda x: x["score"], reverse=True)
        return results


def channel_rrf_v4_global(
    res_m: list[dict],
    res_f: list[dict],
    res_n: list[dict],
    intent_skills: list[str],
    has_gsd_intent: bool,
    is_embedded_non_js: bool,
    suppress_gcp: bool,
    gsd_skills: set[str],
    gcp_skills: set[str],
    k: int = 60,
) -> tuple[list[str], list[str]]:
    """
    Exact Router v4 global unnormalized channel RRF + filter + sort (lines 377-406).
    Returns (filtered_shortlist, unfiltered_raw_shortlist).
    """
    rank_m = {c["doc_id"]: i + 1 for i, c in enumerate(res_m) if c["score"] > 0}
    rank_f = {c["doc_id"]: i + 1 for i, c in enumerate(res_f) if c["score"] > 0}
    rank_n = {c["doc_id"]: i + 1 for i, c in enumerate(res_n) if c["score"] > 0}

    intent_set = set(intent_skills)
    all_sids = set(rank_m.keys()) | set(rank_f.keys()) | set(rank_n.keys()) | intent_set

    raw_list = []
    filtered_list = []
    for sid in all_sids:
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

        entry = (sid, sc, rm if rm else 999999)
        raw_list.append(entry)

        if not has_gsd_intent and sid in gsd_skills:
            continue
        if is_embedded_non_js and sid == "memory-leak-debugging":
            continue
        filtered_list.append(entry)

    raw_list.sort(key=lambda x: (-x[1], x[2], x[0]))
    filtered_list.sort(key=lambda x: (-x[1], x[2], x[0]))

    raw_ids = [x[0] for x in raw_list]
    shortlist = [x[0] for x in filtered_list]
    if suppress_gcp:
        shortlist = [s for s in shortlist if s not in gcp_skills]

    return shortlist, raw_ids


def aspect_channel_fusion_top_k(
    res_m: list[dict],
    res_f: list[dict],
    res_n: list[dict],
    top_k: int = 15,
    k: int = 60,
) -> tuple[list[str], dict[str, int]]:
    """
    Per-aspect multi-channel fusion without rule bonus, retaining exact v4
    dict-comprehension rank mapping on positive-score hits (no silent E-3 corpus
    dedup), truncated to unique Top-K (default 15).
    Returns (top_k_skill_ids, local_meta_rank_map).
    """
    rank_m = {c["doc_id"]: i + 1 for i, c in enumerate(res_m) if c["score"] > 0}
    rank_f = {c["doc_id"]: i + 1 for i, c in enumerate(res_f) if c["score"] > 0}
    rank_n = {c["doc_id"]: i + 1 for i, c in enumerate(res_n) if c["score"] > 0}

    all_sids = set(rank_m.keys()) | set(rank_f.keys()) | set(rank_n.keys())
    scored = []
    # Exact channel weights: 1.0 (1), 0.8 (4/5), 1.2 (6/5)
    w_m = Fraction(1)
    w_f = Fraction(4, 5)
    w_n = Fraction(6, 5)

    for sid in all_sids:
        sc = Fraction(0)
        rm = rank_m.get(sid)
        rf = rank_f.get(sid)
        rn = rank_n.get(sid)
        if rm:
            sc += w_m / Fraction(k + rm)
        if rf:
            sc += w_f / Fraction(k + rf)
        if rn:
            sc += w_n / Fraction(k + rn)
        scored.append((sid, sc, rm if rm else 999999))

    scored.sort(key=lambda x: (-x[1], x[2], x[0]))
    return [x[0] for x in scored[:top_k]], rank_m


def merge_disjoint_families(
    l_gsd: list[str],
    l_gen: list[str],
    has_gsd_intent: bool,
    local_meta_ranks: dict[str, int],
    w_gsd: Fraction = Fraction(1),
    w_gen: Fraction = Fraction(1),
    top_k: int = 15,
    k: int = 60,
) -> tuple[list[str], dict[str, Fraction], list[str]]:
    """
    AMD-D7-A Equal-Weight Partitioned Family Merge (w_gsd = w_gen = 1.0):
    Merges strictly disjoint GSD (68) and General (27) ranked lists without
    comparing raw BM25 scores across partitions.
    Tie-breaker: (-S_fam, fam_rank, fam_priority [0 if has_gsd_intent and GSD else 1], local_rm or 999999, sid).
    Returns (top_k_ids, score_map, full_sorted_ids).
    """
    gsd_set = set(l_gsd)
    gen_set = set(l_gen)
    if not gsd_set.isdisjoint(gen_set):
        raise ValueError("GSD and General family candidate lists must be disjoint")

    rows = []
    if has_gsd_intent:
        for r, sid in enumerate(l_gsd, 1):
            sc = w_gsd / Fraction(k + r)
            rows.append((sid, sc, r, 0, local_meta_ranks.get(sid, 999999)))

    for r, sid in enumerate(l_gen, 1):
        sc = w_gen / Fraction(k + r)
        rows.append((sid, sc, r, 1, local_meta_ranks.get(sid, 999999)))

    rows.sort(key=lambda x: (-x[1], x[2], x[3], x[4], x[0]))
    full_ids = [x[0] for x in rows]
    score_map = {x[0]: x[1] for x in rows}
    return full_ids[:top_k], score_map, full_ids


def nmarrf_fuse_and_filter(
    aspect_lists: list[list[str]],
    aspect_weights: list[Fraction],
    intent_skills: list[str],
    has_gsd_intent: bool,
    is_embedded_non_js: bool,
    suppress_gcp: bool,
    gsd_skills: set[str],
    gcp_skills: set[str],
    rule_bonus: Fraction = Fraction(1, 6),
    k: int = 60,
) -> dict:
    """
    Exact rational NMARRF fusion (AMD-D1-A, AMD-D3-A, AMD-D4-A):
    - Empty aspect lists keep their weight in W_total.
    - Every aspect list must contain unique skill IDs.
    - Raw Q_0 intent_skills are added even if absent from union, with normalized B_rule = 1/6.
    - Q_0 suppressors filter candidates strictly BEFORE [:8] slicing without backfill.
    - Ties broken deterministically: (-final_score, R_0 or 999999, skill_id).
    """
    if len(aspect_lists) != len(aspect_weights) or not aspect_lists:
        raise ValueError("aspect_lists and aspect_weights must be aligned and non-empty")

    w_total = sum(aspect_weights)
    if w_total <= 0:
        raise ValueError("Total aspect weight must be positive")

    l0 = aspect_lists[0]
    r0_map = {sid: idx + 1 for idx, sid in enumerate(l0)}
    rank_maps = []
    union_pool = set()

    for lst in aspect_lists:
        if len(lst) != len(set(lst)):
            raise ValueError("Duplicate skill ID inside aspect list")
        rmap = {sid: idx + 1 for idx, sid in enumerate(lst)}
        rank_maps.append(rmap)
        union_pool.update(lst)

    intent_set = set(intent_skills)
    final_pool = union_pool | intent_set

    raw_rows = []
    filtered_rows = []
    lexical_scores = {}
    final_scores = {}

    for sid in final_pool:
        acc = Fraction(0)
        for rmap, w in zip(rank_maps, aspect_weights):
            r = rmap.get(sid)
            if r is not None:
                acc += w / Fraction(k + r)
        lex_sc = acc / w_total
        tot_sc = lex_sc + (rule_bonus if sid in intent_set else Fraction(0))
        lexical_scores[sid] = lex_sc
        final_scores[sid] = tot_sc
        r0 = r0_map.get(sid, 999999)
        row = (sid, tot_sc, r0)
        raw_rows.append(row)

        if not has_gsd_intent and sid in gsd_skills:
            continue
        if is_embedded_non_js and sid == "memory-leak-debugging":
            continue
        if suppress_gcp and sid in gcp_skills:
            continue
        filtered_rows.append(row)

    raw_rows.sort(key=lambda x: (-x[1], x[2], x[0]))
    filtered_rows.sort(key=lambda x: (-x[1], x[2], x[0]))

    raw_ranked_ids = [x[0] for x in raw_rows]
    filtered_ranked_ids = [x[0] for x in filtered_rows]

    # Starvation diagnostic: skills absent from L_0 present in secondary aspect(s)
    secondary_only = [sid for sid in union_pool if sid not in r0_map]
    secondary_survived_top8 = [sid for sid in filtered_ranked_ids[:8] if sid in secondary_only]

    return {
        "union_pool": sorted(union_pool),
        "raw_ranked_ids": raw_ranked_ids,
        "raw_top8": raw_ranked_ids[:8],
        "filtered_ranked_ids": filtered_ranked_ids,
        "top8": filtered_ranked_ids[:8],
        "lexical_scores": lexical_scores,
        "final_scores": final_scores,
        "secondary_only_candidates": sorted(secondary_only),
        "secondary_only_starved": [
            sid for sid in sorted(secondary_only) if sid not in filtered_ranked_ids[:8]
        ],
        "secondary_only_retained_top8": secondary_survived_top8,
    }
