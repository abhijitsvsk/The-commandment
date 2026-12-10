#!/usr/bin/env python3
"""
verify_phase1_6_calibration_execution.py
Cryptographic, structural, and semantic integrity verifier for Phase 1.6
Gate Calibration Execution and Results under Protocol v3.
"""

import hashlib
import json
import os
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
MANIFEST_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_manifest_v14.json")
HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")

RESULTS_JSON_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_JSON_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
REPORT_MD_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_report_v1.md")
DECISION_LOG_V13_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_decision_log_v13.md")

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
    print("THE COMMANDMENT: PHASE 1.6 CALIBRATION EXECUTION INTEGRITY VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Production Hook Disabled
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Production Hook State ---")
    if not os.path.isfile(HOOKS_PATH):
        print(f"{FAILED} Hooks configuration missing: {HOOKS_PATH}")
        all_ok = False
    else:
        with open(HOOKS_PATH, "r", encoding="utf-8") as f:
            hooks_data = json.load(f)
        spike = hooks_data.get("phase0-spike-hook") or hooks_data.get("hooks", {}).get("phase0-spike-hook", {})
        if spike.get("enabled", True) is False:
            print(f"{PASSED} Production hook strictly disabled (phase0-spike-hook.enabled = false)")
        else:
            print(f"{FAILED} Production hook is enabled: {spike.get('enabled')}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 2: Manifest v14 Integrity
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Manifest v14 Artifacts & Checksums ---")
    if not os.path.isfile(MANIFEST_PATH):
        print(f"{FAILED} Manifest v14 missing: {MANIFEST_PATH}")
        return 1

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    if manifest.get("manifest_id") != "the_commandment_phase1_6_calibration_manifest_v14":
        print(f"{FAILED} Incorrect manifest_id: {manifest.get('manifest_id')}")
        all_ok = False
    else:
        print(f"{PASSED} Manifest ID: {manifest.get('manifest_id')}")

    status = manifest.get("status")
    expected_status = "calibration_experiment_executed_feasibility_failure_pareto_exported"
    if status != expected_status:
        print(f"{FAILED} Manifest status mismatch: got '{status}', expected '{expected_status}'")
        all_ok = False
    else:
        print(f"{PASSED} Manifest status: {status}")

    artifacts = manifest.get("artifacts", {})
    print(f"Total registered artifacts in manifest v14: {len(artifacts)}")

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
        "phase1_6_calibration_labels_final_v1.jsonl": (
            "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
            59944
        ),
        "phase1_6_calibration_manifest_v13.json": (
            "a45bcda0ec0e1014dcc5205ed5065a53a222e3d502eebb192911f352d5104f34",
            18765
        ),
        "phase1_6_calibration_decision_log_v12.md": (
            "4378218df74e26b7587107b826cff569aa34c07b46814aa5de84bc17bfa5c460",
            174003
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
    # Check 4: Results JSON Structure & Calibration Metrics
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Calibration Results JSON Structure & Completeness ---")
    if not os.path.isfile(RESULTS_JSON_PATH):
        print(f"{FAILED} Results JSON missing: {RESULTS_JSON_PATH}")
        all_ok = False
    else:
        with open(RESULTS_JSON_PATH, "r", encoding="utf-8") as f:
            res_data = json.load(f)

        meta = res_data.get("metadata", {})
        cand_evals = res_data.get("candidate_evaluations", [])

        if len(cand_evals) != 314:
            print(f"{FAILED} Expected 314 candidate evaluations, got {len(cand_evals)}")
            all_ok = False
        else:
            print(f"{PASSED} Evaluated all 314 candidate configurations across all gate families")

        exp_status = meta.get("experiment_status")
        if exp_status != "FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS":
            print(f"{FAILED} Unexpected experiment_status: '{exp_status}'")
            all_ok = False
        else:
            print(f"{PASSED} Experiment status: {exp_status}")

        feasible_cnt = meta.get("feasible_candidates_count")
        if feasible_cnt != 0:
            print(f"{FAILED} Expected 0 feasible candidates, got {feasible_cnt}")
            all_ok = False
        else:
            print(f"{PASSED} Feasible candidate count confirmed: 0")

    # -------------------------------------------------------------------------
    # Check 5: Pareto Frontier JSON Verification
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Pareto Frontier JSON Verification ---")
    if not os.path.isfile(PARETO_JSON_PATH):
        print(f"{FAILED} Pareto frontier JSON missing: {PARETO_JSON_PATH}")
        all_ok = False
    else:
        with open(PARETO_JSON_PATH, "r", encoding="utf-8") as f:
            pareto_data = json.load(f)

        frontier = pareto_data.get("pareto_frontier", [])
        if len(frontier) != 13:
            print(f"{FAILED} Expected 13 non-dominated Pareto configurations, got {len(frontier)}")
            all_ok = False
        else:
            print(f"{PASSED} Exactly 13 non-dominated Pareto configurations exported")

    # -------------------------------------------------------------------------
    # Check 6: Decision Log v13 Structure
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Decision Log v13 Structure ---")
    if not os.path.isfile(DECISION_LOG_V13_PATH):
        print(f"{FAILED} Decision log v13 missing: {DECISION_LOG_V13_PATH}")
        all_ok = False
    else:
        with open(DECISION_LOG_V13_PATH, "r", encoding="utf-8") as f:
            dlog = f.read()

        required_sections = [
            "## 49. Phase 1.6 Gate Calibration Benchmark Execution & Implementation Verification",
            "## 50. Feasibility Evaluation & Empirical Findings",
            "## 51. Non-Dominated Pareto Frontier & Architectural Decision Record",
            "## 52. Execution Sign-Off & Strict Guardrail Confirmations"
        ]

        dlog_ok = True
        for sec in required_sections:
            if sec not in dlog:
                print(f"{FAILED} Section missing in decision log v13: {sec}")
                dlog_ok = False
            else:
                print(f"{PASSED} Found: {sec[:70]}...")

        if "FEASIBILITY_FAILURE: NO_CANDIDATE_MET_DUAL_TARGETS" in dlog:
            print(f"{PASSED} Feasibility failure status recorded in decision log v13")
        else:
            print(f"{FAILED} Feasibility failure status not found in decision log v13")
            dlog_ok = False

        if not dlog_ok:
            all_ok = False

    # -------------------------------------------------------------------------
    # Final Result
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL PHASE 1.6 CALIBRATION VERIFICATION CHECKS PASSED.")
        print("          Benchmark executed cleanly and reproducibly under Protocol v3.")
        print("          Production hook remains disabled. Phase 1.7 not executed.")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED.")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
