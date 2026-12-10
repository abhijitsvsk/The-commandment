# Development Validation Corpus v1: Audit and Integrity Report

**Artifact Classification:** `DEVELOPMENT_ONLY` (Development Validation Benchmark)  
**Creation Date:** 2026-10-30T00:52:41+05:30  
**Sample Size:** $N = 100$ evaluation queries across 5 partitions  
**Prompts Path:** [`development_validation_prompts_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/development_validation_prompts_v1.jsonl)  
**Prompts SHA-256:** `91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481` (21,619 B)  
**Labels Path:** [`development_validation_labels_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/development_validation_labels_v1.jsonl)  
**Labels SHA-256:** `0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724` (28,906 B)  

---

## 1. Corpus Purpose and Provenance Guardrails

1. **Development Purpose:** Authored as an independent, separately versioned development validation corpus ($N=100$) to evaluate candidate router architectures and confirm that improvements generalize across unseen test prompts before any future confirmation attempt.
2. **Strict Blinding Guardrails:**
   - Authored independently without access to individual failure prompts, labels, or error traces from consumed confirmation suites.
   - Screened blindly against the complete cumulative reference inventory of **591 reference prompts** across 6 corpora.
   - Zero historical calibration/confirmation query IDs, prompt texts, labels, or verbatim phrases are disclosed.
3. **Status:** Designated `DEVELOPMENT_ONLY`. This corpus is reserved for development model selection, validation, cross-validation, and ablation analysis. It does **not** constitute an independent confirmation suite.

---

## 2. Partition Allocation

| Partition | ID Range | Count | Percentage | Ground Truth Expectation | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `NEGATIVE_CONTROL` | `VAL1-001` – `VAL1-040` | 40 | 40.00% | Empty list `[]` (Abstain) | Core software engineering, algorithms, sysadmin, databases, and general frontend tasks solvable with baseline tooling |
| `REQUIRED_SINGLE` | `VAL1-041` – `VAL1-070` | 30 | 30.00% | Exactly 1 skill ID | Single installed skill requests spanning all catalog categories with natural phrasing variation |
| `REQUIRED_MULTI` | `VAL1-071` – `VAL1-085` | 15 | 15.00% | 2 to 3 skill IDs | Multi-skill workflows combining frontend, performance, cloud infra, automation, REA, or GSD |
| `CAPABILITY_GAP` | `VAL1-086` – `VAL1-095` | 10 | 10.00% | Empty list `[]` (Abstain) | Explicit requests for unsupported platforms/frameworks (AWS SAM, Amazon EKS, Azure Bicep, Cosmos DB, Snowflake, Datadog, Salesforce Apex, Pulumi, Jenkins, Unreal Engine 5) |
| `CROSS_PROVIDER_EDGE`| `VAL1-096` – `VAL1-100` | 5 | 5.00% | 1 to 2 GCP skills | Cloud migration and comparative architecture queries mentioning external providers but requiring GCP skills |
| **Total** | `VAL1-001` – `VAL1-100` | **100** | **100.0%** | — | Comprehensive development validation suite |

---

## 3. Blinded Anti-Leakage Screening Results

Screened against all **591 cumulative reference queries** across 6 historical and development corpora:
- Phase 1.6 Calibration Corpus: 121 queries
- Frozen Phase 2 Development Corpus: 80 queries
- Development Diagnostic Corpus v1: 30 queries
- Consumed Phase 1.7 Confirmation Suite v2: 100 queries
- Consumed Phase 1.7 Confirmation Suite v3: 100 queries
- Development Diagnostic Corpus v2: 160 queries

### Screening Metrics

| Metric | Result | Protocol Threshold | Status |
| :--- | :---: | :---: | :---: |
| **External 4-Gram Collisions** | **0** | Exactly 0 | **PASS** |
| **Maximum Reference Jaccard Similarity** | **0.5455** | $< 0.70$ | **PASS** |
| **Internal Pairwise 4-Gram Collisions** | **0** | Exactly 0 | **PASS** |
| **Maximum Internal Pairwise Jaccard** | **0.2174** | $< 0.70$ | **PASS** |
| **Protected Identifier Disclosures** | **0** | Exactly 0 | **PASS** |

All integrity criteria are fully satisfied.
