#!/usr/bin/env python3
"""
drr_gate.py
Independent, immutable frozen-v4/E0 gate snapshot adapter for Track B DRR.

Implements SPEC.md (revision 1):
- Preserves exact ordered 97 full/name and 95 original metadata documents.
- Preserves exact Router v4 tokenizer, BM25 (k1=1.2, b=0.75, round4), provider
  early abstention, domain intent rules, GSD/embedded flags, and gate branches.
- Evaluates the gate ONCE per query on raw Q0 without enriched metadata.
- Emits an immutable GateSnapshot so B0/B1/B2-A/B2-B share identical activation
  decisions and never re-call or infer the gate from shortlist emptiness.
"""

from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import math
import os
import re
from types import MappingProxyType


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

GENERIC_STOP_VERBS = frozenset({
    "script", "scripts", "code", "coding", "inspect", "inspecting", "inspection",
    "configure", "configuring", "configuration", "build", "building", "setup", "setting",
    "help", "want", "need", "like", "write", "writing", "make", "making",
    "run", "running", "use", "using", "work", "working", "tool", "tools",
})

GCP_SKILLS = frozenset({
    "gcloud",
    "google-cloud-recipe-auth",
    "google-cloud-recipe-onboarding",
    "finding-google-skills",
    "retrieving-developer-knowledge",
})

GSD_SKILLS = frozenset({
    "gsd-add-backlog", "gsd-add-phase", "gsd-add-tests", "gsd-add-todo",
    "gsd-analyze-dependencies", "gsd-audit-fix", "gsd-audit-milestone",
    "gsd-audit-uat", "gsd-autonomous", "gsd-check-todos", "gsd-cleanup",
    "gsd-code-review", "gsd-code-review-fix", "gsd-complete-milestone",
    "gsd-debug", "gsd-discuss-phase", "gsd-do", "gsd-docs-update",
    "gsd-execute-phase", "gsd-explore", "gsd-fast", "gsd-forensics",
    "gsd-health", "gsd-help", "gsd-import", "gsd-insert-phase",
    "gsd-intel", "gsd-join-discord", "gsd-list-phase-assumptions",
    "gsd-list-workspaces", "gsd-manager", "gsd-map-codebase",
    "gsd-milestone-summary", "gsd-new-milestone", "gsd-new-project",
    "gsd-new-workspace", "gsd-next", "gsd-note", "gsd-pause-work",
    "gsd-plan-milestone-gaps", "gsd-plan-phase", "gsd-plant-seed",
    "gsd-pr-branch", "gsd-profile-user", "gsd-progress", "gsd-quick",
    "gsd-reapply-patches", "gsd-remove-phase", "gsd-remove-workspace",
    "gsd-research-phase", "gsd-resume-work", "gsd-review", "gsd-review-backlog",
    "gsd-scan", "gsd-secure-phase", "gsd-session-report", "gsd-set-profile",
    "gsd-settings", "gsd-ship", "gsd-stats", "gsd-thread", "gsd-ui-phase",
    "gsd-ui-review", "gsd-undo", "gsd-update", "gsd-validate-phase",
    "gsd-verify-work", "gsd-workstreams",
})

EXTERNAL_PROVIDERS = MappingProxyType({
    "aws": ("aws", "amazon", "s3", "ec2", "lambda", "dynamodb", "ecs", "eks", "fargate", "cloudformation", "sam cli", "boto3"),
    "azure": ("azure", "bicep", "cosmos", "blob storage", "aks", "az cli", "entra", "azure devops"),
    "third_party": (
        "snowflake", "datadog", "salesforce", "apex", "soql", "pulumi", "jenkins",
        "sonarqube", "unreal engine", "ue5", "ros2", "ros", "ansible",
        "terraform cloud", "hashicorp terraform", "hashicorp vault", "cortex-m",
        "micro-controller", "embedded firmware",
    ),
})

GCP_TERMS = (
    "gcp", "google cloud", "cloud storage", "bigquery", "spanner",
    "alloydb", "cloud run", "gke", "gcloud",
)


def tokenize(text: str) -> list[str]:
    """Extract lowercased alphanumeric tokens of length >= 2 without stopwords (exact v4)."""
    raw_tokens = re.findall(r"\b[a-zA-Z0-9_\-\.]{2,}\b", text.lower())
    cleaned = []
    for t in raw_tokens:
        c = re.sub(r"[^a-z0-9]", "", t)
        if len(c) >= 2 and c not in STOP_WORDS:
            cleaned.append(c)
    return cleaned


def file_sha256(path: str) -> str:
    """Compute SHA-256 hex digest of an input file at load time."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class ImmutableBM25Engine:
    """
    Okapi BM25 ranking engine matching Router v4 exactly (k1=1.2, b=0.75, round4 pre-sort).
    Document structures are frozen at construction time.
    """

    def __init__(self, documents: list[tuple[str, list[str]]], k1: float = 1.2, b: float = 0.75):
        self.k1 = float(k1)
        self.b = float(b)
        self.doc_ids: tuple[str, ...] = tuple(doc_id for doc_id, _ in documents)
        self.corpus_size: int = len(documents)
        self.doc_lengths: tuple[int, ...] = tuple(len(tokens) for _, tokens in documents)
        self.avg_doc_len: float = (
            sum(self.doc_lengths) / self.corpus_size if self.corpus_size > 0 else 0.0
        )

        df = Counter()
        tfs = []
        for _, tokens in documents:
            tf = Counter(tokens)
            tfs.append(MappingProxyType(dict(tf)))
            for term in tf.keys():
                df[term] += 1
        self.doc_term_freqs: tuple[MappingProxyType, ...] = tuple(tfs)

        idf_dict = {}
        for term, freq in df.items():
            idf_dict[term] = math.log(1.0 + (self.corpus_size - freq + 0.5) / (freq + 0.5))
        self.idf: MappingProxyType = MappingProxyType(idf_dict)

    def score_query(self, query_tokens: tuple[str, ...] | list[str]) -> list[dict]:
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


@dataclass(frozen=True)
class GateSnapshot:
    """Immutable single-evaluation gate snapshot extracted under original Router v4 semantics."""

    early_return: dict | None
    raw_tokens: tuple[str, ...]
    intent_skills: tuple[str, ...]
    suppress_gcp: bool
    has_gsd_intent: bool
    is_embedded_non_js: bool
    gate_active: bool
    rule_active: bool
    meta_active: bool
    consensus_active: bool
    top_m_sc: float
    top_f_sc: float
    top1_m: str | None
    top1_f: str | None
    res_m_orig: tuple[dict, ...] | None
    res_f_orig: tuple[dict, ...] | None

    @property
    def gate_reason(self) -> str:
        if not self.gate_active:
            assert self.early_return is not None
            return str(self.early_return["reason"])
        if self.rule_active:
            return "RULE"
        if self.consensus_active:
            return "CONSENSUS"
        return "META"


class ImmutableGateEngine:
    """
    Encapsulates the frozen Router v4 raw-Q0 gate and immutable original indexes.
    Never exposes or reads enriched metadata.
    """

    def __init__(
        self,
        profiles_97_path: str,
        v4_metadata_path: str,
        *,
        tau_meta: float = 9.0,
        consensus_meta_min: float = 6.0,
        full_consensus_min: float = 12.0,
        expected_profiles_sha256: str | None = None,
        expected_v4_meta_sha256: str | None = None,
    ):
        self.tau_meta = float(tau_meta)
        self.consensus_meta_min = float(consensus_meta_min)
        self.full_consensus_min = float(full_consensus_min)

        self.profiles_sha256 = file_sha256(profiles_97_path)
        self.v4_meta_sha256 = file_sha256(v4_metadata_path)
        if expected_profiles_sha256 and self.profiles_sha256 != expected_profiles_sha256:
            raise ValueError(
                f"profiles.json SHA-256 mismatch: expected {expected_profiles_sha256}, got {self.profiles_sha256}"
            )
        if expected_v4_meta_sha256 and self.v4_meta_sha256 != expected_v4_meta_sha256:
            raise ValueError(
                f"v4 metadata SHA-256 mismatch: expected {expected_v4_meta_sha256}, got {self.v4_meta_sha256}"
            )

        with open(profiles_97_path, "r", encoding="utf-8") as f:
            profiles_97 = json.load(f)
        with open(v4_metadata_path, "r", encoding="utf-8") as f:
            v4_meta_skills = json.load(f)["skills"]

        if len(profiles_97) != 97:
            raise ValueError(f"Expected 97 profiles in original corpus, got {len(profiles_97)}")
        if len(v4_meta_skills) != 95:
            raise ValueError(f"Expected 95 canonical skills in v4 metadata, got {len(v4_meta_skills)}")

        self.valid_skill_ids: frozenset[str] = frozenset(v4_meta_skills.keys())
        profile_ids = {p["id"] for p in profiles_97}
        if not profile_ids.issubset(self.valid_skill_ids):
            unknown = sorted(profile_ids - self.valid_skill_ids)
            raise ValueError(f"Unknown skill IDs in profiles.json: {unknown}")

        docs_full_orig = [(p["id"], tokenize(p["full_profile_text"])) for p in profiles_97]
        docs_name_orig = [(p["id"], tokenize(p["name"]) + tokenize(p["id"])) for p in profiles_97]
        docs_meta_orig = [(sid, list(info["refined_tokens"])) for sid, info in v4_meta_skills.items()]

        self.engine_full_orig = ImmutableBM25Engine(docs_full_orig, k1=1.2, b=0.75)
        self.engine_name_orig = ImmutableBM25Engine(docs_name_orig, k1=1.2, b=0.75)
        self.engine_meta_orig = ImmutableBM25Engine(docs_meta_orig, k1=1.2, b=0.75)

    @staticmethod
    def check_external_provider_suppression(text_lower: str) -> bool:
        detected = []
        for prov, terms in EXTERNAL_PROVIDERS.items():
            for t in terms:
                if re.search(r"\b" + re.escape(t) + r"\b", text_lower):
                    detected.append(prov)
                    break
        has_gcp = any(re.search(r"\b" + re.escape(t) + r"\b", text_lower) for t in GCP_TERMS)
        if has_gcp:
            detected.append("gcp")
        if len(set(detected)) >= 2:
            return False
        if detected and not has_gcp:
            return True
        return False

    @staticmethod
    def detect_intent_rules(text_lower: str) -> tuple[str, ...]:
        skills = []
        if any(k in text_lower for k in ["popover", "anchor positioning", "view transition", "scroll-driven animation", "dialog modal", ":user-valid"]):
            skills.append("modern-web-guidance")
        if any(k in text_lower for k in ["largest contentful paint", "lcp metric", "core web vitals", "lcp delay", "lcp asset", "lcp latency"]):
            skills.append("debug-optimize-lcp")
        if any(k in text_lower for k in ["heap snapshot", "heap snapshots", "allocation timeline"]):
            skills.append("memory-leak-debugging")
        elif any(k in text_lower for k in ["memory leak", "memory leaks", "detached dom", "memory bloat"]):
            if any(w in text_lower for w in ["node", "javascript", "browser", "v8", "web", "frontend", "dom"]):
                if not any(fw in text_lower for fw in ["embedded", "firmware", "cortex", "microcontroller", "micro-controller"]):
                    skills.append("memory-leak-debugging")
        if any(k in text_lower for k in ["manifest v3", "declarativenetrequest", "side panel", "chrome extension", "chromium extension", "chrome browser add-on", "sidepanel add-on"]):
            skills.append("chrome-extensions")
        if any(k in text_lower for k in ["accessibility", "a11y", "wcag", "aria-expanded", "aria label", "screen reader", "color contrast"]):
            skills.append("a11y-debugging")
        if any(k in text_lower for k in ["samesite", "partitioned cookie", "partitioned cookies", "cookie consent", "cookie debugging", "session cookies"]):
            skills.append("cookie-debugging")
        if any(k in text_lower for k in ["google sheet", "google sheets", "sheets.google.com", "spreadsheets/d/"]):
            skills.append("gsheets")
        if any(k in text_lower for k in ["workload identity", "application default credentials", "adc", "service account impersonation"]):
            skills.append("google-cloud-recipe-auth")
        if any(k in text_lower for k in ["initial google cloud project", "first google cloud project", "first project on gcp", "introductory gcp project", "link billing"]):
            skills.append("google-cloud-recipe-onboarding")
        if any(k in text_lower for k in ["gcloud storage", "gcloud container", "gcloud compute", "gcloud auth", "gcloud cli", "gcloud command"]):
            skills.append("gcloud")
        if any(k in text_lower for k in [
            "google developer documentation", "google cloud documentation", "gcp engineering docs",
            "vertex ai documentation", "cloud spanner", "gcp spanner", "spanner versus alloydb",
            "spanner vs alloydb", "bigquery partition limits", "bigquery partitioning",
        ]):
            skills.append("retrieving-developer-knowledge")
        if any(k in text_lower for k in ["google skill directory", "finding google skills", "catalog skills"]):
            skills.append("finding-google-skills")
        if any(k in text_lower for k in ["reverse engineer", "decompile", "mach-o", "disassemble", "asar", "frida", "rea tools"]):
            skills.append("reverse-engineer-anything")
        if any(k in text_lower for k in ["knowledge graph", "graphify", "clustered communities"]):
            skills.append("graphify")
        if any(k in text_lower for k in ["contextguard", "token usage", "token consumption", "context window history", "continuation handoff"]):
            skills.append("contextguard")
        if any(k in text_lower for k in ["antigravity sdk", "google-antigravity-sdk", "multi-agent pipeline", "autonomous agent pipeline", "antigravity programmatic"]):
            skills.append("google-antigravity-sdk")
        if any(k in text_lower for k in ["background automation", "recurring scheduled task", "cron sidecar", "background cron"]):
            skills.append("automation")
        if any(k in text_lower for k in ["roadmap execution plan", "parallel worker waves", "task waves", "parallel autonomous task waves", "execute-phase"]):
            skills.append("gsd-execute-phase")
        if any(k in text_lower for k in ["milestone roadmap plan", "phase plan", "roadmap phase", "plan-phase", "formulate a gsd phase"]):
            skills.append("gsd-plan-phase")
        if any(k in text_lower for k in ["gsd milestone cycle", "kick off a new gsd milestone"]):
            skills.append("gsd-new-milestone")
        if any(k in text_lower for k in ["inspect code diffs", "gsd code review"]):
            skills.append("gsd-code-review")
        return tuple(dict.fromkeys(skills))

    def evaluate_gate(self, query_text: str) -> GateSnapshot:
        text_lower = query_text.lower()
        q_tok = tuple(tokenize(query_text))

        suppress_gcp = self.check_external_provider_suppression(text_lower)
        intent_skills = self.detect_intent_rules(text_lower)

        non_gcp_rules = [s for s in intent_skills if s not in GCP_SKILLS]
        if suppress_gcp and not non_gcp_rules:
            return GateSnapshot(
                early_return={
                    "decision": "ABSTAIN",
                    "top8": [],
                    "effective_score": 0.0,
                    "gate_active": False,
                    "reason": "EXTERNAL_PROVIDER_UNSUPPORTED",
                },
                raw_tokens=q_tok,
                intent_skills=intent_skills,
                suppress_gcp=suppress_gcp,
                has_gsd_intent=False,
                is_embedded_non_js=False,
                gate_active=False,
                rule_active=False,
                meta_active=False,
                consensus_active=False,
                top_m_sc=0.0,
                top_f_sc=0.0,
                top1_m=None,
                top1_f=None,
                res_m_orig=None,
                res_f_orig=None,
            )

        res_m = self.engine_meta_orig.score_query(q_tok)
        res_f = self.engine_full_orig.score_query(q_tok)
        top_m_sc = res_m[0]["score"] if res_m else 0.0
        top_f_sc = res_f[0]["score"] if res_f else 0.0
        top1_m = res_m[0]["doc_id"] if res_m else None
        top1_f = res_f[0]["doc_id"] if res_f else None

        is_embedded_non_js = (
            any(w in text_lower for w in ["embedded", "firmware", "cortex", "microcontroller", "micro-controller"])
            and not any(w in text_lower for w in ["javascript", "node", "v8", "browser"])
        )
        has_gsd_intent = any(
            k in text_lower
            for k in ["gsd", "milestone", "roadmap", "task wave", "task waves", "execution plan", "plan-phase", "execute-phase"]
        )

        rule_active = len(intent_skills) > 0
        meta_active = top_m_sc >= self.tau_meta
        consensus_active = (
            (top1_m == top1_f)
            and (top_m_sc >= self.consensus_meta_min)
            and (top_f_sc >= self.full_consensus_min)
        )

        if is_embedded_non_js and top1_m == "memory-leak-debugging":
            meta_active = False
            consensus_active = False
        if not has_gsd_intent and top1_m in GSD_SKILLS:
            meta_active = False
            consensus_active = False

        gate_active = rule_active or meta_active or consensus_active
        if not gate_active:
            return GateSnapshot(
                early_return={
                    "decision": "ABSTAIN",
                    "top8": [],
                    "effective_score": top_m_sc,
                    "gate_active": False,
                    "reason": "GATE_CLOSED",
                },
                raw_tokens=q_tok,
                intent_skills=intent_skills,
                suppress_gcp=suppress_gcp,
                has_gsd_intent=has_gsd_intent,
                is_embedded_non_js=is_embedded_non_js,
                gate_active=False,
                rule_active=rule_active,
                meta_active=meta_active,
                consensus_active=consensus_active,
                top_m_sc=top_m_sc,
                top_f_sc=top_f_sc,
                top1_m=top1_m,
                top1_f=top1_f,
                res_m_orig=tuple(res_m),
                res_f_orig=tuple(res_f),
            )

        return GateSnapshot(
            early_return=None,
            raw_tokens=q_tok,
            intent_skills=intent_skills,
            suppress_gcp=suppress_gcp,
            has_gsd_intent=has_gsd_intent,
            is_embedded_non_js=is_embedded_non_js,
            gate_active=True,
            rule_active=rule_active,
            meta_active=meta_active,
            consensus_active=consensus_active,
            top_m_sc=top_m_sc,
            top_f_sc=top_f_sc,
            top1_m=top1_m,
            top1_f=top1_f,
            res_m_orig=tuple(res_m),
            res_f_orig=tuple(res_f),
        )
