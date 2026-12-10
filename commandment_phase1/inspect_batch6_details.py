import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = [json.loads(l) for l in f]

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = [json.loads(l) for l in f]

for i in range(50, 60):
    p = prompts[i]
    l = labels[i]
    print(f"==================================================")
    print(f"ID: {p['id']}")
    print(f"PROMPT: {p['prompt']}")
    print(f"CLASS: {l.get('requirement_class')}")
    print(f"CASE TYPE: {l.get('case_type')}")
    print(f"REQUIRED: {l.get('required_skills')}")
    print(f"ACCEPTABLE: {l.get('acceptable_skills')}")
    print(f"FALLBACK: {l.get('fallback_candidates')}")
    print(f"KNOWN NEGATIVES: {l.get('known_negative_examples')}")
    print(f"INCOMPATIBILITIES: {l.get('incompatibility_rules')}")
    print(f"NOTES: {l.get('notes')}")
    print(f"TARGETS: {l.get('stable_target_packages')}")
    print()
