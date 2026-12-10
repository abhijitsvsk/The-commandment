import json
import hashlib
import os

# 1. Load skill inventory
with open('commandment_phase1/skill_inventory.json', 'r', encoding='utf-8') as f:
    inv = json.load(f)

packages_by_canonical = {}
for item in inv:
    canonical = item['name']
    packages_by_canonical.setdefault(canonical, []).append({
        'source_category': item['source_category'],
        'normalized_path': item['path'].replace('\\', '/'),
        'sha256': item['sha256']
    })

def make_stable_refs(skill_list):
    refs = []
    for s in skill_list:
        pkgs = packages_by_canonical[s]
        equiv = True
        if len(pkgs) > 1:
            first_hash = pkgs[0]['sha256']
            equiv = all(p['sha256'] == first_hash for p in pkgs)
        refs.append({
            'canonical_name': s,
            'package_count': len(pkgs),
            'content_identical': equiv,
            'packages': pkgs
        })
    return refs

# 2. Define Dev Set Records (20 prompts)
dev_records = [
    {
        "id": "DEV-01",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["google-cloud-recipe-auth"],
        "acceptable_skills": ["gcloud", "finding-google-skills"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "gsd-plan-phase"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Authenticating a GCP service account to Cloud Storage requires Google Cloud recipe auth guidance."
    },
    {
        "id": "DEV-02",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["a11y-debugging"],
        "acceptable_skills": ["chrome-devtools"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-execute-phase", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "WCAG accessibility auditing specifically matches a11y-debugging via Chrome DevTools MCP."
    },
    {
        "id": "DEV-03",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "multi_skill",
        "required_skills": ["gsd-plan-phase", "gsd-execute-phase"],
        "acceptable_skills": ["gsd-discuss-phase"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-extensions", "reverse-engineer-anything"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Explicitly compound task requiring both planning a phase and executing plans in waves."
    },
    {
        "id": "DEV-04",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "multi_skill",
        "required_skills": ["chrome-extensions", "modern-web-guidance"],
        "acceptable_skills": ["generative_ui"],
        "fallback_candidates": [],
        "known_negative_examples": ["gcloud", "gsd-audit-uat"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Compound task requiring Chrome extension Manifest V3 architecture and modern CSS guidance."
    },
    {
        "id": "DEV-05",
        "requirement_class": "NO_SKILL_NEEDED",
        "case_type": "no_skill",
        "required_skills": [],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-plan-phase", "chrome-devtools", "reverse-engineer-anything"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "General programming concept question. Negative control for routing threshold evaluation."
    },
    {
        "id": "DEV-06",
        "requirement_class": "NO_SKILL_NEEDED",
        "case_type": "no_skill",
        "required_skills": [],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-debug", "gsd-fast", "a11y-debugging"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "General algorithmic coding task. Negative control for routing threshold evaluation."
    },
    {
        "id": "DEV-07",
        "requirement_class": "AMBIGUOUS_OR_UNCERTAIN",
        "case_type": "ambiguous_intent",
        "required_skills": [],
        "acceptable_skills": ["gsd-code-review", "gsd-map-codebase", "gsd-audit-fix", "gsd-scan"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-extensions", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "ambiguous",
        "notes": "Broad codebase review intent where multiple specialized analysis tools are valid. Evaluated via Acceptable Hit Rate."
    },
    {
        "id": "DEV-08",
        "requirement_class": "AMBIGUOUS_OR_UNCERTAIN",
        "case_type": "ambiguous_intent",
        "required_skills": [],
        "acceptable_skills": ["debug-optimize-lcp", "memory-leak-debugging"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-undo", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "ambiguous",
        "notes": "Broad performance optimization request. Evaluated via Acceptable Hit Rate."
    },
    {
        "id": "DEV-09",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "hard_to_retrieve",
        "required_skills": ["debug-optimize-lcp"],
        "acceptable_skills": ["chrome-devtools", "modern-web-guidance"],
        "fallback_candidates": [],
        "known_negative_examples": ["reverse-engineer-anything", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "hard",
        "notes": "Colloquial hero paint / Core Web Vitals query mapping to Largest Contentful Paint (LCP) debugging."
    },
    {
        "id": "DEV-10",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "hard_to_retrieve",
        "required_skills": ["memory-leak-debugging"],
        "acceptable_skills": ["chrome-devtools"],
        "fallback_candidates": [],
        "known_negative_examples": ["gcloud", "gsd-plan-phase"],
        "incompatibility_rules": [],
        "difficulty": "hard",
        "notes": "Symptom-based memory leak query mapping to heap snapshot diagnosis."
    },
    {
        "id": "DEV-11",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["gsd-verify-work"],
        "acceptable_skills": ["gsd-audit-uat"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-new-project", "chrome-extensions"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches gsd-verify-work specifically for conversational UAT verification loops."
    },
    {
        "id": "DEV-12",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["gsheets"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gcloud", "chrome-devtools"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches gsheets skill for Google Sheets formatting and CSV export operations."
    },
    {
        "id": "DEV-13",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["reverse-engineer-anything"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "gsd-plan-phase"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches reverse-engineer-anything (REA) for disassembling stripped ARM ELF binaries."
    },
    {
        "id": "DEV-14",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "duplicate_or_conflict",
        "required_skills": ["contextguard"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-plan-phase", "gcloud"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Tests skill package disambiguation: contextguard exists in both global and plugin roots. Both packages are functionally valid."
    },
    {
        "id": "DEV-15",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["plugin"],
        "acceptable_skills": ["agy-customizations"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-extensions", "gcloud"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches plugin skill for creating namespaced bundles of customizations."
    },
    {
        "id": "DEV-16",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "hard_to_retrieve",
        "required_skills": ["reverse-engineer-anything"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-extensions", "gcloud"],
        "incompatibility_rules": [],
        "difficulty": "hard",
        "notes": "Tests APK reverse engineering using reverse-engineer-anything's Android/JEB/apktool tooling."
    },
    {
        "id": "DEV-17",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["graphify"],
        "acceptable_skills": ["generative_ui"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsheets", "gcloud"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches graphify skill for clustered community knowledge graphs rendered as HTML."
    },
    {
        "id": "DEV-18",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["cookie-debugging"],
        "acceptable_skills": ["chrome-devtools", "troubleshooting"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-plan-phase", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches cookie-debugging for SameSite cookie drops and session headers."
    },
    {
        "id": "DEV-19",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["agy-customizations"],
        "acceptable_skills": ["antigravity-guide"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-plan-phase", "chrome-devtools"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches agy-customizations for Antigravity configuration loading priority and discovery roots."
    },
    {
        "id": "DEV-20",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["gsd-new-project"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-complete-milestone", "chrome-extensions"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches gsd-new-project for initializing a GSD project with context gathering."
    }
]

# 3. Define Held-Out Set Records (10 prompts)
holdout_records = [
    {
        "id": "HOLD-01",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["automation"],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-plan-phase", "chrome-devtools"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches automation skill for recurring background tasks and cron schedules."
    },
    {
        "id": "HOLD-02",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "multi_skill",
        "required_skills": ["gsd-ui-phase", "gsd-ui-review"],
        "acceptable_skills": ["modern-web-guidance"],
        "fallback_candidates": [],
        "known_negative_examples": ["gcloud", "reverse-engineer-anything"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Compound frontend phase requiring both UI contract design (gsd-ui-phase) and retroactive visual review (gsd-ui-review)."
    },
    {
        "id": "HOLD-03",
        "requirement_class": "NO_SKILL_NEEDED",
        "case_type": "no_skill",
        "required_skills": [],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "troubleshooting", "gsd-plan-phase"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Standard networking concepts query. Negative control for routing threshold evaluation."
    },
    {
        "id": "HOLD-04",
        "requirement_class": "NO_SKILL_NEEDED",
        "case_type": "no_skill",
        "required_skills": [],
        "acceptable_skills": [],
        "fallback_candidates": [],
        "known_negative_examples": ["gcloud", "gsd-fast"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Direct SQL dialect translation. Negative control for routing threshold evaluation."
    },
    {
        "id": "HOLD-05",
        "requirement_class": "AMBIGUOUS_OR_UNCERTAIN",
        "case_type": "context_dependent",
        "required_skills": [],
        "acceptable_skills": ["gsd-progress", "gsd-check-todos", "gsd-stats"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-extensions", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "ambiguous",
        "notes": "Context-dependent query: appropriate tool depends on whether user needs phase roadmap progress, granular todos, or timeline metrics."
    },
    {
        "id": "HOLD-06",
        "requirement_class": "AMBIGUOUS_OR_UNCERTAIN",
        "case_type": "capability_gap",
        "required_skills": [],
        "acceptable_skills": [],
        "fallback_candidates": ["cookie-debugging", "modern-web-guidance"],
        "known_negative_examples": ["gsd-plan-phase", "gcloud"],
        "incompatibility_rules": [
            {
                "skill": "cookie-debugging",
                "scope": "live_safari_inspection",
                "reason": "Requires Chrome DevTools MCP connection to a Chromium-based browser; cannot attach to or inspect Apple Safari.",
                "evidence": "cookie-debugging/SKILL.md lines 1-100 rely strictly on Chrome DevTools MCP tools."
            }
        ],
        "difficulty": "hard",
        "notes": "Capability gap: zero installed skills provide Safari debugging. cookie-debugging and modern-web-guidance provide conceptual fallback on cookie attributes but cookie-debugging is incompatible for live Safari execution."
    },
    {
        "id": "HOLD-07",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "hard_to_retrieve",
        "required_skills": ["gsd-add-backlog"],
        "acceptable_skills": ["gsd-note"],
        "fallback_candidates": [],
        "known_negative_examples": ["gsd-execute-phase", "chrome-devtools"],
        "incompatibility_rules": [],
        "difficulty": "hard",
        "notes": "Colloquial 'parking lot' backlog query. Method D held-out benchmark was invalidated due to 'parking' alias target leakage."
    },
    {
        "id": "HOLD-08",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "multi_skill",
        "required_skills": ["google-cloud-recipe-onboarding", "retrieving-developer-knowledge"],
        "acceptable_skills": ["gcloud", "google-cloud-recipe-auth"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Multi-skill GCP request requiring both initial project onboarding/billing setup and official developer doc retrieval."
    },
    {
        "id": "HOLD-09",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "duplicate_or_conflict",
        "required_skills": ["retrieving-developer-knowledge"],
        "acceptable_skills": ["finding-google-skills"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "gsd-plan-phase"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Target skill exists as content-identical packages under google-cloud-developer and google-developer-knowledge plugins (identical SHA256)."
    },
    {
        "id": "HOLD-10",
        "requirement_class": "REQUIRED_SKILL",
        "case_type": "single_skill",
        "required_skills": ["migrate-workflows"],
        "acceptable_skills": ["agy-customizations"],
        "fallback_candidates": [],
        "known_negative_examples": ["chrome-devtools", "gsheets"],
        "incompatibility_rules": [],
        "difficulty": "standard",
        "notes": "Matches migrate-workflows for migrating legacy workflows to SKILL.md."
    }
]

# 4. Attach stable package references to every record
for rec in dev_records + holdout_records:
    all_targets = rec['required_skills'] + rec['acceptable_skills'] + rec['fallback_candidates']
    rec['stable_target_packages'] = make_stable_refs(all_targets)

# 5. Write new files
dev_out_path = 'commandment_phase1/labels_dev_gold_v1.jsonl'
with open(dev_out_path, 'w', encoding='utf-8') as f:
    for rec in dev_records:
        f.write(json.dumps(rec) + '\n')

holdout_out_path = 'commandment_phase1/labels_holdout_exploratory_v1.jsonl'
with open(holdout_out_path, 'w', encoding='utf-8') as f:
    for rec in holdout_records:
        f.write(json.dumps(rec) + '\n')

print(f"Wrote {len(dev_records)} records to {dev_out_path}")
print(f"Wrote {len(holdout_records)} records to {holdout_out_path}")
