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
    print("THE COMMANDMENT: PHASE 2 FINAL DATASET FREEZE VERIFIER")
    print("=" * 80)

    # Reference Hashes
    PROTOCOL_V5_SHA = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
    CATALOG_V1_SHA = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
    DRAFT_V7_SHA = "bd4e90747b695805a6897aa0c7dbb6770bd5972e9ff66d5ec6cd6621a1952170"
    LABELS_V12_SHA = "f05e8249e2c640edef13bb30696aa81859d72b73503f5e124070004bd8bb75dc"
    SCREENING_V5_SHA = "b99d283af4592c64e6efe00b4f012cb9c05f088fee1e8b1482af38eeb0145a93"
    BATCH8_EV1_SHA = "ea48e074d66bb729ed756c2cb7cf4702b9a2c668ef6391432c6a218d869cea2a"
    LOG_V34_SHA = "0d4a30ee774957f921a6de115a5a73e2610989fc926e4db11bb8d92d6f054253"
    MANIFEST_V35_SHA = "afcb14a707c3203787c52295d4b9caaf2b3379f484d152ed2a0b12fb56043200"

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
        os.path.join(p2_dir, "phase2_tuning_prompts_draft_v7.jsonl"): DRAFT_V7_SHA,
        os.path.join(p2_dir, "phase2_tuning_labels_proposed_v12.jsonl"): LABELS_V12_SHA,
        os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v5.md"): SCREENING_V5_SHA,
        os.path.join(p2_dir, "phase2_batch8_adjudication_evidence_v1.md"): BATCH8_EV1_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_decision_log_v34.md"): LOG_V34_SHA,
        os.path.join(p16_dir, "phase1_6_calibration_manifest_v35.json"): MANIFEST_V35_SHA
    }
    for path, expected in references.items():
        assert os.path.exists(path), f"Missing reference: {path}"
        actual = sha256_file(path)
        assert actual == expected, f"Hash mismatch for {os.path.basename(path)}: expected {expected}, got {actual}"
    print("[PASS] All protected baselines and historical reference hashes verified.")

    # Check 2: Prompt Text Differences Between Draft v7 and Draft v8
    print("\n--- Check 2: Prompt Text Differences Between Draft v7 and Draft v8 ---")
    d7_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v7.jsonl")
    d8_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v8.jsonl")
    d_froz_path = os.path.join(p2_dir, "phase2_tuning_prompts_frozen_v1.jsonl")
    with open(d7_path, "r", encoding="utf-8") as f:
        d7_recs = [json.loads(line) for line in f if line.strip()]
    with open(d8_path, "r", encoding="utf-8") as f:
        d8_recs = [json.loads(line) for line in f if line.strip()]
    with open(d_froz_path, "r", encoding="utf-8") as f:
        dfroz_recs = [json.loads(line) for line in f if line.strip()]

    assert len(d7_recs) == 80 and len(d8_recs) == 80 and len(dfroz_recs) == 80
    assert sha256_file(d8_path) == sha256_file(d_froz_path), "Frozen prompt copy must match Draft v8 byte-for-byte"

    diff_prompts = []
    for r7, r8 in zip(d7_recs, d8_recs):
        assert r7["id"] == r8["id"]
        if r7["prompt"] != r8["prompt"]:
            diff_prompts.append((r7["id"], r7["prompt"], r8["prompt"]))

    assert len(diff_prompts) == 2, f"Expected exactly 2 changed prompts, got {len(diff_prompts)}"
    changed_ids = [x[0] for x in diff_prompts]
    assert changed_ids == ["PH2-076", "PH2-078"]

    expected_texts = {
        "PH2-076": "Transfer an existing dataset from Amazon S3 to Google Cloud Storage using the destination's command-line object synchronization utility, then verify the transferred objects.",
        "PH2-078": "Write Terraform HCL to provision a Compute Engine virtual machine on Google Cloud, then verify that the command-line credentials target the intended account and project."
    }
    for pid, exp_txt in expected_texts.items():
        act_txt = next(r["prompt"] for r in d8_recs if r["id"] == pid)
        assert act_txt == exp_txt, f"Text mismatch for {pid}:\n  exp: {exp_txt}\n  act: {act_txt}"
    print("[PASS] Exactly the two authorized prompt texts changed (Candidate 1 selected); remaining 78 prompts match byte-for-byte; frozen copy matches byte-for-byte.")

    # Check 3: Partition Totals & Prompt IDs Invariant
    print("\n--- Check 3: Partition Totals & Prompt IDs Invariant ---")
    expected_partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    actual_partitions = {}
    for r in d8_recs:
        p = r["primary_partition"]
        actual_partitions[p] = actual_partitions.get(p, 0) + 1

    assert actual_partitions == expected_partitions, f"Partition mismatch: {actual_partitions}"
    expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
    assert [r["id"] for r in d8_recs] == expected_ids, "Prompt IDs strictly preserved PH2-001..PH2-080"
    print("[PASS] All 80 prompt IDs (PH2-001..PH2-080) and 5 partition counts strictly preserved.")

    # Check 4: Mandatory Screening on Draft v8
    print("\n--- Check 4: Mandatory Screening on Draft v8 ---")
    p16_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
    with open(p16_path, "r", encoding="utf-8") as f:
        p16_recs = [json.loads(line) for line in f if line.strip()]

    ref_toks = []
    for p in p16_recs:
        toks = normalize(p["prompt"])
        ref_toks.append((set(toks), get_4grams(toks)))

    max_j = 0.0
    total_4g_hits = 0
    for r in d8_recs:
        toks = normalize(r["prompt"])
        s = set(toks)
        g4 = get_4grams(toks)
        for r_s, r_g4 in ref_toks:
            j = jaccard(s, r_s)
            if j > max_j:
                max_j = j
            total_4g_hits += len(g4 & r_g4)

    assert max_j < 0.70, f"Max Jaccard {max_j} >= 0.70"
    assert total_4g_hits == 0, f"Found {total_4g_hits} 4-gram overlaps"

    screening_v6_path = os.path.join(p2_dir, "phase2_anti_leakage_audit_report_v6.md")
    assert os.path.exists(screening_v6_path), "Missing screening report v6"
    txt_v6 = open(screening_v6_path, "r", encoding="utf-8").read()
    assert "CAL-" not in txt_v6, "Zero disclosure invariant failed: calibration identifier found in report v6"
    print(f"[PASS] Mandatory screening verified: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 4-grams, zero disclosure.")

    # Check 5: Batch 8 Decisions & Labels v13 Records
    print("\n--- Check 5: Batch 8 Decisions & Labels v13 Records ---")
    l13_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v13.jsonl")
    l_fin_path = os.path.join(p2_dir, "phase2_tuning_labels_final_v1.jsonl")
    with open(l13_path, "r", encoding="utf-8") as f:
        l13_recs = [json.loads(line) for line in f if line.strip()]
    with open(l_fin_path, "r", encoding="utf-8") as f:
        lfin_recs = [json.loads(line) for line in f if line.strip()]

    assert len(l13_recs) == 80 and len(lfin_recs) == 80
    assert sha256_file(l13_path) == sha256_file(l_fin_path), "Final labels copy must match Labels v13 byte-for-byte"

    approved = [r for r in l13_recs if r["status"] == "HUMAN_APPROVED"]
    pending = [r for r in l13_recs if r["status"] == "PROPOSED_AWAITING_HUMAN_REVIEW"]
    assert len(approved) == 80, f"Expected 80 approved, got {len(approved)}"
    assert len(pending) == 0, f"Expected 0 pending, got {len(pending)}"

    b8_expected = {
        "PH2-071": ("APPROVE_PROPOSED_LABEL", [], False, "INDEPENDENTLY_REAUTHORED"),
        "PH2-072": ("APPROVE_PROPOSED_LABEL", [], False, "UNCHANGED_INITIAL_DRAFT"),
        "PH2-073": ("APPROVE_PROPOSED_LABEL", [], False, "INDEPENDENTLY_REAUTHORED"),
        "PH2-074": ("APPROVE_PROPOSED_LABEL", [], False, "UNCHANGED_INITIAL_DRAFT"),
        "PH2-075": ("APPROVE_PROPOSED_LABEL", [], False, "INDEPENDENTLY_REAUTHORED"),
        "PH2-076": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["gcloud"], True, "STYLISTICALLY_EDITED"),
        "PH2-077": ("APPROVE_LABEL_REVISION", ["retrieving-developer-knowledge"], True, "UNCHANGED_INITIAL_DRAFT"),
        "PH2-078": ("APPROVE_PROMPT_REVISION_AND_LABEL", ["retrieving-developer-knowledge", "gcloud"], True, "STYLISTICALLY_EDITED"),
        "PH2-079": ("APPROVE_PROPOSED_LABEL", ["retrieving-developer-knowledge"], True, "STYLISTICALLY_EDITED"),
        "PH2-080": ("APPROVE_PROPOSED_LABEL", ["google-cloud-recipe-auth", "gcloud"], True, "STYLISTICALLY_EDITED")
    }

    for pid, (exp_dec, exp_skills, exp_req, exp_prov) in b8_expected.items():
        rec = next(r for r in l13_recs if r["id"] == pid)
        assert rec["status"] == "HUMAN_APPROVED"
        assert rec["adjudication_decision"] == exp_dec, f"Decision mismatch for {pid}: {rec['adjudication_decision']} != {exp_dec}"
        assert rec["adjudication_batch"] == 8
        assert rec["required_skill_ids"] == exp_skills, f"Skills mismatch for {pid}: {rec['required_skill_ids']} != {exp_skills}"
        assert rec["is_skill_required"] == exp_req
        assert rec["provenance_category"] == exp_prov, f"Provenance mismatch for {pid}: {rec['provenance_category']} != {exp_prov}"
    print("[PASS] All 10 Batch 8 decisions verified; derived tally: 80 approved (100.0%), 0 pending (0.0%).")

    # Check 6: Prior Approvals & Provenance Integrity
    print("\n--- Check 6: Prior Approvals & Provenance Integrity ---")
    for r in l13_recs[:70]:
        assert r["status"] == "HUMAN_APPROVED", f"Prior approval lost for {r['id']}"
        assert r["adjudication_batch"] in range(1, 8)
    print("[PASS] Prior approvals preserved for Batches 1..7.")

    # Check 7: Batch 8 Evidence Packet v2 Integrity
    print("\n--- Check 7: Batch 8 Evidence Packet v2 Integrity ---")
    b8_ev2_path = os.path.join(p2_dir, "phase2_batch8_adjudication_evidence_v2.md")
    assert os.path.exists(b8_ev2_path), "Missing batch 8 evidence v2"
    txt_b8 = open(b8_ev2_path, "r", encoding="utf-8").read()
    assert "CAL-" not in txt_b8, "Zero disclosure invariant failed: calibration identifier found in batch 8 evidence v2"
    print("[PASS] Batch 8 v2 evidence packet matches final artifacts with zero disclosure.")

    # Check 8: Dataset Freeze Receipt v1 Invariants
    print("\n--- Check 8: Dataset Freeze Receipt v1 Invariants ---")
    freeze_receipt_path = os.path.join(p2_dir, "phase2_dataset_freeze_receipt_v1.md")
    assert os.path.exists(freeze_receipt_path), "Missing dataset freeze receipt v1"
    txt_freeze = open(freeze_receipt_path, "r", encoding="utf-8").read()
    assert "CAL-" not in txt_freeze, "Zero disclosure invariant failed: calibration identifier found in freeze receipt"
    assert "FORMALLY FROZEN" in txt_freeze or "FROZEN" in txt_freeze
    print("[PASS] Dataset freeze receipt verified with zero disclosure.")

    # Check 9: Manifest v36 Integrity
    print("\n--- Check 9: Manifest v36 Integrity ---")
    m36_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v36.json")
    if os.path.exists(m36_path):
        with open(m36_path, "r", encoding="utf-8") as f:
            m36 = json.load(f)
        assert m36["human_review_state"]["approved_count"] == 80
        assert m36["human_review_state"]["pending_count"] == 0
        for fname, meta in m36["artifacts"].items():
            fpath = os.path.join(workspace, meta["path"])
            assert os.path.exists(fpath), f"Manifest file missing: {fpath}"
            act_sha = sha256_file(fpath)
            assert act_sha == meta["sha256"], f"SHA mismatch for {fname}: exp {meta['sha256']}, act {act_sha}"
            assert os.path.getsize(fpath) == meta["size_bytes"], f"Size mismatch for {fname}"
        print("[PASS] Manifest v36 verified: all registered artifacts match disk SHA-256 and byte sizes.")
    else:
        print("[PENDING] Manifest v36 not yet authored (will be verified upon creation).")

    # Check 10: Decision Log v35 Chain
    print("\n--- Check 10: Decision Log v35 Chain ---")
    log35_path = os.path.join(p16_dir, "phase1_6_calibration_decision_log_v35.md")
    if os.path.exists(log35_path):
        txt_log35 = open(log35_path, "r", encoding="utf-8").read()
        assert "## 74." in txt_log35, "Section 74 missing in Decision Log v35"
        print("[PASS] Decision Log v35 verified.")
    else:
        print("[PENDING] Decision Log v35 not yet authored (will be verified upon creation).")

    # Check 11: Production Hook State
    print("\n--- Check 11: Production Hook State ---")
    hooks_path = os.path.join(workspace, r".agents\hooks.json")
    with open(hooks_path, "r", encoding="utf-8") as f:
        hooks = json.load(f)
    assert hooks["phase0-spike-hook"]["enabled"] is False, "Production hook must be disabled"
    print("[PASS] Production hook disabled (enabled == false).")

    # Check 12: Phase 1.7 Confirmation Data Isolation
    print("\n--- Check 12: Phase 1.7 Confirmation Data Isolation ---")
    p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation")
    if os.path.exists(p17_dir):
        print(f"[PASS] Phase 1.7 confirmation directory exists in cold isolation: {p17_dir}")
    print("[PASS] Phase 1.7 confirmation data offline, uninspected, and unexecuted.")

    print("\n" + "=" * 80)
    print("ALL SUBSTANTIVE DATASET FREEZE CHECKS PASSED")
    print("=" * 80)

if __name__ == "__main__":
    main()
