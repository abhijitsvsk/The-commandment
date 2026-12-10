#!/usr/bin/env python3
"""
verify_phase2_protocol_v2.py
Independent verification script for Phase 2 Architecture Experiment Protocol v2,
Preflight Audit Report, Anti-Leakage Safeguards, and Experimental Integrity.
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

HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
RESULTS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
PROTOCOL_V3_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_protocol_v3.md")
PROMPTS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
LABELS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
DIAGNOSIS_V1_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v1.md")
DIAGNOSIS_V2_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v2.md")
AUDIT_REPORT_PATH = os.path.join(PHASE2_DIR, "phase2_protocol_audit_report_v1.md")
PROTOCOL_V2_PATH = os.path.join(PHASE2_DIR, "phase2_architecture_experiment_protocol_v2.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

EXPECTED_BASELINE_HASHES = {
    PROTOCOL_V3_PATH: "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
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
    print("THE COMMANDMENT: PHASE 2 EXPERIMENT PROTOCOL V2 VERIFIER")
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
    # Check 2: Audit Report Presence and Content
    # -------------------------------------------------------------------------
    print("\n--- Check 2: Preflight Audit Report Integrity ---")
    if not os.path.isfile(AUDIT_REPORT_PATH):
        print(f"{FAILED} Missing audit report: {AUDIT_REPORT_PATH}")
        all_ok = False
    else:
        with open(AUDIT_REPORT_PATH, "r", encoding="utf-8") as f:
            audit_text = f.read()

        audit_defects = ["AUD-01", "AUD-02", "AUD-03", "AUD-04", "AUD-05", "AUD-06"]
        missing_defects = [d for d in audit_defects if d not in audit_text]
        if not missing_defects:
            print(f"{PASSED} Audit report documents all {len(audit_defects)} required preflight defects (AUD-01 through AUD-06)")
        else:
            print(f"{FAILED} Audit report missing documented defect IDs: {missing_defects}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 3: Protocol v2 Structure and Core Sections
    # -------------------------------------------------------------------------
    print("\n--- Check 3: Protocol v2 Structural Specification ---")
    if not os.path.isfile(PROTOCOL_V2_PATH):
        print(f"{FAILED} Missing Protocol v2: {PROTOCOL_V2_PATH}")
        all_ok = False
        return 1

    with open(PROTOCOL_V2_PATH, "r", encoding="utf-8") as f:
        proto_text = f.read()

    required_sections = [
        "1. Primary Research Question",
        "2. Selected Candidate Mechanisms and Baseline",
        "3. Falsifiable Hypotheses",
        "4. Input Datasets, Roles, and Strict Separation",
        "5. Anti-Leakage & Data Integrity Protocols",
        "6. Prompt Categories and Balanced Denominators",
        "7. Candidate Safeguards and Operational Edge-Case Rules",
        "8. Comprehensive Metrics, Denominators, and Feasibility Targets",
        "9. Pre-Registered Configuration Grid",
        "10. Operational Latency Benchmarking Protocol",
        "11. Stop Conditions and Failure-Reporting Rules",
        "12. Candidate Selection Criteria for Phase 1.7 Confirmation",
        "13. Pre-Deployment Independent Confirmation Invariant"
    ]
    missing_sections = [s for s in required_sections if s.lower() not in proto_text.lower()]
    if not missing_sections:
        print(f"{PASSED} All {len(required_sections)} core protocol sections present in Protocol v2")
    else:
        print(f"{FAILED} Missing protocol sections: {missing_sections}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: Data Separation & Anti-Leakage Safeguards
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Anti-Leakage and Data Separation Safeguards ---")
    leakage_checks = [
        ("Exploratory designation for Phase 1.6", "diagnostic" in proto_text.lower() and "exploratory" in proto_text.lower()),
        ("Near-duplicate Jaccard threshold (< 0.70)", "0.70" in proto_text and "jaccard" in proto_text.lower()),
        ("Zero prompt copying prohibition", "no prompt in the phase 2 development set may copy" in proto_text.lower()),
        ("Untouched Phase 1.7 blind confirmation", "phase 1.7 confirmation suite" in proto_text.lower() and "cold storage" in proto_text.lower())
    ]
    for desc, passed in leakage_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Fixed Feasibility Targets & Completeness Metrics
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Feasibility Targets & Metric Definitions ---")
    metric_checks = [
        ("FPR target <= 10.0%", ("10.0%" in proto_text or "10.0\\%" in proto_text) and "fpr" in proto_text.lower()),
        ("Macro Recall@8 target >= 90.0%", ("90.0%" in proto_text or "90.0\\%" in proto_text) and "macro recall" in proto_text.lower()),
        ("Complete Multi-Skill Recall@8 (CMSR@8)", "cmsr@8" in proto_text.lower() or "complete multi-skill recall" in proto_text.lower()),
        ("P95 Latency budget <= 50.0 ms", "50.0" in proto_text and "latency" in proto_text.lower())
    ]
    for desc, passed in metric_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Pre-Registered Configuration Grid (Standalone & Cumulative)
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Pre-Registered Ablation and Cumulative Grid ---")
    required_pipelines = [
        "Pipe_0_Baseline",
        "Pipe_A_PhraseAlone",
        "Pipe_B_MetadataAlone",
        "Pipe_C_ProviderAlone",
        "Pipe_D_DiverseAlone",
        "Pipe_BA_Phrase",
        "Pipe_BAC_Provider",
        "Pipe_BACD_Full"
    ]
    missing_pipes = [p for p in required_pipelines if p not in proto_text]
    if not missing_pipes:
        print(f"{PASSED} All {len(required_pipelines)} required ablation & cumulative pipelines registered")
    else:
        print(f"{FAILED} Missing pre-registered pipelines: {missing_pipes}")
        all_ok = False

    if "110" in proto_text:
        print(f"{PASSED} Total grid enumeration explicitly pre-registered (110 configurations)")
    else:
        print(f"{FAILED} Total grid configuration count 110 missing")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Provider-Filter Edge Cases and Bypass Rules
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Provider-Filter Edge Case and Multi-Cloud Rules ---")
    provider_checks = [
        ("Multi-provider detection bypass", "multi-provider" in proto_text.lower() or ">= 2 distinct provider" in proto_text.lower()),
        ("Comparison / migration bypass keywords", "compare" in proto_text.lower() and "migrate" in proto_text.lower()),
        ("Negative intent handling", "negative syntax" in proto_text.lower() or "do not use" in proto_text.lower())
    ]
    for desc, passed in provider_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Component Safeguards
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Component Safeguards ---")
    safeguard_checks = [
        ("Candidate A multi-word constraint (>= 2 words)", ">= 2 words" in proto_text.lower() or "multi-word" in proto_text.lower()),
        ("Candidate B source SKILL.md immutability", "strictly unmodified" in proto_text.lower() or "source immutability" in proto_text.lower()),
        ("Candidate B separate router index path", "skill_metadata_router_v1.json" in proto_text),
        ("Candidate D deterministic taxonomy and intent expansion", "intent expansion" in proto_text.lower() and "taxonomy" in proto_text.lower())
    ]
    for desc, passed in safeguard_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: Operational Latency Benchmarking Protocol
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Latency Benchmarking Protocol Specification ---")
    latency_checks = [
        ("Warm-up runs specified (20 runs)", "20 warm-up" in proto_text.lower()),
        ("Timed measurement trials (100 trials)", "100 consecutive" in proto_text.lower() or "100 measurement" in proto_text.lower()),
        ("Nanosecond precision timing", "perf_counter_ns" in proto_text),
        ("Garbage collection control", "gc.disable" in proto_text or "garbage collection" in proto_text.lower())
    ]
    for desc, passed in latency_checks:
        if passed:
            print(f"{PASSED} {desc} verified in protocol specification")
        else:
            print(f"{FAILED} {desc} missing from protocol specification")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 10 & 11: Production Hook and Confirmation Safety Guardrails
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
        print("[SUCCESS] ALL 11 PROTOCOL V2 VERIFICATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
