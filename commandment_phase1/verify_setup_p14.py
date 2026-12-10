import json
import math
import re
import time
import hashlib
from collections import Counter

STOP_WORDS = {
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
    "while", "who", "whom", "why", "will", "with", "would", "you", "your", "yours", "yourself"
}

def tokenize(text):
    tokens = re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower())
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 1]

def get_file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

class ExactTermMatcher:
    def __init__(self, profiles):
        self.profiles = profiles

    def search(self, query):
        q_tokens = set(tokenize(query))
        results = []
        for p in self.profiles:
            doc_tokens = set(tokenize(p["metadata_text"]))
            overlap = q_tokens.intersection(doc_tokens)
            score = len(overlap) / max(1, len(q_tokens))
            results.append({
                "doc_id": p["id"],
                "score": round(score, 4),
                "matched_terms": sorted(list(overlap)),
                "metadata": p
            })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

class BM25Engine:
    def __init__(self, k1=1.2, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = 0
        self.avg_doc_len = 0.0
        self.doc_lens = []
        self.doc_term_freqs = []
        self.idf = {}
        self.doc_ids = []
        self.doc_metadata = []

    def fit(self, docs):
        self.doc_ids = [d[0] for d in docs]
        self.doc_term_freqs = [Counter(d[1]) for d in docs]
        self.doc_metadata = [d[2] for d in docs]
        self.doc_lens = [len(d[1]) for d in docs]
        self.corpus_size = len(docs)
        self.avg_doc_len = sum(self.doc_lens) / max(1, self.corpus_size)

        df = Counter()
        for tf in self.doc_term_freqs:
            for term in tf:
                df[term] += 1

        self.idf = {}
        for term, freq in df.items():
            self.idf[term] = math.log(1.0 + (self.corpus_size - freq + 0.5) / (freq + 0.5))

    def score_query(self, query_tokens):
        scores = [0.0] * self.corpus_size
        matched_terms_per_doc = [[] for _ in range(self.corpus_size)]

        for q in query_tokens:
            if q not in self.idf:
                continue
            q_idf = self.idf[q]
            for i in range(self.corpus_size):
                tf = self.doc_term_freqs[i].get(q, 0)
                if tf > 0:
                    doc_len = self.doc_lens[i]
                    numerator = tf * (self.k1 + 1.0)
                    denominator = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / self.avg_doc_len))
                    scores[i] += q_idf * (numerator / denominator)
                    matched_terms_per_doc[i].append(q)

        results = []
        for i in range(self.corpus_size):
            results.append({
                "doc_id": self.doc_ids[i],
                "score": round(scores[i], 4),
                "matched_terms": matched_terms_per_doc[i],
                "metadata": self.doc_metadata[i]
            })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

class BM25FEngine:
    def __init__(self, field_weights, field_b, k1=1.2):
        self.field_weights = field_weights
        self.field_b = field_b
        self.k1 = k1
        self.fields = list(field_weights.keys())
        self.corpus_size = 0
        self.avg_field_len = {}
        self.doc_ids = []
        self.doc_field_tfs = []
        self.doc_field_lens = []
        self.idf = {}
        self.doc_metadata = []

    def fit(self, doc_entries):
        self.doc_ids = [d[0] for d in doc_entries]
        self.doc_metadata = [d[2] for d in doc_entries]
        self.corpus_size = len(doc_entries)
        self.doc_field_tfs = []
        self.doc_field_lens = []

        field_total_lens = {f: 0 for f in self.fields}
        doc_freqs = Counter()

        for d in doc_entries:
            f_tokens_dict = d[1]
            doc_tf = {}
            doc_len = {}
            seen_terms_in_doc = set()

            for f in self.fields:
                tokens = f_tokens_dict.get(f, [])
                doc_tf[f] = Counter(tokens)
                l = len(tokens)
                doc_len[f] = l
                field_total_lens[f] += l
                seen_terms_in_doc.update(doc_tf[f].keys())

            self.doc_field_tfs.append(doc_tf)
            self.doc_field_lens.append(doc_len)

            for t in seen_terms_in_doc:
                doc_freqs[t] += 1

        for f in self.fields:
            self.avg_field_len[f] = field_total_lens[f] / max(1, self.corpus_size)

        self.idf = {}
        for t, df in doc_freqs.items():
            self.idf[t] = math.log(1.0 + (self.corpus_size - df + 0.5) / (df + 0.5))

    def score_query(self, query_tokens):
        scores = [0.0] * self.corpus_size
        matched_terms = [[] for _ in range(self.corpus_size)]
        q_terms = [t for t in query_tokens if t in self.idf]

        for i in range(self.corpus_size):
            doc_score = 0.0
            doc_tf = self.doc_field_tfs[i]
            doc_len = self.doc_field_lens[i]

            for t in q_terms:
                tf_tilde = 0.0
                has_term = False
                for f in self.fields:
                    tf_f = doc_tf[f].get(t, 0)
                    if tf_f > 0:
                        has_term = True
                        b_f = self.field_b[f]
                        w_f = self.field_weights[f]
                        avg_l = self.avg_field_len[f]
                        B_f = (1.0 - b_f) + b_f * (doc_len[f] / avg_l) if avg_l > 0 else 1.0
                        tf_tilde += w_f * (tf_f / B_f)

                if has_term:
                    matched_terms[i].append(t)
                    term_score = self.idf[t] * (tf_tilde / (self.k1 + tf_tilde))
                    doc_score += term_score

            scores[i] = doc_score

        results = []
        for i in range(self.corpus_size):
            results.append({
                "doc_id": self.doc_ids[i],
                "score": round(scores[i], 4),
                "matched_terms": matched_terms[i],
                "metadata": self.doc_metadata[i]
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results

def deduplicate_ranked_candidates(raw_candidates, max_k=8):
    seen = set()
    deduped = []
    for c in raw_candidates:
        cid = c["doc_id"]
        if cid in seen:
            continue
        seen.add(cid)
        deduped.append(c)
        if len(deduped) >= max_k:
            break
    return deduped

def make_rrf_searcher(search_b_fn, search_c_fn, k_rrf=60):
    def search_rrf(query):
        res_b = search_b_fn(query)
        res_c = search_c_fn(query)

        # Map ranks
        rank_b = {c["doc_id"]: i + 1 for i, c in enumerate(res_b)}
        rank_c = {c["doc_id"]: i + 1 for i, c in enumerate(res_c)}

        max_score_b = res_b[0]["score"] if res_b else 0.0
        max_score_c = res_c[0]["score"] if res_c else 0.0

        all_doc_ids = list(rank_b.keys())
        rrf_results = []

        for did in all_doc_ids:
            rb = rank_b.get(did, 100)
            rc = rank_c.get(did, 100)
            score_rrf = (1.0 / (k_rrf + rb)) + (1.0 / (k_rrf + rc))

            # Retrieve metadata from res_b
            meta = next(x["metadata"] for x in res_b if x["doc_id"] == did)
            matched = list(set(next(x["matched_terms"] for x in res_b if x["doc_id"] == did) +
                               next(x["matched_terms"] for x in res_c if x["doc_id"] == did)))

            rrf_results.append({
                "doc_id": did,
                "score": round(score_rrf, 6),
                "rank_b": rb,
                "rank_c": rc,
                "max_underlying_score": max(max_score_b, max_score_c),
                "matched_terms": matched,
                "metadata": meta
            })

        # Deterministic sort: score descending, then rank_b ascending, then doc_id
        rrf_results.sort(key=lambda x: (-x["score"], x["rank_b"], x["doc_id"]))
        return rrf_results

    return search_rrf

print("Setup completed successfully.")
