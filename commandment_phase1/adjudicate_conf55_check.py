import json, os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        if d["id"] == "CONF-55":
            print("CONF-55 label:")
            print(json.dumps(d, indent=2))

print("\n--- Other capability gaps in confirmation set ---")
with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        if d.get("case_type") == "capability_gap":
            print(f"{d['id']}: req={d['required_skills']}, acc={d['acceptable_skills']}, notes={d['notes']}")
