import json
import re
import os
import sys
import hashlib

sys.stdout.reconfigure(encoding="utf-8")

workspace = r"D:\Z_shared\Gravity needs\decide"
p2_dir = os.path.join(workspace, r"commandment_phase2\architecture_investigation")
p16_dir = os.path.join(workspace, r"commandment_phase1\phase1_6_gate_calibration")

print("="*80)
print("THE COMMANDMENT: PHASE 2 BATCH 1 ADJUDICATION INTEGRITY VERIFIER")
print("="*80)

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

# Check 1: Protected Baseline Immutability
print("\n--- Check 1: Protected Baseline Immutability ---")
protected_files = {
    os.path.join(p16_dir, "phase1_6_gate_calibration_protocol_v3.md"): "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
    os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl"): "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
    os.path.join(p16_dir, "phase1_6_calibration_labels_final_v1.jsonl"): "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
    os.path.join(p16_dir, "phase1_6_gate_calibration_results_v1.json"): "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
    os.path.join(p16_dir, "phase1_6_gate_calibration_pareto_frontier_v1.json"): "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
    os.path.join(p16_dir, "phase1_6_gate_failure_diagnosis_v1.md"): "019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72",
    os.path.join(p16_dir, "phase1_6_gate_failure_diagnosis_v2.md"): "a4155b4d95eb903e181a1b4b8447a75b05b644303a395768242733699c1bad22",
    os.path.join(workspace, r".agents\hooks.json"): "14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae"
}

for path, exp_sha in protected_files.items():
    if not os.path.exists(path):
        print(f"[FAIL] Missing baseline file: {path}")
        sys.exit(1)
    act_sha = sha256_file(path)
    if act_sha != exp_sha:
        print(f"[FAIL] Checksum mismatch for {os.path.basename(path)}: exp={exp_sha}, act={act_sha}")
        sys.exit(1)
    print(f"[PASS] {os.path.basename(path)} verified identical to frozen reference")

# Check 2: Skill Catalog Snapshot Integrity
print("\n--- Check 2: Skill Catalog Snapshot Integrity ---")
snapshot_path = os.path.join(p2_dir, "skill_catalog_snapshot_v1.json")
exp_snapshot_sha = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"
act_snapshot_sha = sha256_file(snapshot_path)
if act_snapshot_sha != exp_snapshot_sha:
    print(f"[FAIL] Catalog snapshot hash mismatch: exp={exp_snapshot_sha}, act={act_snapshot_sha}")
    sys.exit(1)

with open(snapshot_path, "r", encoding="utf-8") as f:
    snapshot = json.load(f)
skills = snapshot["skills"]
if len(skills) != 97:
    print(f"[FAIL] Expected 97 skills, got {len(skills)}")
    sys.exit(1)
for s in skills:
    if not os.path.exists(s["source_path"]):
        print(f"[FAIL] Missing skill source path: {s['source_path']}")
        sys.exit(1)
print(f"[PASS] Skill catalog snapshot verified (97 skills present, SHA-256: {act_snapshot_sha[:16]}...)")

# Check 3: Candidate Prompts Draft v2 Integrity
print("\n--- Check 3: Candidate Prompts Draft v2 Integrity ---")
prompts_v2_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v2.jsonl")
exp_prompts_sha = "081c38d6bf65ecda274dce3adf0434de1efe5b6898c56b940ce851895e7e05b2"
act_prompts_sha = sha256_file(prompts_v2_path)
if act_prompts_sha != exp_prompts_sha:
    print(f"[FAIL] Candidate prompts draft v2 hash mismatch: exp={exp_prompts_sha}, act={act_prompts_sha}")
    sys.exit(1)

with open(prompts_v2_path, "r", encoding="utf-8") as f:
    prompts_v2 = [json.loads(line) for line in f if line.strip()]

if len(prompts_v2) != 80:
    print(f"[FAIL] Expected 80 prompts in draft v2, got {len(prompts_v2)}")
    sys.exit(1)
expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
actual_ids = [p["id"] for p in prompts_v2]
if actual_ids != expected_ids:
    print(f"[FAIL] Prompt IDs sequence mismatch")
    sys.exit(1)
print(f"[PASS] Candidate prompts draft v2 verified unchanged (80 prompts, SHA-256: {act_prompts_sha[:16]}...)")

# Check 4: Proposed Labels v2 Immutability
print("\n--- Check 4: Proposed Labels v2 Immutability ---")
labels_v2_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v2.jsonl")
exp_labels_v2_sha = "57543e0c95a0efddf4b558a7ba5d0912e58b14d9169959ce7ebd3b596a8a4875"
act_labels_v2_sha = sha256_file(labels_v2_path)
if act_labels_v2_sha != exp_labels_v2_sha:
    print(f"[FAIL] Proposed labels v2 hash mismatch: exp={exp_labels_v2_sha}, act={act_labels_v2_sha}")
    sys.exit(1)
print(f"[PASS] Prior proposed labels v2 verified preserved untouched (SHA-256: {act_labels_v2_sha[:16]}...)")

# Check 5: Proposed Labels v3 Structure & Batch 1 Adjudication Verification
print("\n--- Check 5: Proposed Labels v3 Structure & Batch 1 Adjudication State ---")
labels_v3_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v3.jsonl")
if not os.path.exists(labels_v3_path):
    print(f"[FAIL] Missing proposed labels v3 file: {labels_v3_path}")
    sys.exit(1)

with open(labels_v3_path, "r", encoding="utf-8") as f:
    labels_v3 = [json.loads(line) for line in f if line.strip()]

if len(labels_v3) != 80:
    print(f"[FAIL] Expected 80 labels in v3, got {len(labels_v3)}")
    sys.exit(1)
print("[PASS] Exactly 80 label records in proposed labels v3")

batch1_ids = [f"PH2-{i:03d}" for i in range(1, 11)]
remaining_ids = [f"PH2-{i:03d}" for i in range(11, 81)]

approved_records = []
pending_records = []

for l in labels_v3:
    pid = l["id"]
    if pid in batch1_ids:
        approved_records.append(l)
    else:
        pending_records.append(l)

if len(approved_records) != 10:
    print(f"[FAIL] Expected exactly 10 Batch 1 approved records, got {len(approved_records)}")
    sys.exit(1)
if len(pending_records) != 70:
    print(f"[FAIL] Expected exactly 70 pending records, got {len(pending_records)}")
    sys.exit(1)
print("[PASS] Exactly 10 Batch 1 records isolated and exactly 70 remaining records verified")

# Verify Batch 1 approvals
for l in approved_records:
    pid = l["id"]
    if l.get("status") != "HUMAN_APPROVED":
        print(f"[FAIL] Record {pid} does not have status 'HUMAN_APPROVED': {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") != "APPROVE_PROPOSED_LABEL":
        print(f"[FAIL] Record {pid} does not have adjudication_decision 'APPROVE_PROPOSED_LABEL': {l.get('adjudication_decision')}")
        sys.exit(1)
    if l.get("adjudication_batch") != 1:
        print(f"[FAIL] Record {pid} has invalid adjudication_batch: {l.get('adjudication_batch')}")
        sys.exit(1)
    if l.get("required_skill_ids") != []:
        print(f"[FAIL] Record {pid} required_skill_ids is not empty: {l.get('required_skill_ids')}")
        sys.exit(1)
    if l.get("intent") != "NO_SKILL_NEEDED":
        print(f"[FAIL] Record {pid} intent is not NO_SKILL_NEEDED: {l.get('intent')}")
        sys.exit(1)
    if l.get("is_skill_required") is not False:
        print(f"[FAIL] Record {pid} is_skill_required is not False: {l.get('is_skill_required')}")
        sys.exit(1)

    # Provenance qualifications
    if pid in ["PH2-003", "PH2-005", "PH2-008", "PH2-010"]:
        if l.get("provenance_qualification") != "SUPPORTED_BY_RETAINED_ATTESTATION":
            print(f"[FAIL] Record {pid} missing provenance_qualification 'SUPPORTED_BY_RETAINED_ATTESTATION': {l.get('provenance_qualification')}")
            sys.exit(1)
        if l.get("provenance_category") != "INDEPENDENTLY_REAUTHORED":
            print(f"[FAIL] Record {pid} invalid provenance_category: {l.get('provenance_category')}")
            sys.exit(1)
    elif pid in ["PH2-002", "PH2-004", "PH2-006", "PH2-007", "PH2-009"]:
        if l.get("provenance_category") != "STYLISTICALLY_EDITED":
            print(f"[FAIL] Record {pid} invalid provenance_category: {l.get('provenance_category')}")
            sys.exit(1)
    elif pid == "PH2-001":
        if l.get("provenance_category") != "UNCHANGED_INITIAL_DRAFT":
            print(f"[FAIL] Record {pid} invalid provenance_category: {l.get('provenance_category')}")
            sys.exit(1)

print("[PASS] All 10 Batch 1 approved records conform strictly to approved empty label [] and retained attestation qualifications")

# Verify remaining 70 records remain pending review
for l in pending_records:
    pid = l["id"]
    if l.get("status") != "PROPOSED_AWAITING_HUMAN_REVIEW":
        print(f"[FAIL] Record {pid} status is not 'PROPOSED_AWAITING_HUMAN_REVIEW': {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") is not None:
        print(f"[FAIL] Record {pid} has unauthorized adjudication_decision: {l.get('adjudication_decision')}")
        sys.exit(1)
    if l.get("adjudication_batch") is not None:
        print(f"[FAIL] Record {pid} has unauthorized adjudication_batch: {l.get('adjudication_batch')}")
        sys.exit(1)

print("[PASS] All remaining 70 records strictly remain PROPOSED_AWAITING_HUMAN_REVIEW (zero premature approvals)")

# Check 6: Adjudication Evidence Packet v4 Verification & Non-Disclosure
print("\n--- Check 6: Adjudication Evidence Packet v4 Verification & Non-Disclosure ---")
packet_v4_path = os.path.join(p2_dir, "phase2_batch1_adjudication_evidence_v4.md")
if not os.path.exists(packet_v4_path):
    print(f"[FAIL] Missing packet v4 file: {packet_v4_path}")
    sys.exit(1)

with open(packet_v4_path, "r", encoding="utf-8") as f:
    packet_v4_content = f.read()

cal_matches = re.findall(r"CAL-\d+", packet_v4_content)
if cal_matches:
    print(f"[FAIL] Inadvertent calibration identifier detected in packet v4: {cal_matches}")
    sys.exit(1)
print(f"[PASS] Zero calibration identifiers detected in packet v4 ({os.path.getsize(packet_v4_path)} B)")

for pid in batch1_ids:
    if f"Evidence Record: `{pid}`" not in packet_v4_content:
        print(f"[FAIL] Missing Evidence Record for {pid} in packet v4")
        sys.exit(1)

check_count = packet_v4_content.count("[x] `APPROVE_PROPOSED_LABEL`")
if check_count != 10:
    print(f"[FAIL] Expected exactly 10 checked APPROVE_PROPOSED_LABEL boxes, found {check_count}")
    sys.exit(1)
print("[PASS] Packet v4 correctly documents 10 approved Batch 1 decisions")

# Check 7: Production Hook and Phase 1.7 Safety Invariants
print("\n--- Check 7: Production Hook and Phase 1.7 Safety Invariants ---")
with open(os.path.join(workspace, r".agents\hooks.json"), "r", encoding="utf-8") as f:
    hooks = json.load(f)
if hooks.get("phase0-spike-hook", {}).get("enabled", True) is not False:
    print("[FAIL] Production hook is not disabled")
    sys.exit(1)
print("[PASS] Production hook strictly disabled (phase0-spike-hook.enabled = false)")

p17_check = [f for f in os.listdir(p16_dir) if "1_7" in f]
if p17_check:
    print(f"[FAIL] Unexpected Phase 1.7 files detected in calibration directory: {p17_check}")
    sys.exit(1)
print("[PASS] Phase 1.7 confirmation suite strictly untouched and unexecuted")

print("\n" + "="*80)
print("[SUCCESS] ALL 7 BATCH 1 ADJUDICATION INTEGRITY CHECKS PASSED")
print("="*80)
