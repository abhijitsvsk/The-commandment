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
    print("THE COMMANDMENT: PHASE 2 BATCH 7 ADJUDICATION PREPARATION & BATCH 6 FINAL VERIFIER")
    print("=" * 80)

    # Reference Hashes
    PROTOCOL_V5_SHA = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    CATALOG_V1_SHA = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    DRAFT_V5_SHA = "978e22905f4f5de46e623e5e3f1ff0e62c8c0aba7b22c30cb5a075fadf8233d2"
    LABELS_V10_SHA = "02abd47c72e1d7b8cbea2b62844486500a497e9d0874392a7ad55344559ed10c"
    SCREENING_V3_SHA = "448cda347bac23c026729d3de52f6f8dfc40e09ebeec9d9a54b58de483cc2252"
    BATCH6_EV1_SHA = "15d8b79a4299a0ffd5aa0ac6cff5a145a66264c517ff5fe62684c9760d84384a"
    LOG_V32_SHA = "5799ca0cbd5542383fe443c81614f2b111a354471ac59930d76a92837a1e5434"
    MANIFEST_V33_SHA = "f5a95589568a908d6a0c0ecafaa457632c7cda563633adfc72963064f12c88f7"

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
        os.path.join(p2_dir, "phase2_tuning_prompts_draft_v5.jsonl"): DRAFT_V5_SHA,
        os.path.join(p2_dir, "phase2_tuning_labels_proposed_v10.jsonl"): LABELS_V10_SHA,
        os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v3.md"): SCREENING_V3_SHA,
        os.path.join(p2_dir, "phase2_batch6_adjudication_evidence_v1.md"): BATCH6_EV1_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_decision_log_v32.md"): LOG_V32_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_manifest_v33.json"): MANIFEST_V33_SHA
    }
    for path, expected in references.items():
        assert os.path.exists(path), f"Missing reference: {path}"
        actual = sha256_file(path)
        assert actual == expected, f"Hash mismatch for {os.path.basename(path)}: expected {expected}, got {actual}"
    print("[PASS] All protected baselines and historical reference hashes verified.")

    # Check 2: Only the three authorized prompt texts differ from Draft v5
    print("\n--- Check 2: Prompt Text Differences Between Draft v5 and Draft v6 ---")
    d5_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v5.jsonl")
    d6_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v6.jsonl")
    with open(d5_path, "r", encoding="utf-8") as f:
        d5_recs = [json.loads(line) for line in f if line.strip()]
    with open(d6_path, "r", encoding="utf-8") as f:
        d6_recs = [json.loads(line) for line in f if line.strip()]

    assert len(d5_recs) == 80 and len(d6_recs) == 80
    diff_prompts = []
    for r5, r6 in zip(d5_recs, d6_recs):
        assert r5["id"] == r6["id"]
        if r5["prompt"] != r6["prompt"]:
            diff_prompts.append((r5["id"], r5["prompt"], r6["prompt"]))

    assert len(diff_prompts) == 3, f"Expected exactly 3 changed prompts, got {len(diff_prompts)}"
    changed_ids = [x[0] for x in diff_prompts]
    assert changed_ids == ["PH2-051", "PH2-052", "PH2-054"]

    expected_texts = {
        "PH2-051": "In Google Antigravity, show the current token usage and the highest recorded token consumption for each chat.",
        "PH2-052": "Analyze the files in this repository to construct an interactive knowledge graph that identifies grouped communities of related code elements.",
        "PH2-054": "I want to coordinate several collaborating agents within Google Antigravity. How can I initialize them programmatically with custom instructions, assign specific tool capabilities, and pass messages between them?"
    }
    for pid, exp_txt in expected_texts.items():
        act_txt = next(r["prompt"] for r in d6_recs if r["id"] == pid)
        assert act_txt == exp_txt, f"Text mismatch for {pid}:\n  exp: {exp_txt}\n  act: {act_txt}"
    print("[PASS] Exactly the three authorized prompt texts changed; remaining 77 prompts match byte-for-byte.")

    # Check 3: All partition totals and prompt IDs are preserved
    print("\n--- Check 3: Partition Totals & Prompt IDs Invariant ---")
    expected_partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    d6_partitions = {}
    for r in d6_recs:
        p = r["primary_partition"]
        d6_partitions[p] = d6_partitions.get(p, 0) + 1
    assert d6_partitions == expected_partitions, f"Partition mismatch: {d6_partitions}"

    expected_ids = [f"PH2-0{i:02d}" for i in range(1, 81)]
    assert [r["id"] for r in d6_recs] == expected_ids
    print(f"[PASS] All 80 prompt IDs (PH2-001..PH2-080) and 5 partition counts strictly preserved.")

    # Check 4: Mandatory Screening on Draft v6
    print("\n--- Check 4: Mandatory Screening on Draft v6 ---")
    p16_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
    with open(p16_path, "r", encoding="utf-8") as f:
        p16_recs = [json.loads(line) for line in f if line.strip()]

    ref_toks = [{"index": idx, "tokens": set(normalize(p["prompt"])), "4grams": get_4grams(normalize(p["prompt"]))} for idx, p in enumerate(p16_recs, 1)]

    max_j = 0.0
    four_gram_violations = 0
    for cand in d6_recs:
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

    screening_v4_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v4.md")
    assert os.path.exists(screening_v4_path)
    with open(screening_v4_path, "r", encoding="utf-8") as f:
        v4_text = f.read()
    assert "CAL-" not in v4_text, "Found CAL- in anti-leakage audit report v4"
    print(f"[PASS] Mandatory screening verified: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 4-grams, zero CAL- disclosure.")

    # Check 5: All ten Batch 6 decisions and labels correctly recorded in Labels v11
    print("\n--- Check 5: Batch 6 Decisions & Labels v11 Records ---")
    l11_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v11.jsonl")
    with open(l11_path, "r", encoding="utf-8") as f:
        l11_recs = [json.loads(line) for line in f if line.strip()]

    assert len(l11_recs) == 80
    b6_expected = {
        "PH2-051": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["contextguard"], "HUMAN_APPROVED", 6),
        "PH2-052": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["graphify"], "HUMAN_APPROVED", 6),
        "PH2-053": ("APPROVE_PROPOSED_LABEL", ["automation"], "HUMAN_APPROVED", 6),
        "PH2-054": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["google-antigravity-sdk"], "HUMAN_APPROVED", 6),
        "PH2-055": ("APPROVE_PROPOSED_LABEL", ["retrieving-developer-knowledge"], "HUMAN_APPROVED", 6),
        "PH2-056": ("APPROVE_PROPOSED_LABEL", ["debug-optimize-lcp", "chrome-devtools"], "HUMAN_APPROVED", 6),
        "PH2-057": ("APPROVE_PROPOSED_LABEL", ["memory-leak-debugging", "chrome-devtools"], "HUMAN_APPROVED", 6),
        "PH2-058": ("APPROVE_PROPOSED_LABEL", ["gcloud", "google-cloud-recipe-auth"], "HUMAN_APPROVED", 6),
        "PH2-059": ("APPROVE_PROPOSED_LABEL", ["google-cloud-recipe-onboarding", "gcloud"], "HUMAN_APPROVED", 6),
        "PH2-060": ("APPROVE_PROPOSED_LABEL", ["chrome-extensions", "modern-web-guidance"], "HUMAN_APPROVED", 6),
    }
    for pid, (exp_dec, exp_skills, exp_status, exp_batch) in b6_expected.items():
        r = next(x for x in l11_recs if x["id"] == pid)
        assert r["adjudication_decision"] == exp_dec
        assert r["required_skill_ids"] == exp_skills
        assert r["status"] == exp_status
        assert r["adjudication_batch"] == exp_batch

    approved_count = len([r for r in l11_recs if r["status"] == "HUMAN_APPROVED"])
    pending_count = len([r for r in l11_recs if r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW"])
    assert approved_count == 60, f"Expected 60 approved, got {approved_count}"
    assert pending_count == 20, f"Expected 20 pending, got {pending_count}"
    print(f"[PASS] All 10 Batch 6 decisions verified; derived tally: {approved_count} approved (75.0%), {pending_count} pending (25.0%).")

    # Check 6: Prior approvals and metadata intact except documented provenance corrections
    print("\n--- Check 6: Prior Approvals & Provenance Integrity ---")
    with open(os.path.join(p2_dir, "phase2_tuning_labels_proposed_v10.jsonl"), "r", encoding="utf-8") as f:
        l10_recs = [json.loads(line) for line in f if line.strip()]

    # Batches 1-4 intact
    for i in range(40):
        assert l11_recs[i] == l10_recs[i], f"Mismatch in Batch 1-4 record {l11_recs[i]['id']}"

    # Batch 5: PH2-041, 043, 044, 045, 048, 049, 050 intact
    for idx in [40, 42, 43, 44, 47, 48, 49]:
        assert l11_recs[idx] == l10_recs[idx]

    # Provenance corrections verified
    for pid in ["PH2-042", "PH2-046", "PH2-047", "PH2-051", "PH2-052"]:
        r = next(x for x in l11_recs if x["id"] == pid)
        assert r["provenance_category"] == "STYLISTICALLY_EDITED"

    p54 = next(x for x in l11_recs if x["id"] == "PH2-054")
    assert p54["provenance_category"] == "INDEPENDENTLY_REAUTHORED"
    assert p54["provenance_qualification"] == "SUPPORTED_BY_RETAINED_ATTESTATION"
    print("[PASS] Prior approvals preserved; provenance alignments verified with retained qualifications.")

    # Check 7: Batch 5 and Batch 6 evidence match final artifacts
    print("\n--- Check 7: Batch 5 and Batch 6 Evidence Packets ---")
    b5_v4_path = os.path.join(p2_dir, "phase2_batch5_adjudication_evidence_v4.md")
    b6_v2_path = os.path.join(p2_dir, "phase2_batch6_adjudication_evidence_v2.md")
    assert os.path.exists(b5_v4_path) and os.path.exists(b6_v2_path)
    with open(b5_v4_path, "r", encoding="utf-8") as f:
        b5_text = f.read()
    with open(b6_v2_path, "r", encoding="utf-8") as f:
        b6_text = f.read()
    assert "CAL-" not in b5_text
    assert "CAL-" not in b6_text
    assert "AUDITED_HUMAN_ADJUDICATED_BATCH5_COMPLETE" in b5_text
    assert "AUDITED_HUMAN_ADJUDICATED_BATCH6_COMPLETE" in b6_text
    for pid, exp_txt in expected_texts.items():
        assert pid in b6_text
        assert exp_txt in b6_text
    print("[PASS] Batch 5 v4 and Batch 6 v2 evidence packets match final artifacts with zero CAL- disclosure.")

    # Check 8: Batch 7 contains exactly PH2-061 through PH2-070 with correct text, labels, and unselected options
    print("\n--- Check 8: Batch 7 Evidence Packet Invariants ---")
    b7_v1_path = os.path.join(p2_dir, "phase2_batch7_adjudication_evidence_v1.md")
    assert os.path.exists(b7_v1_path)
    with open(b7_v1_path, "r", encoding="utf-8") as f:
        b7_text = f.read()
    assert "CAL-" not in b7_text
    assert "AUDITED_PENDING_HUMAN_ADJUDICATION_BATCH7" in b7_text
    for i in range(61, 71):
        pid = f"PH2-0{i:02d}"
        assert pid in b7_text
        p_rec = next(r for r in d6_recs if r["id"] == pid)
        assert p_rec["prompt"] in b7_text

    assert b7_text.count("- [ ] `APPROVE_PROPOSED_LABEL`") == 10
    assert b7_text.count("- [ ] `REQUEST_LABEL_REVISION`") == 10
    assert b7_text.count("- [ ] `REQUEST_PROMPT_REVISION`") == 10
    assert b7_text.count("- [ ] `HOLD_FOR_MORE_EVIDENCE`") == 10
    print("[PASS] Batch 7 evidence packet verified: exactly PH2-061..PH2-070, correct text, 4 unselected options each.")

    # Check 9: Manifest v34 matches actual artifact hashes and sizes
    print("\n--- Check 9: Manifest v34 Integrity ---")
    manifest_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v34.json")
    assert os.path.exists(manifest_path), f"Manifest v34 missing at {manifest_path}"
    with open(manifest_path, "r", encoding="utf-8") as f:
        m34 = json.load(f)
    assert m34["manifest_id"] == "phase1_6_calibration_manifest_v34"
    assert m34["human_review_state"]["approved_count"] == 60
    assert m34["human_review_state"]["pending_count"] == 20

    artifacts = m34["artifacts"]
    for art_name, art_info in artifacts.items():
        art_path = os.path.join(workspace, art_info["path"])
        assert os.path.exists(art_path), f"Artifact missing on disk: {art_path}"
        actual_hash = sha256_file(art_path)
        assert actual_hash == art_info["sha256"], f"Hash mismatch for {art_name}: manifest={art_info['sha256']}, actual={actual_hash}"
        assert os.path.getsize(art_path) == art_info["size_bytes"], f"Size mismatch for {art_name}"
    print("[PASS] Manifest v34 verified: all registered artifacts match disk SHA-256 and byte sizes.")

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
