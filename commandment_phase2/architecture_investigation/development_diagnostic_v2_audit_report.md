# Development Diagnostic Corpus v2: Audit and Integrity Report

**Artifact Classification:** `DEVELOPMENT_ONLY` (Not an independent confirmation suite)  
**Creation Date:** 2026-10-30T00:13:45+05:30  
**Sample Size:** $N = 160$ evaluation queries across 5 partitions  
**Prompts Path:** [`development_diagnostic_prompts_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/development_diagnostic_prompts_v2.jsonl)  
**Prompts SHA-256:** `155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12` (33,352 B)  
**Labels Path:** [`development_diagnostic_labels_v2.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/development_diagnostic_labels_v2.jsonl)  
**Labels SHA-256:** `42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741` (47,314 B)  

---

## 1. Corpus Purpose and Provenance Guardrails

1. **Development Purpose:** Created to expand development-only generalization testing beyond the original 30-query Diagnostic Corpus v1. Tests realistic linguistic variation, varied request lengths, implicit vs explicit intent, technical terminology, and edge cases.
2. **Strict Blinding Guardrail:** Authored strictly from neutral task briefs and installed catalog `SKILL.md` files. Zero access to or mining of consumed Phase 1.7 Suite v2 or Suite v3 records.
3. **Status:** Designated `DEVELOPMENT_ONLY`. It provides high-capacity development validation and cross-validation folding, but does **not** substitute for an independently sealed confirmation evaluation.

---

## 2. Partition Allocation

| Partition | ID Range | Count | Percentage | Description |
| :--- | :--- | :---: | :---: | :--- |
| `NEGATIVE_CONTROL` | `DEV2-001` – `DEV2-060` | 60 | 37.50% | General algorithms, Python, Go, C++, SQL, Git, Docker, networking, data structures; abstain `[]` |
| `REQUIRED_SINGLE` | `DEV2-061` – `DEV2-108` | 48 | 30.00% | Single installed skill requirements with varied technical language |
| `REQUIRED_MULTI` | `DEV2-109` – `DEV2-132` | 24 | 15.00% | Multi-domain queries requiring 2 to 3 installed skills simultaneously |
| `CAPABILITY_GAP` | `DEV2-133` – `DEV2-150` | 18 | 11.25% | Unsupported platforms (AWS, Azure, Pulumi, Snowflake, ROS, Unreal, Jenkins); abstain `[]` |
| `CROSS_PROVIDER_EDGE`| `DEV2-151` – `DEV2-160` | 10 | 6.25% | Multi-cloud migrations, hybrid VPC architectures, comparisons requiring GCP skills |
| **Total** | `DEV2-001` – `DEV2-160` | **160** | **100.0%** | Comprehensive development generalization benchmark |

---

## 3. Blinded Anti-Leakage Screening Results

Screened against all **431 reference queries** across 5 prior corpora (Phase 1.6 Calibration: 121, Phase 2 Development: 80, Dev Diagnostic v1: 30, Consumed Suite v2: 100, Consumed Suite v3: 100):

- **External 4-Gram Collisions:** **0** (Threshold: 0, PASS)
- **Prohibited Identifier Disclosures:** **0** (Threshold: 0, PASS)
- **Maximum Reference Jaccard Similarity:** **0.4000** (Threshold: $< 0.70$, PASS)
- **Internal Pairwise 4-Gram Collisions:** **0** across all 12,720 candidate pairs (Threshold: 0, PASS)
- **Maximum Internal Jaccard Similarity:** **0.2500** (Threshold: $< 0.70$, PASS)

---

## 4. Evaluation Folds for Grouped Cross-Validation

The corpus is partitioned into 4 leakage-resistant evaluation folds grouped by domain family:

- **Fold 1 (`web_frontend`):** 56 queries (36 frontend single/multi + 5 capability gaps + 15 negative controls)
- **Fold 2 (`cloud_infra`):** 50 queries (25 cloud infra single/multi + 10 cross-provider edge + 15 negative controls)
- **Fold 3 (`systems_and_data`):** 38 queries (8 reverse engineering + 3 memory runtime + 5 spreadsheets + 7 capability gaps + 15 negative controls)
- **Fold 4 (`agent_orchestration`):** 38 queries (17 agent/GSD/automation + 6 capability gaps + 15 negative controls)

Total: $56 + 50 + 38 + 38 = 182$ (fold evaluations with distributed negative control slices) across the 160 distinct queries.
