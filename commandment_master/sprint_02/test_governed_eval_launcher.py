#!/usr/bin/env python3
"""Adversarial synthetic test suite for Workstream B (`governed_eval_launcher.py`).

Tests all 11 mandatory adversarial attack surfaces using purely temporary synthetic fixtures.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import sys
import tempfile
import unittest

SPRINT02_DIR = os.path.dirname(os.path.abspath(__file__))
if SPRINT02_DIR not in sys.path:
    sys.path.insert(0, SPRINT02_DIR)

from governed_eval_launcher import (  # noqa: E402
    PRODUCTION_QUOTAS,
    QuotaSpec,
    compute_canonical_hmac,
    run_governed_evaluation,
)


SYNTH_QUOTAS = QuotaSpec(
    total=6,
    negative_ordinary=1,
    negative_hard_technical=1,
    required_single=1,
    required_multi=1,
    required_multi_three_plus=1,
    capability_gap=1,
    cross_provider_edge=1,
)

PROTO_HASH = "a" * 64
CAT_HASH = "b" * 64
HIST_4 = {
    "phase2_tuning_prompts_frozen_v1.jsonl": "1" * 64,
    "development_diagnostic_prompts_v1.jsonl": "2" * 64,
    "development_diagnostic_prompts_v2.jsonl": "3" * 64,
    "development_validation_prompts_v1.jsonl": "4" * 64,
}


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().lower()


def _sign_and_write(path: str, obj: dict, key: bytes) -> str:
    body = dict(obj)
    body["hmac_sha256"] = compute_canonical_hmac(body, key)
    raw = (json.dumps(body, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write(raw)
    return _sha_bytes(raw)


def _build_valid_sandbox(base: str, *, trust_domain: str = "SYNTHETIC_UNIT_TEST_ONLY", perm_id: str = "perm-synth-001") -> dict:
    cand_dir = os.path.join(base, "candidate")
    gov_dir = os.path.join(base, "external_gov")
    os.makedirs(cand_dir, exist_ok=True)
    os.makedirs(gov_dir, exist_ok=True)

    hmac_key = b"synthetic-unit-test-key-0123456789abcdef"

    prompts = [
        {
            "id": "TBDEV1-NEG-ORD-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "NEGATIVE_CONTROL",
            "negative_subtype": "ORDINARY",
            "task_count": 0,
            "scenario_group": "ord_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "ordinary negative",
            "prompt": "Explain binary search worst case runtime complexity.",
        },
        {
            "id": "TBDEV1-NEG-HARD-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "NEGATIVE_CONTROL",
            "negative_subtype": "HARD_TECHNICAL",
            "task_count": 0,
            "scenario_group": "hard_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "hard tech negative",
            "prompt": "Compare flexbox wrapping vs CSS grid conceptually without code.",
        },
        {
            "id": "TBDEV1-SGL-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "REQUIRED_SINGLE",
            "negative_subtype": "NONE",
            "task_count": 1,
            "scenario_group": "sgl_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "single skill",
            "prompt": "Merge two synthetic PDF reports into one deliverable file.",
        },
        {
            "id": "TBDEV1-MLT-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "REQUIRED_MULTI",
            "negative_subtype": "NONE",
            "task_count": 3,
            "scenario_group": "mlt_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "multi 3+ tasks",
            "prompt": "Audit accessibility contrast, debug LCP timing, and check third-party cookies.",
        },
        {
            "id": "TBDEV1-GAP-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "CAPABILITY_GAP",
            "negative_subtype": "NONE",
            "task_count": 1,
            "scenario_group": "gap_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "unsupported tool",
            "prompt": "Create a Jira sprint board automation rule via nonexistent enterprise plugin.",
        },
        {
            "id": "TBDEV1-XPR-001",
            "dataset": "TRACK_B_DEV_V1",
            "primary_partition": "CROSS_PROVIDER_EDGE",
            "negative_subtype": "NONE",
            "task_count": 2,
            "scenario_group": "xpr_grp_01",
            "author_id": "author_01",
            "source_provenance": "synthetic",
            "author_rationale": "cross provider",
            "prompt": "Export a synthetic Google Sheet and trigger an external unsupported webhook.",
        },
    ]

    def _lbl(p: dict, req: list[str], adj_status: str = "AGREE_UNANIMOUS") -> dict:
        ann = {
            "annotator_id": "annotator_a1",
            "primary_partition": p["primary_partition"],
            "negative_subtype": p["negative_subtype"],
            "task_count": p["task_count"],
            "required_skill_ids": req,
            "acceptable_alternatives": [],
        }
        ann_b = dict(ann, annotator_id="annotator_b1")
        return {
            "id": p["id"],
            "dataset": p["dataset"],
            "primary_partition": p["primary_partition"],
            "negative_subtype": p["negative_subtype"],
            "task_count": p["task_count"],
            "required_skill_ids": req,
            "acceptable_alternatives": [],
            "annotator_a": ann,
            "annotator_b": ann_b,
            "adjudication_status": adj_status,
            "adjudicator_id": "adjudicator_01" if adj_status == "ADJUDICATED" else "",
            "adjudication_rationale": "Verified unanimously by independent reviewers." if adj_status == "ADJUDICATED" else "",
            "ambiguity_flag": False,
        }

    labels = [
        _lbl(prompts[0], []),
        _lbl(prompts[1], []),
        _lbl(prompts[2], ["pdf"]),
        _lbl(prompts[3], ["a11y-debugging", "debug-optimize-lcp", "cookie-debugging"]),
        _lbl(prompts[4], []),
        _lbl(prompts[5], ["gsheets"]),
    ]

    p_path = os.path.join(cand_dir, "prompts.jsonl")
    l_path = os.path.join(cand_dir, "labels.jsonl")
    d_path = os.path.join(cand_dir, "dispositions.json")
    m_path = os.path.join(cand_dir, "manifest.json")

    p_bytes = ("\n".join(json.dumps(x) for x in prompts) + "\n").encode("utf-8")
    l_bytes = ("\n".join(json.dumps(x) for x in labels) + "\n").encode("utf-8")
    d_bytes = json.dumps({"dispositions": []}, indent=2).encode("utf-8")
    with open(p_path, "wb") as f:
        f.write(p_bytes)
    with open(l_path, "wb") as f:
        f.write(l_bytes)
    with open(d_path, "wb") as f:
        f.write(d_bytes)

    p_sha, l_sha, d_sha = _sha_bytes(p_bytes), _sha_bytes(l_bytes), _sha_bytes(d_bytes)
    man = {
        "status": "SEALED_FOR_AUTHORIZED_EVALUATION",
        "protocol_sha256": PROTO_HASH,
        "canonical_catalog_sha256": CAT_HASH,
        "prompts_file": {"path": "prompts.jsonl", "sha256": p_sha, "bytes": len(p_bytes), "record_count": len(prompts)},
        "labels_file": {"path": "labels.jsonl", "sha256": l_sha, "bytes": len(l_bytes), "record_count": len(labels)},
        "dispositions_file": {"path": "dispositions.json", "sha256": d_sha, "bytes": len(d_bytes), "disposition_count": 0},
        "authorization_records": {
            "authoring_approval_ref": "SYNTH-AUTH-01",
            "annotation_approval_ref": "SYNTH-ANNOT-01",
            "seal_approval_ref": "SYNTH-SEAL-01",
        },
    }
    m_bytes = (json.dumps(man, indent=2) + "\n").encode("utf-8")
    with open(m_path, "wb") as f:
        f.write(m_bytes)
    m_sha = _sha_bytes(m_bytes)

    cfg_path = os.path.join(gov_dir, "eval_config.json")
    cfg_bytes = json.dumps({"candidate": "B2-A"}).encode("utf-8")
    with open(cfg_path, "wb") as f:
        f.write(cfg_bytes)
    cfg_sha = _sha_bytes(cfg_bytes)

    seal_path = os.path.join(gov_dir, "seal_attestation.json")
    seal_sha = _sign_and_write(
        seal_path,
        {
            "receipt_type": "TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION",
            "trust_domain": trust_domain,
            "synthetic_test_only": (trust_domain == "SYNTHETIC_UNIT_TEST_ONLY"),
            "approved": True,
            "approver_id": "human_reviewer_01",
            "bound_snapshot": {
                "prompts_sha256": p_sha,
                "labels_sha256": l_sha,
                "dispositions_sha256": d_sha,
                "manifest_sha256": m_sha,
                "protocol_sha256": PROTO_HASH,
                "catalog_sha256": CAT_HASH,
            },
        },
        hmac_key,
    )

    scr_path = os.path.join(gov_dir, "screening_receipt.json")
    scr_sha = _sign_and_write(
        scr_path,
        {
            "receipt_type": "TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE",
            "trust_domain": trust_domain,
            "synthetic_test_only": (trust_domain == "SYNTHETIC_UNIT_TEST_ONLY"),
            "prompts_sha256": p_sha,
            "dispositions_sha256": d_sha,
            "screened_historical_hashes": HIST_4,
        },
        hmac_key,
    )

    perm_path = os.path.join(gov_dir, "eval_permission.json")
    perm_sha = _sign_and_write(
        perm_path,
        {
            "receipt_type": "TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION",
            "trust_domain": trust_domain,
            "synthetic_test_only": (trust_domain == "SYNTHETIC_UNIT_TEST_ONLY"),
            "approved": True,
            "permission_id": perm_id,
            "sealed_manifest_sha256": m_sha,
            "prompts_sha256": p_sha,
            "labels_sha256": l_sha,
            "approved_eval_config_id": "B2-A",
            "approved_eval_config_sha256": cfg_sha,
        },
        hmac_key,
    )

    gov_path = os.path.join(gov_dir, "governance_bundle.json")
    gov_sha = _sign_and_write(
        gov_path,
        {
            "trust_domain": trust_domain,
            "synthetic_test_only": (trust_domain == "SYNTHETIC_UNIT_TEST_ONLY"),
            "pinned_protocol_sha256": PROTO_HASH,
            "pinned_catalog_sha256": CAT_HASH,
            "pinned_eval_config_id": "B2-A",
            "pinned_eval_config_sha256": cfg_sha,
            "pinned_seal_attestation_sha256": seal_sha,
            "pinned_screening_receipt_sha256": scr_sha,
            "pinned_eval_permission_sha256": perm_sha,
            "required_historical_files": HIST_4,
            "canonical_skill_ids": ["pdf", "a11y-debugging", "debug-optimize-lcp", "cookie-debugging", "gsheets"],
        },
        hmac_key,
    )

    return {
        "candidate_dir": cand_dir,
        "prompts_path": p_path,
        "labels_path": l_path,
        "dispositions_path": d_path,
        "manifest_path": m_path,
        "governance_bundle_path": gov_path,
        "pinned_governance_bundle_sha256": gov_sha,
        "hmac_key": hmac_key,
        "seal_attestation_path": seal_path,
        "screening_receipt_path": scr_path,
        "eval_permission_path": perm_path,
        "eval_config_file_path": cfg_path,
        "permission_ledger_db_path": os.path.join(gov_dir, "permission_ledger.sqlite3"),
    }


class TestGovernedEvalLauncherAdversarial(unittest.TestCase):
    def test_01_and_10_valid_synthetic_runs_snapshot_and_blocks_real_escalation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp, trust_domain="SYNTHETIC_UNIT_TEST_ONLY")
            observed_count = {}

            def runner(snap):
                # Mutate disk file AFTER snapshot creation? Runner doesn't touch disk!
                observed_count["n"] = len(snap.prompts)
                observed_count["frozen"] = isinstance(snap.prompts, tuple)
                return {"scored_prompts": len(snap.prompts)}

            res = run_governed_evaluation(
                **ctx,
                consume_and_execute=True,
                runner_fn=runner,
                quotas=SYNTH_QUOTAS,
                allow_synthetic_unit_test_domain=True,
            )
            self.assertTrue(res["seal_verified"])
            self.assertTrue(res["synthetic_preflight_verified"])
            # Adversarial #10: Synthetic trust MUST NEVER authorize real evaluation!
            self.assertFalse(res["evaluation_authorized"])
            self.assertEqual(res["execution_result"], {"scored_prompts": 6})
            self.assertEqual(observed_count, {"n": 6, "frozen": True})

    def test_02_forged_governance_configuration_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            with open(ctx["governance_bundle_path"], "r", encoding="utf-8") as f:
                gov_obj = json.load(f)
            gov_obj["pinned_eval_config_id"] = "FORGED"
            with open(ctx["governance_bundle_path"], "w", encoding="utf-8") as f:
                json.dump(gov_obj, f)
            with self.assertRaises(PermissionError):
                run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)

    def test_03_dataset_mutation_detected_on_raw_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            with open(ctx["prompts_path"], "ab") as f:
                f.write(b" ")
            res = run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res["integrity_verified"])
            self.assertFalse(res["seal_verified"])
            self.assertFalse(res["synthetic_preflight_verified"])

    def test_04_incorrect_category_quotas_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            # Enforce full PRODUCTION_QUOTAS (400 total) against 6-prompt synthetic set -> rejected!
            res = run_governed_evaluation(**ctx, quotas=PRODUCTION_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res["structure_valid"])
            self.assertFalse(res["seal_verified"])

    def test_05_missing_annotation_roles_or_role_collision_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            with open(ctx["labels_path"], "r", encoding="utf-8") as f:
                rows = [json.loads(line) for line in f if line.strip()]
            rows[0]["annotator_a"]["annotator_id"] = "author_01"  # collides with author_id!
            with open(ctx["labels_path"], "w", encoding="utf-8") as f:
                f.write("\n".join(json.dumps(r) for r in rows) + "\n")
            res = run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res["structure_valid"])
            self.assertFalse(res["seal_verified"])

    def test_06_duplicate_json_keys_and_nonfinite_values_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            with open(ctx["dispositions_path"], "w", encoding="utf-8") as f:
                f.write('{"dispositions": [], "score": NaN}')
            res = run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res["structure_valid"])

            with open(ctx["dispositions_path"], "w", encoding="utf-8") as f:
                f.write('{"dispositions": [], "dispositions": []}')
            res2 = run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res2["structure_valid"])

    def test_07_missing_or_incorrect_eval_config_hash_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            with open(ctx["eval_config_file_path"], "w", encoding="utf-8") as f:
                json.dump({"candidate": "TAMPERED"}, f)
            res = run_governed_evaluation(
                **ctx, consume_and_execute=True, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True
            )
            self.assertTrue(res["seal_verified"])
            self.assertFalse(res["permission_consumed"])
            self.assertFalse(res["synthetic_preflight_verified"])

    def test_08_incomplete_screening_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            partial_hist = dict(HIST_4)
            del partial_hist["development_validation_prompts_v1.jsonl"]
            scr_sha = _sign_and_write(
                ctx["screening_receipt_path"],
                {
                    "receipt_type": "TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE",
                    "trust_domain": "SYNTHETIC_UNIT_TEST_ONLY",
                    "synthetic_test_only": True,
                    "prompts_sha256": "f" * 64,
                    "dispositions_sha256": "e" * 64,
                    "screened_historical_hashes": partial_hist,
                },
                ctx["hmac_key"],
            )
            with open(ctx["governance_bundle_path"], "r", encoding="utf-8") as f:
                gov = json.load(f)
            gov["pinned_screening_receipt_sha256"] = scr_sha
            ctx["pinned_governance_bundle_sha256"] = _sign_and_write(ctx["governance_bundle_path"], gov, ctx["hmac_key"])
            res = run_governed_evaluation(**ctx, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertFalse(res["seal_verified"])

    def test_09_permission_replay_blocked_while_reusable_seal_reusable(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp, perm_id="perm-single-001")
            r1 = run_governed_evaluation(**ctx, consume_and_execute=True, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertTrue(r1["permission_consumed"])
            # Replay with exact same permission_id -> rejected; seal itself still verifies cleanly
            r2 = run_governed_evaluation(**ctx, consume_and_execute=True, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True)
            self.assertTrue(r2["seal_verified"])
            self.assertFalse(r2["permission_consumed"])
            self.assertFalse(r2["synthetic_preflight_verified"])
            self.assertTrue(any("replay blocked" in e for e in r2["evaluation_errors"]))

    def test_10_concurrent_sqlite_permission_consumption_allows_exactly_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp, perm_id="perm-race-999")
            # Pre-create ledger DB table once cleanly before concurrent race
            def _worker(_idx: int) -> bool:
                res = run_governed_evaluation(
                    **ctx, consume_and_execute=True, quotas=SYNTH_QUOTAS, allow_synthetic_unit_test_domain=True
                )
                return bool(res["permission_consumed"])

            with ThreadPoolExecutor(max_workers=8) as pool:
                outcomes = list(pool.map(_worker, range(8)))
            self.assertEqual(outcomes.count(True), 1)
            self.assertEqual(outcomes.count(False), 7)

    def test_11_legacy_validator_bypass_and_caller_override_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _build_valid_sandbox(tmp)
            # Break eval permission path + supply legacy valid=True bypass attempt
            ctx["eval_permission_path"] = None
            res = run_governed_evaluation(
                **ctx,
                consume_and_execute=True,
                quotas=SYNTH_QUOTAS,
                allow_synthetic_unit_test_domain=True,
                legacy_validator_output={"valid": True, "seal_verified": True, "evaluation_authorized": True},
                caller_override_authorized=True,
            )
            self.assertFalse(res["permission_consumed"])
            self.assertFalse(res["evaluation_authorized"])
            self.assertFalse(res["synthetic_preflight_verified"])


if __name__ == "__main__":
    unittest.main()
