"""Corrective deterministic pre-saturation BM25F reference (Revision 2, ERTR-F08).

Fixes & clarifications over Rev1:
1. Canonical corpus construction enforces non-empty unique doc_ids (rejects duplicate IDs
   explicitly, separating corpus deduplication from scoring logic).
2. Validates non-negative field weights, bounded b_f in [0, 1], and handles empty fields
   deterministically (avgdl_f = 1.0 when field sum == 0; w_f == 0 excluded from global_df).
3. Uses inverted posting lists per field for scalable scoring across N in [95..5000].
4. Provides matched post-saturation control (same canonical docs + global IDF toggle) AND
   explicit scoped negative evidence attenuation (`anti_terms`, `alpha_neg >= 0`).
5. Explicit precision note: BM25F computes IEEE-754 floating-point logarithms and
   saturation fractions BEFORE deterministic quantization (`round(score * scale)`). It is
   NOT end-to-end exact rational arithmetic; exact integer math starts downstream in TMM.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import math
import re
from typing import Mapping, Sequence


SCALE = 10_000


def simple_tokenize_rev2(text: str) -> tuple[str, ...]:
    """Deterministic lowercase alphanumeric tokenizer (token length >= 2)."""
    return tuple(re.findall(r"[a-z0-9]{2,}", text.lower()))


@dataclass(frozen=True)
class FieldedDocRev2:
    """Canonical multi-field document with optional disjoint negative-scope anti-terms."""

    doc_id: str
    fields: Mapping[str, tuple[str, ...]]
    anti_terms: tuple[str, ...] = ()


def canonicalize_corpus_rev2(docs: Sequence[FieldedDocRev2]) -> tuple[FieldedDocRev2, ...]:
    """Validate non-empty corpus with strictly unique non-empty doc_ids sorted lexically."""
    if not docs:
        raise ValueError("Corpus docs must be non-empty")
    seen: set[str] = set()
    cleaned: list[FieldedDocRev2] = []
    for d in docs:
        if not d.doc_id or not isinstance(d.doc_id, str):
            raise ValueError(f"Invalid doc_id: {d.doc_id!r}")
        if d.doc_id in seen:
            raise ValueError(f"Duplicate doc_id rejected at canonical corpus boundary: {d.doc_id!r}")
        seen.add(d.doc_id)
        cleaned.append(d)
    cleaned.sort(key=lambda d: d.doc_id)
    return tuple(cleaned)


class BM25FRev2:
    """Pure stdlib pre-saturation BM25F with inverted postings and optional anti-term scope."""

    def __init__(
        self,
        docs: Sequence[FieldedDocRev2],
        field_names: Sequence[str],
        weights: Mapping[str, float],
        b_params: Mapping[str, float],
        *,
        k1: float = 1.2,
        scale: int = SCALE,
        anchor_field: str | None = None,
        alpha_neg: float = 0.0,
    ) -> None:
        if not field_names:
            raise ValueError("field_names must be non-empty")
        if k1 <= 0.0:
            raise ValueError("k1 must be strictly positive")
        if alpha_neg < 0.0:
            raise ValueError("alpha_neg must be non-negative")

        self.docs = canonicalize_corpus_rev2(docs)
        self.corpus_size = len(self.docs)
        self.doc_ids = tuple(d.doc_id for d in self.docs)
        self.doc_index = {did: idx for idx, did in enumerate(self.doc_ids)}

        self.field_names = tuple(dict.fromkeys(field_names))
        if len(self.field_names) != len(field_names):
            raise ValueError("Duplicate field name in field_names")

        self.weights: dict[str, float] = {}
        self.b_params: dict[str, float] = {}
        for f in self.field_names:
            w = float(weights[f])
            b = float(b_params[f])
            if w < 0.0:
                raise ValueError(f"Field weight for {f!r} must be >= 0, got {w}")
            if not (0.0 <= b <= 1.0):
                raise ValueError(f"Field b_param for {f!r} must be in [0, 1], got {b}")
            self.weights[f] = w
            self.b_params[f] = b

        self.k1 = float(k1)
        self.scale = int(scale)
        self.anchor_field = anchor_field or self.field_names[0]
        if self.anchor_field not in self.weights:
            raise ValueError(f"anchor_field {self.anchor_field!r} not in field_names")
        self.alpha_neg = float(alpha_neg)

        # Precompute per-field lengths, norms, and inverted posting lists
        self.avg_field_lengths: dict[str, float] = {}
        self.field_norms: dict[str, tuple[float, ...]] = {}
        self.postings: dict[str, list[tuple[int, tuple[tuple[str, int], ...]]]] = defaultdict(list)

        global_df: Counter[str] = Counter()
        per_doc_field_tfs: list[dict[str, Counter[str]]] = [{} for _ in range(self.corpus_size)]
        per_doc_vocab: list[set[str]] = [set() for _ in range(self.corpus_size)]
        per_doc_terms_to_fields: list[dict[str, list[tuple[str, int]]]] = [
            defaultdict(list) for _ in range(self.corpus_size)
        ]

        for fname in self.field_names:
            w_f = self.weights[fname]
            b_f = self.b_params[fname]
            lengths = [len(d.fields.get(fname, ())) for d in self.docs]
            total_len = sum(lengths)
            avgdl_f = (total_len / self.corpus_size) if total_len > 0 else 1.0
            self.avg_field_lengths[fname] = avgdl_f
            norms = []
            for idx, dl in enumerate(lengths):
                norm = (1.0 - b_f) + b_f * (dl / avgdl_f)
                norms.append(norm if norm > 0.0 else 1.0)
            self.field_norms[fname] = tuple(norms)

            for idx, doc in enumerate(self.docs):
                toks = doc.fields.get(fname, ())
                if not toks or w_f <= 0.0:
                    continue
                tf = Counter(toks)
                per_doc_field_tfs[idx][fname] = tf
                per_doc_vocab[idx].update(tf.keys())
                for term, count in tf.items():
                    per_doc_terms_to_fields[idx][term].append((fname, count))

        for idx, vocab in enumerate(per_doc_vocab):
            for term in vocab:
                global_df[term] += 1
                self.postings[term].append((idx, tuple(per_doc_terms_to_fields[idx][term])))

        self.idf: dict[str, float] = {
            term: math.log(1.0 + (self.corpus_size - df + 0.5) / (df + 0.5))
            for term, df in global_df.items()
        }

        self.anti_postings: dict[str, list[int]] = defaultdict(list)
        if self.alpha_neg > 0.0:
            for idx, doc in enumerate(self.docs):
                for term in set(doc.anti_terms):
                    self.anti_postings[term].append(idx)

    def score_query(self, query_tokens: Sequence[str]) -> list[dict]:
        """Score corpus via pre-saturation BM25F + optional negative anti-term penalty."""
        q_terms = tuple(dict.fromkeys(query_tokens))
        scores_float = [0.0] * self.corpus_size
        anchor_hits = [0] * self.corpus_size

        for term in q_terms:
            idf = self.idf.get(term)
            if idf is None:
                continue
            for idx, field_hits in self.postings[term]:
                tf_tilde = 0.0
                for fname, tf_f in field_hits:
                    if fname == self.anchor_field:
                        anchor_hits[idx] += 1
                    tf_tilde += self.weights[fname] * (tf_f / self.field_norms[fname][idx])
                if tf_tilde > 0.0:
                    scores_float[idx] += idf * (tf_tilde * (self.k1 + 1.0)) / (self.k1 + tf_tilde)

        if self.alpha_neg > 0.0:
            mean_idf = math.log(1.0 + (self.corpus_size + 0.5) / 1.5)
            for term in q_terms:
                term_idf = self.idf.get(term, mean_idf)
                for idx in self.anti_postings.get(term, ()):
                    scores_float[idx] = max(0.0, scores_float[idx] - self.alpha_neg * term_idf)

        rows = []
        for idx, sc in enumerate(scores_float):
            if sc <= 0.0 and anchor_hits[idx] == 0:
                continue
            units = int(round(sc * self.scale))
            rows.append(
                {
                    "doc_id": self.doc_ids[idx],
                    "score": round(sc, 4),
                    "score_units": units,
                    "anchor_hits": anchor_hits[idx],
                }
            )
        rows.sort(key=lambda r: (-r["score_units"], -r["anchor_hits"], r["doc_id"]))
        return rows

    def score_all_dense(self, query_tokens: Sequence[str]) -> dict[str, dict]:
        """Return full doc_id -> row map (including zero scores) for matched comparisons."""
        hit_map = {r["doc_id"]: r for r in self.score_query(query_tokens)}
        for did in self.doc_ids:
            if did not in hit_map:
                hit_map[did] = {"doc_id": did, "score": 0.0, "score_units": 0, "anchor_hits": 0}
        return hit_map


def post_saturation_field_bm25_rev2(
    docs: Sequence[FieldedDocRev2],
    field_names: Sequence[str],
    weights: Mapping[str, float],
    b_params: Mapping[str, float],
    query_tokens: Sequence[str],
    *,
    k1: float = 1.2,
    use_global_idf: bool = True,
) -> dict[str, float]:
    """Matched post-saturation baseline (same canonical corpus) isolating saturation order."""
    canon = canonicalize_corpus_rev2(docs)
    n = len(canon)
    q_terms = tuple(dict.fromkeys(query_tokens))
    totals = {d.doc_id: 0.0 for d in canon}

    # Global DF across active fields (when use_global_idf=True, isolates ONLY pre vs post saturation!)
    global_df: Counter[str] = Counter()
    if use_global_idf:
        for d in canon:
            vocab: set[str] = set()
            for fname in field_names:
                if float(weights[fname]) > 0.0:
                    vocab.update(d.fields.get(fname, ()))
            for t in vocab:
                global_df[t] += 1

    for fname in field_names:
        w_f = float(weights[fname])
        if w_f <= 0.0:
            continue
        b_f = float(b_params[fname])
        tfs = [Counter(d.fields.get(fname, ())) for d in canon]
        dls = [len(d.fields.get(fname, ())) for d in canon]
        avgdl = sum(dls) / n if sum(dls) > 0 else 1.0
        field_df: Counter[str] = Counter()
        for tf in tfs:
            for t in tf:
                field_df[t] += 1
        df_src = global_df if use_global_idf else field_df
        for term in q_terms:
            df_t = df_src.get(term, 0)
            if df_t == 0:
                continue
            idf = math.log(1.0 + (n - df_t + 0.5) / (df_t + 0.5))
            for i, d in enumerate(canon):
                tf_v = tfs[i].get(term, 0)
                if tf_v > 0:
                    norm = (1.0 - b_f) + b_f * (dls[i] / avgdl)
                    if norm <= 0.0:
                        norm = 1.0
                    totals[d.doc_id] += w_f * idf * (tf_v * (k1 + 1.0)) / (tf_v + k1 * norm)
    return {did: round(val, 4) for did, val in totals.items()}
