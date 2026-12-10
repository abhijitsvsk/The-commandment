import os
import json

target_dir = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

def load_jsonl(fn):
    with open(os.path.join(target_dir, fn), "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

all_labels = load_jsonl("labels_dev.jsonl") + load_jsonl("labels_holdout.jsonl")

print("Checking prompts with no_skill_required=False and empty required_skills:")
empty_req = []
for l in all_labels:
    if not l.get("no_skill_required") and not l.get("required_skills"):
        empty_req.append(l)
        print(f"  {l['id']}: required_skills=[], acceptable={l.get('acceptable_skills')}")

print(f"Total such prompts: {len(empty_req)}")
