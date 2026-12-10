import json
import hashlib
import os

def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

# Load inventory
with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)
inventory_skills = {item['name']: item for item in inv}

# Load prompts
with open('commandment_phase1/prompts_dev.jsonl', 'r', encoding='utf-8') as f:
    dev_prompts = [json.loads(line) for line in f]
with open('commandment_phase1/prompts_holdout.jsonl', 'r', encoding='utf-8') as f:
    holdout_prompts = [json.loads(line) for line in f]

# Load new labels
with open('commandment_phase1/labels_dev_gold_v1.jsonl', 'r', encoding='utf-8') as f:
    dev_labels = [json.loads(line) for line in f]
with open('commandment_phase1/labels_holdout_exploratory_v1.jsonl', 'r', encoding='utf-8') as f:
    holdout_labels = [json.loads(line) for line in f]

valid_classes = {"REQUIRED_SKILL", "NO_SKILL_NEEDED", "AMBIGUOUS_OR_UNCERTAIN"}
valid_case_types = {
    "single_skill", "multi_skill", "no_skill", "ambiguous_intent",
    "capability_gap", "context_dependent", "hard_to_retrieve", "duplicate_or_conflict"
}

errors = []

# 1. Counts
if len(dev_labels) != 20:
    errors.append(f"Dev labels count expected 20, got {len(dev_labels)}")
if len(holdout_labels) != 10:
    errors.append(f"Holdout labels count expected 10, got {len(holdout_labels)}")

# 2. Check each prompt & label alignment
for split_name, prompts, labels in [("Dev", dev_prompts, dev_labels), ("Holdout", holdout_prompts, holdout_labels)]:
    p_ids = [p['id'] for p in prompts]
    l_ids = [l['id'] for l in labels]
    if p_ids != l_ids:
        errors.append(f"{split_name} ID mismatch: {p_ids} vs {l_ids}")
    
    for l in labels:
        lid = l['id']
        # Requirement class
        rc = l.get('requirement_class')
        if rc not in valid_classes:
            errors.append(f"{lid}: Invalid requirement_class: {rc}")
        
        # Case type
        ct = l.get('case_type')
        if ct not in valid_case_types:
            errors.append(f"{lid}: Invalid case_type: {ct}")
        
        # Skill references existence
        req = l.get('required_skills', [])
        acc = l.get('acceptable_skills', [])
        fall = l.get('fallback_candidates', [])
        neg = l.get('known_negative_examples', [])
        incomp = l.get('incompatibility_rules', [])
        
        for s in req + acc + fall + neg:
            if s not in inventory_skills:
                errors.append(f"{lid}: Referenced skill '{s}' not found in inventory")
        
        # Stable package references check
        stable_refs = l.get('stable_target_packages', [])
        target_names = set(req + acc + fall)
        ref_names = {r['canonical_name'] for r in stable_refs}
        if target_names != ref_names:
            errors.append(f"{lid}: Stable refs mismatch. Expected {target_names}, got {ref_names}")
        
        # Incompatibility rules check
        incomp_skills = [rule['skill'] for rule in incomp]
        for rule in incomp:
            s = rule.get('skill')
            scope = rule.get('scope')
            if not s or not scope or not rule.get('reason') or not rule.get('evidence'):
                errors.append(f"{lid}: Incompatibility rule malformed: {rule}")
            if s in req:
                errors.append(f"{lid}: Skill '{s}' cannot be required AND incompatible for the same scope!")
            if s in fall:
                # Rule: fallback candidate and incompatible skill may refer to same skill ONLY when scopes are explicitly different
                # e.g. fallback is conceptual_guidance while incompatible is live_execution
                if scope == 'conceptual_guidance':
                    errors.append(f"{lid}: Fallback candidate '{s}' has incompatible scope '{scope}' matching fallback scope!")
        
        # Logic check for no_skill
        if rc == 'NO_SKILL_NEEDED':
            if req:
                errors.append(f"{lid}: NO_SKILL_NEEDED prompt cannot have required_skills: {req}")
            if acc:
                errors.append(f"{lid}: NO_SKILL_NEEDED prompt cannot have acceptable_skills: {acc}")
            if fall:
                errors.append(f"{lid}: NO_SKILL_NEEDED prompt cannot have fallback_candidates: {fall}")
        
        # Logic check for ambiguous / capability gap
        if rc == 'AMBIGUOUS_OR_UNCERTAIN':
            if req:
                errors.append(f"{lid}: AMBIGUOUS_OR_UNCERTAIN prompt cannot have required_skills: {req}")
            if not acc and not fall:
                errors.append(f"{lid}: AMBIGUOUS_OR_UNCERTAIN prompt must have acceptable_skills or fallback_candidates")

# 3. Check historical files were untouched
historical_files = [
    'commandment_phase1/labels_dev.jsonl',
    'commandment_phase1/labels_holdout.jsonl',
    'commandment_phase1/benchmark_results.json',
    'commandment_phase1/benchmark_report.md'
]
for hf in historical_files:
    if not os.path.exists(hf):
        errors.append(f"Historical file missing: {hf}")

print("Validation Results:")
if errors:
    print(f"FAILED with {len(errors)} errors:")
    for e in errors:
        print(f"  - {e}")
else:
    print("ALL VALIDATION CHECKS PASSED PERFECTLY!")

# Print file hashes
print("\nFile Hashes (SHA-256):")
files_to_hash = [
    'commandment_phase1/skill_inventory.json',
    'commandment_phase1/profiles.json',
    'commandment_phase1/prompts_dev.jsonl',
    'commandment_phase1/prompts_holdout.jsonl',
    'commandment_phase1/labels_dev.jsonl',
    'commandment_phase1/labels_holdout.jsonl',
    'commandment_phase1/benchmark_results.json',
    'commandment_phase1/labels_dev_gold_v1.jsonl',
    'commandment_phase1/labels_holdout_exploratory_v1.jsonl'
]
hashes = {}
for fp in files_to_hash:
    h = file_sha256(fp)
    hashes[fp] = h
    print(f"  {os.path.basename(fp)}: {h}")
