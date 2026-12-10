#!/usr/bin/env python3
"""
Skill Collection Inventory and Profiler for Antigravity Phase 1
Uses Python standard library only.
"""

import os
import re
import json
import hashlib

TARGET_DIR = os.path.dirname(os.path.abspath(__file__))
INVENTORY_PATH = os.path.join(TARGET_DIR, "skill_inventory.json")
PROFILES_PATH = os.path.join(TARGET_DIR, "profiles.json")

CANDIDATE_ROOTS = [
    (r"d:\Z_shared\Gravity needs\decide\.agents\skills", "workspace"),
    (r"d:\Z_shared\Gravity needs\decide\.agent\skills", "workspace"),
    (r"C:\Users\jithu\.gemini\config\skills", "global"),
    (r"C:\Users\jithu\.gemini\antigravity\builtin\skills", "built-in")
]

# Plugins
PLUGIN_ROOT = r"C:\Users\jithu\.gemini\config\plugins"
if os.path.exists(PLUGIN_ROOT):
    for p in os.listdir(PLUGIN_ROOT):
        pskill = os.path.join(PLUGIN_ROOT, p, "skills")
        if os.path.exists(pskill):
            CANDIDATE_ROOTS.append((pskill, f"plugin:{p}"))

def parse_frontmatter(text):
    """Conservative standard-library parser for YAML frontmatter in markdown files.
    
    Supported syntax:
      - Opening '---' at line 0, closing '---' at later line.
      - Key-value lines 'key: value'.
      - Folded block scalars ('>', '>-', '|', '|-').
      - Quoted values (single or double).
      - Multi-line indented scalar continuation.
    Limitations:
      - Does not parse complex nested YAML dictionaries or inline flow sequences [a, b].
      - Does not execute YAML anchors or tags.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False, {}, text, "Missing opening frontmatter delimiter '---'"

    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break

    if end_idx == -1:
        return False, {}, text, "Missing closing frontmatter delimiter '---'"

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1:])
    metadata = {}
    curr_key = None
    curr_val = []

    for line in fm_lines:
        m = re.match(r"^([a-zA-Z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            if curr_key:
                val_str = " ".join(curr_val).strip()
                metadata[curr_key] = val_str
            curr_key = m.group(1).lower()
            rest = m.group(2).strip()
            if rest in [">-", "|", ">", "|-"]:
                curr_val = []
            elif (rest.startswith('"') and rest.endswith('"')) or (rest.startswith("'") and rest.endswith("'")):
                curr_val = [rest[1:-1]]
            elif rest:
                curr_val = [rest]
            else:
                curr_val = []
        else:
            if curr_key:
                curr_val.append(line.strip())

    if curr_key:
        val_str = " ".join(curr_val).strip()
        metadata[curr_key] = val_str

    return True, metadata, body, None

def extract_headings_and_sections(body):
    """Extract markdown headings and slice body text into sections."""
    lines = body.splitlines()
    headings = []
    sections = {}
    curr_heading = "Overview"
    curr_lines = []

    for line in lines:
        m = re.match(r"^(#{1,4})\s+(.+)$", line.strip())
        if m:
            if curr_lines:
                sections[curr_heading] = "\n".join(curr_lines).strip()
                curr_lines = []
            heading_title = m.group(2).strip()
            headings.append(heading_title)
            curr_heading = heading_title
        else:
            curr_lines.append(line)

    if curr_lines:
        sections[curr_heading] = "\n".join(curr_lines).strip()

    return headings, sections

def discover_all_skills():
    skills = []
    discovered_paths = set()

    for root, cat in CANDIDATE_ROOTS:
        if not os.path.exists(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            # Check for SKILL.md (case-insensitive)
            skill_file = None
            for fn in filenames:
                if fn.lower() == "skill.md":
                    skill_file = os.path.join(dirpath, fn)
                    break
            
            if skill_file:
                norm_path = os.path.normpath(skill_file)
                if norm_path in discovered_paths:
                    continue
                discovered_paths.add(norm_path)

                skill_dir_name = os.path.basename(dirpath)
                try:
                    with open(skill_file, "r", encoding="utf-8", errors="replace") as f:
                        raw_content = f.read()
                except Exception as e:
                    skills.append({
                        "canonical_id": skill_dir_name,
                        "name": skill_dir_name,
                        "path": norm_path,
                        "source_category": cat,
                        "exists": True,
                        "parse_ok": False,
                        "error": str(e),
                        "file_size": 0,
                        "sha256": ""
                    })
                    continue

                sha256_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()
                file_size = len(raw_content.encode("utf-8"))

                fm_ok, metadata, body, fm_err = parse_frontmatter(raw_content)
                name = metadata.get("name", "").strip() or skill_dir_name
                desc = metadata.get("description", "").strip()
                headings, sections = extract_headings_and_sections(body)

                issues = []
                if not fm_ok:
                    issues.append(fm_err)
                if not name:
                    issues.append("Missing 'name' in frontmatter")
                if not desc:
                    issues.append("Missing 'description' in frontmatter")

                skills.append({
                    "canonical_id": name,
                    "folder_name": skill_dir_name,
                    "name": name,
                    "description": desc,
                    "path": norm_path,
                    "source_category": cat,
                    "exists": True,
                    "parse_ok": fm_ok,
                    "issues": issues,
                    "file_size": file_size,
                    "sha256": sha256_hash,
                    "headings": headings,
                    "sections": sections,
                    "body_snippet": body[:300].strip()
                })

    # Deduplication and duplicate candidate analysis
    name_map = {}
    for s in skills:
        cid = s["canonical_id"]
        name_map.setdefault(cid, []).append(s)

    for cid, slist in name_map.items():
        if len(slist) > 1:
            for s in slist:
                s["duplicate_candidates"] = [x["path"] for x in slist if x["path"] != s["path"]]
        else:
            slist[0]["duplicate_candidates"] = []

    return skills

def build_profiles(skills):
    """Build retrieval-optimized profile corpus."""
    profiles = []
    for s in skills:
        if not s.get("parse_ok") and not s.get("description"):
            # Skip completely unreadable / unparseable without text
            pass

        # Select relevant sections: Steps, Best Practices, Triggers, Workflow, Commands
        body_text_parts = []
        for h, text in s.get("sections", {}).items():
            # Include heading and up to 500 chars of section body
            body_text_parts.append(f"{h}: {text[:500]}")
        body_summary = " \n".join(body_text_parts)

        profiles.append({
            "id": s["canonical_id"],
            "name": s["name"],
            "category": s["source_category"],
            "path": s["path"],
            "description": s["description"],
            "headings": s.get("headings", []),
            "metadata_text": f"{s['name']} {s['description']}",
            "full_profile_text": f"{s['name']} {s['description']}\n{body_summary}"
        })
    return profiles

def main():
    print("Starting Antigravity skill inventory discovery...")
    skills = discover_all_skills()
    print(f"Total skills discovered: {len(skills)}")

    valid_count = sum(1 for s in skills if not s.get("issues"))
    issue_count = sum(1 for s in skills if s.get("issues"))
    dup_count = sum(1 for s in skills if s.get("duplicate_candidates"))

    print(f"Valid skill profiles: {valid_count}")
    print(f"Skills with metadata issues / warnings: {issue_count}")
    print(f"Duplicate candidate instances: {dup_count}")

    # Write skill_inventory.json
    with open(INVENTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(skills, f, indent=2)
    print(f"Saved skill inventory to {INVENTORY_PATH}")

    # Write profiles.json
    profiles = build_profiles(skills)
    with open(PROFILES_PATH, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)
    print(f"Saved {len(profiles)} skill profiles to {PROFILES_PATH}")

    # Print summary by category
    cat_counts = {}
    for s in skills:
        cat_counts[s["source_category"]] = cat_counts.get(s["source_category"], 0) + 1
    print("\nBreakdown by category:")
    for c, cnt in sorted(cat_counts.items()):
        print(f"  - {c}: {cnt}")

    if dup_count:
        print("\nDuplicate candidates identified:")
        seen = set()
        for s in skills:
            if s.get("duplicate_candidates") and s["canonical_id"] not in seen:
                seen.add(s["canonical_id"])
                print(f"  * '{s['canonical_id']}': found in {len(s['duplicate_candidates']) + 1} locations")

if __name__ == "__main__":
    main()
