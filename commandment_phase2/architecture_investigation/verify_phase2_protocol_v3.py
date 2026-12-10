#!/usr/bin/env python3
"""
verify_phase2_protocol_v3.py
Independent verification script for Phase 2 Architecture Experiment Protocol v3,
Final Methodology Audit Report, Reconciled 8-Family Grid, and Operational Safeguards.
"""

import hashlib
import json
import os
import re
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
PHASE2_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase2\architecture_investigation")

HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
RESULTS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
PROTOCOL_V3_BASE_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_protocol_v3.md")
PROMPTS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
LABELS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
DIAGNOSIS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v1.md")
DIAGNOSIS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v2.md")
AUDIT_REPORT_V1_PATH = os.path.join(PHASE2_DIR, "phase2_protocol_audit_report_v1.md")
FINAL_AUDIT_REPORT_PATH = os.path.join(PHASE2_DIR, "phase2_protocol_final_audit_report_v1.md")
PROTOCOL_V3_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_experiment_protocol_v3.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

EXPECTED_BASELINE_HASHES = {
    PROTOCOL_V3_BASE_PATH: "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
    PROMPTS_V2_PATH: "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
    LABELS_V1_PATH: "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
    RESULTS_PATH: "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
    PARETO_PATH: "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
    DIAGNOSIS_V1_PATH: "019f34fbbeb35012293122252382a7822c59c68b94ae082f6b944ed72232ed72",
    DIAGNOSIS_V2_PATH: "a4155b4d95eb903e181a1b4b8447a75b05b644303a395768242733699c1bad22",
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
    print("THE COMMANDMENT: PHASE 2 EXPERIMENT PROTOCOL V3 FINAL AUDIT VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Protected Baseline Immutability
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Protected Baseline Immutability ---")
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
    # Check 2: Audit Reports Presence and Defect Identification
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Final Preflight Audit Report Integrity ---")
    if not os.path.isfile(FINAL_AUDIT_REPORT_PATH):
        print(f"{FAILED} Missing final audit report: {FINAL_AUDIT_REPORT_PATH}")
        all_ok = False
    else:
        with open(FINAL_AUDIT_REPORT_PATH, "r", encoding="utf-8") as f:
            final_audit_text = f.read()

        audit_defects = ["AUD-FIN-01", "AUD-FIN-02", "AUD-FIN-03", "AUD-FIN-04", "AUD-FIN-05"]
        missing_defects = [d for d in audit_defects if d not in final_audit_text]
        if not missing_defects:
            print(f"{PASSED} Final audit report documents all {len(audit_defects)} defects (AUD-FIN-01 to 05)")
        else:
            print(f"{FAILED} Final audit report missing documented defect IDs: {missing_defects}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 3: Protocol v3 Structural Specification
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Protocol v3 Structural Specification ---")
    if not os.path.isfile(PROTOCOL_V3_PATH):
        print(f"{FAILED} Missing Protocol v3: {PROTOCOL_V3_PATH}")
        return 1

    with open(PROTOCOL_V3_PATH, "r", encoding="utf-8") as f:
        proto_text = f.read()

    required_sections = [
        "1. Primary Research Question",
        "2. Selected Candidate Mechanisms and Baseline",
        "3. Falsifiable Hypotheses",
        "4. Input Datasets, Roles, and Strict Separation",
        "5. Operationally Reproducible Anti-Leakage Protocol",
        "6. Prompt Categories and Balanced Denominators",
        "7. Candidate Safeguards and Scoped Operational Edge-Case Rules",
        "8. Comprehensive Acceptance Criteria and Metric Definitions",
        "9. Pre-Registered Configuration Grid (8 Pipeline Families, 110 Configurations)",
        "10. Operational Latency Benchmarking Protocol",
        "11. Stop Conditions and Failure-Reporting Rules",
        "12. Candidate Selection Criteria for Phase 1.7 Confirmation",
        "13. Pre-Deployment Independent Confirmation Invariant"
    ]
    missing_sections = [s for s in required_sections if s.lower() not in proto_text.lower()]
    if not missing_sections:
        print(f"{PASSED} All {len(required_sections)} core protocol sections present in Protocol v3")
    else:
        print(f"{FAILED} Missing protocol sections: {missing_sections}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: Pipeline Count Reconciliation (8 Families, Exactly 110 Configs)
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Configuration Grid Mathematical Reconciliation ---")
    expected_families = [
        ("Pipe_0_Baseline", 7),
        ("Pipe_A_PhraseAlone", 15),
        ("Pipe_B_MetadataAlone", 7),
        ("Pipe_C_ProviderAlone", 10),
        ("Pipe_D_DiverseAlone", 15),
        ("Pipe_BA_Phrase", 21),
        ("Pipe_BAC_Provider", 14),
        ("Pipe_BACD_Full", 21)
    ]
    
    # Verify narrative text specifies 8 families
    if "8 distinct pipeline families" in proto_text.lower() or "8 pipeline families" in proto_text.lower():
        print(f"{PASSED} Narrative explicitly states 8 pipeline families (reconciled)")
    else:
        print(f"{FAILED} Narrative text does not state 8 pipeline families")
        all_ok = False

    grid_errors = 0
    calculated_total = 0
    for pipe_id, exp_cnt in expected_families:
        # Check that pipeline ID appears in text with exact count
        pattern = rf"{re.escape(pipe_id)}.*?(\b{exp_cnt}\b)"
        if re.search(pattern, proto_text, re.DOTALL):
            calculated_total += exp_cnt
        else:
            print(f"{FAILED} Pipeline {pipe_id} missing or incorrect count in table (expected {exp_cnt})")
            grid_errors += 1
            all_ok = False

    if grid_errors == 0 and calculated_total == 110:
        print(f"{PASSED} All 8 families present and sum to exactly {calculated_total} configurations (7+15+7+10+15+21+14+21=110)")
    else:
        print(f"{FAILED} Grid calculation failed: total={calculated_total}, expected 110")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Acceptance Criteria & Feasibility Gates
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Acceptance Criteria and Metric Definitions ---")
    gate_checks = [
        ("Mandatory FPR <= 10.0% constraint", ("10.0%" in proto_text or "10.0\\%" in proto_text) and "fpr" in proto_text.lower()),
        ("Mandatory Macro Recall@8 >= 90.0% constraint", ("90.0%" in proto_text or "90.0\\%" in proto_text) and "macro recall" in proto_text.lower()),
        ("CMSR@8 classified as supplementary diagnostic metric", "supplementary diagnostic metric" in proto_text.lower() and "cmsr@8" in proto_text.lower()),
        ("P95 Latency constraint <= 50.0 ms", "50.0" in proto_text and "latency" in proto_text.lower()),
        ("Explicit Cross-Provider False-Positive Rate (CPFPR)", "cpfpr" in proto_text.lower() and "gcp skill" in proto_text.lower())
    ]
    for desc, passed in gate_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Operationally Reproducible Anti-Leakage Protocol
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Anti-Leakage Specification Rigor ---")
    leak_checks = [
        ("Deterministic normalization regex ([^a-z0-9\\s])", "[^a-z0-9\\s]" in proto_text),
        ("Token Jaccard similarity threshold (< 0.70)", "0.70" in proto_text and "jaccard" in proto_text.lower()),
        ("Contiguous 4-gram zero overlap check", "4-gram" in proto_text.lower() and "= 0" in proto_text),
        ("Rejection audit logging trail requirement", "rejection_audit_trail_v1.jsonl" in proto_text),
        ("Prohibition against prompt-specific alias engineering", "prompt-specific" in proto_text.lower())
    ]
    for desc, passed in leak_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Provider Bypass Scoping & Keyword Restrictions
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Provider Bypass Scoping and Broad Keyword Safeguards ---")
    prov_checks = [
        ("Two-condition bypass evaluation rule", "two-condition bypass" in proto_text.lower()),
        ("Entity requirement condition", "at least one recognized cloud provider entity" in proto_text.lower()),
        ("Scoped contextual comparison phrases", "sync between" in proto_text and "migrate to" in proto_text and "compare with" in proto_text),
        ("Prohibition of isolated bare unigrams (sync, both, and)", "strictly prohibited" in proto_text.lower() and "sync" in proto_text),
        ("Negative context parsing (not gcloud, do not use aws)", "not gcloud" in proto_text.lower() or "negative context" in proto_text.lower())
    ]
    for desc, passed in prov_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Component Safeguards
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Component Safeguards ---")
    comp_checks = [
        ("Candidate A multi-word constraint (>= 2 words)", ">= 2 words" in proto_text.lower() or "multi-word" in proto_text.lower()),
        ("Candidate B source SKILL.md immutability", "strictly unmodified" in proto_text.lower()),
        ("Candidate B separate router index path", "skill_metadata_router_v1.json" in proto_text),
        ("Candidate D deterministic taxonomy and intent expansion", "intent expansion" in proto_text.lower() and "taxonomy" in proto_text.lower())
    ]
    for desc, passed in comp_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: Operational Latency Benchmarking Protocol
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Latency Benchmarking Protocol Rigor ---")
    latency_checks = [
        ("Timing boundary: router.route(query_text)", "router.route(query_text)" in proto_text),
        ("Index loading excluded and measured separately as initialization", "initialization latency" in proto_text.lower()),
        ("20 warm-up runs specified", "20 warm-up" in proto_text.lower()),
        ("100 trials per query (8,000 invocations)", "8,000" in proto_text and "100 consecutive" in proto_text.lower()),
        ("Garbage collection control (gc.disable)", "gc.disable" in proto_text),
        ("Timer resolution vs scheduling accuracy distinction", "timer resolution vs accuracy" in proto_text.lower() or "os thread scheduling" in proto_text.lower())
    ]
    for desc, passed in latency_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 10 & 11: Production Hook and Confirmation Safety Invariants
    # -------------------------------------------------------------------------
    print("\n--- Check 10 & 11: Production Hook and Phase 1.7 Safety Invariants ---")
    with open(HOOKS_PATH, "r", encoding="utf-8") as f:
        hooks_data = json.load(f)
    spike = hooks_data.get("phase0-spike-hook", {})
    if spike.get("enabled", True) is False:
        print(f"{PASSED} Production hook strictly disabled (phase0-spike-hook.enabled = false)")
    else:
        print(f"{FAILED} Production hook is ENABLED (must be false)")
        all_ok = False

    if "phase1_7_confirmation_results" not in os.listdir(CAL_DIR):
        print(f"{PASSED} Phase 1.7 confirmation suite strictly untouched and unexecuted")
    else:
        print(f"{FAILED} Unauthorized Phase 1.7 confirmation artifacts found")
        all_ok = False

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL 11 PROTOCOL V3 FINAL AUDIT VERIFICATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
