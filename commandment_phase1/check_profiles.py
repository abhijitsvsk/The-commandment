import json

with open('commandment_phase1/profiles.json', 'r', encoding='utf-8') as f:
    profiles = json.load(f)

print(f"Total profiles: {len(profiles)}")
by_id = {}
for p in profiles:
    by_id.setdefault(p['id'], []).append(p)

for pid, plist in by_id.items():
    if len(plist) > 1:
        print(f"Profile id {pid} appears {len(plist)} times:")
        for p in plist:
            print(f"  category: {p['category']}, path: {p['path']}")
