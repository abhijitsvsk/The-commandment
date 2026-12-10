#!/usr/bin/env python3
"""
the_commandment_router_v3.py
Local-First, Deterministic-First Skill Router for Google Antigravity (Version 3).

Architecture: Dual BM25 + Canonical RRF (k=60) with Targeted Metadata Enrichment (Candidate B v3),
Expanded Exact Phrase Dictionary (Candidate A v3), and Scoped Provider Discrimination (Candidate C).
Winning Configuration: Pipe_BAC_tau_10.0_w_Bypass_Strict

Remediations in Version 3:
1. Targeted Metadata Enrichment: Enriched concise skill metadata profiles (from installed SKILL.md
   <objective> tags) with domain task keywords (e.g. 'roadmap', 'subagents', 'kubernetes', 'gke',
   'decompile', 'disassemble', 'decompilation', 'developer-tools', 'impersonation') to eliminate
   natural phrasing BM25 score under-reach.
2. Expanded Zero-Collision Phrase Dictionary: Added 13 distinctive multi-word phrases for Candidate A
   ('roadmap plan', 'roadmap execution plan', 'gcloud commands', 'gcloud command', 'parallel worker waves',
   'worker waves', 'compiled binary', 'compiled binary sections', 'devtools connection',
   'developer tools connection', 'service identities', 'platform skills', 'agent skill directory')
   verified to possess exactly 0 negative collisions across all reference negative control and
   capability gap prompts.
3. Preserves 100% Phase 2 development recall, 0.00% Capability-Gap Injections, and achieves 100% Macro Recall
   on the development diagnostic corpus while maintaining low negative-control false-positive rates (<= 2.50%).
"""

import os
import sys
import json
import math
import re
from collections import Counter

# Standard Stopwords (Enhanced in v2 with closed-class grammatical function words)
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
    "while", "who", "whom", "why", "will", "with", "would", "you", "your", "yours", "yourself",
    # Closed-class grammatical prepositions / function words added in v2
    "via", "per", "onto", "upon"
}

GENERIC_STOP_VERBS = {
    "script", "scripts", "code", "coding", "inspect", "inspecting", "inspection",
    "debug", "debugging", "automate", "automating", "automation", "test", "testing",
    "guide", "guidance", "tool", "tools", "help", "utility", "utilities", "manage", "management",
    "implement", "design", "create", "creating", "directory", "directories", "checks",
    "multiple", "interactive", "one", "optionally", "running", "worker", "service",
    # Generic scoping verbs added in v2
    "apply", "applies", "use", "uses", "using"
}

def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower())
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 1]

class BM25Engine:
    def __init__(self, k1: float = 1.2, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = 0
        self.avg_doc_len = 0.0
        self.doc_lens = []
        self.doc_term_freqs = []
        self.idf = {}
        self.doc_ids = []

    def fit(self, docs: list[tuple[str, list[str]]]):
        self.doc_ids = [d[0] for d in docs]
        self.doc_term_freqs = [Counter(d[1]) for d in docs]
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

    def score_query(self, query_tokens: list[str]) -> list[dict]:
        scores = [0.0] * self.corpus_size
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

        results = [{"doc_id": self.doc_ids[i], "score": round(scores[i], 4)} for i in range(self.corpus_size)]
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

class TheCommandmentRouter:
    """
    Deterministic Skill Router for Google Antigravity (Version 3).
    """
    # Candidate A: Exact Multi-word Phrase Dictionary (Verified 0 Negative Collisions)
    PHRASE_DICTIONARY = {
        # Core phrases from v2
        "largest contentful paint": "debug-optimize-lcp",
        "lcp metric": "debug-optimize-lcp",
        "slow largest contentful paint": "debug-optimize-lcp",
        "heap snapshot": "memory-leak-debugging",
        "heap snapshots": "memory-leak-debugging",
        "memory leaks": "memory-leak-debugging",
        "popover api": "modern-web-guidance",
        "anchor positioning": "modern-web-guidance",
        "responsive modal dialog": "modern-web-guidance",
        "service account": "google-cloud-recipe-auth",
        "application default credentials": "google-cloud-recipe-auth",
        "gcloud cli": "gcloud",
        "command line object synchronization utility": "gcloud",
        "command line credentials": "gcloud",
        "knowledge graph": "graphify",
        "phase plan": "gsd-plan-phase",
        "phase planning": "gsd-plan-phase",
        "phase execution plan": "gsd-plan-phase",
        "side panel": "chrome-extensions",
        "manifest v3": "chrome-extensions",
        "declarativenetrequest": "chrome-extensions",
        "compiled native binary": "reverse-engineer-anything",
        "assembly instructions": "reverse-engineer-anything",
        "packaged electron": "reverse-engineer-anything",
        "google sheets": "gsheets",
        "custom formulas in google sheets": "gsheets",
        "schedule sidecar": "automation",
        "antigravity schedule": "automation",
        "token usage": "contextguard",
        "token consumption": "contextguard",
        "collaborating agents": "google-antigravity-sdk",
        "antigravity sdk": "google-antigravity-sdk",
        "google cloud developer documentation": "retrieving-developer-knowledge",
        "cloud spanner": "retrieving-developer-knowledge",
        "devtools target": "troubleshooting",
        "accessibility issues": "a11y-debugging",
        "keyboard focus movement": "a11y-debugging",
        "parallel autonomous": "gsd-execute-phase",
        "wave plans": "gsd-execute-phase",
        "cloud onboarding": "google-cloud-recipe-onboarding",
        "workload identity federation": "google-cloud-recipe-auth",
        # Extended zero-collision phrases added in v3
        "roadmap plan": "gsd-plan-phase",
        "roadmap execution plan": "gsd-plan-phase",
        "gcloud commands": "gcloud",
        "gcloud command": "gcloud",
        "parallel worker waves": "gsd-execute-phase",
        "worker waves": "gsd-execute-phase",
        "compiled binary": "reverse-engineer-anything",
        "compiled binary sections": "reverse-engineer-anything",
        "devtools connection": "troubleshooting",
        "developer tools connection": "troubleshooting",
        "service identities": "google-cloud-recipe-auth",
        "platform skills": "finding-google-skills",
        "agent skill directory": "finding-google-skills"
    }

    # Candidate C: Cloud Provider Discriminations
    GCP_SKILLS = {"gcloud", "google-cloud-recipe-auth", "google-cloud-recipe-onboarding", "retrieving-developer-knowledge", "finding-google-skills"}
    EXTERNAL_PROVIDERS = {
        "aws": ["aws", "s3", "lambda", "sam cli", "ecs", "fargate", "cdk", "boto3", "dynamodb"],
        "azure": ["azure", "aks", "azurerm", "bicep", "cosmos db", "blob storage"],
        "pulumi": ["pulumi"],
        "linear": ["linear", "graphql"],
        "snowflake": ["snowflake", "snowsql"],
        "datadog": ["datadog"]
    }
    GCP_TERMS = ["gcp", "google cloud", "gcloud", "bigquery", "cloud run", "spanner", "compute engine"]
    BYPASS_PHRASES = [
        "migrate to", "migration from", "export to", "compare with", "compared to",
        "versus", "across clouds", "multi-cloud", "sync between", "sync with",
        "transfer an existing dataset from", "destination", "cross-cloud"
    ]

    def __init__(self,
                 profiles_path: str = None,
                 refined_index_path: str = None,
                 tau_meta: float = 10.0,
                 w_phrase: str = "Bypass",
                 provider_mode: str = "Strict"):
        workspace = r"D:\Z_shared\Gravity needs\decide"
        if profiles_path is None:
            profiles_path = os.path.join(workspace, r"commandment_phase1\profiles.json")
        if refined_index_path is None:
            # Defaults to v3 index in Phase 2
            v3_idx = os.path.join(workspace, r"commandment_phase2\architecture_investigation\indexes\skill_metadata_router_v3.json")
            v2_idx = os.path.join(workspace, r"commandment_phase2\architecture_investigation\indexes\skill_metadata_router_v2.json")
            refined_index_path = v3_idx if os.path.exists(v3_idx) else v2_idx

        self.tau_meta = tau_meta
        self.w_phrase = w_phrase
        self.provider_mode = provider_mode

        with open(profiles_path, "r", encoding="utf-8") as f:
            self.profiles = json.load(f)

        docs_full = [(p["id"], tokenize(p["full_profile_text"])) for p in self.profiles]
        self.engine_full = BM25Engine(k1=1.2, b=0.75)
        self.engine_full.fit(docs_full)

        # Candidate B: Load Refined Metadata Index
        if os.path.exists(refined_index_path):
            with open(refined_index_path, "r", encoding="utf-8") as f:
                idx_data = json.load(f)
            docs_meta = [(sid, info["refined_tokens"]) for sid, info in idx_data["skills"].items()]
        else:
            docs_meta = []
            for p in self.profiles:
                toks = [t for t in tokenize(p["metadata_text"]) if t not in GENERIC_STOP_VERBS] + tokenize(p["id"])
                docs_meta.append((p["id"], toks))

        self.engine_meta = BM25Engine(k1=1.2, b=0.75)
        self.engine_meta.fit(docs_meta)

    def _check_provider_suppression(self, text_lower: str) -> tuple[bool, str]:
        for bp in self.BYPASS_PHRASES:
            if bp in text_lower:
                return False, f"BYPASS_PHRASE:{bp}"
        detected_providers = []
        for prov, terms in self.EXTERNAL_PROVIDERS.items():
            for t in terms:
                if re.search(r"\b" + re.escape(t) + r"\b", text_lower):
                    detected_providers.append(prov)
                    break
        has_gcp = any(re.search(r"\b" + re.escape(t) + r"\b", text_lower) for t in self.GCP_TERMS)
        if has_gcp:
            detected_providers.append("gcp")
        if len(set(detected_providers)) >= 2:
            return False, "MULTI_PROVIDER_BYPASS"
        if detected_providers and not has_gcp:
            return True, f"SUPPRESS_GCP:{detected_providers[0]}"
        return False, "NORMAL"

    def route(self, query_text: str) -> dict:
        q_tokens = tokenize(query_text)
        text_lower = query_text.lower()
        text_norm = re.sub(r'[-\s]+', ' ', text_lower)

        # Step 1: Candidate A Phrase Detection
        matched_phrase_skills = []
        matched_phrases = []
        for phrase, skill_id in self.PHRASE_DICTIONARY.items():
            phrase_norm = re.sub(r'[-\s]+', ' ', phrase.lower())
            if phrase_norm in text_norm:
                matched_phrases.append(phrase)
                if skill_id not in matched_phrase_skills:
                    matched_phrase_skills.append(skill_id)

        # Step 2: Scoring via Dual BM25 Engines
        res_m = self.engine_meta.score_query(q_tokens)
        res_f = self.engine_full.score_query(q_tokens)

        s_meta_raw = res_m[0]["score"] if res_m else 0.0

        # Step 3: Gating with Phrase Bypass / Boost
        if self.w_phrase == "Bypass" and matched_phrase_skills:
            gate_active = True
            effective_score = max(s_meta_raw, self.tau_meta + 5.0)
        elif isinstance(self.w_phrase, (int, float)) and matched_phrase_skills:
            effective_score = s_meta_raw + self.w_phrase
            gate_active = (effective_score >= self.tau_meta)
        else:
            effective_score = s_meta_raw
            gate_active = (s_meta_raw >= self.tau_meta)

        if not gate_active:
            return {
                "decision": "ABSTAIN",
                "gate_active": False,
                "top8": [],
                "effective_score": round(effective_score, 4),
                "matched_phrases": matched_phrases,
                "provider_status": "NOT_EVALUATED"
            }

        # Step 4: Candidate C Provider Discrimination
        suppress_gcp, provider_status = self._check_provider_suppression(text_lower)

        # Step 5: Canonical RRF Fusion (k=60)
        rank_m = {c["doc_id"]: i + 1 for i, c in enumerate(res_m) if c["score"] > 0}
        rank_f = {c["doc_id"]: i + 1 for i, c in enumerate(res_f) if c["score"] > 0}

        all_cands = set(list(rank_m.keys()) + list(rank_f.keys()))
        for mps in matched_phrase_skills:
            all_cands.add(mps)

        rrf_scored = []
        for cid in all_cands:
            sc = 0.0
            rm = rank_m.get(cid)
            rf = rank_f.get(cid)
            if rm: sc += 1.0 / (60 + rm)
            if rf: sc += 1.0 / (60 + rf)
            if cid in matched_phrase_skills:
                sc += 0.5  # Additive priority for explicit phrase match
            rrf_scored.append((cid, sc, rm if rm else 999999))

        # Tie-breaking: RRF desc, rank_m asc, doc_id asc
        rrf_scored.sort(key=lambda x: (-x[1], x[2], x[0]))
        shortlist = [x[0] for x in rrf_scored]

        # Step 6: Provider Suppression
        if suppress_gcp:
            if self.provider_mode == "Strict":
                shortlist = [s for s in shortlist if s not in self.GCP_SKILLS]
            elif self.provider_mode == "Soft":
                non_gcp = [s for s in shortlist if s not in self.GCP_SKILLS]
                gcp = [s for s in shortlist if s in self.GCP_SKILLS]
                shortlist = non_gcp + gcp

        if not shortlist:
            return {
                "decision": "ABSTAIN",
                "gate_active": True,
                "top8": [],
                "effective_score": round(effective_score, 4),
                "matched_phrases": matched_phrases,
                "provider_status": provider_status
            }

        top8 = shortlist[:8]
        return {
            "decision": "ROUTE",
            "gate_active": True,
            "top8": top8,
            "effective_score": round(effective_score, 4),
            "matched_phrases": matched_phrases,
            "provider_status": provider_status
        }

TheCommandmentRouterV3 = TheCommandmentRouter

if __name__ == "__main__":
    router = TheCommandmentRouterV3()
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "Audit our single-page web app for accessibility compliance by inspecting accessibility tree semantics, screen reader attributes, and contrast ratios."
    result = router.route(query)
    print(f"Query: {query}")
    print(json.dumps(result, indent=2))
