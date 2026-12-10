import json
import math
import re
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

class BM25FEngine:
    """
    Principled Robertson/Zaragoza BM25F implementation.
    Combines field frequencies with length normalization BEFORE saturation:
      tf_tilde(d, t) = sum_f [ w_f * tf_{d,f,t} / (1 - b_f + b_f * (len_{d,f} / avg_len_f)) ]
      score(q, d) = sum_{t in q} [ IDF(t) * tf_tilde(d, t) / (k1 + tf_tilde(d, t)) ]
    """
    def __init__(self, field_weights, field_b, k1=1.2):
        self.field_weights = field_weights # dict: field_name -> weight
        self.field_b = field_b # dict: field_name -> b parameter
        self.k1 = k1
        self.fields = list(field_weights.keys())
        self.corpus_size = 0
        self.avg_field_len = {}
        self.doc_ids = []
        self.doc_field_tfs = [] # list of dicts: doc_idx -> {field -> Counter}
        self.doc_field_lens = [] # list of dicts: doc_idx -> {field -> int}
        self.idf = {}
        self.doc_metadata = []

    def fit(self, doc_entries):
        """
        doc_entries: list of (doc_id, {field_name: token_list}, metadata)
        """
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

        # Compute document-level IDF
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

with open('commandment_phase1/profiles.json', 'r', encoding='utf-8') as f:
    profiles = json.load(f)

# Build field documents
field_docs = []
for p in profiles:
    # Separate fields:
    # 1. name: skill name
    # 2. description: description
    # 3. metadata: category + headings
    # 4. body: full_profile_text minus metadata_text
    name_tokens = tokenize(p['name'])
    desc_tokens = tokenize(p['description'])
    meta_tokens = tokenize(p['category'] + ' ' + ' '.join(p.get('headings', [])))
    
    meta_len = len(p['metadata_text'])
    body_raw = p['full_profile_text'][meta_len:].strip()
    body_tokens = tokenize(body_raw)

    field_docs.append((
        p['id'],
        {
            'name': name_tokens,
            'description': desc_tokens,
            'metadata': meta_tokens,
            'body': body_tokens
        },
        p
    ))

print(f"Loaded {len(field_docs)} field documents.")

# Test ratios 2:1, 3:1, 4:1
for ratio in [2.0, 3.0, 4.0]:
    weights = {'name': ratio, 'description': ratio, 'metadata': ratio, 'body': 1.0}
    b_params = {'name': 0.5, 'description': 0.75, 'metadata': 0.75, 'body': 0.75}
    engine = BM25FEngine(weights, b_params, k1=1.2)
    engine.fit(field_docs)

    # Test DEV-03
    q = "Plan phase 3 for building user profile settings and then execute all its plans in waves."
    res = engine.score_query(tokenize(q))
    top8 = [x['doc_id'] for x in res[:8]]
    print(f"\n[Ratio {int(ratio)}:1] DEV-03 Top8:")
    print(" ", top8[:5])
    print(f"  gsd-plan-phase rank: {top8.index('gsd-plan-phase')+1 if 'gsd-plan-phase' in top8 else '>8'}")
    print(f"  gsd-execute-phase rank: {top8.index('gsd-execute-phase')+1 if 'gsd-execute-phase' in top8 else '>8'}")

    # Test DEV-16
    q16 = "Disassemble this APK package and extract its AndroidManifest.xml and dex bytecode."
    res16 = engine.score_query(tokenize(q16))
    top8_16 = [x['doc_id'] for x in res16[:8]]
    print(f"[Ratio {int(ratio)}:1] DEV-16 Top8:")
    print(" ", top8_16[:3])
    print(f"  reverse-engineer-anything rank: {top8_16.index('reverse-engineer-anything')+1 if 'reverse-engineer-anything' in top8_16 else '>8'}")
