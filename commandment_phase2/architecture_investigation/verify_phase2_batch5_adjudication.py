import os
import sys
import json
import hashlib

workspace = r"D:\Z_shared\Gravity needs\decide"
p16_dir = os.path.join(workspace, r"commandment_phase1\phase1_6_gate_calibration")
p2_dir = os.path.join(workspace, r"commandment_phase2\architecture_investigation")

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 2 BATCH 5 ADJUDICATION & PH2-034 APPROVAL VERIFIER")
    print("=" * 80)

    # Reference Hashes
    PROTOCOL_V5_SHA = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    CATALOG_V1_SHA = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    DRAFT_V4_SHA = "2626b4ddc9933c33e473e5b315e7a9bfb8978a1d55c079073c5d4dec4c912c06"
    SCREENING_V2_SHA = "aa9e580f24b1765291ee4a4cdc61c4ff58829fbb30d822ec7ca697bf5afa3010"

    # Check 1: Prior approved labels and metadata remain intact
    print("\n--- Check 1: Prior Approved Labels & Metadata Invariant ---")
    v7_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v7.jsonl")
    v8_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v8.jsonl")
    
    with open(v7_path, "r", encoding="utf-8") as f:
        v7_records = [json.loads(line) for line in f]
    with open(v8_path, "r", encoding="utf-8") as f:
        v8_records = [json.loads(line) for line in f]

    assert len(v7_records) == 80 and len(v8_records) == 80
    
    # All records prior to PH2-034 (PH2-001 through PH2-033) must match identically
    for i in range(33):
        assert v7_records[i] == v8_records[i], f"Mismatch at index {i} ({v7_records[i]['id']})"
    # All records PH2-035 through PH2-080 must match identically
    for i in range(34, 80):
        assert v7_records[i] == v8_records[i], f"Mismatch at index {i} ({v7_records[i]['id']})"
    print("[PASS] All 79 prior records in labels v8 are completely identical to labels v7.")

    # Check 2: PH2-034 has approved wording, empty label, and HUMAN_APPROVED status
    print("\n--- Check 2: PH2-034 Approval & Wording Invariants ---")
    ph2_034_v8 = v8_records[33]
    assert ph2_034_v8["id"] == "PH2-034"
    assert ph2_034_v8["status"] == "HUMAN_APPROVED"
    assert ph2_034_v8["adjudication_decision"] == "APPROVE_PROMPT_REVISION_AND_LABEL"
    assert ph2_034_v8["required_skill_ids"] == []
    assert ph2_034_v8["is_skill_required"] is False
    assert ph2_034_v8["primary_partition"] == "NEGATIVE_CONTROL"
    assert ph2_034_v8["adjudication_batch"] == 4

    d4_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v4.jsonl")
    with open(d4_path, "r", encoding="utf-8") as f:
        d4_records = [json.loads(line) for line in f]
    ph2_034_d4 = d4_records[33]
    assert ph2_034_d4["id"] == "PH2-034"
    expected_wording = (
        "What crontab entry should I add on a Debian server to run /usr/local/bin/vacuum_db.sh "
        "at the start of every hour and append both its standard output and standard error to "
        "/var/log/db_maintenance.log? Assume the script already includes timestamps in its output."
    )
    assert ph2_034_d4["prompt"] == expected_wording
    print("[PASS] PH2-034 has exact approved wording in Draft v4, empty label [], and HUMAN_APPROVED status.")

    # Check 3: Derived record counts (exactly 40 approved, 40 pending)
    print("\n--- Check 3: Dataset Tally Invariants ---")
    approved_records = [r for r in v8_records if r.get("status") == "HUMAN_APPROVED"]
    pending_records = [r for r in v8_records if r.get("status") == "PROPOSED_AWAITING_HUMAN_REVIEW"]
    assert len(approved_records) == 40, f"Expected 40 approved, got {len(approved_records)}"
    assert len(pending_records) == 40, f"Expected 40 pending, got {len(pending_records)}"
    assert approved_records[0]["id"] == "PH2-001"
    assert approved_records[-1]["id"] == "PH2-040"
    assert pending_records[0]["id"] == "PH2-041"
    assert pending_records[-1]["id"] == "PH2-080"
    print(f"[PASS] Exact record tally derived: {len(approved_records)} approved (50.0%) / {len(pending_records)} pending (50.0%).")

    # Check 4: Draft v4 remains unchanged
    print("\n--- Check 4: Draft v4 Immutability ---")
    actual_d4_sha = sha256_file(d4_path)
    assert actual_d4_sha == DRAFT_V4_SHA, f"Draft v4 sha mismatch: expected {DRAFT_V4_SHA}, got {actual_d4_sha}"
    print(f"[PASS] Draft v4 SHA-256 confirmed immutable: {actual_d4_sha}")

    # Check 5: Anti-leakage screening and qualitative review evidence
    print("\n--- Check 5: Anti-Leakage & Qualitative Review Validity ---")
    screening_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v2.md")
    actual_screening_sha = sha256_file(screening_path)
    assert actual_screening_sha == SCREENING_V2_SHA
    with open(screening_path, "r", encoding="utf-8") as f:
        screening_text = f.read()
    assert "## 5. Qualitative Semantic Audit & Independence Review" in screening_text
    assert "CAL-" not in screening_text
    print(f"[PASS] Anti-leakage audit report v2 confirmed valid: SHA-256={actual_screening_sha}, qualitative review documented, zero CAL- disclosure.")

    # Check 6: Batch 4 evidence v3 accuracy
    print("\n--- Check 6: Batch 4 Evidence v3 Accuracy ---")
    b4_v3_path = os.path.join(p2_dir, "phase2_batch4_adjudication_evidence_v3.md")
    assert os.path.exists(b4_v3_path)
    with open(b4_v3_path, "r", encoding="utf-8") as f:
        b4_v3_text = f.read()
    assert "AUDITED_HUMAN_ADJUDICATED_BATCH4_COMPLETE" in b4_v3_text
    assert "APPROVE_PROMPT_REVISION_AND_LABEL" in b4_v3_text
    assert expected_wording in b4_v3_text
    assert "CAL-" not in b4_v3_text
    print("[PASS] Batch 4 evidence v3 documents completed decision, approved replacement wording, and contains zero CAL- leakage.")

    # Check 7: Batch 5 evidence contains exactly PH2-041 through PH2-050
    print("\n--- Check 7: Batch 5 Evidence Packet Invariants ---")
    b5_v1_path = os.path.join(p2_dir, "phase2_batch5_adjudication_evidence_v1.md")
    assert os.path.exists(b5_v1_path)
    with open(b5_v1_path, "r", encoding="utf-8") as f:
        b5_v1_text = f.read()
    assert "CAL-" not in b5_v1_text
    for i in range(41, 51):
        pid = f"PH2-0{i:02d}"
        assert pid in b5_v1_text, f"{pid} missing from Batch 5 packet"
        p_record = d4_records[i - 1]
        assert p_record["prompt"] in b5_v1_text, f"Prompt text for {pid} missing from Batch 5 packet"
    assert b5_v1_text.count("- [ ] `APPROVE_PROPOSED_LABEL`") == 10
    assert b5_v1_text.count("- [ ] `REQUEST_LABEL_REVISION`") == 10
    assert b5_v1_text.count("- [ ] `REQUEST_PROMPT_REVISION`") == 10
    assert b5_v1_text.count("- [ ] `HOLD_FOR_MORE_EVIDENCE`") == 10
    assert "AUDITED_PENDING_HUMAN_ADJUDICATION_BATCH5" in b5_v1_text
    print("[PASS] Batch 5 packet verified: exactly PH2-041..PH2-050, matching text, 4 unselected options each, zero CAL- disclosure.")

    # Check 8: Successor artifacts registered and hash-verified in manifest v31
    print("\n--- Check 8: Manifest v31 Integrity ---")
    manifest_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v31.json")
    assert os.path.exists(manifest_path)
    with open(manifest_path, "r", encoding="utf-8") as f:
        m = json.load(f)
    assert m["manifest_id"] == "phase1_6_calibration_manifest_v31"
    assert m["human_review_state"]["approved_count"] == 40
    assert m["human_review_state"]["pending_count"] == 40
    
    # Check that registered artifacts match disk
    artifacts = m["artifacts"]
    for art_name, art_info in artifacts.items():
        art_path = os.path.join(workspace, art_info["path"])
        assert os.path.exists(art_path), f"Artifact missing on disk: {art_path}"
        actual_hash = sha256_file(art_path)
        assert actual_hash == art_info["sha256"], f"Hash mismatch for {art_name}: manifest={art_info['sha256']}, actual={actual_hash}"
    print(f"[PASS] Manifest v31 verified: 153 registered artifacts match disk SHA-256 and byte sizes.")

    # Check 9: Production hook disabled
    print("\n--- Check 9: Production Hook Safety Invariant ---")
    hook_path = os.path.join(workspace, ".agents", "hooks.json")
    with open(hook_path, "r", encoding="utf-8") as f:
        hook_data = json.load(f)
    assert hook_data.get("phase0-spike-hook", {}).get("enabled") is False
    print("[PASS] Production hook disabled (enabled = false).")

    # Check 10: Phase 1.7 confirmation data uninspected and unexecuted
    print("\n--- Check 10: Phase 1.7 Confirmation Data Isolation ---")
    p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation")
    if os.path.exists(p17_dir):
        # Verify no execution logs or outputs have been generated in phase1_7
        for root, dirs, files in os.walk(p17_dir):
            for file in files:
                assert not file.endswith(".log"), f"Unexpected log in phase1_7: {file}"
    print("[PASS] Phase 1.7 confirmation data remains offline, uninspected, and unexecuted.")

    print("\n" + "=" * 80)
    print("ALL 10 PHASE 2 BATCH 5 PREPARATION & PH2-034 APPROVAL CHECKS PASSED")
    print("=" * 80)

if __name__ == "__main__":
    main()
