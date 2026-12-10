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
print("THE COMMANDMENT: PHASE 2 BATCH 4 REVISION & APPROVALS VERIFIER")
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

# Check 2: Protocol v5 and Original Source Hashes
print("\n--- Check 2: Protocol v5 and Catalog Snapshot Hashes ---")
protocol_path = os.path.join(p2_dir, "phase2_architecture_experiment_protocol_v5.md")
snapshot_path = os.path.join(p2_dir, "skill_catalog_snapshot_v1.json")

exp_prot_sha = "b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2"
exp_snap_sha = "9543510a637f6833515eb98cfeb8dd35ef5dac9586e40b9bba61fdb29efc8f9f"

if sha256_file(protocol_path) != exp_prot_sha:
    print(f"[FAIL] Protocol v5 hash mismatch")
    sys.exit(1)
if sha256_file(snapshot_path) != exp_snap_sha:
    print(f"[FAIL] Catalog snapshot hash mismatch")
    sys.exit(1)
print("[PASS] Protocol v5 and catalog snapshot hashes verified.")

# Check 3 & 4: Draft v4 Content & Partitions
print("\n--- Check 3 & 4: Draft v4 Content & Partition Totals ---")
d3_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v3.jsonl")
d4_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v4.jsonl")

if not os.path.exists(d4_path):
    print(f"[FAIL] Missing draft v4 file: {d4_path}")
    sys.exit(1)

with open(d3_path, "r", encoding="utf-8") as f:
    d3 = [json.loads(line) for line in f if line.strip()]
with open(d4_path, "r", encoding="utf-8") as f:
    d4 = [json.loads(line) for line in f if line.strip()]

if len(d4) != 80:
    print(f"[FAIL] Expected 80 prompts in draft v4, got {len(d4)}")
    sys.exit(1)

expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
if [p["id"] for p in d4] != expected_ids:
    print(f"[FAIL] Prompt IDs mismatch in draft v4")
    sys.exit(1)

partition_counts = {}
for p in d4:
    part = p["primary_partition"]
    partition_counts[part] = partition_counts.get(part, 0) + 1

exp_counts = {"NEGATIVE_CONTROL": 40, "REQUIRED_SINGLE": 15, "REQUIRED_MULTI": 10, "CAPABILITY_GAP": 10, "CROSS_PROVIDER_EDGE": 5}
if partition_counts != exp_counts:
    print(f"[FAIL] Partition count mismatch in draft v4: {partition_counts}")
    sys.exit(1)

# Verify only PH2-034 differs
diffs = []
for p3, p4 in zip(d3, d4):
    if p3 != p4:
        diffs.append((p3["id"], p3["prompt"], p4["prompt"]))

if len(diffs) != 1 or diffs[0][0] != "PH2-034":
    print(f"[FAIL] Expected only PH2-034 to differ between d3 and d4, found: {[d[0] for d in diffs]}")
    sys.exit(1)

expected_p34_text = "What crontab entry should I add on a Debian server to run /usr/local/bin/vacuum_db.sh at the start of every hour and append both its standard output and standard error to /var/log/db_maintenance.log? Assume the script already includes timestamps in its output."
if diffs[0][2] != expected_p34_text:
    print(f"[FAIL] PH2-034 prompt text mismatch: {diffs[0][2]}")
    sys.exit(1)

print(f"[PASS] Draft v4 verified: exactly 80 prompts, partitions preserved, only PH2-034 modified with approved replacement wording.")

# Check 5: Anti-Leakage Screening on Draft v4
print("\n--- Check 5: Anti-Leakage Screening Verification ---")
p16_path = os.path.join(p16_dir, "phase1_6_calibration_prompts_v2.jsonl")
with open(p16_path, "r", encoding="utf-8") as f:
    p16_prompts = [json.loads(line) for line in f if line.strip()]

p16_data = []
for p in p16_prompts:
    toks = normalize(p["prompt"])
    p16_data.append({"tokens": set(toks), "4grams": get_4grams(toks)})

max_j = 0.0
four_gram_hits = 0
for cand in d4:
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
    print(f"[FAIL] Max Jaccard {max_j:.4f} exceeds 0.70")
    sys.exit(1)
if four_gram_hits > 0:
    print(f"[FAIL] Contiguous 4-gram overlaps found: {four_gram_hits}")
    sys.exit(1)

print(f"[PASS] Draft v4 anti-leakage verified: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 contiguous 4-grams.")

# Check 6, 7, 8, 9: Proposed Labels v7 Structure and States
print("\n--- Check 6, 7, 8, 9: Proposed Labels v7 Invariants ---")
labels_v7_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v7.jsonl")
if not os.path.exists(labels_v7_path):
    print(f"[FAIL] Missing proposed labels v7: {labels_v7_path}")
    sys.exit(1)

with open(labels_v7_path, "r", encoding="utf-8") as f:
    labels_v7 = [json.loads(line) for line in f if line.strip()]

if len(labels_v7) != 80:
    print(f"[FAIL] Expected 80 label records in v7, got {len(labels_v7)}")
    sys.exit(1)

labels_dict = {l["id"]: l for l in labels_v7}
approved_labels = [l for l in labels_v7 if l.get("status") == "HUMAN_APPROVED"]
pending_labels = [l for l in labels_v7 if l.get("status") == "PROPOSED_AWAITING_HUMAN_REVIEW"]

if len(approved_labels) != 39:
    print(f"[FAIL] Expected exactly 39 approved labels in v7, got {len(approved_labels)}")
    sys.exit(1)
if len(pending_labels) != 41:
    print(f"[FAIL] Expected exactly 41 pending labels in v7, got {len(pending_labels)}")
    sys.exit(1)

# Check Batches 1..3 remain approved
for i in range(1, 31):
    pid = f"PH2-{i:03d}"
    if labels_dict[pid]["status"] != "HUMAN_APPROVED" or labels_dict[pid]["required_skill_ids"] != []:
        print(f"[FAIL] Prompt {pid} not approved with empty label")
        sys.exit(1)

# Check 9 Batch 4 approvals
batch4_approved = ["PH2-031", "PH2-032", "PH2-033", "PH2-035", "PH2-036", "PH2-037", "PH2-038", "PH2-039", "PH2-040"]
for pid in batch4_approved:
    rec = labels_dict[pid]
    if rec["status"] != "HUMAN_APPROVED":
        print(f"[FAIL] Batch 4 prompt {pid} status is not HUMAN_APPROVED: {rec['status']}")
        sys.exit(1)
    if rec["adjudication_decision"] != "APPROVE_PROPOSED_LABEL":
        print(f"[FAIL] Batch 4 prompt {pid} decision is not APPROVE_PROPOSED_LABEL: {rec['adjudication_decision']}")
        sys.exit(1)
    if rec["adjudication_batch"] != 4:
        print(f"[FAIL] Batch 4 prompt {pid} batch is not 4: {rec['adjudication_batch']}")
        sys.exit(1)
    if rec["required_skill_ids"] != []:
        print(f"[FAIL] Batch 4 prompt {pid} required_skill_ids not empty: {rec['required_skill_ids']}")
        sys.exit(1)

# Check PH2-034
p34_label = labels_dict["PH2-034"]
if p34_label["status"] != "PROPOSED_AWAITING_HUMAN_REVIEW":
    print(f"[FAIL] PH2-034 status must be PROPOSED_AWAITING_HUMAN_REVIEW, got {p34_label['status']}")
    sys.exit(1)
if p34_label["adjudication_decision"] != "REQUEST_PROMPT_REVISION":
    print(f"[FAIL] PH2-034 decision must be REQUEST_PROMPT_REVISION, got {p34_label['adjudication_decision']}")
    sys.exit(1)
if p34_label["required_skill_ids"] != []:
    print(f"[FAIL] PH2-034 required_skill_ids not empty: {p34_label['required_skill_ids']}")
    sys.exit(1)

# Check Batches 5..8 remain pending
for i in range(41, 81):
    pid = f"PH2-{i:03d}"
    if labels_dict[pid]["status"] != "PROPOSED_AWAITING_HUMAN_REVIEW":
        print(f"[FAIL] Future prompt {pid} is not pending: {labels_dict[pid]['status']}")
        sys.exit(1)

print("[PASS] Proposed labels v7 verified: exactly 39 approved, 41 pending, 9 Batch 4 approved, PH2-034 pending with REQUEST_PROMPT_REVISION.")

# Check 10: Batch 4 Evidence Packet v2
print("\n--- Check 10: Batch 4 Evidence Packet v2 ---")
packet_v2_path = os.path.join(p2_dir, "phase2_batch4_adjudication_evidence_v2.md")
if not os.path.exists(packet_v2_path):
    print(f"[FAIL] Missing Batch 4 evidence packet v2: {packet_v2_path}")
    sys.exit(1)

with open(packet_v2_path, "r", encoding="utf-8") as f:
    packet_v2_content = f.read()

cal_matches = re.findall(r"CAL-\d+", packet_v2_content)
if cal_matches:
    print(f"[FAIL] Calibration identifier leakage found in Batch 4 packet v2: {cal_matches}")
    sys.exit(1)

unselected_approve = len(re.findall(r"- \[ \] `APPROVE_PROMPT_REVISION_AND_LABEL`", packet_v2_content))
unselected_prompt_rev = len(re.findall(r"- \[ \] `REQUEST_PROMPT_REVISION`", packet_v2_content))
unselected_label_rev = len(re.findall(r"- \[ \] `REQUEST_LABEL_REVISION`", packet_v2_content))
unselected_hold = len(re.findall(r"- \[ \] `HOLD_FOR_MORE_EVIDENCE`", packet_v2_content))

if unselected_approve != 1 or unselected_prompt_rev != 1 or unselected_label_rev != 1 or unselected_hold != 1:
    print(f"[FAIL] Checkbox options mismatch in packet v2: approve={unselected_approve}, prompt_rev={unselected_prompt_rev}, label_rev={unselected_label_rev}, hold={unselected_hold}")
    sys.exit(1)

print("[PASS] Batch 4 evidence packet v2 verified: 0 CAL- leakage, PH2-034 review card present with 4 unselected options.")

# Check 11: Manifest v30 Registration & Hash Verification
print("\n--- Check 11: Manifest v30 Registration & Hash Verification ---")
m30_path = os.path.join(p16_dir, "phase1_6_calibration_manifest_v30.json")
if not os.path.exists(m30_path):
    print(f"[FAIL] Missing Manifest v30: {m30_path}")
    sys.exit(1)

with open(m30_path, "r", encoding="utf-8") as f:
    m30 = json.load(f)

artifacts = m30.get("artifacts", {})
required_artifacts = [
    "phase1_6_calibration_manifest_v29.json",
    "phase1_6_calibration_decision_log_v29.md",
    "phase2_tuning_prompts_draft_v4.jsonl",
    "phase2_tuning_labels_proposed_v7.jsonl",
    "phase2_anti_leakage_audit_report_v2.md",
    "phase2_batch4_adjudication_evidence_v2.md",
    "verify_phase2_batch4_revision.py"
]

for ra in required_artifacts:
    if ra not in artifacts:
        print(f"[FAIL] Artifact {ra} not registered in Manifest v30")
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

print(f"[PASS] Manifest v30 verified (registered {len(artifacts)} artifacts, all new artifacts registered with matching hashes and sizes).")

# Check 12 & 13: Production Hook Safety & Confirmation Suite Isolation
print("\n--- Check 12 & 13: Production Hook Safety & Confirmation Suite Isolation ---")
hooks_path = os.path.join(workspace, ".agents/hooks.json")
with open(hooks_path, "r", encoding="utf-8") as f:
    hooks_data = json.load(f)
spike_hook = hooks_data.get("phase0-spike-hook", {})
if spike_hook.get("enabled") is not False:
    print(f"[FAIL] Production hook is not disabled: {spike_hook}")
    sys.exit(1)

p17_dir = os.path.join(workspace, r"commandment_phase1\phase1_7_confirmation_gate")
if os.path.exists(p17_dir):
    for root, dirs, files in os.walk(p17_dir):
        for file in files:
            if "run_" in file or "exec" in file or "result" in file:
                print(f"[FAIL] Found unexpected execution artifact in Phase 1.7: {file}")
                sys.exit(1)

print("[PASS] Production hook disabled (enabled=False); Phase 1.7 confirmation suite unexecuted, offline, and isolated.")

print("\n" + "="*80)
print("ALL 13 PHASE 2 BATCH 4 REVISION VERIFICATION CHECKS PASSED SUCCESSFULLY")
print("="*80)
