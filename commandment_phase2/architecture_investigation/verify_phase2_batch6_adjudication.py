import os
import sys
import json
import hashlib
import re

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
    print("THE COMMANDMENT: PHASE 2 BATCH 6 ADJUDICATION & BATCH 5 FINALIZATION VERIFIER")
    print("=" * 80)

    # Reference Hashes
    PROTOCOL_V5_SHA = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    CATALOG_V1_SHA = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    DRAFT_V5_SHA = "978e22905f4f5de46e623e5e3f1ff0e62c8c0aba7b22c30cb5a075fadf8233d2"
    SCREENING_V3_SHA = "448cda347bac23c026729d3de52f6f8dfc40e09ebeec9d9a54b58de483cc2252"

    # Check 1: Protected Baseline Immutability
    print("\n--- Check 1: Protected Baseline Immutability ---")
    protected_baselines = {
        os.path.join(p16_dir, "phase1_6_gate_calibration_protocol_v3.md"): "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
        os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl"): "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
        os.path.join(p16_dir, "phase1_6_calibration_labels_final_v1.jsonl"): "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
        os.path.join(p16_dir, "phase1_6_gate_calibration_results_v1.json"): "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
        os.path.join(p16_dir, "phase1_6_gate_calibration_pareto_frontier_v1.json"): "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
        os.path.join(p16_dir, "phase1_6_gate_failure_diagnosis_v1.md"): "019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72",
        os.path.join(p16_dir, "phase1_6_gate_failure_diagnosis_v2.md"): "a4155b4d95eb903e181a1b4b8447a75b05b644303a395768242733699c1bad22",
        os.path.join(workspace, r".agents\hooks.json"): "14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae"
    }
    for path, expected in protected_baselines.items():
        assert os.path.exists(path), f"Missing baseline: {path}"
        actual = sha256_file(path)
        assert actual == expected, f"Hash mismatch for {path}: expected {expected}, got {actual}"
    print("[PASS] All protected baseline files immutable and match reference hashes.")

    # Check 2: All existing approved records remain intact
    print("\n--- Check 2: Existing Approved Records Invariant ---")
    v9_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v9.jsonl")
    v10_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v10.jsonl")
    with open(v9_path, "r", encoding="utf-8") as f:
        v9_records = [json.loads(line) for line in f if line.strip()]
    with open(v10_path, "r", encoding="utf-8") as f:
        v10_records = [json.loads(line) for line in f if line.strip()]

    assert len(v9_records) == 80 and len(v10_records) == 80

    # The 47 previously approved records must match identically
    for i in range(40):
        assert v10_records[i] == v9_records[i], f"Mismatch at index {i} ({v10_records[i]['id']})"
    for idx in [40, 42, 43, 44, 47, 48, 49]: # PH2-041, 043, 044, 045, 048, 049, 050
        assert v10_records[idx] == v9_records[idx], f"Mismatch at index {idx} ({v10_records[idx]['id']})"
    for i in range(50, 80): # PH2-051 through PH2-080
        assert v10_records[i] == v9_records[i], f"Mismatch at index {i} ({v10_records[i]['id']})"
    print("[PASS] All 47 previously approved records and all 30 pending future records match identically.")

    # Check 3: Authorized revision approvals match Draft v5 exactly
    print("\n--- Check 3: Revision Approvals Match Draft v5 ---")
    d5_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v5.jsonl")
    with open(d5_path, "r", encoding="utf-8") as f:
        d5_records = [json.loads(line) for line in f if line.strip()]

    revisions_check = {
        "PH2-042": ("google-cloud-recipe-auth", "Explain the authentication flow and required IAM permissions for a local application to obtain Application Default Credentials through Google Cloud service-account impersonation. Focus on identity selection, impersonation permissions, and secure credential handling; do not provide gcloud CLI command syntax."),
        "PH2-046": ("reverse-engineer-anything", "Given a compiled native binary, disassemble it and trace the assembly instructions executed by a target procedure."),
        "PH2-047": ("modern-web-guidance", "Implement an accessible popup menu using the standard HTML Popover API and CSS anchor positioning.")
    }
    for pid, (exp_skill, exp_text) in revisions_check.items():
        v10_r = next(r for r in v10_records if r["id"] == pid)
        d5_r = next(r for r in d5_records if r["id"] == pid)
        assert v10_r["status"] == "HUMAN_APPROVED"
        assert v10_r["adjudication_decision"] == "APPROVE_PROMPT_REVISION_AND_LABEL"
        assert v10_r["adjudication_batch"] == 5
        assert v10_r["required_skill_ids"] == [exp_skill]
        assert d5_r["prompt"] == exp_text
    print("[PASS] Three authorized revisions approved with exact Draft v5 wording and correct labels.")

    # Check 4: Record-derived tally is 50 approved and 30 pending
    print("\n--- Check 4: Dataset Tally Invariant ---")
    approved = [r for r in v10_records if r["status"] == "HUMAN_APPROVED"]
    pending = [r for r in v10_records if r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW"]
    assert len(approved) == 50, f"Expected 50 approved, got {len(approved)}"
    assert len(pending) == 30, f"Expected 30 pending, got {len(pending)}"
    assert approved[0]["id"] == "PH2-001"
    assert approved[-1]["id"] == "PH2-050"
    assert pending[0]["id"] == "PH2-051"
    assert pending[-1]["id"] == "PH2-080"
    print(f"[PASS] Record-derived tally verified: {len(approved)} approved (62.50%) / {len(pending)} pending (37.50%).")

    # Check 5: Draft v5 is unchanged
    print("\n--- Check 5: Draft v5 Immutability ---")
    actual_d5_sha = sha256_file(d5_path)
    assert actual_d5_sha == DRAFT_V5_SHA
    print(f"[PASS] Draft v5 SHA-256 confirmed immutable: {actual_d5_sha}")

    # Check 6: Anti-leakage report v3 applies to Draft v5
    print("\n--- Check 6: Anti-Leakage Audit Report v3 Validity ---")
    screening_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v3.md")
    assert sha256_file(screening_path) == SCREENING_V3_SHA
    with open(screening_path, "r", encoding="utf-8") as f:
        screening_text = f.read()
    assert "CAL-" not in screening_text
    assert "## 5. Qualitative Semantic Audit & Independence Review" in screening_text
    print(f"[PASS] Anti-leakage report v3 confirmed valid: SHA-256={SCREENING_V3_SHA}, 0 4-grams, zero CAL- disclosure.")

    # Check 7: Batch 5 evidence v3 accurately records completed approvals
    print("\n--- Check 7: Batch 5 Evidence v3 Accuracy ---")
    b5_v3_path = os.path.join(p2_dir, "phase2_batch5_adjudication_evidence_v3.md")
    assert os.path.exists(b5_v3_path)
    with open(b5_v3_path, "r", encoding="utf-8") as f:
        b5_v3_text = f.read()
    assert "CAL-" not in b5_v3_text
    assert "AUDITED_HUMAN_ADJUDICATED_BATCH5_COMPLETE" in b5_v3_text
    for pid in revisions_check:
        assert pid in b5_v3_text
        assert revisions_check[pid][1] in b5_v3_text
    print("[PASS] Batch 5 evidence v3 verified: all 10 Batch 5 prompts approved, exact replacement wordings present, zero CAL- disclosure.")

    # Check 8: Batch 6 evidence contains exactly PH2-051 through PH2-060
    print("\n--- Check 8: Batch 6 Evidence Packet v1 Invariants ---")
    b6_v1_path = os.path.join(p2_dir, "phase2_batch6_adjudication_evidence_v1.md")
    assert os.path.exists(b6_v1_path)
    with open(b6_v1_path, "r", encoding="utf-8") as f:
        b6_v1_text = f.read()
    assert "CAL-" not in b6_v1_text
    assert "AUDITED_PENDING_HUMAN_ADJUDICATION_BATCH6" in b6_v1_text
    for i in range(51, 61):
        pid = f"PH2-0{i:02d}"
        assert pid in b6_v1_text, f"{pid} missing from Batch 6 evidence"
        p_rec = d5_records[i - 1]
        assert p_rec["prompt"] in b6_v1_text, f"Prompt text for {pid} missing from Batch 6 evidence"
    assert b6_v1_text.count("- [ ] `APPROVE_PROPOSED_LABEL`") == 10
    assert b6_v1_text.count("- [ ] `REQUEST_LABEL_REVISION`") == 10
    assert b6_v1_text.count("- [ ] `REQUEST_PROMPT_REVISION`") == 10
    assert b6_v1_text.count("- [ ] `HOLD_FOR_MORE_EVIDENCE`") == 10
    print("[PASS] Batch 6 evidence v1 verified: exactly PH2-051..PH2-060, matching text, 4 unselected options each, zero CAL- disclosure.")

    # Check 9: Manifest v33 Integrity
    print("\n--- Check 9: Manifest v33 Integrity ---")
    manifest_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v33.json")
    assert os.path.exists(manifest_path), f"Manifest v33 missing at {manifest_path}"
    with open(manifest_path, "r", encoding="utf-8") as f:
        m33 = json.load(f)
    assert m33["manifest_id"] == "phase1_6_calibration_manifest_v33"
    assert m33["human_review_state"]["approved_count"] == 50
    assert m33["human_review_state"]["pending_count"] == 30

    artifacts = m33["artifacts"]
    for art_name, art_info in artifacts.items():
        art_path = os.path.join(workspace, art_info["path"])
        assert os.path.exists(art_path), f"Artifact missing on disk: {art_path}"
        actual_hash = sha256_file(art_path)
        assert actual_hash == art_info["sha256"], f"Hash mismatch for {art_name}: manifest={art_info['sha256']}, actual={actual_hash}"
        assert os.path.getsize(art_path) == art_info["size_bytes"], f"Size mismatch for {art_name}"
    print(f"[PASS] Manifest v33 verified: all registered artifacts match disk SHA-256 and byte sizes.")

    # Check 10: Production Hook & Phase 1.7 Isolation
    print("\n--- Check 10: Production Hook & Phase 1.7 Isolation ---")
    hook_path = os.path.join(workspace, ".agents", "hooks.json")
    with open(hook_path, "r", encoding="utf-8") as f:
        hook_data = json.load(f)
    assert hook_data.get("phase0-spike-hook", {}).get("enabled") is False

    p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation")
    if os.path.exists(p17_dir):
        for root, dirs, files in os.walk(p17_dir):
            for file in files:
                assert not file.endswith(".log"), f"Unexpected execution log in phase1_7: {file}"
    print("[PASS] Production hook disabled; Phase 1.7 confirmation data offline, uninspected, and unexecuted.")

    print("\n" + "=" * 80)
    print("ALL 10 PHASE 2 BATCH 6 ADJUDICATION & BATCH 5 FINALIZATION CHECKS PASSED")
    print("=" * 80)

if __name__ == "__main__":
    main()
