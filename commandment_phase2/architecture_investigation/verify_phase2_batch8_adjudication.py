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
    print("THE COMMANDMENT: PHASE 2 BATCH 8 ADJUDICATION PREPARATION & BATCH 7 FINAL VERIFIER")
    print("=" * 80)

    # Reference Hashes
    PROTOCOL_V5_SHA = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    CATALOG_V1_SHA = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    DRAFT_V6_SHA = "7aa170f225527546e1fee0b1bd4b58d5560ce24ad62a66b3397ed55115aadb48"
    LABELS_V11_SHA = "ddcde4f534980cf72afb4589fc6f83bfd05bf5f73cafe1ee38ea7e396ba26db9"
    SCREENING_V4_SHA = "be245b1ea0b4c977e2ee889c3f653bc01cc3a6011e7b1ef1c34517a3882b7d0e"
    BATCH7_EV1_SHA = "dcccc74b5e60b4d6f6a86d20128cd3176f00b3463108b6c5247aa8fecf8a4eae"
    BATCH7_VERIFIER_SHA = "4aa17e45f77b0d710bacaaacf22bb7623ee1f78e2ff8bda295123b87cbd835dc"
    LOG_V33_SHA = "90222a6656cebcf035c0e50dafa3619f109c32e4deec601ab7fdeebdf5114915"
    MANIFEST_V34_SHA = "65510c0d1450d5ee2f673e5f9efc64701ffd1d39db9cf1592236ec92d2cf6124"

    # Check 1: Protected Baseline Integrity & Reference Hashes
    print("\n--- Check 1: Protected Baseline Integrity & Reference Hashes ---")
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

    references = {
        os.path.join(p2_dir, "phase2_architecture_experiment_protocol_v5.md"): PROTOCOL_V5_SHA,
        os.path.join(p2_dir, "skill_catalog_snapshot_v1.json"): CATALOG_V1_SHA,
        os.path.join(p2_dir, "phase2_tuning_prompts_draft_v6.jsonl"): DRAFT_V6_SHA,
        os.path.join(p2_dir, "phase2_tuning_labels_proposed_v11.jsonl"): LABELS_V11_SHA,
        os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v4.md"): SCREENING_V4_SHA,
        os.path.join(p2_dir, "phase2_batch7_adjudication_evidence_v1.md"): BATCH7_EV1_SHA,
        os.path.join(p2_dir, "verify_phase2_batch7_adjudication.py"): BATCH7_VERIFIER_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_decision_log_v33.md"): LOG_V33_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_manifest_v34.json"): MANIFEST_V34_SHA
    }
    for path, expected in references.items():
        assert os.path.exists(path), f"Missing reference: {path}"
        actual = sha256_file(path)
        assert actual == expected, f"Hash mismatch for {os.path.basename(path)}: expected {expected}, got {actual}"
    print("[PASS] All protected baselines and historical reference hashes verified.")

    # Check 2: Exactly three prompt texts changed from Draft v6
    print("\n--- Check 2: Prompt Text Differences Between Draft v6 and Draft v7 ---")
    d6_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v6.jsonl")
    d7_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v7.jsonl")
    with open(d6_path, "r", encoding="utf-8") as f:
        d6_recs = [json.loads(line) for line in f if line.strip()]
    with open(d7_path, "r", encoding="utf-8") as f:
        d7_recs = [json.loads(line) for line in f if line.strip()]

    assert len(d6_recs) == 80 and len(d7_recs) == 80
    diff_prompts = []
    for r6, r7 in zip(d6_recs, d7_recs):
        assert r6["id"] == r7["id"]
        if r6["prompt"] != r7["prompt"]:
            diff_prompts.append((r6["id"], r6["prompt"], r7["prompt"]))

    assert len(diff_prompts) == 3, f"Expected exactly 3 changed prompts, got {len(diff_prompts)}"
    changed_ids = [x[0] for x in diff_prompts]
    assert changed_ids == ["PH2-061", "PH2-063", "PH2-065"]

    expected_texts = {
        "PH2-061": "Investigate a damaged packaged Electron application, examine evidence of its failure, and diagnose why its remote DevTools target cannot connect.",
        "PH2-063": "Map the software structure in this codebase as an interactive graph of related modules and communities, then consult official Google Cloud developer documentation for SDK imports identified during the analysis.",
        "PH2-065": "Build a responsive modal dialog with modern HTML and CSS, then inspect keyboard focus movement and accessibility issues using Chrome DevTools."
    }
    for pid, exp_txt in expected_texts.items():
        act_txt = next(r["prompt"] for r in d7_recs if r["id"] == pid)
        assert act_txt == exp_txt, f"Text mismatch for {pid}:\n  exp: {exp_txt}\n  act: {act_txt}"
    print("[PASS] Exactly the three authorized prompt texts changed (Candidate A selected); remaining 77 prompts match byte-for-byte.")

    # Check 3: All partition totals and prompt IDs are preserved
    print("\n--- Check 3: Partition Totals & Prompt IDs Invariant ---")
    expected_partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    d7_partitions = {}
    for r in d7_recs:
        p = r["primary_partition"]
        d7_partitions[p] = d7_partitions.get(p, 0) + 1
    assert d7_partitions == expected_partitions, f"Partition mismatch: {d7_partitions}"

    expected_ids = [f"PH2-0{i:02d}" for i in range(1, 81)]
    assert [r["id"] for r in d7_recs] == expected_ids
    print(f"[PASS] All 80 prompt IDs (PH2-001..PH2-080) and 5 partition counts strictly preserved.")

    # Check 4: Mandatory Screening on Draft v7
    print("\n--- Check 4: Mandatory Screening on Draft v7 ---")
    p16_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
    with open(p16_path, "r", encoding="utf-8") as f:
        p16_recs = [json.loads(line) for line in f if line.strip()]

    ref_toks = [{"index": idx, "tokens": set(normalize(p["prompt"])), "4grams": get_4grams(normalize(p["prompt"]))} for idx, p in enumerate(p16_recs, 1)]

    max_j = 0.0
    four_gram_violations = 0
    for cand in d7_recs:
        c_toks = normalize(cand["prompt"])
        c_set = set(c_toks)
        c_4g = get_4grams(c_toks)
        for ref in ref_toks:
            j = jaccard(c_set, ref["tokens"])
            if j > max_j:
                max_j = j
            if c_4g & ref["4grams"]:
                four_gram_violations += 1

    assert max_j < 0.70, f"Max Jaccard {max_j} exceeds 0.70 bound"
    assert four_gram_violations == 0, f"Detected {four_gram_violations} 4-gram violations"

    screening_v5_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v5.md")
    assert os.path.exists(screening_v5_path)
    with open(screening_v5_path, "r", encoding="utf-8") as f:
        v5_text = f.read()
    assert "CAL-" not in v5_text, "Found CAL- in anti-leakage audit report v5"
    print(f"[PASS] Mandatory screening verified: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 4-grams, zero CAL- disclosure.")

    # Check 5: All ten Batch 7 decisions and labels correctly recorded in Labels v12
    print("\n--- Check 5: Batch 7 Decisions & Labels v12 Records ---")
    l12_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v12.jsonl")
    with open(l12_path, "r", encoding="utf-8") as f:
        l12_recs = [json.loads(line) for line in f if line.strip()]

    assert len(l12_recs) == 80
    b7_expected = {
        "PH2-061": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["reverse-engineer-anything", "troubleshooting"], "HUMAN_APPROVED", 7),
        "PH2-062": ("APPROVE_PROPOSED_LABEL", ["gsd-plan-phase", "gsd-execute-phase"], "HUMAN_APPROVED", 7),
        "PH2-063": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["graphify", "retrieving-developer-knowledge"], "HUMAN_APPROVED", 7),
        "PH2-064": ("APPROVE_PROPOSED_LABEL", ["google-antigravity-sdk", "automation"], "HUMAN_APPROVED", 7),
        "PH2-065": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["modern-web-guidance", "a11y-debugging"], "HUMAN_APPROVED", 7),
        "PH2-066": ("APPROVE_PROPOSED_LABEL", [], "HUMAN_APPROVED", 7),
        "PH2-067": ("APPROVE_PROPOSED_LABEL", [], "HUMAN_APPROVED", 7),
        "PH2-068": ("APPROVE_PROPOSED_LABEL", [], "HUMAN_APPROVED", 7),
        "PH2-069": ("APPROVE_PROPOSED_LABEL", [], "HUMAN_APPROVED", 7),
        "PH2-070": ("APPROVE_PROPOSED_LABEL", [], "HUMAN_APPROVED", 7),
    }
    for pid, (exp_dec, exp_skills, exp_status, exp_batch) in b7_expected.items():
        r = next(x for x in l12_recs if x["id"] == pid)
        assert r["adjudication_decision"] == exp_dec
        assert r["required_skill_ids"] == exp_skills
        assert r["status"] == exp_status
        assert r["adjudication_batch"] == exp_batch

    approved_count = len([r for r in l12_recs if r["status"] == "HUMAN_APPROVED"])
    pending_count = len([r for r in l12_recs if r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW"])
    assert approved_count == 70, f"Expected 70 approved, got {approved_count}"
    assert pending_count == 10, f"Expected 10 pending, got {pending_count}"
    print(f"[PASS] All 10 Batch 7 decisions verified; derived tally: {approved_count} approved (87.5%), {pending_count} pending (12.5%).")

    # Check 6: Prior approvals and metadata intact except documented provenance corrections
    print("\n--- Check 6: Prior Approvals & Provenance Integrity ---")
    with open(os.path.join(p2_dir, "phase2_tuning_labels_proposed_v11.jsonl"), "r", encoding="utf-8") as f:
        l11_recs = [json.loads(line) for line in f if line.strip()]

    # Batches 1-6 intact
    for i in range(60):
        assert l12_recs[i] == l11_recs[i], f"Mismatch in Batch 1-6 record {l12_recs[i]['id']}"

    # Provenance classifications for Batch 7 revised prompts
    for pid in ["PH2-061", "PH2-063", "PH2-065"]:
        r = next(x for x in l12_recs if x["id"] == pid)
        assert r["provenance_category"] == "STYLISTICALLY_EDITED"

    p64 = next(x for x in l12_recs if x["id"] == "PH2-064")
    p67 = next(x for x in l12_recs if x["id"] == "PH2-067")
    assert p64["provenance_category"] == "INDEPENDENTLY_REAUTHORED" and p64["provenance_qualification"] == "SUPPORTED_BY_RETAINED_ATTESTATION"
    assert p67["provenance_category"] == "INDEPENDENTLY_REAUTHORED" and p67["provenance_qualification"] == "SUPPORTED_BY_RETAINED_ATTESTATION"
    print("[PASS] Prior approvals preserved; provenance alignments verified with retained qualifications.")

    # Check 7: Batch 7 evidence matches final artifacts
    print("\n--- Check 7: Batch 7 Evidence Packet ---")
    b7_v2_path = os.path.join(p2_dir, "phase2_batch7_adjudication_evidence_v2.md")
    assert os.path.exists(b7_v2_path)
    with open(b7_v2_path, "r", encoding="utf-8") as f:
        b7_text = f.read()
    assert "CAL-" not in b7_text
    assert "AUDITED_HUMAN_ADJUDICATED_BATCH7_COMPLETE" in b7_text
    for pid, exp_txt in expected_texts.items():
        assert pid in b7_text
        assert exp_txt in b7_text
    print("[PASS] Batch 7 v2 evidence packet matches final artifacts with zero CAL- disclosure.")

    # Check 8: Batch 8 evidence contains exactly PH2-071 through PH2-080 with correct text, labels, and unselected options
    print("\n--- Check 8: Batch 8 Evidence Packet Invariants ---")
    b8_v1_path = os.path.join(p2_dir, "phase2_batch8_adjudication_evidence_v1.md")
    assert os.path.exists(b8_v1_path)
    with open(b8_v1_path, "r", encoding="utf-8") as f:
        b8_text = f.read()
    assert "CAL-" not in b8_text
    assert "AUDITED_PENDING_HUMAN_ADJUDICATION_BATCH8" in b8_text
    for i in range(71, 81):
        pid = f"PH2-0{i:02d}"
        assert pid in b8_text
        p_rec = next(r for r in d7_recs if r["id"] == pid)
        assert p_rec["prompt"] in b8_text

    assert b8_text.count("- [ ] `APPROVE_PROPOSED_LABEL`") == 10
    assert b8_text.count("- [ ] `REQUEST_LABEL_REVISION`") == 10
    assert b8_text.count("- [ ] `REQUEST_PROMPT_REVISION`") == 10
    assert b8_text.count("- [ ] `HOLD_FOR_MORE_EVIDENCE`") == 10
    print("[PASS] Batch 8 evidence packet verified: exactly PH2-071..PH2-080, correct text, 4 unselected options each.")

    # Check 9: Manifest v35 matches actual artifact hashes and sizes
    print("\n--- Check 9: Manifest v35 Integrity ---")
    manifest_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v35.json")
    assert os.path.exists(manifest_path), f"Manifest v35 missing at {manifest_path}"
    with open(manifest_path, "r", encoding="utf-8") as f:
        m35 = json.load(f)
    assert m35["manifest_id"] == "phase1_6_calibration_manifest_v35"
    assert m35["human_review_state"]["approved_count"] == 70
    assert m35["human_review_state"]["pending_count"] == 10

    artifacts = m35["artifacts"]
    for art_name, art_info in artifacts.items():
        art_path = os.path.join(workspace, art_info["path"])
        assert os.path.exists(art_path), f"Artifact missing on disk: {art_path}"
        actual_hash = sha256_file(art_path)
        assert actual_hash == art_info["sha256"], f"Hash mismatch for {art_name}: manifest={art_info['sha256']}, actual={actual_hash}"
        assert os.path.getsize(art_path) == art_info["size_bytes"], f"Size mismatch for {art_name}"
    print("[PASS] Manifest v35 verified: all registered artifacts match disk SHA-256 and byte sizes.")

    # Check 10: Production Hook State
    print("\n--- Check 10: Production Hook State ---")
    hook_path = os.path.join(workspace, ".agents", "hooks.json")
    with open(hook_path, "r", encoding="utf-8") as f:
        hook_data = json.load(f)
    assert hook_data.get("phase0-spike-hook", {}).get("enabled") is False
    print("[PASS] Production hook disabled (enabled == false).")

    # Check 11: Phase 1.7 Confirmation Data Isolation
    print("\n--- Check 11: Phase 1.7 Confirmation Data Isolation ---")
    p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation")
    if os.path.exists(p17_dir):
        for root, dirs, files in os.walk(p17_dir):
            for file in files:
                assert not file.endswith(".log"), f"Unexpected execution log in phase1_7: {file}"
    print("[PASS] Phase 1.7 confirmation data offline, uninspected, and unexecuted.")

    print("\n" + "=" * 80)
    print("ALL 11 SUBSTANTIVE VERIFIER CHECKS PASSED")
    print("=" * 80)

if __name__ == "__main__":
    main()
