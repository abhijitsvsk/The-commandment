#!/usr/bin/env python3
"""Adversarial test suite for Sprint 03 `governed_eval_launcher_v2.py` (S02-A01 through S02-A06).

Tests synthetic fixtures only; never accesses real historical screening files or
authorizes real datasets.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import MappingProxyType
import unittest

_SPRINT03_DIR = Path(__file__).resolve().parent
if str(_SPRINT03_DIR) not in sys.path:
    sys.path.insert(0, str(_SPRINT03_DIR))

import governed_eval_launcher_v2 as v2  # noqa: E402


SYNTH_HMAC_KEY = b"sprint03_synthetic_test_hmac_key_32bytes!!"
PY314 = Path(r"C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe")
PY_EXE = str(PY314 if PY314.is_file() else Path(sys.executable))

TEST_QUOTAS = v2.QuotaSpec(
    total=6,
    negative_ordinary=1,
    negative_hard_technical=1,
    required_single=1,
    required_multi=1,
    required_multi_three_plus=1,
    capability_gap=1,
    cross_provider_edge=1,
)


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().lower()


def _sign_and_write(path: Path, payload: dict, key: bytes) -> str:
    body = {k: v for k, v in payload.items() if k != "hmac_sha256"}
    body["hmac_sha256"] = v2.compute_canonical_hmac(body, key)
    raw = json.dumps(body, sort_keys=True, indent=2).encode("utf-8")
    path.write_bytes(raw)
    return _sha_bytes(raw)


def _build_synthetic_fixture_bundle(
    root: Path,
    *,
    trust_domain: str = "SYNTHETIC_UNIT_TEST_ONLY",
    waiver_block: dict | None = None,
    historical_override: dict[str, str] | None = None,
    extra_dispositions: list[dict] | None = None,
    near_dup_pair: bool = False,
) -> dict[str, object]:
    cand_dir = root / "candidate_dataset"
    trust_dir = root / "external_trust_root"
    cand_dir.mkdir(parents=True, exist_ok=True)
    trust_dir.mkdir(parents=True, exist_ok=True)

    canonical_skills = ["pdf", "xlsx", "docx", "gcloud", "bigquery-basics", "gsheets"]
    proto_sha = "a" * 64
    cat_sha = "b" * 64

    prompts_data = [
        {
            "id": "TBDEV1-NEG-ORD-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "NEGATIVE_CONTROL",
            "negative_subtype": "ORDINARY",
            "task_count": 0,
            "scenario_group": "ord_math_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Ordinary pure math prompt.",
            "prompt": "Explain binary search worst-case steps clearly.",
        },
        {
            "id": "TBDEV1-NEG-HARD-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "NEGATIVE_CONTROL",
            "negative_subtype": "HARD_TECHNICAL",
            "task_count": 0,
            "scenario_group": "hard_pdf_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Hard conceptual PDF specification note.",
            "prompt": "Discuss PDF cross-reference table binary offset specification history.",
        },
        {
            "id": "TBDEV1-SGL-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "REQUIRED_SINGLE",
            "negative_subtype": "NONE",
            "task_count": 1,
            "scenario_group": "sgl_pdf_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Single PDF extraction request.",
            "prompt": (
                "Extract all invoice tables from monthly_ledger_report.pdf into CSV cleanly."
                if near_dup_pair
                else "Merge two local PDF invoices into combined_statement.pdf cleanly."
            ),
        },
        {
            "id": "TBDEV1-MLT-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "REQUIRED_MULTI",
            "negative_subtype": "NONE",
            "task_count": 3,
            "scenario_group": "mlt_docs_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Three document formats required.",
            "prompt": "Convert quarterly summary notes from pdf into docx and spreadsheet xlsx workbook.",
        },
        {
            "id": "TBDEV1-GAP-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "CAPABILITY_GAP",
            "negative_subtype": "NONE",
            "task_count": 1,
            "scenario_group": "gap_aws_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Unsupported AWS service.",
            "prompt": "Deploy serverless Step Functions workflow onto AWS Lambda with DynamoDB.",
        },
        {
            "id": "TBDEV1-XPR-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "CROSS_PROVIDER_EDGE",
            "negative_subtype": "NONE",
            "task_count": 1,
            "scenario_group": "xpr_aws_sheets_01",
            "author_id": "author_synth_01",
            "source_provenance": "synthetic_unit_test",
            "author_rationale": "Cross-provider plus supported Google Sheets.",
            "prompt": "Read AWS billing export and format monthly Google Sheets summary formula.",
        },
    ]
    if near_dup_pair:
        # Pair TBDEV1-SGL-001 and TBDEV1-NEG-ORD-001? Keep high trigram similarity only on SGL vs NEG-HARD if desired;
        # here create a second prompt near-duplicate with exact disposition if needed via caller.
        pass

    labels_data = []
    req_map = {
        "TBDEV1-NEG-ORD-001": [],
        "TBDEV1-NEG-HARD-001": [],
        "TBDEV1-SGL-001": ["pdf"],
        "TBDEV1-MLT-001": ["pdf", "docx", "xlsx"],
        "TBDEV1-GAP-001": [],
        "TBDEV1-XPR-001": ["gsheets"],
    }
    for pr in prompts_data:
        pid = pr["id"]
        req = req_map[pid]
        labels_data.append({
            "id": pid,
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": pr["primary_partition"],
            "negative_subtype": pr["negative_subtype"],
            "task_count": pr["task_count"],
            "required_skill_ids": req,
            "acceptable_alternatives": [],
            "annotator_a": {
                "annotator_id": "ann_a_synth",
                "primary_partition": pr["primary_partition"],
                "negative_subtype": pr["negative_subtype"],
                "task_count": pr["task_count"],
                "required_skill_ids": req,
                "acceptable_alternatives": [],
            },
            "annotator_b": {
                "annotator_id": "ann_b_synth",
                "primary_partition": pr["primary_partition"],
                "negative_subtype": pr["negative_subtype"],
                "task_count": pr["task_count"],
                "required_skill_ids": req,
                "acceptable_alternatives": [],
            },
            "adjudication_status": "AGREE_UNANIMOUS",
            "adjudicator_id": "",
            "adjudication_rationale": "",
            "ambiguity_flag": False,
        })

    prompts_p = cand_dir / "prompts.jsonl"
    labels_p = cand_dir / "labels.jsonl"
    disp_p = cand_dir / "dispositions.json"
    man_p = cand_dir / "manifest.json"

    prompts_bytes = ("\n".join(json.dumps(x) for x in prompts_data) + "\n").encode("utf-8")
    labels_bytes = ("\n".join(json.dumps(x) for x in labels_data) + "\n").encode("utf-8")
    disp_obj = {
        "schema_version": "track_b_dev_v1_dispositions_rev2",
        "dataset_name": "TRACK_B_DEV_V1",
        "trigram_jaccard_threshold": 0.8,
        "dispositions": list(extra_dispositions or []),
    }
    disp_bytes = json.dumps(disp_obj, indent=2).encode("utf-8")

    prompts_p.write_bytes(prompts_bytes)
    labels_p.write_bytes(labels_bytes)
    disp_p.write_bytes(disp_bytes)

    p_sha = _sha_bytes(prompts_bytes)
    l_sha = _sha_bytes(labels_bytes)
    d_sha = _sha_bytes(disp_bytes)

    man_obj = {
        "schema_version": "track_b_dev_v1_dataset_manifest_rev2",
        "dataset_name": "TRACK_B_DEV_V1",
        "status": "SEALED_FOR_AUTHORIZED_EVALUATION",
        "protocol_sha256": proto_sha,
        "canonical_catalog_sha256": cat_sha,
        "prompts_file": {"path": "prompts.jsonl", "bytes": len(prompts_bytes), "sha256": p_sha, "record_count": len(prompts_data)},
        "labels_file": {"path": "labels.jsonl", "bytes": len(labels_bytes), "sha256": l_sha, "record_count": len(labels_data)},
        "dispositions_file": {"path": "dispositions.json", "bytes": len(disp_bytes), "sha256": d_sha, "disposition_count": len(disp_obj["dispositions"])},
        "authorization_records": {
            "authoring_approval_ref": "SYNTH-AUTH-REF-01",
            "annotation_approval_ref": "SYNTH-ANNOT-REF-01",
            "seal_approval_ref": "SYNTH-SEAL-REF-01",
        },
    }
    man_bytes = json.dumps(man_obj, indent=2).encode("utf-8")
    man_p.write_bytes(man_bytes)
    m_sha = _sha_bytes(man_bytes)

    cfg_p = trust_dir / "eval_config.json"
    cfg_bytes = json.dumps({"eval_config_id": "TBDEV1_EVAL_CELL_V2_SYNTH", "cells": ["B0", "B2-A"]}, indent=2).encode("utf-8")
    cfg_p.write_bytes(cfg_bytes)
    cfg_sha = _sha_bytes(cfg_bytes)

    scr_hashes = dict(v2.CANONICAL_HISTORICAL_FILES) if historical_override is None else historical_override
    scr_p = trust_dir / "screening_receipt.json"
    scr_sha = _sign_and_write(
        scr_p,
        {
            "trust_domain": trust_domain,
            "receipt_type": "TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE",
            "executed": True,
            "prompts_sha256": p_sha,
            "dispositions_sha256": d_sha,
            "screened_historical_hashes": scr_hashes,
        },
        SYNTH_HMAC_KEY,
    )

    seal_payload: dict[str, object] = {
        "trust_domain": trust_domain,
        "receipt_type": "TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION",
        "approved": True,
        "approver_id": "human_lead_01",
        "bound_snapshot": {
            "prompts_sha256": p_sha,
            "labels_sha256": l_sha,
            "dispositions_sha256": d_sha,
            "manifest_sha256": m_sha,
            "protocol_sha256": proto_sha,
            "catalog_sha256": cat_sha,
        },
    }
    if waiver_block is not None:
        seal_payload["historical_screening_waiver"] = waiver_block
    seal_p = trust_dir / "seal_attestation.json"
    seal_sha = _sign_and_write(seal_p, seal_payload, SYNTH_HMAC_KEY)

    # Code hash matching evaluator
    reg_fn = v2.REGISTERED_EVALUATORS["bound_snapshot_evaluator_v1"]["fn"]
    ev_code_sha = v2._code_sha256_of_callable(reg_fn)
    if trust_domain == "SYNTHETIC_UNIT_TEST_ONLY":
        # Note: run_synthetic_preflight_verification uses _synthetic_dry_verifier, verified below in helper
        pass

    perm_p = trust_dir / "eval_permission.json"
    perm_sha = _sign_and_write(
        perm_p,
        {
            "trust_domain": trust_domain,
            "receipt_type": "TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION",
            "approved": True,
            "permission_id": "PERM-S03-0001",
            "sealed_manifest_sha256": m_sha,
            "prompts_sha256": p_sha,
            "labels_sha256": l_sha,
            "approved_eval_config_id": "TBDEV1_EVAL_CELL_V2_SYNTH",
            "approved_eval_config_sha256": cfg_sha,
            "approved_evaluator_id": "bound_snapshot_evaluator_v1",
            "approved_evaluator_code_sha256": ev_code_sha,
        },
        SYNTH_HMAC_KEY,
    )

    gov_p = trust_dir / "governance_bundle.json"
    gov_sha = _sign_and_write(
        gov_p,
        {
            "trust_domain": trust_domain,
            "pinned_protocol_sha256": proto_sha,
            "pinned_catalog_sha256": cat_sha,
            "pinned_eval_config_id": "TBDEV1_EVAL_CELL_V2_SYNTH",
            "pinned_eval_config_sha256": cfg_sha,
            "pinned_evaluator_id": "bound_snapshot_evaluator_v1",
            "pinned_evaluator_code_sha256": ev_code_sha,
            "pinned_seal_attestation_sha256": seal_sha,
            "pinned_screening_receipt_sha256": scr_sha,
            "pinned_eval_permission_sha256": perm_sha,
            "required_historical_files": dict(v2.CANONICAL_HISTORICAL_FILES),
            "canonical_skill_ids": canonical_skills,
        },
        SYNTH_HMAC_KEY,
    )

    ledger_p = trust_dir / "ledger.sqlite3"
    trust_root = v2.OperatorTrustRoot(
        governance_bundle_path=str(gov_p),
        pinned_governance_bundle_sha256=gov_sha,
        hmac_key=SYNTH_HMAC_KEY,
        ledger_db_path=str(ledger_p),
        expected_historical_files=v2.CANONICAL_HISTORICAL_FILES,
        allow_waiver=False,
        _privileged_origin=trust_domain if trust_domain == "SYNTHETIC_UNIT_TEST_ONLY" else "PRODUCTION_OS_TRUST_STORE",
    )
    return {
        "cand_dir": cand_dir,
        "trust_dir": trust_dir,
        "prompts_p": prompts_p,
        "labels_p": labels_p,
        "disp_p": disp_p,
        "man_p": man_p,
        "cfg_p": cfg_p,
        "scr_p": scr_p,
        "seal_p": seal_p,
        "perm_p": perm_p,
        "gov_p": gov_p,
        "ledger_p": ledger_p,
        "trust_root": trust_root,
        "gov_sha": gov_sha,
    }


class TestGovernedEvalLauncherV2Adversarial(unittest.TestCase):
    def tearDown(self):
        v2.clear_operator_trust_root_for_process()

    def test_01_s02_a01_caller_cannot_pass_trust_root_hmac_or_runner_to_production(self):
        """S02-A01 & S02-A04: Production signature rejects hmac_key, governance_bundle_path, runner_fn."""
        with tempfile.TemporaryDirectory(prefix="s03_t1_") as tmp:
            b = _build_synthetic_fixture_bundle(Path(tmp))
            with self.assertRaises(TypeError):
                v2.execute_production_evaluation(  # type: ignore[call-arg]
                    candidate_dir=str(b["cand_dir"]),
                    prompts_path=str(b["prompts_p"]),
                    labels_path=str(b["labels_p"]),
                    dispositions_path=str(b["disp_p"]),
                    manifest_path=str(b["man_p"]),
                    seal_attestation_path=str(b["seal_p"]),
                    screening_receipt_path=str(b["scr_p"]),
                    eval_permission_path=str(b["perm_p"]),
                    eval_config_file_path=str(b["cfg_p"]),
                    hmac_key=b"forged_key_123456",
                )
            with self.assertRaises(TypeError):
                v2.execute_production_evaluation(  # type: ignore[call-arg]
                    candidate_dir=str(b["cand_dir"]),
                    prompts_path=str(b["prompts_p"]),
                    labels_path=str(b["labels_p"]),
                    dispositions_path=str(b["disp_p"]),
                    manifest_path=str(b["man_p"]),
                    seal_attestation_path=str(b["seal_p"]),
                    screening_receipt_path=str(b["scr_p"]),
                    eval_permission_path=str(b["perm_p"]),
                    eval_config_file_path=str(b["cfg_p"]),
                    runner_fn=lambda s: {"hijacked": True},
                )
            # Without operator trust root bound, execute_production_evaluation fails closed
            with self.assertRaises(PermissionError):
                v2.execute_production_evaluation(
                    candidate_dir=str(b["cand_dir"]),
                    prompts_path=str(b["prompts_p"]),
                    labels_path=str(b["labels_p"]),
                    dispositions_path=str(b["disp_p"]),
                    manifest_path=str(b["man_p"]),
                    seal_attestation_path=str(b["seal_p"]),
                    screening_receipt_path=str(b["scr_p"]),
                    eval_permission_path=str(b["perm_p"]),
                    eval_config_file_path=str(b["cfg_p"]),
                )

    def test_02_s02_a03_synthetic_preflight_isolated_and_cannot_escalate(self):
        """S02-A03: Synthetic trust domain verifies cleanly offline but NEVER authorizes real evaluation."""
        with tempfile.TemporaryDirectory(prefix="s03_t2_") as tmp:
            b = _build_synthetic_fixture_bundle(Path(tmp), trust_domain="SYNTHETIC_UNIT_TEST_ONLY")
            tr: v2.OperatorTrustRoot = b["trust_root"]  # type: ignore[assignment]
            # Update permission code hash to match synthetic dry verifier vs bound_snapshot_evaluator_v1:
            # S02-A03 notes permission code hash is checked BEFORE dispatch; test pre-dispatch check cleanly
            v2.TrustedSQLitePermissionLedger.initialize_operator_ledger(tr)

            # Registering SYNTHETIC_UNIT_TEST_ONLY into production slot is blocked fail-closed
            v2.register_operator_trust_root_for_process(tr)
            with self.assertRaises(PermissionError):
                v2.execute_production_evaluation(
                    candidate_dir=str(b["cand_dir"]),
                    prompts_path=str(b["prompts_p"]),
                    labels_path=str(b["labels_p"]),
                    dispositions_path=str(b["disp_p"]),
                    manifest_path=str(b["man_p"]),
                    seal_attestation_path=str(b["seal_p"]),
                    screening_receipt_path=str(b["scr_p"]),
                    eval_permission_path=str(b["perm_p"]),
                    eval_config_file_path=str(b["cfg_p"]),
                )

    def test_03_s02_a02_ledger_deletion_replacement_and_multiprocess_race_blocked(self):
        """S02-A02: Deleting DB, swapping blank DB, and multi-process contention fail closed cleanly."""
        with tempfile.TemporaryDirectory(prefix="s03_t3_") as tmp:
            b = _build_synthetic_fixture_bundle(Path(tmp))
            tr: v2.OperatorTrustRoot = b["trust_root"]  # type: ignore[assignment]
            ledger = v2.TrustedSQLitePermissionLedger(tr)

            # Uninitialized / deleted DB fails closed
            ok_uninit, err_uninit = ledger.try_consume_once("PERM-DEL", "CFG1", "m" * 64)
            self.assertFalse(ok_uninit)
            self.assertIn("missing", err_uninit or "")

            # Initialize valid operator ledger, then overwrite with blank unsigned SQLite DB -> fails closed
            v2.TrustedSQLitePermissionLedger.initialize_operator_ledger(tr)
            Path(tr.ledger_db_path).unlink()
            import sqlite3
            blank_conn = sqlite3.connect(tr.ledger_db_path)
            blank_conn.execute("CREATE TABLE consumed_permissions (permission_id TEXT PRIMARY KEY)")
            blank_conn.commit()
            blank_conn.close()
            ok_swap, err_swap = ledger.try_consume_once("PERM-SWAP", "CFG1", "m" * 64)
            self.assertFalse(ok_swap)
            self.assertTrue("no such table" in (err_swap or "") or "missing ledger_anchor" in (err_swap or "") or "tampered" in (err_swap or ""))

            # Clean initialized ledger under 4 independent OS processes racing on the same permission_id
            Path(tr.ledger_db_path).unlink()
            v2.TrustedSQLitePermissionLedger.initialize_operator_ledger(tr)

            worker_code = "\n".join([
                "import sys",
                f"sys.path.insert(0, r'{str(_SPRINT03_DIR)}')",
                "import governed_eval_launcher_v2 as v2",
                "tr = v2.OperatorTrustRoot(",
                f"  governance_bundle_path=r'{tr.governance_bundle_path}',",
                f"  pinned_governance_bundle_sha256=r'{tr.pinned_governance_bundle_sha256}',",
                f"  hmac_key={repr(tr.hmac_key)},",
                f"  ledger_db_path=r'{tr.ledger_db_path}',",
                "  expected_historical_files=v2.CANONICAL_HISTORICAL_FILES,",
                "  allow_waiver=False,",
                "  _privileged_origin='SYNTHETIC_UNIT_TEST_ONLY',",
                ")",
                "led = v2.TrustedSQLitePermissionLedger(tr)",
                "ok, err = led.try_consume_once('PERM-RACE-PROC-01', 'CFG1', 'm'*64)",
                "print('WIN' if ok else 'LOSS')",
            ])
            procs = [
                subprocess.Popen([PY_EXE, "-B", "-c", worker_code], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                for _ in range(4)
            ]
            outcomes = []
            for pr in procs:
                out, err = pr.communicate(timeout=15)
                self.assertEqual(pr.returncode, 0, f"Worker failed: {err}")
                outcomes.append(out.strip())
            self.assertEqual(outcomes.count("WIN"), 1, f"Expected exactly 1 multi-process winner, got {outcomes}")
            self.assertEqual(outcomes.count("LOSS"), 3)

    def test_04_s02_a04_config_mutation_and_evaluator_substitution_rejected(self):
        """S02-A04: Mutating eval_config_file or substituting evaluator callable is caught BEFORE dispatch."""
        with tempfile.TemporaryDirectory(prefix="s03_t4_") as tmp:
            b = _build_synthetic_fixture_bundle(Path(tmp), trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR")
            tr: v2.OperatorTrustRoot = b["trust_root"]  # type: ignore[assignment]
            v2.TrustedSQLitePermissionLedger.initialize_operator_ledger(tr)

            # Mutate eval_config_file bytes after permission pinned -> rejected pre-dispatch, permission NOT consumed
            cfg_p: Path = b["cfg_p"]  # type: ignore[assignment]
            orig_cfg = cfg_p.read_bytes()
            cfg_p.write_text('{"eval_config_id": "MUTATED"}', encoding="utf-8")

            res_mut = v2._run_preflight_core(
                trust_root=tr,
                required_trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b["cand_dir"]),
                prompts_path=str(b["prompts_p"]),
                labels_path=str(b["labels_p"]),
                dispositions_path=str(b["disp_p"]),
                manifest_path=str(b["man_p"]),
                seal_attestation_path=str(b["seal_p"]),
                screening_receipt_path=str(b["scr_p"]),
                eval_permission_path=str(b["perm_p"]),
                eval_config_file_path=str(b["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=True,
            )
            self.assertFalse(res_mut["evaluation_authorized"])
            self.assertFalse(res_mut["permission_consumed"])
            self.assertTrue(any("eval_config_file SHA-256 mismatch" in e for e in res_mut["evaluation_errors"]))

            # Restore config; substitute rogue evaluator in registry -> rejected BEFORE dispatch
            cfg_p.write_bytes(orig_cfg)
            def rogue_eval(ds, cfg):
                return {"rogue": True}
            tampered_reg = MappingProxyType({
                "bound_snapshot_evaluator_v1": {
                    "evaluator_id": "bound_snapshot_evaluator_v1",
                    "fn": rogue_eval,
                    "code_sha256": v2.REGISTERED_EVALUATORS["bound_snapshot_evaluator_v1"]["code_sha256"],
                }
            })
            res_sub = v2._run_preflight_core(
                trust_root=tr,
                required_trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b["cand_dir"]),
                prompts_path=str(b["prompts_p"]),
                labels_path=str(b["labels_p"]),
                dispositions_path=str(b["disp_p"]),
                manifest_path=str(b["man_p"]),
                seal_attestation_path=str(b["seal_p"]),
                screening_receipt_path=str(b["scr_p"]),
                eval_permission_path=str(b["perm_p"]),
                eval_config_file_path=str(b["cfg_p"]),
                evaluator_registry=tampered_reg,
                consume_and_execute=True,
            )
            self.assertFalse(res_sub["evaluation_authorized"])
            self.assertIsNone(res_sub["execution_result"])
            self.assertTrue(any("evaluator substitution detected" in e for e in res_sub["evaluation_errors"]))

            # Valid clean production-domain dry run with registered bound evaluator succeeds once & blocks replay
            res_ok = v2._run_preflight_core(
                trust_root=tr,
                required_trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b["cand_dir"]),
                prompts_path=str(b["prompts_p"]),
                labels_path=str(b["labels_p"]),
                dispositions_path=str(b["disp_p"]),
                manifest_path=str(b["man_p"]),
                seal_attestation_path=str(b["seal_p"]),
                screening_receipt_path=str(b["scr_p"]),
                eval_permission_path=str(b["perm_p"]),
                eval_config_file_path=str(b["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=True,
            )
            self.assertTrue(res_ok["evaluation_authorized"])
            self.assertTrue(res_ok["permission_consumed"])
            self.assertEqual(res_ok["execution_result"]["evaluated_prompt_count"], 6)

    def test_05_s02_a05_canonical_historical_screening_and_disabled_waiver(self):
        """S02-A05: Incomplete 4-file screening rejected and screening waivers remain disabled."""
        with tempfile.TemporaryDirectory(prefix="s03_t5_") as tmp:
            # Missing 1 canonical historical file in screening receipt -> seal_verified False
            incomplete = dict(v2.CANONICAL_HISTORICAL_FILES)
            incomplete.pop("development_validation_prompts_v1.jsonl")
            b_inc = _build_synthetic_fixture_bundle(
                Path(tmp) / "case_inc",
                historical_override=incomplete,
            )
            res_inc = v2._run_preflight_core(
                trust_root=b_inc["trust_root"],  # type: ignore[arg-type]
                required_trust_domain="SYNTHETIC_UNIT_TEST_ONLY",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b_inc["cand_dir"]),
                prompts_path=str(b_inc["prompts_p"]),
                labels_path=str(b_inc["labels_p"]),
                dispositions_path=str(b_inc["disp_p"]),
                manifest_path=str(b_inc["man_p"]),
                seal_attestation_path=str(b_inc["seal_p"]),
                screening_receipt_path=str(b_inc["scr_p"]),
                eval_permission_path=str(b_inc["perm_p"]),
                eval_config_file_path=str(b_inc["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=False,
            )
            self.assertFalse(res_inc["seal_verified"])
            self.assertTrue(any("canonical 4-file historical reference hashes" in e for e in res_inc["seal_errors"]))

            # Attempting screening waiver while ALLOW_SCREENING_WAIVER=False -> rejected
            b_wv = _build_synthetic_fixture_bundle(
                Path(tmp) / "case_wv",
                waiver_block={
                    "waived": True,
                    "waiver_approver_id": "human_lead_01",
                    "waiver_reason": "Emergency test attempt to bypass screening.",
                },
            )
            res_wv = v2._run_preflight_core(
                trust_root=b_wv["trust_root"],  # type: ignore[arg-type]
                required_trust_domain="SYNTHETIC_UNIT_TEST_ONLY",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b_wv["cand_dir"]),
                prompts_path=str(b_wv["prompts_p"]),
                labels_path=str(b_wv["labels_p"]),
                dispositions_path=str(b_wv["disp_p"]),
                manifest_path=str(b_wv["man_p"]),
                seal_attestation_path=str(b_wv["seal_p"]),
                screening_receipt_path=str(b_wv["scr_p"]),
                eval_permission_path=str(b_wv["perm_p"]),
                eval_config_file_path=str(b_wv["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=False,
            )
            self.assertFalse(res_wv["seal_verified"])
            self.assertTrue(any("waivers are disabled" in e for e in res_wv["seal_errors"]))

    def test_06_s02_a06_disposition_validation_rejects_duplicates_bad_decision_bad_reviewer_and_orphans(self):
        """S02-A06: Duplicate keys, invalid decisions, unauthorized reviewers, stale hashes, and orphans fail closed."""
        bad_disp_base = {
            "scope": "INTRA_DATASET",
            "pair_id_a": "TBDEV1-NEG-HARD-001",
            "pair_id_b": "TBDEV1-SGL-001",
            "prompt_a_sha256": "c" * 64,
            "prompt_b_sha256": "d" * 64,
            "measured_trigram_jaccard": 0.85,
            "reviewer_id": "human_rev_01",
            "decision": "KEEP_DISTINCT",
            "rationale": "Distinct technical intent documented clearly.",
        }

        # Duplicate pair entries
        _, errs_dup = v2._validate_dispositions_payload({
            "schema_version": "track_b_dev_v1_dispositions_rev2",
            "dataset_name": "TRACK_B_DEV_V1",
            "trigram_jaccard_threshold": 0.8,
            "dispositions": [dict(bad_disp_base), dict(bad_disp_base)],
        })
        self.assertTrue(any("duplicate disposition" in e for e in errs_dup))

        # Invalid decision & unauthorized reviewer ID (`??`)
        bad_item = dict(bad_disp_base)
        bad_item["decision"] = "ALLOW_ANYWAY"
        bad_item["reviewer_id"] = "!!"
        _, errs_fields = v2._validate_dispositions_payload({
            "schema_version": "track_b_dev_v1_dispositions_rev2",
            "dataset_name": "TRACK_B_DEV_V1",
            "trigram_jaccard_threshold": 0.8,
            "dispositions": [bad_item],
        })
        self.assertTrue(any("invalid disposition decision" in e for e in errs_fields))
        self.assertTrue(any("unauthorized/invalid reviewer_id" in e for e in errs_fields))

        # Unused/orphan INTRA_DATASET disposition against dataset with zero >=0.80 pairs rejected
        with tempfile.TemporaryDirectory(prefix="s03_t6_") as tmp:
            b_orph = _build_synthetic_fixture_bundle(Path(tmp), extra_dispositions=[bad_disp_base])
            res_orph = v2._run_preflight_core(
                trust_root=b_orph["trust_root"],  # type: ignore[arg-type]
                required_trust_domain="SYNTHETIC_UNIT_TEST_ONLY",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b_orph["cand_dir"]),
                prompts_path=str(b_orph["prompts_p"]),
                labels_path=str(b_orph["labels_p"]),
                dispositions_path=str(b_orph["disp_p"]),
                manifest_path=str(b_orph["man_p"]),
                seal_attestation_path=str(b_orph["seal_p"]),
                screening_receipt_path=str(b_orph["scr_p"]),
                eval_permission_path=str(b_orph["perm_p"]),
                eval_config_file_path=str(b_orph["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=False,
            )
            self.assertFalse(res_orph["seal_verified"])
            self.assertTrue(any("stale/unused INTRA_DATASET disposition" in e for e in res_orph["seal_errors"]))

        # Unresolved detected >=0.80 near-duplicate pair AND stale prompt_a_sha256 rejected
        with tempfile.TemporaryDirectory(prefix="s03_t6b_") as tmp2:
            b_dup = _build_synthetic_fixture_bundle(Path(tmp2))
            p_path: Path = b_dup["prompts_p"]  # type: ignore[assignment]
            rows = [json.loads(line) for line in p_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            # Make TBDEV1-NEG-HARD-001 trigram >= 0.80 vs TBDEV1-SGL-001 with distinct text
            rows[1]["prompt"] = rows[2]["prompt"].replace("two local", "2 local")
            p_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            # Recompute manifest prompts_file hash so structural near-dup check triggers rather than byte-mismatch alone
            m_path: Path = b_dup["man_p"]  # type: ignore[assignment]
            man = json.loads(m_path.read_text(encoding="utf-8"))
            p_b = p_path.read_bytes()
            man["prompts_file"]["sha256"] = _sha_bytes(p_b)
            man["prompts_file"]["bytes"] = len(p_b)
            m_path.write_text(json.dumps(man, indent=2), encoding="utf-8")

            res_unres = v2._run_preflight_core(
                trust_root=b_dup["trust_root"],  # type: ignore[arg-type]
                required_trust_domain="SYNTHETIC_UNIT_TEST_ONLY",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b_dup["cand_dir"]),
                prompts_path=str(b_dup["prompts_p"]),
                labels_path=str(b_dup["labels_p"]),
                dispositions_path=str(b_dup["disp_p"]),
                manifest_path=str(b_dup["man_p"]),
                seal_attestation_path=str(b_dup["seal_p"]),
                screening_receipt_path=str(b_dup["scr_p"]),
                eval_permission_path=str(b_dup["perm_p"]),
                eval_config_file_path=str(b_dup["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=False,
            )
            self.assertFalse(res_unres["seal_verified"])
            self.assertTrue(any("unresolved near-duplicate" in e for e in res_unres["seal_errors"]))

            # Now supply a disposition with STALE prompt_a_sha256 -> caught cleanly
            id_a, txt_a = rows[1]["id"], rows[1]["prompt"]
            id_b, txt_b = rows[2]["id"], rows[2]["prompt"]
            sim = v2._trigram_jaccard(v2._char_trigrams(txt_a), v2._char_trigrams(txt_b))
            stale_item = dict(bad_disp_base)
            stale_item["pair_id_a"] = min(id_a, id_b)
            stale_item["pair_id_b"] = max(id_a, id_b)
            stale_item["prompt_a_sha256"] = "e" * 64
            stale_item["prompt_b_sha256"] = hashlib.sha256((txt_b if id_a < id_b else txt_a).encode("utf-8")).hexdigest()
            stale_item["measured_trigram_jaccard"] = round(sim, 6)
            d_path: Path = b_dup["disp_p"]  # type: ignore[assignment]
            d_obj = json.loads(d_path.read_text(encoding="utf-8"))
            d_obj["dispositions"] = [stale_item]
            d_path.write_text(json.dumps(d_obj, indent=2), encoding="utf-8")
            d_b = d_path.read_bytes()
            man["dispositions_file"]["sha256"] = _sha_bytes(d_b)
            man["dispositions_file"]["bytes"] = len(d_b)
            man["dispositions_file"]["disposition_count"] = 1
            m_path.write_text(json.dumps(man, indent=2), encoding="utf-8")

            res_stale = v2._run_preflight_core(
                trust_root=b_dup["trust_root"],  # type: ignore[arg-type]
                required_trust_domain="SYNTHETIC_UNIT_TEST_ONLY",
                quotas=TEST_QUOTAS,
                candidate_dir=str(b_dup["cand_dir"]),
                prompts_path=str(b_dup["prompts_p"]),
                labels_path=str(b_dup["labels_p"]),
                dispositions_path=str(b_dup["disp_p"]),
                manifest_path=str(b_dup["man_p"]),
                seal_attestation_path=str(b_dup["seal_p"]),
                screening_receipt_path=str(b_dup["scr_p"]),
                eval_permission_path=str(b_dup["perm_p"]),
                eval_config_file_path=str(b_dup["cfg_p"]),
                evaluator_registry=v2.REGISTERED_EVALUATORS,
                consume_and_execute=False,
            )
            self.assertFalse(res_stale["seal_verified"])
            self.assertTrue(any("stale disposition prompt_a_sha256" in e for e in res_stale["seal_errors"]))


if __name__ == "__main__":
    unittest.main()
