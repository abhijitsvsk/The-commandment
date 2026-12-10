import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = [json.loads(line) for line in f]

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = [json.loads(line) for line in f]

for i in range(30, 40):
    p = prompts[i]
    l = labels[i]
    print(f"=== {p['id']} ===")
    print("Prompt:", p["prompt"])
    print("Class:", l["requirement_class"])
    print("Case Type:", l["case_type"])
    print("Required:", l["required_skills"])
    print("Acceptable:", l["acceptable_skills"])
    print("Fallback:", l["fallback_candidates"])
    print("Known Negatives:", l["known_negative_examples"])
    print("Incompatibilities:", l["incompatibility_rules"])
    print("Notes:", l["notes"])
    print("Targets:", [t["canonical_name"] for t in l.get("stable_target_packages", [])])
    print()
