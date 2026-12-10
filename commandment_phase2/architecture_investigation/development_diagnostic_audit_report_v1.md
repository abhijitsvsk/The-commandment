# The Commandment: Development Diagnostic Corpus Audit Report v1

**Date:** 2026-10-29  
**Status:** SEALED FOR DEVELOPMENT DIAGNOSTIC USE ONLY  
**Governing Standard:** Protocol v5 (Development Diagnostic Screening)  
**Target Identifier:** `development_diagnostic_corpus_v1`  
**Split Designation:** `development_diagnostic_only`  

---

## 1. Purpose and Operational Constraints

Following the one-shot independent confirmation run of Router v2 on Phase 1.7 Suite v2 (which revealed an 87.50% Required-Skill Macro Recall@8 failure against the $\ge 90.0\%$ threshold while achieving 0.00% False Positives and 0.00% Capability-Gap Injections), this diagnostic corpus was constructed exclusively for development-level architectural analysis and diagnostic verification.

### Strict Governance Rules:
1. **No Confirmation Overlap or Leakage:** No individual query texts, specific failed prompt identifiers, or private confirmation artifacts from the consumed Phase 1.7 Suite v2 were referenced or mined to construct this corpus.
2. **Strict Development Designation:** Every entry carries `"split": "development_diagnostic_only"`. This corpus is an internal diagnostic tool to measure natural language retrieval under-reach and must **never** be claimed or represented as an independent confirmation suite.
3. **Sealed Filesystem Artifacts:** Prompts and labels are recorded in immutable, versioned files registered in the project manifest.

---

## 2. Corpus Composition and Partition Breakdown

The corpus comprises exactly $N=30$ newly authored, realistic developer queries spanning all five preregistered evaluation partitions:

| Partition | Target Count | Actual Count | Percentage | Intended Evaluative Purpose |
| :--- | :---: | :---: | :---: | :--- |
| `NEGATIVE_CONTROL` | 12 | 12 | 40.0% | General coding, systems, and admin tasks requiring zero skill activation (verifying abstention). |
| `REQUIRED_SINGLE` | 8 | 8 | 26.7% | Single-skill tasks expressed in varied natural phrasing (testing recall across core skills). |
| `REQUIRED_MULTI` | 4 | 4 | 13.3% | Multi-intent requests demanding complementary skill pairs (testing composite routing). |
| `CAPABILITY_GAP` | 4 | 4 | 13.3% | Out-of-catalog vendor requests (AWS CDK, Azure, Snowflake, Terraform Cloud) demanding abstention. |
| `CROSS_PROVIDER_EDGE` | 2 | 2 | 6.7% | Boundary migration queries combining cloud providers where an installed skill is specifically required. |
| **Total** | **30** | **30** | **100.0%** | Comprehensive cross-partition diagnostic coverage. |

---

## 3. Pre-Sealing Anti-Leakage Screening

Prior to sealing, all 30 candidate queries were screened through an automated lexical and n-gram collision engine against the complete catalog of historical and active queries ($N=301$ total):
- Phase 1.6 Calibration Corpus ($N=121$)
- Phase 2 Development Frozen Dataset ($N=80$)
- Phase 1.7 Confirmation Suite v2 ($N=100$)

### Screening Metrics:
- **Identifier Leakage:** 0 occurrences (no `CAL-`, `CONF-`, `PH2-`, or `PH17-` tokens present).
- **External 4-Gram Collisions:** 0 across all 301 reference prompts.
- **Max Reference Jaccard Similarity:** 0.5217 (strict threshold: $< 0.70$).
- **Internal 4-Gram Collisions:** 0 across all 30 candidate prompts.
- **Max Internal Jaccard Similarity:** 0.2222 (strict threshold: $< 0.70$).

---

## 4. File Registry and Cryptographic Hashes

| File | Relative Path | Byte Size | SHA-256 Hash |
| :--- | :--- | :---: | :--- |
| **Prompts v1** | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v1.jsonl` | 8,423 B | `4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530` |
| **Labels v1** | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v1.jsonl` | 16,464 B | `baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f` |

---

## 5. Certification

This diagnostic corpus is certified free of lexical collisions, compliant with the five-partition architecture, and sealed exclusively for internal development diagnostic evaluation.
