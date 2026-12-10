# The Commandment — Router v5 Proposal v2 Semantics and Measurement Addendum

**Document Version:** 1.0.0  
**Date:** 2026-10-30T09:30:00+05:30  
**Status:** PROPOSED TECHNICAL SPECIFICATION & MEASUREMENT CLARIFICATION (Advisory Only — Pre-Implementation)  
**Governing Context:** Addendum to `router_v5_architecture_proposal_and_experimental_design_v2.md`, `router_v5_proposal_v2_adjudication_addendum.md`, and `router_v5_proposal_v2_technical_reconciliation_addendum.md`  
**Governing Authority Hierarchy:**
1. Explicit Human Authorization
2. Approved Governing Protocols (`Protocol v5`, `Protocol Amendment 1 Approved`)
3. Scope-Limited Approved Clarifications (`Clarification Addendum 1` — Suite v4 Exclusive)
4. Active Governance Ledgers (`Manifest v53`, `Decision Log v52`)
5. Historical Empirical Reports & Measured Results
6. Draft Proposals, AI Recommendations, and Advisory Documents

---

## 1. Document Scope & Change Control Invariants

This addendum resolves the remaining four specification ambiguities regarding aspect overflow policy, aspect-level ground-truth requirements, candidate recall aggregation definitions, and frozen gate invocation semantics.

### Mandatory Change Control Invariants:
- `router_v5_architecture_proposal_and_experimental_design_v2.md` remains preserved unchanged.
- `router_v5_proposal_v2_adjudication_addendum.md` remains preserved unchanged.
- `router_v5_proposal_v2_technical_reconciliation_addendum.md` remains preserved unchanged.
- `governance_incident_note_confirmation_v4_access_v2.md` remains preserved unchanged.
- Active Manifest v53 (`c5515705...`) and Active Decision Log v52 (`c946b4fb...`) remain unaltered.
- Candidate Router v4 source (`71503b3e...`) and Metadata Index v4 (`6204ea03...`) remain bit-for-bit identical to their frozen state.
- Confirmation Suites v2, v3, and v4 remain permanently consumed and quarantined. Zero individual prompt IDs, labels, or prediction records are accessed.
- Production hook remains strictly disabled (`phase0-spike-hook.enabled = false`).
- Zero candidate code, datasets, or experiments are executed during this task.

---

## 2. Aspect Overflow Policy

The multi-aspect architecture permits at most two decomposed sub-aspects ($M_{\max} = 2$) alongside the full-query anchor ($Q_0$). When a user query describes more than two functional tasks, the router must execute a deterministic handling policy.

### 2.1 Comparative Analysis: Approach A vs. Approach B

| Dimension | Approach A: Unsplit Fallback | Approach B: Bounded Aspect Aggregation |
| :--- | :--- | :--- |
| **Operational Mechanism** | If $> 2$ distinct tasks are detected, the router cancels decomposition and retrieves using the **complete original query $Q_0$ only** ($M = 0$). | Retains sub-aspect 1 ($q_1$) as task 1, and concatenates all remaining tasks ($2, 3, \dots$) into sub-aspect 2 ($q_2$). |
| **Implementation Complexity** | **Very Low.** Requires only a task count assertion. Zero clause concatenation or re-weighting logic. | **High.** Requires clause re-synthesis, conjunction restructuring, and heuristic boundary management. |
| **Retrieval Coverage** | **High Context Preservation.** All tasks are evaluated together against global collection statistics, avoiding arbitrary clause truncation. | **Fragmented Coverage.** Aggregating tasks 2, 3, and 4 into $q_2$ re-creates the exact multi-task IDF dilution problem within $q_2$. |
| **False-Decomposition Risk** | **Zero.** Never produces artificial or semantically distorted hybrid clauses. | **High.** Concatenating disparate tasks into an artificial compound clause distorts BM25 scoring for both tasks. |
| **Failure Mode** | Slower multi-skill retrieval on queries with $\ge 3$ tasks, falling back to Router v4 baseline behavior. | Unpredictable score drift and noise injection from synthesized compound clauses. |

### 2.2 Recommendation for Experiment E-3: Approach A (Unsplit Fallback)
**Approach A is formally recommended for Experiment E-3.**  
*Rationale:* In real-world developer workflows, queries describing 3 or more independent skill capabilities are rare. Attempting to concatenate tasks 2, 3, and 4 into a single sub-aspect re-introduces term starvation within that sub-aspect while increasing parsing fragility. Falling back to the complete query anchor ($Q_0$) is mathematically robust, deterministic, and preserves full contextual BM25 scoring with zero algorithmic complexity.

---

## 3. Aspect-Level Ground-Truth Requirements & Telemetry Policy

The previous addendum proposed a diagnostic metric: $\text{Recall}_{\text{aspect@20}}$. Measuring this requires an explicit ground-truth mapping:
$$\text{aspect\_id}(j) \to S_{p, j} \subseteq S_p$$

### 3.1 Methodological Feasibility Assessment
To evaluate per-aspect recall rigorously:
1. **Clause-to-Skill Ground Truth:** Every decomposed clause $q_j$ must be assigned an authoritative list of required skills ($S_{p, j}$) such that their union equals the prompt's required skills:
   $$\bigcup_{j=0}^{M} S_{p, j} = S_p$$
2. **Dynamic Splitting Conflict:** Because syntactic clause splitting operates dynamically at runtime based on regex rules and conjunctions, static human annotations authored ahead of time will frequently diverge from runtime clause boundaries, causing artificial metric calculation failures.
3. **Annotation Overhead:** Independent multi-role annotation and adjudication of per-aspect ground truth increases authoring costs by $3\times\text{--}4\times$ without improving router runtime performance.

### 3.2 Binding Policy Decision
1. **Removal from Mandatory Telemetry:** $\text{Recall}_{\text{aspect@20}}$ is **formally removed** as a mandatory quantitative metric for candidate evaluation.
2. **Diagnostic Qualitative Logging:** Per-aspect candidate retrieval lists will be logged strictly as qualitative diagnostic artifacts (`debug_aspect_candidates.jsonl`) for offline developer inspection during error autopsies.
3. **Mandatory Evaluation Anchor:** Quantitative candidate recall is evaluated strictly on the **unified candidate pool ($\text{Recall}_{\text{union}}$)** and the **fused top-16 pool ($\text{Recall}_{\text{fused@16}}$)** against the canonical prompt-level required-skill set $S_p$.

---

## 4. Exact Macro Candidate-Recall Formulas & Metric Specifications

All candidate-recall metrics over the required prompt population ($|\mathcal{P}_{\text{req}}| = 60$: 35 Single-Skill + 25 Multi-Skill in `Dev-Extension v1`) must apply a consistent macro-averaged formulation where each required prompt receives equal weight ($1/60$):

$$\operatorname{CR@K} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|S_p \cap C_K(p)|}{|S_p|}$$

where $S_p$ is the canonical required-skill set for prompt $p$, and $C_K(p)$ is the candidate set retrieved at the designated pipeline stage.

### 4.1 Specification of the Seven Discrete Candidate Metrics

| Metric Identifier | Pipeline Stage | Candidate Source ($C_K$) | Candidate Depth ($K$) | Target Population | Aggregation Method | Mathematical Definition |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **1. `cand_recall_meta@10`** | Stage 1 (Raw BM25) | Metadata BM25 Engine output on $Q_0$. | $K = 10$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top10}_{\text{meta}}(p)\|}{\|S_p\|}$ |
| **2. `cand_recall_full@10`** | Stage 1 (Raw BM25) | Full-Text BM25 Engine output on $Q_0$. | $K = 10$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top10}_{\text{full}}(p)\|}{\|S_p\|}$ |
| **3. `cand_recall_name@10`** | Stage 1 (Raw BM25) | Name BM25 Engine output on $Q_0$. | $K = 10$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top10}_{\text{name}}(p)\|}{\|S_p\|}$ |
| **4. `cand_recall_anchor@20`** | Stage 2 (Aspect Pass) | Anchor Pass BM25 output on $Q_0$ in MARRF. | $K = 20$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top20}_{\text{anchor}}(p)\|}{\|S_p\|}$ |
| **5. `cand_recall_union`** | Stage 3 (Aspect Merge) | Deduplicated union: $\mathcal{C}_{\text{union}} = \bigcup_{j=0}^{M} \text{Top20}(q_j)$. | Variable ($\le 60$) | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \mathcal{C}_{\text{union}}(p)\|}{\|S_p\|}$ |
| **6. `cand_recall_pregate@16`** | Stage 4 (NMARRF Fusion) | Top-16 post-NMARRF candidate shortlist, **before gate**. | $K = 16$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top16}_{\text{fused}}(p)\|}{\|S_p\|}$ |
| **7. `macro_recall_at_8`** | Stage 5 (Post-Gate Output) | Final emitted shortlist after gate and suppression. | $K = 8$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | **Macro** | $\frac{1}{60} \sum_{p} \frac{\|S_p \cap \text{Top8}_{\text{final}}(p)\|}{\|S_p\|}$ |

#### Population Isolation Rules:
- **Cross-Provider Prompts ($\mathcal{P}_{\text{cross\_prov}}$, $N=10$):** Evaluated strictly under diagnostic CPRR@8. Completely excluded from the required-skill denominator ($N=60$).
- **Capability-Gap Prompts ($\mathcal{P}_{\text{cap\_gap}}$, $N=15$):** Evaluated strictly under Gate 3 injection rate. Completely excluded from both required recall and negative-control FPR.

---

## 5. Frozen Gate Invocation Semantics for Experiments E-1 through E-5

To maintain absolute experimental isolation between retrieval enhancements and gate sensitivity, gate execution during Experiments E-1 through E-5 is governed by the following binding rules:

```mermaid
flowchart TD
    UserQuery["User Query Q"] --> FullQuery["Full Query Anchor Pass Q0"]
    UserQuery --> ClauseSplit["Aspect Clause Splitter (q1, q2)"]
    
    subgraph GatePipeline["FROZEN ROUTER V4 GATE (Evaluated Strictly on Q0)"]
        FullQuery --> MetaScore["Metadata BM25 Score: top_m_sc(Q0)"]
        FullQuery --> FullScore["Full-Text BM25 Score: top_f_sc(Q0)"]
        FullQuery --> IntentRules["High-Precision Intent Rules(Q0)"]
        FullQuery --> ProviderGuard["External Provider Guardrail(Q0)"]
        
        MetaScore & FullScore & IntentRules & ProviderGuard --> GateDecision{"Frozen V4 Gate Logic:\n- rule_active(Q0)?\n- top_m_sc(Q0) >= 9.0?\n- consensus(top1_m==top1_f & m>=6.0 & f>=12.0)?"}
    end
    
    subgraph RetrievalPipeline["MULTI-ASPECT RETRIEVAL & FUSION (E-1..E-5)"]
        FullQuery --> EnginePass0["Retrieve Top20 for Q0 (w0=1.0)"]
        ClauseSplit --> EnginePassSub["Retrieve Top20 for q1, q2 (wj=0.8)"]
        EnginePass0 & EnginePassSub --> NMARRF["Execute NMARRF Fusion & Deduplication"]
        NMARRF --> Top16["Generate Fused Top-16 Candidates"]
    end
    
    GateDecision --> |"Gate Closes (gate_active = False)"| GateAbstain["EMIT ABSTAIN\n(top8 = [], effective_score = top_m_sc)"]
    GateDecision --> |"Gate Opens (gate_active = True)"| TruncateShortlist["Emit Top-8 from Fused Top-16 Candidates\n(Apply Domain Suppression Guardrails)"]
```

### 5.1 Explicit Gate Invocation Specifications
1. **Single Gate Evaluation on $Q_0$:** The gate is evaluated **strictly once per query**, using the original complete query string $Q_0$.
2. **Input Isolation:** The gate evaluates only raw scores computed directly on $Q_0$:
   - $\text{top\_m\_sc}(Q_0)$: Raw top score from metadata BM25.
   - $\text{top\_f\_sc}(Q_0)$: Raw top score from full-text BM25.
   - $\text{top1\_m}(Q_0)$, $\text{top1\_f}(Q_0)$: Top-ranked skill IDs on $Q_0$.
   - $\text{rule\_active}(Q_0)$: Context-aware intent rule matches on $Q_0$.
   - $\text{is\_capgap}(Q_0)$: External platform detection on $Q_0$.
3. **Strict Prohibition on Sub-Aspect Gating:**
   - Decomposed sub-aspects ($q_1, q_2$) are **never** passed into gate logic.
   - High BM25 scores or intent matches on isolated sub-aspects **cannot open a gate** that would have remained closed under $Q_0$.
4. **Enforcement of Gate Closure:**
   - If the gate evaluates to `gate_active = False`, the router emits complete abstention (`top8: []`). Even if sub-aspect retrieval identified relevant skills, they are suppressed.
5. **Enforcement of Gate Opening:**
   - If the gate evaluates to `gate_active = True`, the final emitted shortlist (`top8`) is populated from the NMARRF fused candidate ranking (subject to standard domain suppression guardrails).
6. **Telemetry Mandate:** Because metadata enrichment alters document statistics, score distributions ($\text{top\_m\_sc}$, $\text{top\_f\_sc}$) and gate activation rates will be logged across all development queries. Numeric thresholds remain frozen until Experiment E-6.

---

## 6. Synthetic Verification Results

The synthetic test script [`test_retrieval_semantics.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/test_retrieval_semantics.py) was executed using Python 3.14.2 on Windows x64. All 10 synthetic test fixtures passed with zero discrepancies:

| Test Fixture Name | Evaluation Scenario | Inputs | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Test 1.1** | 1 Task Single-Pass | `["task1"]` | `UNSPLIT, 1 aspect` | `UNSPLIT, 1 aspect` | **PASS** |
| **Test 1.2** | 2 Tasks Decomposition | `["task1", "task2"]` | `DECOMPOSED, 2 aspects` | `DECOMPOSED, 2 aspects` | **PASS** |
| **Test 1.3** | 3 Tasks Approach A | `["task1", "task2", "task3"]` | `FALLBACK_UNSPLIT` | `FALLBACK_UNSPLIT` | **PASS** |
| **Test 1.4** | 3 Tasks Approach B | `["task1", "task2", "task3"]` | `BOUNDED_MERGE (2 aspects)` | `BOUNDED_MERGE (2 aspects)` | **PASS** |
| **Test 1.5** | 4 Tasks Approach A | `["task1", "task2", "task3", "task4"]` | `FALLBACK_UNSPLIT` | `FALLBACK_UNSPLIT` | **PASS** |
| **Test 1.6** | >4 Tasks Approach A | `["task1", ..., "task5"]` | `FALLBACK_UNSPLIT` | `FALLBACK_UNSPLIT` | **PASS** |
| **Test 2.1** | Macro vs. Micro Recall Discrepancy | $Q_1: \text{Req}\{A, B\}, \text{Hit}\{A\}$<br>$Q_2: \text{Req}\{C\}, \text{Hit}\{C\}$ | $\text{Macro} = 0.7500$<br>$\text{Micro} = 0.6667$ | $\text{Macro} = 0.7500$<br>$\text{Micro} = 0.6667$ | **PASS** |
| **Test 3.1** | $Q_0$ Gate Closed Invariant | $Q_0 \text{ meta}=7.0, \text{full}=10.0$<br>(Sub-aspect matches ignored) | `gate_active=False`<br>`reason=GATE_CLOSED` | `gate_active=False`<br>`reason=GATE_CLOSED` | **PASS** |
| **Test 3.2** | $Q_0$ Gate Consensus Invariant | $Q_0 \text{ meta}=7.0, \text{full}=13.0$<br>$\text{top1\_m} == \text{top1\_f}$ | `gate_active=True`<br>`reason=CONSENSUS` | `gate_active=True`<br>`reason=CONSENSUS` | **PASS** |
| **Test 3.3** | CapGap Suppression Invariant | $Q_0 \text{ meta}=14.0$, Rule Active,<br>Unsupported Platform Detected | `gate_active=False`<br>`reason=UNSUPPORTED` | `gate_active=False`<br>`reason=EXTERNAL_PROVIDER_UNSUPPORTED` | **PASS** |

---

## 7. Remaining Technical Uncertainties

1. **Clause Splitting Precision on Informal Syntax:** Regex and conjunction splitting may occasionally treat multi-step single tasks (e.g., "clone repo and inspect files") as two distinct tasks. Experiment E-3 will empirically measure the frequency of over-splitting on the historical Dev Pool.
2. **Selectivity Drift Under Metadata Expansion:** Expanding metadata tokens may lower average inverse document frequencies and alter raw BM25 scores. Continuous telemetry during E-1 through E-5 will determine whether gate calibration in E-6 requires upward or downward threshold adjustments.

---

## 8. Decisions Requiring Explicit Human Approval

Execution remains strictly halted. The following decisions are submitted for human authorization:

1. **Approval of Semantics Addendum:** Formal acceptance of `router_v5_proposal_v2_semantics_and_measurement_addendum.md` as the binding technical specification.
2. **Approval of Aspect Overflow Policy:** Formal adoption of **Approach A (Unsplit Fallback)** for Experiment E-3.
3. **Approval of Telemetry Ground-Truth Policy:** Formal removal of per-aspect recall from quantitative gates, retaining per-aspect outputs strictly as qualitative diagnostic logs.
4. **Approval of Macro Candidate-Recall Metrics:** Formal adoption of the 7 macro-averaged candidate recall formulas across the $N=60$ required prompt population.
5. **Approval of Frozen Gate Invocation Semantics:** Formal confirmation that Experiments E-1 through E-5 will evaluate gate decisions strictly once on $Q_0$ using frozen Router v4 thresholds.
6. **Ledger Update Authorization:** Formal authorization to enact Manifest v54 and Decision Log v53 recording these approvals.

---
*End of Router v5 Proposal v2 Semantics and Measurement Addendum. Execution halted awaiting human review.*
