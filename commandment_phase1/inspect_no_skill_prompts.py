import json, os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = [json.loads(line) for line in f]

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = [json.loads(line) for line in f]

for i in range(30):
    p = prompts[i]
    l = labels[i]
    print(f"{p['id']}: {p['prompt']}")
