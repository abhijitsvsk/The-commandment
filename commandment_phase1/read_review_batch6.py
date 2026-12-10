import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"
with open(os.path.join(BASE_DIR, "blind_confirmation_review.md"), "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("### `CONF-56`")
if idx != -1:
    print(text[idx:idx+4000])
else:
    print("Not found")
