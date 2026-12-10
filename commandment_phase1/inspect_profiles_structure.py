import json, os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "profiles.json"), "r", encoding="utf-8") as f:
    profiles = json.load(f)

print(f"Total profiles: {len(profiles)}")
print("Sample profile keys:", list(profiles[0].keys()))
print("Sample profile 0:")
print(f"  id: {profiles[0]['id']}")
print(f"  name: {profiles[0]['name']}")
print(f"  category: {profiles[0].get('category')}")
print(f"  metadata_text len: {len(profiles[0].get('metadata_text', ''))}")
print(f"  body_text len: {len(profiles[0].get('body_text', ''))}")
