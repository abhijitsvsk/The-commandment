import json, os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = {item["id"]: item["prompt"] for item in [json.loads(l) for l in f]}

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = {item["id"]: item for item in [json.loads(l) for l in f]}

obs_ids = [
    "CONF-10", "CONF-18", "CONF-21", "CONF-24", "CONF-27", "CONF-29",
    "CONF-34", "CONF-35", "CONF-39", "CONF-41", "CONF-43", "CONF-44",
    "CONF-46", "CONF-47", "CONF-48", "CONF-49", "CONF-55", "CONF-58", "CONF-59"
]

print("=== QUALITY OBSERVATIONS AUDIT ===")
for pid in obs_ids:
    p = prompts[pid]
    l = labels[pid]
    print(f"\n[{pid}]")
    print(f"  Prompt: {p}")
    print(f"  Class: {l['requirement_class']} | Type: {l['case_type']}")
    print(f"  Required: {l['required_skills']} | Acceptable: {l['acceptable_skills']}")
