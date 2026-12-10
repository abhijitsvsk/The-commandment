# Router v4 Architecture Experiment Specification and Preregistered Grid

**Specification Date:** 2026-10-30T00:15:00+05:30  
**Governing Protocol:** Protocol v5 ([`phase2_architecture_experiment_protocol_v5.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md)) and Protocol Amendment 1 ([`phase2_protocol_v5_amendment_1_approved.md`](file:///D:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_protocol_v5_amendment_1_approved.md))  
**Objective:** Develop and evaluate candidate architectures for Router v4 that generalize to varied natural-language developer requests while strictly upholding all mandatory feasibility gates.  
**Evaluation Datasets:**
1. **Primary Development Benchmark:** Frozen Phase 2 Dataset ($N = 80$, `phase2_tuning_prompts_frozen_v1.jsonl` and `phase2_tuning_labels_final_v1.jsonl`)
2. **Generalization Benchmark:** Development Diagnostic Corpus v2 ($N = 160$, `development_diagnostic_prompts_v2.jsonl` and `development_diagnostic_labels_v2.jsonl`)
3. **Latency Benchmark:** 8,000 single-threaded CPU timed invocations ($80 \times 100$) following warm-up

---

## 1. Hypotheses Under Investigation

1. **Hypothesis 1 (Premature Gating Bottleneck):** Router v3's metadata gate evaluates a scalar threshold ($\tau_{\text{meta}} = 10.0$) strictly on a heavily pruned metadata index (`refined_tokens`, often 10–30 tokens). Unseen queries with varied language fail to exceed 10.0 unless they trigger an exact phrase match, resulting in premature abstention. Separating candidate generation from final abstention or utilizing dual-index evidence will increase recall without inflating false positive rates.
2. **Hypothesis 2 (Curated Fielded Metadata):** Augmenting skill metadata with curated capability verbs and domain-specific terminology (while strictly filtering generic developer stopwords like `git`, `code`, `python`, `file`) will provide sufficient BM25 term coverage for varied phrasing.
3. **Hypothesis 3 (Terminology Normalization):** Safe deterministic normalization of technical acronyms (`lcp`, `a11y`, `iam`, `adc`) and compound identifiers (hyphens, underscores, camelCase) will bridge lexical gaps without semantic drift.
4. **Hypothesis 4 (Phrase Role: Boost vs Bypass):** Treating exact multi-word phrase matches as an additive ranking boost (+5.0) rather than an unconditional bypass ensures candidate relevance is corroborated by lexical signals, reducing false activation risk.
5. **Hypothesis 5 (Provider Discrimination Stability):** Strict provider filtering is essential to maintain 0.0% capability-gap injections on single-provider external cloud tasks (AWS, Azure) while preserving legitimate multi-cloud and migration intent.

---

## 2. Preregistered Configuration Inventory

### Immutable Baseline:
- `Baseline_V3`: `the_commandment_router_v3.py` (`Pipe_BAC_tau_10.0_w_Bypass_Strict_v3`). Refined index v3, $\tau_{\text{meta}} = 10.0$, exact phrase bypass, strict provider filtering.

### Architectural Families & Configurations:

| Configuration ID | Candidate Architecture Description | Metadata Profile | Query Normalization | Phrase Mode | Gating & Abstention Strategy | Provider Mode |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `Cand_A1_DualIndexGate` | Dual-index gating: Gate active if $\max(s_{\text{meta}}, s_{\text{name\_alias}}) \ge \tau$ | Refined v3 | Standard | Bypass | Dual scalar threshold ($\tau = 10.0$) | Strict |
| `Cand_A2_TwoStage_RRF` | Two-stage candidate generation: Retrieve top-12 from both indices, fuse via RRF, gate on fused top score | Refined v3 | Standard | Bypass | Fused RRF threshold ($\text{RRF}_1 \ge 0.025$) | Strict |
| `Cand_B1_CuratedMeta` | Curated fielded metadata: Enhanced capability tokens and synonyms, excluding generic stop terms | Curated v4 | Standard | Bypass | Scalar metadata threshold ($\tau = 8.5$) | Strict |
| `Cand_BC_FieldedNorm` | Curated metadata + safe technical normalization (acronyms, hyphens, camelCase) | Curated v4 | TechNorm v1 | Bypass | Scalar metadata threshold ($\tau = 8.5$) | Strict |
| `Cand_BCD_BoostNotBypass`| Curated metadata + TechNorm + phrase additive boost (+5.0) instead of unconditional bypass | Curated v4 | TechNorm v1 | Additive Boost | Combined score threshold ($\tau = 8.5$) | Strict |
| `Cand_Full_V4_Candidate` | Two-stage retrieval + Curated metadata + TechNorm + additive boost + strict provider filter | Curated v4 | TechNorm v1 | Additive Boost | Two-stage candidate fusion & margin gate | Strict |
| `Ablation_NoProvider` | `Cand_Full_V4_Candidate` with provider discrimination disabled (ablation) | Curated v4 | TechNorm v1 | Additive Boost | Two-stage candidate fusion & margin gate | Disabled |
| `Ablation_NoPhrases` | `Cand_Full_V4_Candidate` with phrase matching completely disabled (ablation) | Curated v4 | TechNorm v1 | None | Two-stage candidate fusion & margin gate | Strict |

---

## 3. Preregistered Evaluation Folds & Metrics

### Evaluation Folds (Grouped Leave-One-Domain-Out):
- **Fold 1:** `web_frontend` domain queries ($N=56$)
- **Fold 2:** `cloud_infra` domain queries ($N=50$)
- **Fold 3:** `systems_and_data` domain queries ($N=38$)
- **Fold 4:** `agent_orchestration` domain queries ($N=38$)

### Mandatory Feasibility Gates (Protocol v5 & Amendment 1):
1. **Gate 1:** Negative-Control FPR $\le 10.0\%$ (on $\mathcal{P}_{\text{neg}}$)
2. **Gate 2:** Required-Skill Macro Recall@8 $\ge 90.0\%$ (on $\mathcal{P}_{\text{req}}$)
3. **Gate 3:** Capability-Gap Injection Rate $== 0.0\%$ (on $\mathcal{P}_{\text{cap\_gap}}$, strictly 0 false injections)
4. **Gate 4:** Operational P95 Latency $\le 50.0\text{ ms}$ (measured across 8,000 single-threaded CPU runs)

### Selection Rule:
A candidate can be recommended for Router v4 **if and only if** it satisfies all 4 mandatory feasibility gates across both the primary development benchmark (Phase 2, $N=80$) and the generalization benchmark (Diagnostic Corpus v2, $N=160$) simultaneously. If multiple candidates pass, selection breaks ties by:
1. Highest Macro Recall@8 on Diagnostic Corpus v2
2. Highest Complete Multi-Skill Recall@8 (CMSR@8)
3. Lowest Negative-Control FPR
4. Lowest P95 Latency
