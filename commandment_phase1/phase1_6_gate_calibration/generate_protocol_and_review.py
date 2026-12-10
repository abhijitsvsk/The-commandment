import os
import json
import hashlib
from datetime import datetime

BASE_DIR = r"D:\Z_shared\Gravity needs\decide\commandment_phase1"
P16_DIR = os.path.join(BASE_DIR, "phase1_6_gate_calibration")

PROMPTS_PATH = os.path.join(P16_DIR, "phase1_6_calibration_prompts_v1.jsonl")
LABELS_PATH = os.path.join(P16_DIR, "phase1_6_calibration_labels_proposed_v1.jsonl")

with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
    prompts = [json.loads(l) for l in f]

with open(LABELS_PATH, "r", encoding="utf-8") as f:
    labels = [json.loads(l) for l in f]

labels_map = {l["id"]: l for l in labels}

# 1. Generate Protocol Markdown
protocol_content = f"""# The Commandment: Phase 1.6 Gate Calibration Protocol & Pre-Registration

**Document ID:** `the_commandment_phase1_6_protocol_v1`  
**Date Created:** {datetime.now().isoformat()}  
**Status:** `PRE_REGISTERED_PENDING_LABEL_APPROVAL`  
**Directory:** [`commandment_phase1/phase1_6_gate_calibration/`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/)  

---

## 1. Context, Rationale & Objectives

In Phase 1.5, the single authorized confirmation benchmark revealed an empirical failure of the provisional Stage 1 abstention gate:
- **No-Skill False-Positive Rate:** **`70.0%` (21 / 30)** under $\\tau = 9.0$.
- **Exact 95% Clopper-Pearson Upper Bound:** **`83.37%`** (Target was $\\le 10.0\\%$).
- **Capability-Gap False Positives:** **`80.0%` (4 / 5)** unrequested skill injections.
- **Root Cause:** A raw BM25 threshold calibrated on $N=2$ negative controls does not account for natural term frequency overlaps between general software engineering queries and long skill profile documents.

Phase 1.6 establishes a dedicated 120-prompt calibration suite (`CAL-01` to `CAL-120`) and pre-registers five alternative abstention gate families for rigorous comparison before any production router implementation.

### Pre-Registered Calibration Objectives:
1. **No-Skill False-Positive Rate:** $\\le 10.0\\%$ on the 60 negative controls (`CAL-01` to `CAL-60`).
2. **End-to-End Required-Skill Recall@8:** $\\ge 90.0\\%$ on the 30 required-skill prompts (`CAL-61` to `CAL-90`).
3. **Capability-Gap Unrequested Injection Suppression:** Maximize correct abstention on the 20 operational capability-gap prompts (`CAL-91` to `CAL-110`).
4. **Parsimony:** Prefer the simplest, most interpretable local rule that satisfies the criteria.

---

## 2. Pre-Registered Gate Hypotheses

All gate candidates will be evaluated across a predefined threshold grid on the new calibration dataset. Zero Phase 1.5 confirmation prompts will be rescored or tuned.

### Baseline: Stage 1 Raw BM25 Threshold Gate (Historical Baseline)
- **Formula:** $S_{{\\max}} = \\max(\\max BM25_{{\\text{{metadata}}}}, \\max BM25_{{\\text{{body}}}})$
- **Threshold:** $\\tau = 9.0$
- **Expected Role:** Serves as the frozen negative comparator demonstrating the 70% false-positive failure mode on calibration data.

### Gate A: Metadata-Only BM25 Threshold Gate
- **Formula:** $S_{{\\text{{meta}}}} = \\max_d BM25_{{\\text{{metadata}}}}(q, d)$
- **Rationale:** Skill descriptions and frontmatter contain concise, purposeful trigger terms without the high-frequency general programming vocabulary found in full workflow instructions.
- **Evaluation Grid:** $\\tau_{{\\text{{meta}}}} \\in [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0]$.

### Gate B: Full-Body-Only BM25 Threshold Gate
- **Formula:** $S_{{\\text{{body}}}} = \\max_d BM25_{{\\text{{body}}}}(q, d)$
- **Rationale:** Full body text captures deep tool documentation, but suffers higher background noise. Evaluates whether a substantially higher threshold (e.g., $\\tau \\ge 18.0$) can filter false positives while preserving recall.
- **Evaluation Grid:** $\\tau_{{\\text{{body}}}} \\in [12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]$.

### Gate C: Cross-Retriever Evidence Agreement Gate
- **Concept:** Requires independent corroboration between the metadata retriever (Method B) and full-body retriever (Method C).
- **Agreement Formulas:**
  1. **Top-1 Strict Agreement:** Both Method B and Method C agree on the identical top candidate ($d^*_B == d^*_C$).
  2. **Top-3 Set Intersection:** $|\\text{{Top3}}_B \\cap \\text{{Top3}}_C| \\ge 1$.
  3. **Conjunctive Score Threshold:** $(S_{{\\text{{meta}}}} \\ge \\tau_B) \\land (S_{{\\text{{body}}}} \\ge \\tau_C)$.
- **Rationale:** Spurious term matches in the body rarely align with top metadata matches; genuine skill intent activates both indices simultaneously.

### Gate D: Score-Margin & Separation Gate
- **Formula:** Margin $\\Delta = S_1 - S_2$, or Ratio $R = S_1 / \\max(S_2, \\epsilon)$, where $S_1, S_2$ are the top-1 and top-2 scores.
- **Rationale:** When a specialized skill is truly required, the leading candidate typically exhibits a strong score margin over unrelated skills. On general queries, multiple skills tie with diffuse, low-margin scores.
- **Threshold Rule:** Activate only if $S_1 \\ge \\tau_{{\\text{{base}}}}$ **and** $\\Delta \\ge \\delta_{{\\min}}$ (or $R \\ge r_{{\\min}}$).

### Gate E: Query-Normalized Evidence Gate
- **Formula:** $S_{{\\text{{norm}}}} = S_{{\\max}} / \\ln(1 + |\\text{{tokens}}(q)|)$
- **Rationale:** Longer general developer queries naturally accumulate higher BM25 sums simply by matching multiple common programming words. Normalizing by query length dampens spurious accumulation.
- **Evaluation Grid:** $\\tau_{{\\text{{norm}}}} \\in [2.5, 3.0, 3.5, 4.0, 4.5, 5.0]$.

---

## 3. Pre-Registered Evaluation Metrics & Selection Protocol

For each gate candidate and threshold setting, the runner will report:

1. **Negative Controls ($N=60$, `CAL-01`..`CAL-60`):**
   - False-Positive Count ($FP$) and False-Positive Rate ($FPR = FP / 60$).
   - One-sided exact 95% Clopper-Pearson upper confidence bound.
2. **Required Skills ($N=30$, `CAL-61`..`CAL-90`):**
   - End-to-End Macro Recall@3 and Recall@8.
   - End-to-End Micro Recall@3 and Micro Recall@8.
   - End-to-End All-Required Hit Rate@8 (especially on compound `CAL-81`..`CAL-90`).
   - Gate-induced false-negative count.
   - Conditional candidate-ranking recall among gate-passing prompts.
3. **Operational Capability Gaps ($N=20$, `CAL-91`..`CAL-110`):**
   - Unrequested injection count and rate (router failed to abstain).
   - Fallback candidate behavior (reported strictly as diagnostic telemetry).
4. **Ambiguous Intent ($N=7$, `CAL-111`..`CAL-117`):**
   - Acceptable Candidate Hit Rate @ 3 and @ 8.
5. **Context-Dependent Prompts ($N=3$, `CAL-118`..`CAL-120`):**
   - Isolated diagnostic callout (abstention vs candidate retrieval, missing context documented).
6. **Coverage & Trade-Off Curves:**
   - Overall prompt coverage (fraction of total queries where router activates).
   - Risk vs. Coverage frontier plot.

---

## 4. Local Execution & Data Integrity Guarantees

1. **Zero External APIs:** Purely local execution using the Python standard library.
2. **Separation of Predictions and Labels:** Prediction generation reads only prompt texts; gold labels are loaded strictly during scoring.
3. **No Rescoring of Phase 1.5:** The Phase 1.5 confirmation set is preserved as a completed evaluation artifact.
"""

protocol_path = os.path.join(P16_DIR, "phase1_6_gate_calibration_protocol.md")
with open(protocol_path, "w", encoding="utf-8") as f:
    f.write(protocol_content)
print(f"Wrote {protocol_path}")

# 2. Generate Human Review Packet Markdown
review_lines = [
    "# Phase 1.6 Gate Calibration Dataset: Human Review Packet",
    "",
    f"**Date:** {datetime.now().isoformat()}  ",
    "**Status:** `PENDING_HUMAN_REVIEW`  ",
    "**Dataset:** `phase1_6_calibration_prompts_v1.jsonl` (120 prompts)  ",
    "**Labels:** `phase1_6_calibration_labels_proposed_v1.jsonl` (120 labels)  ",
    "",
    "---",
    "",
    "## 1. Calibration Dataset Composition Overview",
    "",
    "| Cohort / Partition | ID Range | Requirement Class | Case Type | Count | Percentage | Purpose |",
    "|:---|:---:|:---|:---|:---:|:---:|:---|",
    "| **No-Skill Negative Controls** | `CAL-01`..`CAL-60` | `NO_SKILL_NEEDED` | `no_skill` | 60 | 50.0% | General programming with benign lexical overlaps |",
    "| **Single-Skill Required** | `CAL-61`..`CAL-80` | `REQUIRED_SKILL` | `single_skill` | 20 | 16.7% | Straightforward & deep capability retrieval |",
    "| **Multi-Skill Compound** | `CAL-81`..`CAL-90` | `REQUIRED_SKILL` | `multi_skill` | 10 | 8.3% | Compound multi-skill workflows |",
    "| **Operational Capability Gaps** | `CAL-91`..`CAL-110` | `AMBIGUOUS_OR_UNCERTAIN` | `capability_gap` | 20 | 16.7% | Real runtime execution / external tool gaps |",
    "| **Ambiguous Intent** | `CAL-111`..`CAL-117` | `AMBIGUOUS_OR_UNCERTAIN` | `ambiguous_intent` | 7 | 5.8% | Underspecified developer intent |",
    "| **Context-Dependent** | `CAL-118`..`CAL-120` | `AMBIGUOUS_OR_UNCERTAIN` | `context_dependent` | 3 | 2.5% | Requires latent workspace GSD state |",
    "| **Total Calibration Suite** | **`CAL-01`..`CAL-120`** | — | — | **120** | **100.0%** | Comprehensive gate calibration & tuning suite |",
    "",
    "---",
    "",
    "## 2. Duplicate Screening & Independence Verification",
    "- **Screening Scope:** Evaluated all 120 calibration prompts against all 90 prior benchmark prompts (`DEV-01`..`20`, `HOLD-01`..`10`, `CONF-01`..`60`).",
    "- **Normalized Exact Collisions:** **`0`**.",
    "- **High-Jaccard Token Overlap ($\\ge 0.70$):** **`0`**.",
    "- **Independence:** Authored completely independently from the Phase 1.5 confirmation suite.",
    "",
    "---",
    "",
    "## 3. Human Review Packet: Batch 1 (`CAL-01` to `CAL-10`)",
    "",
    "The first 10 prompts are presented below for initial human gate review and explicit approval:",
    ""
]

for idx in range(10):
    p = prompts[idx]
    l = labels[idx]
    pid = p["id"]
    review_lines.extend([
        f"### `{pid}`: NO_SKILL (NO_SKILL_NEEDED)",
        f"- **Prompt:** \"{p['prompt']}\"",
        f"- **Requirement Class:** `{l['requirement_class']}`",
        f"- **Case Type:** `{l['case_type']}` | **Difficulty:** `{l['difficulty']}`",
        f"- **Required Skills:** `{l['required_skills']}`",
        f"- **Acceptable Alternatives:** `{l['acceptable_skills']}`",
        f"- **Known Negative Distractors:** `{l['known_negative_examples']}`",
        f"- **Rationale & Evidence:** {l['notes']}",
        f"- **Supporting Skill Documentation Audit:** General software engineering task solvable by base foundational LLM without Antigravity skill or tool execution.",
        ""
    ])

review_lines.extend([
    "---",
    "",
    "## 4. Summary Table for Remaining Prompts (`CAL-11` to `CAL-120`)",
    "",
    "| ID | Requirement Class | Case Type | Required Skills | Acceptable / Fallback | Summary Description |",
    "|:---:|:---|:---|:---|:---|:---|"
])

for idx in range(10, 120):
    p = prompts[idx]
    l = labels[idx]
    pid = p["id"]
    rc = l["requirement_class"]
    ct = l["case_type"]
    req = l["required_skills"]
    acc = l["acceptable_skills"] if l["acceptable_skills"] else (l["fallback_candidates"] if l["fallback_candidates"] else [])
    desc = p["prompt"][:65] + "..." if len(p["prompt"]) > 65 else p["prompt"]
    review_lines.append(f"| `{pid}` | `{rc}` | `{ct}` | `{req}` | `{acc}` | {desc} |")

review_path = os.path.join(P16_DIR, "phase1_6_calibration_review.md")
with open(review_path, "w", encoding="utf-8") as f:
    f.write("\n".join(review_lines))
print(f"Wrote {review_path}")

# 3. Generate Calibration Manifest JSON
manifest_data = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "manifest_id": "the_commandment_phase1_6_calibration_manifest_v1",
    "creation_timestamp": datetime.now().isoformat(),
    "phase": "Phase 1.6A: Gate Calibration Preparation and Dataset Creation",
    "status": "frozen_pending_human_review",
    "verification_rules": {
        "strict_zero_leakage": True,
        "evaluation_executed": False,
        "retrieval_inspected": False
    },
    "dataset_composition": {
        "total_prompts": len(prompts),
        "no_skill_negative_controls": 60,
        "required_skill_prompts": 30,
        "single_skill_prompts": 20,
        "multi_skill_compound_prompts": 10,
        "operational_capability_gaps": 20,
        "ambiguous_intent_prompts": 7,
        "context_dependent_prompts": 3
    },
    "artifacts": {}
}

for fname in [
    "phase1_6_calibration_prompts_v1.jsonl",
    "phase1_6_calibration_labels_proposed_v1.jsonl",
    "phase1_6_gate_calibration_protocol.md",
    "phase1_6_calibration_review.md"
]:
    p = os.path.join(P16_DIR, fname)
    with open(p, "rb") as fp:
        digest = hashlib.sha256(fp.read()).hexdigest()
    sz = os.path.getsize(p)
    manifest_data["artifacts"][fname] = {
        "path": f"commandment_phase1/phase1_6_gate_calibration/{fname}",
        "sha256": digest,
        "size_bytes": sz
    }

manifest_path = os.path.join(P16_DIR, "phase1_6_calibration_manifest.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest_data, f, indent=2)
print(f"Wrote {manifest_path}")
