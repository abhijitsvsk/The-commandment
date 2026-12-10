import json
import os
import hashlib
from datetime import datetime

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

# 1. Load prompts and labels
with open(os.path.join(BASE_DIR, "blind_confirmation_prompts_v1.jsonl"), "r", encoding="utf-8") as f:
    prompts = [json.loads(line) for line in f]

with open(os.path.join(BASE_DIR, "blind_confirmation_labels_proposed_v1.jsonl"), "r", encoding="utf-8") as f:
    labels = [json.loads(line) for line in f]

labels_by_id = {l["id"]: l for l in labels}

# 2. Build blind_confirmation_review.md
md_lines = []
md_lines.append("# Phase 1.5: Fresh Blind Confirmation Dataset Review Packet")
md_lines.append("")
md_lines.append("**Date:** 2026-10-25")
md_lines.append("**Status:** PROPOSED FOR HUMAN REVIEW (NO EVALUATION EXECUTED)")
md_lines.append("**Integrity Guarantee:** STRICT BLIND PROTOCOL ENFORCED")
md_lines.append("")
md_lines.append("> [!IMPORTANT]")
md_lines.append("> **Zero-Leakage & Blind Evaluation Guarantee:** No retrieval rankings, BM25 scores, RRF calculations, or candidate lists were generated or inspected during the creation or review of this dataset. All 60 prompts are newly authored and completely independent of the historical 30-prompt development and exploratory partitions.")
md_lines.append("")
md_lines.append("---")
md_lines.append("")
md_lines.append("## 1. Confirmation Dataset Overview")
md_lines.append("")
md_lines.append("To independently confirm the retrieval engine and statistically validate the false-positive abstention gate before Phase 2, a fresh 60-prompt benchmark dataset has been authored from scratch:")
md_lines.append("")
md_lines.append("| Partition / Category | Count | Proportion | Evaluation Metric | Purpose |")
md_lines.append("| :--- | :---: | :---: | :--- | :--- |")
md_lines.append(r"| **No-Skill Negative Controls** (`CONF-01` to `CONF-30`) | 30 | 50.0% | False-Positive Rate (Target: $\le 10.0\%$) | Statistically validate abstention gate at 95% confidence |")
md_lines.append(r"| **Specialized Skill Prompts** (`CONF-31` to `CONF-50`) | 20 | 33.3% | Macro/Micro Recall@3/8, All-Req@8, MRR | Independent confirmation of candidate retrieval recall |")
md_lines.append(r"| **Ambiguous & Capability Gaps** (`CONF-51` to `CONF-60`) | 10 | 16.7% | Acceptable Hit Rate, Capability Gap Abstention | Audit diagnostic routing & out-of-scope abstention |")
md_lines.append(r"| **Total Confirmation Suite** | **60** | **100.0%** | Comprehensive Multi-Metric Suite | Unbiased system confirmation before prototype router build |")
md_lines.append("")
md_lines.append("---")
md_lines.append("")
md_lines.append("## 2. Statistical Power Analysis for False-Positive Validation")
md_lines.append("")
md_lines.append(r"A primary limitation identified in Phase 1.3 and 1.4 was that evaluating false positives on only $N=2$ negative controls was statistically inadequate to prove a false-positive rate $\le 10\%$.")
md_lines.append("")
md_lines.append("### Mathematical Derivation of Sample Size ($N=30$):")
md_lines.append("Under independent and identically distributed Bernoulli trials with false-positive probability $p$, the probability of observing $0$ false positives in $N$ trials is:")
md_lines.append("$$P(X = 0 \\mid p) = (1 - p)^N$$")
md_lines.append("")
md_lines.append("To establish a one-sided exact Clopper-Pearson 95% upper confidence bound $p_{\\text{upper}} \\le 0.10$ when 0 errors occur:")
md_lines.append("$$(1 - p_{\\text{upper}})^N \\ge 0.05 \\implies N \\ln(1 - p_{\\text{upper}}) \\ge \\ln(0.05) \\approx -2.99573$$")
md_lines.append("$$N \\ge \\frac{-2.99573}{\\ln(1 - 0.10)} = \\frac{-2.99573}{-0.10536} \\approx 28.43 \\implies N \\ge 29$$")
md_lines.append("")
md_lines.append("With $N = 30$ negative controls:")
md_lines.append("$$1 - p_{\\text{upper}} = e^{-2.99573 / 30} = e^{-0.099858} \\approx 0.90496 \\implies p_{\\text{upper}} = 1 - 0.90496 = 0.09504 \\; (9.50\\%)$$")
md_lines.append("")
md_lines.append("> [!TIP]")
md_lines.append("> If **zero false positives** are observed across the 30 negative controls during confirmation evaluation, the exact 95% upper bound on the false-positive rate will be **$9.50\\%$**, rigorously satisfying the requirement of $\\le 10.0\\%$.")
md_lines.append("> ")
md_lines.append("> **Operational Assumption:** This statistical validity holds provided the 30 negative controls represent the true operational distribution of general developer prompts where specialized skills are not required.")
md_lines.append("")
md_lines.append("---")
md_lines.append("")
md_lines.append("## 3. Human Review Packet: Proposed Labels")
md_lines.append("")
md_lines.append("The 60 proposed records are presented below for human review and approval. All skill names reference stable installations in [skill_inventory.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/skill_inventory.json).")
md_lines.append("")

for p in prompts:
    pid = p["id"]
    l = labels_by_id[pid]
    md_lines.append(f"### `{pid}`: {l['case_type'].upper()} ({l['requirement_class']})")
    md_lines.append(f"- **Prompt:** \"{p['prompt']}\"")
    md_lines.append(f"- **Requirement Class:** `{l['requirement_class']}`")
    md_lines.append(f"- **Case Type:** `{l['case_type']}` | **Difficulty:** `{l['difficulty']}`")
    md_lines.append(f"- **Required Skills:** `{l['required_skills']}`")
    md_lines.append(f"- **Acceptable Alternatives:** `{l['acceptable_skills']}`")
    if l['fallback_candidates']:
        md_lines.append(f"- **Fallback Candidates (Capability Gap):** `{l['fallback_candidates']}`")
    if l['incompatibility_rules']:
        md_lines.append(f"- **Incompatibility / Capability Boundary:** {'; '.join(l['incompatibility_rules'])}")
    if l['known_negative_examples']:
        md_lines.append(f"- **Known Negative Distractors:** `{l['known_negative_examples']}`")
    md_lines.append(f"- **Rationale & Evidence:** {l['notes']}")
    md_lines.append("")

review_file = os.path.join(BASE_DIR, "blind_confirmation_review.md")
with open(review_file, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))

print(f"Generated {review_file} successfully!")

# 3. Build blind_confirmation_manifest_v1.json
files_to_hash = [
    "benchmark_v1_5_config_candidate.json",
    "phase1_5_rRF_audit.md",
    "blind_confirmation_prompts_v1.jsonl",
    "blind_confirmation_labels_proposed_v1.jsonl",
    "blind_confirmation_review.md",
    "skill_inventory.json",
    "profiles.json"
]

manifest_data = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "manifest_id": "the_commandment_blind_confirmation_manifest_v1",
    "creation_timestamp": datetime.now().isoformat(),
    "phase": "Phase 1.5: RRF Audit and Fresh Blind Confirmation Set",
    "status": "frozen_pending_human_review",
    "verification_rules": {
        "strict_zero_leakage": True,
        "evaluation_executed": False,
        "retrieval_inspected": False
    },
    "artifacts": {}
}

for fname in files_to_hash:
    fpath = os.path.join(BASE_DIR, fname)
    with open(fpath, "rb") as fp:
        sha = hashlib.sha256(fp.read()).hexdigest()
    manifest_data["artifacts"][fname] = {
        "path": f"commandment_phase1/{fname}",
        "sha256": sha,
        "size_bytes": os.path.getsize(fpath)
    }

manifest_file = os.path.join(BASE_DIR, "blind_confirmation_manifest_v1.json")
with open(manifest_file, "w", encoding="utf-8") as f:
    json.dump(manifest_data, f, indent=2)

print(f"Generated {manifest_file} successfully!")
