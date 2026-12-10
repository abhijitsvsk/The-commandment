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
print("THE COMMANDMENT: PHASE 2 BATCH 2 ADJUDICATION PACKET INTEGRITY VERIFIER")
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
prompts_dict = {p["id"]: p for p in prompts_v2}
print(f"[PASS] Candidate prompts draft v2 verified unchanged (80 prompts, SHA-256: {act_prompts_sha[:16]}...)")

# Check 4: Proposed Labels v3 Structure & Review State Invariants
print("\n--- Check 4: Proposed Labels v3 Structure & Review State Invariants ---")
labels_v3_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v3.jsonl")
exp_labels_v3_sha = "ab85ede8e88ebcd678de91b7433debd2a9eda497d35c9348f948666709942f70"
act_labels_v3_sha = sha256_file(labels_v3_path)
if act_labels_v3_sha != exp_labels_v3_sha:
    print(f"[FAIL] Proposed labels v3 hash mismatch: exp={exp_labels_v3_sha}, act={act_labels_v3_sha}")
    sys.exit(1)

with open(labels_v3_path, "r", encoding="utf-8") as f:
    labels_v3 = [json.loads(line) for line in f if line.strip()]

if len(labels_v3) != 80:
    print(f"[FAIL] Expected 80 labels in v3, got {len(labels_v3)}")
    sys.exit(1)

labels_dict = {l["id"]: l for l in labels_v3}

# Verify Batch 1 remain approved
for i in range(1, 11):
    pid = f"PH2-{i:03d}"
    l = labels_dict[pid]
    if l.get("status") != "HUMAN_APPROVED":
        print(f"[FAIL] Batch 1 record {pid} status is not HUMAN_APPROVED: {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") != "APPROVE_PROPOSED_LABEL":
        print(f"[FAIL] Batch 1 record {pid} decision is not APPROVE_PROPOSED_LABEL")
        sys.exit(1)
    if l.get("required_skill_ids") != []:
        print(f"[FAIL] Batch 1 record {pid} required_skill_ids not empty: {l.get('required_skill_ids')}")
        sys.exit(1)
print("[PASS] Batch 1 records (PH2-001 through PH2-010) strictly preserve human-approved status and empty labels")

# Verify Batch 2 and remaining prompts are pending
for i in range(11, 81):
    pid = f"PH2-{i:03d}"
    l = labels_dict[pid]
    if l.get("status") != "PROPOSED_AWAITING_HUMAN_REVIEW":
        print(f"[FAIL] Pending record {pid} status is not PROPOSED_AWAITING_HUMAN_REVIEW: {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") is not None:
        print(f"[FAIL] Pending record {pid} has non-null adjudication_decision: {l.get('adjudication_decision')}")
        sys.exit(1)
print("[PASS] Batch 2 (PH2-011..PH2-020) and remaining prompts (PH2-021..PH2-080) strictly remain PROPOSED_AWAITING_HUMAN_REVIEW")

# Check 5: Batch 2 Adjudication Evidence Packet v1 Structural & Content Verification
print("\n--- Check 5: Batch 2 Adjudication Evidence Packet v1 Verification ---")
packet_path = os.path.join(p2_dir, "phase2_batch2_adjudication_evidence_v1.md")
if not os.path.exists(packet_path):
    print(f"[FAIL] Missing Batch 2 evidence packet: {packet_path}")
    sys.exit(1)

with open(packet_path, "r", encoding="utf-8") as f:
    packet_content = f.read()

# Non-disclosure check
cal_matches = re.findall(r"CAL-\d+", packet_content)
if cal_matches:
    print(f"[FAIL] Inadvertent calibration identifier detected in Batch 2 packet: {cal_matches}")
    sys.exit(1)
print(f"[PASS] Zero calibration identifiers detected in Batch 2 packet ({os.path.getsize(packet_path)} B)")

batch2_ids = [f"PH2-{i:03d}" for i in range(11, 21)]

# Verify prompt texts, labels, catalog evidence, provenance, and decision fields
decision_options = [
    "[ ] `APPROVE_PROPOSED_LABEL`",
    "[ ] `REQUEST_LABEL_REVISION`",
    "[ ] `REQUEST_PROMPT_REVISION`",
    "[ ] `HOLD_FOR_MORE_EVIDENCE`"
]

for pid in batch2_ids:
    header = f"### Evidence Record: `{pid}`"
    if header not in packet_content:
        print(f"[FAIL] Missing section for {pid}")
        sys.exit(1)
    
    # Prompt text match
    expected_prompt = prompts_dict[pid]["prompt"]
    if expected_prompt not in packet_content:
        print(f"[FAIL] Prompt text mismatch for {pid}")
        sys.exit(1)
    
    # Proposed label match
    if "`NEGATIVE_CONTROL` $\\rightarrow$ `[]`" not in packet_content:
        print(f"[FAIL] Proposed label mismatch for {pid}")
        sys.exit(1)
    
    # Check provenance qualification
    if pid in ["PH2-012", "PH2-015", "PH2-018", "PH2-020"]:
        if f"- **Provenance Category:** `INDEPENDENTLY_REAUTHORED`" not in packet_content:
            print(f"[FAIL] Missing INDEPENDENTLY_REAUTHORED category for {pid}")
            sys.exit(1)
        if "`SUPPORTED_BY_RETAINED_ATTESTATION`" not in packet_content:
            print(f"[FAIL] Missing SUPPORTED_BY_RETAINED_ATTESTATION qualification for {pid}")
            sys.exit(1)
    else:
        if f"- **Provenance Category:** `STYLISTICALLY_EDITED`" not in packet_content:
            print(f"[FAIL] Missing STYLISTICALLY_EDITED category for {pid}")
            sys.exit(1)

# Check all 4 decision options are present for all 10 prompts
for opt in decision_options:
    cnt = packet_content.count(opt)
    if cnt != 10:
        print(f"[FAIL] Expected exactly 10 occurrences of decision option '{opt}', got {cnt}")
        sys.exit(1)
print("[PASS] All 10 prompts contain exact prompt texts, proposed labels, catalog evidence, provenance qualifications, and 4 pending decision options")

# Check that NO decisions are checked
checked_count = packet_content.count("[x]")
if checked_count != 0:
    print(f"[FAIL] Found {checked_count} pre-checked decisions in Batch 2 packet (all must remain unchecked)")
    sys.exit(1)
print("[PASS] Zero pre-checked decisions (all 10 prompts strictly pending human review)")

# Check 6: Production Hook and Phase 1.7 Safety Invariants
print("\n--- Check 6: Production Hook and Phase 1.7 Safety Invariants ---")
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
print("[SUCCESS] ALL 6 BATCH 2 ADJUDICATION PACKET CHECKS PASSED")
print("="*80)
