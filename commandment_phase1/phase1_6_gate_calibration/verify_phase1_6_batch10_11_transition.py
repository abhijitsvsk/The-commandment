#!/usr/bin/env python3
"""
verify_phase1_6_batch10_11_transition.py
Cryptographic and structural verification script for Batch 10 Adjudication
and Batch 11 Capability-Gap Independent Audit transition in The Commandment Phase 1.6A.
"""

import hashlib
import json
import os
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
MANIFEST_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_manifest_v11.json")
HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")

PASSED = "[PASS]"
FAILED = "[FAIL]"

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def get_file_size(file_path):
    return os.path.getsize(file_path)

def main():
    print("=" * 80)
    print("THE COMMANDMENT: BATCH 10 ADJUDICATION & BATCH 11 AUDIT VERIFICATION")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Production Hook Disabled
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Production Hook State ---")
    if not os.path.isfile(HOOKS_PATH):
        print(f"{FAILED} Hooks configuration file missing: {HOOKS_PATH}")
        all_ok = False
    else:
        with open(HOOKS_PATH, "r", encoding="utf-8") as f:
            hooks_cfg = json.load(f)
        hook_enabled = hooks_cfg.get("phase0-spike-hook", {}).get("enabled", None)
        if hook_enabled is False:
            print(f"{PASSED} Production hook disabled: phase0-spike-hook.enabled = False")
        else:
            print(f"{FAILED} Production hook enabled or missing! Found: {hook_enabled}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 2: Manifest v11 Integrity & Registered Artifacts
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Manifest v11 Artifacts & Checksums ---")
    if not os.path.isfile(MANIFEST_PATH):
        print(f"{FAILED} Manifest v11 missing: {MANIFEST_PATH}")
        sys.exit(1)

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    artifacts = manifest.get("artifacts", {})
    print(f"Manifest registers {len(artifacts)} artifacts.")

    expected_artifacts = [
        "phase1_6_calibration_prompts_v1.jsonl",
        "phase1_6_calibration_labels_proposed_v1.jsonl",
        "phase1_6_calibration_prompts_v2.jsonl",
        "phase1_6_calibration_labels_proposed_v2.jsonl",
        "phase1_6_calibration_review.md",
        "phase1_6_gate_calibration_protocol.md",
        "phase1_6_gate_calibration_protocol_v2.md",
        "phase1_6_gate_calibration_protocol_v3.md",
        "phase1_6_calibration_manifest.json",
        "phase1_6_calibration_manifest_v2.json",
        "phase1_6_calibration_manifest_v3.json",
        "phase1_6_calibration_manifest_v4.json",
        "phase1_6_calibration_manifest_v5.json",
        "phase1_6_calibration_manifest_v6.json",
        "phase1_6_calibration_decision_log.md",
        "phase1_6_calibration_decision_log_v2.md",
        "phase1_6_calibration_decision_log_v3.md",
        "phase1_6_calibration_decision_log_v4.md",
        "phase1_6_calibration_decision_log_v5.md",
        "phase1_6_calibration_decision_log_v6.md",
        "phase1_6_batch3_label_audit.md",
        "phase1_6_batch4_label_audit.md",
        "phase1_6_batch5_label_audit.md",
        "phase1_6_batch6_label_audit.md",
        "phase1_6_batch7_label_audit.md",
        "phase1_6_calibration_manifest_v7.json",
        "phase1_6_calibration_labels_proposed_v3.jsonl",
        "phase1_6_calibration_decision_log_v7.md",
        "phase1_6_batch8_label_audit.md",
        "phase1_6_calibration_manifest_v8.json",
        "phase1_6_calibration_labels_proposed_v4.jsonl",
        "phase1_6_calibration_decision_log_v8.md",
        "phase1_6_batch9_label_audit.md",
        "phase1_6_calibration_manifest_v9.json",
        "phase1_6_calibration_labels_proposed_v5.jsonl",
        "phase1_6_calibration_decision_log_v9.md",
        "phase1_6_batch10_label_audit.md",
        "phase1_6_calibration_manifest_v10.json",
        "phase1_6_calibration_labels_proposed_v6.jsonl",
        "phase1_6_calibration_decision_log_v10.md",
        "phase1_6_batch11_label_audit.md",
    ]

    missing_expected = set(expected_artifacts) - set(artifacts.keys())
    if missing_expected:
        print(f"{FAILED} Missing expected registered artifacts in manifest v11: {missing_expected}")
        all_ok = False
    else:
        print(f"{PASSED} All 41 expected artifacts registered in manifest v11.")

    checksum_errors = 0
    for art_name, art_meta in artifacts.items():
        rel_path = art_meta["path"]
        full_path = os.path.join(WORKSPACE_ROOT, rel_path)
        if not os.path.isfile(full_path):
            print(f"{FAILED} File missing on disk: {rel_path}")
            checksum_errors += 1
            all_ok = False
            continue
        actual_hash = compute_sha256(full_path)
        actual_size = get_file_size(full_path)
        expected_hash = art_meta["sha256"]
        expected_size = art_meta["size_bytes"]
        if actual_hash != expected_hash:
            print(f"{FAILED} Checksum mismatch for {art_name}!")
            print(f"  Expected: {expected_hash}")
            print(f"  Actual:   {actual_hash}")
            checksum_errors += 1
            all_ok = False
        elif actual_size != expected_size:
            print(f"{FAILED} Size mismatch for {art_name}!")
            print(f"  Expected: {expected_size} B")
            print(f"  Actual:   {actual_size} B")
            checksum_errors += 1
            all_ok = False

    if checksum_errors == 0:
        print(f"{PASSED} All 41 registered artifacts passed SHA-256 and byte-size checks.")

    # -------------------------------------------------------------------------
    # Check 3: Frozen Baseline Integrity
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Frozen Baseline Integrity ---")
    baselines = {
        "prompts_v1": ("phase1_6_calibration_prompts_v1.jsonl", "fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b"),
        "labels_v1": ("phase1_6_calibration_labels_proposed_v1.jsonl", "660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2"),
        "protocol_v2": ("phase1_6_gate_calibration_protocol_v2.md", "04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c"),
        "protocol_v3": ("phase1_6_gate_calibration_protocol_v3.md", "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c"),
        "prompts_v2": ("phase1_6_calibration_prompts_v2.jsonl", "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e"),
        "manifest_v10": ("phase1_6_calibration_manifest_v10.json", "5c9c36c202d07e362ddf78b9219c00fc4609b97e0a3af4b72078d281fc4d9397"),
        "labels_v5": ("phase1_6_calibration_labels_proposed_v5.jsonl", "58e930c623b518f55f0c47a246bb4b6c5ae5f8936aa913c2b3e33298cc462dce"),
        "decision_log_v9": ("phase1_6_calibration_decision_log_v9.md", "1c69698417509e8cacd30be1706a7f15a19fe8aa55750b98d4718c8b0978ad34"),
        "batch10_audit": ("phase1_6_batch10_label_audit.md", "2be68465f87ce2c3f2791f8bc74bf5ca3de070467be138cc6e414cc9fb54f594"),
    }
    baseline_errors = 0
    for name, (fname, exp_hash) in baselines.items():
        act_hash = compute_sha256(os.path.join(CAL_DIR, fname))
        if act_hash != exp_hash:
            print(f"{FAILED} Baseline {name} ({fname}) corrupted! Actual: {act_hash}")
            baseline_errors += 1
            all_ok = False
        else:
            print(f"{PASSED} Baseline {name} intact: {act_hash[:16]}...")

    # -------------------------------------------------------------------------
    # Check 4: Dataset Structural Integrity & Partition Counts
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Dataset Partition & Record Count Checks ---")
    prompts_file = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
    labels_v6_file = os.path.join(CAL_DIR, "phase1_6_calibration_labels_proposed_v6.jsonl")
    labels_v5_file = os.path.join(CAL_DIR, "phase1_6_calibration_labels_proposed_v5.jsonl")

    prompts_records = []
    with open(prompts_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                prompts_records.append(json.loads(line))
    if len(prompts_records) == 121:
        print(f"{PASSED} prompts_v2.jsonl has exactly 121 records.")
    else:
        print(f"{FAILED} prompts_v2.jsonl has {len(prompts_records)} records; expected 121.")
        all_ok = False

    labels_v6_records = []
    with open(labels_v6_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                labels_v6_records.append(json.loads(line))
    if len(labels_v6_records) == 121:
        print(f"{PASSED} labels_proposed_v6.jsonl has exactly 121 records.")
    else:
        print(f"{FAILED} labels_proposed_v6.jsonl has {len(labels_v6_records)} records; expected 121.")
        all_ok = False

    p_meta = manifest.get("partitions", {})
    c_neg = p_meta.get("no_skill_negative_controls", {}).get("count")
    c_req = p_meta.get("required_skill_prompts", {}).get("count")
    c_gaps = p_meta.get("operational_capability_gaps", {}).get("count")
    c_amb = p_meta.get("ambiguous_intent_prompts", {}).get("count")
    c_ctx = p_meta.get("context_dependent_prompts", {}).get("count")
    if (c_neg, c_req, c_gaps, c_amb, c_ctx) == (60, 31, 20, 7, 3):
        print(f"{PASSED} Protocol v3 partition counts strictly verified: 60 + 31 + 20 + 7 + 3 = 121.")
    else:
        print(f"{FAILED} Partition counts mismatch: {c_neg}, {c_req}, {c_gaps}, {c_amb}, {c_ctx}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Batch 10 Decision Verification in labels_proposed_v6.jsonl
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Batch 10 Capability-Gap Adjudication & Metadata Corrections ---")
    b10_expected = {
        "CAL-91": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["reverse-engineer-anything", "chrome-devtools", "gcloud"]),
        "CAL-92": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["gcloud", "chrome-devtools"]),
        "CAL-93": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["automation", "gsd-execute-phase", "gcloud"]),
        "CAL-94": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["reverse-engineer-anything", "chrome-devtools"]),
        "CAL-95": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["gsheets", "gcloud"]),
        "CAL-96": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["automation", "generative_ui"]),
        "CAL-97": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["gsd-add-todo", "gsd-add-backlog"]),
        "CAL-98": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["gcloud"]),
        "CAL-99": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["chrome-devtools", "contextguard"]),
        "CAL-100": ("AMBIGUOUS_OR_UNCERTAIN", "capability_gap", [], [], [], ["chrome-devtools", "reverse-engineer-anything"]),
    }

    labels_v6_by_id = {r["id"]: r for r in labels_v6_records}
    b10_errors = 0
    for pid, (exp_cls, exp_case, exp_req, exp_acc, exp_fb, exp_dist) in b10_expected.items():
        rec = labels_v6_by_id.get(pid)
        if not rec:
            print(f"{FAILED} Record {pid} missing in labels_proposed_v6.jsonl")
            b10_errors += 1
            all_ok = False
            continue
        if rec.get("requirement_class") != exp_cls:
            print(f"{FAILED} {pid} requirement_class mismatch: {rec.get('requirement_class')} != {exp_cls}")
            b10_errors += 1
            all_ok = False
        if rec.get("case_type") != exp_case:
            print(f"{FAILED} {pid} case_type mismatch: {rec.get('case_type')} != {exp_case}")
            b10_errors += 1
            all_ok = False
        if rec.get("required_skills") != exp_req:
            print(f"{FAILED} {pid} required_skills mismatch: {rec.get('required_skills')} != {exp_req}")
            b10_errors += 1
            all_ok = False
        if rec.get("acceptable_skills") != exp_acc:
            print(f"{FAILED} {pid} acceptable_skills mismatch: {rec.get('acceptable_skills')} != {exp_acc}")
            b10_errors += 1
            all_ok = False
        if rec.get("fallback_candidates") != exp_fb:
            print(f"{FAILED} {pid} fallback_candidates mismatch: {rec.get('fallback_candidates')} != {exp_fb}")
            b10_errors += 1
            all_ok = False
        act_dist = rec.get("known_negative_examples", [])
        if act_dist != exp_dist:
            print(f"{FAILED} {pid} known_negative_examples mismatch: {act_dist} != {exp_dist}")
            b10_errors += 1
            all_ok = False

    if b10_errors == 0:
        print(f"{PASSED} All 10 Batch 10 records in v6 strictly match authorized human decisions.")

    # Check diff between v5 and v6: exactly 10 records modified (CAL-91..CAL-100)
    labels_v5_records = []
    with open(labels_v5_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                labels_v5_records.append(json.loads(line))
    diff_pids = []
    for r5, r6 in zip(labels_v5_records, labels_v6_records):
        if r5 != r6:
            diff_pids.append(r6["id"])
    if diff_pids == [f"CAL-{i}" for i in range(91, 101)]:
        print(f"{PASSED} Exactly the 10 Batch 10 records were modified between v5 and v6 (111 records untouched).")
    else:
        print(f"{FAILED} Unexpected record differences between v5 and v6: {diff_pids}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Decision Log v10 Structure
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Decision Log v10 Structure ---")
    dec_log_v10 = os.path.join(CAL_DIR, "phase1_6_calibration_decision_log_v10.md")
    with open(dec_log_v10, "r", encoding="utf-8") as f:
        log_content = f.read()

    sec39_found = "## 39. Batch 10 Human Approval & Operational Capability-Gap Adjudication (CAL-91 through CAL-100)" in log_content
    sec40_found = "## 40. Successor Dataset v6 Generation" in log_content
    sec41_found = "## 41. Cumulative Human Review Progress" in log_content
    if sec39_found and sec40_found and sec41_found:
        print(f"{PASSED} Decision Log v10 contains Sections 39, 40, and 41.")
    else:
        print(f"{FAILED} Missing sections in Decision Log v10: Sec39={sec39_found}, Sec40={sec40_found}, Sec41={sec41_found}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Batch 11 Independent Audit Report Verification
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Batch 11 Capability-Gap Audit Report Verification ---")
    b11_audit_file = os.path.join(CAL_DIR, "phase1_6_batch11_label_audit.md")
    with open(b11_audit_file, "r", encoding="utf-8") as f:
        b11_text = f.read()

    status_ok = "AUDITED_AWAITING_HUMAN_DECISION" in b11_text
    all_cal_covered = all(f"### `CAL-{i}`" in b11_text for i in range(101, 111))
    no_higher_cal = not any(f"### `CAL-{i}`" in b11_text for i in range(111, 122))

    if status_ok:
        print(f"{PASSED} Batch 11 audit status is AUDITED_AWAITING_HUMAN_DECISION.")
    else:
        print(f"{FAILED} Batch 11 audit status missing or incorrect.")
        all_ok = False

    if all_cal_covered and no_higher_cal:
        print(f"{PASSED} Batch 11 covers exactly CAL-101 through CAL-110 without leaking CAL-111+.")
    else:
        print(f"{FAILED} Batch 11 coverage mismatch! Covers all CAL-101..110: {all_cal_covered}, Leaks CAL-111+: {not no_higher_cal}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Final Result
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL VERIFICATION STAGES PASSED WITHOUT DEFECT.")
        print("Ready for human review and adjudication of Batch 11.")
        print("=" * 80)
        return 0
    else:
        print("[ERROR] VERIFICATION FAILED. Review failed checks above.")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
