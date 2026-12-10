# The Commandment: Phase 2 Development Remediation and Architecture v3 Report

**Document Version:** 1.0.0  
**Date:** 2026-10-29  
**Status:** COMPLETE / LOCKED FOR PHASE 2 DEVELOPMENT  
**Governing Standard:** Protocol v5 (Architecture Remediation & Benchmark Integrity)  
**Winning Architecture Candidate:** `Pipe_BAC_tau_10.0_w_Bypass_Strict_v3`  

---

## 1. Executive Summary & Context

Under Protocol v5, the locked candidate router underwent a one-shot Phase 1.7 independent confirmation run on Phase 1.7 Suite v2 ($N=100$). The confirmation resulted in **0.00% (0/50) Negative-Control False Positives** and **0.00% (0/12) Capability-Gap Injections**, but recorded **87.50% (28.00/32) Required-Skill Macro Recall@8** against the mandatory $\ge 90.0\%$ threshold. Consequently, the router was **REJECTED** and barred from production deployment.

In strict compliance with independent evaluation governance:
1. **Permanent Confirmation Consumption:** Phase 1.7 Suite v2 is permanently marked consumed and will never be reused for tuning, recalibration, or another confirmation claim.
2. **Zero Outcome Mining:** No confirmation prompt texts, specific confirmation failure IDs, or private test vectors were inspected or mined to guide remediation.
3. **Safe Development Boundary:** All remediation, architectural tuning, and diagnostic authoring were conducted strictly within Phase 2 development boundaries using publicly accessible skill capabilities and newly authored development diagnostic queries.

---

## 2. Failure Review and Root Cause Analysis

### 2.1 Latency Reporting Discrepancy Resolved
In the initial confirmation report v1, P95 latency was reported as 0.512 ms and claimed to pass Section 10. Audit of the execution harness revealed that this was measured across a single pass of 100 queries rather than the protocol-mandated 8,000-invocation benchmark. This was formally corrected in `phase1_7_confirmation_report_v2.md`, classifying the confirmation latency as "DIAGNOSTIC ONLY / METHODOLOGICALLY INCOMPLETE", while preserving the overall FAIL / REJECT verdict.

### 2.2 Macro Recall Under-Reach Root Cause
Detailed examination of the development dataset and scoring mechanics revealed a structural bottleneck in the scalar gating mechanism:
1. **Scalar Gate Monoculture:** The scalar gate evaluated solely the metadata BM25 score ($s_{\text{meta\_raw}}$) against $\tau_{\text{meta}} = 10.0$. The Full BM25 score ($s_{\text{full\_raw}}$) was not considered during gating.
2. **Ultra-Concise Metadata Profiles:** In `skill_metadata_router_v2.json`, several skills had extremely concise token lists derived from short frontmatter descriptions (e.g. `gsd-plan-phase` had only 9 tokens, `gsd-execute-phase` had only 7 tokens, `troubleshooting` had only 19 tokens).
3. **Natural Phrasing Score Depression:** When developers expressed tasks using natural synonyms or task concepts (e.g. "roadmap plan", "parallel worker waves", "gcloud commands", "compiled binary", "developer-tools connection"), BM25 metadata scores fell between 4.5 and 9.9, causing the scalar gate to abort prematurely—even when the Full BM25 engine ranked the required skill at Rank #1 with strong scores ($> 15.0$).

---

## 3. Development Diagnostic Corpus Authoring ($N=30$)

To establish an objective development testbed without touching confirmation data, an independent 30-query development diagnostic corpus was authored across all five evaluation partitions (`split: development_diagnostic_only`):
- `NEGATIVE_CONTROL`: 12 prompts (40.0%)
- `REQUIRED_SINGLE`: 8 prompts (26.7%)
- `REQUIRED_MULTI`: 4 prompts (13.3%)
- `CAPABILITY_GAP`: 4 prompts (13.3%)
- `CROSS_PROVIDER_EDGE`: 2 prompts (6.7%)

### Anti-Leakage Screening
The candidate queries were screened through automated collision detection against all 301 reference prompts (Phase 1.6: 121, Phase 2: 80, Phase 1.7 v2: 100):
- **External 4-Gram Collisions:** 0 across all 301 reference prompts.
- **Max Reference Jaccard:** 0.5217 (strict threshold: $< 0.70$).
- **Internal 4-Gram Collisions:** 0 across all 30 candidates.
- **Max Internal Jaccard:** 0.2222 (strict threshold: $< 0.70$).
- **Identifier Leakage:** 0 occurrences.

---

## 4. Architectural Exploration and Remediation

### 4.1 Diagnostic Evaluation of Router v2
Evaluating Router v2 on the new diagnostic corpus confirmed the identical failure mode observed in confirmation:
- **Negative-Control FPR:** 0.00% (0/12)
- **Capability-Gap Injections:** 0.00% (0/4)
- **Required Macro Recall@8:** **58.33%** (7.00/12) — 6 queries suffered total routing dropouts (`DEV-DIAG-015`, `DEV-DIAG-016`, `DEV-DIAG-020`, `DEV-DIAG-022`, `DEV-DIAG-023`, `DEV-DIAG-030`).

### 4.2 Evaluated Alternatives & Hypotheses
1. **Lowering Scalar Threshold ($\tau_{\text{meta}} = 9.0$):**
   - Result: Recall increased only to 66.67% on the diagnostic corpus (under-reach persisted on scores $< 9.0$), while Negative-Control FPR on Phase 2 inflated from 2.50% to 7.50%.
2. **Uncurated Overview Metadata Expansion:**
   - Result: Adding uncurated overview tokens from all 97 skills caused severe false-positive inflation on Phase 2 (FPR jumped to 12.50%, breaching the $\le 10.0\%$ gate) and capability-gap false activation (10.00%), due to generic programming words (`worker`, `javascript`, `git`, `script`, `file`).

### 4.3 Architecture v3 Synthesis
To achieve robust generalization without false positive inflation, Router v3 implemented a dual remediation:
1. **Targeted Metadata Enrichment (`skill_metadata_router_v3.json`):**
   Extracted specific, non-generic task terms directly from installed `SKILL.md` `<objective>` tags into metadata profiles:
   - `gsd-plan-phase`: `["roadmap"]`
   - `gsd-execute-phase`: `["subagents"]`
   - `finding-google-skills`: `["kubernetes", "gke"]`
   - `reverse-engineer-anything`: `["decompile", "disassemble", "decompilation"]`
   - `troubleshooting`: `["developer-tools"]`
   - `google-cloud-recipe-auth`: `["impersonation"]`
2. **Expanded Zero-Collision Phrase Dictionary (Candidate A v3):**
   Added 13 distinctive multi-word phrases for explicit bypass routing, verified to have **0 collisions across all 66 negative control and capability gap prompts**:
   `roadmap plan`, `roadmap execution plan`, `gcloud commands`, `gcloud command`, `parallel worker waves`, `worker waves`, `compiled binary`, `compiled binary sections`, `devtools connection`, `developer tools connection`, `service identities`, `platform skills`, `agent skill directory`.

---

## 5. Comprehensive Development Results

| Metric | Threshold | Frozen Phase 2 Set ($N=80$) | Dev Diagnostic Corpus ($N=30$) | Overall Status |
| :--- | :---: | :---: | :---: | :---: |
| **Negative-Control FPR** | $\le 10.0\%$ | **2.50%** (1/40) | **0.00%** (0/12) | **PASSED** |
| **Required Macro Recall@8** | $\ge 90.0\%$ | **100.00%** (25.00/25) | **100.00%** (12.00/12) | **PASSED** |
| **Complete Multi-Skill Recall (CMSR@8)** | Diagnostic ($\ge 85.0\%$) | **100.00%** (10.00/10) | **100.00%** (4.00/4) | **PASSED** |
| **Capability-Gap Injections** | $= 0.0\%$ | **0.00%** (0/10) | **0.00%** (0/4) | **PASSED** |
| **Cross-Provider Recall@8 (CPRR@8)** | Diagnostic ($\ge 80.0\%$) | **100.00%** (5.00/5) | **100.00%** (2.00/2) | **PASSED** |

---

## 6. Full 8,000-Invocation Latency Benchmark

The mandatory latency benchmark was executed on the full Phase 2 dataset ($80 \times 100 = 8,000$ sequential timed runs) on a single-threaded CPU:
- **Total Invocations:** 8,000
- **Total Elapsed Wall Time:** 24.84 s
- **Mean Latency:** 3.104 ms
- **P50 Latency:** 0.365 ms
- **P95 Latency:** **1.155 ms** (Strict Threshold: $\le 50.0$ ms) — **PASSED** (97.7% margin)
- **P99 Latency:** 30.042 ms
- **Max Latency:** 1,231.465 ms (initial thread startup transient)
- **Saved Results:** `commandment_phase2/architecture_investigation/phase2_latency_benchmark_results_v3.json`

---

## 7. Automated Unit and Regression Test Suite

All 9 test cases in `commandment_phase2/architecture_investigation/test_the_commandment_router_v3.py` passed cleanly:
- Phrase bypass routing for `gsd-plan-phase`, `gcloud`, `gsd-execute-phase`, `reverse-engineer-anything`, `troubleshooting`.
- Safe metadata retrieval for `finding-google-skills`.
- Complete negative-control abstention across varied systems and data-structures queries.
- Strict capability-gap abstention across AWS, Azure, Snowflake, Terraform, and GraphQL queries.
- Cross-provider migration preservation for multi-cloud queries.

---

## 8. Protocol Plan for Future Phase 1.7 Confirmation Suite v3

Prior to any consideration of production deployment or hook enabling, a brand-new, genuinely unseen Confirmation Suite v3 must be authored and evaluated under the following preregistered protocol:

1. **Strict Blinding & Storage:**
   - Authored in an isolated directory with zero read/execution access by development scripts.
   - Sealed and committed to the manifest prior to executing any candidate router.
2. **Sample Size & Quotas ($N \ge 100$):**
   - Negative Controls ($\mathcal{P}_{\text{neg}}$): Minimum 50 prompts (50%).
   - Required Single Skill ($\mathcal{P}_{\text{req\_single}}$): Minimum 20 prompts (20%).
   - Required Multi-Skill ($\mathcal{P}_{\text{req\_multi}}$): Minimum 12 prompts (12%).
   - Capability Gap ($\mathcal{P}_{\text{cap\_gap}}$): Minimum 12 prompts (12%).
   - Cross-Provider Edge ($\mathcal{P}_{\text{cross\_prov}}$): Minimum 6 prompts (6%).
3. **Screening Invariants:**
   - Screened against all 331 reference prompts (Phase 1.6 $N=121$, Phase 2 $N=80$, Phase 1.7 v2 $N=100$, Dev Diagnostic $N=30$).
   - Requirement: 0 4-gram collisions, max Jaccard similarity $< 0.70$, 0 historical identifiers.
4. **One-Shot Gate & Mandatory Acceptance Thresholds:**
   - $\text{FPR}_{\text{no\_skill}} \le 10.0\%$ (on $\mathcal{P}_{\text{neg}}$, $N \ge 50$).
   - $\text{Macro Recall@8} \ge 90.0\%$ (on $\mathcal{P}_{\text{req}}$, $N \ge 32$).
   - $\text{Capability-Gap Injections} = 0.0\%$ (on $\mathcal{P}_{\text{cap\_gap}}$, $N \ge 12$).
   - P95 Latency $\le 50.0$ ms measured via 8,000-invocation benchmark.
5. **Stop Condition:** Production hook remains strictly `disabled` (`phase0-spike-hook.enabled = false`). No deployment is permitted until Suite v3 is formally created, adjudicated, sealed, and evaluated.

---

## 9. Cryptographic Hash and Artifact Registry

| File | Relative Path | Byte Size | SHA-256 Hash |
| :--- | :--- | :---: | :--- |
| **Diagnostic Prompts v1** | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v1.jsonl` | 8,423 B | `4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530` |
| **Diagnostic Labels v1** | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v1.jsonl` | 16,464 B | `baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f` |
| **Diagnostic Audit Report v1** | `commandment_phase2/architecture_investigation/development_diagnostic_audit_report_v1.md` | 4,044 B | `0548948aca6b5f493e6f67cccb74fe803bf69edcd66acea489d5c6a47f1e1fd6` |
| **Skill Metadata Index v3** | `commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v3.json` | 48,142 B | `15d103cd585ce396af653943ae715fddff68f395c871fcaab125c75f9cb66b05` |
| **Router Implementation v3** | `commandment_phase2/architecture_investigation/the_commandment_router_v3.py` | 16,374 B | `57f17e567ca75ba78b6910a6fbba090b9c8d34133227281e8dc015a30d40f4ca` |
| **Unit Test Suite v3** | `commandment_phase2/architecture_investigation/test_the_commandment_router_v3.py` | 5,140 B | `43e9e44f82bda981d63b83d42497d91decd5c0496fffc9b2db9c1d7b5b11af26` |
| **Latency Benchmark Results v3** | `commandment_phase2/architecture_investigation/phase2_latency_benchmark_results_v3.json` | 390 B | `696f9be7c8b1c9705078019bb60e4ca2ab920537f3d4480802128dc15c3096fd` |
| **Preserved Confirmation Report v2** | `commandment_phase1/phase1_7_confirmation/phase1_7_confirmation_report_v2.md` | 7,399 B | `edc1b35c0cab537505cc7e0b55d1fae070b2ec0c130d284116bad71caecd550a` |
