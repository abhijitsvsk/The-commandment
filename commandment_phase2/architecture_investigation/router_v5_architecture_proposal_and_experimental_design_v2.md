# The Commandment — Router v5 Architecture Proposal and Experimental Design (Version 2)

**Document Version:** 2.0.0  
**Date:** 2026-10-30T09:10:00+05:30  
**Status:** PROPOSED TECHNICAL SPECIFICATION & EXPERIMENTAL PROTOCOL (Advisory Only — Pre-Implementation)  
**Governing Authority Hierarchy:**
1. Explicit Human Authorization
2. Approved Governing Protocols (Protocol v5 & Protocol Amendment 1 Approved)
3. Scope-Limited Approved Clarifications (Clarification Addendum 1 — Scope: Suite v4 Exclusive)
4. Active Governance Ledgers (Manifest v53, Decision Log v52)
5. Historical Empirical Reports & Measured Results
6. Draft Proposals and Advisory Architecture Documents

---

## 1. Adjudication of Claude's Architecture Review

An independent technical audit of Claude's advisory review (`architecture_review_router_v5.md`) was conducted against the Router v4 codebase, catalog statistics, and governing protocol invariants.

### 1.1 Valid Technical Observations
1. **Recall as Primary Failure Mode:** Claude correctly identified that Candidate Router v4 failed its confirmation evaluation due strictly to retrieval recall (Mandatory Gate 2: 85.0694% vs. $\ge 90.0\%$ threshold), driven disproportionately by multi-skill queries (82.41% recall, 77.78% complete recall), while Negative-Control FPR (5.3333%), Capability-Gap Injections (0.0000%), and Latency (2.966 ms) comfortably satisfied feasibility gates.
2. **Metadata Sparsity:** Claude accurately noted that the primary metadata index (`skill_metadata_router_v4.json`) is sparse, averaging only 19 tokens per skill, rendering purely lexical matching fragile when queries diverge from exact documentation keywords.
3. **Local-First & Low-Latency Imperative:** Claude correctly upheld the constraint that heavy LLM rerankers and external network APIs are inadmissible for a local-first Antigravity router.

### 1.2 Identified Errors, Deficiencies, and Overstatements
1. **Unsubstantiated Proclamation of Root Cause:** Claude declared that "vocabulary mismatch is the primary cause" of zero recall. In Router v4, retrieval is cascaded behind a multi-condition gate (`tau_meta=9.0`, `full_consensus_min=12.0`). A zero-recall output occurs whenever the gate closes (`gate_active = False` $\rightarrow$ `top8 = []`), even if BM25 candidate generation retrieved the target skill at rank 1 with score 8.8. Declaring vocabulary mismatch the sole proven cause without stage-level telemetry is scientifically unfounded.
2. **Mathematically Defective "Focused BM25" Rescoring:** Claude proposed computing a "focused BM25 score" by scoring candidates against their individual documents in isolation. As proven in Section 6, this causes IDF to collapse to a static constant ($\ln(4/3) \approx 0.2877$) and collapses document length normalization to unity, destroying term specificity and cross-candidate comparability.
3. **Dataset Governance Contradiction:** Claude described `Validation v1 (N=100)` as an "untouched check" for Router v5. In reality, `Validation v1` was already evaluated during Router v4 development (achieving 94.81% Macro Recall and 2.5% FPR). It is already contaminated for candidate selection.
4. **Baseless Numerical Projections:** Claude projected arbitrary performance gains ($+8\text{--}12\%$, $+6\text{--}10\%$, $+10\text{--}14\%$) without empirical derivation or error margins.
5. **Unrealistic Latency Assumptions:** Claude assumed MiniLM CPU inference would require only $5\text{--}10\text{ ms}$, ignoring project empirical measurements from Phase 2 architecture records documenting $25\text{--}65\text{ ms}$ on CPU, as well as Python 3.14 Windows AMD64 wheel incompatibility.

---

## 2. Confirmed Governance Deviation & Proposed Containment

### 2.1 The Deviation Event
During the prior session (Tool Step 268), `phase1_7_confirmation_results_v4.json` was accessed via `read_file`, retrieving lines 1–100 into context. This exposed granular, record-level evaluation traces for Gate 1 negative-control false activations (`false_positives_details`), including internal confirmation prompt identifiers, activation reasons, effective scores, and candidate shortlists.

### 2.2 Invariant Violation
Under **Rule 3.1**, **Protocol v5 Section 3.1**, and **Decision Log v52 Section 92**, Confirmation Suite v4 is permanently consumed and retired. Its prompts, labels, predictions, and granular failure records must never be inspected, mined, or used to guide downstream candidate tuning.

### 2.3 Containment & Quarantine Actions
1. **Incident Documentation:** The deviation is formally documented in proposed draft [`governance_incident_note_confirmation_v4_access_v2.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/governance_incident_note_confirmation_v4_access_v2.md).
2. **Absolute Quarantine:** Zero prompt identifiers, query texts, or specific prediction outcomes from Confirmation Suite v4 are incorporated into this proposal or any Router v5 designs.
3. **Ledger Invariant:** Active Manifest v53 (`c5515705...`) and Active Decision Log v52 (`c946b4fb...`) remain unaltered. The production hook remains disabled (`phase0-spike-hook.enabled = false`).
4. **Confirmed Fact vs. Unverified Assurance:** While it is a verified fact that no candidate code was modified following the read, claims of zero cognitive influence cannot be verified. Therefore, Router v5 must undergo double-blind qualification against newly authored datasets without relying on good-faith assertions.

---

## 3. Verified Router v4 Architectural Observations

An audit of `the_commandment_router_v4.py`, `profiles.json`, and `skill_metadata_router_v4.json` establishes the following verified facts:

| Architectural Component | Verified Implementation Detail | Empirical Fact |
| :--- | :--- | :--- |
| **Catalog Dimensions** | 97 profile entries, 95 unique skill IDs in `profiles.json` (duplicates: `contextguard`, `retrieving-developer-knowledge`). | Descriptions: 30 to 1,016 chars.<br>Full profiles: 280 to 34,213 chars. |
| **Token Statistics (Cleaned)** | Standard alphanumeric tokenization ($\ge 2$ chars, stopwords removed):<br>- **Full-Text Engine:** min 28, max 2,938, **avg 214 tokens**.<br>- **Metadata Engine:** min 5, max 122, **avg 19 tokens**.<br>- **Name Engine:** min 2, max 2, **avg 2 tokens**. | Primary metadata engine is extremely sparse; full-text engine is heavily skewed by long documentation skills (`graphify`, `chrome-extensions`). |
| **BM25 Parameterization** | Standard Okapi BM25 ($k_1=1.2$, $b=0.75$) with length penalty based on collection average document length ($\text{avgdl}$). | Identical parameters across metadata, full-text, and name engines. |
| **Intent Rules** | 18 hardcoded rule branches covering ~20 specific skills. | Firing triggers an immediate bypass score of `effective_score = 15.0` and an additive bonus of `+0.5` in RRF. |
| **RRF Fusion** | Reciprocal Rank Fusion ($k=60$):<br>$\text{Score} = \frac{1.0}{60 + r_m} + \frac{0.8}{60 + r_f} + \frac{1.2}{60 + r_n} + [0.5 \text{ if rule}]$. | Intent rule bonus ($+0.5$) overwhelmingly dominates rank reciprocal scores (where max single rank score is $1.2 / 61 \approx 0.0197$). |
| **Gating Mechanism** | `gate_active = rule_active or meta_active or consensus_active`<br>- `meta_active`: $\text{top\_m\_sc} \ge 9.0$<br>- `consensus_active`: $\text{top1\_m} == \text{top1\_f} \land \text{top\_m\_sc} \ge 6.0 \land \text{top\_f\_sc} \ge 12.0$. | If the gate is closed, the router emits `ABSTAIN` with an empty shortlist (`top8: []`). |
| **Domain Suppression Guardrails** | 1. Embedded non-JS memory leak suppression.<br>2. Unprompted GSD skill suppression (55 skills suppressed if query lacks GSD marker).<br>3. External cloud provider suppression (AWS, Azure, third-party) unless multi-cloud migration. | Effectively protects FPR and CapGap, but rigid keyword gating risks false abstention if a valid intent uses natural phrasing. |

---

## 4. Remaining Hypotheses and Required Evidence

To prevent premature conclusions, failure mechanisms are strictly categorized by epistemic status:

### 4.1 Epistemic Categorization

#### Verified Observations (Directly Measured from Permitted Historical Data)
- Router v4 achieved 85.0694% Macro Recall@8 on Confirmation Suite v4 (40.8333 / 48 sum).
- Multi-skill recall (82.4074%, 14.8333 / 18) was lower than single-skill recall (86.6667%, 26 / 30).
- Coverage rate was 87.5000% (42 / 48), meaning exactly 6 required queries returned zero relevant skills.
- The metadata index contains an average of only 19 tokens per skill.

#### Supported Inferences (Logically Necessary Under Candidate Code)
- A zero-recall output occurs either because:
  1. The gate remained closed (`gate_active = False` $\implies$ `top8 = []`), OR
  2. The gate opened, but RRF fusion displaced the target skill beyond rank 8, OR
  3. The target skill scored 0.0 across all three BM25 engines and had no active intent rule.
- If a valid query achieves metadata BM25 score 8.8 and full-text score 11.5 without triggering a hardcoded intent rule, the gate evaluates `meta_active = False` and `consensus_active = False`, returning complete abstention despite having identified the correct skill at rank 1.

#### Unverified Hypotheses (Requiring Empirical Instrumentation)
- **Hypothesis H-1 (Lexical Mismatch Dominance):** Target skills failed to score on BM25 due to vocabulary non-overlap.
- **Hypothesis H-2 (Gate Threshold Suppression Dominance):** Target skills were present in the top-3 raw BM25 candidates, but were suppressed by scalar gate thresholds.
- **Hypothesis H-3 (RRF Rank Displacement / IDF Dilution):** Target skills achieved non-zero BM25 scores, but multi-term query noise or GSD cluster competition pushed them beyond rank 8.
- **Hypothesis H-4 (Multi-Aspect Starvation):** In multi-skill queries, terms from one skill dominated document length and IDF calculations, starving the secondary skill of rank visibility.

### 4.2 Distinguishing Evidence Required
Experiment E-0 (Instrumented Baseline) will run on the permitted historical development pool ($N=370$) with intermediate stage-level logging to definitively measure the exact frequency of H-1 vs. H-2 vs. H-3 vs. H-4.

---

## 5. Comparison of Five Architecture Families

```mermaid
flowchart LR
    subgraph A["Family A: Metadata Enrichment"]
        A1["Structured Capabilities"] --> A2["Enriched Token Index"]
    end
    subgraph B["Family B: Synonym Expansion"]
        B1["Contextual Aliases"] --> B2["Expanded Query"]
    end
    subgraph C["Family C: Multi-Aspect Retrieval"]
        C1["Syntactic Clause Splitting"] --> C2["Aspect-Weighted RRF"]
    end
    subgraph D["Family D: Hierarchical GSD"]
        D1["Domain Intent Classifier"] --> D2["Partitioned BM25"]
    end
    subgraph E["Family E: Combined Architecture"]
        A2 & C2 --> E1["Enriched Multi-Aspect Router"]
    end
```

| Dimension | Family A: Metadata Enrichment | Family B: Context-Aware Synonym Expansion | Family C: Multi-Aspect Retrieval | Family D: Hierarchical GSD Routing | Family E: Combined Architecture (A + C + Decoupled Gating) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Mechanism** | Expands skill index tokens from 19 to 50–80 via structured capabilities, actions, and aliases. | Expands query tokens using a domain-scoped, phrase-level synonym map at runtime. | Decomposes complex queries into distinct sub-clauses, retrieves per aspect, and merges via RRF. | Splits catalog into GSD and General sub-collections, dynamically routing based on intent classifier. | Enriched metadata + multi-aspect clause splitting + decoupled consensus gating. |
| **Recall Impact** | High on vocabulary gap; directly increases lexical match surface for all engines. | High on known phrasing variants; vulnerable to unmapped synonyms. | Very High on multi-skill queries; prevents single-concept term dominance. | Moderate; cleans IDF distribution for general and GSD skills separately. | **Maximum Potential Gain**; addresses lexical, multi-skill, and gating bottlenecks simultaneously. |
| **Negative FPR Risk** | Low to Moderate; mitigated by strict domain scoping and excluding generic verbs. | Moderate; synonym drift can trigger false activations on negative queries. | Low; aspects are still evaluated against global collection statistics. | Low; isolates GSD false triggers from general queries. | **Low**; gate thresholds remain calibrated; no arbitrary scalar drops. |
| **Capability-Gap Risk** | Negligible; external platforms remain strictly unindexed. | Low; external provider rules run prior to expansion. | Negligible; unmapped capabilities still score zero. | Negligible; external provider guardrail preserved. | **Zero Invariant Preserved**; explicit suppression blocks gap queries. |
| **Latency Impact** | Negligible ($< 0.2\text{ ms}$ increase; index is precomputed). | Negligible ($< 0.1\text{ ms}$; dictionary lookup in memory). | Low ($+ 0.5\text{--}1.0\text{ ms}$; 2 BM25 passes on sub-queries). | Negligible ($< 0.1\text{ ms}$; reduces collection size per query). | **Very Low** ($1.5\text{--}3.5\text{ ms}$ total P95; well within 50 ms budget). |
| **Implementation Complexity** | Low; offline data enrichment of `skill_metadata.json`. | Low to Medium; requires curation of synonym dictionary. | Medium; requires clause parsing, multi-pass retrieval, and deduplication. | Medium; requires two-stage router and fallback coordination. | **Medium**; clean modular stages in pure Python. |
| **Overfitting Risk** | Low; metadata is authored from official skill documentation, not query text. | High if tuned to specific failed queries; Low if derived from general documentation. | Low; syntactic clause decomposition is domain-agnostic. | Low; domain boundary (GSD vs. non-GSD) is structurally distinct. | **Controlled**; components are decoupled and preregistered. |

---

## 6. Corrected Multi-Aspect Retrieval Design

Claude proposed rescoring candidates against their individual documents to "eliminate IDF dilution." This formulation is mathematically invalid.

### 6.1 Mathematical Proof of Invalidation
Recall Okapi BM25 scoring for document $D$ and query $Q$:
$$\text{Score}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{f(t, D) \cdot (k_1 + 1)}{f(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

where the Robertson-Spärck Jones IDF is defined over collection size $N$ and document frequency $n(t)$:
$$\text{IDF}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right)$$

If candidate document $D_i$ is evaluated as an isolated 1-document collection:
1. **Collection Size Degeneration:** $N = 1$.
2. **Document Frequency Degeneration:** For any term $t \in Q \cap D_i$, $n(t) = 1$.
3. **Collapse of IDF to an Identical Constant:**
   $$\text{IDF}_{\text{focused}}(t) = \ln\left(1 + \frac{1 - 1 + 0.5}{1 + 0.5}\right) = \ln\left(1 + \frac{0.5}{1.5}\right) = \ln\left(\frac{4}{3}\right) \approx 0.287682$$
   The IDF term is identical for **every** matched term, completely destroying term specificity. Common words receive the exact same weight as distinctive identifiers.
4. **Collapse of Document Length Normalization:** Since the collection consists of only $D_i$, $|D_i| \equiv \text{avgdl}$, which means $\frac{|D_i|}{\text{avgdl}} \equiv 1$.
   The length penalty term simplifies to:
   $$1 - b + b \cdot (1) = 1$$
   The denominator reduces to $f(t, D_i) + k_1$.
5. **Resulting Degenerate Formula:**
   $$\text{Score}_{\text{focused}}(D_i, Q) = 0.2877 \cdot (k_1 + 1) \sum_{t \in Q \cap D_i} \frac{f(t, D_i)}{f(t, D_i) + k_1}$$
   This is not BM25; it is a **saturated term-matching counter**. It invalidates cross-candidate comparability because documents with higher term repetitions accumulate higher scores without any collection length penalty or rarity weighting.

### 6.2 Mathematically Sound Multi-Aspect Formulation
Instead of per-document isolated BM25, Router v5 decomposes multi-task queries while preserving global collection statistics:

1. **Syntactic Clause Decomposition:** Query $Q$ is decomposed into functional clauses $\{q_1, \dots, q_M\}$ based on coordinating conjunctions (`and`, `as well as`, `then`, `while also`) or punctuation transitions.
2. **Anchor Pass Preservation:** Aspect 0 is always the complete original query $Q_0$.
3. **Global Collection Scoring:** Every aspect $q_j$ ($j \in \{0, \dots, M\}$) is scored against the **entire global corpus** ($N=95$), preserving authentic global IDFs and document length normalizations.
4. **Aspect-Weighted Reciprocal Rank Fusion (MARRF):**
   $$\text{Score}_{\text{MARRF}}(s) = \frac{w_0}{k_{\text{rrf}} + R_0(s)} + \sum_{j=1}^{M} \frac{w_j}{k_{\text{rrf}} + R_j(s)}$$
   where $w_0 = 1.0$ (full query anchor), $w_j = 0.8$ (sub-aspect weight), $k_{\text{rrf}} = 60$, and $R_j(s)$ is the rank of skill $s$ in aspect $j$.
5. **Robustness Controls:** If decomposition produces duplicate, overlapping, or trivial aspects (e.g., token count $< 2$), they are discarded. Single-intent queries pass through with $M=0$.

---

## 7. Metadata Enrichment and Synonym Strategy

### 7.1 Principles of Structured Metadata Enrichment
To permanently cure lexical sparsity without inducing false positives, `skill_metadata.json` must be expanded from an average of 19 tokens to 50–80 tokens per skill under a strict schema:

```json
{
  "skill_id": {
    "canonical_name": "string",
    "domain_category": "string",
    "core_capabilities": ["list of explicit technical functions"],
    "user_action_verbs": ["diagnose", "profile", "inspect"],
    "technical_aliases": ["synonyms", "alternative tool names"],
    "anti_triggers": ["explicit list of non-matching terms to suppress"]
  }
}
```

#### Guardrails on Metadata Authoring:
1. **Derivation Source:** Metadata must be derived strictly from the official skill files (`SKILL.md`, headings, and profile text).
2. **Prohibition of Confirmation Leakage:** No phrasing from Confirmation Suites v2, v3, or v4 may be used.
3. **Exclusion of Generic Stop-Verbs:** Stop-verbs identified in Router v4 (`configure`, `build`, `script`, `inspect`, `help`, `code`) must never be added to enriched tokens unless qualified by a technical noun.

### 7.2 Context-Aware Synonym Expansion
Rather than expanding all words globally (which causes catastrophic false activations on negative controls), synonym expansion must be **contextually scoped**:
1. **Domain Scoping:** A synonym rule only applies if a domain anchor is present in the query (e.g., expand `"memory leak"` to `"heap snapshot"` only if `"javascript"`, `"node"`, or `"browser"` is detected).
2. **Phrase-Level Mapping:** Expansion operates on n-grams ($n \ge 2$) rather than single words (e.g., `"floating element"` $\rightarrow$ `"popover"`, not `"floating"` $\rightarrow$ `"popover"`).
3. **Expansion Cap:** At most 2 canonical tokens may be appended per matched trigger, preventing query drift.

---

## 8. Retrieval-Stage Telemetry

To conclusively identify where candidate skills are lost during development, Router v5 includes an **Instrumented Diagnostic Mode** tracking 10 discrete measurement points across permitted development datasets:

1. **`cand_recall_meta`:** Candidate recall in the top-10 of Metadata BM25.
2. **`cand_recall_full`:** Candidate recall in the top-10 of Full-Text BM25.
3. **`cand_recall_name`:** Candidate recall in the top-10 of Name BM25.
4. **`cand_recall_rrf`:** Candidate recall in the unified candidate pool after RRF fusion (before gating).
5. **`cand_recall_pre_gate`:** Shortlist recall immediately prior to gate decision.
6. **`cand_recall_post_gate`:** Shortlist recall immediately after gate decision (drops to 0 if gate closes).
7. **`cand_recall_final_rank`:** Shortlist recall after diversity and domain suppression filters.
8. **`macro_recall_at_8`:** Final Macro Recall@8 across the required-skill population.
9. **`cmsr_at_8`:** Complete Multi-Skill Recall@8 across the multi-skill population.
10. **`coverage_rate`:** Proportion of required-skill queries with at least one relevant skill in top-8.

### Diagnostic Fault Isolation Matrix
- If `cand_recall_rrf` is low $\rightarrow$ **Candidate Generation Failure / Lexical Mismatch (H-1)**.
- If `cand_recall_pre_gate` is high, but `cand_recall_post_gate` is 0 $\rightarrow$ **Gate Suppression (H-2)**.
- If `cand_recall_post_gate` is high, but `macro_recall_at_8` is low $\rightarrow$ **Rank Displacement / Filter Truncation (H-3)**.
- If single-skill recall is high, but `cmsr_at_8` is low with aspect imbalance $\rightarrow$ **Multi-Aspect Starvation (H-4)**.

---

## 9. Corrected Preregistered Experiment Matrix

```mermaid
gantt
    title Router v5 Preregistered Experimental Sequence
    dateFormat  X
    axisFormat %s
    section Diagnostic Baseline
    E-0: Instrumented Baseline Logging           :0, 1
    section Atomic Ablations
    E-1: Metadata Enrichment Alone                :1, 2
    E-2: Context-Aware Synonym Expansion Alone    :2, 3
    E-3: Multi-Aspect Clause Retrieval Alone     :3, 4
    E-4: Hierarchical GSD Partitioning Alone      :4, 5
    section Composite Candidates
    E-5: Composite Pipeline Selection             :5, 6
    E-6: Decoupled Gate Re-Calibration           :6, 7
    section Holdout Validation
    E-7: Frozen Blind Validation (Dev-Ext v1)     :7, 8
```

| Exp ID | Experiment Objective | Independent Variable | Fixed Variables | Permitted Datasets | Primary Metric | Secondary Metrics | Acceptance Criteria | Overfitting Risks | Data Consumption |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **E-0** | Baseline Stage Telemetry | Stage-level logging instrumentation. | Router v4 source and indices unchanged. | Dev Pool ($N=370$) | Stage Recall (1–10) | FPR, Latency | Complete diagnostic trace matching baseline metrics. | Zero (read-only). | Non-consuming. |
| **E-1** | Metadata Enrichment Ablation | Structured metadata index (avg 60 tokens). | Base Router v4 logic and thresholds. | Dev Pool ($N=370$) | Macro Recall@8 | FPR, CapGap, Latency | Macro Recall $\ge 97.0\%$ on Dev; FPR delta $\le +0.5\%$. | Moderate if metadata mirrors dev queries. | Consumes Dev Pool for metadata tuning. |
| **E-2** | Synonym Expansion Ablation | Domain-scoped phrase expansion map. | Original metadata; base Router v4 logic. | Dev Pool ($N=370$) | Macro Recall@8 | FPR, CapGap | Targeted recall gain with zero CapGap intrusion. | High if synonyms are tuned to specific queries. | Consumes Dev Pool for synonym tuning. |
| **E-3** | Multi-Aspect Retrieval Ablation | Syntactic clause splitting & aspect RRF. | Original metadata; base thresholds. | Dev Pool ($N=370$) | CMSR@8 (Multi-Skill) | Macro Recall@8, Latency | CMSR@8 improves by $\ge 5.0\%$; P95 $\le 10\text{ ms}$. | Low (syntactic splitting is domain-agnostic). | Consumes Dev Pool for aspect tuning. |
| **E-4** | Hierarchical GSD Routing Ablation | Dynamic GSD classifier and partitioned index. | Original metadata; base thresholds. | Dev Pool ($N=370$) | Macro Recall@8 (Non-GSD) | Routing Error Rate, FPR | Recall improves on general skills without boundary errors. | Moderate (routing boundary fragility). | Consumes Dev Pool for GSD classifier. |
| **E-5** | Composite Architecture Selection | Combined winning components from E-1..E-4. | Base gating thresholds ($\tau_{\text{meta}}=9.0$). | Dev Pool ($N=370$) | Macro Recall@8 | FPR, CapGap, P95 | Macro Recall $\ge 97.5\%$ on Dev Pool; FPR $\le 1.5\%$. | Compounded adaptive overfitting across components. | Consumes Dev Pool for pipeline selection. |
| **E-6** | Decoupled Gate Recalibration | Compound gating conditions (multi-aspect consensus). | E-5 composite pipeline architecture. | Dev Pool ($N=370$) | Balanced Recall / FPR | Gate Decision Traces | Macro Recall $\ge 98.0\%$ with FPR $\le 2.0\%$ on Dev Pool. | Over-tuning thresholds to dev score distributions. | Consumes Dev Pool for threshold selection. |
| **E-7** | Frozen Blind Dev Qualification | E-6 candidate evaluated against new holdout. | Candidate frozen; zero tuning permitted. | `Dev-Extension v1` ($N=120$) | **All 4 Mandatory Gates** | CPRR@8, CMSR@8 | **Recall $\ge 90.0\%$, FPR $\le 10.0\%$, CapGap $= 0.0\%$, P95 $\le 50\text{ ms}$**. | Zero during execution (frozen); consumes dataset upon run. | **Permanently Consumed**. |

---

## 10. Dataset Design and Governance

### 10.1 Historical Development Data Status
The historical development pool comprises 370 queries across four collections:
- **Frozen Phase 2 ($N=80$):** 40 Negative, 25 Single-Skill, 10 CapGap, 5 Cross-Provider.
- **Diagnostic v1 ($N=30$):** 12 Negative, 12 Single-Skill, 4 CapGap, 2 Cross-Provider.
- **Diagnostic v2 ($N=160$):** 60 Negative, 72 Single/Multi, 18 CapGap, 10 Cross-Provider.
- **Validation v1 ($N=100$):** 40 Negative, 45 Single/Multi, 10 CapGap, 5 Cross-Provider.

**Governance Status:** All 370 queries have directly influenced previous candidate iterations. They are permitted strictly for regression checking and atomic ablations (E-0 through E-6). They are **NOT independent holdouts**.

### 10.2 Specification for `Dev-Extension v1` ($N=120$)
To ensure a valid qualification gate before freezing for confirmation, a fresh development dataset must be authored:

#### Defensible Partition Allocation ($N=120$)
- **Negative Controls ($\mathcal{P}_{\text{neg}}$):** $N = 50$ (41.7%). General programming, non-catalog tasks, conversational prompts.
- **Required Single-Skill ($\mathcal{P}_{\text{req\_single}}$):** $N = 30$ (25.0%). Specific single-skill requests across diverse catalog domains.
- **Required Multi-Skill ($\mathcal{P}_{\text{req\_multi}}$):** $N = 20$ (16.7%). Multi-intent composite requests requiring 2–4 skills.
- **Cross-Provider Edge ($\mathcal{P}_{\text{cross\_prov}}$):** $N = 10$ (8.3%). Multi-cloud queries mentioning external platforms alongside GCP migration terms.
- **Capability-Gap Injections ($\mathcal{P}_{\text{cap\_gap}}$):** $N = 10$ (8.3%). Unsupported platforms without GCP migration intent.
- **Total:** $\mathbf{N = 120}$ ($50 + 30 + 20 + 10 + 10 = 120$). Partition bijection is exact ($100\%$).

#### Authoring & Annotation Protocol
1. **Independent Authorship:** Prompts must be authored by an independent human or external prompt pipeline with **zero access** to skill metadata indices, internal token lists, or Router v4 intent rules.
2. **Double-Blind Labeling:** A separate annotator maps queries to canonical skill IDs using official `SKILL.md` definitions. Multi-skill ground truth requires explicit justification for every included skill.
3. **Anti-Leakage Screening:** Prompts must be cross-checked against consumed Confirmation Suites v2, v3, and v4 to guarantee zero duplicate phrasing.
4. **Cryptographic Freezing:** Prompts and labels must be frozen and manifested prior to running Experiment E-7.

---

## 11. Independent Validation Strategy

A rigorous three-tier validation separation is enforced:
1. **Tier 1 (Development & Ablations):** Historical Dev Pool ($N=370$). Used for iterative tuning and feature selection (E-0 through E-6).
2. **Tier 2 (Pre-Confirmation Blind Qualification):** `Dev-Extension v1` ($N=120$). Evaluated strictly one-shot on the frozen E-6 candidate. If the candidate achieves $< 90\%$ recall or violates FPR/CapGap gates, it is rejected **before** commissioning Suite v5.
3. **Tier 3 (Binding Governance Confirmation):** `Confirmation Suite v5` ($N \ge 120$). Completely independent, sealed, and executed only once under explicit human authorization.

---

## 12. Metric-Integrity and Scorer-Validation Requirements

### 12.1 Canonical Mathematical Formulations
All future evaluations must strictly apply unrounded population formulas:

$$\operatorname{Recall@8}(p) = \frac{|S_p \cap \operatorname{Top8}(p)|}{|S_p|}$$

$$\operatorname{MacroRecall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \operatorname{Recall@8}(p)$$

$$\operatorname{NegativeFPR} = \frac{|\{p \in \mathcal{P}_{\text{neg}} : \operatorname{gate\_active}(p) = \text{True}\}|}{|\mathcal{P}_{\text{neg}}|}$$

$$\operatorname{CapGapInjectionRate} = \frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} : \operatorname{gate\_active}(p) = \text{True}\}|}{|\mathcal{P}_{\text{cap\_gap}}|}$$

$$\operatorname{CPRR@8} = \frac{1}{|\mathcal{P}_{\text{cross\_prov}}|} \sum_{p \in \mathcal{P}_{\text{cross\_prov}}} \frac{|S_p \cap \operatorname{Top8}(p)|}{|S_p|}$$

### 12.2 Mandatory Scorer Validation Protocol
Before any scoring script is permitted to access real experimental labels:
1. **Synthetic Test Fixtures:** The scorer must execute against a synthetic test suite (`test_scorer_fixtures.py`) containing hand-calculated edge cases:
   - Schema field name variations (`required_skills` vs. `required_skill_ids`).
   - Missing optional fields vs. missing mandatory fields.
   - Empty predictions (`top8 = []`, `gate_active = False`).
   - Partial recall on multi-skill queries (e.g., 2 out of 3 skills retrieved).
   - Zero-recall queries with gate open vs. gate closed.
   - Complete partition integrity (asserting partition counts sum to declared total $N$).
2. **Dual-Implementation Verification:** Metrics must be computed by two independent reference implementations and verified for exact numerical match.
3. **Cryptographic Locking:** The scoring script must be frozen and hashed before label access.

---

## 13. Runtime and Dependency Assessment

### 13.1 Hardware & Runtime Specification
- **Operating System:** Windows 11 Enterprise (x64)
- **Processor:** Intel Core Ultra / 14th Gen Intel64 (GenuineIntel)
- **Runtime:** Python 3.14.2 (CPython 64-bit, standard build)

### 13.2 Technical Rejection of Embedding Models on CPU
Proposals to introduce local embedding models (e.g., `all-MiniLM-L6-v2`) in Router v5 are rejected based on empirical and systems constraints:
1. **Python 3.14 Compatibility:** Pre-compiled wheels for PyTorch and ONNX Runtime are experimental or non-existent for Python 3.14 on Windows AMD64, requiring MSVC C++ toolchains and introducing severe binary fragility.
2. **Cold-Start Latency:** Importing deep learning frameworks (`torch`, `onnxruntime`, `transformers`) requires **$800\text{ to }2,500\text{ ms}$**, degrading Antigravity's responsive interactive startup.
3. **Empirical CPU Inference Latency:** Historical benchmark records in Phase 2 documentation (`phase2_architecture_investigation_v1.md`, line 197) document CPU inference latency of **$25\text{ to }65\text{ ms}$** for sequence length 64. Under multi-aspect execution ($M=2$), two embedding passes require **$50\text{ to }130\text{ ms}$**, directly breaching the mandatory $\le 50.0\text{ ms}$ P95 budget.
4. **Memory Footprint:** DL runtimes consume 80–120 MB of resident RAM, compared to $< 4\text{ MB}$ for lexical BM25.
5. **Architectural Commitment:** Router v5 will remain **100% pure Python standard library**, preserving the measured **$1.14\text{ ms}$ P50 and $2.97\text{ ms}$ P95** latency profile.

---

## 14. Future Confirmation Suite v5 Governance Workflow

Clarification Addendum 1 applied exclusively to Suite v4. Binding evaluation of Router v5 requires a complete governance sequence:
1. **Prospective Protocol Formulation:** Author `phase2_protocol_v6_confirmation_v5.md` defining exact sample size ($N \ge 120$), partition quotas, and acceptance thresholds.
2. **Explicit Human Approval:** Secure formal human sign-off on the protocol prior to dataset authoring.
3. **Independent Double-Blind Authoring:** Commission external prompt creation and separate annotation with anti-leakage screening.
4. **Cryptographic Sealing:** Generate SHA-256 hashes of prompts, labels, and seal receipt. Register in active manifest and decision log.
5. **Execution Authorization:** Obtain explicit, separate human authorization before the one-shot confirmation run.

---

## 15. Recommended Architecture & Alternatives

### Primary Recommendation: Family E.1 (Enriched Multi-Aspect Hybrid Router)

```mermaid
flowchart TD
    UserQuery["User Query"] --> ExtCheck{"External Provider\nGuardrail"}
    ExtCheck --> |"Pure External (AWS/Azure/etc.)"| SuppressExt["ABSTAIN\n(UNSUPPORTED_PLATFORM)"]
    ExtCheck --> |"Valid or GCP/Migration"| ClauseSplit["Syntactic Clause Decomposition\n(Aspect 0: Full, Aspect 1..M: Sub)"]
    
    ClauseSplit --> EngineMeta["Enriched Metadata BM25\n(Global Stats, avg 60 tokens)"]
    ClauseSplit --> EngineFull["Full-Text Documentation BM25\n(Global Stats)"]
    ClauseSplit --> EngineName["Name/ID BM25 Engine"]
    ClauseSplit --> ContextRules["Context-Aware Intent Rules\n(High-Precision N-Grams)"]
    
    EngineMeta --> AspectRRF["Multi-Aspect RRF Fusion\n(k=60, Aspect-Weighted)"]
    EngineFull --> AspectRRF
    EngineName --> AspectRRF
    ContextRules --> AspectRRF
    
    AspectRRF --> GateCheck{"Decoupled Gating Engine\n- Intent Rule Active?\n- Aspect Consensus (score_m >= 7.5, score_f >= 8.0)?\n- Global Consensus (score_m >= 5.5, score_f >= 11.0)?"}
    
    GateCheck --> |"Gate Closed"| GateAbstain["ABSTAIN\n(GATE_CLOSED)"]
    GateCheck --> |"Gate Open"| GSDGuard{"GSD Domain Guardrail\n(GSD terms present?)"}
    
    GSDGuard --> |"No GSD intent"| StripGSD["Filter out unprompted GSD skills"]
    GSDGuard --> |"GSD intent confirmed"| KeepAll["Retain candidate pool"]
    
    StripGSD --> DivDedupe["Diversity & Deduplication Filter"]
    KeepAll --> DivDedupe
    
    DivDedupe --> FinalShortlist["Emit Top-8 Shortlist\n(ROUTE, effective_score, reason)"]
```

### Component Breakdown
1. **Syntactic Clause Splitter:** Splits multi-task queries on coordinating conjunctions (`and`, `as well as`, `then`, `while also`). Always includes full query as Aspect 0.
2. **Enriched Metadata Store:** `skill_metadata_router_v5.json` (50–80 tokens/skill) derived strictly from offline skill profiles.
3. **Global Collection BM25 Engines:** Metadata, full-text, and name engines evaluated over global corpus ($N=95$).
4. **Multi-Aspect RRF Fusion:** Aspect-weighted RRF ($k=60$) combining full query candidates ($w_0=1.0$) and sub-clause candidates ($w_j=0.8$).
5. **Decoupled Consensus Gating:** Replaces rigid single-field cutoff with multi-aspect and dual-engine consensus rules.
6. **Domain Guardrails:** Preserves external cloud suppression, embedded non-JS memory leak suppression, and unprompted GSD suppression.

### Alternatives Considered
- **Alternative 1 (Family A Alone — Pure Metadata Enrichment):** Lower implementation complexity, but fails to resolve multi-skill clause starvation.
- **Alternative 2 (Family D — Hierarchical GSD Routing):** Cleans IDF statistics between GSD and non-GSD skills, but introduces routing boundary classification failure risks.

---

## 16. Decisions Requiring Explicit Human Approval

Execution is halted in compliance with protocol restrictions. The following governance decisions require explicit human review and authorization:

1. **Adjudication & Rejection Approval:** Formal approval of this adjudication report, including the formal rejection of single-document BM25 and embedding models.
2. **Incident Note Disposition:** Formal review and acknowledgment of `governance_incident_note_confirmation_v4_access_v2.md` confirming permanent quarantine of Suite v4 data.
3. **Experimental Matrix Authorization:** Approval of Experiments E-0 through E-7 as the binding development protocol for Router v5.
4. **Dev-Extension v1 Commissioning:** Authorization to commission the independent, double-blind authoring of `Dev-Extension v1` ($N=120$).
5. **Ledger Update Authorization:** Formal approval to record these decisions into Manifest v54 and Decision Log v53.

---
*End of Router v5 Architecture Proposal and Experimental Design (Version 2). Execution halted awaiting human review.*
