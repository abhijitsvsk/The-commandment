import os, re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "phase1_label_review.md"), "r", encoding="utf-8") as f:
    text = f.read()

for match in [m.start() for m in re.finditer(r"capability_gap", text, re.IGNORECASE)]:
    print(text[max(0, match-200):min(len(text), match+300)])
    print("-" * 50)
