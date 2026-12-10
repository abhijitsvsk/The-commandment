import json
import os

base_dir = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(base_dir, "labels_dev_gold_v1.jsonl"), "r", encoding="utf-8") as f:
    line = f.readline()
    sample = json.loads(line)

print("Schema keys in gold v1:", list(sample.keys()))
print("Sample record:\n", json.dumps(sample, indent=2))
