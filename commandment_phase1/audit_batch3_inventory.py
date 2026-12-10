import json, re

with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)

queries = {
    'CONF-21 (B-Tree vs LSM-Tree)': [r'\blsm\b', r'\bb-tree\b', r'\brocksdb\b', r'\bstorage engine\b'],
    'CONF-22 (C++ Trie)': [r'\btrie\b', r'\bprefix tree\b', r'smart pointer'],
    'CONF-23 (Git cherry-pick)': [r'\bcherry-pick\b'],
    'CONF-24 (CORS preflight)': [r'\bcors\b', r'\bpreflight\b', r'\bcross-origin\b'],
    'CONF-25 (CSS center)': [r'\bcenter\b', r'\bfluid container\b'],
    'CONF-26 (Binary tree post-order)': [r'\bpost-order\b', r'\bpostorder\b', r'\bbinary tree\b'],
    'CONF-27 (Docker secrets/env)': [r'\bdocker secrets\b', r'\bsecrets\b', r'\bdocker\b'],
    'CONF-28 (Linux memory segments)': [r'\bbss\b', r'\btext segment\b', r'\bstack\b', r'\bheap\b'],
    'CONF-29 (jq filter)': [r'\bjq\b'],
    'CONF-30 (Raft consensus)': [r'\braft\b', r'\bconsensus\b', r'\bleader election\b', r'\bsplit-brain\b']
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
