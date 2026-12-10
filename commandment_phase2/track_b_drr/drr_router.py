#!/usr/bin/env python3
"""
drr_router.py
Isolated Track B DRR B0-B2 Router supporting factorial evaluation across:
- B0: original gate, original metadata, RRF
- B1: original gate, enriched metadata, RRF
- B2-A: original gate, original metadata, score-aware fusion
- B2-B: original gate, enriched metadata, score-aware fusion

Zero runtime writes, zero network calls, zero gate re-evaluation.
"""

import json
import os

from drr_fusion import (
    load_enriched_metadata_engine,
    rrf_fusion_v4,
    score_aware_fusion,
)
from drr_gate import ImmutableGateEngine


class TheCommandmentDRRRouter:
    """Isolated deterministic DRR router for Track B B0, B1, B2-A, and B2-B."""

    SUPPORTED_CONFIGS = ("B0", "B1", "B2-A", "B2-B")

    def __init__(
        self,
        config_id: str = "B0",
        *,
        config_path: str | None = None,
        shared_gate: ImmutableGateEngine | None = None,
    ):
        if config_id not in self.SUPPORTED_CONFIGS:
            raise ValueError(
                f"Unsupported config_id {config_id!r}; expected one of {self.SUPPORTED_CONFIGS}"
            )
        self.config_id = config_id

        drr_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(drr_dir, "..", ".."))
        if config_path is None:
            config_path = os.path.join(drr_dir, "drr_config.json")

        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        self.config_spec = cfg["configurations"][config_id]
        self.retrieval_metadata = self.config_spec["retrieval_metadata"]
        self.fusion_mode = self.config_spec["fusion_mode"]
        gate_params = cfg["frozen_gate_parameters"]
        inputs = cfg["inputs"]

        profiles_path = os.path.join(root_dir, inputs["profiles_97_path"].replace("/", os.sep))
        v4_meta_path = os.path.join(root_dir, inputs["v4_metadata_path"].replace("/", os.sep))
        v5_meta_path = os.path.join(root_dir, inputs["v5_enriched_metadata_path"].replace("/", os.sep))

        if shared_gate is not None:
            self.gate = shared_gate
        else:
            self.gate = ImmutableGateEngine(
                profiles_97_path=profiles_path,
                v4_metadata_path=v4_meta_path,
                tau_meta=gate_params["tau_meta"],
                consensus_meta_min=gate_params["consensus_meta_min"],
                full_consensus_min=gate_params["full_consensus_min"],
                expected_profiles_sha256=inputs.get("profiles_97_sha256"),
                expected_v4_meta_sha256=inputs.get("v4_metadata_sha256"),
            )

        self.rrf_k = int(gate_params["rrf_k"])
        self.enriched_meta_sha256 = None
        if self.retrieval_metadata == "enriched":
            self.engine_meta_retrieval, self.enriched_meta_sha256 = load_enriched_metadata_engine(
                v5_meta_path,
                self.gate.valid_skill_ids,
                expected_sha256=inputs.get("v5_enriched_metadata_sha256"),
            )
        elif self.retrieval_metadata == "original":
            self.engine_meta_retrieval = None
        else:
            raise ValueError(f"Unknown retrieval_metadata mode: {self.retrieval_metadata!r}")

    def _route_core(self, query_text: str, *, collect_diagnostics: bool) -> tuple[dict, dict | None]:
        snap = self.gate.evaluate_gate(query_text)

        if not snap.gate_active:
            assert snap.early_return is not None
            out = dict(snap.early_return)
            if not collect_diagnostics:
                return out, None
            diag = {
                "config_id": self.config_id,
                "gate_active": False,
                "gate_reason": snap.gate_reason,
                "rule_active": snap.rule_active,
                "meta_active": snap.meta_active,
                "consensus_active": snap.consensus_active,
                "top_m_sc_orig": snap.top_m_sc,
                "top_f_sc_orig": snap.top_f_sc,
                "fusion_mode": self.fusion_mode,
                "retrieval_metadata": self.retrieval_metadata,
            }
            return out, diag

        assert snap.res_f_orig is not None
        res_f = snap.res_f_orig
        res_n = self.gate.engine_name_orig.score_query(snap.raw_tokens)
        if self.retrieval_metadata == "original":
            assert snap.res_m_orig is not None
            res_m = snap.res_m_orig
        else:
            assert self.engine_meta_retrieval is not None
            res_m = self.engine_meta_retrieval.score_query(snap.raw_tokens)

        if self.fusion_mode == "rrf":
            top8, f_diag = rrf_fusion_v4(
                res_m,
                res_f,
                res_n,
                intent_skills=snap.intent_skills,
                valid_skill_ids=self.gate.valid_skill_ids,
                has_gsd_intent=snap.has_gsd_intent,
                is_embedded_non_js=snap.is_embedded_non_js,
                suppress_gcp=snap.suppress_gcp,
                k=self.rrf_k,
                collect_diagnostics=collect_diagnostics,
            )
        elif self.fusion_mode == "score_aware":
            top8, f_diag = score_aware_fusion(
                res_m,
                res_f,
                res_n,
                intent_skills=snap.intent_skills,
                valid_skill_ids=self.gate.valid_skill_ids,
                has_gsd_intent=snap.has_gsd_intent,
                is_embedded_non_js=snap.is_embedded_non_js,
                suppress_gcp=snap.suppress_gcp,
                collect_diagnostics=collect_diagnostics,
            )
        else:
            raise ValueError(f"Unsupported fusion_mode: {self.fusion_mode!r}")

        if not top8:
            out = {
                "decision": "ABSTAIN",
                "top8": [],
                "effective_score": snap.top_m_sc,
                "gate_active": True,
                "reason": "ALL_CANDIDATES_SUPPRESSED",
            }
        else:
            out = {
                "decision": "ROUTE",
                "top8": top8,
                "effective_score": max(snap.top_m_sc, 15.0 if snap.rule_active else snap.top_f_sc),
                "gate_active": True,
                "reason": snap.gate_reason,
            }

        if not collect_diagnostics:
            return out, None

        assert f_diag is not None
        diag = {
            "config_id": self.config_id,
            "gate_active": True,
            "gate_reason": snap.gate_reason,
            "rule_active": snap.rule_active,
            "meta_active": snap.meta_active,
            "consensus_active": snap.consensus_active,
            "top_m_sc_orig": snap.top_m_sc,
            "top_f_sc_orig": snap.top_f_sc,
            "retrieval_metadata": self.retrieval_metadata,
            **f_diag,
        }
        return out, diag

    def route_with_diagnostics(self, query_text: str) -> tuple[dict, dict]:
        """Diagnostic routing interface returning (public_output, diagnostics)."""
        out, diag = self._route_core(query_text, collect_diagnostics=True)
        assert diag is not None
        return out, diag

    def route(self, query_text: str) -> dict:
        """Public 5-key routing contract identical to Router v4."""
        out, _ = self._route_core(query_text, collect_diagnostics=False)
        return out
