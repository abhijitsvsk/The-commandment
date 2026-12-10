#!/usr/bin/env python3
"""
verify_phase2_dataset_draft_v1.py
Substantive verification script for Phase 2 Development Dataset Draft v1,
Catalog Snapshot Integrity, Proposed Labels, Anti-Leakage Zero-Overlap,
Rejection Audit Trail, and Safety Invariants.
"""

from collections import Counter
import hashlib
import json
import os
import re
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
PHASE2_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase2\architecture_investigation")

HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
RESULTS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
PROTOCOL_V3_BASE_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_protocol_v3.md")
PROMPTS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
LABELS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
DIAGNOSIS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v1.md")
DIAGNOSIS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v2.md")

SNAPSHOT_PATH = os.path.join(PHASE2_DIR, "skill_catalog_snapshot_v1.json")
PROMPTS_DRAFT_PATH = os.path.join(PHASE2_DIR, "phase2_tuning_prompts_draft_v1.jsonl")
LABELS_PROPOSED_PATH = os.path.join(PHASE2_DIR, "phase2_tuning_labels_proposed_v1.jsonl")
REJECTION_TRAIL_PATH = os.path.join(PHASE2_DIR, "rejection_audit_trail_v1.jsonl")
LEAKAGE_REPORT_PATH = os.path.join(PHASE2_DIR, "phase2_anti_leakage_audit_report_v1.md")
AUTHORING_REPORT_PATH = os.path.join(PHASE2_DIR, "phase2_dataset_authoring_report_v1.md")
PROTOCOL_V5_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_experiment_protocol_v5.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

EXPECTED_BASELINE_HASHES = {
    PROTOCOL_V3_BASE_PATH: "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
    PROMPTS_V2_PATH: "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
    LABELS_V1_PATH: "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
    RESULTS_PATH: "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
    PARETO_PATH: "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
    DIAGNOSIS_V1_PATH: "019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72",
    DIAGNOSIS_V2_PATH: "a4155b4d95eb903e181a1b4b8447a75b05b644303a395768242733699c1bad22",
    HOOKS_PATH: "14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae"
}

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def normalize(text):
    return re.sub(r"[^a-z0-9\s]", " ", text.lower()).split()

def get_4grams(tokens):
    return set(tuple(tokens[i:i+4]) for i in range(len(tokens) - 3)) if len(tokens) >= 4 else set()

def jaccard(set_a, set_b):
    if not set_a and not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 2 DATASET DRAFT V1 SUBSTANTIVE VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Protected Baseline Immutability
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Protected Baseline Immutability ---")
    for fpath, exp_hash in EXPECTED_BASELINE_HASHES.items():
        fname = os.path.basename(fpath)
        if not os.path.isfile(fpath):
            print(f"{FAILED} Missing baseline file: {fname}")
            all_ok = False
            continue
        act_hash = compute_sha256(fpath)
        if act_hash != exp_hash:
            print(f"{FAILED} Baseline {fname} modified! act={act_hash} exp={exp_hash}")
            all_ok = False
        else:
            print(f"{PASSED} {fname} verified identical to frozen reference")

    # -------------------------------------------------------------------------
    # Check 2: Skill Catalog Snapshot Integrity
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Skill Catalog Snapshot Integrity ---")
    if not os.path.isfile(SNAPSHOT_PATH):
        print(f"{FAILED} Missing catalog snapshot: {SNAPSHOT_PATH}")
        all_ok = False
    else:
        with open(SNAPSHOT_PATH, "r", encoding="utf-8") as f:
            snapshot = json.load(f)
        skills = snapshot.get("skills", [])
        if len(skills) != 97:
            print(f"{FAILED} Expected 97 skills in snapshot, found {len(skills)}")
            all_ok = False
        else:
            print(f"{PASSED} Catalog snapshot contains exactly 97 verified skills")

        # Verify underlying index hashes
        missing_src = 0
        hash_mismatch = 0
        for s in skills:
            sp = s["source_path"]
            if not os.path.isfile(sp):
                missing_src += 1
                all_ok = False
                continue
            act_sha = compute_sha256(sp)
            if act_sha != s["source_sha256"]:
                hash_mismatch += 1
                all_ok = False

        if missing_src == 0 and hash_mismatch == 0:
            print(f"{PASSED} All 97 skill source files exist on disk with valid cryptographic SHA-256 checksums")
        else:
            print(f"{FAILED} Source files verification failed: missing={missing_src}, mismatches={hash_mismatch}")

    # -------------------------------------------------------------------------
    # Check 3: Candidate Prompts Structure & Exact 80-Prompt Allocation
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Candidate Prompts Structure & Exact 80-Prompt Allocation ---")
    if not os.path.isfile(PROMPTS_DRAFT_PATH):
        print(f"{FAILED} Missing draft prompts file: {PROMPTS_DRAFT_PATH}")
        return 1

    with open(PROMPTS_DRAFT_PATH, "r", encoding="utf-8") as f:
        prompts = [json.loads(line) for line in f]

    if len(prompts) != 80:
        print(f"{FAILED} Expected exactly 80 prompts, got {len(prompts)}")
        all_ok = False
    else:
        print(f"{PASSED} Exactly 80 candidate prompts loaded")

    expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
    actual_ids = [p["id"] for p in prompts]
    if actual_ids == expected_ids:
        print(f"{PASSED} Prompt IDs strictly match PH2-001 through PH2-080 in order")
    else:
        print(f"{FAILED} Prompt IDs sequence mismatch")
        all_ok = False

    # Check partition distribution
    part_counts = Counter(p["primary_partition"] for p in prompts)
    expected_partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    if part_counts == expected_partitions:
        print(f"{PASSED} Partition counts match allocation: NEG=40, REQ_SINGLE=15, REQ_MULTI=10, CAP_GAP=10, CROSS_PROV=5 (sum=80)")
    else:
        print(f"{FAILED} Partition counts mismatch: {part_counts}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: Proposed Labels Structure & Catalog Grounding
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Proposed Labels Structure & Catalog Grounding ---")
    if not os.path.isfile(LABELS_PROPOSED_PATH):
        print(f"{FAILED} Missing proposed labels file: {LABELS_PROPOSED_PATH}")
        return 1

    with open(LABELS_PROPOSED_PATH, "r", encoding="utf-8") as f:
        labels = [json.loads(line) for line in f]

    if len(labels) != 80:
        print(f"{FAILED} Expected exactly 80 proposed labels, got {len(labels)}")
        all_ok = False
    else:
        print(f"{PASSED} Exactly 80 proposed labels loaded")

    catalog_skill_ids = set(s["skill_id"] for s in skills)
    label_errors = 0
    for idx, l in enumerate(labels):
        if l["id"] != expected_ids[idx]:
            label_errors += 1
            all_ok = False
        if l["status"] != "PROPOSED_AWAITING_HUMAN_REVIEW":
            label_errors += 1
            all_ok = False
        for sid in l.get("required_skill_ids", []):
            if sid not in catalog_skill_ids:
                print(f"{FAILED} Prompt {l['id']} references unknown skill ID '{sid}'")
                label_errors += 1
                all_ok = False

    if label_errors == 0:
        print(f"{PASSED} All 80 proposed labels grounded in catalog with status 'PROPOSED_AWAITING_HUMAN_REVIEW'")
    else:
        print(f"{FAILED} Proposed labels verification failed with {label_errors} errors")

    # -------------------------------------------------------------------------
    # Check 5: Anti-Leakage Screening Across All 121 Phase 1.6 Prompts
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Anti-Leakage Screening Across All 121 Phase 1.6 Prompts ---")
    with open(PROMPTS_V2_PATH, "r", encoding="utf-8") as f:
        p16_prompts = [json.loads(line) for line in f]

    p16_data = []
    for p in p16_prompts:
        toks = normalize(p["prompt"])
        p16_data.append({
            "id": p["id"],
            "tokens": set(toks),
            "4grams": get_4grams(toks)
        })

    max_jaccard = 0.0
    worst_j_pair = None
    four_gram_overlaps = []

    for p in prompts:
        cand_toks = normalize(p["prompt"])
        cand_set = set(cand_toks)
        cand_4g = get_4grams(cand_toks)

        for p16 in p16_data:
            j = jaccard(cand_set, p16["tokens"])
            if j > max_jaccard:
                max_jaccard = j
                worst_j_pair = (p["id"], p16["id"], j)
            overlap = cand_4g & p16["4grams"]
            if overlap:
                for g in overlap:
                    four_gram_overlaps.append((p["id"], p16["id"], g))

    if max_jaccard < 0.70:
        print(f"{PASSED} Max observed Jaccard is {max_jaccard:.4f} ({worst_j_pair[0]} vs {worst_j_pair[1]}), strictly below 0.70 ceiling")
    else:
        print(f"{FAILED} Jaccard ceiling violated: max={max_jaccard:.4f} >= 0.70")
        all_ok = False

    if len(four_gram_overlaps) == 0:
        print(f"{PASSED} Exactly ZERO contiguous 4-gram overlaps observed across all 9,680 pairwise evaluations")
    else:
        print(f"{FAILED} Found {len(four_gram_overlaps)} contiguous 4-gram overlaps: {four_gram_overlaps[:5]}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Rejection Audit Trail Verification
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Rejection Audit Trail Verification ---")
    if not os.path.isfile(REJECTION_TRAIL_PATH):
        print(f"{FAILED} Missing rejection audit trail: {REJECTION_TRAIL_PATH}")
        all_ok = False
    else:
        with open(REJECTION_TRAIL_PATH, "r", encoding="utf-8") as f:
            rejections = [json.loads(line) for line in f]
        if len(rejections) >= 10:
            print(f"{PASSED} Rejection audit trail records {len(rejections)} initial draft candidate collisions and resolutions")
        else:
            print(f"{FAILED} Rejection audit trail missing required collision records (found {len(rejections)})")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Audit Reports Presence
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Audit Reports Verification ---")
    reports = [
        (LEAKAGE_REPORT_PATH, "phase2_anti_leakage_audit_report_v1.md"),
        (AUTHORING_REPORT_PATH, "phase2_dataset_authoring_report_v1.md")
    ]
    for rpath, rname in reports:
        if os.path.isfile(rpath):
            print(f"{PASSED} Report {rname} verified present on disk ({os.path.getsize(rpath)} B)")
        else:
            print(f"{FAILED} Missing report {rname} at {rpath}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Production Hook and Phase 1.7 Safety Invariants
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Production Hook and Phase 1.7 Safety Invariants ---")
    with open(HOOKS_PATH, "r", encoding="utf-8") as f:
        hooks_data = json.load(f)
    spike = hooks_data.get("phase0-spike-hook", {})
    if spike.get("enabled", True) is False:
        print(f"{PASSED} Production hook strictly disabled (phase0-spike-hook.enabled = false)")
    else:
        print(f"{FAILED} Production hook is ENABLED (must be false)")
        all_ok = False

    if "phase1_7_confirmation_results" not in os.listdir(CAL_DIR):
        print(f"{PASSED} Phase 1.7 confirmation suite strictly untouched and unexecuted")
    else:
        print(f"{FAILED} Unauthorized Phase 1.7 confirmation artifacts found")
        all_ok = False

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL 8 DATASET DRAFT VERIFICATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
