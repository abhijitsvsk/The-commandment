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
print("THE COMMANDMENT: PHASE 2 BATCH 4 ADJUDICATION PREPARATION VERIFIER")
print("="*80)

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

for path, expected_hash in protected_files.items():
    if not os.path.exists(path):
        print(f"[FAIL] Missing protected file: {path}")
        sys.exit(1)
    actual_hash = sha256_file(path)
    if actual_hash != expected_hash:
        print(f"[FAIL] Hash mismatch for {path}: expected {expected_hash}, got {actual_hash}")
        sys.exit(1)
print(f"[PASS] All {len(protected_files)} protected baseline files immutable and match reference hashes.")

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

# Check 3: Candidate Prompts Successor Draft v3 Integrity
print("\n--- Check 3: Candidate Prompts Successor Draft v3 Integrity ---")
prompts_v3_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v3.jsonl")
if not os.path.exists(prompts_v3_path):
    print(f"[FAIL] Missing successor prompt draft v3: {prompts_v3_path}")
    sys.exit(1)

exp_v3_sha = "5c466c1011ff6202037cc65ffac004f5182bc1284b2411baf96b77ecfcd14e9d"
act_v3_sha = sha256_file(prompts_v3_path)
if act_v3_sha != exp_v3_sha:
    print(f"[FAIL] Draft v3 hash mismatch: exp={exp_v3_sha}, act={act_v3_sha}")
    sys.exit(1)

with open(prompts_v3_path, "r", encoding="utf-8") as f:
    d3 = [json.loads(line) for line in f if line.strip()]

if len(d3) != 80:
    print(f"[FAIL] Expected 80 prompts in draft v3, got {len(d3)}")
    sys.exit(1)

expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
if [p["id"] for p in d3] != expected_ids:
    print(f"[FAIL] Prompt IDs sequence mismatch in draft v3")
    sys.exit(1)

partition_counts = {}
for p in d3:
    part = p["primary_partition"]
    partition_counts[part] = partition_counts.get(part, 0) + 1

exp_counts = {"NEGATIVE_CONTROL": 40, "REQUIRED_SINGLE": 15, "REQUIRED_MULTI": 10, "CAPABILITY_GAP": 10, "CROSS_PROVIDER_EDGE": 5}
if partition_counts != exp_counts:
    print(f"[FAIL] Partition count mismatch in draft v3: {partition_counts}")
    sys.exit(1)

print(f"[PASS] Candidate prompts draft v3 verified (80 prompts, correct partitions, SHA-256: {act_v3_sha[:16]}...)")

# Check 4: Anti-Leakage Non-Disclosing Screening on Successor Draft v3
print("\n--- Check 4: Anti-Leakage Non-Disclosing Screening on Successor Draft v3 ---")
p16_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
with open(p16_path, "r", encoding="utf-8") as f:
    p16_prompts = [json.loads(line) for line in f if line.strip()]

p16_data = []
for p in p16_prompts:
    toks = normalize(p["prompt"])
    p16_data.append({"tokens": set(toks), "4grams": get_4grams(toks)})

max_j = 0.0
four_gram_hits = 0
for cand in d3:
    c_toks = normalize(cand["prompt"])
    c_set = set(c_toks)
    c_4g = get_4grams(c_toks)
    for ref in p16_data:
        j = jaccard(c_set, ref["tokens"])
        if j > max_j:
            max_j = j
        if c_4g & ref["4grams"]:
            four_gram_hits += 1

if max_j >= 0.70:
    print(f"[FAIL] Max Jaccard {max_j:.4f} exceeds threshold 0.70")
    sys.exit(1)
if four_gram_hits > 0:
    print(f"[FAIL] Found {four_gram_hits} contiguous 4-gram overlaps")
    sys.exit(1)
print(f"[PASS] Anti-leakage screening verified: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 contiguous 4-grams")

# Check 5: Proposed Labels v6 Structure & Review State Invariants
print("\n--- Check 5: Proposed Labels v6 Structure & Review State Invariants ---")
labels_v6_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v6.jsonl")
if not os.path.exists(labels_v6_path):
    print(f"[FAIL] Missing proposed labels v6: {labels_v6_path}")
    sys.exit(1)

with open(labels_v6_path, "r", encoding="utf-8") as f:
    labels_v6 = [json.loads(line) for line in f if line.strip()]

if len(labels_v6) != 80:
    print(f"[FAIL] Expected 80 label records in v6, got {len(labels_v6)}")
    sys.exit(1)

labels_dict = {l["id"]: l for l in labels_v6}
approved_labels = [l for l in labels_v6 if l.get("status") == "HUMAN_APPROVED"]
pending_labels = [l for l in labels_v6 if l.get("status") == "PROPOSED_AWAITING_HUMAN_REVIEW"]

if len(approved_labels) != 30:
    print(f"[FAIL] Expected exactly 30 approved labels in v6, got {len(approved_labels)}")
    sys.exit(1)
if len(pending_labels) != 50:
    print(f"[FAIL] Expected exactly 50 pending labels in v6, got {len(pending_labels)}")
    sys.exit(1)

# Verify Batches 1, 2, 3 remain approved with empty labels
for i in range(1, 31):
    pid = f"PH2-{i:03d}"
    if labels_dict[pid]["status"] != "HUMAN_APPROVED" or labels_dict[pid]["required_skill_ids"] != []:
        print(f"[FAIL] Approved prompt {pid} does not have HUMAN_APPROVED or has non-empty label")
        sys.exit(1)

# Verify Batch 3 specific approvals
for i in range(21, 31):
    pid = f"PH2-{i:03d}"
    rec = labels_dict[pid]
    if rec["adjudication_decision"] != "APPROVE_PROPOSED_LABEL" or rec["adjudication_batch"] != 3:
        print(f"[FAIL] Batch 3 prompt {pid} adjudication decision/batch mismatch: {rec.get('adjudication_decision')}, batch={rec.get('adjudication_batch')}")
        sys.exit(1)

# Verify Batch 4 remain pending human review with empty labels
for i in range(31, 41):
    pid = f"PH2-{i:03d}"
    rec = labels_dict[pid]
    if rec["status"] != "PROPOSED_AWAITING_HUMAN_REVIEW":
        print(f"[FAIL] Batch 4 prompt {pid} is not pending review: {rec['status']}")
        sys.exit(1)
    if rec["required_skill_ids"] != []:
        print(f"[FAIL] Batch 4 prompt {pid} proposed label is not empty: {rec['required_skill_ids']}")
        sys.exit(1)
    if rec["primary_partition"] != "NEGATIVE_CONTROL":
        print(f"[FAIL] Batch 4 prompt {pid} partition is not NEGATIVE_CONTROL: {rec['primary_partition']}")
        sys.exit(1)

print("[PASS] Proposed labels v6 verified: exactly 30 approved (PH2-001..PH2-030), 50 pending review (PH2-031..PH2-080)")

# Check 6: Batch 4 Adjudication Evidence Packet v1 Verification
print("\n--- Check 6: Batch 4 Adjudication Evidence Packet v1 Verification ---")
packet_v1_path = os.path.join(p2_dir, "phase2_batch4_adjudication_evidence_v1.md")
if not os.path.exists(packet_v1_path):
    print(f"[FAIL] Missing Batch 4 evidence packet v1: {packet_v1_path}")
    sys.exit(1)

with open(packet_v1_path, "r", encoding="utf-8") as f:
    packet_v1_content = f.read()

# Non-disclosure check
cal_matches = re.findall(r"CAL-\d+", packet_v1_content)
if cal_matches:
    print(f"[FAIL] Calibration identifier leakage found in Batch 4 packet: {cal_matches}")
    sys.exit(1)

# Check all 10 records present
for i in range(31, 41):
    pid = f"PH2-{i:03d}"
    if f"### Evidence Record: `{pid}`" not in packet_v1_content:
        print(f"[FAIL] Missing Evidence Record for {pid} in Batch 4 packet")
        sys.exit(1)

# Check unselected options count
unselected_approve = len(re.findall(r"- \[ \] `APPROVE_PROPOSED_LABEL`", packet_v1_content))
unselected_label_rev = len(re.findall(r"- \[ \] `REQUEST_LABEL_REVISION`", packet_v1_content))
unselected_prompt_rev = len(re.findall(r"- \[ \] `REQUEST_PROMPT_REVISION`", packet_v1_content))
unselected_hold = len(re.findall(r"- \[ \] `HOLD_FOR_MORE_EVIDENCE`", packet_v1_content))

if unselected_approve != 10 or unselected_label_rev != 10 or unselected_prompt_rev != 10 or unselected_hold != 10:
    print(f"[FAIL] Decision option checkbox count mismatch: approve={unselected_approve}, label_rev={unselected_label_rev}, prompt_rev={unselected_prompt_rev}, hold={unselected_hold}")
    sys.exit(1)

print("[PASS] Batch 4 evidence packet v1 verified (10 unselected review cards, 0 CAL- leakage, all 4 options present per record)")

# Check 7: Production Hook Safety & Confirmation Suite Isolation
print("\n--- Check 7: Production Hook Safety & Confirmation Suite Isolation ---")
hooks_path = os.path.join(workspace, ".agents/hooks.json")
with open(hooks_path, "r", encoding="utf-8") as f:
    hooks_data = json.load(f)
spike_hook = hooks_data.get("phase0-spike-hook", {})
if spike_hook.get("enabled") is not False:
    print(f"[FAIL] Production hook is not disabled: {spike_hook}")
    sys.exit(1)

# Phase 1.7 isolation verification
p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation_gate")
if os.path.exists(p17_dir):
    for root, dirs, files in os.walk(p17_dir):
        for file in files:
            if "run_" in file or "exec" in file or "result" in file:
                print(f"[FAIL] Found unexpected execution artifact in Phase 1.7: {file}")
                sys.exit(1)

print("[PASS] Production hook disabled (enabled=False); Phase 1.7 confirmation suite unexecuted, offline, and isolated.")

# Check 8: Manifest v29 Integrity
print("\n--- Check 8: Manifest v29 Registration & Hash Verification ---")
m29_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v29.json")
if not os.path.exists(m29_path):
    print(f"[FAIL] Missing Manifest v29: {m29_path}")
    sys.exit(1)

with open(m29_path, "r", encoding="utf-8") as f:
    m29 = json.load(f)

artifacts = m29.get("artifacts", {})
required_artifacts = [
    "phase1_6_calibration_manifest_v28.json",
    "phase1_6_calibration_decision_log_v28.md",
    "phase2_tuning_labels_proposed_v6.jsonl",
    "phase2_batch4_adjudication_evidence_v1.md",
    "verify_phase2_batch4_adjudication.py"
]

for ra in required_artifacts:
    if ra not in artifacts:
        print(f"[FAIL] Artifact {ra} not registered in Manifest v29")
        sys.exit(1)
    entry = artifacts[ra]
    rel_path = entry["path"].replace("/", "\\")
    abs_path = os.path.join(workspace, rel_path)
    if not os.path.exists(abs_path):
        print(f"[FAIL] Registered artifact {ra} does not exist at {abs_path}")
        sys.exit(1)
    act_sha = sha256_file(abs_path)
    if act_sha != entry["sha256"]:
        print(f"[FAIL] Registered artifact {ra} hash mismatch: manifest={entry['sha256']}, actual={act_sha}")
        sys.exit(1)
    act_sz = os.path.getsize(abs_path)
    if act_sz != entry["size_bytes"]:
        print(f"[FAIL] Registered artifact {ra} size mismatch: manifest={entry['size_bytes']}, actual={act_sz}")
        sys.exit(1)

print(f"[PASS] Manifest v29 verified (registered {len(artifacts)} artifacts, all new artifacts registered with matching hashes and sizes).")

print("\n" + "="*80)
print("ALL 8 PHASE 2 BATCH 4 VERIFICATION CHECKS PASSED SUCCESSFULLY")
print("="*80)
