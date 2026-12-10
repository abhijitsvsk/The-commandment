# The Commandment — Router v5 Proposal v2 Technical Reconciliation Addendum

**Document Version:** 1.0.0  
**Date:** 2026-10-30T09:20:00+05:30  
**Status:** PROPOSED TECHNICAL RECONCILIATION & STATISTICAL CORRECTION (Advisory Only — Pre-Implementation)  
**Governing Authority Hierarchy:**
1. Explicit Human Authorization
2. Approved Governing Protocols (`Protocol v5`, `Protocol Amendment 1 Approved`)
3. Scope-Limited Approved Clarifications (`Clarification Addendum 1` — Suite v4 Exclusive)
4. Active Governance Ledgers (`Manifest v53`, `Decision Log v52`)
5. Historical Empirical Reports & Measured Results
6. Draft Proposals, AI Recommendations, and Advisory Documents

---

## 1. Document Scope & Change Control Invariants

This addendum establishes mathematical and architectural corrections to `router_v5_architecture_proposal_and_experimental_design_v2.md` and `router_v5_proposal_v2_adjudication_addendum.md`.

### Mandatory Change Control Invariants:
- `router_v5_architecture_proposal_and_experimental_design_v2.md` remains preserved unchanged as a historical proposal.
- `router_v5_proposal_v2_adjudication_addendum.md` remains preserved unchanged as a historical reconciliation.
- `governance_incident_note_confirmation_v4_access_v2.md` remains preserved unchanged.
- Active Manifest v53 (`c5515705...`) and Active Decision Log v52 (`c946b4fb...`) remain unaltered.
- Candidate Router v4 source (`71503b3e...`) and Metadata Index v4 (`6204ea03...`) remain bit-for-bit identical to their frozen state.
- Confirmation Suites v2, v3, and v4 remain permanently consumed and quarantined. Zero individual prompt IDs, labels, or prediction records are accessed.
- Production hook remains strictly disabled (`phase0-spike-hook.enabled = false`).
- Zero candidate code, datasets, or experiments are executed during this task.

---

## 2. Correction of Negative-Control Confidence Intervals & Integer Acceptance Boundary

### 2.1 Rejection of Continuous "4% FPR" Formulation
In the previous addendum, a hypothetical continuous figure of "4% FPR with $N=65$" was cited alongside a confidence interval of $1.56\%\text{--}11.16\%$. This is mathematically impossible because the count of false activations in a discrete sample must be an integer. A sample of $N=65$ cannot produce an observed rate of exactly $4.00\%$.

### 2.2 Independent Recalculation for Discrete Integer Scenarios ($N=65$)
Applying the standard two-sided Wilson score confidence interval formula with continuity adjustments omitted ($z = 1.95996$ for $\alpha = 0.05$):

$$\text{Center} = \frac{x + \frac{z^2}{2}}{n + z^2}, \quad \text{Half-Width} = \frac{z}{n + z^2} \sqrt{\frac{x(n - x)}{n} + \frac{z^2}{4}}$$

The exact calculated Wilson 95% confidence intervals for relevant integer false-positive counts are:

| False Activations ($x$) | Sample Size ($n$) | Observed FPR ($\hat{p}$) | Wilson 95% Two-Sided Confidence Interval | Operational Interpretation |
| :---: | :---: | :---: | :---: | :--- |
| **$x = 2$** | $n = 65$ | **$3.08\%$** ($2/65$) | **$[0.85\%, 10.54\%]$** | High precision; upper bound narrowly exceeds the $10.0\%$ threshold. |
| **$x = 3$** | $n = 65$ | **$4.62\%$** ($3/65$) | **$[1.58\%, 12.71\%]$** | Substantial overlap with the $\le 10.0\%$ boundary. |
| **$x = 4$** | $n = 65$ | **$6.15\%$** ($4/65$) | **$[2.43\%, 14.80\%]$** | Upper bound reaches $14.80\%$. |
| **$x = 6$** | $n = 65$ | **$9.23\%$** ($6/65$) | **$[4.30\%, 18.71\%]$** | **Maximum Permitted Integer Boundary for PASS.** |
| **$x = 7$** | $n = 65$ | **$10.77\%$** ($7/65$) | **$[5.32\%, 20.60\%]$** | **Exceeds 10.0% Feasibility Ceiling (FAIL).** |

### 2.3 Strict Integer Acceptance Boundary for Negative Controls ($N=65$)
To satisfy the mandatory requirement $\text{Negative-Control FPR} \le 10.0\%$:
- **Maximum Permitted False Activations:** **Exactly 6 false activations out of 65** ($\frac{6}{65} \approx 9.23\% \le 10.0\%$).
- If 7 or more false activations are observed ($\frac{7}{65} \approx 10.77\%$), the candidate **fails Gate 1**.

---

## 3. Capability-Gap Statistical Interpretation & Sample Size Trade-Offs

### 3.1 Clarification on Observed Zero Failures ($n=15$)
For a capability-gap partition of $n = 15$ with $x = 0$ observed false activations:
- The exact one-sided 95% Clopper-Pearson upper confidence bound is:
  $$p_U = 1 - (1 - \text{conf})^{1/n} = 1 - 0.05^{1/15} = 1 - 0.81874 \approx \mathbf{18.10\%}$$
- Under the standard Rule of Three approximation: $p_U \approx \frac{3}{15} = \mathbf{20.00\%}$.

### 3.2 Statistical Limitation of Finite Diagnostic Samples
Observing zero false activations in a sample of $n=15$ is **not strong statistical evidence** that the underlying failure probability is zero, negligible, or below $10\%$. Rather, an observation of $0/15$ is statistically consistent with an underlying failure probability as high as **$18.10\%$** at the 95% confidence level. A sample of $n=15$ serves strictly as a **limited diagnostic screen** to catch catastrophic, frequent leaks, not a proof of zero defect rate.

### 3.3 Sample Size Requirements for Strong Evidence ($p_U < 10\%$)
To achieve a one-sided 95% Clopper-Pearson upper bound strictly below $10.0\%$ under zero observed failures:
$$1 - 0.05^{1/n} < 0.10 \implies 0.05^{1/n} > 0.90 \implies n > \frac{\ln(0.05)}{\ln(0.90)} \approx \frac{-2.99573}{-0.10536} \approx 28.43$$
$$\implies \mathbf{n \ge 29 \text{ independent trials}}$$
Zero failures out of 29 observations ($0/29$) yields an upper bound of $9.81\% < 10.0\%$ (Rule of Three: $3/29 \approx 10.34\%$).

### 3.4 Allocation Trade-Off & Confirmation Distinction
- **`Dev-Extension v1` Allocation ($N=150$, $n_{\text{cap\_gap}}=15$):** Retained at $n=15$ to balance prompt authoring and annotation resources against diagnostic sensitivity during pre-confirmation development.
- **Binding Confirmation Suite v5 Requirement:** When authoring `Confirmation Suite v5`, the capability-gap partition must be expanded to **$n \ge 30$** to guarantee that zero observed failures bounds the true intrusion probability below $10.0\%$ ($p_U \le 9.50\%$).

---

## 4. Normalized Multi-Aspect Reciprocal Rank Fusion (NMARRF)

### 4.1 Defect in Unnormalized Multi-Aspect Scoring
If raw weighted RRF scores are summed across $M$ sub-aspects without normalization:
$$\text{Score}_{\text{unnorm}}(s) = \frac{w_0 \cdot \mathbb{I}_0(s)}{k + R_0(s)} + \sum_{j=1}^{M} \frac{w_j \cdot \mathbb{I}_j(s)}{k + R_j(s)}$$
queries decomposed into $M=2$ aspects accumulate total weights up to $w_0 + w_1 + w_2 = 1.0 + 0.8 + 0.8 = 2.6$, whereas unsplit queries ($M=0$) have total weight $1.0$. This causes candidates in decomposed queries to receive inflated scores purely due to aspect proliferation, distorting downstream score thresholds.

### 4.2 Exact Normalized Multi-Aspect RRF (NMARRF) Formula
To maintain scale invariance and ensure cross-query score comparability, the multi-aspect RRF score is normalized by total aspect weight:

$$\text{Score}_{\text{NMARRF}}(s) = \frac{1}{W_{\text{total}}} \left( \frac{w_0 \cdot \mathbb{I}_0(s)}{k + R_0(s)} + \sum_{j=1}^{M} \frac{w_j \cdot \mathbb{I}_j(s)}{k + R_j(s)} \right)$$

where:
- **$k$:** Constant smoothing factor, fixed at **$k = 60$**.
- **$M$:** Number of decomposed sub-aspects ($0 \le M \le M_{\max}$).
- **$M_{\max}$:** Maximum permitted sub-aspects, strictly capped at **$M_{\max} = 2$** (at most 3 total passes: Aspect 0 anchor + 2 sub-clauses).
- **$w_0$:** Full query anchor weight ($w_0 = 1.0$).
- **$w_j$:** Sub-aspect weights ($w_j \in [0.5, 1.0]$, evaluated as experimental parameters in E-3).
- **$W_{\text{total}}$:** Total aspect weight normalization factor:
  $$W_{\text{total}} = w_0 + \sum_{j=1}^{M} w_j$$
- **$R_j(s)$:** Rank of candidate skill $s$ in the top-$K_{\text{pool}}$ candidate list of aspect $j$.
- **$K_{\text{pool}}$:** Candidate retrieval depth per aspect, fixed at **$K_{\text{pool}} = 20$**.
- **$\mathbb{I}_j(s)$:** Indicator function: $\mathbb{I}_j(s) = 1$ if skill $s \in \text{TopK}(q_j)$, and $0$ otherwise (reciprocal rank is 0).

### 4.3 Preservation of the Full-Query Anchor Path
1. **Fallback Domination:** When query decomposition fails, is uncertain, or produces redundant aspects, the router sets $M = 0$.
2. **Mathematical Collapse to Standard RRF:** When $M = 0$, $W_{\text{total}} = w_0$, and the formula simplifies exactly to:
   $$\text{Score}_{\text{NMARRF}}(s) = \frac{\mathbb{I}_0(s)}{k + R_0(s)}$$
   This guarantees identical mathematical behavior to single-query RRF for all non-decomposed queries.
3. **Anchor Precedence:** Because $w_0 \ge w_j$, a candidate appearing at rank 1 in the anchor pass ($Q_0$) is guaranteed a higher individual weighted reciprocal score than a candidate appearing only in a sub-aspect pass.

---

## 5. Resolution of Gate Architecture Inconsistency & Precedence

To eliminate any ambiguity between retrieval evaluation and gate calibration:

### 5.1 Explicit Architectural Precedence
1. **Frozen Gate Baseline for Experiments E-1 through E-5:**
   In the preferred Family E.1 architecture, the retrieval components (Metadata Enrichment, Contextual Synonyms, Multi-Aspect Decomposition, and Candidate Fusion) are evaluated strictly under the **frozen, unchanged Router v4 gating logic**:
   $$\text{gate\_active} = \text{rule\_active} \lor \text{meta\_active} \lor \text{consensus\_active}$$
   where $\text{meta\_active} \iff \text{top\_m\_sc} \ge 9.0$ and $\text{consensus\_active} \iff (\text{top1\_m} == \text{top1\_f}) \land (\text{top\_m\_sc} \ge 6.0) \land (\text{top\_f\_sc} \ge 12.0)$.
2. **Measurement of Pure Retrieval Power:**
   During E-1 through E-5, pure retrieval improvements are measured via **`Pre-Gate Candidate Recall@16`** (unfiltered top-16 candidate pool recall before gate evaluation) alongside **`Post-Gate Macro Recall@8`** under the frozen gate.
3. **Isolation of Experiment E-6:**
   Modified gating logic (e.g., decoupled consensus, multi-aspect agreement) is **strictly excluded** from Experiments E-1 through E-5. Experiment E-6 is dedicated solely to investigating alternative gating thresholds on the composite retrieval engine finalized in E-5.

---

## 6. Provisional Reconciliation of Historical Latency Benchmarks

### 6.1 Discrepancy Reconciliation Status: PROVISIONAL
Historical project files record two distinct CPU embedding latency figures:
- **Figure A (~193 ms):** Sourced from early exploratory prototyping.
- **Figure B (25–65 ms):** Sourced from `phase2_architecture_investigation_v1.md` (line 197).

An exhaustive inspection of existing project files confirms that the exact benchmarking scripts, runtime parameters, tokenization boundaries, and hardware specifications for Figure A cannot be fully recovered from the current repository history. Therefore:
- **These two figures are NOT directly comparable.**
- Any technical explanation attributing the difference solely to PyTorch framework overhead versus ONNX C++ engine compilation remains **provisional and unverified**.

### 6.2 Status of Embedding Implementation
- **Embedding retrieval is DEFERRED** for the initial Router v5 development cycle.
- This deferral is based on verified systems constraints: lack of official pre-built Python 3.14 Windows AMD64 wheels, cold-start import penalties ($800\text{--}2500\text{ ms}$), and the fact that two embedding passes under multi-aspect retrieval ($2 \times 25\text{--}65\text{ ms} = 50\text{--}130\text{ ms}$) risk violating the mandatory $\le 50.0\text{ ms}$ P95 budget.
- Embedding retrieval is **not classified as permanently unsuitable**; it may be re-evaluated in a future cycle if lexical methods prove insufficient and pre-compiled wheels become available.
- **Latency Baseline Note:** Router v4's P95 latency of $2.966\text{ ms}$ is a historical reference point, **not a guaranteed ceiling** for Router v5. Complete end-to-end P95 latency benchmarking over 8,000 invocations is mandatory for every future candidate.

---

## 7. Dataset and Governance Invariants

The following governance rules are reaffirmed without modification:
1. **`Dev-Extension v1` ($N=150$):** Remains a **proposed, unauthorized** dataset specification. It must not be created or annotated during this advisory task.
2. **Three-Role Authoring Protocol:** Reaffirmed as the binding procedure for future dataset creation (Role 1: Blinded Prompt Author; Role 2: Blinded Ground-Truth Annotator; Role 3: Independent Adjudicator).
3. **Historical Dev Pool ($N=370$):** Reaffirmed as non-independent, contaminated development data permitted strictly for regression and atomic ablation testing.
4. **Prohibition of Data Mining:** Absolute ban on inspecting, parsing, or reproducing individual prompt IDs, labels, predictions, or error records from consumed Confirmation Suites v2, v3, and v4.
5. **Scope Limitations:** Clarification Addendum 1 applies exclusively to Suite v4. Any binding Confirmation Suite v5 requires an independently authored, scope-limited protocol and explicit human authorization.

---

## 8. Summary of Technical Corrections & Decisions Requiring Approval

### 8.1 Summary of Corrections Enacted in this Addendum
1. **FPR Confidence Interval:** Replaced invalid 4% figure with discrete integer Wilson 95% intervals ($x=2/65 \implies [0.85\%, 10.54\%]$; $x=3/65 \implies [1.58\%, 12.71\%]$) and established the integer acceptance boundary at **$x \le 6$ false activations**.
2. **Capability-Gap Power:** Clarified that $0/15$ yields an upper 95% bound of $18.10\%$ and represents a limited diagnostic screen; demonstrated that $n \ge 29$ is required to bound failure probability below $10\%$.
3. **Normalized Multi-Aspect RRF:** Formulated the exact **NMARRF** equation with total weight normalization ($W_{\text{total}}$), aspect cap ($M_{\max}=2$), candidate pool depth ($K_{\text{pool}}=20$), and full query anchor fallback.
4. **Gate Precedence:** Formally separated retrieval evaluation from gate recalibration, freezing the Router v4 gate for E-1..E-5 and isolating gating modifications to E-6.
5. **Provisional Latency Reconciliation:** Formally noted that historical 193 ms vs. 25–65 ms benchmarks cannot be conclusively reconciled without original test conditions, and confirmed embedding deferral based on Python 3.14 systems constraints.

### 8.2 Decisions Requiring Explicit Human Approval
Execution remains strictly halted. The following decisions are submitted for human authorization:
1. **Approval of Technical Reconciliation:** Formal approval of this addendum (`router_v5_proposal_v2_technical_reconciliation_addendum.md`) as the binding technical specification for Router v5 planning.
2. **Approval of Resized Dev-Extension v1 ($N=150$):** Formal approval of the $65 / 35 / 25 / 15 / 10$ partition quota and the three-role authoring protocol.
3. **Approval of Normalized RRF Formulation:** Formal approval of the NMARRF formula and bounded grid search ($w_0 = 1.0, w_j \in [0.5, 1.0]$).
4. **Approval of Gating Precedence:** Formal confirmation that E-1 through E-5 will evaluate retrieval under the frozen Router v4 gate.
5. **Ledger Update Authorization:** Formal authorization to enact Manifest v54 and Decision Log v53 recording these approvals.

---
*End of Router v5 Proposal v2 Technical Reconciliation Addendum. Execution halted awaiting human review.*
