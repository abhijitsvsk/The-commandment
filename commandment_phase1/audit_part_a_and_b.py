import json, os, re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = [json.loads(l) for l in f]

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = [json.loads(l) for l in f]

with open(os.path.join(BASE_DIR, "skill_inventory.json"), "r", encoding="utf-8") as f:
    inv = json.load(f)

print(f"Total prompts: {len(prompts)}, Total labels: {len(labels)}, Total inventory items: {len(inv)}")

# Duplicate physical skill check in inventory
inv_by_name = {}
for item in inv:
    inv_by_name.setdefault(item["name"], []).append(item)

dupe_names = {k: v for k, v in inv_by_name.items() if len(v) > 1}
print(f"Skills with multiple physical packages: {len(dupe_names)}")
for k, v in dupe_names.items():
    sources = [it.get("source_category", "unknown") for it in v]
    print(f"  {k}: {len(v)} packages ({', '.join(sources)})")

# Check all referenced skills in confirmation set
all_req = set()
all_acc = set()
all_fallbacks = set()
for l in labels:
    all_req.update(l.get("required_skills", []))
    all_acc.update(l.get("acceptable_skills", []))
    all_fallbacks.update(l.get("fallback_candidates", []))

print(f"\nReferenced skills in labels: {len(all_req)} required, {len(all_acc)} acceptable, {len(all_fallbacks)} fallback")
for s in sorted(all_req | all_acc | all_fallbacks):
    pkgs = inv_by_name.get(s, [])
    if not pkgs:
        print(f"  ERROR: Skill '{s}' not in inventory!")
    elif len(pkgs) > 1:
        print(f"  MULTI-PACKAGE REFERENCED: '{s}' has {len(pkgs)} installations ({[p['source_category'] for p in pkgs]})")
