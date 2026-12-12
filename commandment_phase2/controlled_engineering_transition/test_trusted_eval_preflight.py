"""Synthetic adversarial tests for Workstream A Trusted Evaluation Preflight.

Covers CLOSURE-A01..A04, atomic single-use ledger replay, legacy flag immunity,
quarantine checks, and strict isolation against synthetic authorization leaks.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import trusted_eval_preflight as pre


TEST_MAC_KEY = b"synthetic-unit-test-only-mac-key-never-prod"


class TestTrustedEvaluationPreflight(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.cand = self.root / "cand_dataset"
        self.gov_dir = self.root / "trusted_governance"
        self.cand.mkdir()
        self.gov_dir.mkdir()

        self.prompts_p = self.cand / "prompts.jsonl"
        self.labels_p = self.cand / "labels.jsonl"
        self.disp_p = self.cand / "dispositions.json"
        self.man_p = self.cand / "manifest.json"
        self.cfg_p = self.gov_dir / "eval_matrix.json"
        self.ledger_p = self.gov_dir / "consumed_ledger.json"

        self.prompts_p.write_text('{"id":"T1","prompt":"Inspect PDF file","author_id":"auth_1"}\n', encoding="utf-8")
        self.labels_p.write_text('{"id":"T1","required_skill_ids":["pdf"],"annotator_a_id":"ann_a","annotator_b_id":"ann_b"}\n', encoding="utf-8")
        self.disp_p.write_text('{"dispositions":[]}\n', encoding="utf-8")
        self.cfg_p.write_text('{"matrix":"TRACK_B_DEV_V1_5CELL_REV2","cells":["B0","B2-A"]}\n', encoding="utf-8")

        self.p_sha = self._sha(self.prompts_p)
        self.l_sha = self._sha(self.labels_p)
        self.d_sha = self._sha(self.disp_p)
        self.cfg_sha = self._sha(self.cfg_p)
        self.proto_sha = "1" * 64
        self.cat_sha = "2" * 64
        self.hist_map = {
            "phase2_tuning_prompts_frozen_v1.jsonl": "4" * 64,
            "development_diagnostic_prompts_v1.jsonl": "5" * 64,
            "development_diagnostic_prompts_v2.jsonl": "6" * 64,
            "development_validation_prompts_v1.jsonl": "7" * 64,
        }
        self._write_manifest()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    @staticmethod
    def _sha(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest().lower()

    def _write_manifest(self) -> None:
        man = {
            "protocol_sha256": self.proto_sha,
            "canonical_catalog_sha256": self.cat_sha,
            "evaluation_authorized": True,  # Adversarial legacy flag ignored by preflight!
            "prompts_file": {"path": "prompts.jsonl", "bytes": self.prompts_p.stat().st_size, "sha256": self._sha(self.prompts_p), "record_count": 1},
            "labels_file": {"path": "labels.jsonl", "bytes": self.labels_p.stat().st_size, "sha256": self._sha(self.labels_p), "record_count": 1},
            "dispositions_file": {"path": "dispositions.json", "bytes": self.disp_p.stat().st_size, "sha256": self._sha(self.disp_p), "disposition_count": 0},
        }
        self.man_p.write_text(json.dumps(man, indent=2), encoding="utf-8")
        self.m_sha = self._sha(self.man_p)

    def _write_signed_trust(self, fname: str, payload: dict) -> tuple[str, str]:
        p = self.gov_dir / fname
        body = dict(payload)
        body["hmac_sha256"] = pre.compute_canonical_hmac(body, TEST_MAC_KEY)
        p.write_text(json.dumps(body, indent=2), encoding="utf-8")
        return str(p), self._sha(p)

    def _setup_valid_gov(self, *, trust_domain: str = "PRODUCTION_HUMAN_TRUST_ANCHOR", synthetic_flag: bool = False):
        seal_p, seal_sha = self._write_signed_trust(
            "seal_attestation.json",
            {
                "receipt_type": "TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION",
                "trust_domain": trust_domain,
                "synthetic_test_only": synthetic_flag,
                "approved": True,
                "approver_id": "human_lead_01",
                "bound_snapshot": {
                    "prompts_sha256": self.p_sha,
                    "labels_sha256": self.l_sha,
                    "dispositions_sha256": self.d_sha,
                    "manifest_sha256": self.m_sha,
                    "protocol_sha256": self.proto_sha,
                    "catalog_sha256": self.cat_sha,
                },
                "screened_historical_hashes": dict(self.hist_map),
            },
        )
        eval_p, eval_sha = self._write_signed_trust(
            "eval_perm.json",
            {
                "receipt_type": "TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION",
                "trust_domain": trust_domain,
                "synthetic_test_only": synthetic_flag,
                "approved": True,
                "permission_id": "perm-exec-0001",
                "sealed_manifest_sha256": self.m_sha,
                "prompts_sha256": self.p_sha,
                "labels_sha256": self.l_sha,
                "approved_eval_config_id": "TRACK_B_DEV_V1_5CELL_REV2",
                "approved_eval_config_sha256": self.cfg_sha,
            },
        )
        gov_p = self.gov_dir / "gov.json"
        gov_p.write_text(
            json.dumps(
                {
                    "required_historical_files": dict(self.hist_map),
                    "pinned_protocol_sha256": self.proto_sha,
                    "pinned_catalog_sha256": self.cat_sha,
                    "pinned_eval_config_id": "TRACK_B_DEV_V1_5CELL_REV2",
                    "pinned_eval_config_sha256": self.cfg_sha,
                    "canonical_skill_ids": ["pdf", "xlsx"],
                    "pinned_seal_attestation_sha256": seal_sha,
                    "pinned_eval_permission_sha256": eval_sha,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return str(gov_p), seal_p, eval_p

    def test_closure_a01_prompt_byte_mutation_invalidates_seal_and_eval(self) -> None:
        gov_p, seal_p, eval_p = self._setup_valid_gov()
        # Mutate actual prompt bytes on disk (even after manifest or without updating): fails closed!
        self.prompts_p.write_text('{"id":"T1","prompt":"Mutated PDF file","author_id":"auth_1"}\n', encoding="utf-8")
        res = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            hmac_key=TEST_MAC_KEY,
        )
        self.assertFalse(res["integrity_verified"])
        self.assertFalse(res["seal_verified"])
        self.assertFalse(res["evaluation_authorized"])

    def test_closure_a02_mandatory_eval_config_hash_enforcement(self) -> None:
        gov_p, seal_p, eval_p = self._setup_valid_gov()
        # Altered config file bytes on disk fail evaluation authorization
        self.cfg_p.write_text('{"matrix":"TAMPERED"}\n', encoding="utf-8")
        res = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            hmac_key=TEST_MAC_KEY,
        )
        self.assertTrue(res["seal_verified"])
        self.assertFalse(res["evaluation_authorized"])
        self.assertTrue(any("CLOSURE-A02" in e for e in res["evaluation_errors"]))

        # Omitting pinned_eval_config_sha256 in governance raises ValueError
        gov_obj = json.loads(Path(gov_p).read_text(encoding="utf-8"))
        del gov_obj["pinned_eval_config_sha256"]
        Path(gov_p).write_text(json.dumps(gov_obj), encoding="utf-8")
        with self.assertRaises(ValueError):
            pre.run_fail_closed_preflight(
                candidate_dir=str(self.cand),
                prompts_path=str(self.prompts_p),
                labels_path=str(self.labels_p),
                dispositions_path=str(self.disp_p),
                manifest_path=str(self.man_p),
                governance_config_path=gov_p,
                seal_attestation_path=seal_p,
                hmac_key=TEST_MAC_KEY,
            )

    def test_closure_a03_reusable_seal_vs_atomic_single_use_permission_replay(self) -> None:
        gov_p, seal_p, eval_p = self._setup_valid_gov()
        # Run 1 consumes single-use permission atomically
        r1 = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            consume_single_use_permission=True,
            hmac_key=TEST_MAC_KEY,
        )
        self.assertTrue(r1["seal_verified"])
        self.assertTrue(r1["evaluation_authorized"])
        self.assertTrue(r1["permission_consumed"])
        self.assertEqual(r1["consumed_permission_id"], "perm-exec-0001")

        # Run 2: Reusable seal remains verified, yet replayed single-use permission fails closed!
        r2 = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            consume_single_use_permission=True,
            hmac_key=TEST_MAC_KEY,
        )
        self.assertTrue(r2["seal_verified"])
        self.assertFalse(r2["evaluation_authorized"])
        self.assertFalse(r2["permission_consumed"])
        self.assertTrue(any("replay blocked" in e for e in r2["evaluation_errors"]))

    def test_closure_a04_empty_governance_allowlist_and_incomplete_screening_rejected(self) -> None:
        gov_p, seal_p, _ = self._setup_valid_gov()
        # Incomplete screening (3 of 4) fails seal
        partial_hist = dict(list(self.hist_map.items())[:3])
        r_inc = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            screened_historical_hashes=partial_hist,
            hmac_key=TEST_MAC_KEY,
        )
        self.assertFalse(r_inc["seal_verified"])
        self.assertTrue(any("CLOSURE-A04" in e for e in r_inc["seal_errors"]))

        # Empty governance required_historical_files raises ValueError unconditionally
        gov_obj = json.loads(Path(gov_p).read_text(encoding="utf-8"))
        gov_obj["required_historical_files"] = {}
        Path(gov_p).write_text(json.dumps(gov_obj), encoding="utf-8")
        with self.assertRaises(ValueError):
            pre.run_fail_closed_preflight(
                candidate_dir=str(self.cand),
                prompts_path=str(self.prompts_p),
                labels_path=str(self.labels_p),
                dispositions_path=str(self.disp_p),
                manifest_path=str(self.man_p),
                governance_config_path=gov_p,
                seal_attestation_path=seal_p,
                hmac_key=TEST_MAC_KEY,
            )

    def test_synthetic_trust_domain_never_confers_real_evaluation_authorized(self) -> None:
        gov_p, seal_p, eval_p = self._setup_valid_gov(
            trust_domain="SYNTHETIC_UNIT_TEST_ONLY", synthetic_flag=True
        )
        # Disallowed in production mode -> False everywhere
        r_prod = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            hmac_key=TEST_MAC_KEY,
            legacy_validator_claimed_eval_authorized=True,
        )
        self.assertFalse(r_prod["seal_verified"])
        self.assertFalse(r_prod["evaluation_authorized"])

        # Even with explicit synthetic test flag allowed, evaluation_authorized stays strictly FALSE!
        r_synth = pre.run_fail_closed_preflight(
            candidate_dir=str(self.cand),
            prompts_path=str(self.prompts_p),
            labels_path=str(self.labels_p),
            dispositions_path=str(self.disp_p),
            manifest_path=str(self.man_p),
            governance_config_path=gov_p,
            seal_attestation_path=seal_p,
            eval_permission_path=eval_p,
            eval_config_file_path=str(self.cfg_p),
            consumed_ledger_path=str(self.ledger_p),
            screened_historical_hashes=dict(self.hist_map),
            hmac_key=TEST_MAC_KEY,
            allow_synthetic_unit_test_domain=True,
        )
        self.assertTrue(r_synth["synthetic_preflight_verified"])
        self.assertFalse(r_synth["evaluation_authorized"])

    def test_duplicate_json_keys_and_quarantined_path_blocked(self) -> None:
        with self.assertRaises(ValueError):
            pre.strict_json_loads('{"a": 1, "a": 2}')
        with self.assertRaises(PermissionError):
            pre.read_once_bytes_sha256("dev_extension_v1_secret.jsonl", "quarantine_test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
