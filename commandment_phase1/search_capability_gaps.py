import os, re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

for fname in os.listdir(BASE_DIR):
    if fname.endswith(".md") or fname.endswith(".py"):
        p = os.path.join(BASE_DIR, fname)
        try:
            with open(p, "r", encoding="utf-8") as f:
                content = f.read()
            matches = re.findall(r".{0,50}capability_gap.{0,100}", content, re.IGNORECASE)
            if matches:
                print(f"=== {fname} ({len(matches)} matches) ===")
                for m in matches[:3]:
                    print("  ...", m.strip().replace("\n", " "), "...")
        except Exception:
            pass
