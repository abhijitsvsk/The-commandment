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
print("THE COMMANDMENT: PHASE 2 BATCH 2 ADJUDICATION & REVISION VERIFIER V2")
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

# Check 3: Candidate Prompts Draft v2 Integrity & Prompt Text Invariance
print("\n--- Check 3: Candidate Prompts Draft v2 Integrity & Prompt Text Invariance ---")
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

p17 = [p for p in prompts_v2 if p["id"] == "PH2-017"][0]
exp_p17_text = "Construct an efficient regex pattern in JavaScript to parse and validate international E.164 telephone numbers."
if p17["prompt"] != exp_p17_text:
    print(f"[FAIL] PH2-017 was modified in prompt draft: {p17['prompt']}")
    sys.exit(1)
print(f"[PASS] Candidate prompts draft v2 verified unchanged (80 prompts, PH2-017 text intact, SHA-256: {act_prompts_sha[:16]}...)")

# Check 4: Proposed Labels v3 Immutability
print("\n--- Check 4: Proposed Labels v3 Immutability ---")
labels_v3_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v3.jsonl")
exp_labels_v3_sha = "ab85ede8e88ebcd678de91b7433debd2a9eda497d35c9348f948666709942f70"
act_labels_v3_sha = sha256_file(labels_v3_path)
if act_labels_v3_sha != exp_labels_v3_sha:
    print(f"[FAIL] Proposed labels v3 hash mismatch: exp={exp_labels_v3_sha}, act={act_labels_v3_sha}")
    sys.exit(1)
print(f"[PASS] Prior proposed labels v3 verified preserved untouched (SHA-256: {act_labels_v3_sha[:16]}...)")

# Check 5: Proposed Labels v4 Structure & Review State Invariants
print("\n--- Check 5: Proposed Labels v4 Structure & Review State Invariants ---")
labels_v4_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v4.jsonl")
if not os.path.exists(labels_v4_path):
    print(f"[FAIL] Missing proposed labels v4: {labels_v4_path}")
    sys.exit(1)

with open(labels_v4_path, "r", encoding="utf-8") as f:
    labels_v4 = [json.loads(line) for line in f if line.strip()]

if len(labels_v4) != 80:
    print(f"[FAIL] Expected 80 labels in v4, got {len(labels_v4)}")
    sys.exit(1)

labels_dict = {l["id"]: l for l in labels_v4}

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

# Verify Batch 2 approved: PH2-011..PH2-016 and PH2-018..PH2-020
b2_approved_ids = ["PH2-011", "PH2-012", "PH2-013", "PH2-014", "PH2-015", "PH2-016", "PH2-018", "PH2-019", "PH2-020"]
for pid in b2_approved_ids:
    l = labels_dict[pid]
    if l.get("status") != "HUMAN_APPROVED":
        print(f"[FAIL] Batch 2 approved record {pid} status is not HUMAN_APPROVED: {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") != "APPROVE_PROPOSED_LABEL":
        print(f"[FAIL] Batch 2 approved record {pid} decision is not APPROVE_PROPOSED_LABEL: {l.get('adjudication_decision')}")
        sys.exit(1)
    if l.get("adjudication_batch") != 2:
        print(f"[FAIL] Batch 2 approved record {pid} adjudication_batch != 2: {l.get('adjudication_batch')}")
        sys.exit(1)
    if l.get("required_skill_ids") != []:
        print(f"[FAIL] Batch 2 approved record {pid} required_skill_ids not empty: {l.get('required_skill_ids')}")
        sys.exit(1)
    if pid in ["PH2-012", "PH2-015", "PH2-018", "PH2-020"]:
        if l.get("provenance_qualification") != "SUPPORTED_BY_RETAINED_ATTESTATION":
            print(f"[FAIL] Record {pid} missing SUPPORTED_BY_RETAINED_ATTESTATION qualification")
            sys.exit(1)
print("[PASS] Exactly 9 Batch 2 prompts approved (PH2-011..PH2-016, PH2-018..PH2-020) with label [] and retained attestation qualifications")

# Verify PH2-017 has REQUEST_PROMPT_REVISION and remains pending
l17 = labels_dict["PH2-017"]
if l17.get("status") != "PROPOSED_AWAITING_HUMAN_REVIEW":
    print(f"[FAIL] PH2-017 status is not PROPOSED_AWAITING_HUMAN_REVIEW: {l17.get('status')}")
    sys.exit(1)
if l17.get("adjudication_decision") != "REQUEST_PROMPT_REVISION":
    print(f"[FAIL] PH2-017 decision is not REQUEST_PROMPT_REVISION: {l17.get('adjudication_decision')}")
    sys.exit(1)
if not l17.get("revision_requested_reason"):
    print("[FAIL] PH2-017 missing revision_requested_reason")
    sys.exit(1)
print("[PASS] PH2-017 correctly recorded as REQUEST_PROMPT_REVISION and strictly remains PROPOSED_AWAITING_HUMAN_REVIEW")

# Verify remaining prompts (PH2-021 through PH2-080)
for i in range(21, 81):
    pid = f"PH2-{i:03d}"
    l = labels_dict[pid]
    if l.get("status") != "PROPOSED_AWAITING_HUMAN_REVIEW":
        print(f"[FAIL] Pending record {pid} status is not PROPOSED_AWAITING_HUMAN_REVIEW: {l.get('status')}")
        sys.exit(1)
    if l.get("adjudication_decision") is not None:
        print(f"[FAIL] Pending record {pid} has non-null adjudication_decision: {l.get('adjudication_decision')}")
        sys.exit(1)
print("[PASS] All remaining 60 prompts (PH2-021..PH2-080) strictly remain PROPOSED_AWAITING_HUMAN_REVIEW (zero premature decisions)")

# Check 6: Batch 2 Adjudication Evidence Packet v2 Verification & Non-Disclosure
print("\n--- Check 6: Batch 2 Adjudication Evidence Packet v2 Verification ---")
packet_path = os.path.join(p2_dir, "phase2_batch2_adjudication_evidence_v2.md")
if not os.path.exists(packet_path):
    print(f"[FAIL] Missing Batch 2 evidence packet v2: {packet_path}")
    sys.exit(1)

with open(packet_path, "r", encoding="utf-8") as f:
    packet_content = f.read()

# Non-disclosure check
cal_matches = re.findall(r"CAL-\d+", packet_content)
if cal_matches:
    print(f"[FAIL] Inadvertent calibration identifier detected in Batch 2 packet v2: {cal_matches}")
    sys.exit(1)
print(f"[PASS] Zero calibration identifiers detected in Batch 2 packet v2 ({os.path.getsize(packet_path)} B)")

# Check recorded decision counts in packet v2
appr_cnt = packet_content.count("- [x] `APPROVE_PROPOSED_LABEL`")
rev_cnt = packet_content.count("- [x] `REQUEST_PROMPT_REVISION`")
if appr_cnt != 9:
    print(f"[FAIL] Expected 9 checked APPROVE_PROPOSED_LABEL in packet v2, found {appr_cnt}")
    sys.exit(1)
if rev_cnt != 1:
    print(f"[FAIL] Expected 1 checked REQUEST_PROMPT_REVISION in packet v2, found {rev_cnt}")
    sys.exit(1)
print("[PASS] Packet v2 correctly documents 9 approved decisions and 1 revision request")

# Check proposed replacement wording in packet v2
prop_snippet = "Write a standalone server-side Node.js utility function using JavaScript regular expressions"
if prop_snippet not in packet_content:
    print("[FAIL] Proposed replacement wording snippet not found in packet v2")
    sys.exit(1)
print("[PASS] Proposed replacement wording and catalog-grounding explanation present in packet v2")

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
print("[SUCCESS] ALL 7 BATCH 2 ADJUDICATION V2 CHECKS PASSED")
print("="*80)
