import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "retrieval_field_experiment.py"), "r", encoding="utf-8") as f:
    text = f.read()

print("File length:", len(text))

# Search for evaluation logic, metric computation, gating, etc.
lines = text.splitlines()
for i, l in enumerate(lines):
    if "def evaluate" in l or "def run_experiment" in l or "abstain" in l.lower() or "two_stage" in l.lower() or "metric" in l.lower():
        print(f"L{i+1}: {l}")
