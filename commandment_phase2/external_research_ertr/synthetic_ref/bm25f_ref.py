"""Deterministic pre-saturation BM25F reference (Robertson et al., CIKM 2004).

Computes weighted, length-normalized pseudo-term-frequency across fields
BEFORE applying non-linear saturation:

    tf_tilde(q_i, D) = sum_{f} w_f * tf(q_i, f, D) / ((1 - b_f) + b_f * dl_f / avgdl_f)
    score(Q, D)      = sum_{q_i in Q} idf(q_i) * tf_tilde(q_i, D) * (k1 + 1) / (k1 + tf_tilde(q_i, D))

Provides both floating-point and exact fixed-point scaled-integer implementations
with deterministic tie-breaking (-score, -anchor_hit, doc_id).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import re
from typing import Mapping, Sequence


SCALE = 10_000


def simple_tokenize(text: str) -> tuple[str, ...]:
    """Deterministic lowercase alphanumeric tokenizer (length >= 2)."""
    return tuple(re.findall(r"[a-z0-9]{2,}", text.lower()))


@dataclass(frozen=True)
class FieldedDoc:
    doc_id: str
    fields: Mapping[str, tuple[str, ...]]


class BM25FReference:
    """Pure Python standard-library deterministic BM25F ranker."""

    def __init__(
        self,
        docs: Sequence[FieldedDoc],
        field_names: Sequence[str],
        weights: Mapping[str, float],
        b_params: Mapping[str, float],
        *,
        k1: float = 1.2,
        scale: int = SCALE,
        anchor_field: str | None = None,
    ) -> None:
        if not docs:
            raise ValueError("docs must be non-empty")
        if k1 <= 0:
            raise ValueError("k1 must be positive")
        self.field_names = tuple(field_names)
        self.weights = {f: float(weights[f]) for f in self.field_names}
        self.b_params = {f: float(b_params[f]) for f in self.field_names}
        self.k1 = float(k1)
        self.scale = int(scale)
        self.anchor_field = anchor_field or self.field_names[0]

        # Canonical document order invariant to caller permutations
        sorted_docs = sorted(docs, key=lambda d: d.doc_id)
        self.doc_ids: tuple[str, ...] = tuple(d.doc_id for d in sorted_docs)
        self.corpus_size = len(sorted_docs)

        self.field_lengths: dict[str, tuple[int, ...]] = {}
        self.avg_field_lengths: dict[str, float] = {}
        self.field_tfs: dict[str, tuple[Counter[str], ...]] = {}

        # Global document frequency: doc contains term in ANY weighted field (w_f > 0)
        global_df: Counter[str] = Counter()
        per_doc_vocab: list[set[str]] = [set() for _ in range(self.corpus_size)]

        for fname in self.field_names:
            lengths = []
            tfs = []
            for idx, doc in enumerate(sorted_docs):
                toks = doc.fields.get(fname, ())
                lengths.append(len(toks))
                tf = Counter(toks)
                tfs.append(tf)
                if self.weights[fname] > 0:
                    per_doc_vocab[idx].update(tf.keys())
            self.field_lengths[fname] = tuple(lengths)
            total_len = sum(lengths)
            self.avg_field_lengths[fname] = (
                total_len / self.corpus_size if total_len > 0 else 1.0
            )
            self.field_tfs[fname] = tuple(tfs)

        for vocab in per_doc_vocab:
            for term in vocab:
                global_df[term] += 1

        self.idf: dict[str, float] = {
            term: math.log(1.0 + (self.corpus_size - df + 0.5) / (df + 0.5))
            for term, df in global_df.items()
        }

    def score_query(self, query_tokens: Sequence[str]) -> list[dict]:
        """Score all documents with canonical integer-scaled scores and tie-break."""
        q_terms = tuple(dict.fromkeys(query_tokens))
        scores_float = [0.0] * self.corpus_size
        scores_units = [0] * self.corpus_size
        anchor_hits = [0] * self.corpus_size

        for term in q_terms:
            idf = self.idf.get(term)
            if idf is None:
                continue
            for idx in range(self.corpus_size):
                tf_tilde = 0.0
                for fname in self.field_names:
                    w_f = self.weights[fname]
                    if w_f <= 0.0:
                        continue
                    tf_f = self.field_tfs[fname][idx].get(term, 0)
                    if tf_f == 0:
                        continue
                    if fname == self.anchor_field:
                        anchor_hits[idx] += 1
                    dl_f = self.field_lengths[fname][idx]
                    avgdl_f = self.avg_field_lengths[fname]
                    b_f = self.b_params[fname]
                    norm = (1.0 - b_f) + b_f * (dl_f / avgdl_f)
                    if norm <= 0.0:
                        norm = 1.0
                    tf_tilde += w_f * (tf_f / norm)
                if tf_tilde > 0.0:
                    term_contrib = idf * (tf_tilde * (self.k1 + 1.0)) / (self.k1 + tf_tilde)
                    scores_float[idx] += term_contrib

        for idx in range(self.corpus_size):
            # Integer fixed-point quantization for exact downstream rational fusion
            scores_units[idx] = int(round(scores_float[idx] * self.scale))

        rows = [
            {
                "doc_id": self.doc_ids[idx],
                "score": round(scores_float[idx], 4),
                "score_units": scores_units[idx],
                "anchor_hits": anchor_hits[idx],
            }
            for idx in range(self.corpus_size)
        ]
        rows.sort(
            key=lambda r: (
                -r["score_units"],
                -r["anchor_hits"],
                r["doc_id"],
            )
        )
        return rows


def naive_linear_field_bm25_sum(
    docs: Sequence[FieldedDoc],
    field_names: Sequence[str],
    weights: Mapping[str, float],
    b_params: Mapping[str, float],
    query_tokens: Sequence[str],
    *,
    k1: float = 1.2,
) -> dict[str, float]:
    """Post-saturation linear combination (BM25S-like) for counterexample comparison."""
    sorted_docs = sorted(docs, key=lambda d: d.doc_id)
    n = len(sorted_docs)
    totals = {d.doc_id: 0.0 for d in sorted_docs}
    q_terms = tuple(dict.fromkeys(query_tokens))

    for fname in field_names:
        w_f = float(weights[fname])
        b_f = float(b_params[fname])
        tfs = [Counter(d.fields.get(fname, ())) for d in sorted_docs]
        dls = [len(d.fields.get(fname, ())) for d in sorted_docs]
        avgdl = sum(dls) / n if sum(dls) > 0 else 1.0
        df = Counter()
        for tf in tfs:
            for t in tf:
                df[t] += 1
        for term in q_terms:
            if df[term] == 0:
                continue
            idf = math.log(1.0 + (n - df[term] + 0.5) / (df[term] + 0.5))
            for i, d in enumerate(sorted_docs):
                tf = tfs[i].get(term, 0)
                if tf > 0:
                    denom = tf + k1 * (1.0 - b_f + b_f * (dls[i] / avgdl))
                    totals[d.doc_id] += w_f * idf * (tf * (k1 + 1.0) / denom)
    return totals
