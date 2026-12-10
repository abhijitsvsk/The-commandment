import json

with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)

print(f'Total skills in inventory: {len(inv)}')

by_name = {}
for s in inv:
    name = s['name']
    by_name.setdefault(name, []).append(s)

duplicates = {name: items for name, items in by_name.items() if len(items) > 1}
print(f'Duplicate skill names: {list(duplicates.keys())}')
for name, items in duplicates.items():
    print(f'\nDuplicate: {name}')
    for it in items:
        print(f"  Category: {it['source_category']} | SHA256: {it['sha256'][:16]} | Path: {it['path']}")
        print(f"  Description: {it['description'][:80]}...")
