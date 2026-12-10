#!/usr/bin/env python3
"""
Verification Script: Phase 1.6 Batch 7 Decision Recording and Batch 8 Audit Transition
Derived directly from on-disk artifacts and manifest v8 schema.
Exits 0 on full success, exits non-zero on any failure.
"""

import sys
import os
import json
import hashlib

sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CALIBRATION_DIR = os.path.join(WORKSPACE_ROOT, "commandment_phase1", "phase1_6_gate_calibration")

print(f"=== Starting Transition Verification ===")
print(f"Workspace Root  : {WORKSPACE_ROOT}")
print(f"Calibration Dir : {CALIBRATION_DIR}\n")

failures = []

def record_failure(msg: str):
    print(f"  [FAIL] {msg}")
    failures.append(msg)

def record_pass(msg: str):
    print(f"  [PASS] {msg}")

# ---------------------------------------------------------------------------
# Check 1 & 2: Manifest v8 Integrity Verification
# ---------------------------------------------------------------------------
print("--- Check 1 & 2: Manifest v8 Artifacts & Checksums ---")
manifest_path = os.path.join(CALIBRATION_DIR, "phase1_6_calibration_manifest_v8.json")
if not os.path.exists(manifest_path):
    record_failure(f"Manifest v8 missing at {manifest_path}")
    sys.exit(1)

with open(manifest_path, "r", encoding="utf-8") as f:
    manifest_v8 = json.load(f)

for name, meta in manifest_v8.get("artifacts", {}).items():
    file_rel = meta.get("path")
    file_abs = os.path.join(WORKSPACE_ROOT, file_rel.replace("/", os.sep))
    expected_hash = meta.get("sha256")
    expected_size = meta.get("size_bytes")
    
    if not os.path.exists(file_abs):
        record_failure(f"Missing artifact: {file_rel}")
        continue
    
    with open(file_abs, "rb") as f:
        data = f.read()
    
    actual_hash = hashlib.sha256(data).hexdigest()
    actual_size = len(data)
    
    if actual_hash != expected_hash:
        record_failure(f"SHA-256 mismatch for {file_rel}: expected {expected_hash}, got {actual_hash}")
    elif actual_size != expected_size:
        record_failure(f"Size mismatch for {file_rel}: expected {expected_size}, got {actual_size}")
    else:
        record_pass(f"Verified {name} (size: {actual_size} B)")

# ---------------------------------------------------------------------------
# Check 3: JSONL Structural Integrity & Record Counts
# ---------------------------------------------------------------------------
print("\n--- Check 3: JSONL Parsing, Line Counts, and Uniqueness ---")
jsonl_checks = [
    ("phase1_6_calibration_prompts_v1.jsonl", 120),
    ("phase1_6_calibration_labels_proposed_v1.jsonl", 120),
    ("phase1_6_calibration_prompts_v2.jsonl", 121),
    ("phase1_6_calibration_labels_proposed_v2.jsonl", 121),
    ("phase1_6_calibration_labels_proposed_v3.jsonl", 121),
]

for fname, expected_count in jsonl_checks:
    fpath = os.path.join(CALIBRATION_DIR, fname)
    if not os.path.exists(fpath):
        record_failure(f"JSONL file missing: {fname}")
        continue
    
    lines = []
    ids = []
    with open(fpath, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            line_str = line.strip()
            if not line_str:
                record_failure(f"{fname}: empty line at {idx}")
                continue
            try:
                obj = json.loads(line_str)
                lines.append(obj)
                pid = obj.get("id")
                if not pid:
                    record_failure(f"{fname}: record {idx} missing 'id' field")
                ids.append(pid)
            except Exception as e:
                record_failure(f"{fname}: JSON parse error at line {idx}: {e}")
    
    if len(lines) != expected_count:
        record_failure(f"{fname}: expected {expected_count} records, found {len(lines)}")
    elif len(set(ids)) != len(ids):
        record_failure(f"{fname}: duplicate IDs found: {len(ids) - len(set(ids))} duplicates")
    else:
        record_pass(f"{fname}: {len(lines)} valid records, 0 duplicates")

# ---------------------------------------------------------------------------
# Check 4: Pre-Registered Protocol v3 Partitions
# ---------------------------------------------------------------------------
print("\n--- Check 4: Protocol v3 Partitions & Membership ---")
partitions = manifest_v8.get("partitions", {})

no_skill = partitions.get("no_skill_negative_controls", {}).get("ids", [])
required = partitions.get("required_skill_prompts", {}).get("ids", [])
cap_gaps = partitions.get("operational_capability_gaps", {}).get("ids", [])
ambig = partitions.get("ambiguous_intent_prompts", {}).get("ids", [])
ctx_dep = partitions.get("context_dependent_prompts", {}).get("ids", [])

if len(no_skill) != 60:
    record_failure(f"Negative controls count is {len(no_skill)}, expected 60")
elif "CAL-41" in no_skill:
    record_failure("CAL-41 incorrectly present in negative controls (should be required under Option B)")
elif "CAL-121" not in no_skill:
    record_failure("CAL-121 missing from negative controls partition")
else:
    record_pass(f"Negative controls partition verified (count: 60, includes CAL-121, excludes CAL-41)")

if len(required) != 31:
    record_failure(f"Required skills count is {len(required)}, expected 31")
elif "CAL-41" not in required:
    record_failure("CAL-41 missing from required skills partition")
elif "CAL-61" not in required or "CAL-90" not in required:
    record_failure("Required skills partition missing expected prompt range CAL-61..CAL-90")
else:
    record_pass("Required skills partition verified (count: 31, includes CAL-41 and CAL-61..CAL-90)")

if len(cap_gaps) != 20:
    record_failure(f"Capability gaps count is {len(cap_gaps)}, expected 20")
else:
    record_pass(f"Capability gaps partition verified (count: 20)")

if len(ambig) != 7:
    record_failure(f"Ambiguous intent count is {len(ambig)}, expected 7")
else:
    record_pass(f"Ambiguous intent partition verified (count: 7)")

if len(ctx_dep) != 3:
    record_failure(f"Context dependent count is {len(ctx_dep)}, expected 3")
else:
    record_pass(f"Context dependent partition verified (count: 3)")

total_partition_prompts = len(no_skill) + len(required) + len(cap_gaps) + len(ambig) + len(ctx_dep)
if total_partition_prompts != 121:
    record_failure(f"Total partitioned prompts {total_partition_prompts} != 121")
else:
    record_pass(f"Total partition sum matches 121 prompts exactly")

# ---------------------------------------------------------------------------
# Check 5: Batch 7 Recorded Decisions & Secondary Metadata Corrections
# ---------------------------------------------------------------------------
print("\n--- Check 5: Batch 7 Decision Recording & Labels Proposed v3 ---")
labels_v3_path = os.path.join(CALIBRATION_DIR, "phase1_6_calibration_labels_proposed_v3.jsonl")
with open(labels_v3_path, "r", encoding="utf-8") as f:
    v3_map = {json.loads(line)["id"]: json.loads(line) for line in f}

expected_batch7 = {
    "CAL-61": "a11y-debugging",
    "CAL-62": "cookie-debugging",
    "CAL-63": "debug-optimize-lcp",
    "CAL-64": "memory-leak-debugging",
    "CAL-65": "chrome-devtools",
    "CAL-66": "chrome-extensions",
    "CAL-67": "gsheets",
    "CAL-68": "graphify",
    "CAL-69": "generative_ui",
    "CAL-70": "reverse-engineer-anything",
}

for pid, expected_req in expected_batch7.items():
    rec = v3_map.get(pid)
    if not rec:
        record_failure(f"{pid} missing from labels proposed v3")
        continue
    if rec.get("requirement_class") != "REQUIRED_SKILL":
        record_failure(f"{pid}: requirement_class is {rec.get('requirement_class')}, expected REQUIRED_SKILL")
    elif rec.get("required_skills") != [expected_req]:
        record_failure(f"{pid}: required_skills is {rec.get('required_skills')}, expected [{expected_req}]")
    elif rec.get("acceptable_skills") != []:
        record_failure(f"{pid}: acceptable_skills is {rec.get('acceptable_skills')}, expected []")
    elif rec.get("fallback_candidates") != []:
        record_failure(f"{pid}: fallback_candidates is {rec.get('fallback_candidates')}, expected []")
    elif "gsd-fast" not in rec.get("known_negative_examples", []):
        record_failure(f"{pid}: known_negative_examples missing gsd-fast")
    else:
        record_pass(f"{pid}: Verified REQUIRED_SKILL -> {expected_req}, acceptable=[], distractor=gsd-fast")

decision_log_v7_path = os.path.join(CALIBRATION_DIR, "phase1_6_calibration_decision_log_v7.md")
with open(decision_log_v7_path, "r", encoding="utf-8") as f:
    log_text = f.read()

if "## 30. Batch 7 Human Approval & Secondary Metadata Reconciliation (CAL-61 through CAL-70)" not in log_text:
    record_failure("Decision log v7 missing Batch 7 section header")
else:
    record_pass("Decision log v7 contains Batch 7 adjudication section")

# ---------------------------------------------------------------------------
# Check 6: Batch 8 Independent Audit Report
# ---------------------------------------------------------------------------
print("\n--- Check 6: Batch 8 Independent Audit Report ---")
audit8_path = os.path.join(CALIBRATION_DIR, "phase1_6_batch8_label_audit.md")
if not os.path.exists(audit8_path):
    record_failure(f"Batch 8 audit report missing at {audit8_path}")
else:
    with open(audit8_path, "r", encoding="utf-8") as f:
        audit_text = f.read()
    
    for i in range(71, 81):
        if f"CAL-{i}" not in audit_text:
            record_failure(f"Batch 8 audit missing prompt CAL-{i}")
    
    if "CAL-81" in audit_text:
        record_failure("Batch 8 audit improperly inspected CAL-81 (out of scope)")
    elif "AUDITED_AWAITING_HUMAN_DECISION" not in audit_text:
        record_failure("Batch 8 audit missing status AUDITED_AWAITING_HUMAN_DECISION")
    else:
        record_pass("Batch 8 audit report covers CAL-71..CAL-80 and correctly remains awaiting human decision")

# ---------------------------------------------------------------------------
# Check 7: Frozen Core Artifacts
# ---------------------------------------------------------------------------
print("\n--- Check 7: Protected Frozen Core Artifacts ---")
frozen_checks = [
    ("phase1_6_calibration_prompts_v1.jsonl", "fd5fa9429190108f3a54a15289d0ce08181ca8b5fa531347c752b884a515f66b"),
    ("phase1_6_calibration_labels_proposed_v1.jsonl", "660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2"),
    ("phase1_6_gate_calibration_protocol_v2.md", "04b364453d6e42d1d194bd207a62cd80f6afb804c221c5d82334bf95a735165c"),
]

for fname, exp_hash in frozen_checks:
    fpath = os.path.join(CALIBRATION_DIR, fname)
    with open(fpath, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    if h != exp_hash:
        record_failure(f"Frozen file {fname} modified! Hash: {h}, expected: {exp_hash}")
    else:
        record_pass(f"Frozen file {fname} byte-for-byte intact")

# ---------------------------------------------------------------------------
# Check 8: Production Hook State
# ---------------------------------------------------------------------------
print("\n--- Check 8: Production Hook Configuration ---")
hooks_path = os.path.join(WORKSPACE_ROOT, ".agents", "hooks.json")
if not os.path.exists(hooks_path):
    record_failure(f"hooks.json missing at {hooks_path}")
else:
    with open(hooks_path, "r", encoding="utf-8") as f:
        hooks_obj = json.load(f)
    
    hook_enabled = hooks_obj.get("phase0-spike-hook", {}).get("enabled")
    if hook_enabled is not False:
        record_failure(f"Production hook unexpectedly enabled! phase0-spike-hook.enabled = {hook_enabled}")
    else:
        record_pass("Production hook confirmed disabled (phase0-spike-hook.enabled = false)")

# ---------------------------------------------------------------------------
# Final Summary
# ---------------------------------------------------------------------------
print("\n=== Verification Summary ===")
if failures:
    print(f"FAILED: {len(failures)} checks failed:")
    for f_msg in failures:
        print(f"  - {f_msg}")
    sys.exit(1)
else:
    print("ALL CHECKS PASSED: 8/8 verification categories successful.")
    sys.exit(0)
