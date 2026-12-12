"""Isolated R1 / R2 Controlled Retrieval Research Implementation (Workstream B).

Strictly pure Python standard library, completely outside Router v4, frozen Router v5,
and existing DRR B0-B2-B modules. Designed for synthetic catalogs ONLY.

Implements exactly four matched research configurations sharing ONE frozen raw-Q0 gate:
- `B2-A`: Original (possibly duplicate-containing) channel populations, channel-specific
        IDFs, post-saturation independent BM25, exact observed-max integer fusion (1, 4/5, 6/5).
- `R1`:   Canonical deduplicated corpus (unique doc_ids, duplicate IDs rejected strictly),
        unchanged channel-specific IDFs, post-saturation BM25, exact integer fusion (1, 4/5, 6/5).
- `R2-Control`: Canonical deduplicated corpus, unified global IDF across active fields,
        matched post-saturation linear combination with weights (1, 4/5, 6/5).
- `R2-Treatment`: Canonical deduplicated corpus, identical unified global IDF,
        pre-saturation weighted BM25F with weights (1, 4/5, 6/5).

Explicitly disabled: R3 capability enrichment, anti-term penalties, R4 localized aspects,
R5 diversification, and R6 activation threshold/gate modifications.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import math
import re
from typing import Mapping, Sequence


STOP_WORDS = frozenset({
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but",
    "by", "can", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for",
    "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself",
    "him", "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just",
    "me", "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "s", "same", "she",
    "should", "so", "some", "such", "t", "than", "that", "the", "their", "theirs", "them",
    "themselves", "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "why", "will", "with", "would", "you", "your", "yours", "yourself",
    "via", "per", "onto", "upon",
})

DEFAULT_WEIGHTS: dict[str, Fraction] = {
    "meta": Fraction(1, 1),
    "full": Fraction(4, 5),
    "name": Fraction(6, 5),
}
FIELDS_ORDER: tuple[str, str, str] = ("meta", "full", "name")


def tokenize_v4_exact(text: str) -> tuple[str, ...]:
    """Exact Router v4 / DRR tokenizer semantics."""
    raw = re.findall(r"\b[a-zA-Z0-9_\-\.]{2,}\b", text.lower())
    out = []
    for t in raw:
        c = re.sub(r"[^a-z0-9]", "", t)
        if len(c) >= 2 and c not in STOP_WORDS:
            out.append(c)
    return tuple(out)


def to_exact_units(score: float | int) -> int:
    """Convert finite 4-decimal score into exact integer units at scale 10,000."""
    if isinstance(score, bool):
        raise ValueError("Boolean score rejected")
    if score == 0:
        return 0
    d = Decimal(str(score)) * 10000
    if not d.is_finite() or d < 0 or d != d.to_integral_value():
        raise ValueError(f"Invalid quantized score: {score!r}")
    return int(d)


@dataclass(frozen=True)
class SyntheticSkillRecord:
    doc_id: str
    meta_tokens: tuple[str, ...]
    full_tokens: tuple[str, ...]
    name_tokens: tuple[str, ...]
    is_gsd: bool = False
    is_gcp: bool = False


def build_canonical_corpus(records: Sequence[SyntheticSkillRecord]) -> tuple[SyntheticSkillRecord, ...]:
    """Build deterministically ordered unique-ID corpus; reject duplicates or empty IDs."""
    if not records:
        raise ValueError("Corpus cannot be empty")
    seen: set[str] = set()
    clean: list[SyntheticSkillRecord] = []
    for rec in records:
        if not rec.doc_id or not isinstance(rec.doc_id, str):
            raise ValueError(f"Invalid canonical doc_id: {rec.doc_id!r}")
        if rec.doc_id in seen:
            raise ValueError(f"Duplicate canonical doc_id rejected: {rec.doc_id!r}")
        seen.add(rec.doc_id)
        clean.append(rec)
    clean.sort(key=lambda r: r.doc_id)
    return tuple(clean)


class _SingleChannelBM25:
    """Single-channel BM25 engine matching Router v4 parameters with empty-corpus safe avgdl."""

    def __init__(self, docs: Sequence[tuple[str, tuple[str, ...]]], k1: float = 1.2, b: float = 0.75) -> None:
        self.k1 = float(k1)
        self.b = float(b)
        self.doc_ids = tuple(d[0] for d in docs)
        self.n = len(docs)
        self.lengths = tuple(len(d[1]) for d in docs)
        tot = sum(self.lengths)
        self.avgdl = (tot / self.n) if (self.n > 0 and tot > 0) else 1.0

        df: Counter[str] = Counter()
        tfs: list[Counter[str]] = []
        for _, toks in docs:
            tf = Counter(toks)
            tfs.append(tf)
            for term in tf:
                df[term] += 1
        self.tfs = tuple(tfs)
        self.idf = {
            t: math.log(1.0 + (self.n - cnt + 0.5) / (cnt + 0.5))
            for t, cnt in df.items()
        }

    def score_query(self, q_tokens: Sequence[str]) -> list[dict]:
        q_unique = tuple(dict.fromkeys(q_tokens))
        scores = [0.0] * self.n
        for term in q_unique:
            idf = self.idf.get(term)
            if idf is None:
                continue
            for i in range(self.n):
                tf = self.tfs[i].get(term, 0)
                if tf > 0:
                    denom = tf + self.k1 * (1.0 - self.b + self.b * (self.lengths[i] / self.avgdl))
                    scores[i] += idf * (tf * (self.k1 + 1.0)) / denom
        rows = [{"doc_id": self.doc_ids[i], "score": round(scores[i], 4)} for i in range(self.n)]
        rows.sort(key=lambda r: r["score"], reverse=True)
        return rows


@dataclass(frozen=True)
class FrozenGateContext:
    gate_active: bool
    gate_reason: str
    intent_skills: tuple[str, ...]
    has_gsd_intent: bool
    is_embedded_non_js: bool
    suppress_gcp: bool
    top_m_orig: float
    top_f_orig: float


class IsolatedR1R2ExperimentRunner:
    """Runs B2-A, R1, R2-Control, and R2-Treatment with strictly identical frozen raw-Q0 gate."""

    SUPPORTED_CONFIGS = ("B2-A", "R1", "R2-Control", "R2-Treatment")

    def __init__(
        self,
        *,
        original_meta_docs: Sequence[tuple[str, tuple[str, ...]]],
        original_full_docs_with_possible_dups: Sequence[tuple[str, tuple[str, ...]]],
        original_name_docs_with_possible_dups: Sequence[tuple[str, tuple[str, ...]]],
        canonical_records: Sequence[SyntheticSkillRecord],
        external_provider_terms: tuple[str, ...] = ("aws", "azure", "snowflake"),
        gcp_terms: tuple[str, ...] = ("gcp", "bigquery", "gcloud"),
        rule_keyword_map: Mapping[str, str] | None = None,
        gsd_ids: frozenset[str] = frozenset(),
        gcp_ids: frozenset[str] = frozenset(),
        k1: float = 1.2,
        b: float = 0.75,
    ) -> None:
        self.k1 = float(k1)
        self.b = float(b)
        self.external_provider_terms = external_provider_terms
        self.gcp_terms = gcp_terms
        self.rule_keyword_map = dict(rule_keyword_map or {})
        self.gsd_ids = gsd_ids
        self.gcp_ids = gcp_ids

        # 1. Canonical strict deduplicated corpus (rejects duplicate IDs cleanly)
        self.canonical = build_canonical_corpus(canonical_records)
        self.valid_ids = frozenset(r.doc_id for r in self.canonical)

        # 2. Historical B2-A engines (exact original duplicate-aware populations)
        self.b2a_meta = _SingleChannelBM25(original_meta_docs, k1=self.k1, b=self.b)
        self.b2a_full = _SingleChannelBM25(original_full_docs_with_possible_dups, k1=self.k1, b=self.b)
        self.b2a_name = _SingleChannelBM25(original_name_docs_with_possible_dups, k1=self.k1, b=self.b)

        # 3. R1: Deduplicated canonical corpus, unchanged channel-specific IDFs
        self.r1_meta = _SingleChannelBM25([(r.doc_id, r.meta_tokens) for r in self.canonical], k1=self.k1, b=self.b)
        self.r1_full = _SingleChannelBM25([(r.doc_id, r.full_tokens) for r in self.canonical], k1=self.k1, b=self.b)
        self.r1_name = _SingleChannelBM25([(r.doc_id, r.name_tokens) for r in self.canonical], k1=self.k1, b=self.b)

        # 4. R2-Control & R2-Treatment: Same canonical corpus, unified Global IDF
        self.n_canon = len(self.canonical)
        field_getter = {
            "meta": lambda r: r.meta_tokens,
            "full": lambda r: r.full_tokens,
            "name": lambda r: r.name_tokens,
        }
        self.canon_tfs: dict[str, tuple[Counter[str], ...]] = {}
        self.canon_norms: dict[str, tuple[float, ...]] = {}
        self.avgdl_canon: dict[str, float] = {}
        global_df: Counter[str] = Counter()
        per_doc_vocab: list[set[str]] = [set() for _ in range(self.n_canon)]

        for fname in FIELDS_ORDER:
            getter = field_getter[fname]
            lens = [len(getter(r)) for r in self.canonical]
            tot = sum(lens)
            avgdl = (tot / self.n_canon) if (self.n_canon > 0 and tot > 0) else 1.0
            self.avgdl_canon[fname] = avgdl
            tfs = []
            norms = []
            for idx, rec in enumerate(self.canonical):
                toks = getter(rec)
                tf = Counter(toks)
                tfs.append(tf)
                if DEFAULT_WEIGHTS[fname] > 0:
                    per_doc_vocab[idx].update(tf.keys())
                norm = (1.0 - self.b) + self.b * (lens[idx] / avgdl)
                norms.append(norm if norm > 0.0 else 1.0)
            self.canon_tfs[fname] = tuple(tfs)
            self.canon_norms[fname] = tuple(norms)

        for vocab in per_doc_vocab:
            for t in vocab:
                global_df[t] += 1

        self.global_idf = {
            t: math.log(1.0 + (self.n_canon - df + 0.5) / (df + 0.5))
            for t, df in global_df.items()
        }

    def evaluate_frozen_gate(self, query_text: str) -> FrozenGateContext:
        """Frozen raw-Q0 gate strictly shared by B2-A, R1, R2-Control, and R2-Treatment."""
        low = query_text.lower()
        q_tokens = tokenize_v4_exact(query_text)

        has_ext = any(re.search(r"\b" + re.escape(t) + r"\b", low) for t in self.external_provider_terms)
        has_gcp = any(re.search(r"\b" + re.escape(t) + r"\b", low) for t in self.gcp_terms)
        if has_ext and not has_gcp:
            return FrozenGateContext(False, "EXTERNAL_PROVIDER_UNSUPPORTED", (), False, False, True, 0.0, 0.0)

        intent_skills = tuple(
            sorted({sid for phrase, sid in self.rule_keyword_map.items() if phrase in low and sid in self.valid_ids})
        )
        has_gsd = any(k in low for k in ("gsd", "roadmap", "milestone", "phase", "wave")) or any(
            sid in self.gsd_ids for sid in intent_skills
        )
        is_embedded_non_js = ("embedded" in low or "firmware" in low) and ("javascript" not in low and "node" not in low)
        suppress_gcp = has_ext and has_gcp  # Example conservative check matching DRR tests

        res_m = self.b2a_meta.score_query(q_tokens)
        res_f = self.b2a_full.score_query(q_tokens)
        top_m_id = res_m[0]["doc_id"] if res_m and res_m[0]["score"] > 0 else None
        top_f_id = res_f[0]["doc_id"] if res_f and res_f[0]["score"] > 0 else None
        top_m_sc = float(res_m[0]["score"]) if res_m else 0.0
        top_f_sc = float(res_f[0]["score"]) if res_f else 0.0

        rule_active = len(intent_skills) > 0
        meta_active = top_m_sc >= 9.0
        cons_active = (top_m_id is not None and top_m_id == top_f_id and top_m_sc >= 6.0 and top_f_sc >= 12.0)
        gate_active = rule_active or meta_active or cons_active
        reason = "RULE" if rule_active else ("META" if meta_active else ("CONSENSUS" if cons_active else "GATE_CLOSED"))

        return FrozenGateContext(
            gate_active=gate_active,
            gate_reason=reason,
            intent_skills=intent_skills,
            has_gsd_intent=has_gsd,
            is_embedded_non_js=is_embedded_non_js,
            suppress_gcp=suppress_gcp,
            top_m_orig=top_m_sc,
            top_f_orig=top_f_sc,
        )

    def _is_eligible(self, sid: str, gate: FrozenGateContext) -> bool:
        if not gate.has_gsd_intent and sid in self.gsd_ids:
            return False
        if gate.is_embedded_non_js and sid == "memory-leak-debugging":
            return False
        if gate.suppress_gcp and sid in self.gcp_ids:
            return False
        return True

    def _fuse_exact_b2a_style(
        self,
        res_m: Sequence[dict],
        res_f: Sequence[dict],
        res_n: Sequence[dict],
        gate: FrozenGateContext,
    ) -> list[str]:
        """Exact common-denominator observed-max fusion preserving drr_fusion.py semantics."""
        rules_set = set(gate.intent_skills)
        maps: list[dict[str, int]] = []
        ranks_m: dict[str, int] = {}
        for ch_idx, ch in enumerate((res_m, res_f, res_n)):
            m: dict[str, int] = {}
            for pos, row in enumerate(ch, 1):
                u = to_exact_units(row["score"])
                if u > 0:
                    # Retain last positive occurrence per doc_id identically to drr_fusion.py L199
                    m[row["doc_id"]] = u
                    if ch_idx == 0:
                        ranks_m[row["doc_id"]] = pos
            maps.append(m)

        m0, m1, m2 = maps
        ids = set(rules_set) | m0.keys() | m1.keys() | m2.keys()
        mx0, mx1, mx2 = max(m0.values(), default=0), max(m1.values(), default=0), max(m2.values(), default=0)
        nz0, nz1, nz2 = mx0 or 1, mx1 or 1, mx2 or 1
        p0 = 5 * nz1 * nz2 if mx0 else 0
        p1 = 4 * nz0 * nz2 if mx1 else 0
        p2 = 6 * nz0 * nz1 if mx2 else 0

        order = sorted(
            ids,
            key=lambda sid: (
                sid not in rules_set,
                -(p0 * m0.get(sid, 0) + p1 * m1.get(sid, 0) + p2 * m2.get(sid, 0)),
                ranks_m.get(sid, 999999),
                sid,
            ),
        )
        return [sid for sid in order if self._is_eligible(sid, gate)][:8]

    def route(self, query_text: str, *, config_id: str) -> dict:
        if config_id not in self.SUPPORTED_CONFIGS:
            raise ValueError(f"Unsupported config_id {config_id!r}")

        gate = self.evaluate_frozen_gate(query_text)
        if not gate.gate_active:
            return {"decision": "ABSTAIN", "top8": [], "gate_active": False, "reason": gate.gate_reason}

        q_tokens = tokenize_v4_exact(query_text)
        q_unique = tuple(dict.fromkeys(q_tokens))

        if config_id == "B2-A":
            rm = self.b2a_meta.score_query(q_tokens)
            rf = self.b2a_full.score_query(q_tokens)
            rn = self.b2a_name.score_query(q_tokens)
            top8 = self._fuse_exact_b2a_style(rm, rf, rn, gate)

        elif config_id == "R1":
            rm = self.r1_meta.score_query(q_tokens)
            rf = self.r1_full.score_query(q_tokens)
            rn = self.r1_name.score_query(q_tokens)
            top8 = self._fuse_exact_b2a_style(rm, rf, rn, gate)

        elif config_id == "R2-Control":
            # Same canonical corpus + global IDF, POST-saturation linear sum across fields
            scores = [0.0] * self.n_canon
            meta_scores = [0.0] * self.n_canon
            for fname in FIELDS_ORDER:
                w_f = float(DEFAULT_WEIGHTS[fname])
                for term in q_unique:
                    idf = self.global_idf.get(term)
                    if idf is None:
                        continue
                    for idx in range(self.n_canon):
                        tf = self.canon_tfs[fname][idx].get(term, 0)
                        if tf > 0:
                            contrib = w_f * idf * (tf * (self.k1 + 1.0)) / (tf + self.k1 * self.canon_norms[fname][idx])
                            scores[idx] += contrib
                            if fname == "meta":
                                meta_scores[idx] += contrib
            top8 = self._rank_unified_scores(scores, meta_scores, gate)

        else:  # R2-Treatment: Same canonical corpus + same global IDF, PRE-saturation BM25F
            scores = [0.0] * self.n_canon
            meta_scores = [0.0] * self.n_canon
            for term in q_unique:
                idf = self.global_idf.get(term)
                if idf is None:
                    continue
                for idx in range(self.n_canon):
                    tf_tilde = 0.0
                    for fname in FIELDS_ORDER:
                        tf = self.canon_tfs[fname][idx].get(term, 0)
                        if tf > 0:
                            part = float(DEFAULT_WEIGHTS[fname]) * (tf / self.canon_norms[fname][idx])
                            tf_tilde += part
                            if fname == "meta":
                                meta_scores[idx] += part
                    if tf_tilde > 0.0:
                        scores[idx] += idf * (tf_tilde * (self.k1 + 1.0)) / (self.k1 + tf_tilde)
            top8 = self._rank_unified_scores(scores, meta_scores, gate)

        return {
            "decision": "ROUTE" if top8 else "ABSTAIN",
            "top8": top8,
            "gate_active": True,
            "reason": gate.gate_reason,
        }

    def _rank_unified_scores(
        self, scores: Sequence[float], meta_scores: Sequence[float], gate: FrozenGateContext
    ) -> list[str]:
        rules_set = set(gate.intent_skills)
        # Compute deterministic meta rank ordering for exact tie-break equivalence
        meta_rows = sorted(
            ((self.canonical[i].doc_id, to_exact_units(round(meta_scores[i], 4))) for i in range(self.n_canon) if meta_scores[i] > 0),
            key=lambda x: (-x[1], x[0]),
        )
        ranks_m = {did: rk for rk, (did, _) in enumerate(meta_rows, 1)}

        units_by_id = {
            self.canonical[i].doc_id: to_exact_units(round(scores[i], 4))
            for i in range(self.n_canon)
            if scores[i] > 0 or self.canonical[i].doc_id in rules_set
        }
        order = sorted(
            units_by_id.keys(),
            key=lambda sid: (
                sid not in rules_set,
                -units_by_id[sid],
                ranks_m.get(sid, 999999),
                sid,
            ),
        )
        return [sid for sid in order if self._is_eligible(sid, gate)][:8]
