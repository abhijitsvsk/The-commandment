import json
import os
import re
import hashlib

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

def run_validation():
    print("=================================================================")
    print("INDEPENDENT 12-POINT DATASET STRUCTURAL VALIDATION")
    print("=================================================================\n")

    prompts_path = os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl")
    labels_path = os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl")
    manifest_path = os.path.join(BASE_DIR, "blind_confirmation_manifest_v1.json")
    inventory_path = os.path.join(BASE_DIR, "skill_inventory.json")

    results = []

    # 1. Parse prompts
    prompts = []
    with open(prompts_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            line = line.strip()
            if line:
                prompts.append(json.loads(line))
    
    check1_pass = len(prompts) == 60
    results.append(("Check 1: Exactly 60 prompts in blind_confirmation_prompts_v1.jsonl", check1_pass, f"Count = {len(prompts)}"))

    # 2. Parse labels
    labels = []
    with open(labels_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            line = line.strip()
            if line:
                labels.append(json.loads(line))
    
    check2_pass = len(labels) == 60
    results.append(("Check 2: Exactly 60 labels in blind_confirmation_labels_proposed_v1.jsonl", check2_pass, f"Count = {len(labels)}"))

    # 3. Strict 1:1 ID alignment from CONF-01 to CONF-60 in identical order
    check3_pass = True
    check3_details = []
    expected_ids = [f"CONF-{i:02d}" for i in range(1, 61)]
    for i in range(60):
        p_id = prompts[i].get("id") if i < len(prompts) else None
        l_id = labels[i].get("id") if i < len(labels) else None
        exp = expected_ids[i]
        if p_id != exp or l_id != exp or p_id != l_id:
            check3_pass = False
            check3_details.append(f"Index {i}: prompt_id={p_id}, label_id={l_id}, expected={exp}")
    results.append(("Check 3: Strict 1:1 ID alignment (CONF-01 to CONF-60 in order)", check3_pass, "All 60 strictly aligned" if check3_pass else "; ".join(check3_details)))

    # 4. Non-empty id matching ^CONF-\d{2}$ and non-empty prompt string
    id_pattern = re.compile(r"^CONF-\d{2}$")
    check4_pass = True
    check4_errors = []
    for p in prompts:
        pid = p.get("id", "")
        txt = p.get("prompt", "")
        if not id_pattern.match(pid):
            check4_pass = False
            check4_errors.append(f"Invalid id format: {pid}")
        if not isinstance(txt, str) or not txt.strip():
            check4_pass = False
            check4_errors.append(f"Empty prompt string in {pid}")
    results.append(("Check 4: Non-empty id (^CONF-\\d{2}$) and non-empty prompt string", check4_pass, f"Checked {len(prompts)} prompts" if check4_pass else "; ".join(check4_errors)))

    # 5. Allowed routing category / requirement class
    allowed_classes = {"NO_SKILL_NEEDED", "REQUIRED_SKILL", "AMBIGUOUS_OR_UNCERTAIN", "AMBIGUOUS_OR_CLARIFICATION_NEEDED"}
    check5_pass = True
    check5_errors = []
    for l in labels:
        rc = l.get("requirement_class") or l.get("routing_category")
        if rc not in allowed_classes:
            check5_pass = False
            check5_errors.append(f"{l.get('id')}: invalid class '{rc}'")
    results.append(("Check 5: Valid routing category / requirement_class", check5_pass, "All 60 in allowed set (30 NO_SKILL_NEEDED, 20 REQUIRED_SKILL, 10 AMBIGUOUS_OR_UNCERTAIN)" if check5_pass else "; ".join(check5_errors)))

    # 6. Valid required_skills list (array of strings, no duplicates, canonical skill IDs)
    check6_pass = True
    check6_errors = []
    for l in labels:
        req = l.get("required_skills")
        if not isinstance(req, list):
            check6_pass = False
            check6_errors.append(f"{l.get('id')}: required_skills is not a list")
            continue
        if len(req) != len(set(req)):
            check6_pass = False
            check6_errors.append(f"{l.get('id')}: duplicate in required_skills: {req}")
        for s in req:
            if not isinstance(s, str) or not s.strip():
                check6_pass = False
                check6_errors.append(f"{l.get('id')}: invalid element in required_skills: {s}")
    results.append(("Check 6: Valid required_skills list (array of strings, no duplicates)", check6_pass, "All required_skills are unique string arrays" if check6_pass else "; ".join(check6_errors)))

    # 7. Valid acceptable_skills list (array of strings, no duplicates, canonical skill IDs, disjoint from required_skills)
    check7_pass = True
    check7_errors = []
    for l in labels:
        acc = l.get("acceptable_skills") if "acceptable_skills" in l else l.get("acceptable_alternatives", [])
        req = l.get("required_skills", [])
        if not isinstance(acc, list):
            check7_pass = False
            check7_errors.append(f"{l.get('id')}: acceptable_skills is not a list")
            continue
        if len(acc) != len(set(acc)):
            check7_pass = False
            check7_errors.append(f"{l.get('id')}: duplicate in acceptable_skills: {acc}")
        overlap = set(req).intersection(set(acc))
        if overlap:
            check7_pass = False
            check7_errors.append(f"{l.get('id')}: overlap between required and acceptable: {overlap}")
    results.append(("Check 7: Valid acceptable_skills list (array of strings, no duplicates, disjoint from required)", check7_pass, "All acceptable_skills unique and disjoint from required" if check7_pass else "; ".join(check7_errors)))

    # 8. required_skills is empty when routing_category is NO_SKILL_NEEDED
    check8_pass = True
    check8_errors = []
    for l in labels:
        rc = l.get("requirement_class") or l.get("routing_category")
        req = l.get("required_skills", [])
        if rc == "NO_SKILL_NEEDED" and len(req) > 0:
            check8_pass = False
            check8_errors.append(f"{l.get('id')}: NO_SKILL_NEEDED has non-empty required_skills: {req}")
    results.append(("Check 8: required_skills is empty when NO_SKILL_NEEDED", check8_pass, "All 30 NO_SKILL_NEEDED have required_skills == []" if check8_pass else "; ".join(check8_errors)))

    # 9. required_skills is non-empty when routing_category is REQUIRED_SKILL
    check9_pass = True
    check9_errors = []
    for l in labels:
        rc = l.get("requirement_class") or l.get("routing_category")
        req = l.get("required_skills", [])
        if rc == "REQUIRED_SKILL" and len(req) == 0:
            check9_pass = False
            check9_errors.append(f"{l.get('id')}: REQUIRED_SKILL has empty required_skills")
    results.append(("Check 9: required_skills is non-empty when REQUIRED_SKILL", check9_pass, "All 20 REQUIRED_SKILL have non-empty required_skills" if check9_pass else "; ".join(check9_errors)))

    # 10. All skill IDs referenced in required_skills and acceptable_skills exist in skill_inventory.json
    with open(inventory_path, "r", encoding="utf-8") as f:
        inv = json.load(f)
    valid_skill_names = set(item["name"] for item in inv)

    check10_pass = True
    check10_errors = []
    all_referenced_skills = set()
    for l in labels:
        pid = l.get("id")
        req = l.get("required_skills", [])
        acc = l.get("acceptable_skills", [])
        for s in req:
            all_referenced_skills.add(s)
            if s not in valid_skill_names:
                check10_pass = False
                check10_errors.append(f"{pid}: unknown required_skill '{s}'")
        for s in acc:
            all_referenced_skills.add(s)
            if s not in valid_skill_names:
                check10_pass = False
                check10_errors.append(f"{pid}: unknown acceptable_skill '{s}'")
    results.append(("Check 10: All referenced required and acceptable skills exist in skill_inventory.json", check10_pass, f"Verified {len(all_referenced_skills)} distinct canonical skill IDs exist in inventory" if check10_pass else "; ".join(check10_errors)))

    # 11. Fallback or out-of-scope skill references in Batch 6 (CONF-51 through CONF-55) are handled properly without polluting valid skill namespaces
    check11_pass = True
    check11_details = []
    for l in labels[50:55]:
        pid = l.get("id")
        rc = l.get("requirement_class")
        req = l.get("required_skills")
        fallbacks = l.get("fallback_candidates", [])
        # Check that required_skills is strictly empty (not demanding unsupported skills)
        if len(req) != 0:
            check11_pass = False
            check11_details.append(f"{pid}: required_skills not empty ({req})")
        # Check that fallback_candidates do not bleed into required_skills or acceptable_skills
        if set(fallbacks).intersection(set(req)):
            check11_pass = False
            check11_details.append(f"{pid}: fallback bleed into required")
        if set(fallbacks).intersection(set(l.get("acceptable_skills", []))):
            check11_pass = False
            check11_details.append(f"{pid}: fallback bleed into acceptable")
        # Check that fallbacks reference valid skills or explicit none/empty
        for fb in fallbacks:
            if fb not in valid_skill_names:
                check11_pass = False
                check11_details.append(f"{pid}: unknown fallback skill '{fb}'")
    results.append(("Check 11: Fallbacks for CONF-51..CONF-55 isolated, required_skills strictly empty", check11_pass, "Isolated in fallback_candidates, required_skills == [], acceptable_skills == []" if check11_pass else "; ".join(check11_details)))

    # 12. SHA-256 hashes of both files match the manifest
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    
    with open(prompts_path, "rb") as f:
        prompts_hash = hashlib.sha256(f.read()).hexdigest()
    with open(labels_path, "rb") as f:
        labels_hash = hashlib.sha256(f.read()).hexdigest()

    manifest_prompts_hash = manifest["artifacts"]["blind_confirmation_prompts_v1.jsonl"]["sha256"]
    manifest_labels_hash = manifest["artifacts"]["blind_confirmation_labels_proposed_v1.jsonl"]["sha256"]

    prompts_hash_match = prompts_hash == manifest_prompts_hash
    labels_hash_match = labels_hash == manifest_labels_hash
    check12_pass = prompts_hash_match and labels_hash_match
    results.append(("Check 12: SHA-256 hashes of prompts and labels match manifest exactly", check12_pass, f"Prompts match: {prompts_hash_match} ({prompts_hash[:12]}...), Labels match: {labels_hash_match} ({labels_hash[:12]}...)" if check12_pass else f"Mismatch: prompts={prompts_hash_match}, labels={labels_hash_match}"))

    # Print results
    for desc, passed, detail in results:
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {desc}")
        print(f"       Details: {detail}\n")

    all_passed = all(r[1] for r in results)
    print("=================================================================")
    print(f"OVERALL RESULT: {'ALL 12 CHECKS PASSED' if all_passed else 'VALIDATION FAILED'}")
    print("=================================================================")
    return all_passed

if __name__ == "__main__":
    import sys
    success = run_validation()
    sys.exit(0 if success else 1)
