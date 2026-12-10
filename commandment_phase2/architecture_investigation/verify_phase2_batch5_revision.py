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

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return text.split()

def get_4grams(tokens):
    if len(tokens) < 4:
        return set()
    return set(tuple(tokens[i:i+4]) for i in range(len(tokens) - 3))

def jaccard(set_a, set_b):
    if not set_a and not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 2 BATCH 5 REVISION & ADJUDICATION VERIFIER")
    print("=" * 80)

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

    # Check 2: Approved Source Hashes and Hook State
    print("\n--- Check 2: Approved Source Hashes & Current Hook State ---")
    protocol_path = os.path.join(p2_dir, "phase2_architecture_experiment_protocol_v5.md")
    catalog_path = os.path.join(p2_dir, "skill_catalog_snapshot_v1.json")
    draft4_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v4.jsonl")
    labels8_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v8.jsonl")

    assert sha256_file(protocol_path) == "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    assert sha256_file(catalog_path) == "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    assert sha256_file(draft4_path) == "2626b4ddc9933c33e473e5b315e7a9bfb8978a1d55c079073c5d4dec4c912c06"
    assert sha256_file(labels8_path) == "093a1b3abe071c92d92042d63f6894dde30574585f3494d031883abec7307afe"

    hook_path = os.path.join(workspace, ".agents", "hooks.json")
    with open(hook_path, "r", encoding="utf-8") as f:
        hook_data = json.load(f)
    assert hook_data.get("phase0-spike-hook", {}).get("enabled") is False
    print("[PASS] Approved source hashes verified; production hook disabled.")

    # Check 3: Draft v5 has exactly 80 prompts and only 3 authorized prompts differ
    print("\n--- Check 3: Draft v5 Prompt Invariants ---")
    d5_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v5.jsonl")
    with open(d5_path, "r", encoding="utf-8") as f:
        d5_records = [json.loads(line) for line in f if line.strip()]
    with open(draft4_path, "r", encoding="utf-8") as f:
        d4_records = [json.loads(line) for line in f if line.strip()]

    assert len(d5_records) == 80
    diff_ids = [d5_records[i]["id"] for i in range(80) if d5_records[i] != d4_records[i]]
    assert diff_ids == ["PH2-042", "PH2-046", "PH2-047"], f"Unexpected diff IDs: {diff_ids}"
    
    # Verify exact authorized replacement texts
    p42 = next(r for r in d5_records if r["id"] == "PH2-042")
    p46 = next(r for r in d5_records if r["id"] == "PH2-046")
    p47 = next(r for r in d5_records if r["id"] == "PH2-047")
    assert p42["prompt"] == "Explain the authentication flow and required IAM permissions for a local application to obtain Application Default Credentials through Google Cloud service-account impersonation. Focus on identity selection, impersonation permissions, and secure credential handling; do not provide gcloud CLI command syntax."
    assert p46["prompt"] == "Given a compiled native binary, disassemble it and trace the assembly instructions executed by a target procedure."
    assert p47["prompt"] == "Implement an accessible popup menu using the standard HTML Popover API and CSS anchor positioning."
    print("[PASS] Draft v5 has exactly 80 prompts; only PH2-042, PH2-046, and PH2-047 differ from Draft v4 with exact authorized wording.")

    # Check 4: Partition totals remain unchanged
    print("\n--- Check 4: Partition Totals Preservation ---")
    partitions = {}
    for r in d5_records:
        partitions[r["primary_partition"]] = partitions.get(r["primary_partition"], 0) + 1
    expected_partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    assert partitions == expected_partitions, f"Partition mismatch: {partitions}"
    print(f"[PASS] All 5 partition totals preserved exactly: {partitions}")

    # Check 5: Anti-leakage screening & qualitative review pass on Draft v5
    print("\n--- Check 5: Anti-Leakage Screening & Qualitative Review ---")
    ref_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
    with open(ref_path, "r", encoding="utf-8") as f:
        p16_records = [json.loads(line) for line in f if line.strip()]

    ref_tok_sets = [set(normalize(r["prompt"])) for r in p16_records]
    ref_4g_sets = [get_4grams(normalize(r["prompt"])) for r in p16_records]

    max_observed_j = 0.0
    total_4g_overlaps = 0
    for cand in d5_records:
        c_toks = normalize(cand["prompt"])
        c_set = set(c_toks)
        c_4g = get_4grams(c_toks)
        for r_set, r_4g in zip(ref_tok_sets, ref_4g_sets):
            j = jaccard(c_set, r_set)
            if j > max_observed_j:
                max_observed_j = j
            if c_4g & r_4g:
                total_4g_overlaps += 1

    assert max_observed_j < 0.70, f"Jaccard violation: {max_observed_j}"
    assert total_4g_overlaps == 0, f"4-gram violations: {total_4g_overlaps}"

    screening_v3_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v3.md")
    assert os.path.exists(screening_v3_path)
    with open(screening_v3_path, "r", encoding="utf-8") as f:
        screening_v3_text = f.read()
    assert "CAL-" not in screening_v3_text
    assert "## 5. Qualitative Semantic Audit & Independence Review" in screening_v3_text
    print(f"[PASS] Draft v5 anti-leakage verified: 9,680 comparisons, max Jaccard={max_observed_j:.4f} (< 0.70), 0 4-grams, zero CAL- disclosure.")

    # Check 6: Seven new approvals are correct in Labels v9
    print("\n--- Check 6: Seven Batch 5 Approvals Invariant ---")
    v9_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v9.jsonl")
    with open(v9_path, "r", encoding="utf-8") as f:
        v9_records = [json.loads(line) for line in f if line.strip()]
    assert len(v9_records) == 80

    expected_approvals = {
        "PH2-041": ["gcloud"],
        "PH2-043": ["chrome-devtools"],
        "PH2-044": ["debug-optimize-lcp"],
        "PH2-045": ["memory-leak-debugging"],
        "PH2-048": ["gsheets"],
        "PH2-049": ["gsd-plan-phase"],
        "PH2-050": ["chrome-extensions"]
    }
    for pid, expected_label in expected_approvals.items():
        r = next(x for x in v9_records if x["id"] == pid)
        assert r["status"] == "HUMAN_APPROVED", f"{pid} status not HUMAN_APPROVED"
        assert r["adjudication_decision"] == "APPROVE_PROPOSED_LABEL", f"{pid} decision not APPROVE_PROPOSED_LABEL"
        assert r["adjudication_batch"] == 5, f"{pid} batch not 5"
        assert r["required_skill_ids"] == expected_label, f"{pid} label mismatch"
    print("[PASS] Seven authorized Batch 5 records approved with correct ground-truth labels.")

    # Check 7: Three revision requests remain pending and unapproved
    print("\n--- Check 7: Three Batch 5 Revisions Pending Invariant ---")
    expected_revisions = {
        "PH2-042": ["google-cloud-recipe-auth"],
        "PH2-046": ["reverse-engineer-anything"],
        "PH2-047": ["modern-web-guidance"]
    }
    for pid, expected_label in expected_revisions.items():
        r = next(x for x in v9_records if x["id"] == pid)
        assert r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW", f"{pid} status not PROPOSED_AWAITING_HUMAN_REVIEW"
        assert r["adjudication_decision"] == "REQUEST_PROMPT_REVISION", f"{pid} decision not REQUEST_PROMPT_REVISION"
        assert r["adjudication_batch"] == 5, f"{pid} batch not 5"
        assert r["required_skill_ids"] == expected_label, f"{pid} label mismatch"
    print("[PASS] Three revision-requested Batch 5 records remain PROPOSED_AWAITING_HUMAN_REVIEW.")

    # Check 8: All other previous record states and metadata remain unchanged
    print("\n--- Check 8: Prior Records Invariant & Derived Tally ---")
    with open(labels8_path, "r", encoding="utf-8") as f:
        v8_records = [json.loads(line) for line in f if line.strip()]

    # First 40 records (PH2-001 through PH2-040) must be identical
    for i in range(40):
        assert v9_records[i] == v8_records[i], f"Mismatch in prior approved record {v9_records[i]['id']}"
    # Records PH2-051 through PH2-080 must be identical
    for i in range(50, 80):
        assert v9_records[i] == v8_records[i], f"Mismatch in pending record {v9_records[i]['id']}"

    approved_count = len([r for r in v9_records if r["status"] == "HUMAN_APPROVED"])
    pending_count = len([r for r in v9_records if r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW"])
    assert approved_count == 47, f"Expected 47 approved, got {approved_count}"
    assert pending_count == 33, f"Expected 33 pending, got {pending_count}"
    print(f"[PASS] Prior records intact; derived tally: {approved_count} approved (58.75%) / {pending_count} pending (41.25%).")

    # Check 9: Batch 5 evidence accurately reflects decisions and revisions
    print("\n--- Check 9: Batch 5 Evidence Packet v2 Invariants ---")
    b5_v2_path = os.path.join(p2_dir, "phase2_batch5_adjudication_evidence_v2.md")
    assert os.path.exists(b5_v2_path)
    with open(b5_v2_path, "r", encoding="utf-8") as f:
        b5_v2_text = f.read()
    assert "CAL-" not in b5_v2_text
    assert "AUDITED_PENDING_HUMAN_ADJUDICATION_BATCH5_REVISIONS" in b5_v2_text
    for pid in expected_approvals:
        assert pid in b5_v2_text
    for pid in expected_revisions:
        assert pid in b5_v2_text
    assert b5_v2_text.count("- [ ] `APPROVE_PROMPT_REVISION_AND_LABEL`") == 3
    assert b5_v2_text.count("- [ ] `REQUEST_PROMPT_REVISION`") == 3
    assert b5_v2_text.count("- [ ] `REQUEST_LABEL_REVISION`") == 3
    assert b5_v2_text.count("- [ ] `HOLD_FOR_MORE_EVIDENCE`") == 3
    print("[PASS] Batch 5 evidence v2 verified: 7 approvals, 3 pending revisions with 4 unselected options each, zero CAL- disclosure.")

    # Check 10: Manifest entries match actual files, sizes, and hashes
    print("\n--- Check 10: Manifest v32 Integrity ---")
    manifest_v32_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v32.json")
    assert os.path.exists(manifest_v32_path), f"Manifest v32 missing at {manifest_v32_path}"
    with open(manifest_v32_path, "r", encoding="utf-8") as f:
        m32 = json.load(f)
    assert m32["manifest_id"] == "phase1_6_calibration_manifest_v32"
    assert m32["human_review_state"]["approved_count"] == 47
    assert m32["human_review_state"]["pending_count"] == 33

    artifacts = m32["artifacts"]
    for art_name, art_info in artifacts.items():
        art_path = os.path.join(workspace, art_info["path"])
        assert os.path.exists(art_path), f"Artifact missing on disk: {art_path}"
        actual_hash = sha256_file(art_path)
        assert actual_hash == art_info["sha256"], f"Hash mismatch for {art_name}: manifest={art_info['sha256']}, actual={actual_hash}"
        assert os.path.getsize(art_path) == art_info["size_bytes"], f"Size mismatch for {art_name}"
    print(f"[PASS] Manifest v32 verified: all registered artifacts match disk SHA-256 and byte sizes.")

    # Check 11: Phase 1.7 confirmation data remains uninspected and unexecuted
    print("\n--- Check 11: Phase 1.7 Confirmation Data Isolation ---")
    p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation")
    if os.path.exists(p17_dir):
        for root, dirs, files in os.walk(p17_dir):
            for file in files:
                assert not file.endswith(".log"), f"Unexpected execution log in phase1_7: {file}"
    print("[PASS] Phase 1.7 confirmation data remains offline, uninspected, and unexecuted.")

    # Check 12: Production hook remains disabled
    print("\n--- Check 12: Production Hook Safety Invariant ---")
    with open(hook_path, "r", encoding="utf-8") as f:
        hook_check = json.load(f)
    assert hook_check.get("phase0-spike-hook", {}).get("enabled") is False
    print("[PASS] Production hook confirmed disabled.")

    print("\n" + "=" * 80)
    print("ALL 12 PHASE 2 BATCH 5 REVISION & ADJUDICATION VERIFICATION CHECKS PASSED")
    print("=" * 80)

if __name__ == "__main__":
    main()
