import json

with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)

skills_by_name = {}
for s in inv:
    skills_by_name.setdefault(s['name'], []).append(s)

with open('commandment_phase1/prompts_dev.jsonl', 'r', encoding='utf-8') as f:
    dev_prompts = [json.loads(line) for line in f]
with open('commandment_phase1/prompts_holdout.jsonl', 'r', encoding='utf-8') as f:
    holdout_prompts = [json.loads(line) for line in f]

with open('commandment_phase1/labels_dev.jsonl', 'r', encoding='utf-8') as f:
    dev_labels = [json.loads(line) for line in f]
with open('commandment_phase1/labels_holdout.jsonl', 'r', encoding='utf-8') as f:
    holdout_labels = [json.loads(line) for line in f]

all_labels = dev_labels + holdout_labels

missing_skills = []
all_referenced_skills = set()

for lab in all_labels:
    for field in ['required_skills', 'acceptable_skills', 'avoid_skills']:
        for s in lab.get(field, []):
            all_referenced_skills.add(s)
            if s not in skills_by_name:
                missing_skills.append((lab['id'], field, s))

print(f"Total distinct referenced skills: {len(all_referenced_skills)}")
print(f"Missing skills: {missing_skills}")
for s in sorted(all_referenced_skills):
    packages = skills_by_name[s]
    print(f"  {s}: {len(packages)} package(s) -> categories: {[p['source_category'] for p in packages]}")
