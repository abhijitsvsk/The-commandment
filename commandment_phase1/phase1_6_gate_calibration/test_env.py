import os
import json
import hashlib
import re

BASE_DIR = r"D:\Z_shared\Gravity needs\decide\commandment_phase1"
P16_DIR = os.path.join(BASE_DIR, "phase1_6_gate_calibration")

# Verify inventory
with open(os.path.join(BASE_DIR, "skill_inventory.json"), "r", encoding="utf-8") as f:
    inv = json.load(f)
valid_skill_names = set(item["name"] for item in inv)

print(f"Loaded {len(valid_skill_names)} valid skills from inventory.")
