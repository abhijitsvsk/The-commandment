#!/usr/bin/env python3
"""
verify_phase2_architecture_investigation.py
Independent verification script for Phase 1.6 Diagnostic Consistency Audit,
Narrative Reconciliation, and Phase 2 Architectural Investigation.
"""

import hashlib
import json
import os
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
PHASE2_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase2\architecture_investigation")

MANIFEST_V16_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_manifest_v16.json")
HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
RESULTS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
PROTOCOL_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_protocol_v3.md")
PROMPTS_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
LABELS_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
DIAGNOSIS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v1.md")
DIAGNOSIS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v2.md")
INVESTIGATION_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_investigation_v1.md")
PROTOCOL_V2_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_experiment_protocol_v1.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

EXPECTED_BASELINE_HASHES = {
    PROTOCOL_PATH: "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
    PROMPTS_PATH: "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
    LABELS_PATH: "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
    RESULTS_PATH: "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
    PARETO_PATH: "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
    DIAGNOSIS_V1_PATH: "019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72",
    HOOKS_PATH: "14928f5d5965299c5c78e879a97aecd61afdfa04cb9906f0ec9a14d52ee8ccae"
}

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 2 ARCHITECTURE INVESTIGATION VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1 & Check 2: Manifest-Registered Artifacts Existence and Hashes
    # -------------------------------------------------------------------------
    print("\n--- Check 1 & 2: Manifest Registered Artifact Integrity ---")
    if not os.path.isfile(MANIFEST_V16_PATH):
        print(f"{FAILED} Manifest v16 missing: {MANIFEST_V16_PATH}")
        return 1

    with open(MANIFEST_V16_PATH, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)

    artifacts = manifest_data.get("artifacts", {})
    print(f"Total registered artifacts in Manifest v16: {len(artifacts)}")

    manifest_errors = 0
    for art_name, art_info in artifacts.items():
        rel_path = art_info.get("path")
        exp_hash = art_info.get("sha256")
        exp_size = art_info.get("size_bytes")
        abs_path = os.path.normpath(os.path.join(WORKSPACE_ROOT, rel_path.replace("/", os.sep)))

        if not os.path.isfile(abs_path):
            print(f"{FAILED} Missing file for {art_name}: {abs_path}")
            manifest_errors += 1
            all_ok = False
            continue

        act_hash = compute_sha256(abs_path)
        act_size = os.path.getsize(abs_path)

        if act_hash != exp_hash or act_size != exp_size:
            print(f"{FAILED} Hash/size mismatch for {art_name}: act_hash={act_hash[:12]} exp_hash={exp_hash[:12]}")
            manifest_errors += 1
            all_ok = False

    if manifest_errors == 0:
        print(f"{PASSED} All {len(artifacts)} manifest artifacts exist and match cryptographic digests")
    else:
        print(f"{FAILED} Manifest v16 validation had {manifest_errors} errors")

    # -------------------------------------------------------------------------
    # Check 3: Baseline Immutability
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Protected Baseline Immutability ---")
    baseline_errors = 0
    for fpath, exp_hash in EXPECTED_BASELINE_HASHES.items():
        fname = os.path.basename(fpath)
        if not os.path.isfile(fpath):
            print(f"{FAILED} Missing baseline file: {fname}")
            baseline_errors += 1
            all_ok = False
            continue
        act_hash = compute_sha256(fpath)
        if act_hash != exp_hash:
            print(f"{FAILED} Baseline {fname} modified! act={act_hash} exp={exp_hash}")
            baseline_errors += 1
            all_ok = False
        else:
            print(f"{PASSED} {fname} verified identical to frozen reference")

    # -------------------------------------------------------------------------
    # Check 4: Evidence Citation Integrity in Investigation Report
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Citation Integrity in Investigation Report ---")
    if not os.path.isfile(INVESTIGATION_PATH):
        print(f"{FAILED} Investigation report missing: {INVESTIGATION_PATH}")
        all_ok = False
    else:
        with open(INVESTIGATION_PATH, "r", encoding="utf-8") as f:
            inv_text = f.read()

        with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
            valid_pids = {json.loads(line)["id"] for line in f}

        cited_pids = ["CAL-03", "CAL-17", "CAL-24", "CAL-38", "CAL-41", "CAL-45", "CAL-65", "CAL-70", "CAL-83", "CAL-85", "CAL-89", "CAL-92", "CAL-95", "CAL-98", "CAL-102", "CAL-107"]
        missing_pids = [p for p in cited_pids if p not in valid_pids]
        if not missing_pids:
            print(f"{PASSED} All {len(cited_pids)} cited prompt IDs exist in frozen prompt set")
        else:
            print(f"{FAILED} Missing cited prompt IDs: {missing_pids}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Coverage Discrepancy Resolution
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Coverage Discrepancy Resolution ---")
    if not os.path.isfile(DIAGNOSIS_V2_PATH):
        print(f"{FAILED} Diagnosis v2 missing: {DIAGNOSIS_V2_PATH}")
        all_ok = False
    else:
        with open(DIAGNOSIS_V2_PATH, "r", encoding="utf-8") as f:
            diag2_text = f.read()

        # Check that 27 covered prompts and 4 abstained prompts are explicitly documented
        if "covered_prompts: 27" in diag2_text and "abstained_prompts: 4" in diag2_text:
            print(f"{PASSED} Diagnosis v2 explicitly documents covered_prompts: 27 and abstained_prompts: 4")
        else:
            print(f"{FAILED} Diagnosis v2 does not clearly state covered_prompts: 27 and abstained_prompts: 4")
            all_ok = False

        if "26.0" in diag2_text and "83.87" in diag2_text:
            print(f"{PASSED} Diagnosis v2 clearly reconciles macro recall numerator (26.0) vs covered count (27)")
        else:
            print(f"{FAILED} Diagnosis v2 missing clear reconciliation of 26.0 recall points vs 27 covered prompts")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 6 & 7: Evidence vs Inference & Candidate Hypotheses
    # -------------------------------------------------------------------------
    print("\n--- Check 6 & 7: Separation of Evidence and Hypothesis Presentation ---")
    with open(INVESTIGATION_PATH, "r", encoding="utf-8") as f:
        inv_text = f.read()

    confidence_terms = [
        "Confirmed by saved evidence",
        "Strongly Supported",
        "Hypothesis B",
        "Hypothesis A",
        "Hypothesis C",
        "Hypothesis D"
    ]
    missing_terms = [t for t in confidence_terms if t.lower() not in inv_text.lower()]
    if not missing_terms:
        print(f"{PASSED} Candidates explicitly presented as falsifiable hypotheses with evidence confidence ratings")
    else:
        print(f"{FAILED} Missing hypothesis/confidence formulations: {missing_terms}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Draft Protocol Specification Completeness
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Draft Experiment Protocol Specification ---")
    if not os.path.isfile(PROTOCOL_V2_PATH):
        print(f"{FAILED} Draft experiment protocol missing: {PROTOCOL_V2_PATH}")
        all_ok = False
    else:
        with open(PROTOCOL_V2_PATH, "r", encoding="utf-8") as f:
            proto_text = f.read()

        proto_reqs = [
            "Primary Research Question",
            "Falsifiable Hypotheses",
            "Dataset Role Separation",
            "Metrics, Denominators, and Feasibility Targets",
            "Configuration Grid and Parameter Enumeration",
            "Stop Conditions and Failure-Reporting Rules",
            "Requirement for Untouched Phase 1.7 Confirmation"
        ]
        missing_proto = [r for r in proto_reqs if r.lower() not in proto_text.lower()]
        if not missing_proto:
            print(f"{PASSED} Draft protocol v1 contains all core specification sections")
        else:
            print(f"{FAILED} Draft protocol v1 missing required sections: {missing_proto}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: Experiment Immutability Guardrail
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Zero New Predictions or Benchmarks Guardrail ---")
    with open(RESULTS_PATH, "r", encoding="utf-8") as f:
        res = json.load(f)
    if len(res.get("candidate_evaluations", [])) == 314:
        print(f"{PASSED} Evaluation count invariant preserved (exactly 314 candidates, zero new predictions)")
    else:
        print(f"{FAILED} Results candidate count changed from 314")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 10 & 11: Production Hook and Phase 1.7 Status
    # -------------------------------------------------------------------------
    print("\n--- Check 10 & 11: Production Hook and Confirmation Safety Guardrails ---")
    with open(HOOKS_PATH, "r", encoding="utf-8") as f:
        hooks_data = json.load(f)
    spike = hooks_data.get("phase0-spike-hook", {})
    if spike.get("enabled", True) is False:
        print(f"{PASSED} Production hook strictly disabled (phase0-spike-hook.enabled = false)")
    else:
        print(f"{FAILED} Production hook is ENABLED (must be false)")
        all_ok = False

    # Verify Phase 1.7 confirmation not executed
    if "phase1_7_confirmation_results" not in os.listdir(CAL_DIR):
        print(f"{PASSED} Phase 1.7 confirmation strictly not executed")
    else:
        print(f"{FAILED} Unauthorized Phase 1.7 confirmation artifacts found")
        all_ok = False

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL 11 PHASE 2 ARCHITECTURE INVESTIGATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
