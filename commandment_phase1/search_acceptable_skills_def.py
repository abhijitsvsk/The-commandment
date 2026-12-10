import os, re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

for fname in ["phase1_label_review.md", "dataset_review.md", "blind_confirmation_review.md", "phase1_integrity_audit.md"]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            text = f.read()
        matches = re.findall(r".{0,40}acceptable_skills.{0,80}", text, re.IGNORECASE)
        print(f"=== {fname} ===")
        for m in matches[:5]:
            print(" ", m.strip().replace("\n", " "))
