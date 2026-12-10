import json
import os

base_dir = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

for split in ['prompts_dev.jsonl', 'prompts_holdout.jsonl']:
    with open(os.path.join(base_dir, split), 'r', encoding='utf-8') as f:
        print(f"=== {split} ===")
        for line in f:
            d = json.loads(line)
            print(f"{d['id']}: {d['prompt']}")
