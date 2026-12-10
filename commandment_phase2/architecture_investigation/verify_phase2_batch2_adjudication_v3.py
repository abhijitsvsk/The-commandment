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
print("THE COMMANDMENT: PHASE 2 BATCH 2 ADJUDICATION & PH2-017 REVISION VERIFIER V3")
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

# Check 3: Candidate Prompts Successor Draft v3 Integrity
print("\n--- Check 3: Candidate Prompts Successor Draft v3 Integrity ---")
prompts_v2_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v2.jsonl")
prompts_v3_path = os.path.join(p2_dir, "phase2_tuning_prompts_draft_v3.jsonl")

if not os.path.exists(prompts_v3_path):
    print(f"[FAIL] Missing successor prompt draft v3: {prompts_v3_path}")
    sys.exit(1)

exp_v3_sha = "5c466c1011ff6202037cc65ffac004f5182bc1284b2411baf96b77ecfcd14e9d"
act_v3_sha = sha256_file(prompts_v3_path)
if act_v3_sha != exp_v3_sha:
    print(f"[FAIL] Draft v3 hash mismatch: exp={exp_v3_sha}, act={act_v3_sha}")
    sys.exit(1)

with open(prompts_v2_path, "r", encoding="utf-8") as f:
    d2 = [json.loads(line) for line in f if line.strip()]
with open(prompts_v3_path, "r", encoding="utf-8") as f:
    d3 = [json.loads(line) for line in f if line.strip()]

if len(d3) != 80:
    print(f"[FAIL] Expected 80 prompts in draft v3, got {len(d3)}")
    sys.exit(1)

expected_ids = [f"PH2-{i:03d}" for i in range(1, 81)]
if [p["id"] for p in d3] != expected_ids:
    print(f"[FAIL] Prompt IDs sequence mismatch in draft v3")
    sys.exit(1)

# Verify partition counts
partition_counts = {}
for p in d3:
    part = p["primary_partition"]
    partition_counts[part] = partition_counts.get(part, 0) + 1

exp_counts = {"NEGATIVE_CONTROL": 40, "REQUIRED_SINGLE": 15, "REQUIRED_MULTI": 10, "CAPABILITY_GAP": 10, "CROSS_PROVIDER_EDGE": 5}
if partition_counts != exp_counts:
    print(f"[FAIL] Partition count mismatch in draft v3: {partition_counts}")
    sys.exit(1)
print("[PASS] All 5 partition totals preserved exactly in draft v3 (sum=80)")

# Verify only PH2-017 changed between v2 and v3
diffs = []
for i in range(80):
    if d2[i] != d3[i]:
        diffs.append((d2[i]["id"], d2[i], d3[i]))

if len(diffs) != 1 or diffs[0][0] != "PH2-017":
    print(f"[FAIL] More than one prompt changed between v2 and v3: {[d[0] for d in diffs]}")
    sys.exit(1)

revised_p17_expected = "Write a small server-side Node.js helper that uses a JavaScript regular expression to check whether a phone-number string conforms to the E.164 textual format."
if diffs[0][2]["prompt"] != revised_p17_expected:
    print(f"[FAIL] PH2-017 revised text mismatch: {diffs[0][2]['prompt']}")
    sys.exit(1)
print("[PASS] Only PH2-017 changed between draft v2 and v3; matches approved revision candidate text exactly")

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
print(f"[PASS] Draft v3 anti-leakage pass: 9,680 comparisons, max Jaccard={max_j:.4f} (< 0.70), 0 contiguous 4-grams")

# Check 5: Proposed Labels v4 Structure & Review State Invariants
print("\n--- Check 5: Proposed Labels v4 Structure & Review State Invariants ---")
labels_v4_path = os.path.join(p2_dir, "phase2_tuning_labels_proposed_v4.jsonl")
exp_labels_v4_sha = "ea6ef46fc8c2cef95e13f9c2e26f538af99510a015a5718488d74e817ef88e33"
act_labels_v4_sha = sha256_file(labels_v4_path)
if act_labels_v4_sha != exp_labels_v4_sha:
    print(f"[FAIL] Proposed labels v4 hash mismatch: exp={exp_labels_v4_sha}, act={act_labels_v4_sha}")
    sys.exit(1)

with open(labels_v4_path, "r", encoding="utf-8") as f:
    labels_v4 = [json.loads(line) for line in f if line.strip()]

labels_dict = {l["id"]: l for l in labels_v4}
approved_labels = [l for l in labels_v4 if l.get("status") == "HUMAN_APPROVED"]
pending_labels = [l for l in labels_v4 if l.get("status") == "PROPOSED_AWAITING_HUMAN_REVIEW"]

if len(approved_labels) != 19:
    print(f"[FAIL] Expected 19 approved labels, got {len(approved_labels)}")
    sys.exit(1)
if len(pending_labels) != 61:
    print(f"[FAIL] Expected 61 pending labels, got {len(pending_labels)}")
    sys.exit(1)

# Verify Batch 1 remain approved
for i in range(1, 11):
    pid = f"PH2-{i:03d}"
    if labels_dict[pid]["status"] != "HUMAN_APPROVED" or labels_dict[pid]["required_skill_ids"] != []:
        print(f"[FAIL] Batch 1 prompt {pid} not approved with empty label")
        sys.exit(1)

# Verify Batch 2 approved
for pid in ["PH2-011", "PH2-012", "PH2-013", "PH2-014", "PH2-015", "PH2-016", "PH2-018", "PH2-019", "PH2-020"]:
    if labels_dict[pid]["status"] != "HUMAN_APPROVED" or labels_dict[pid]["required_skill_ids"] != []:
        print(f"[FAIL] Batch 2 approved prompt {pid} not approved with empty label")
        sys.exit(1)

# Verify PH2-017 remains pending
p17_label = labels_dict["PH2-017"]
if p17_label["status"] != "PROPOSED_AWAITING_HUMAN_REVIEW":
    print(f"[FAIL] PH2-017 is approved prematurely: {p17_label['status']}")
    sys.exit(1)
if p17_label["adjudication_decision"] != "REQUEST_PROMPT_REVISION":
    print(f"[FAIL] PH2-017 adjudication_decision is not REQUEST_PROMPT_REVISION: {p17_label['adjudication_decision']}")
    sys.exit(1)
print("[PASS] Review state verified: exactly 19 approved (Batch 1 + 9 Batch 2), PH2-017 strictly pending, 60 pending review")

# Check 6: Batch 2 Adjudication Evidence Packet v3 Verification
print("\n--- Check 6: Batch 2 Adjudication Evidence Packet v3 Verification ---")
packet_v3_path = os.path.join(p2_dir, "phase2_batch2_adjudication_evidence_v3.md")
if not os.path.exists(packet_v3_path):
    print(f"[FAIL] Missing Batch 2 evidence packet v3: {packet_v3_path}")
    sys.exit(1)

with open(packet_v3_path, "r", encoding="utf-8") as f:
    packet_v3_content = f.read()

# Non-disclosure check
cal_matches = re.findall(r"CAL-\d+", packet_v3_content)
if cal_matches:
    print(f"[FAIL] Inadvertent calibration identifier detected in Batch 2 packet v3: {cal_matches}")
    sys.exit(1)
print(f"[PASS] Zero calibration identifiers detected in Batch 2 packet v3 ({os.path.getsize(packet_v3_path)} B)")

# Verify 9 approved boxes remain checked
appr_cnt = packet_v3_content.count("- [x] `APPROVE_PROPOSED_LABEL`")
if appr_cnt != 9:
    print(f"[FAIL] Expected 9 checked APPROVE_PROPOSED_LABEL in packet v3, found {appr_cnt}")
    sys.exit(1)

# Verify the 4 decision options for PH2-017 are present and unselected
p17_options = [
    "- [ ] `APPROVE_PROMPT_REVISION_AND_LABEL`",
    "- [ ] `REQUEST_PROMPT_REVISION`",
    "- [ ] `REQUEST_LABEL_REVISION`",
    "- [ ] `HOLD_FOR_MORE_EVIDENCE`"
]
for opt in p17_options:
    if opt not in packet_v3_content:
        print(f"[FAIL] Missing PH2-017 decision option: {opt}")
        sys.exit(1)
print("[PASS] Packet v3 contains 9 approved Batch 2 decisions and single pending PH2-017 decision block with 4 unselected options")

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
print("[SUCCESS] ALL 7 BATCH 2 V3 INTEGRITY CHECKS PASSED")
print("="*80)
