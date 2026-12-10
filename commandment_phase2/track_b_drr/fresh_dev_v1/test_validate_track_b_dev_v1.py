#!/usr/bin/env python3
"""
test_validate_track_b_dev_v1.py
Synthetic unit tests for TRACK_B_DEV_V1 validator infrastructure.
Uses only synthetic dummy strings/objects in TemporaryDirectory; zero real dataset generation.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, THIS_DIR)

from validate_track_b_dev_v1 import (
    PINNED_CATALOG_SHA256,
    load_canonical_skills,
    validate_dataset,
    verify_allowlisted_historical_paths,
)


def make_synthetic_400(skills: list[str], three_plus_count: int = 40) -> tuple[list[dict], list[dict]]:
    """Build deterministic dummy synthetic 400-record dataset inside memory for validator verification only."""
    prompts = []
    labels = []
    specs = (
        [("NEGATIVE_CONTROL", "ORDINARY", "NEG-ORD", 0, []) for _ in range(60)]
        + [("NEGATIVE_CONTROL", "HARD_TECHNICAL", "NEG-HARD", 0, []) for _ in range(60)]
        + [("REQUIRED_SINGLE", "NONE", "SGL", 1, [skills[i % len(skills)]]) for i in range(100)]
        + [
            ("REQUIRED_MULTI", "NONE", "MLT", 3 if i < three_plus_count else 2, [skills[i % len(skills)], skills[(i + 7) % len(skills)]])
            for i in range(100)
        ]
        + [("CAPABILITY_GAP", "NONE", "GAP", 1, []) for _ in range(50)]
        + [("CROSS_PROVIDER_EDGE", "NONE", "XPR", 1, [skills[i % len(skills)]]) for i in range(30)]
    )

    counters = {}
    for idx, (cat, sub, tag, tcnt, reqs) in enumerate(specs):
        counters[tag] = counters.get(tag, 0) + 1
        pid = f"TBDEV1-{tag}-{counters[tag]:03d}"
        # Unique distinct tokens per synthetic record so trigram Jaccard stays well below 0.80
        unique_txt = f"synthetic dummy validator payload token{idx:03d} group{idx:03x} flavor{idx * 17:04x} partition {tag.lower()}"
        prompts.append({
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
        })
        labels.append({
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
                "required_skill_ids": reqs,
                "ambiguity_flag": False,
            },
            "annotator_b": {
                "annotator_id": "synth_ann_b",
                "primary_partition": cat,
                "required_skill_ids": reqs,
                "ambiguity_flag": False,
            },
            "adjudicator_status": "AGREE_UNANIMOUS",
            "ambiguity_flag": False,
            "rationale": "synthetic unanimous test label",
        })
    return prompts, labels


class TestTrackBDevV1Validator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = sorted(load_canonical_skills())
        with open(os.path.join(THIS_DIR, "fixtures", "synthetic_validator_fixtures.json"), "r", encoding="utf-8") as ff:
            cls.fixture = json.load(ff)

    def _write_pair(self, tmpdir: str, p_rows: list[dict], l_rows: list[dict], manifest: dict | None = None):
        pp = os.path.join(tmpdir, "p.jsonl")
        lp = os.path.join(tmpdir, "l.jsonl")
        with open(pp, "w", encoding="utf-8") as f:
            for r in p_rows:
                f.write(json.dumps(r) + "\n")
        with open(lp, "w", encoding="utf-8") as f:
            for r in l_rows:
                f.write(json.dumps(r) + "\n")
        mp = None
        if manifest is not None:
            mp = os.path.join(tmpdir, "m.json")
            with open(mp, "w", encoding="utf-8") as f:
                json.dump(manifest, f)
        return pp, lp, mp

    def test_01_empty_templates_and_manifest_pass(self):
        """Provided empty templates & template manifest must pass --check-empty-template cleanly."""
        tdir = os.path.join(THIS_DIR, "templates")
        pp = os.path.join(tdir, "track_b_dev_v1_prompts.template.jsonl")
        lp = os.path.join(tdir, "track_b_dev_v1_labels.template.jsonl")
        mp = os.path.join(tdir, "track_b_dev_v1_dataset_manifest.template.json")
        res = validate_dataset(pp, lp, manifest_path=mp, check_empty_template=True)
        self.assertTrue(res["valid"], res["errors"])
        self.assertEqual(res["counts"], {"prompts": 0, "labels": 0})

        # Also test CLI exit=0 on empty templates
        proc = subprocess.run(
            [sys.executable, os.path.join(THIS_DIR, "validate_track_b_dev_v1.py"), "--prompts", pp, "--labels", lp, "--manifest", mp, "--check-empty-template"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_02_strict_400_synthetic_dataset_passes(self):
        """A full synthetic N=400 dataset matching all stratum & 3+-task quotas passes strict validation."""
        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=40)
        man = {
            "schema_version": "track_b_dev_v1_dataset_manifest_v1",
            "dataset_name": "TRACK_B_DEV_V1",
            "status": "SEALED_FOR_AUTHORIZED_EVALUATION",
            "canonical_catalog_sha256": PINNED_CATALOG_SHA256,
            "quarantine_attestation": {
                "dev_extension_v1_accessed": False,
                "confirmation_suites_accessed": False,
                "historical_dev_only_allowlist": True,
            },
        }
        with tempfile.TemporaryDirectory() as td:
            pp, lp, mp = self._write_pair(td, p_rows, l_rows, man)
            res = validate_dataset(pp, lp, manifest_path=mp, allow_partial=False)
            self.assertTrue(res["valid"], res["errors"])
            self.assertEqual(res["counts"]["total"], 400)
            self.assertEqual(res["counts"]["required_multi_three_plus"], 40)

    def test_03_three_plus_multi_shortfall_rejected(self):
        """Strict mode rejects REQUIRED_MULTI with only 39 prompts having task_count >= 3."""
        p_rows, l_rows = make_synthetic_400(self.skills, three_plus_count=39)
        with tempfile.TemporaryDirectory() as td:
            pp, lp, _ = self._write_pair(td, p_rows, l_rows)
            res = validate_dataset(pp, lp, allow_partial=False)
            self.assertFalse(res["valid"])
            self.assertTrue(any("3+-task" in e for e in res["errors"]))

    def test_04_exact_duplicate_and_trigram_jaccard_flag(self):
        """Exact normalized duplicate fails validation; >=0.80 trigram Jaccard raises review warning."""
        vp = dict(self.fixture["valid_pair"]["prompt"])
        vl = dict(self.fixture["valid_pair"]["label"])
        vp2 = dict(vp, id="TBDEV1-MLT-002", prompt=vp["prompt"].upper() + "!!!")
        vl2 = dict(vl, id="TBDEV1-MLT-002")
        with tempfile.TemporaryDirectory() as td:
            pp, lp, _ = self._write_pair(td, [vp, vp2], [vl, vl2])
            res_dup = validate_dataset(pp, lp, allow_partial=True)
            self.assertFalse(res_dup["valid"])
            self.assertTrue(any("Exact normalized duplicate" in e for e in res_dup["errors"]))

            # Near-duplicate >= 0.80 trigram Jaccard (small character edit, different normalized text)
            vp3 = dict(vp, id="TBDEV1-MLT-003", prompt="synthetic alpha workflow first step second step third step case 009")
            vl3 = dict(vl, id="TBDEV1-MLT-003")
            pp, lp, _ = self._write_pair(td, [vp, vp3], [vl, vl3])
            res_near = validate_dataset(pp, lp, allow_partial=True)
            self.assertTrue(res_near["valid"])
            self.assertEqual(len(res_near["flagged_near_duplicates"]), 1)
            self.assertGreaterEqual(res_near["flagged_near_duplicates"][0]["trigram_jaccard"], 0.80)

    def test_05_canonical_skill_disjoint_alternatives_and_annotator_rules(self):
        """Rejects unknown skill IDs, overlapping alternatives, identical annotators, and negative skills."""
        vp = dict(self.fixture["valid_pair"]["prompt"])
        vl = dict(self.fixture["valid_pair"]["label"])

        bad_cases = [
            lambda p, l: l.update({"required_skill_ids": ["fake-skill", "automation"]}),
            lambda p, l: l.update({"acceptable_alternatives": ["a11y-debugging"]}),  # overlaps required
            lambda p, l: l.update({"annotator_b": dict(l["annotator_a"])}),  # same annotator
            lambda p, l: l.update({"adjudicator_status": "PENDING"}),
            lambda p, l: (p.update({"primary_partition": "NEGATIVE_CONTROL", "negative_subtype": "ORDINARY", "id": "TBDEV1-NEG-ORD-001"}), l.update({"primary_partition": "NEGATIVE_CONTROL", "negative_subtype": "ORDINARY", "id": "TBDEV1-NEG-ORD-001"})),  # negative with non-empty required skills
        ]
        with tempfile.TemporaryDirectory() as td:
            for mutator in bad_cases:
                p_copy = json.loads(json.dumps(vp))
                l_copy = json.loads(json.dumps(vl))
                mutator(p_copy, l_copy)
                pp, lp, _ = self._write_pair(td, [p_copy], [l_copy])
                res = validate_dataset(pp, lp, allow_partial=True)
                self.assertFalse(res["valid"])

    def test_06_quarantine_allowlist_enforcement(self):
        """Historical overlap checker must reject Dev-Extension / confirmation / non-allowlisted paths."""
        for bad_path in (
            "some/dir/dev_extension_v1.jsonl",
            "some/dir/confirmation_suite_v4.jsonl",
            "some/dir/writex_labels.jsonl",
            "some/dir/arbitrary_other_file.jsonl",
        ):
            with self.assertRaises(PermissionError):
                verify_allowlisted_historical_paths([bad_path])

        # Verify allowlist passes synthetic check against fixture without leaking
        hist_p = os.path.join(os.path.abspath(os.path.join(THIS_DIR, "..", "..")), "architecture_investigation", "phase2_tuning_prompts_frozen_v1.jsonl")
        self.assertEqual(verify_allowlisted_historical_paths([hist_p]), [hist_p])


if __name__ == "__main__":
    unittest.main(verbosity=2)
