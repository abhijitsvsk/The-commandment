import json

with open('commandment_phase1/profiles.json', 'r', encoding='utf-8') as f:
    profiles = json.load(f)

for p in profiles:
    if p['id'] in ['gsd-plan-phase', 'gsd-settings', 'gsd-stats', 'gsd-execute-phase']:
        print(f"\nID: {p['id']}")
        print(f"  Name: {p['name']}")
        print(f"  Description: {p['description']}")
        print(f"  Headings: {p.get('headings')}")
