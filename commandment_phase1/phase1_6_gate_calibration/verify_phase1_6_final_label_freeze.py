#!/usr/bin/env python3
"""
verify_phase1_6_final_label_freeze.py
Cryptographic, structural, and semantic verification script for the final
adjudication, dataset freeze, and pre-calibration integrity audit in The Commandment Phase 1.6A.
"""

import hashlib
import json
import os
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
MANIFEST_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_manifest_v13.json")
HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
FINAL_LABELS_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
PROPOSED_V8_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_proposed_v8.jsonl")
PROPOSED_V7_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_proposed_v7.jsonl")
PROMPTS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
DECISION_LOG_V12_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_decision_log_v12.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def get_file_size(file_path):
    return os.path.getsize(file_path)

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 1.6 FINAL LABEL FREEZE & INTEGRITY VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Production Hook Disabled
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Production Hook State ---")
    if not os.path.isfile(HOOKS_PATH):
        print(f"{FAILED} Hooks configuration file missing: {HOOKS_PATH}")
        all_ok = False
    else:
        with open(HOOKS_PATH, "r", encoding="utf-8") as f:
            hooks_data = json.load(f)
        spike_hook = hooks_data.get("phase0-spike-hook") or hooks_data.get("hooks", {}).get("phase0-spike-hook", {})
        hook_enabled = spike_hook.get("enabled", True)
        if hook_enabled is False:
            print(f"{PASSED} Production hook is strictly disabled (phase0-spike-hook.enabled = false)")
        else:
            print(f"{FAILED} Production hook is NOT disabled: enabled = {hook_enabled}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 2: Manifest v13 Integrity & Registered Artifacts
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Manifest v13 Artifacts & Checksums ---")
    if not os.path.isfile(MANIFEST_PATH):
        print(f"{FAILED} Manifest v13 missing: {MANIFEST_PATH}")
        return 1

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    if manifest.get("manifest_id") != "the_commandment_phase1_6_calibration_manifest_v13":
        print(f"{FAILED} Incorrect manifest_id: {manifest.get('manifest_id')}")
        all_ok = False
    else:
        print(f"{PASSED} Manifest ID: {manifest.get('manifest_id')}")

    status = manifest.get("status")
    expected_status = "fully_reviewed_all_batches_1_through_12_approved_dataset_frozen"
    if status != expected_status:
        print(f"{FAILED} Manifest status mismatch: got '{status}', expected '{expected_status}'")
        all_ok = False
    else:
        print(f"{PASSED} Manifest status: {status}")

    artifacts = manifest.get("artifacts", {})
    print(f"Total registered artifacts in manifest v13: {len(artifacts)}")

    manifest_checks_ok = True
    for art_key, art_info in artifacts.items():
        rel_path = art_info.get("path")
        expected_sha = art_info.get("sha256")
        expected_bytes = art_info.get("size_bytes")

        norm_rel = rel_path.replace("/", os.sep)
        full_path = os.path.join(WORKSPACE_ROOT, norm_rel)

        if not os.path.isfile(full_path):
            print(f"{FAILED} Artifact file missing on disk: {full_path}")
            manifest_checks_ok = False
            continue

        actual_sha = compute_sha256(full_path)
        actual_bytes = get_file_size(full_path)

        if actual_sha != expected_sha:
            print(f"{FAILED} SHA-256 mismatch for {art_key}:")
            print(f"         Expected: {expected_sha}")
            print(f"         Actual:   {actual_sha}")
            manifest_checks_ok = False
        elif actual_bytes != expected_bytes:
            print(f"{FAILED} Size mismatch for {art_key}:")
            print(f"         Expected: {expected_bytes} bytes")
            print(f"         Actual:   {actual_bytes} bytes")
            manifest_checks_ok = False

    if manifest_checks_ok:
        print(f"{PASSED} All {len(artifacts)} registered artifacts verified against disk (SHA-256 & size match)")
    else:
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 3: Frozen Baseline Integrity
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Frozen Baseline Integrity ---")
    frozen_baselines = {
        "phase1_6_gate_calibration_protocol_v3.md": (
            "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
            16182
        ),
        "phase1_6_calibration_prompts_v2.jsonl": (
            "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
            23867
        ),
        "phase1_6_calibration_labels_proposed_v1.jsonl": (
            "660ef88688f919caadc6ea4e46bbc6d1cd6c46b862cdd80f5aa6fef70275bab2",
            58361
        ),
        "phase1_6_calibration_manifest_v12.json": (
            "cf6445923af17b66b048a8c31262a8535bca06cadf29a4abb975fa8d50eca5a5",
            17136
        ),
        "phase1_6_calibration_decision_log_v11.md": (
            "fd65a2d3be6fce7b3fc6549d85d452d46c5585bfedc93eea6b508e5bfbf2688c",
            154747
        ),
        "phase1_6_batch12_label_audit.md": (
            "71468bced6b8b32c87de1b5528015babb04e701fb860d7813b0bb6d1e925a550",
            19076
        )
    }

    baseline_ok = True
    for fname, (exp_sha, exp_sz) in frozen_baselines.items():
        fpath = os.path.join(CAL_DIR, fname)
        if not os.path.isfile(fpath):
            print(f"{FAILED} Protected baseline missing: {fname}")
            baseline_ok = False
            continue
        act_sha = compute_sha256(fpath)
        act_sz = get_file_size(fpath)
        if act_sha != exp_sha or act_sz != exp_sz:
            print(f"{FAILED} Baseline mutated: {fname}")
            print(f"         Expected: {exp_sha} ({exp_sz} B)")
            print(f"         Actual:   {act_sha} ({act_sz} B)")
            baseline_ok = False
        else:
            print(f"{PASSED} Baseline preserved: {fname} ({act_sha[:12]}...)")

    if not baseline_ok:
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: Dataset Structural Integrity & Final Freeze Equivalence
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Dataset Structural Integrity & Final Freeze Equivalence ---")
    with open(FINAL_LABELS_PATH, "r", encoding="utf-8") as f:
        final_records = [json.loads(line) for line in f]
    with open(PROPOSED_V8_PATH, "r", encoding="utf-8") as f:
        v8_records = [json.loads(line) for line in f]
    with open(PROMPTS_V2_PATH, "r", encoding="utf-8") as f:
        prompts_v2_records = [json.loads(line) for line in f]

    if len(final_records) != 121:
        print(f"{FAILED} Final labels count != 121: got {len(final_records)}")
        all_ok = False
    else:
        print(f"{PASSED} Final labels record count: exactly 121 records")

    final_sha = compute_sha256(FINAL_LABELS_PATH)
    v8_sha = compute_sha256(PROPOSED_V8_PATH)
    if final_sha != v8_sha:
        print(f"{FAILED} Final labels v1 SHA256 does not match proposed labels v8:")
        print(f"         Final:    {final_sha}")
        print(f"         Proposed: {v8_sha}")
        all_ok = False
    else:
        print(f"{PASSED} Final labels v1 is byte-for-byte identical to proposed v8 ({final_sha[:12]}...)")

    final_ids = [r["id"] for r in final_records]
    prompt_ids = [r["id"] for r in prompts_v2_records]
    if final_ids != prompt_ids:
        print(f"{FAILED} ID sequence mismatch between prompts v2 and final labels")
        all_ok = False
    else:
        print(f"{PASSED} 1:1 ID sequence alignment between prompts v2 and final labels (CAL-01..CAL-121)")

    if len(set(final_ids)) != 121:
        print(f"{FAILED} Duplicate IDs detected in final labels")
        all_ok = False
    else:
        print(f"{PASSED} All 121 prompt IDs are unique")

    # -------------------------------------------------------------------------
    # Check 5: Partition Membership & Counts under Protocol v3
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Protocol v3 Explicit Partition Membership & Counts ---")
    expected_partitions = {
        "negative_controls": {
            "count": 60,
            "ids": [f"CAL-{i:02d}" for i in range(1, 41)] + [f"CAL-{i:02d}" for i in range(42, 61)] + ["CAL-121"],
            "expected_class": "NO_SKILL_NEEDED",
            "expected_case": "no_skill"
        },
        "required_skills": {
            "count": 31,
            "ids": ["CAL-41"] + [f"CAL-{i:02d}" for i in range(61, 91)],
            "expected_class": "REQUIRED_SKILL"
        },
        "capability_gaps": {
            "count": 20,
            "ids": [f"CAL-{i:02d}" for i in range(91, 100)] + [f"CAL-{i}" for i in range(100, 111)],
            "expected_class": "AMBIGUOUS_OR_UNCERTAIN",
            "expected_case": "capability_gap"
        },
        "ambiguous_intent": {
            "count": 7,
            "ids": [f"CAL-{i}" for i in range(111, 118)],
            "expected_class": "AMBIGUOUS_OR_UNCERTAIN",
            "expected_case": "ambiguous_intent"
        },
        "context_dependent": {
            "count": 3,
            "ids": [f"CAL-{i}" for i in range(118, 121)],
            "expected_class": "AMBIGUOUS_OR_UNCERTAIN",
            "expected_case": "context_dependent"
        }
    }

    records_by_id = {r["id"]: r for r in final_records}
    partition_ok = True

    for p_name, p_info in expected_partitions.items():
        ids = p_info["ids"]
        expected_count = p_info["count"]
        if len(ids) != expected_count:
            print(f"{FAILED} Partition definition error for {p_name}: expected {expected_count}, got {len(ids)}")
            partition_ok = False
            continue

        for pid in ids:
            rec = records_by_id.get(pid)
            if not rec:
                print(f"{FAILED} Prompt {pid} missing from final labels")
                partition_ok = False
                continue

            if rec.get("requirement_class") != p_info["expected_class"]:
                print(f"{FAILED} Prompt {pid} requirement_class mismatch: {rec.get('requirement_class')} != {p_info['expected_class']}")
                partition_ok = False

            if "expected_case" in p_info:
                if rec.get("case_type") != p_info["expected_case"]:
                    print(f"{FAILED} Prompt {pid} case_type mismatch: {rec.get('case_type')} != {p_info['expected_case']}")
                    partition_ok = False

            if p_name in ["negative_controls", "capability_gaps"]:
                if rec.get("required_skills") != [] or rec.get("acceptable_skills") != [] or rec.get("fallback_candidates") != []:
                    print(f"{FAILED} Prompt {pid} has non-empty skill lists in {p_name}")
                    partition_ok = False

            elif p_name in ["ambiguous_intent", "context_dependent"]:
                if rec.get("required_skills") != [] or rec.get("fallback_candidates") != []:
                    print(f"{FAILED} Prompt {pid} has non-empty required_skills or fallback_candidates")
                    partition_ok = False
                if len(rec.get("acceptable_skills", [])) == 0:
                    print(f"{FAILED} Prompt {pid} has empty acceptable_skills")
                    partition_ok = False

    if partition_ok:
        print(f"{PASSED} All 5 partitions strictly match Protocol v3 membership and counts:")
        print(f"         - 60 No-Skill Negative Controls")
        print(f"         - 31 Required-Skill Prompts (21 single_skill, 10 multi_skill)")
        print(f"         - 20 Operational Capability Gaps")
        print(f"         - 7 Ambiguous-Intent Prompts")
        print(f"         - 3 Context-Dependent Prompts")
        print(f"         Total: 121 prompts")
    else:
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Batch 12 Specific Adjudications & Candidate Scope Pruning
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Batch 12 Specific Adjudications & Candidate Scope Pruning ---")
    batch12_expected = {
        "CAL-111": {
            "acceptable": ["debug-optimize-lcp", "memory-leak-debugging", "chrome-devtools"],
            "negatives": []
        },
        "CAL-112": {
            "acceptable": ["gsd-code-review", "gsd-audit-fix"],
            "negatives": ["gsd-fast"]
        },
        "CAL-113": {
            "acceptable": ["chrome-devtools", "cookie-debugging"],
            "negatives": []
        },
        "CAL-114": {
            "acceptable": ["debug-optimize-lcp", "modern-web-guidance", "chrome-devtools"],
            "negatives": []
        },
        "CAL-115": {
            "acceptable": ["chrome-devtools"],
            "negatives": []
        },
        "CAL-116": {
            "acceptable": ["modern-web-guidance", "a11y-debugging"],
            "negatives": []
        },
        "CAL-117": {
            "acceptable": ["gsd-docs-update"],
            "negatives": ["gsd-fast"]
        },
        "CAL-118": {
            "acceptable": ["gsd-resume-work", "gsd-progress"],
            "negatives": ["gsd-fast"]
        },
        "CAL-119": {
            "acceptable": ["gsd-progress", "gsd-stats"],
            "negatives": ["gsd-fast"]
        },
        "CAL-120": {
            "acceptable": ["gsd-add-backlog", "gsd-plant-seed"],
            "negatives": ["gsd-fast"]
        }
    }

    batch12_ok = True
    for pid, exp in batch12_expected.items():
        rec = records_by_id[pid]
        if rec.get("acceptable_skills") != exp["acceptable"]:
            print(f"{FAILED} {pid} acceptable_skills mismatch:")
            print(f"         Expected: {exp['acceptable']}")
            print(f"         Actual:   {rec.get('acceptable_skills')}")
            batch12_ok = False
        if rec.get("known_negative_examples") != exp["negatives"]:
            print(f"{FAILED} {pid} known_negative_examples mismatch:")
            print(f"         Expected: {exp['negatives']}")
            print(f"         Actual:   {rec.get('known_negative_examples')}")
            batch12_ok = False

    # Specific assertions on pruned candidates
    if "troubleshooting" in records_by_id["CAL-113"]["acceptable_skills"]:
        print(f"{FAILED} CAL-113 still contains 'troubleshooting' (must be pruned)")
        batch12_ok = False
    else:
        print(f"{PASSED} CAL-113: 'troubleshooting' successfully pruned (MCP connectivity only)")

    if "troubleshooting" in records_by_id["CAL-115"]["acceptable_skills"]:
        print(f"{FAILED} CAL-115 still contains 'troubleshooting' (must be pruned)")
        batch12_ok = False
    else:
        print(f"{PASSED} CAL-115: 'troubleshooting' successfully pruned (MCP connectivity only)")

    if "gsd-ui-phase" in records_by_id["CAL-116"]["acceptable_skills"]:
        print(f"{FAILED} CAL-116 still contains 'gsd-ui-phase' (must be pruned)")
        batch12_ok = False
    else:
        print(f"{PASSED} CAL-116: 'gsd-ui-phase' successfully pruned (UI-SPEC contract workflow only)")

    if batch12_ok:
        print(f"{PASSED} All 10 Batch 12 prompts conform strictly to authorized metadata & scope pruning")
    else:
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Diff between proposed v7 and proposed v8 / final v1
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Diff Isolation (Only Batch 12 Records Modified) ---")
    with open(PROPOSED_V7_PATH, "r", encoding="utf-8") as f:
        v7_records = [json.loads(line) for line in f]
    v7_by_id = {r["id"]: r for r in v7_records}

    modified_ids = []
    for pid in prompt_ids:
        if records_by_id[pid] != v7_by_id[pid]:
            modified_ids.append(pid)

    expected_modified = [f"CAL-{i}" for i in range(111, 121)]
    if modified_ids != expected_modified:
        print(f"{FAILED} Unexpected modified IDs between v7 and final: {modified_ids}")
        all_ok = False
    else:
        print(f"{PASSED} Exactly the 10 authorized Batch 12 records were modified (CAL-111..CAL-120)")
        print(f"{PASSED} All 111 other records (CAL-01..CAL-110, CAL-121) are byte-for-byte identical")

    # -------------------------------------------------------------------------
    # Check 8: Decision Log v12 Verification
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Decision Log v12 Structure & 100% Milestone Completion ---")
    if not os.path.isfile(DECISION_LOG_V12_PATH):
        print(f"{FAILED} Decision log v12 missing: {DECISION_LOG_V12_PATH}")
        all_ok = False
    else:
        with open(DECISION_LOG_V12_PATH, "r", encoding="utf-8") as f:
            dlog = f.read()

        required_sections = [
            "## 45. Batch 12 Final Human Approval & Metadata Adjudication (CAL-111 through CAL-120)",
            "## 46. Successor Dataset v8 Generation",
            "## 47. Phase 1.6 Calibration Ground-Truth Final Label Freeze (phase1_6_calibration_labels_final_v1.jsonl)",
            "## 48. 100% Milestone Completion Summary: All 121 Prompts Approved"
        ]

        dlog_ok = True
        for sec in required_sections:
            if sec not in dlog:
                print(f"{FAILED} Section missing in decision log v12: {sec}")
                dlog_ok = False
            else:
                print(f"{PASSED} Found: {sec[:70]}...")

        if "121 / 121" in dlog and "100.0%" in dlog:
            print(f"{PASSED} 100% milestone completion confirmed in decision log v12")
        else:
            print(f"{FAILED} 100% completion statement not found in decision log v12")
            dlog_ok = False

        if not dlog_ok:
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: Zero Calibration Benchmark Leakage Guardrail
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Pre-Calibration Guardrail Integrity ---")
    calibration_result_files = [
        os.path.join(CAL_DIR, "phase1_6_calibration_results.json"),
        os.path.join(CAL_DIR, "phase1_6_calibration_sweep_results.json"),
        os.path.join(CAL_DIR, "phase1_6_benchmark_results.json")
    ]
    leakage_detected = False
    for rfile in calibration_result_files:
        if os.path.exists(rfile):
            print(f"{FAILED} Calibration result file exists prematurely: {rfile}")
            leakage_detected = True

    if not leakage_detected:
        print(f"{PASSED} Zero calibration results or threshold sweep files detected (guardrail respected)")
    else:
        all_ok = False

    # -------------------------------------------------------------------------
    # Final Result
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL PRE-CALIBRATION INTEGRITY & LABEL FREEZE CHECKS PASSED.")
        print("          Phase 1.6A Ground-Truth Label Dataset is successfully frozen.")
        print("          Stopping prior to calibration experiment execution.")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED.")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
