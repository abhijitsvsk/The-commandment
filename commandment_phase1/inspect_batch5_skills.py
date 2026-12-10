import json, os

skills_to_inspect = [
    "agy-customizations",
    "antigravity-guide",
    "google-antigravity-sdk",
    "automation",
    "reverse-engineer-anything",
    "gsd-code-review",
    "gsd-code-review-fix",
    "gsd-audit-fix",
    "retrieving-developer-knowledge",
    "gsd-analyze-dependencies",
    "gsd-insert-phase",
    "plugin"
]

with open(r"commandment_phase1\skill_inventory.json", "r", encoding="utf-8") as f:
    inv = json.load(f)

inv_map = {}
for it in inv:
    inv_map.setdefault(it["name"], []).append(it)

for sname in skills_to_inspect:
    items = inv_map.get(sname, [])
    print(f"=== Skill: {sname} ({len(items)} package(s)) ===")
    for it in items:
        p = it["path"]
        print(f"Path: {p}")
        print(f"Source: {it['source_category']}")
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8", errors="replace") as fp:
                lines = [l.encode("ascii", "replace").decode("ascii") for l in fp.readlines()]
            print("Frontmatter / Header:")
            for l in lines[:18]:
                print(" ", l.rstrip())
        print()
