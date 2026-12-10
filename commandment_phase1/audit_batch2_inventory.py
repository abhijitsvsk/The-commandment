import json, re

with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)

queries = {
    'CONF-11 (Concurrency/Locking)': [r'\boptimistic\b', r'\bpessimistic\b', r'\blocking\b', r'\bconcurrency\b'],
    'CONF-12 (Semver/Regex)': [r'\bsemver\b', r'\bprerelease\b', r'\bregex\b'],
    'CONF-13 (Git squash/rebase)': [r'\bsquash\b', r'\brebase\b', r'\bamend\b'],
    'CONF-14 (TypeScript DeepReadonly)': [r'\bdeepreadonly\b', r'\breadonly\b', r'\btypescript\b'],
    'CONF-15 (AES-GCM/Crypto)': [r'\baes\b', r'\bgcm\b', r'\bnonce\b', r'\bcryptographic\b'],
    'CONF-16 (Go rate limiter)': [r'\brate limit\b', r'\btoken bucket\b', r'\bticker\b', r'\bmutex\b'],
    'CONF-17 (CSS Grid auto-fit)': [r'\bauto-fit\b', r'\bauto-fill\b', r'\bgrid\b', r'\bcss\b'],
    'CONF-18 (Express error middleware)': [r'\bexpress\b', r'\bmiddleware\b', r'\buncaught\b'],
    'CONF-19 (Java GC/Generational)': [r'\bgarbage collection\b', r'\bgenerational\b', r'\bheap\b'],
    'CONF-20 (SQLite3 transaction)': [r'\bsqlite3\b', r'\bschema migration\b', r'\brollback\b', r'\btransaction\b']
}

for label, patterns in queries.items():
    print(f'=== Matches for {label} ===')
    matched_skills = {}
    for item in inv:
        name = item['name']
        desc = item.get('description', '')
        sections = item.get('sections', {})
        full_text = desc + ' ' + ' '.join(sections.values())
        for pat in patterns:
            hits = re.findall(pat, full_text, re.IGNORECASE)
            if hits:
                matched_skills.setdefault(name, set()).add(pat)
    if not matched_skills:
        print('  NO matches found in any installed skill!')
    else:
        for sname, pats in sorted(matched_skills.items()):
            print(f'  - {sname}: matched {list(pats)}')
    print()
