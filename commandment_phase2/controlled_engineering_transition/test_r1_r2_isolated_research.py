"""Mandatory synthetic verification tests for isolated Workstream B (R1 / R2).

Uses synthetic catalogs ONLY. Verifies all 9 required checks:
1. Duplicate canonical IDs rejected cleanly.
2. Deterministic canonical document construction (order invariance).
3. Empty fields handled safely.
4. Global vs channel-specific IDF divergence (R2-Control vs R1).
5. Pre-saturation (R2-Treatment) vs post-saturation (R2-Control) scoring.
6. Repeated cross-field evidence attenuation under pre-saturation BM25F.
7. Deterministic ordering & exact tie-breaking.
8. Frozen gate and rule-priority contract preservation across all 4 cells.
9. Pure Python stdlib-only dependencies & zero Router v4/v5/DRR imports.
"""

from __future__ import annotations

import ast
from pathlib import Path
import random
import sys
import unittest

import r1_r2_isolated_research as r12


def _make_synthetic_dataset(shuffle_seed: int = 0) -> tuple:
    # 5 canonical records including empty field, gsd skill, gcp skill, repeated spam doc, and focused doc
    canon = [
        r12.SyntheticSkillRecord(
            doc_id="skill-deploy-spam",
            meta_tokens=("deploy",),
            full_tokens=("deploy",),
            name_tokens=("deploy",),
        ),
        r12.SyntheticSkillRecord(
            doc_id="skill-deploy-focused",
            meta_tokens=("deploy", "canary"),
            full_tokens=("deploy", "bluegreen", "rollout"),
            name_tokens=("deploy", "bluegreen"),
        ),
        r12.SyntheticSkillRecord(
            doc_id="skill-empty-name",
            meta_tokens=("pdf", "invoice", "extract"),
            full_tokens=("pdf", "extract", "tables", "ocr"),
            name_tokens=(),  # Empty field edge case
        ),
        r12.SyntheticSkillRecord(
            doc_id="gsd-plan-phase",
            meta_tokens=("phase", "plan", "roadmap"),
            full_tokens=("phase", "plan", "roadmap", "verify"),
            name_tokens=("gsd", "plan", "phase"),
            is_gsd=True,
        ),
        r12.SyntheticSkillRecord(
            doc_id="gcloud",
            meta_tokens=("gcloud", "storage", "compute"),
            full_tokens=("gcloud", "gcp", "storage", "bucket"),
            name_tokens=("gcloud",),
            is_gcp=True,
        ),
    ]
    if shuffle_seed:
        rng = random.Random(shuffle_seed)
        canon = list(canon)
        rng.shuffle(canon)

    # Historical B2-A control contains duplicate entry in full & name channels for skill-deploy-spam
    orig_meta = [(r.doc_id, r.meta_tokens) for r in canon]
    orig_full = [(r.doc_id, r.full_tokens) for r in canon] + [("skill-deploy-spam", ("deploy", "extra"))]
    orig_name = [(r.doc_id, r.name_tokens) for r in canon] + [("skill-deploy-spam", ("deploy",))]

    return orig_meta, orig_full, orig_name, canon


class TestR1R2IsolatedResearch(unittest.TestCase):
    def test_1_duplicate_canonical_ids_rejected(self) -> None:
        dup = r12.SyntheticSkillRecord("skill-a", ("pdf",), ("pdf",), ("pdf",))
        with self.assertRaises(ValueError):
            r12.build_canonical_corpus([dup, dup])

    def test_2_and_7_deterministic_canonical_construction_and_tie_breaking(self) -> None:
        om1, of1, on1, c1 = _make_synthetic_dataset(shuffle_seed=0)
        om2, of2, on2, c2 = _make_synthetic_dataset(shuffle_seed=999)
        runner1 = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=om1,
            original_full_docs_with_possible_dups=of1,
            original_name_docs_with_possible_dups=on1,
            canonical_records=c1,
            gsd_ids=frozenset({"gsd-plan-phase"}),
            gcp_ids=frozenset({"gcloud"}),
        )
        runner2 = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=om2,
            original_full_docs_with_possible_dups=of2,
            original_name_docs_with_possible_dups=on2,
            canonical_records=c2,
            gsd_ids=frozenset({"gsd-plan-phase"}),
            gcp_ids=frozenset({"gcloud"}),
        )
        self.assertEqual([r.doc_id for r in runner1.canonical], [r.doc_id for r in runner2.canonical])
        q = "roadmap plan phase deploy bluegreen"
        for cfg in ("R1", "R2-Control", "R2-Treatment"):
            self.assertEqual(runner1.route(q, config_id=cfg), runner2.route(q, config_id=cfg))

    def test_3_empty_fields_handled_without_division_error(self) -> None:
        empty_only = [
            r12.SyntheticSkillRecord("skill-z", (), (), ()),
            r12.SyntheticSkillRecord("skill-a", ("pdf",), ("pdf",), ()),
        ]
        runner = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=[(r.doc_id, r.meta_tokens) for r in empty_only],
            original_full_docs_with_possible_dups=[(r.doc_id, r.full_tokens) for r in empty_only],
            original_name_docs_with_possible_dups=[(r.doc_id, r.name_tokens) for r in empty_only],
            canonical_records=empty_only,
            rule_keyword_map={"pdf": "skill-a"},
        )
        self.assertEqual(runner.avgdl_canon["name"], 1.0)
        for cfg in runner.SUPPORTED_CONFIGS:
            out = runner.route("pdf document", config_id=cfg)
            self.assertIn("skill-a", out["top8"])

    def test_4_global_vs_channel_specific_idf_difference(self) -> None:
        # Rare term in name channel (df_name=1) vs common in meta/full (df_global=3)
        docs = [
            r12.SyntheticSkillRecord("d1", ("alpha",), ("beta",), ("gamma",)),
            r12.SyntheticSkillRecord("d2", ("gamma",), ("delta",), ("theta",)),
            r12.SyntheticSkillRecord("d3", ("omega",), ("gamma",), ("psi",)),
        ]
        runner = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=[(r.doc_id, r.meta_tokens) for r in docs],
            original_full_docs_with_possible_dups=[(r.doc_id, r.full_tokens) for r in docs],
            original_name_docs_with_possible_dups=[(r.doc_id, r.name_tokens) for r in docs],
            canonical_records=docs,
        )
        # In channel-specific name IDF (R1), "gamma" occurs in only 1/3 name docs -> higher IDF than meta (1/3) or global (3/3)
        self.assertGreater(runner.r1_name.idf["gamma"], runner.global_idf["gamma"])

    def test_5_and_6_pre_vs_post_saturation_repeated_cross_field_evidence(self) -> None:
        # Counterexample: 3-field single-term repetition ("deploy" in meta, full, name on d_spam)
        # vs matching two distinct terms ("deploy" + "bluegreen" on d_focus)
        docs = [
            r12.SyntheticSkillRecord("d_spam", ("deploy", "x1"), ("deploy", "y1"), ("deploy",)),
            r12.SyntheticSkillRecord("d_focus", ("deploy", "canary"), ("bluegreen", "canary"), ("focus",)),
            r12.SyntheticSkillRecord("d_pad1", ("k1", "k2"), ("m1", "m2"), ("n1",)),
            r12.SyntheticSkillRecord("d_pad2", ("k3", "k4"), ("m3", "m4"), ("n2",)),
            r12.SyntheticSkillRecord("d_pad3", ("k5", "k6"), ("m5", "m6"), ("n3",)),
        ]
        runner = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=[(r.doc_id, r.meta_tokens) for r in docs],
            original_full_docs_with_possible_dups=[(r.doc_id, r.full_tokens) for r in docs],
            original_name_docs_with_possible_dups=[(r.doc_id, r.name_tokens) for r in docs],
            canonical_records=docs,
            rule_keyword_map={"deploy": "d_pad1"},  # force gate open without dictating winner between spam/focus
        )
        ctrl = runner.route("deploy bluegreen", config_id="R2-Control")["top8"]
        trt = runner.route("deploy bluegreen", config_id="R2-Treatment")["top8"]
        # Note rule lock d_pad1 is slot 0; check exact flip between d_focus and d_spam:
        # Post-saturation (R2-Control) gives 3x saturation credit to repeated "deploy" -> d_spam > d_focus;
        # Pre-saturation (R2-Treatment) bounds single-term repetition -> d_focus > d_spam!
        self.assertLess(ctrl.index("d_spam"), ctrl.index("d_focus"))
        self.assertLess(trt.index("d_focus"), trt.index("d_spam"))

    def test_8_frozen_gate_and_rule_priority_preserved_across_all_4_configs(self) -> None:
        om, of, on, canon = _make_synthetic_dataset(shuffle_seed=0)
        runner = r12.IsolatedR1R2ExperimentRunner(
            original_meta_docs=om,
            original_full_docs_with_possible_dups=of,
            original_name_docs_with_possible_dups=on,
            canonical_records=canon,
            rule_keyword_map={"pdf": "skill-empty-name", "phase": "gsd-plan-phase"},
            gsd_ids=frozenset({"gsd-plan-phase"}),
            gcp_ids=frozenset({"gcloud"}),
        )
        queries = [
            "Analyze AWS S3 bucket logs",        # Blocked external provider -> ABSTAIN
            "Write a short greeting message",    # Weak generic -> GATE_CLOSED
            "Extract pdf table and deploy",      # Rule lock skill-empty-name MUST stay index 0
            "Create roadmap phase milestone",    # GSD intent + rule gsd-plan-phase
        ]
        for q in queries:
            outs = [runner.route(q, config_id=cfg) for cfg in runner.SUPPORTED_CONFIGS]
            self.assertEqual(len({o["gate_active"] for o in outs}), 1)
            self.assertEqual(len({o["reason"] for o in outs}), 1)
            if "pdf" in q.lower():
                for o in outs:
                    self.assertEqual(o["top8"][0], "skill-empty-name")
            if "aws" in q.lower():
                for o in outs:
                    self.assertEqual(o["top8"], [])

    def test_9_stdlib_only_and_zero_production_imports(self) -> None:
        base = Path(__file__).resolve().parent
        forbidden = {"the_commandment_router_v4", "the_commandment_router_v5", "drr_gate", "drr_fusion", "drr_router", "score_router_v5"}
        for mod_name in ("trusted_eval_preflight.py", "r1_r2_isolated_research.py"):
            tree = ast.parse((base / mod_name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertIn(top, sys.stdlib_module_names, f"Non-stdlib import {top} in {mod_name}")
                        self.assertNotIn(top, forbidden)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    self.assertIn(top, sys.stdlib_module_names, f"Non-stdlib from-import {top} in {mod_name}")
                    self.assertNotIn(top, forbidden)


if __name__ == "__main__":
    unittest.main(verbosity=2)
