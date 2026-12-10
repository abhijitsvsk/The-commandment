import os

def read_skill_head(path, num_lines=40):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = [f.readline() for _ in range(num_lines)]
    return "".join(lines)

p_review = r"C:\Users\jithu\.gemini\config\skills\gsd-code-review\SKILL.md"
p_audit_fix = r"C:\Users\jithu\.gemini\config\skills\gsd-audit-fix\SKILL.md"

print("=== gsd-code-review ===")
print(read_skill_head(p_review, 40))
print("\n=== gsd-audit-fix ===")
print(read_skill_head(p_audit_fix, 40))
