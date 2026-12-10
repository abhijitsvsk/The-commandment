# The Commandment — Router v5 Proposal v2 RRF and Retrieval Measurement Audit Addendum

**Document Version:** 1.0.0  
**Date:** 2026-10-30T09:25:00+05:30  
**Status:** PROPOSED TECHNICAL SPECIFICATION & METRIC AUDIT ADDENDUM (Advisory Only — Pre-Implementation)  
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

This addendum resolves remaining technical ambiguities regarding Normalized Multi-Aspect RRF (NMARRF) semantics, aspect overflow handling, retrieval-stage metric definitions, gate monitoring under metadata changes, verification failure root causes, and statistical population assumptions.

### Mandatory Change Control Invariants:
- `router_v5_architecture_proposal_and_experimental_design_v2.md` remains preserved unchanged as a historical proposal.
- `router_v5_proposal_v2_adjudication_addendum.md` remains preserved unchanged as a historical reconciliation.
- `router_v5_proposal_v2_technical_reconciliation_addendum.md` remains preserved unchanged as a statistical reconciliation.
- `governance_incident_note_confirmation_v4_access_v2.md` remains preserved unchanged.
- Active Manifest v53 (`c5515705...`) and Active Decision Log v52 (`c946b4fb...`) remain unaltered.
- Candidate Router v4 source (`71503b3e...`) and Metadata Index v4 (`6204ea03...`) remain bit-for-bit identical to their frozen state.
- Confirmation Suites v2, v3, and v4 remain permanently consumed and quarantined. Zero individual prompt IDs, labels, or prediction records are accessed.
- Production hook remains strictly disabled (`phase0-spike-hook.enabled = false`).
- Zero candidate code, datasets, or experiments are executed during this task.

---

## 2. Normalized Multi-Aspect RRF (NMARRF) Mathematical Semantics

### 2.1 Formal Formulation
Given query $Q$, let Aspect 0 be the full query anchor ($Q_0$), and let $\{q_1, \dots, q_M\}$ be $M$ decomposed sub-aspects ($0 \le M \le M_{\max}$, where $M_{\max} = 2$). For every candidate skill $s$ in the candidate pool:

$$\text{Score}_{\text{NMARRF}}(s) = \frac{1}{W_{\text{total}}} \left[ \frac{w_0 \cdot \mathbb{I}_0(s)}{k + R_0(s)} + \sum_{j=1}^{M} \frac{w_j \cdot \mathbb{I}_j(s)}{k + R_j(s)} \right]$$

### 2.2 Mathematical Specifications & Operational Rules
1. **1-Based Ranking ($R_j(s)$):** $R_j(s) \in \{1, 2, \dots, K_{\text{pool}}\}$ represents the 1-based rank position of skill $s$ in the candidate list retrieved for aspect $j$.
2. **Retrieval Depth ($K_{\text{pool}}$):** Candidate depth per aspect is fixed at **$K_{\text{pool}} = 20$**.
3. **Indicator Function ($\mathbb{I}_j(s)$):**
   $$\mathbb{I}_j(s) = \begin{cases} 1 & \text{if candidate } s \text{ appears in the top-}K_{\text{pool}} \text{ retrieved for aspect } j \\ 0 & \text{otherwise} \end{cases}$$
4. **Absent Candidates:** If candidate $s$ does not appear in the top-$K_{\text{pool}}$ of aspect $j$, $\mathbb{I}_j(s) = 0$ and its contribution from aspect $j$ is **strictly zero**.
5. **Candidate Pool Union ($\mathcal{C}_{\text{union}}$):** The candidate evaluation set is the formal set union of all per-aspect shortlists:
   $$\mathcal{C}_{\text{union}} = \bigcup_{j=0}^{M} \{s : R_j(s) \le K_{\text{pool}}\}$$
6. **Duplicate Merging & Accumulation:** If a candidate appears in multiple aspect lists, it is merged into a single unique candidate, accumulating reciprocal rank contributions from each list where it appears.
7. **Smoothing Constant ($k$):** Fixed at **$k = 60$** across all aspects and engines.
8. **Normalization Denominator ($W_{\text{total}}$):**
   $$W_{\text{total}} = w_0 + \sum_{j=1}^{M} w_j$$
   where $w_0 = 1.0$ (full query anchor) and $w_j \in [0.5, 1.0]$ (sub-aspect weights, evaluated as experimental parameters in E-3).
9. **Role of Normalization:**
   - **Intra-Query Invariant:** Within a single query, $W_{\text{total}}$ is a common positive scalar constant. Dividing by $W_{\text{total}}$ **does not change the relative ranking** of candidates within that query. Normalization does not improve ranking accuracy by itself.
   - **Cross-Query Scale Normalization:** The sole purpose of $W_{\text{total}}$ is to normalize score magnitudes across queries with differing numbers of aspects ($M=0$ vs. $M=1$ vs. $M=2$), preventing queries with multiple decomposed clauses from artificially accumulating higher raw scores in telemetry and downstream thresholds.
10. **Application Scope (Ranking vs. Gating):**
    - Normalized NMARRF scores are used **strictly for intra-query candidate ranking and shortlist ordering**.
    - In Experiments E-1 through E-5, gate decisions evaluate raw BM25 engine scores ($\text{top\_m\_sc}$, $\text{top\_f\_sc}$) under the frozen Router v4 gate rules. **NMARRF scores are not used to make gate-open or gate-close decisions during E-1..E-5.**
11. **Deterministic Tie-Breaking:**
    If two candidates achieve identical NMARRF scores, ties are resolved deterministically:
    - *Primary Criterion:* NMARRF score descending (`score` $\downarrow$).
    - *Secondary Criterion:* Full query anchor rank ascending ($R_0(s) \uparrow$, defaulting to $999999$ if absent from anchor).
    - *Tertiary Criterion:* Canonical skill identifier lexicographically ascending (`skill_id` $\uparrow$).

---

## 3. Aspect Overflow and Fallback Policy

The system permits at most two decomposed sub-aspects ($M_{\max} = 2$) plus the full-query anchor ($Q_0$). Deterministic handling of edge cases is specified below:

```mermaid
flowchart TD
    RawQuery["Raw User Query"] --> VerbCheck{"Does query contain\nmultiple distinct action\nverbs and conjunctions?"}
    VerbCheck --> |"No (Compound nouns or single task)"| SinglePass["Retain Unsplit Query (M=0)\nAspect 0: Full Query Q0"]
    VerbCheck --> |"Yes"| ClauseSplit["Syntactic Split into Candidate Aspects"]
    
    ClauseSplit --> CountCheck{"Aspect Count > 2?"}
    CountCheck --> |"Yes (> 2 clauses)"| Truncate["Take First 2 Clauses as Aspects 1 & 2\n(Full Query Q0 Retains All Tasks)"]
    CountCheck --> |"No (<= 2 clauses)"| KeepClauses["Retain Clauses as Aspects 1 & 2"]
    
    Truncate --> DedupeCheck{"Duplicate or Overlapping\nAspect Token Sets?"}
    KeepClauses --> DedupeCheck
    
    DedupeCheck --> |"Identical token sets"| DropDupe["Drop Redundant Aspect\nDecrement M"]
    DedupeCheck --> |"Distinct token sets"| CandidateGen["Execute Global BM25 Retrieval\nAspect 0: w0=1.0\nAspect 1..M: wj=0.8"]
    DropDupe --> CandidateGen
    
    CandidateGen --> SubZero{"Sub-Aspects Return\nZero Candidates?"}
    SubZero --> |"Yes (Sub-aspect empty)"| AnchorDom["Sub-Aspect Contributes 0\nAnchor Pass Q0 Dominates"]
    SubZero --> |"No"| NMARRF["Execute Normalized MARRF Fusion\nDivide by Wtotal"]
    AnchorDom --> NMARRF
```

1. **Aspect Overflow ($>2$ Tasks in Query):**
   - If a complex query describes 3 or more tasks (e.g., "A, and B, and C"), the clause splitter extracts the first two clauses as sub-aspects $q_1$ and $q_2$.
   - **Context Preservation Rule:** The complete query $Q_0$ retains **all** task descriptions intact. Because $Q_0$ is evaluated against the global corpus, candidates relevant to task C are still retrieved in the anchor pass. No task requirement is silently discarded.
2. **Duplicate or Redundant Aspects:**
   - If syntactic splitting generates identical or near-identical normalized token sets (e.g., $q_1 \equiv q_2$), the duplicate aspect is discarded and $M$ is decremented to 1.
3. **Compound Noun Phrases (Conjunctions Joining Nouns):**
   - Conjunctions connecting nouns (e.g., "compare Spanner and BigQuery", "read and write files") must not trigger clause splitting.
   - The splitter requires a distinct action verb or predicate marker in each clause. If a clause lacks an action verb, the query is treated as a cohesive single task and remains unsplit ($M = 0$).
4. **Ambiguous Decomposition:**
   - If clause boundaries cannot be determined with certainty, the system defaults to the unsplit query ($M = 0$).
5. **Sub-Aspect Empty Retrieval:**
   - If sub-aspect $q_j$ returns zero candidates ($\text{Top20}(q_j) = \emptyset$), then $\mathbb{I}_j(s) = 0$ for all $s$. It contributes 0 to candidate scores, and the anchor pass dominates ranking.
6. **Decomposition Context Loss:**
   - Because Aspect 0 ($Q_0$) is always evaluated with full anchor weight $w_0 = 1.0$, cross-clause contextual relationships (e.g., "build an extension *using* GCP authentication") are preserved even if sub-aspects isolate individual components.

---

## 4. Retrieval-Stage Metric Definitions

To resolve candidate pool ambiguity, five discrete retrieval metrics are defined with exact populations, depths, numerators, and denominators:

| Metric Name | Shorthand | Target Population | Candidate Depth ($K$) | Filtering & Pipeline Stage | Mathematical Definition |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Per-Engine Candidate Recall** | $\text{Recall}_{\text{engine@10}}$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | $K = 10$ | Raw BM25 output per engine (Meta, Full, Name), before fusion. | $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p} \frac{|S_p \cap \text{Top10}_{\text{engine}}(p)|}{|S_p|}$ |
| **Per-Aspect Candidate Recall** | $\text{Recall}_{\text{aspect@20}}$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | $K = 20$ | Raw BM25 output per aspect pass ($q_0, \dots, q_M$). | $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p} \frac{|S_p \cap \text{Top20}_{\text{aspect}}(p)|}{|S_p|}$ |
| **Union Candidate-Pool Recall** | $\text{Recall}_{\text{union}}$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | Variable ($\le 3 \times 20 = 60$) | Deduplicated union pool $\mathcal{C}_{\text{union}} = \bigcup \text{Top20}(q_j)$. | $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p} \frac{|S_p \cap \mathcal{C}_{\text{union}}(p)|}{|S_p|}$ |
| **Fused Pre-Gate Candidate Recall** | $\text{Recall}_{\text{fused@16}}$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | $K = 16$ | Post-NMARRF fused pool, truncated to top-16, **before gate evaluation**. | $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p} \frac{|S_p \cap \text{Top16}_{\text{fused}}(p)|}{|S_p|}$ |
| **Post-Gate Macro Recall@8** | $\text{MacroRecall@8}$ | $\mathcal{P}_{\text{req}}$ ($N=60$) | $K = 8$ | Final shortlist emitted after gate decision and domain suppression. | $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p} \frac{|S_p \cap \text{Top8}_{\text{final}}(p)|}{|S_p|}$ |

*Integrity Check:* These definitions maintain strict separation: $\text{Recall}_{\text{fused@16}}$ measures pure retrieval generation power unconstrained by gating, while $\text{MacroRecall@8}$ measures the final end-to-end routing outcome under gate constraints.

---

## 5. Gate Behavior Under Metadata Enrichment

### 5.1 The Risk of Document Statistics Shift
Experiments E-1 through E-5 must retain the frozen Router v4 gate logic and thresholds (`tau_meta=9.0`, `full_consensus_min=12.0`). However, modifying skill metadata (expanding from an average of 19 tokens to 50–80 tokens):
- Increases average document length ($\text{avgdl}_{\text{meta}}$).
- Modifies collection document frequencies ($n(t)$) and IDFs.
- Alters term saturation ratios ($f(t, D) / [f(t, D) + k_1(1-b+b\frac{|D|}{\text{avgdl}})]$).

**Consequence:** Retaining numerical threshold $9.0$ does not guarantee unchanged operational gate selectivity. If metadata scores shift downward due to longer $\text{avgdl}$, the gate may close prematurely on valid queries; if scores shift upward, false activations may rise.

### 5.2 Mandatory Telemetry During E-1 through E-5
To monitor effective gate selectivity without altering thresholds:
1. **Metadata BM25 Score Distributions:** Record min, mean, median, P90, and max $\text{top\_m\_sc}$ across all dev queries.
2. **Full-Text BM25 Score Distributions:** Record min, mean, median, P90, and max $\text{top\_f\_sc}$.
3. **Consensus Trigger Frequency:** Record the proportion of queries activating via consensus vs. metadata threshold vs. intent rules.
4. **Gate-Open vs. Gate-Closed Rates:** Record global gate activation frequency across partitions.
5. **False Positive & CapGap Tracking:** Continuously monitor Gate 1 FPR and Gate 3 injections.
6. **Dual Recall Tracking:** Compare $\text{Recall}_{\text{fused@16}}$ (pre-gate) against $\text{MacroRecall@8}$ (post-gate). If pre-gate recall rises while post-gate recall falls, gate suppression under shifted statistics is detected.
7. **Strict Prohibition:** The gate must **NOT** be recalibrated during E-1 through E-5. Threshold adjustments are strictly quarantined to Experiment E-6.

---

## 6. Verification Failure Investigation & Test Coverage

### 6.1 Investigation of `verify_statistics.py` Failure
- **Observed Behavior:** In Tool Step 295, the command executed to run `verify_statistics.py` exited with code 1. In Tool Step 297, the script executed and passed.
- **Forensic Reconstruction:**
  - *Initial Command Line (Step 295):*
    `& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" "d:\Z_shared\Gravity needs\decide\commandment_phase2\architecture_investigation\scratch\verify_statistics.py`
  - *Error Emitted by PowerShell Parser:*
    ```text
    The string is missing the terminator: ".
        + CategoryInfo          : ParserError: (:) [], ParentContainsErrorRecordException
        + FullyQualifiedErrorId : TerminatorExpectedAtEndOfString
    ```
  - *Root Cause:* The script path string was missing its closing double quote. The PowerShell shell parser failed before invoking `python.exe`.
  - *Execution Status:* Python was never started. Zero lines of Python code were compiled or executed. Zero calculations occurred, and zero files on disk were modified.
  - *Subsequent Command (Step 297):* Executed with the closing quote restored:
    `& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" "d:\Z_shared\Gravity needs\decide\commandment_phase2\architecture_investigation\scratch\verify_statistics.py"`
  - *Integrity Determination:* The failure was purely a shell syntax string-termination error. The script executed in Step 297 was identical to Step 295 with zero changes to mathematical or statistical logic.

### 6.2 Inspection and Coverage of `test_rrf_fixtures.py`
The synthetic test script [`test_rrf_fixtures.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/test_rrf_fixtures.py) was audited, expanded, and executed to verify NMARRF logic:

| Test Case Name | Tested Mechanism | Input Condition | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Test 1: Unsplit Query Fallback** | Mathematical collapse when $M=0$. | $M=0$, $w_0=1.0$, $R_0(s)=1$. | $\text{Score} = \frac{1}{61} \approx 0.016393$ | $0.016393$ | **PASS** |
| **Test 2: Absent Candidates** | Zero contribution for missing candidates. | $R_j(s) = \text{None}$ across all aspects. | $\text{Score} = 0.0$ | $0.0$ | **PASS** |
| **Test 3: Unequal Aspect Weights** | Anchor pass dominance ($w_0 > w_j$). | Candidate in anchor rank 1 vs. candidate in sub-aspect rank 1. | Anchor ($0.006305$) $>$ Sub ($0.005044$). | Anchor $>$ Sub | **PASS** |
| **Test 4: Duplicate Merging** | Score accumulation across aspects. | Candidate at rank 1 in anchor and rank 1 in sub-aspect 1. | $\text{Score} = \frac{1.8/61}{2.6} \approx 0.011350$ | $0.011350$ | **PASS** |
| **Test 5: Scale Invariance** | Constant score scale across aspect counts. | Consensus rank 1 across $M=1$ vs. $M=2$. | Both equal $\frac{1}{61} \approx 0.016393$. | $0.016393$ | **PASS** |
| **Test 6: Deterministic Tie-Breaking** | Multi-level sorting on exact score ties. | Two candidates with identical scores and identical $R_0$. | Resolved by `skill_id` lexicographic order (`skill_a` $<$ `skill_b`). | `skill_a` ranks ahead of `skill_b` | **PASS** |
| **Test 7: Aspect Overflow Truncation** | Enforcing aspect cap ($M_{\max}=2$). | Query splitting into 3 sub-aspects (4 ranks total). | Ranks capped to first 3 elements (1 anchor + 2 sub). | Length $= 3$ | **PASS** |

---

## 7. Statistical Population Assumptions & Real-World Risk

The statistical confidence intervals established in previous addenda are reaffirmed under strict mathematical caveats:
- **Negative-Control FPR ($N=65$):** Maximum permitted integer false activations is **$x \le 6$** ($\frac{6}{65} \approx 9.23\% \le 10.0\%$).
- **Capability-Gap Injections ($n=15$):** $0/15$ observed activations yields a one-sided 95% Clopper-Pearson upper bound of **$18.10\%$**.
- **Capability-Gap Injections ($n=29$):** $0/29$ observed activations yields a one-sided 95% Clopper-Pearson upper bound of **$9.81\%$**.

### Core Epistemic Limitation (i.i.d. Assumption)
These binomial confidence intervals strictly assume that the evaluation sample consists of **independent, identically distributed (i.i.d.) Bernoulli observations** randomly drawn from the true operational query distribution.
- **Diagnostic Reality:** In practice, `Dev-Extension v1` is a deliberately constructed, hand-crafted diagnostic benchmark. It does not represent a true random sample of real-world user traffic.
- **Risk Posture:** Observing zero capability-gap intrusions in $n=15$ or $n=29$ diagnostic trials **does not prove that real-world failure risk is zero**. It establishes only that the candidate router is resilient against the specific capability-gap test cases authored in that benchmark.

---

## 8. Summary of Technical Resolutions & Decisions Requiring Approval

### 8.1 Summary of Resolutions Enacted
1. **NMARRF Semantics:** Formally defined 1-based ranks, indicator functions, candidate set union, duplicate merging, deterministic tie-breaking, and cross-query scale normalization.
2. **Aspect Overflow Policy:** Capped sub-aspects at $M_{\max}=2$, preserved full query $Q_0$ anchor pass, and defined deterministic fallbacks for compound nouns and ambiguous splits.
3. **Retrieval Metric System:** Defined 5 distinct retrieval metrics with explicit populations, candidate depths ($K$), numerators, and denominators.
4. **Gate Monitoring Mandate:** Established mandatory distribution monitoring during E-1..E-5 to detect BM25 statistical shift while keeping thresholds strictly frozen until E-6.
5. **Verification Transparency:** Documented the exact PowerShell syntax error in Step 295 and confirmed 100% test pass on expanded synthetic RRF fixtures.
6. **Statistical Realism:** Stated the i.i.d. assumption limitations for diagnostic confidence bounds.

### 8.2 Decisions Requiring Explicit Human Approval
Execution remains strictly halted. The following decisions are submitted for human authorization:
1. **Approval of RRF & Retrieval Audit Addendum:** Formal acceptance of `router_v5_proposal_v2_rrf_and_retrieval_audit_addendum.md` as the binding technical specification.
2. **Approval of NMARRF Formulation & Tie-Breaking:** Approval of the normalized RRF formula, aspect overflow cap ($M_{\max}=2$), and deterministic tie-breaking hierarchy.
3. **Approval of Retrieval Metric System:** Approval of the 5 discrete candidate recall metrics for developmental telemetry.
4. **Approval of Gate Precedence & Monitoring:** Confirmation that Experiments E-1 through E-5 will evaluate retrieval under the frozen Router v4 gate with active score distribution tracking.
5. **Ledger Update Authorization:** Formal authorization to enact Manifest v54 and Decision Log v53 recording these approvals.

---
*End of Router v5 Proposal v2 RRF and Retrieval Measurement Audit Addendum. Execution halted awaiting human review.*
