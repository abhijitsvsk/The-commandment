"""Adversarial trust-boundary tests for FDEV-R2-01, FDEV-R2-02, and FDEV-R2-03.

Zero production secrets, zero corpus reads, isolated temp directories only.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import unittest

from trust_boundary_closure import (
    REQUIRED_HISTORICAL_FILES,
    compute_canonical_hmac,
    evaluate_trust_boundary_closure,
    sha256_file,
    sha256_text,
    verify_disposition_precision,
)


SYNTH_TEST_MAC_KEY = b"synthetic-unit-test-only-mac-key-not-production"


class TestTrustBoundaryClosure(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.cand_dir = self.root / "candidate_dataset"
        self.trust_dir = self.root / "human_trust_anchors"
        self.cand_dir.mkdir()
        self.trust_dir.mkdir()

        self.prompts_p = self.cand_dir / "prompts.jsonl"
        self.labels_p = self.cand_dir / "labels.jsonl"
        self.disp_p = self.cand_dir / "dispositions.json"
        self.manifest_p = self.cand_dir / "manifest.json"

        self.prompts_p.write_text('{"id":"P1","prompt":"Inspect PDF invoices"}\n', encoding="utf-8")
        self.labels_p.write_text('{"id":"P1","skills":["pdf"]}\n', encoding="utf-8")
        self.disp_p.write_text('{"dispositions":[]}\n', encoding="utf-8")
        self.manifest_p.write_text('{"status":"SEALED_FOR_AUTHORIZED_EVALUATION"}\n', encoding="utf-8")

        self.p_sha = sha256_file(str(self.prompts_p))
        self.l_sha = sha256_file(str(self.labels_p))
        self.d_sha = sha256_file(str(self.disp_p))
        self.m_sha = sha256_file(str(self.manifest_p))
        self.proto_sha = "1" * 64
        self.cat_sha = "2" * 64
        self.cfg_sha = "3" * 64
        self.hist_map = {fn: f"{idx}" * 64 for idx, fn in enumerate(sorted(REQUIRED_HISTORICAL_FILES), 4)}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_signed_json(self, path: Path, payload: dict) -> tuple[str, str]:
        body = dict(payload)
        body["hmac_sha256"] = compute_canonical_hmac(body, SYNTH_TEST_MAC_KEY)
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        return str(path), sha256_file(str(path))

    def _valid_seal_payload(self, **overrides) -> dict:
        d = {
            "receipt_type": "TRACK_B_DEV_V1_SEAL_AUTHORIZATION_REV2",
            "trust_domain": "PRODUCTION_HUMAN_TRUST_ANCHOR",
            "approved": True,
            "approver_id": "lead_human_01",
            "approval_ref": "SEAL-AUTH-2026-01",
            "nonce": "nonce-seal-0001",
            "bound_artifacts": {
                "prompts_sha256": self.p_sha,
                "labels_sha256": self.l_sha,
                "dispositions_sha256": self.d_sha,
                "protocol_sha256": self.proto_sha,
                "catalog_sha256": self.cat_sha,
            },
            "screened_historical_hashes": dict(self.hist_map),
        }
        d.update(overrides)
        return d

    def _valid_eval_payload(self, **overrides) -> dict:
        d = {
            "receipt_type": "TRACK_B_DEV_V1_EVALUATION_AUTHORIZATION_REV2",
            "trust_domain": "PRODUCTION_HUMAN_TRUST_ANCHOR",
            "approved": True,
            "approver_id": "lead_human_01",
            "approval_ref": "EVAL-AUTH-2026-01",
            "nonce": "nonce-eval-0001",
            "sealed_manifest_sha256": self.m_sha,
            "prompts_sha256": self.p_sha,
            "labels_sha256": self.l_sha,
            "approved_experimental_config_id": "TRACK_B_DEV_V1_5CELL_REV2",
            "approved_experimental_config_sha256": self.cfg_sha,
        }
        d.update(overrides)
        return d

    def _eval(self, **kwargs) -> dict:
        defaults = dict(
            candidate_dir=str(self.cand_dir),
            candidate_manifest_path=str(self.manifest_p),
            prompts_sha256=self.p_sha,
            labels_sha256=self.l_sha,
            dispositions_sha256=self.d_sha,
            protocol_sha256=self.proto_sha,
            catalog_sha256=self.cat_sha,
            structure_valid=True,
            integrity_verified=True,
            dispositions_precision_ok=True,
            screened_files=dict(self.hist_map),
            required_historical_map=dict(self.hist_map),
            expected_eval_config_sha256=self.cfg_sha,
            hmac_key=SYNTH_TEST_MAC_KEY,
        )
        defaults.update(kwargs)
        return evaluate_trust_boundary_closure(**defaults)

    def test_seal_verified_does_not_confer_evaluation_authorized(self) -> None:
        sp, ssha = self._write_signed_json(self.trust_dir / "seal.json", self._valid_seal_payload())
        res = self._eval(seal_trust_anchor_path=sp, seal_trusted_sha256=ssha)
        self.assertTrue(res["seal_verified"])
        self.assertFalse(res["evaluation_authorized"])

        # Adding separate eval trust anchor grants evaluation_authorized=True
        ep, esha = self._write_signed_json(self.trust_dir / "eval.json", self._valid_eval_payload())
        res2 = self._eval(
            seal_trust_anchor_path=sp,
            seal_trusted_sha256=ssha,
            eval_trust_anchor_path=ep,
            eval_trusted_sha256=esha,
        )
        self.assertTrue(res2["seal_verified"])
        self.assertTrue(res2["evaluation_authorized"])

    def test_untrusted_candidate_resident_receipt_rejected(self) -> None:
        sp, ssha = self._write_signed_json(self.cand_dir / "self_seal.json", self._valid_seal_payload())
        res = self._eval(seal_trust_anchor_path=sp, seal_trusted_sha256=ssha)
        self.assertFalse(res["seal_verified"])
        self.assertTrue(any("inside candidate dataset directory" in e for e in res["errors"]))

    def test_altered_dataset_hashes_and_replayed_nonce_rejected(self) -> None:
        sp, ssha = self._write_signed_json(self.trust_dir / "seal.json", self._valid_seal_payload())
        # Altered prompt file changes prompts_sha256
        res_mod = self._eval(
            prompts_sha256="f" * 64, seal_trust_anchor_path=sp, seal_trusted_sha256=ssha
        )
        self.assertFalse(res_mod["seal_verified"])

        # Replayed nonce rejected
        res_rep = self._eval(
            seal_trust_anchor_path=sp,
            seal_trusted_sha256=ssha,
            consumed_nonces={"nonce-seal-0001"},
        )
        self.assertFalse(res_rep["seal_verified"])

    def test_incomplete_historical_screening_fails_unless_trusted_human_waiver(self) -> None:
        # Only 1 of 4 canonical files screened
        partial = {"phase2_tuning_prompts_frozen_v1.jsonl": self.hist_map["phase2_tuning_prompts_frozen_v1.jsonl"]}
        sp, ssha = self._write_signed_json(
            self.trust_dir / "seal_partial.json",
            self._valid_seal_payload(screened_historical_hashes=partial),
        )
        res_part = self._eval(
            screened_files=partial,
            seal_trust_anchor_path=sp,
            seal_trusted_sha256=ssha,
        )
        self.assertFalse(res_part["seal_verified"])
        self.assertTrue(any("missing files" in e for e in res_part["errors"]))

        # Trusted human waiver inside external trust anchor allows seal cleanly (eval remains False)
        sp_w, ssha_w = self._write_signed_json(
            self.trust_dir / "seal_waived.json",
            self._valid_seal_payload(
                historical_screening_waiver={
                    "waived": True,
                    "waiver_approver_id": "gov_chair_01",
                    "waiver_approval_ref": "WAIVER-2026-01",
                    "waiver_reason": "Approved deferred historical overlap sweep.",
                }
            ),
        )
        res_w = self._eval(screened_files=partial, seal_trust_anchor_path=sp_w, seal_trusted_sha256=ssha_w)
        self.assertTrue(res_w["seal_verified"])
        self.assertFalse(res_w["evaluation_authorized"])

    def test_synthetic_approvals_cannot_confer_real_authorization(self) -> None:
        sp, ssha = self._write_signed_json(
            self.trust_dir / "seal_synth.json",
            self._valid_seal_payload(trust_domain="SYNTHETIC_TEST_ONLY", synthetic_test_only=True),
        )
        res = self._eval(seal_trust_anchor_path=sp, seal_trusted_sha256=ssha, enforce_production_trust=True)
        self.assertFalse(res["seal_verified"])

        # Synthetic historical allowlist also blocked
        sp2, ssha2 = self._write_signed_json(self.trust_dir / "seal_ok.json", self._valid_seal_payload())
        res_al = self._eval(
            seal_trust_anchor_path=sp2, seal_trusted_sha256=ssha2, used_synthetic_allowlist=True
        )
        self.assertFalse(res_al["seal_verified"])

    def test_disposition_recomputed_similarity_precision_and_eval_config_binding(self) -> None:
        from trust_boundary_closure import char_trigrams, check_no_symlinks_and_safe_path, trigram_jaccard
        a = "Analyze the deployment script configuration and logs in this workspace repository now"
        b = "Analyze the deployment script configuration and logs in this workspace repository here"
        actual_sim = round(trigram_jaccard(char_trigrams(a), char_trigrams(b)), 6)
        self.assertGreaterEqual(actual_sim, 0.80)
        self.assertEqual(verify_disposition_precision(a, b, sha256_text(a), sha256_text(b), actual_sim, threshold=0.80), [])
        errs_tamper = verify_disposition_precision(a, b, sha256_text(a), sha256_text(b), 0.999999, threshold=0.80)
        self.assertTrue(any("similarity mismatch" in e for e in errs_tamper))

        # Quarantine / path traversal guards still block restricted paths
        with self.assertRaises(PermissionError):
            check_no_symlinks_and_safe_path("some/../escape.json", "test", block_restricted=True)
        with self.assertRaises(PermissionError):
            check_no_symlinks_and_safe_path("dev_extension_v1_secret.jsonl", "test", block_restricted=True)

        # Altered eval experimental config SHA-256 blocks evaluation authorization
        sp, ssha = self._write_signed_json(self.trust_dir / "seal.json", self._valid_seal_payload())
        ep, esha = self._write_signed_json(
            self.trust_dir / "eval_bad_cfg.json",
            self._valid_eval_payload(approved_experimental_config_sha256="9" * 64),
        )
        res = self._eval(
            seal_trust_anchor_path=sp,
            seal_trusted_sha256=ssha,
            eval_trust_anchor_path=ep,
            eval_trusted_sha256=esha,
        )
        self.assertTrue(res["seal_verified"])
        self.assertFalse(res["evaluation_authorized"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
