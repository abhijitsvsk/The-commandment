import json, os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "skill_inventory.json"), "r", encoding="utf-8") as f:
    inv = json.load(f)

skills_to_inspect = [
    "a11y-debugging",
    "chrome-devtools",
    "chrome-extensions",
    "debug-optimize-lcp",
    "memory-leak-debugging",
    "cookie-debugging",
    "generative_ui",
    "google-cloud-recipe-auth",
    "google-cloud-recipe-onboarding",
    "gsheets",
    "graphify"
]

inventory_by_name = {}
for item in inv:
    inventory_by_name.setdefault(item["name"], []).append(item)

for sname in skills_to_inspect:
    items = inventory_by_name.get(sname, [])
    print(f"=== Skill: {sname} (Packages: {len(items)}) ===")
    for it in items:
        p = it["path"]
        print(f"  Path: {p}")
        print(f"  Category: {it['source_category']}")
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8", errors="replace") as fp:
                content = fp.read()
            safe_lines = [line.encode("ascii", "replace").decode("ascii") for line in content.splitlines()[:15]]
            print("  Header snippet:\n ", "\n  ".join(safe_lines))
        else:
            print("  FILE NOT FOUND!")
    print()
