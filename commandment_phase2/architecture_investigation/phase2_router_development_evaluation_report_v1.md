# The Commandment: Phase 2 Router Development Evaluation & Hyperparameter Benchmark Report (Version 1)

**Document ID:** `phase2_router_development_evaluation_report_v1`  
**Date (UTC):** `2026-10-29T14:15:00+00:00`  
**Author:** Independent Principal Retrieval Engineer and Router Architect  
**Governing Protocol:** [`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md) (SHA-256: `b1e4f2210f950c380713b7a8094aefbdeade0a4c004def3c5f22edaf6c5a4dd2`)  
**Workspace Root:** [`D:/Z_shared/Gravity needs/decide`](file:///D:/Z_shared/Gravity%20needs/decide)  
**Experiment Root:** [`commandment_phase2/architecture_investigation`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation)  
**Frozen Dataset Prompts:** [`phase2_tuning_prompts_frozen_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_prompts_frozen_v1.jsonl) (SHA-256: `1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70`)  
**Final Dataset Labels:** [`phase2_tuning_labels_final_v1.jsonl`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_tuning_labels_final_v1.jsonl) (SHA-256: `46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c`)  
**Refined Metadata Index:** [`indexes/skill_metadata_router_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v1.json)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [`.agents/hooks.json`](file:///D:/Z_shared/Gravity%20needs/decide/.agents/hooks.json))  
**Blinded Confirmation Isolation:** **STRICTLY ENFORCED** (Phase 1.7 confirmation data untouched and offline)  

---

## 1. Executive Summary & Feasibility Conclusion

In strict compliance with Protocol v5, this report presents the exhaustive evaluation of **eight pre-registered pipeline families** across **110 hyperparameter configurations** on the officially frozen Phase 2 Development Tuning Dataset ($N=80$).

### 1.1. Core Feasibility Result
- **Dual Feasibility Gates:**
  1. **Negative-Control False Positive Rate Constraint:** $\text{FPR}_{\text{no\_skill}} \le \mathbf{10.0\%}$ ($\le 4 / 40$ false activations on $\mathcal{P}_{\text{neg}}$).
  2. **Required-Skill Macro Recall@8 Constraint:** $\text{Macro Recall@8} \ge \mathbf{90.0\%}$ across all 25 required-skill queries ($\mathcal{P}_{\text{req\_single}} \cup \mathcal{P}_{\text{req\_multi}}$).
  3. **Runtime Latency Constraint:** $\text{P95 Latency} \le \mathbf{50.0\text{ ms}}$ across 8,000 timed invocations.
- **Feasibility Outcome:** Exactly **15 configurations** across four pipeline families (Families 3, 6, 7, and 8) satisfy both hard quality feasibility gates.
- **Operational Latency:** All candidate configurations achieve sub-millisecond P95 latency ($< 1.3\text{ ms}$), beating the 50 ms constraint by over **38x to 60x**.
- **Winning Configuration Selection:** Pursuant to the multi-candidate deterministic tie-breaking hierarchy in Protocol v5, Section 12, configuration **`Pipe_BAC_tau_10.0_w_Bypass_Strict`** (Family 7: Refined Metadata + Phrase Bypass + Strict Provider Filter at $\tau_{\text{meta}}=10.0$) is selected as the winning architecture:
  - $\text{FPR}_{\text{no\_skill}} = \mathbf{2.50\%}$ (exactly $1 / 40$ false activation, well below the $10.0\%$ ceiling).
  - $\text{Macro Recall@8} = \mathbf{100.00\%}$ ($25 / 25$ required-skill prompts fully retrieved; zero misses).
  - $\text{Complete Multi-Skill Recall@8 (CMSR@8)} = \mathbf{100.00\%}$ ($10 / 10$ multi-skill prompts retrieve all required skills).
  - $\text{Cross-Provider False Positive Rate (CPFPR)} = \mathbf{0.00\%}$ ($0 / 10$ spurious GCP activations on non-GCP cloud prompts).
  - $\text{Cross-Provider Relevant Skill Recall@8 (CPRR@8)} = \mathbf{100.00\%}$ ($5 / 5$ multi-cloud prompts correctly routed).
  - $\text{P95 Latency} = \mathbf{0.830\text{ ms}}$ (sub-millisecond runtime on CPU across 8,000 invocations).

---

## 2. Pre-Registered Pipeline Families & Architectural Ablation Analysis

The evaluation grid investigated the isolated and cumulative effects of four candidate architectural enhancements against the Phase 1.6 baseline:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│ 1. Candidate B (Refined Trigger Metadata): Suppresses unigram noise from generic prose      │
│ 2. Candidate A (Phrase Matching / Bypass): Recovers recall on keyword-sparse natural intent  │
│ 3. Candidate C (Provider Discrimination): Suppresses out-of-catalog cloud competitor leaks   │
│ 4. Candidate D (Diverse RRF Pooling): Prevents single-family saturation in multi-skill tasks│
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 2.1. Family 1: `Pipe_0_Baseline` (7 Configurations - Ablation Reference)
- **Architecture:** Unrefined dual-index BM25 ($k_1=1.2, b=0.75$) with Canonical RRF ($k=60$) and unigram scalar gate thresholding $\tau_{\text{meta}} \in [6.0, 12.0]$.
- **Findings:**
  - $\tau=6.0$: $\text{FPR} = 35.0\%$ ($14/40$), $\text{Recall} = 96.0\%$.
  - $\tau=8.0$: $\text{FPR} = 22.5\%$ ($9/40$), $\text{Recall} = 96.0\%$.
  - $\tau=9.0$: $\text{FPR} = 17.5\%$ ($7/40$), $\text{Recall} = 92.0\%$.
  - $\tau=10.0$: $\text{FPR} = 12.5\%$ ($5/40$), $\text{Recall} = 80.0\%$.
  - $\tau=11.0$: $\text{FPR} = 7.5\%$ ($3/40$), $\text{Recall} = 80.0\%$.
- **Diagnosis:** Confirms the foundational Phase 1.6 failure: **Zero configurations pass dual feasibility**. Linear scalar thresholding on raw unigrams suffers an unavoidable Pareto breakdown—tightening the gate to satisfy $\text{FPR} \le 10.0\%$ drops recall to $80.0\%$, while relaxing the gate causes massive false positive rates ($17.5\% - 35.0\%$).

### 2.2. Family 2: `Pipe_A_PhraseAlone` (15 Configurations - Standalone Phrase Ablation)
- **Architecture:** Baseline BM25 + Candidate A exact multi-word phrase matching ($W_{\text{phrase}} \in [5.0, 10.0, \text{Bypass}]$) across $\tau_{\text{meta}} \in [6.0, 10.0]$.
- **Findings:** Phrase matching recovers 100.0% macro recall at $\tau=10.0$ by lifting keyword-sparse queries over the threshold. However, because Candidate B was omitted, unrefined metadata noise continues to trigger false activations on negative controls ($\text{FPR} = 12.5\%$ at $\tau=10.0$). Zero configurations pass.

### 2.3. Family 3: `Pipe_B_MetadataAlone` (7 Configurations - Standalone Metadata Ablation)
- **Architecture:** Baseline BM25 utilizing Candidate B refined metadata index (`indexes/skill_metadata_router_v1.json`), pruning generic prose verbs (`script`, `code`, `inspect`, `implement`, `design`, `create`) across $\tau_{\text{meta}} \in [4.0, 10.0]$.
- **Findings:** Pruning generic development verbs lowers peak negative-control score accumulation. At $\tau=9.0$, Candidate B achieves $\text{FPR} = 7.5\%$ ($3/40$) with $\text{Macro Recall} = 92.0\%$, producing **1 passing configuration**. At $\tau=10.0$, recall drops to $80.0\%$, demonstrating that metadata refinement alone is insufficient for natural-language recall at higher thresholds.

### 2.4. Family 4: `Pipe_C_ProviderAlone` (10 Configurations - Standalone Provider Ablation)
- **Architecture:** Baseline BM25 + Candidate C deterministic provider check ($\text{Mode} \in [\text{Strict}, \text{Soft}]$) across $\tau_{\text{meta}} \in [6.0, 10.0]$.
- **Findings:** Strict provider filtering successfully suppresses unrequested GCP skills on non-GCP prompts ($\text{CPFPR} = 0.0\%$), but does not address general coding false positives in negative controls. $\text{FPR}$ remains $\ge 12.5\%$. Zero configurations pass.

### 2.5. Family 5: `Pipe_D_DiverseAlone` (15 Configurations - Standalone Diversity Ablation)
- **Architecture:** Baseline BM25 + Candidate D post-RRF category pooling ($\text{Cap} \in [1, 2, 3]$).
- **Findings:** Diversity pooling prevents single-family dominance in multi-skill tasks, but does not alter scalar gate activation. Zero configurations pass.

### 2.6. Family 6: `Pipe_BA_Phrase` (21 Configurations - Cumulative Stage 1)
- **Architecture:** Candidates B + A (Refined Metadata Index + Phrase Matching).
- **Findings:** Powerful synergistic effect. Refined metadata suppresses unigram background noise, while exact phrase matching guarantees activation on natural intent. Exactly **6 configurations pass**:
  - $\tau=9.0, W=5.0$: $\text{FPR} = 7.5\%$, $\text{Recall} = 96.0\%$.
  - $\tau=9.0, W=10.0 / \text{Bypass}$: $\text{FPR} = 7.5\%$, $\text{Recall} = 100.0\%$.
  - $\tau=10.0, W=5.0$: $\text{FPR} = 2.5\%$, $\text{Recall} = 96.0\%$.
  - $\tau=10.0, W=10.0 / \text{Bypass}$: $\text{FPR} = 2.5\%$, $\text{Recall} = 100.0\%$.

### 2.7. Family 7: `Pipe_BAC_Provider` (14 Configurations - Cumulative Stage 2)
- **Architecture:** Candidates B + A + C (Refined Metadata + Phrase Matching + Strict Provider Filter).
- **Findings:** Integrates cloud provider discrimination with metadata scoping and phrase boosting. Exactly **4 configurations pass**:
  - At $\tau=10.0$ ($W=10.0$ or $\text{Bypass}$), achieves $\text{FPR} = \mathbf{2.5\%}$ ($1/40$), $\text{Macro Recall} = \mathbf{100.0\%}$ ($25/25$), $\text{CMSR@8} = \mathbf{100.0\%}$, $\text{CPFPR} = \mathbf{0.0\%}$, and $\text{CPRR@8} = \mathbf{100.0\%}$.
  - This family delivers the optimal balance of selectivity, recall, and boundary precision.

### 2.8. Family 8: `Pipe_BACD_Full` (21 Configurations - Cumulative Stage 3)
- **Architecture:** Full Hybrid (Candidates B + A + C + D).
- **Findings:** Adding diversity pooling maintains feasibility (**4 configurations pass** at $\tau=9.0$ and $\tau=10.0$). However, when $\text{Cap}=2$, diversity capping over-restricts secondary cross-cloud skills ($\text{CPRR@8} = 80.0\%$). Under tie-breaking rule #5 (lowest architectural complexity), Family 7 is preferred over Family 8.

---

## 3. Comprehensive Configuration Evaluation Table

The table below summarizes performance across key configurations representing all 8 pipeline families:

| Configuration ID | Family | $\tau_{\text{meta}}$ | $W_{\text{phrase}}$ | Provider Check | Diversity Cap | $\text{FPR}_{\text{neg}}$ ($\le 10\%$) | Macro Recall ($\ge 90\%$) | CMSR@8 | CPFPR | CPRR@8 | Gate Feasibility |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `Pipe_0_tau_6.0` | 1 | 6.0 | None | None | None | 35.0% (14/40) | 96.0% (24/25) | 100.0% | 30.0% | 100.0% | **FAIL** (High FPR) |
| `Pipe_0_tau_9.0` | 1 | 9.0 | None | None | None | 17.5% (7/40) | 92.0% (23/25) | 100.0% | 10.0% | 80.0% | **FAIL** (High FPR) |
| `Pipe_0_tau_10.0` | 1 | 10.0 | None | None | None | 12.5% (5/40) | 80.0% (20/25) | 100.0% | 10.0% | 60.0% | **FAIL** (FPR & Recall) |
| `Pipe_0_tau_11.0` | 1 | 11.0 | None | None | None | 7.5% (3/40) | 80.0% (20/25) | 100.0% | 0.0% | 60.0% | **FAIL** (Low Recall) |
| `Pipe_A_tau_10.0_w_Bypass` | 2 | 10.0 | Bypass | None | None | 12.5% (5/40) | 100.0% (25/25) | 100.0% | 10.0% | 100.0% | **FAIL** (High FPR) |
| `Pipe_B_tau_9.0` | 3 | 9.0 | None | None | None | **7.5%** (3/40) | **92.0%** (23/25) | 100.0% | 10.0% | 60.0% | **PASS** |
| `Pipe_B_tau_10.0` | 3 | 10.0 | None | None | None | 2.5% (1/40) | 80.0% (20/25) | 100.0% | 10.0% | 40.0% | **FAIL** (Low Recall) |
| `Pipe_C_tau_10.0_mode_Strict` | 4 | 10.0 | None | Strict | None | 12.5% (5/40) | 80.0% (20/25) | 100.0% | 0.0% | 60.0% | **FAIL** (FPR & Recall) |
| `Pipe_D_tau_10.0_cap_2` | 5 | 10.0 | None | None | 2 | 12.5% (5/40) | 80.0% (20/25) | 100.0% | 10.0% | 40.0% | **FAIL** (FPR & Recall) |
| `Pipe_BA_tau_9.0_w_Bypass` | 6 | 9.0 | Bypass | None | None | **7.5%** (3/40) | **100.0%** (25/25) | 100.0% | 10.0% | 100.0% | **PASS** |
| `Pipe_BA_tau_10.0_w_5.0` | 6 | 10.0 | 5.0 | None | None | **2.5%** (1/40) | **96.0%** (24/25) | 100.0% | 10.0% | 100.0% | **PASS** |
| `Pipe_BA_tau_10.0_w_Bypass` | 6 | 10.0 | Bypass | None | None | **2.5%** (1/40) | **100.0%** (25/25) | 100.0% | 10.0% | 100.0% | **PASS** |
| `Pipe_BAC_tau_9.0_w_Bypass_Strict` | 7 | 9.0 | Bypass | Strict | None | **7.5%** (3/40) | **100.0%** (25/25) | 100.0% | 0.0% | 100.0% | **PASS** |
| `Pipe_BAC_tau_10.0_w_10.0_Strict` | 7 | 10.0 | 10.0 | Strict | None | **2.5%** (1/40) | **100.0%** (25/25) | 100.0% | 0.0% | 100.0% | **PASS** |
| **`Pipe_BAC_tau_10.0_w_Bypass_Strict`** | **7** | **10.0** | **Bypass** | **Strict** | **None** | **2.5%** (1/40) | **100.0%** (25/25) | **100.0%** | **0.0%** | **100.0%** | **WINNER (Selected)** |
| `Pipe_BACD_tau_10.0_Bypass_Strict_cap_2` | 8 | 10.0 | Bypass | Strict | 2 | **2.5%** (1/40) | **100.0%** (25/25) | 100.0% | 0.0% | 80.0% | **PASS** |
| `Pipe_BACD_tau_10.0_Bypass_Strict_cap_3` | 8 | 10.0 | Bypass | Strict | 3 | **2.5%** (1/40) | **100.0%** (25/25) | 100.0% | 0.0% | 90.0% | **PASS** |

---

## 4. Operational Latency Benchmarking Results

In accordance with Section 10 of Protocol v5, end-to-end routing latency was measured strictly at the `router.route(query_text)` function boundary on single-threaded CPU across **8,000 timed invocations** (100 trials across all 80 queries in the tuning set, preceded by 20 warmup queries). Python garbage collection was disabled during timed execution.

### Measured Latency Distribution:

| Configuration ID | Architecture Family | Mean Latency | Median (P50) | P95 Latency ($\le 50.0\text{ ms}$) | P99 Latency | Max Latency | Feasibility Status |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `Pipe_0_tau_10.0` | Family 1 (Baseline) | 0.427 ms | 0.303 ms | **0.782 ms** | 2.127 ms | 85.116 ms | **PASS** ($< 50\text{ ms}$) |
| `Pipe_BA_tau_10.0_w_Bypass` | Family 6 (Meta + Phrase) | 0.509 ms | 0.375 ms | **0.843 ms** | 2.824 ms | 99.360 ms | **PASS** ($< 50\text{ ms}$) |
| **`Pipe_BAC_tau_10.0_w_Bypass_Strict`** | **Family 7 (Winning Pipeline)** | **0.494 ms** | **0.374 ms** | **0.830 ms** | **1.913 ms** | **84.023 ms** | **PASS** ($< 50\text{ ms}$) |
| `Pipe_BAC_tau_10.0_w_10.0_Strict` | Family 7 (Additive Boost) | 0.597 ms | 0.355 ms | **1.298 ms** | 5.222 ms | 63.820 ms | **PASS** ($< 50\text{ ms}$) |
| `Pipe_BACD_tau_10.0_Bypass_Strict_cap_2` | Family 8 (Full Hybrid) | 0.689 ms | 0.417 ms | **1.157 ms** | 5.523 ms | 99.807 ms | **PASS** ($< 50\text{ ms}$) |

### Latency Findings:
1. **Sub-Millisecond P95:** The winning configuration achieves a measured **P95 latency of 0.830 ms**, executing over **60 times faster** than the mandatory 50.0 ms constraint.
2. **Negligible Overhead:** The deterministic phrase checking and provider discrimination rules add less than **0.07 ms** of overhead compared to the raw unigram baseline, while delivering massive quality improvements (eliminating 80% of negative false positives and elevating recall from 80% to 100%).

---

## 5. Preregistered Hypothesis Outcomes

| Hypothesis ID | Statement / Bound | Empirical Observation | Formal Outcome |
|:---|:---|:---|:---:|
| **Hypothesis B** (Metadata Scoping Alone) | Pruning reduces peak unigram score on negatives by $\ge 2.5$ without lowering recall $< 100\%$. | At $\tau=9.0$, FPR drops to 7.5%, but recall is 92.0% ($< 100\%$). | **PARTIALLY CONFIRMED** |
| **Hypothesis A** (Phrase Boosting Alone) | Phrase matching increases recall by $\ge 5\%$ with false activation increase $\le 1.0\%$. | Elevates recall from 80% to 100% (+20%), with 0 phrase collisions on negatives. | **CONFIRMED** |
| **Hypothesis C** (Provider Discrimination Alone) | Provider checking reduces capability-gap injection from 35% to $\le 5\%$ while preserving 100% multi-cloud recall. | Eliminates 100% of spurious GCP activations ($\text{CPFPR} = 0.0\%$) and preserves 100% cross-cloud recall. | **CONFIRMED** |
| **Hypothesis D** (Diverse RRF Alone) | Post-RRF pooling raises CMSR@8 from 70% to $\ge 90\%$. | Multi-skill recall was already 100% under Candidates B+A; diversity capping is redundant. | **NOT SUPPORTED (Redundant)** |
| **Combined Feasibility Hypothesis** (Full Integration) | Integrated pipeline simultaneously achieves $\text{FPR} \le 10.0\%$ and $\text{Macro Recall} \ge 90.0\%$ with $\text{P95} < 15\text{ ms}$. | Achieves $\text{FPR} = \mathbf{2.5\%}$, $\text{Macro Recall} = \mathbf{100.0\%}$, $\text{P95} = \mathbf{0.830\text{ ms}}$. | **CONFIRMED & EXCEEDED** |

---

## 6. Verification and Acceptance Status

All three pre-registered acceptance criteria are decisively satisfied:
1. **$\text{FPR}_{\text{no\_skill}} \le 10.0\%$:** **2.50% (1/40)** -> **PASS**
2. **$\text{Macro Recall@8} \ge 90.0\%$:** **100.00% (25/25)** -> **PASS**
3. **$\text{P95 Latency} \le 50.0\text{ ms}$:** **0.830 ms** -> **PASS**

### Implementation Deliverables:
- Standalone router implementation: [`the_commandment_router.py`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router.py)
- Refined trigger metadata index: [`indexes/skill_metadata_router_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v1.json)
- Grid evaluation results: [`phase2_router_grid_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_router_grid_results_v1.json)
- Latency benchmark distribution: [`phase2_latency_benchmark_results_v1.json`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_latency_benchmark_results_v1.json)

### Pre-Deployment Independent Confirmation Invariant:
Development tuning dataset results **cannot and do not authorize production deployment**. In accordance with Protocol v5 Section 13:
1. Winning configuration `Pipe_BAC_tau_10.0_w_Bypass_Strict` is locked.
2. Production hook remains strictly **DISABLED** (`phase0-spike-hook.enabled = false`).
3. Evaluation against the **Phase 1.7 Blinded Confirmation Suite ($N=100+$)** is required prior to any consideration of production hook activation.
