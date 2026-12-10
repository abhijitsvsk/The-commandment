#!/usr/bin/env python3
"""
the_commandment_router_v5.py
Local-First, Deterministic Skill Router for Google Antigravity (Version 5).

Implements Revision 2 approved contracts (AUTH-04 / AUTH-05):
- Preserves Router v4 byte-for-byte untouched.
- Configurable across E-0..E-7 routing matrix (E-1 enriched meta, E-2 synonyms,
  E-3 D2 decomposition + NMARRF + 1/6 rule bonus + D3 tie-break, E-4 68/27
  equal-weight partitioned GSD hierarchy, E-5 composite with M=0 hierarchy retention,
  E-6 bounded scalar Q0 gate grid).
- Standard library only, deterministic, zero network/IO inside route().
"""

from fractions import Fraction
import json
import os
import re

from v5_decomposition import decompose_query, tokenize
from v5_retrieval import (
    BM25Engine,
    aspect_channel_fusion_top_k,
    channel_rrf_v4_global,
    merge_disjoint_families,
    nmarrf_fuse_and_filter,
)
from v5_synonyms import expand_synonyms, load_synonym_table


def _to_fraction(val) -> Fraction:
    if isinstance(val, Fraction):
        return val
    if isinstance(val, (list, tuple)) and len(val) == 2:
        return Fraction(int(val[0]), int(val[1]))
    return Fraction(str(val))


class TheCommandmentRouterV5:
    """Deterministic Local-First Hybrid Skill Router (Version 5 Candidate)."""

    GCP_SKILLS = {
        "gcloud",
        "google-cloud-recipe-auth",
        "google-cloud-recipe-onboarding",
        "finding-google-skills",
        "retrieving-developer-knowledge",
    }

    GSD_SKILLS = {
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
    }

    EXTERNAL_PROVIDERS = {
        "aws": ["aws", "amazon", "s3", "ec2", "lambda", "dynamodb", "ecs", "eks", "fargate", "cloudformation", "sam cli", "boto3"],
        "azure": ["azure", "bicep", "cosmos", "blob storage", "aks", "az cli", "entra", "azure devops"],
        "third_party": [
            "snowflake", "datadog", "salesforce", "apex", "soql", "pulumi", "jenkins",
            "sonarqube", "unreal engine", "ue5", "ros2", "ros", "ansible",
            "terraform cloud", "hashicorp terraform", "hashicorp vault", "cortex-m",
            "micro-controller", "embedded firmware",
        ],
    }

    GCP_TERMS = [
        "gcp", "google cloud", "cloud storage", "bigquery", "spanner",
        "alloydb", "cloud run", "gke", "gcloud",
    ]

    def __init__(
        self,
        *,
        use_enriched_meta: bool = False,
        use_synonyms: bool = False,
        use_decomposition: bool = False,
        use_hierarchy: bool = False,
        sub_aspect_weight: float | Fraction = 0.8,
        tau_meta: float = 9.0,
        consensus_meta_min: float = 6.0,
        full_consensus_min: float = 12.0,
        expanded_gate: bool = False,
        top_k: int = 15,
        rrf_k: int = 60,
        rule_bonus: Fraction = Fraction(1, 6),
        profiles_path: str | None = None,
        v4_metadata_path: str | None = None,
        v5_metadata_path: str | None = None,
        synonyms_path: str | None = None,
    ):
        self.use_enriched_meta = use_enriched_meta
        self.use_synonyms = use_synonyms
        self.use_decomposition = use_decomposition
        self.use_hierarchy = use_hierarchy
        self.sub_aspect_weight = _to_fraction(sub_aspect_weight)
        self.tau_meta = float(tau_meta)
        self.consensus_meta_min = float(consensus_meta_min)
        self.full_consensus_min = float(full_consensus_min)
        self.expanded_gate = bool(expanded_gate)
        self.top_k = int(top_k)
        self.rrf_k = int(rrf_k)
        self.rule_bonus = _to_fraction(rule_bonus)

        v5_dir = os.path.dirname(os.path.abspath(__file__))
        phase2_dir = os.path.abspath(os.path.join(v5_dir, ".."))
        root_dir = os.path.abspath(os.path.join(phase2_dir, ".."))

        if profiles_path is None:
            profiles_path = os.path.join(root_dir, "commandment_phase1", "profiles.json")
        if v4_metadata_path is None:
            v4_metadata_path = os.path.join(
                phase2_dir, "architecture_investigation", "indexes", "skill_metadata_router_v4.json"
            )
        if v5_metadata_path is None:
            v5_metadata_path = os.path.join(v5_dir, "skill_metadata_router_v5.json")
        if synonyms_path is None:
            synonyms_path = os.path.join(v5_dir, "v5_synonyms.json")

        with open(profiles_path, "r", encoding="utf-8") as f:
            self.profiles_97 = json.load(f)
        with open(v4_metadata_path, "r", encoding="utf-8") as f:
            self.v4_meta_skills = json.load(f)["skills"]

        if use_enriched_meta:
            if not os.path.exists(v5_metadata_path):
                raise FileNotFoundError(f"Missing v5 metadata index: {v5_metadata_path}")
            with open(v5_metadata_path, "r", encoding="utf-8") as f:
                self.v5_meta_skills = json.load(f)["skills"]
            if len(self.v5_meta_skills) != 95:
                raise ValueError("v5 metadata index must contain exactly 95 canonical skills")
        else:
            self.v5_meta_skills = None

        self.synonym_rules = load_synonym_table(synonyms_path) if use_synonyms else []

        # Global engines preserving baseline 97 (full/name) & 95 (meta) asymmetry (AMD-D1-B)
        docs_full_global = [(p["id"], tokenize(p["full_profile_text"])) for p in self.profiles_97]
        docs_name_global = [(p["id"], tokenize(p["name"]) + tokenize(p["id"])) for p in self.profiles_97]

        self.engine_full_global = BM25Engine(k1=1.2, b=0.75)
        self.engine_full_global.fit(docs_full_global)

        self.engine_name_global = BM25Engine(k1=1.2, b=0.75)
        self.engine_name_global.fit(docs_name_global)

        if use_enriched_meta and self.v5_meta_skills is not None:
            docs_meta_global = [
                (sid, info["enriched_tokens"]) for sid, info in self.v5_meta_skills.items()
            ]
        else:
            docs_meta_global = [
                (sid, info["refined_tokens"]) for sid, info in self.v4_meta_skills.items()
            ]
        self.engine_meta_global = BM25Engine(k1=1.2, b=0.75)
        self.engine_meta_global.fit(docs_meta_global)

        # Partitioned 68/27 hierarchy engines (AMD-D7-A), fitted strictly over canonical 95 skills
        self.canonical_profiles_95 = self._dedup_canonical_profiles_95()
        if len(self.canonical_profiles_95) != 95:
            raise ValueError("Expected 95 canonical profiles for partitioned indexing")

        self.gsd_engines = None
        self.gen_engines = None
        if use_hierarchy:
            self.gsd_engines = self._build_partition_engines(
                [sid for sid in sorted(self.v4_meta_skills.keys()) if sid in self.GSD_SKILLS]
            )
            self.gen_engines = self._build_partition_engines(
                [sid for sid in sorted(self.v4_meta_skills.keys()) if sid not in self.GSD_SKILLS]
            )

    def _dedup_canonical_profiles_95(self) -> dict[str, dict]:
        by_id: dict[str, list[dict]] = {}
        for p in self.profiles_97:
            by_id.setdefault(p["id"], []).append(p)
        out = {}
        for sid, target in self.v4_meta_skills.items():
            cands = by_id.get(sid, [])
            valid = [p for p in cands if os.path.exists(p.get("path", ""))] or cands
            matched = [p for p in valid if p.get("category") == target["category"]]
            out[sid] = matched[-1] if matched else valid[-1]
        return out

    def _build_partition_engines(self, skill_ids: list[str]) -> tuple[BM25Engine, BM25Engine, BM25Engine]:
        docs_m = []
        docs_f = []
        docs_n = []
        for sid in skill_ids:
            p = self.canonical_profiles_95[sid]
            meta_toks = (
                self.v5_meta_skills[sid]["enriched_tokens"]
                if (self.use_enriched_meta and self.v5_meta_skills is not None)
                else self.v4_meta_skills[sid]["refined_tokens"]
            )
            docs_m.append((sid, meta_toks))
            docs_f.append((sid, tokenize(p["full_profile_text"])))
            docs_n.append((sid, tokenize(p["name"]) + tokenize(p["id"])))

        em, ef, en = BM25Engine(1.2, 0.75), BM25Engine(1.2, 0.75), BM25Engine(1.2, 0.75)
        em.fit(docs_m)
        ef.fit(docs_f)
        en.fit(docs_n)
        return em, ef, en

    @classmethod
    def from_experiment_config(
        cls, config_path: str, exp_id: str, **overrides
    ) -> "TheCommandmentRouterV5":
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        if exp_id not in cfg["experiments"]:
            raise ValueError(f"Unknown experiment ID: {exp_id}")
        exp = cfg["experiments"][exp_id]
        kwargs = {
            "use_enriched_meta": exp.get("use_enriched_meta", False),
            "use_synonyms": exp.get("use_synonyms", False),
            "use_decomposition": exp.get("use_decomposition", False),
            "use_hierarchy": exp.get("use_hierarchy", False),
            "sub_aspect_weight": exp.get("sub_aspect_weight", 0.8),
            "tau_meta": exp.get("tau_meta", 9.0),
            "consensus_meta_min": exp.get("consensus_meta_min", 6.0),
            "full_consensus_min": exp.get("full_consensus_min", 12.0),
            "expanded_gate": exp.get("expanded_gate", False),
        }
        kwargs.update(overrides)
        return cls(**kwargs)

    def _check_external_provider_suppression(self, text_lower: str) -> bool:
        detected = []
        for prov, terms in self.EXTERNAL_PROVIDERS.items():
            for t in terms:
                if re.search(r"\b" + re.escape(t) + r"\b", text_lower):
                    detected.append(prov)
                    break
        has_gcp = any(
            re.search(r"\b" + re.escape(t) + r"\b", text_lower) for t in self.GCP_TERMS
        )
        if has_gcp:
            detected.append("gcp")
        if len(set(detected)) >= 2:
            return False
        if detected and not has_gcp:
            return True
        return False

    def _detect_intent_rules(self, text_lower: str) -> list[str]:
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
            "spanner vs alloydb", "bigquery partition limits", "bigquery partitioning"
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
        return list(dict.fromkeys(skills))

    def _evaluate_gate_from_scores(
        self,
        top_m_sc: float,
        top_f_sc: float,
        top1_m: str | None,
        top1_f: str | None,
        intent_skills: list[str],
        is_embedded_non_js: bool,
        has_gsd_intent: bool,
    ) -> tuple[bool, bool, bool, bool]:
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
        if not has_gsd_intent and top1_m in self.GSD_SKILLS:
            meta_active = False
            consensus_active = False
        gate_active = rule_active or meta_active or consensus_active
        return gate_active, rule_active, meta_active, consensus_active

    def _retrieve_aspect_list_hierarchical(
        self, q_tokens: list[str], has_gsd_intent: bool
    ) -> list[str]:
        em_gen, ef_gen, en_gen = self.gen_engines
        l_gen, rm_gen = aspect_channel_fusion_top_k(
            em_gen.score_query(q_tokens),
            ef_gen.score_query(q_tokens),
            en_gen.score_query(q_tokens),
            top_k=self.top_k,
            k=self.rrf_k,
        )
        if has_gsd_intent:
            em_gsd, ef_gsd, en_gsd = self.gsd_engines
            l_gsd, rm_gsd = aspect_channel_fusion_top_k(
                em_gsd.score_query(q_tokens),
                ef_gsd.score_query(q_tokens),
                en_gsd.score_query(q_tokens),
                top_k=self.top_k,
                k=self.rrf_k,
            )
            local_rm = {**rm_gen, **rm_gsd}
        else:
            l_gsd = []
            local_rm = rm_gen

        merged_top_k, _, _ = merge_disjoint_families(
            l_gsd,
            l_gen,
            has_gsd_intent=has_gsd_intent,
            local_meta_ranks=local_rm,
            w_gsd=Fraction(1),
            w_gen=Fraction(1),
            top_k=self.top_k,
            k=self.rrf_k,
        )
        return merged_top_k

    def _retrieve_aspect_list_global(self, q_tokens: list[str]) -> tuple[list[str], list[dict], list[dict], list[dict]]:
        res_m = self.engine_meta_global.score_query(q_tokens)
        res_f = self.engine_full_global.score_query(q_tokens)
        res_n = self.engine_name_global.score_query(q_tokens)
        aspect_ids, _ = aspect_channel_fusion_top_k(
            res_m, res_f, res_n, top_k=self.top_k, k=self.rrf_k
        )
        return aspect_ids, res_m, res_f, res_n

    def _route_core(self, query_text: str, collect_diagnostics: bool = False) -> tuple[dict, dict | None]:
        text_lower = query_text.lower()
        q_tok_raw = tokenize(query_text)

        suppress_gcp = self._check_external_provider_suppression(text_lower)
        intent_skills = self._detect_intent_rules(text_lower)

        non_gcp_rules = [s for s in intent_skills if s not in self.GCP_SKILLS]
        if suppress_gcp and not non_gcp_rules:
            out = {
                "decision": "ABSTAIN",
                "top8": [],
                "effective_score": 0.0,
                "gate_active": False,
                "reason": "EXTERNAL_PROVIDER_UNSUPPORTED",
            }
            if collect_diagnostics:
                diag = {
                    "aspect_mode": "SKIPPED",
                    "M": 0,
                    "decomp_reason": "EXTERNAL_PROVIDER_EARLY_ABSTAIN",
                    "fired_synonyms_q0": [],
                    "has_gsd_intent": False,
                    "suppress_gcp": True,
                    "gate_scores": {"top_m_sc": 0.0, "top_f_sc": 0.0, "top1_m": None, "top1_f": None},
                    "expanded_gate_counterfactual": None,
                    "stages": {
                        "1_meta_top10": [],
                        "1_full_top10": [],
                        "1_name_top10": [],
                        "2_dense_empty": [],
                        "3_raw_union": [],
                        "4_full_fused": [],
                        "4_fused_top16": [],
                        "5_raw_top8_counterfactual": [],
                        "6_postgate_top8_counterfactual": [],
                        "7_final_top8": [],
                    },
                    "secondary_only_candidates": [],
                    "secondary_only_starved": [],
                    "secondary_only_retained_top8": [],
                }
            else:
                diag = None
            return out, diag

        is_embedded_non_js = any(
            w in text_lower
            for w in ["embedded", "firmware", "cortex", "microcontroller", "micro-controller"]
        ) and not any(w in text_lower for w in ["javascript", "node", "v8", "browser"])

        has_gsd_intent = any(
            k in text_lower
            for k in [
                "gsd", "milestone", "roadmap", "task wave", "task waves",
                "execution plan", "plan-phase", "execute-phase",
            ]
        )

        fired_syn_q0 = []
        if self.use_synonyms:
            q_tok_q0_retrieval, fired_syn_q0 = expand_synonyms(query_text, self.synonym_rules)
        else:
            q_tok_q0_retrieval = q_tok_raw

        # Gate evaluation on raw Q0 unless expanded_gate=True is explicitly enabled
        gate_q_tokens = q_tok_q0_retrieval if (self.use_synonyms and self.expanded_gate) else q_tok_raw
        res_m_gate = self.engine_meta_global.score_query(gate_q_tokens)
        res_f_gate = self.engine_full_global.score_query(gate_q_tokens)
        top_m_sc = res_m_gate[0]["score"] if res_m_gate else 0.0
        top_f_sc = res_f_gate[0]["score"] if res_f_gate else 0.0
        top1_m = res_m_gate[0]["doc_id"] if res_m_gate else None
        top1_f = res_f_gate[0]["doc_id"] if res_f_gate else None

        gate_active, rule_active, meta_active, consensus_active = self._evaluate_gate_from_scores(
            top_m_sc, top_f_sc, top1_m, top1_f, intent_skills, is_embedded_non_js, has_gsd_intent
        )

        # Fast-path early exit when gate closed and diagnostics not requested
        if not gate_active and not collect_diagnostics:
            return (
                {
                    "decision": "ABSTAIN",
                    "top8": [],
                    "effective_score": top_m_sc,
                    "gate_active": False,
                    "reason": "GATE_CLOSED",
                },
                None,
            )

        # Decomposition
        if self.use_decomposition:
            decomp = decompose_query(query_text)
        else:
            decomp = {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "DISABLED"}

        m_count = decomp["M"]
        diag = {} if collect_diagnostics else None

        # Pre-gate counterfactual & retrieval execution according to exact Routing Matrix (Spec §6.1)
        if m_count == 0:
            if self.use_hierarchy:
                # Hierarchy active -> M=0 retains hierarchy (AMD-D1-B / AMD-D7-A), rule_bonus=1/6
                l0 = self._retrieve_aspect_list_hierarchical(q_tok_q0_retrieval, has_gsd_intent)
                fused = nmarrf_fuse_and_filter(
                    aspect_lists=[l0],
                    aspect_weights=[Fraction(1)],
                    intent_skills=intent_skills,
                    has_gsd_intent=has_gsd_intent,
                    is_embedded_non_js=is_embedded_non_js,
                    suppress_gcp=suppress_gcp,
                    gsd_skills=self.GSD_SKILLS,
                    gcp_skills=self.GCP_SKILLS,
                    rule_bonus=self.rule_bonus,
                    k=self.rrf_k,
                )
                shortlist = fused["filtered_ranked_ids"]
                raw_ranked = fused["raw_ranked_ids"]
                union_pool = fused["union_pool"]
                l_meta_top10 = [c["doc_id"] for c in self.engine_meta_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]
                l_full_top10 = [c["doc_id"] for c in self.engine_full_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]
                l_name_top10 = [c["doc_id"] for c in self.engine_name_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]
            else:
                # Global unpartitioned v4-parity ranking (E-0, E-1, E-2, unsplit E-3, unsplit E-5 no-D7)
                if gate_q_tokens == q_tok_q0_retrieval:
                    res_m_ret = res_m_gate
                    res_f_ret = res_f_gate
                else:
                    res_m_ret = self.engine_meta_global.score_query(q_tok_q0_retrieval)
                    res_f_ret = self.engine_full_global.score_query(q_tok_q0_retrieval)
                res_n_ret = self.engine_name_global.score_query(q_tok_q0_retrieval)

                shortlist, raw_ranked = channel_rrf_v4_global(
                    res_m=res_m_ret,
                    res_f=res_f_ret,
                    res_n=res_n_ret,
                    intent_skills=intent_skills,
                    has_gsd_intent=has_gsd_intent,
                    is_embedded_non_js=is_embedded_non_js,
                    suppress_gcp=suppress_gcp,
                    gsd_skills=self.GSD_SKILLS,
                    gcp_skills=self.GCP_SKILLS,
                    k=self.rrf_k,
                )
                union_pool = sorted(
                    {c["doc_id"] for c in res_m_ret if c["score"] > 0}
                    | {c["doc_id"] for c in res_f_ret if c["score"] > 0}
                    | {c["doc_id"] for c in res_n_ret if c["score"] > 0}
                )
                fused = {"secondary_only_candidates": [], "secondary_only_starved": [], "secondary_only_retained_top8": []}
                l_meta_top10 = [c["doc_id"] for c in res_m_ret[:10] if c["score"] > 0]
                l_full_top10 = [c["doc_id"] for c in res_f_ret[:10] if c["score"] > 0]
                l_name_top10 = [c["doc_id"] for c in res_n_ret[:10] if c["score"] > 0]
        else:
            # Split query M=2: build L_0 (anchor), L_1, L_2 (Top-15 each)
            sub_tok_lists = [q_tok_q0_retrieval]
            for sub_q in decomp["aspects"]:
                if self.use_synonyms:
                    stoks, _ = expand_synonyms(sub_q, self.synonym_rules)
                else:
                    stoks = tokenize(sub_q)
                sub_tok_lists.append(stoks)

            aspect_lists = []
            for j, a_toks in enumerate(sub_tok_lists):
                if self.use_hierarchy:
                    l_j = self._retrieve_aspect_list_hierarchical(a_toks, has_gsd_intent)
                else:
                    if j == 0 and gate_q_tokens == q_tok_q0_retrieval:
                        res_m_j = res_m_gate
                        res_f_j = res_f_gate
                        res_n_j = self.engine_name_global.score_query(a_toks)
                        l_j, _ = aspect_channel_fusion_top_k(res_m_j, res_f_j, res_n_j, top_k=self.top_k, k=self.rrf_k)
                    else:
                        l_j, res_m_j, res_f_j, res_n_j = self._retrieve_aspect_list_global(a_toks)
                    if j == 0 and collect_diagnostics:
                        l_meta_top10 = [c["doc_id"] for c in res_m_j[:10] if c["score"] > 0]
                        l_full_top10 = [c["doc_id"] for c in res_f_j[:10] if c["score"] > 0]
                        l_name_top10 = [c["doc_id"] for c in res_n_j[:10] if c["score"] > 0]
                aspect_lists.append(l_j)

            if self.use_hierarchy and collect_diagnostics:
                l_meta_top10 = [c["doc_id"] for c in self.engine_meta_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]
                l_full_top10 = [c["doc_id"] for c in self.engine_full_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]
                l_name_top10 = [c["doc_id"] for c in self.engine_name_global.score_query(q_tok_q0_retrieval)[:10] if c["score"] > 0]

            fused = nmarrf_fuse_and_filter(
                aspect_lists=aspect_lists,
                aspect_weights=[Fraction(1), self.sub_aspect_weight, self.sub_aspect_weight],
                intent_skills=intent_skills,
                has_gsd_intent=has_gsd_intent,
                is_embedded_non_js=is_embedded_non_js,
                suppress_gcp=suppress_gcp,
                gsd_skills=self.GSD_SKILLS,
                gcp_skills=self.GCP_SKILLS,
                rule_bonus=self.rule_bonus,
                k=self.rrf_k,
            )
            shortlist = fused["filtered_ranked_ids"]
            raw_ranked = fused["raw_ranked_ids"]
            union_pool = fused["union_pool"]

        if collect_diagnostics:
            exp_gate_diag = None
            if self.use_synonyms:
                res_m_exp = self.engine_meta_global.score_query(q_tok_q0_retrieval)
                res_f_exp = self.engine_full_global.score_query(q_tok_q0_retrieval)
                em_sc = res_m_exp[0]["score"] if res_m_exp else 0.0
                ef_sc = res_f_exp[0]["score"] if res_f_exp else 0.0
                e1_m = res_m_exp[0]["doc_id"] if res_m_exp else None
                e1_f = res_f_exp[0]["doc_id"] if res_f_exp else None
                eg_active, _, _, _ = self._evaluate_gate_from_scores(
                    em_sc, ef_sc, e1_m, e1_f, intent_skills, is_embedded_non_js, has_gsd_intent
                )
                exp_gate_diag = {
                    "gate_active_expanded": eg_active,
                    "top_m_sc_expanded": em_sc,
                    "top_f_sc_expanded": ef_sc,
                }

            diag = {
                "aspect_mode": decomp["mode"],
                "M": m_count,
                "decomp_reason": decomp["reason"],
                "fired_synonyms_q0": fired_syn_q0,
                "has_gsd_intent": has_gsd_intent,
                "suppress_gcp": suppress_gcp,
                "gate_scores": {"top_m_sc": top_m_sc, "top_f_sc": top_f_sc, "top1_m": top1_m, "top1_f": top1_f},
                "expanded_gate_counterfactual": exp_gate_diag,
                "stages": {
                    "1_meta_top10": l_meta_top10,
                    "1_full_top10": l_full_top10,
                    "1_name_top10": l_name_top10,
                    "2_dense_empty": [],
                    "3_raw_union": union_pool,
                    "4_full_fused": raw_ranked,
                    "4_fused_top16": raw_ranked[:16],
                    "5_raw_top8_counterfactual": raw_ranked[:8],
                    "6_postgate_top8_counterfactual": (raw_ranked[:8] if gate_active else []),
                    "7_final_top8": (shortlist[:8] if gate_active else []),
                },
                "secondary_only_candidates": fused.get("secondary_only_candidates", []),
                "secondary_only_starved": fused.get("secondary_only_starved", []),
                "secondary_only_retained_top8": fused.get("secondary_only_retained_top8", []),
            }

        if not gate_active:
            return (
                {
                    "decision": "ABSTAIN",
                    "top8": [],
                    "effective_score": top_m_sc,
                    "gate_active": False,
                    "reason": "GATE_CLOSED",
                },
                diag,
            )

        if not shortlist:
            return (
                {
                    "decision": "ABSTAIN",
                    "top8": [],
                    "effective_score": top_m_sc,
                    "gate_active": True,
                    "reason": "ALL_CANDIDATES_SUPPRESSED",
                },
                diag,
            )

        effective_score = max(top_m_sc, 15.0 if rule_active else top_f_sc)
        return (
            {
                "decision": "ROUTE",
                "top8": shortlist[:8],
                "effective_score": effective_score,
                "gate_active": True,
                "reason": "RULE" if rule_active else ("CONSENSUS" if consensus_active else "META"),
            },
            diag,
        )

    def route(self, query_text: str) -> dict:
        """Public routing interface preserving exact Router v4 5-key output contract."""
        res, _ = self._route_core(query_text, collect_diagnostics=False)
        return res

    def route_with_diagnostics(self, query_text: str) -> tuple[dict, dict]:
        """Diagnostic routing interface returning (public_output, stage_telemetry)."""
        return self._route_core(query_text, collect_diagnostics=True)
