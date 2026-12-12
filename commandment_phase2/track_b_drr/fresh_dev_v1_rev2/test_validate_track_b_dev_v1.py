#!/usr/bin/env python3
"""
test_validate_track_b_dev_v1.py (Revision 2 — Self-Contained Adversarial Test Suite)
Covers FDEV-01 through FDEV-06 and consistency fixes (CONS-01..CONS-03).
Uses ONLY synthetic data in TemporaryDirectory and bundled references/;
ZERO access to historical repo files, Dev-Extension v1, or confirmation suites.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, THIS_DIR)

from validate_track_b_dev_v1 import (
    BUNDLED_CATALOG_PATH,
    GOVERNANCE_NOTICE,
    PINNED_CATALOG_SHA256,
    PINNED_PROTOCOL_REV2_SHA256,
    PROTOCOL_REVISION,
    SyntheticHistoricalAllowlist,
    file_sha256,
    load_canonical_skills,
    resolve_default_catalog_path,
    text_sha256,
    validate_dataset,
    verify_allowlisted_historical_paths,
)


def make_synthetic_400(skills: list[str], three_plus_count: int = 40) -> tuple[list[dict], list[dict]]:
    prompts: list[dict] = []
    labels: list[dict] = []
    specs = (
        [("NEGATIVE_CONTROL", "ORDINARY", "NEG-ORD", 0, []) for _ in range(60)]
        + [("NEGATIVE_CONTROL", "HARD_TECHNICAL", "NEG-HARD", 0, []) for _ in range(60)]
        + [("REQUIRED_SINGLE", "NONE", "SGL", 1, [skills[i % len(skills)]]) for i in range(100)]
        + [
            (
                "REQUIRED_MULTI",
                "NONE",
                "MLT",
                3 if i < three_plus_count else 2,
                [skills[i % len(skills)], skills[(i + 7) % len(skills)]],
            )
            for i in range(100)
        ]
        + [("CAPABILITY_GAP", "NONE", "GAP", 1, []) for _ in range(50)]
        + [("CROSS_PROVIDER_EDGE", "NONE", "XPR", 1, [skills[i % len(skills)]]) for i in range(30)]
    )

    counters: dict[str, int] = {}
    for idx, (cat, sub, tag, tcnt, reqs) in enumerate(specs):
        counters[tag] = counters.get(tag, 0) + 1
        pid = f"TBDEV1-{tag}-{counters[tag]:03d}"
        digest = hashlib.sha256(f"synth-seed-{idx}-{pid}".encode("utf-8")).hexdigest()
        # Use unique hash-derived words per synthetic prompt so baseline dataset has 0 J3 >= 0.80 collisions
        words = [digest[k : k + 6] for k in range(0, 60, 6)]
        unique_txt = f"{pid.lower()} " + " ".join(words)
        prompts.append(
            {
                "id": pid,
                "dataset": "TRACK_B_DEV_V1",
                "primary_partition": cat,
                "negative_subtype": sub,
                "task_count": tcnt,
                "scenario_group": f"synth_grp_{idx // 2:03d}",
                "author_id": "synth_ext_author",
                "source_provenance": "synthetic unit test fixture",
                "author_rationale": "synthetic validation unit test item",
                "prompt": unique_txt,
            }
        )
        labels.append(
            {
                "id": pid,
                "dataset": "TRACK_B_DEV_V1",
                "primary_partition": cat,
                "negative_subtype": sub,
                "task_count": tcnt,
                "required_skill_ids": reqs,
                "acceptable_alternatives": [],
                "annotator_a": {
                    "annotator_id": "synth_ann_a",
                    "primary_partition": cat,
                    "negative_subtype": sub,
                    "task_count": tcnt,
                    "required_skill_ids": reqs,
                    "acceptable_alternatives": [],
                    "ambiguity_flag": False,
                    "rationale": "synthetic independent vote a",
                },
                "annotator_b": {
                    "annotator_id": "synth_ann_b",
                    "primary_partition": cat,
                    "negative_subtype": sub,
                    "task_count": tcnt,
                    "required_skill_ids": reqs,
                    "acceptable_alternatives": [],
                    "ambiguity_flag": False,
                    "rationale": "synthetic independent vote b",
                },
                "adjudicator_status": "AGREE_UNANIMOUS",
                "ambiguity_flag": False,
                "rationale": "synthetic unanimous test label",
            }
        )
    return prompts, labels


def write_sealed_bundle(
    tmpdir: str,
    p_rows: list[dict],
    l_rows: list[dict],
    dispositions_list: list[dict] | None = None,
    seal_approved: bool = True,
) -> dict[str, str]:
    pp = os.path.join(tmpdir, "prompts.jsonl")
    lp = os.path.join(tmpdir, "labels.jsonl")
    dp = os.path.join(tmpdir, "dispositions.json")
    rp = os.path.join(tmpdir, "seal_auth_receipt.json")
    mp = os.path.join(tmpdir, "manifest.json")

    with open(pp, "w", encoding="utf-8") as f:
        for r in p_rows:
            f.write(json.dumps(r) + "\n")
    with open(lp, "w", encoding="utf-8") as f:
        for r in l_rows:
            f.write(json.dumps(r) + "\n")

    disp_obj = {
        "schema_version": "track_b_dev_v1_dispositions_rev2",
        "dataset_name": "TRACK_B_DEV_V1",
        "trigram_jaccard_threshold": 0.8,
        "dispositions": dispositions_list or [],
    }
    with open(dp, "w", encoding="utf-8") as f:
        json.dump(disp_obj, f, indent=2)

    receipt = {
        "schema_version": "track_b_dev_v1_seal_auth_v1",
        "receipt_type": "TRACK_B_DEV_V1_SEAL_AUTHORIZATION",
        "dataset_name": "TRACK_B_DEV_V1",
        "protocol_sha256": PINNED_PROTOCOL_REV2_SHA256,
        "canonical_catalog_sha256": PINNED_CATALOG_SHA256,
        "approved": seal_approved,
        "approver_id": "human_reviewer_01",
        "approval_ref": "SYNTH-SEAL-APPROVAL-001",
    }
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)

    manifest = {
        "schema_version": "track_b_dev_v1_dataset_manifest_rev2",
        "dataset_name": "TRACK_B_DEV_V1",
        "status": "SEALED_FOR_AUTHORIZED_EVALUATION",
        "canonical_catalog_sha256": PINNED_CATALOG_SHA256,
        "protocol_revision": PROTOCOL_REVISION,
        "protocol_sha256": PINNED_PROTOCOL_REV2_SHA256,
        "prompts_file": {
            "path": "prompts.jsonl",
            "bytes": os.path.getsize(pp),
            "sha256": file_sha256(pp),
            "record_count": len(p_rows),
        },
        "labels_file": {
            "path": "labels.jsonl",
            "bytes": os.path.getsize(lp),
            "sha256": file_sha256(lp),
            "record_count": len(l_rows),
        },
        "dispositions_file": {
            "path": "dispositions.json",
            "bytes": os.path.getsize(dp),
            "sha256": file_sha256(dp),
            "disposition_count": len(dispositions_list or []),
        },
        "expected_counts": {
            "total": 400,
            "negative_ordinary": 60,
            "negative_hard_technical": 60,
            "required_single": 100,
            "required_multi": 100,
            "required_multi_three_plus_tasks_min": 40,
            "capability_gap": 50,
            "cross_provider_edge": 30,
        },
        "duplicate_policy": {
            "exact_normalized_allowed": False,
            "trigram_jaccard_review_threshold": 0.8,
            "disposition_required_for_flagged_pairs": True,
        },
        "historical_overlap_screening": {
            "executed": False,
            "authorization_receipt_path": None,
            "authorization_receipt_sha256": None,
            "allowlist_mode": "PRODUCTION_CANONICAL_ONLY",
        },
        "authorization_records": {
            "authoring_approval_ref": "SYNTH-D-DEV-AUTH-01",
            "annotation_approval_ref": "SYNTH-D-DEV-ANNOT-01",
            "seal_approval_ref": "SYNTH-SEAL-APPROVAL-001",
            "seal_authorization_receipt_path": "seal_auth_receipt.json",
            "seal_authorization_receipt_sha256": file_sha256(rp),
        },
        "quarantine_attestation": {
            "dev_extension_v1_accessed": False,
            "confirmation_suites_accessed": False,
            "historical_dev_only_allowlist": True,
        },
    }
    with open(mp, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    return {"prompts": pp, "labels": lp, "dispositions": dp, "receipt": rp, "manifest": mp}


class TestTrackBDevV1Rev2Validator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = sorted(load_canonical_skills())
        with open(os.path.join(THIS_DIR, "fixtures", "synthetic_validator_fixtures.json"), "r", encoding="utf-8") as ff:
            cls.fixture = json.load(ff)

    def _write_pair(self, tmpdir: str, p_rows: list[dict], l_rows: list[dict]) -> tuple[str, str]:
        pp = os.path.join(tmpdir, "p.jsonl")
        lp = os.path.join(tmpdir, "l.jsonl")
        with open(pp, "w", encoding="utf-8") as f:
            for r in p_rows:
                f.write(json.dumps(r) + "\n")
        with open(lp, "w", encoding="utf-8") as f:
            for r in l_rows:
                f.write(json.dumps(r) + "\n")
        return pp, lp

    def test_01_empty_templates_and_manifest_pass(self):
        """Empty templates and unsealed rev2 template manifest must pass --mode empty-template via CLI and API."""
        tdir = os.path.join(THIS_DIR, "templates")
        pp = os.path.join(tdir, "track_b_dev_v1_prompts.template.jsonl")
        lp = os.path.join(tdir, "track_b_dev_v1_labels.template.jsonl")
        dp = os.path.join(tdir, "track_b_dev_v1_dispositions.template.json")
        mp = os.path.join(tdir, "track_b_dev_v1_dataset_manifest.template.json")

        res = validate_dataset(pp, lp, mode="empty-template", manifest_path=mp, dispositions_path=dp)
        self.assertTrue(res["valid"], res["errors"])
        self.assertFalse(res["seal_verified"])

        proc = subprocess.run(
            [
                sys.executable,
                os.path.join(THIS_DIR, "validate_track_b_dev_v1.py"),
                "--mode",
                "empty-template",
                "--prompts",
                pp,
                "--labels",
                lp,
                "--dispositions",
                dp,
                "--manifest",
                mp,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_02_fdev01_mode_separation_and_cryptographic_seal(self):
        """FDEV-01: draft/full never certify seal; seal rejects missing/tampered hashes, counts, status, or receipts."""
        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=40)
        with tempfile.TemporaryDirectory() as td:
            bundle = write_sealed_bundle(td, p_rows, l_rows)

            # Full mode passes quota checks but NEVER certifies seal
            res_full = validate_dataset(bundle["prompts"], bundle["labels"], mode="full", manifest_path=bundle["manifest"])
            self.assertTrue(res_full["valid"], res_full["errors"])
            self.assertFalse(res_full["seal_verified"])
            self.assertFalse(res_full["evaluation_authorized"])

            # Valid cryptographic seal passes with seal_verified=True
            res_seal = validate_dataset(bundle["prompts"], bundle["labels"], mode="seal", manifest_path=bundle["manifest"])
            self.assertTrue(res_seal["valid"], res_seal["errors"])
            self.assertTrue(res_seal["seal_verified"])
            self.assertTrue(res_seal["evaluation_authorized"])

            # Missing manifest fails seal
            res_no_man = validate_dataset(bundle["prompts"], bundle["labels"], mode="seal", manifest_path=None)
            self.assertFalse(res_no_man["valid"])
            self.assertFalse(res_no_man["seal_verified"])

            # Tamper prompt hash in manifest -> fails seal even with SEALED status string
            with open(bundle["manifest"], "r", encoding="utf-8") as f:
                man = json.load(f)
            tampered_hash = dict(man)
            tampered_hash["prompts_file"] = dict(man["prompts_file"], sha256="0" * 64)
            mp_bad = os.path.join(td, "bad_hash_manifest.json")
            with open(mp_bad, "w", encoding="utf-8") as f:
                json.dump(tampered_hash, f)
            res_bad_hash = validate_dataset(bundle["prompts"], bundle["labels"], mode="seal", manifest_path=mp_bad)
            self.assertFalse(res_bad_hash["valid"])
            self.assertFalse(res_bad_hash["seal_verified"])

            # Tamper protocol_sha256 -> fails seal
            tampered_proto = dict(man, protocol_sha256="f" * 64)
            mp_proto = os.path.join(td, "bad_proto_manifest.json")
            with open(mp_proto, "w", encoding="utf-8") as f:
                json.dump(tampered_proto, f)
            res_bad_proto = validate_dataset(bundle["prompts"], bundle["labels"], mode="seal", manifest_path=mp_proto)
            self.assertFalse(res_bad_proto["valid"])

            # Pending authorization ref -> fails seal
            tampered_auth = json.loads(json.dumps(man))
            tampered_auth["authorization_records"]["seal_approval_ref"] = "PENDING_HUMAN_APPROVAL"
            mp_auth = os.path.join(td, "bad_auth_manifest.json")
            with open(mp_auth, "w", encoding="utf-8") as f:
                json.dump(tampered_auth, f)
            res_bad_auth = validate_dataset(bundle["prompts"], bundle["labels"], mode="seal", manifest_path=mp_auth)
            self.assertFalse(res_bad_auth["valid"])

        # Unapproved seal receipt (approved=False) -> fails seal
        with tempfile.TemporaryDirectory() as td2:
            bundle2 = write_sealed_bundle(td2, p_rows, l_rows, seal_approved=False)
            res_unapp = validate_dataset(bundle2["prompts"], bundle2["labels"], mode="seal", manifest_path=bundle2["manifest"])
            self.assertFalse(res_unapp["valid"])
            self.assertFalse(res_unapp["seal_verified"])

    def test_03_three_plus_multi_shortfall_rejected(self):
        """Full and seal modes reject REQUIRED_MULTI with < 40 prompts having task_count >= 3."""
        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=39)
        with tempfile.TemporaryDirectory() as td:
            pp, lp = self._write_pair(td, p_rows, l_rows)
            res = validate_dataset(pp, lp, mode="full")
            self.assertFalse(res["valid"])
            self.assertTrue(any("3+-task" in e for e in res["errors"]))

    def test_04_fdev02_near_duplicate_blocks_seal_until_hash_bound_disposition(self):
        """FDEV-02: J3 >= 0.80 blocks seal without hash-bound disposition; prompt edit invalidates stale disposition."""
        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=40)
        # Make item 1 near-duplicate (J3 >= 0.80) of item 0 without being exact normalized duplicate
        p_rows[0]["prompt"] = "synthetic unique narrative workflow checking database transaction retry alpha one"
        p_rows[1]["prompt"] = "synthetic unique narrative workflow checking database transaction retry alpha two"
        ha = text_sha256(p_rows[0]["prompt"])
        hb = text_sha256(p_rows[1]["prompt"])

        with tempfile.TemporaryDirectory() as td:
            # 1) No disposition -> draft warns & stays unsealed; seal FAILS
            bundle_no_disp = write_sealed_bundle(td, p_rows, l_rows, dispositions_list=[])
            res_draft = validate_dataset(
                bundle_no_disp["prompts"], bundle_no_disp["labels"], mode="draft", dispositions_path=bundle_no_disp["dispositions"]
            )
            self.assertTrue(res_draft["valid"], res_draft["errors"])
            self.assertEqual(len(res_draft["flagged_near_duplicates"]), 1)

            res_seal_unres = validate_dataset(
                bundle_no_disp["prompts"], bundle_no_disp["labels"], mode="seal", manifest_path=bundle_no_disp["manifest"]
            )
            self.assertFalse(res_seal_unres["valid"])
            self.assertTrue(any("Unresolved near-duplicate" in e for e in res_seal_unres["errors"]))

            # 2) Add matching hash-bound disposition -> seal PASSES
            sim = res_draft["flagged_near_duplicates"][0]["trigram_jaccard"]
            disp = [
                {
                    "scope": "INTRA_DATASET",
                    "pair_id_a": p_rows[0]["id"],
                    "pair_id_b": p_rows[1]["id"],
                    "prompt_a_sha256": ha,
                    "prompt_b_sha256": hb,
                    "measured_trigram_jaccard": sim,
                    "reviewer_id": "synth_reviewer_01",
                    "decision": "KEEP_DISTINCT",
                    "rationale": "Distinct test intent verified independently for synthetic unit test.",
                }
            ]
            bundle_ok = write_sealed_bundle(td, p_rows, l_rows, dispositions_list=disp)
            res_seal_ok = validate_dataset(bundle_ok["prompts"], bundle_ok["labels"], mode="seal", manifest_path=bundle_ok["manifest"])
            self.assertTrue(res_seal_ok["valid"], res_seal_ok["errors"])
            self.assertTrue(res_seal_ok["seal_verified"])

            # 3) Mutate prompt_b slightly while keeping old disposition -> stale disposition hash FAILS seal
            p_rows[1]["prompt"] = "synthetic unique narrative workflow checking database transaction retry alpha six"
            bundle_stale = write_sealed_bundle(td, p_rows, l_rows, dispositions_list=disp)
            res_seal_stale = validate_dataset(
                bundle_stale["prompts"], bundle_stale["labels"], mode="seal", manifest_path=bundle_stale["manifest"]
            )
            self.assertFalse(res_seal_stale["valid"])
            self.assertTrue(any("Stale disposition hash mismatch" in e for e in res_seal_stale["errors"]))

            # 4) Rewrite prompt_b completely below threshold while keeping old disposition -> orphaned disposition FAILS seal
            p_rows[1]["prompt"] = "completely unrelated synthetic query xyzzy 998127 for distinctness test"
            bundle_orphan = write_sealed_bundle(td, p_rows, l_rows, dispositions_list=disp)
            res_seal_orphan = validate_dataset(
                bundle_orphan["prompts"], bundle_orphan["labels"], mode="seal", manifest_path=bundle_orphan["manifest"]
            )
            self.assertFalse(res_seal_orphan["valid"])
            self.assertTrue(any("Stale/orphaned disposition" in e for e in res_seal_orphan["errors"]))

    def test_05_fdev03_role_separation_and_adjudication_truthfulness(self):
        """FDEV-03: Pairwise 4-role separation, nested validation, honest unanimous check, explicit adjudication."""
        vp = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["prompt"]))
        vl = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["label"]))
        ap = json.loads(json.dumps(self.fixture["valid_adjudicated_pair"]["prompt"]))
        al = json.loads(json.dumps(self.fixture["valid_adjudicated_pair"]["label"]))

        with tempfile.TemporaryDirectory() as td:
            # Valid unanimous + valid adjudicated pair passes draft & emits governance_notice
            pp, lp = self._write_pair(td, [vp, ap], [vl, al])
            res_ok = validate_dataset(pp, lp, mode="draft")
            self.assertTrue(res_ok["valid"], res_ok["errors"])
            self.assertEqual(res_ok["governance_notice"], GOVERNANCE_NOTICE)

            # Adversarial mutations that must all fail
            def mut_adj_missing_rationale(p, l):
                l.pop("adjudication_rationale", None)

            def mut_adj_missing_id(p, l):
                l.pop("adjudicator_id", None)

            bad_unanimous_cases = [
                lambda p, l: p.update({"author_id": "synth_ann_a"}),  # author == annotator_a
                lambda p, l: p.update({"author_id": "synth_ann_b"}),  # author == annotator_b
                lambda p, l: l.update({"adjudicator_id": "synth_author_01"}),  # adjudicator == author
                lambda p, l: l.update({"adjudicator_id": "synth_ann_a"}),  # adjudicator == annotator_a
                lambda p, l: l["annotator_b"].update({"annotator_id": "synth_ann_a"}),  # A == B
                lambda p, l: l["annotator_b"].update({"required_skill_ids": ["automation"]}),  # fake unanimous
                lambda p, l: l["annotator_b"].update({"primary_partition": "REQUIRED_SINGLE", "task_count": 1, "required_skill_ids": ["automation"]}),  # fake unanimous partition
                lambda p, l: l["annotator_a"].update({"ambiguity_flag": True}),  # unanimous with ambiguity_flag=True
                lambda p, l: l["annotator_a"].update({"unexpected_key": 123}),  # nested additionalProperties
                lambda p, l: l["annotator_a"].update({"required_skill_ids": ["nonexistent-skill", "automation"]}),
            ]
            for mut in bad_unanimous_cases:
                pc = json.loads(json.dumps(vp))
                lc = json.loads(json.dumps(vl))
                mut(pc, lc)
                pp_b, lp_b = self._write_pair(td, [pc], [lc])
                r_bad = validate_dataset(pp_b, lp_b, mode="draft")
                self.assertFalse(r_bad["valid"], f"Expected failure for unanimous mutation; got {r_bad}")

            for mut in (mut_adj_missing_rationale, mut_adj_missing_id):
                pc = json.loads(json.dumps(ap))
                lc = json.loads(json.dumps(al))
                mut(pc, lc)
                pp_b, lp_b = self._write_pair(td, [pc], [lc])
                r_bad = validate_dataset(pp_b, lp_b, mode="draft")
                self.assertFalse(r_bad["valid"], f"Expected failure for adjudicated mutation; got {r_bad}")

    def test_06_fdev04_fdev06_quarantine_allowlist_and_synthetic_isolation(self):
        """FDEV-04 & FDEV-06: Auth required, realpath/hash/traversal/spoof/symlink checks, synthetic isolation."""
        vp = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["prompt"]))
        vl = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["label"]))

        with tempfile.TemporaryDirectory() as td:
            # 1) Reject restricted paths & missing auth receipt
            for bad in (
                "some/dir/dev_extension_v1.jsonl",
                "some/dir/confirmation_suite_v4.jsonl",
                "some/dir/writex_labels.jsonl",
                "../architecture_investigation/phase2_tuning_prompts_frozen_v1.jsonl",
            ):
                with self.assertRaises(PermissionError):
                    verify_allowlisted_historical_paths([bad], historical_overlap_auth_path=None)

            # 2) Spoofed file sharing allowlisted filename outside sandbox fails
            spoof_dir = os.path.join(td, "spoof")
            os.makedirs(spoof_dir, exist_ok=True)
            spoof_file = os.path.join(spoof_dir, "phase2_tuning_prompts_frozen_v1.jsonl")
            with open(spoof_file, "w", encoding="utf-8") as f:
                f.write(json.dumps({"id": "SPOOF-1", "prompt": "spoof content"}) + "\n")

            auth_receipt_path = os.path.join(td, "hist_auth.json")
            with open(auth_receipt_path, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "schema_version": "track_b_dev_v1_historical_overlap_auth_v1",
                        "receipt_type": "TRACK_B_DEV_V1_HISTORICAL_OVERLAP_AUTHORIZATION",
                        "dataset_name": "TRACK_B_DEV_V1",
                        "approved": True,
                        "approver_id": "human_reviewer_01",
                        "approval_ref": "D-DEV-OVL-SYNTH-01",
                        "approved_files": ["phase2_tuning_prompts_frozen_v1.jsonl"],
                    },
                    f,
                )
            with self.assertRaises(PermissionError):
                verify_allowlisted_historical_paths([spoof_file], historical_overlap_auth_path=auth_receipt_path)

            # 3) Symlink test when OS permits creating symlinks
            synth_root = os.path.join(td, "synth_hist")
            os.makedirs(synth_root, exist_ok=True)
            hist_file = os.path.join(synth_root, "synth_hist_dev_prompts.jsonl")
            hist_prompt = "synthetic alpha workflow first step second step third step case 002"
            with open(hist_file, "w", encoding="utf-8") as f:
                f.write(json.dumps({"id": "SYNTH-HIST-001", "prompt": hist_prompt}) + "\n")
            allowlist = SyntheticHistoricalAllowlist(
                sandbox_root=synth_root,
                files={"synth_hist_dev_prompts.jsonl": file_sha256(hist_file)},
            )
            link_path = os.path.join(synth_root, "link_hist.jsonl")
            try:
                os.symlink(hist_file, link_path)
            except (OSError, NotImplementedError):
                pass
            else:
                with self.assertRaises(PermissionError):
                    verify_allowlisted_historical_paths([link_path], synthetic_allowlist=allowlist)

            # 4) Synthetic allowlist detects J3 >= 0.80 overlap using ONLY temporary files (FDEV-06)
            pp, lp = self._write_pair(td, [vp], [vl])
            res_ovl = validate_dataset(
                pp,
                lp,
                mode="draft",
                historical_prompt_paths=[hist_file],
                synthetic_allowlist=allowlist,
            )
            self.assertTrue(res_ovl["valid"], res_ovl["errors"])
            self.assertEqual(len(res_ovl["historical_overlaps"]), 1)

            # 5) Synthetic allowlist MUST be rejected in seal mode
            p400, l400 = make_synthetic_400(self.skills, three_plus_count=40)
            seal_dir = os.path.join(td, "seal_test")
            os.makedirs(seal_dir, exist_ok=True)
            bundle = write_sealed_bundle(seal_dir, p400, l400)
            res_forbid = validate_dataset(
                bundle["prompts"],
                bundle["labels"],
                mode="seal",
                manifest_path=bundle["manifest"],
                historical_prompt_paths=[hist_file],
                synthetic_allowlist=allowlist,
            )
            self.assertFalse(res_forbid["valid"])
            self.assertFalse(res_forbid["seal_verified"])

    def test_07_fdev05_role_handoff_guides_blindness_hygiene(self):
        """FDEV-05: External author, blind annotator, and adjudicator guides contain zero internal failure IDs or metrics."""
        forbidden = (
            "AUTH-06",
            "DRR_FAILURE_ATTRIBUTION",
            "PH2-",
            "DEV2-",
            "VAL1-",
            "DEV-DIAG-",
            "85.07",
            "9.8684",
            "B2-A",
            "B2-B",
            "Router v4",
            "Router v5",
            "E6_tau_9_0",
        )
        gdir = os.path.join(THIS_DIR, "guides")
        for gname in ("EXTERNAL_AUTHOR_HANDOFF.md", "BLIND_ANNOTATOR_HANDOFF.md", "INDEPENDENT_ADJUDICATOR_HANDOFF.md"):
            gpath = os.path.join(gdir, gname)
            self.assertTrue(os.path.isfile(gpath), f"Missing guide {gpath}")
            with open(gpath, "r", encoding="utf-8") as f:
                txt = f.read()
            for tok in forbidden:
                self.assertNotIn(tok, txt, f"Guide {gname} leaked forbidden internal reference {tok!r}")

    def test_08_cons01_duplicate_json_key_rejection(self):
        """CONS-01: Duplicate JSON keys rejected in prompts JSONL, labels JSONL, manifests, and dispositions."""
        vp = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["prompt"]))
        vl = json.loads(json.dumps(self.fixture["valid_unanimous_pair"]["label"]))
        with tempfile.TemporaryDirectory() as td:
            pp = os.path.join(td, "dup_p.jsonl")
            lp = os.path.join(td, "ok_l.jsonl")
            raw_line = json.dumps(vp)[:-1] + ', "id": "TBDEV1-MLT-999"}'
            with open(pp, "w", encoding="utf-8") as f:
                f.write(raw_line + "\n")
            with open(lp, "w", encoding="utf-8") as f:
                f.write(json.dumps(vl) + "\n")
            res = validate_dataset(pp, lp, mode="draft")
            self.assertFalse(res["valid"])
            self.assertTrue(any("Duplicate JSON key" in e for e in res["errors"]))

    def test_09_fdev06_bundled_catalog_and_cli_seal(self):
        """FDEV-06: Standalone bundled catalog resolves and CLI exits 0 on valid sealed synthetic dataset."""
        self.assertEqual(resolve_default_catalog_path(), BUNDLED_CATALOG_PATH)
        self.assertEqual(file_sha256(BUNDLED_CATALOG_PATH), PINNED_CATALOG_SHA256)

        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=40)
        with tempfile.TemporaryDirectory() as td:
            bundle = write_sealed_bundle(td, p_rows, l_rows)
            proc = subprocess.run(
                [
                    sys.executable,
                    os.path.join(THIS_DIR, "validate_track_b_dev_v1.py"),
                    "--mode",
                    "seal",
                    "--prompts",
                    bundle["prompts"],
                    "--labels",
                    bundle["labels"],
                    "--manifest",
                    bundle["manifest"],
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            out = json.loads(proc.stdout)
            self.assertTrue(out["seal_verified"])
            self.assertTrue(out["evaluation_authorized"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
