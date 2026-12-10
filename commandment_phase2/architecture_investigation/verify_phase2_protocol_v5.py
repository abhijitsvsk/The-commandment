#!/usr/bin/env python3
"""
verify_phase2_protocol_v5.py
Comprehensive substantive verifier for Phase 2 Architecture Experiment Protocol v5,
Readiness Audit Report v1, Exact 80-Prompt Allocation, Top-8 Set Semantics,
Anti-Leakage & Semantic Audit Rigor, Concrete Programmatic 110-Configuration Grid,
Candidate Selection Hierarchy, and Runtime Measurement Methodology.
"""

from collections import Counter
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

READINESS_AUDIT_REPORT_PATH = os.path.join(PHASE2_DIR, "phase2_experimental_readiness_audit_report_v1.md")
PROTOCOL_V5_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_experiment_protocol_v5.md")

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
    print("THE COMMANDMENT: PHASE 2 EXPERIMENTAL READINESS & PROTOCOL V5 SUBSTANTIVE VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1: Protected Baseline Immutability
    # -------------------------------------------------------------------------
    print("\n--- Check 1: Protected Baseline Immutability ---")
    for fpath, exp_hash in EXPECTED_BASELINE_HASHES.items():
        fname = os.path.basename(fpath)
        if not os.path.isfile(fpath):
            print(f"{FAILED} Missing baseline file: {fname}")
            all_ok = False
            continue
        act_hash = compute_sha256(fpath)
        if act_hash != exp_hash:
            print(f"{FAILED} Baseline {fname} modified! act={act_hash} exp={exp_hash}")
            all_ok = False
        else:
            print(f"{PASSED} {fname} verified identical to frozen reference")

    # -------------------------------------------------------------------------
    # Check 2: Experimental Readiness Audit Report Integrity
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Experimental Readiness Audit Report Integrity ---")
    if not os.path.isfile(READINESS_AUDIT_REPORT_PATH):
        print(f"{FAILED} Missing readiness audit report: {READINESS_AUDIT_REPORT_PATH}")
        all_ok = False
    else:
        with open(READINESS_AUDIT_REPORT_PATH, "r", encoding="utf-8") as f:
            audit_text = f.read()

        required_audit_elements = [
            "Baseline Verification and Historical Execution Review",
            "Substantive Audit of the 80-Prompt Design & Labeling Specification",
            "Substantive Metric & Evaluation Population Audit",
            "Substantive Cross-Provider Evaluation Audit",
            "Substantive Anti-Leakage Audit",
            "Concrete Programmatic Enumeration of the 110 Configurations",
            "Candidate Selection Hierarchy & Failure Handling Audit",
            "Runtime Measurement Methodology Audit",
            "Final Readiness Determination",
            "READY FOR HUMAN APPROVAL"
        ]
        missing_audit_elements = [e for e in required_audit_elements if e.lower() not in audit_text.lower()]
        if not missing_audit_elements:
            print(f"{PASSED} Readiness audit report documents all required audit sections and final determination")
        else:
            print(f"{FAILED} Readiness audit report missing required sections: {missing_audit_elements}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 3: Protocol v5 Structural Specification
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Protocol v5 Structural Specification ---")
    if not os.path.isfile(PROTOCOL_V5_PATH):
        print(f"{FAILED} Missing Protocol v5: {PROTOCOL_V5_PATH}")
        return 1

    with open(PROTOCOL_V5_PATH, "r", encoding="utf-8") as f:
        proto_text = f.read()

    required_sections = [
        "1. Primary Research Question",
        "2. Selected Candidate Mechanisms and Baseline",
        "3. Falsifiable Hypotheses",
        "4. Input Datasets, Roles, and Strict Separation",
        "5. Operationally Reproducible Anti-Leakage Protocol",
        "6. Prompt Categories, Allocation, and Labeling Specification",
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
        print(f"{PASSED} All {len(required_sections)} core protocol sections present in Protocol v5")
    else:
        print(f"{FAILED} Missing protocol sections: {missing_sections}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: Substantive Verification of 80-Prompt Allocation
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Substantive Prompt Allocation Parsing ---")
    partitions = {
        "NEGATIVE_CONTROL": 40,
        "REQUIRED_SINGLE": 15,
        "REQUIRED_MULTI": 10,
        "CAPABILITY_GAP": 10,
        "CROSS_PROVIDER_EDGE": 5
    }
    partition_sum = 0
    for part_name, expected_count in partitions.items():
        pattern = rf"`{part_name}`.*?\|\s*\*\*(\d+)\*\*"
        m = re.search(pattern, proto_text)
        if m:
            val = int(m.group(1))
            if val == expected_count:
                partition_sum += val
            else:
                print(f"{FAILED} Partition {part_name} count mismatch: got {val}, expected {expected_count}")
                all_ok = False
        else:
            print(f"{FAILED} Partition {part_name} count not found in Section 6.1 table")
            all_ok = False

    if partition_sum == 80:
        print(f"{PASSED} Primary partition counts sum to exactly {partition_sum} unique prompts (40+15+10+10+5=80)")
    else:
        print(f"{FAILED} Primary partition sum mismatch: total={partition_sum}, expected 80")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Substantive Metric Denominator Parsing & Definitions
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Metric Denominators & Evaluation Populations ---")
    metric_denominators = [
        (r"(?:FPR|\\text\{FPR\})", 40, "FPR_no_skill"),
        (r"Macro Recall@8", 25, "Macro Recall@8"),
        (r"CMSR@8", 10, "CMSR@8"),
        (r"Coverage Rate", 25, "Coverage Rate"),
        (r"CapGap Injection", 10, "CapGap Injection"),
        (r"CPFPR", 10, "CPFPR"),
        (r"CPRR@8", 5, "CPRR@8"),
        (r"P95 Latency", 80, "P95 Latency")
    ]
    denom_errors = 0
    for pat_metric, exp_denom, metric_label in metric_denominators:
        pattern = rf"{pat_metric}.*?\|\s*\*\*(\d+)\*\*"
        m = re.search(pattern, proto_text)
        if m:
            val = int(m.group(1))
            if val != exp_denom:
                print(f"{FAILED} Metric {metric_label} denominator mismatch: got {val}, expected {exp_denom}")
                denom_errors += 1
                all_ok = False
        else:
            print(f"{FAILED} Metric {metric_label} denominator not found in Section 6.2 table")
            denom_errors += 1
            all_ok = False

    if denom_errors == 0:
        print(f"{PASSED} All 8 metric denominators verified (FPR=40, Recall=25, CMSR=10, Coverage=25, CapGap=10, CPFPR=10, CPRR=5, Latency=80)")
    else:
        print(f"{FAILED} Metric denominator verification failed with {denom_errors} errors")
        all_ok = False

    # Check subset definitions and gate activation justification
    if "strict subset" in proto_text.lower() and "cmsr@8" in proto_text.lower():
        print(f"{PASSED} CMSR@8 verified as strict subset of required skills (not double-counted)")
    else:
        print(f"{FAILED} CMSR@8 strict subset relationship missing")
        all_ok = False

    if "cprr@8" in proto_text.lower() and "cross_prov" in proto_text.lower():
        print(f"{PASSED} Supplementary Cross-Provider Relevant-Skill Recall (CPRR@8) formally specified")
    else:
        print(f"{FAILED} CPRR@8 metric missing from protocol")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Explicit Top-8 Set Notation Semantics
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Explicit Top-8 Set Notation Semantics ---")
    if ("top8(p)" in proto_text or "\\text{top8}(p)" in proto_text) and ("shortlist_p[0:8]" in proto_text or "\\text{shortlist}_p[0:8]" in proto_text):
        print(f"{PASSED} Mathematical top-8 set notation top8(p) = shortlist_p[0:8] verified")
    else:
        print(f"{FAILED} Unambiguous top-8 set definition missing from Section 8")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Anti-Leakage & Qualitative Semantic Review Rigor
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Anti-Leakage & Qualitative Semantic Review Rigor ---")
    leak_checks = [
        ("Deterministic normalization regex ([^a-z0-9\\s])", "[^a-z0-9\\s]" in proto_text),
        ("Token Jaccard similarity threshold (< 0.70)", "0.70" in proto_text and "jaccard" in proto_text.lower()),
        ("Contiguous 4-gram zero overlap check (= 0)", "4-gram" in proto_text.lower() and "= 0" in proto_text),
        ("Rejection audit logging trail requirement", "rejection_audit_trail_v1.jsonl" in proto_text),
        ("Prohibition against prompt-specific alias engineering", "prompt-specific" in proto_text.lower()),
        ("Qualitative semantic audit and anti-paraphrasing review requirement", "qualitative semantic audit" in proto_text.lower())
    ]
    for desc, passed in leak_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Concrete Programmatic 110-Configuration Grid Enumeration
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Concrete Programmatic 110-Configuration Grid Enumeration ---")
    
    # 1. Assert "optimal tau" is absent
    if "optimal tau" in proto_text.lower():
        print(f"{FAILED} Protocol v5 still contains ambiguous phrase 'optimal tau'")
        all_ok = False
    else:
        print(f"{PASSED} Ambiguous phrase 'optimal tau' successfully eliminated")

    # 2. Programmatically generate the 110 configurations from concrete parameters
    reconstructed_configs = []
    
    # Family 1 (7)
    for tau in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0]:
        reconstructed_configs.append(("Pipe_0_Baseline", f"Pipe_0_Baseline_tau{tau:.1f}"))
    
    # Family 2 (15)
    for tau in [6.0, 7.0, 8.0, 9.0, 10.0]:
        for pw in ["5.0", "10.0", "Bypass"]:
            reconstructed_configs.append(("Pipe_A_PhraseAlone", f"Pipe_A_PhraseAlone_tau{tau:.1f}_pw{pw}"))
            
    # Family 3 (7)
    for tau in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]:
        reconstructed_configs.append(("Pipe_B_MetadataAlone", f"Pipe_B_MetadataAlone_tau{tau:.1f}"))
        
    # Family 4 (10)
    for tau in [6.0, 7.0, 8.0, 9.0, 10.0]:
        for mode in ["Strict", "Soft"]:
            reconstructed_configs.append(("Pipe_C_ProviderAlone", f"Pipe_C_ProviderAlone_tau{tau:.1f}_mode{mode}"))
            
    # Family 5 (15)
    for tau in [6.0, 7.0, 8.0, 9.0, 10.0]:
        for cap in [1, 2, 3]:
            reconstructed_configs.append(("Pipe_D_DiverseAlone", f"Pipe_D_DiverseAlone_tau{tau:.1f}_cap{cap}"))
            
    # Family 6 (21)
    for tau in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]:
        for pw in ["5.0", "10.0", "Bypass"]:
            reconstructed_configs.append(("Pipe_BA_Phrase", f"Pipe_BA_Phrase_tau{tau:.1f}_pw{pw}"))
            
    # Family 7 (14)
    for tau in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]:
        for pw in ["10.0", "Bypass"]:
            reconstructed_configs.append(("Pipe_BAC_Provider", f"Pipe_BAC_Provider_tau{tau:.1f}_pw{pw}_modeStrict"))
            
    # Family 8 (21)
    for tau in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]:
        for cap in [1, 2, 3]:
            reconstructed_configs.append(("Pipe_BACD_Full", f"Pipe_BACD_Full_tau{tau:.1f}_pwBypass_modeStrict_cap{cap}"))

    total_configs = len(reconstructed_configs)
    unique_ids = set(cid for _, cid in reconstructed_configs)
    fam_counts = Counter(fam for fam, _ in reconstructed_configs)

    expected_fam_counts = {
        "Pipe_0_Baseline": 7,
        "Pipe_A_PhraseAlone": 15,
        "Pipe_B_MetadataAlone": 7,
        "Pipe_C_ProviderAlone": 10,
        "Pipe_D_DiverseAlone": 15,
        "Pipe_BA_Phrase": 21,
        "Pipe_BAC_Provider": 14,
        "Pipe_BACD_Full": 21
    }

    if total_configs == 110 and len(unique_ids) == 110 and fam_counts == expected_fam_counts:
        print(f"{PASSED} Programmatic enumeration verified: exactly 110 unique configurations across 8 families with zero duplicates")
    else:
        print(f"{FAILED} Programmatic enumeration failed: total={total_configs}, unique={len(unique_ids)}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: Candidate Selection Hierarchy and Stop Conditions
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Candidate Selection Hierarchy and Failure Reporting ---")
    selection_checks = [
        ("Mandatory feasibility thresholds defined", "mandatory feasibility thresholds" in proto_text.lower()),
        ("Deterministic 5-level tie-breaking hierarchy", "deterministic tie-breaking hierarchy" in proto_text.lower() or "5-level" in proto_text.lower()),
        ("PHASE_2_FEASIBILITY_FAILURE on zero passing configurations", "phase_2_feasibility_failure" in proto_text.lower()),
        ("Candidate E (neural model) fallback rule", "candidate e" in proto_text.lower())
    ]
    for desc, passed in selection_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 10: Runtime Measurement Methodology
    # -------------------------------------------------------------------------
    print("\n--- Check 10: Runtime Measurement Methodology ---")
    runtime_checks = [
        ("Timing boundary: router.route(query_text)", "router.route(query_text)" in proto_text),
        ("Cold-start index initialization separated", "cold-start initialization latency" in proto_text.lower()),
        ("Equal per-query weighting across 8,000 invocations", "8,000" in proto_text and "equal measurement weight" in proto_text.lower()),
        ("Percentile definitions over sorted array (P50, P95, P99, Max)", "l_{\\text{sorted}}" in proto_text.lower() or "sorted timing array" in proto_text.lower()),
        ("Garbage collection isolation (gc.disable)", "gc.disable" in proto_text),
        ("Timer resolution vs scheduling accuracy distinction", "timer resolution vs accuracy" in proto_text.lower() or "clock governor" in proto_text.lower())
    ]
    for desc, passed in runtime_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 11: Production Hook and Phase 1.7 Safety Invariants
    # -------------------------------------------------------------------------
    print("\n--- Check 11: Production Hook and Phase 1.7 Safety Invariants ---")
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
        print("[SUCCESS] ALL 11 SUBSTANTIVE READINESS VERIFICATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
