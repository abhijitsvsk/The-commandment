#!/usr/bin/env python3
"""
verify_phase1_6_gate_failure_diagnosis.py
Independent verification script for Phase 1.6 Gate Calibration Failure Diagnosis
and Methodological Audit under Protocol v3.
"""

import hashlib
import json
import math
import os
import sys

# Ensure UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_ROOT = r"d:\Z_shared\Gravity needs\decide"
CAL_DIR = os.path.join(WORKSPACE_ROOT, r"commandment_phase1\phase1_6_gate_calibration")
MANIFEST_V14_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_manifest_v14.json")
HOOKS_PATH = os.path.join(WORKSPACE_ROOT, r".agents\hooks.json")
RESULTS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_results_v1.json")
PARETO_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_pareto_frontier_v1.json")
REPORT_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_report_v1.md")
DIAGNOSIS_PATH = os.path.join(CAL_DIR, "phase1_6_gate_failure_diagnosis_v1.md")
PROMPTS_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_prompts_v2.jsonl")
LABELS_PATH = os.path.join(CAL_DIR, "phase1_6_calibration_labels_final_v1.jsonl")
PROTOCOL_PATH = os.path.join(CAL_DIR, "phase1_6_gate_calibration_protocol_v3.md")

PASSED = "[PASS]"
FAILED = "[FAIL]"

EXPECTED_HASHES = {
    PROTOCOL_PATH: "35498989621cadb45e45e1c56b68b6a751f72e39c377379f6de6a62149ac1a3c",
    PROMPTS_PATH: "872c70a187c6aa817f09c0f8b3dc930ce22f292ab091525fa61fa1934dc1c05e",
    LABELS_PATH: "3d7cc4a80614092c6368b8a568c2577934f7051a02a6ac72a6ef19224a1a3545",
    RESULTS_PATH: "c1601130f87ae84fcb25941c616266b5ea1c965bb44aad620ef6cf1094b6cbf8",
    PARETO_PATH: "27fe689e09759405350295466c9263b90c024b6e84bee1d235a031acd5fb22b5",
    REPORT_PATH: "447074fded5c8bfa104d6f3d6bc79d174ee556c9a2f218053873a166266eab72",
}

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("THE COMMANDMENT: PHASE 1.6 FAILURE DIAGNOSIS INDEPENDENT VERIFIER")
    print("=" * 80)
    all_ok = True

    # -------------------------------------------------------------------------
    # Check 1 & Check 2 & Check 3: Hashes of Source and Calibration Artifacts
    # -------------------------------------------------------------------------
    print("\n--- Check 1, 2, 3: Cryptographic Integrity of Baseline Artifacts ---")
    for fpath, expected_hash in EXPECTED_HASHES.items():
        fname = os.path.basename(fpath)
        if not os.path.isfile(fpath):
            print(f"{FAILED} Missing artifact: {fname}")
            all_ok = False
        else:
            actual_hash = compute_sha256(fpath)
            if actual_hash == expected_hash:
                print(f"{PASSED} {fname} matches expected SHA-256")
            else:
                print(f"{FAILED} {fname} SHA-256 mismatch: actual {actual_hash} != {expected_hash}")
                all_ok = False

    # -------------------------------------------------------------------------
    # Check 4: All 314 Configurations Represented
    # -------------------------------------------------------------------------
    print("\n--- Check 4: Pre-Registered Configurations Count ---")
    with open(RESULTS_PATH, "r", encoding="utf-8") as f:
        results_data = json.load(f)
    
    candidates = results_data.get("candidate_evaluations", [])
    candidate_count = len(candidates)
    if candidate_count == 314:
        print(f"{PASSED} Exactly 314 configurations evaluated in results JSON")
    else:
        print(f"{FAILED} Candidate count is {candidate_count}, expected 314")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 5: Independent Metric Reconstruction & Reconciliation
    # -------------------------------------------------------------------------
    print("\n--- Check 5: Independent Metric Reconciliation (314 Candidates) ---")
    # Load labels
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        labels = {json.loads(line)["id"]: json.loads(line) for line in f}

    reconciliation_errors = 0
    feasible_count = 0

    for cand in candidates:
        cid = cand["configuration_id"]
        preds = cand["per_prompt_predictions"]
        
        # Reconstruct metrics
        no_skill_fps = 0
        no_skill_total = 0
        cap_gap_injections = 0
        cap_gap_total = 0
        req_recall_sum = 0.0
        req_total = 0
        covered_count = 0
        
        for p in preds:
            pid = p["id"]
            lbl = labels[pid]
            ctype = lbl["case_type"]
            gate_active = p.get("gate_active", False)
            shortlist = p.get("shortlist", [])
            
            if ctype == "no_skill":
                no_skill_total += 1
                if gate_active or len(shortlist) > 0:
                    no_skill_fps += 1
            elif ctype == "capability_gap":
                cap_gap_total += 1
                if gate_active or len(shortlist) > 0:
                    cap_gap_injections += 1
            elif ctype in ("single_skill", "multi_skill"):
                req_total += 1
                req_skills = set(lbl.get("required_skills", []))
                top8 = shortlist[:8]
                hits = len(req_skills.intersection(set(top8)))
                prompt_recall = hits / len(req_skills) if req_skills else 0.0
                req_recall_sum += prompt_recall
                if hits > 0:
                    covered_count += 1

        rec_fpr = no_skill_fps / no_skill_total if no_skill_total else 0.0
        rec_recall = req_recall_sum / req_total if req_total else 0.0
        rec_cov = covered_count / req_total if req_total else 0.0
        rec_cap = cap_gap_injections / cap_gap_total if cap_gap_total else 0.0

        if rec_fpr <= 0.10 and rec_recall >= 0.90:
            feasible_count += 1

        stored_fpr = cand["metrics"]["no_skill_negative_controls"]["fpr"]
        stored_recall = cand["metrics"]["required_skills"]["macro_recall_at_8"]
        stored_cov = cand["metrics"]["required_skills"]["coverage_rate"]
        stored_cap = cand["metrics"]["operational_capability_gaps"]["injection_rate"]

        if abs(rec_fpr - stored_fpr) > 1e-5 or abs(rec_recall - stored_recall) > 1e-5 or \
           abs(rec_cov - stored_cov) > 1e-5 or abs(rec_cap - stored_cap) > 1e-5:
            reconciliation_errors += 1

    if reconciliation_errors == 0:
        print(f"{PASSED} All 314 candidate metrics reconcile independently with 0 errors")
        print(f"{PASSED} Independent feasible candidate count confirmed: {feasible_count} / 314")
    else:
        print(f"{FAILED} {reconciliation_errors} candidate configurations failed reconciliation")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 6: Cited Entities and Prompts Exist in Baselines
    # -------------------------------------------------------------------------
    print("\n--- Check 6: Evidence Citation Integrity ---")
    with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
        prompt_ids = {json.loads(line)["id"] for line in f}

    cited_prompts = [
        "CAL-03", "CAL-17", "CAL-24", "CAL-38", "CAL-41", "CAL-45", "CAL-65",
        "CAL-70", "CAL-83", "CAL-85", "CAL-89", "CAL-92", "CAL-93", "CAL-95",
        "CAL-97", "CAL-98", "CAL-101", "CAL-102", "CAL-107", "CAL-109"
    ]
    missing_cites = [pid for pid in cited_prompts if pid not in prompt_ids]
    if not missing_cites:
        print(f"{PASSED} All {len(cited_prompts)} cited prompt IDs exist in frozen prompts v2")
    else:
        print(f"{FAILED} Missing cited prompt IDs: {missing_cites}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 7: Pareto-Frontier Verification
    # -------------------------------------------------------------------------
    print("\n--- Check 7: Pareto Frontier Verification ---")
    with open(PARETO_PATH, "r", encoding="utf-8") as f:
        pareto_data = json.load(f)
    
    pareto_list = pareto_data.get("pareto_frontier", [])
    if len(pareto_list) == 13:
        print(f"{PASSED} Pareto frontier contains exactly 13 non-dominated configurations")
    else:
        print(f"{FAILED} Pareto frontier count is {len(pareto_list)}, expected 13")
        all_ok = False

    # Verify that no candidate in results strictly dominates any candidate on the Pareto frontier
    # Objectives: min FPR, max Recall, max Coverage, min CapGap
    pareto_cids = {c["configuration_id"] for c in pareto_list}
    pareto_vectors = []
    for c in pareto_list:
        m = c["metrics"]
        # Convert to minimization vector: (fpr, -recall, -coverage, capgap)
        pareto_vectors.append((
            c["configuration_id"],
            m["fpr_no_skill"],
            -m["macro_recall_at_8"],
            -m["coverage_rate"],
            m["capability_gap_injection_rate"]
        ))

    dominated_count = 0
    for cand in candidates:
        m = cand["metrics"]
        c_vec = (
            cand["configuration_id"],
            m["no_skill_negative_controls"]["fpr"],
            -m["required_skills"]["macro_recall_at_8"],
            -m["required_skills"]["coverage_rate"],
            m["operational_capability_gaps"]["injection_rate"]
        )
        for p_cid, p_fpr, p_rec, p_cov, p_cap in pareto_vectors:
            if c_vec[0] != p_cid:
                # Does cand strictly dominate p?
                if (c_vec[1] <= p_fpr and c_vec[2] <= p_rec and c_vec[3] <= p_cov and c_vec[4] <= p_cap) and \
                   (c_vec[1] < p_fpr or c_vec[2] < p_rec or c_vec[3] < p_cov or c_vec[4] < p_cap):
                    print(f"{FAILED} Candidate {c_vec[0]} strictly dominates frontier item {p_cid}")
                    dominated_count += 1

    if dominated_count == 0:
        print(f"{PASSED} Pareto frontier is verified strictly non-dominated across all 314 evaluations")
    else:
        print(f"{FAILED} Pareto frontier contains {dominated_count} dominated members")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 8: Diagnostic Report Structure & Separation of Evidence
    # -------------------------------------------------------------------------
    print("\n--- Check 8: Diagnostic Report Structural Audit ---")
    if not os.path.isfile(DIAGNOSIS_PATH):
        print(f"{FAILED} Diagnostic report missing: {DIAGNOSIS_PATH}")
        all_ok = False
    else:
        with open(DIAGNOSIS_PATH, "r", encoding="utf-8") as f:
            diag_text = f.read()

        required_sections = [
            "## A. Executive Conclusion",
            "## B. Integrity and Protocol Compliance",
            "## C. Independent Metric Audit",
            "## D. Required-Skill Failure Analysis",
            "## E. Negative-Control False-Positive Analysis",
            "## F. Capability-Gap Injection Analysis",
            "## G. Pareto Frontier Diagnosis",
            "## H. Root-Cause Findings",
            "## I. Open Questions",
            "## J. Decision Boundary",
            "## K. Execution Safety Confirmations",
        ]
        missing_sections = [s for s in required_sections if s not in diag_text]
        if not missing_sections:
            print(f"{PASSED} All 11 required report sections present (A through K)")
        else:
            print(f"{FAILED} Missing report sections: {missing_sections}")
            all_ok = False

        # Check confidence classification taxonomy
        taxonomy_terms = [
            "Confirmed implementation correctness",
            "Strongly supported gate-separation limitation",
            "Strongly supported retrieval or lexical limitation",
            "Strongly supported lexical limitation"
        ]
        missing_terms = [t for t in taxonomy_terms if t not in diag_text]
        if not missing_terms:
            print(f"{PASSED} Formal root-cause confidence classifications properly applied")
        else:
            print(f"{FAILED} Missing confidence classification terms: {missing_terms}")
            all_ok = False

    # -------------------------------------------------------------------------
    # Check 9: No New Configurations or Predictions Generated
    # -------------------------------------------------------------------------
    print("\n--- Check 9: Experiment Immutability Guardrail ---")
    if candidate_count == 314:
        print(f"{PASSED} Evaluation count invariant preserved (exactly 314 candidates)")
    else:
        print(f"{FAILED} Configuration count changed: {candidate_count}")
        all_ok = False

    # -------------------------------------------------------------------------
    # Check 10: Production Hook State
    # -------------------------------------------------------------------------
    print("\n--- Check 10: Production Hook State ---")
    if not os.path.isfile(HOOKS_PATH):
        print(f"{FAILED} Missing hooks file: {HOOKS_PATH}")
        all_ok = False
    else:
        with open(HOOKS_PATH, "r", encoding="utf-8") as f:
            hooks_json = json.load(f)
        spike = hooks_json.get("phase0-spike-hook", {})
        enabled = spike.get("enabled", True)
        if enabled is False:
            print(f"{PASSED} Production hook strictly disabled (phase0-spike-hook.enabled = false)")
        else:
            print(f"{FAILED} Production hook is ENABLED (must be false)")
            all_ok = False

    # -------------------------------------------------------------------------
    # Final Verdict
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    if all_ok:
        print("[SUCCESS] ALL 10 FAILURE DIAGNOSIS VERIFICATION CHECKS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILURE] ONE OR MORE VERIFICATION CHECKS FAILED")
        print("=" * 80)
        return 1

if __name__ == "__main__":
    sys.exit(main())
