import os
import json
import hashlib
import re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"
HIST_PROMPTS = []

# Load all 90 historical prompts
for fname in ["prompts_dev.jsonl", "prompts_holdout.jsonl", "blind_confirmation_prompts_v1.jsonl"]:
    p = os.path.join(BASE_DIR, fname)
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            HIST_PROMPTS.append(json.loads(line))

print(f"Loaded {len(HIST_PROMPTS)} historical prompts.")
