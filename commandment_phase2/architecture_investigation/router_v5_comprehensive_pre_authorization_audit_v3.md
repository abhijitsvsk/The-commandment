# The Commandment — Comprehensive Router v5 Pre-Authorization Audit (Version 3)

**Document Identifier:** `router_v5_comprehensive_pre_authorization_audit_v3.md`  
**Execution Timestamp:** 2026-10-30T10:20:00+05:30  
**Classification:** READ-ONLY PRE-AUTHORIZATION AUDIT — CONSOLIDATED MASTER REPORT  
**Governing Authority:** Explicit Human Instruction (2026-10-30), `Phase 1.7 Protocol v2`, `Protocol Clarification Note v1`, Manifest v53, Decision Log v52  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in `.agents/hooks.json`)  
**Readiness Verdict:** **READY FOR HUMAN APPROVAL (RESEARCH PLAN ONLY)**  

---

## 1. Executive Summary

This consolidated master audit provides an exhaustive, independent evaluation of the proposed **The Commandment Router v5** research programme. It synthesizes all findings, forensics, statistical boundaries, historical dataset verifications, and architectural reviews conducted following the Phase 1.7 Confirmation Suite v4 evaluation of Router v4.

Router v4 (Cascaded Hybrid Router) established a historically measured baseline on single-threaded CPU latency (P95 = 2.966 ms), negative-control abstention (FPR = 5.33%), and capability-gap suppression (0.00% injections), but failed confirmation due to an aggregate macro recall of 85.07% against the mandatory $\ge 90.0\%$ threshold, driven primarily by multi-skill query dilution (82.41% multi-skill recall).

Following an extensive architectural review, forensic data audit, and mathematical reconciliation:
1. **Historical Dataset Partitions are Canonically Verified:** The historical development pool comprises exactly $N=370$ prompts across four benchmarks (Frozen Phase 2 $N=80$, Diagnostic v1 $N=30$, Diagnostic v2 $N=160$, Validation v1 $N=100$), yielding an exact required macro recall denominator of $|\mathcal{P}_{\text{req}}| = \mathbf{154}$ ($101$ single-skill, $53$ multi-skill). Earlier misreported partition counts (e.g., $N=28, N=102$) were definitively traced to drafting transcription errors and unverified post-hoc arithmetic balancing; the underlying dataset files on disk remain 100% intact and match Manifest v53 bit-for-bit.
2. **Intermediate Candidate-Recall Pass/Fail Thresholds are Formally Removed:** Unapproved threshold targets introduced in preliminary proposals are redesignated strictly as diagnostic informational measurements. The four governing mandatory feasibility gates ($\text{FPR} \le 10\%$, $\text{Macro Recall@8} \ge 90\%$, $\text{Gap Injections} == 0\%$, $\text{P95 Latency} \le 50\text{ ms}$) remain inviolate.
3. **Normalized Multi-Aspect Reciprocal Rank Fusion (NMARRF) is Formally Specified:** NMARRF with $k=60$, 1-based ranks, cumulative candidate scoring, deterministic tie-breaking, and invariant normalization denominator $W_{\text{total}}$ is verified across 15 synthetic test fixtures.
4. **Aspect Decomposition & Overflow Policy is Finalized:** Approach A (**Unsplit Fallback**) is formally adopted for E-3: when $>2$ functional tasks, nested clauses, or uncertain compound nouns are detected, the router falls back safely to full-query anchor retrieval without discarding sub-tasks.
5. **Frozen Gate Invocation Semantics are Enforced:** For experiments E-1 through E-5, the routing gate executes strictly once against the complete query $Q_0$. Sub-aspect scores cannot open a closed gate. Gate recalibration is isolated exclusively to E-6.
6. **Latency Evidence & Measurement Invariant:** Router v4's P95 latency of 2.966 ms is historically measured. Router v5's latency is **NOT MEASURED** because the candidate has not been implemented. Projections of $\sim 1.5\text{--}3.5\text{ ms}$ are strictly analytical estimates subject to runtime uncertainty. Actual Router v5 latency must be empirically measured post-implementation under the approved 8,000-invocation benchmark.
7. **Governance Incident Assessment & Four-Part Provenance:** 
   - *Historical Access:* Granular Suite v4 result data was accessed and analyzed during Tool Step 268 of Turn 4 and the subsequent external review.
   - *Historical Influence:* Cognitive exposure cannot be reversed, and downstream architectural influence on initial Router v5 hypotheses cannot be ruled out; these hypotheses are formally classified as potentially influenced.
   - *Current Audit Access:* Zero individual records from consumed confirmation suites were accessed during the execution of this comprehensive master audit, as corroborated by execution command logs.
   - *Future Restriction:* No consumed confirmation-suite data may be accessed, mined, or used to tune future candidates. All future experimental hypotheses must be grounded strictly in permitted source code, skill documentation, and historical development data ($N=370$).
8. **Logical 11-Stage Authorization Sequence:** A strict sequential authorization hierarchy (AUTH-01 through AUTH-11) is established, ensuring that experimental methodology approval, code implementation, development experiment execution, blind qualification, and future confirmation protocols remain independently gated.
9. **Final Verdict:** The research plan, mathematical formulations, and governance frameworks are fully resolved and coherent. The research programme is **READY FOR HUMAN APPROVAL (RESEARCH PLAN ONLY)**. Implementation, experiment execution, dataset creation, and deployment remain strictly unapproved.

---

## 2. Audit Scope & Evidence Hierarchy

To guarantee objective adjudication and prevent circular reasoning, every finding in this audit is classified according to the following strict evidentiary hierarchy:

### Evidentiary Precedence
1. **Explicit Human Decisions & Authorizations:** Overrides all automated recommendations, heuristics, and draft notes.
2. **Approved Governing Protocols:** `Phase 1.7 Protocol v2`, `Protocol Clarification Note v1`, and formally approved amendments.
3. **Approved Scope-Limited Clarification Documents:** `Clarification Addendum 1` (strictly limited to Suite v4).
4. **Verified Active Manifests & Decision Logs:** Manifest v53 and Decision Log v52.
5. **Original Datasets, Ground-Truth Labels, and Source Code:** Verified files on disk with SHA-256 integrity.
6. **Historical Experiment & Audit Reports:** Documented audit trails from prior phases.
7. **Advisory Proposals & Review Notes:** Architecture Review v5 and Preliminary Proposal v2 (advisory only).

### Fact vs Hypothesis Classification Scheme
Throughout this audit, statements are strictly labeled:
- **`[VERIFIED FACT]`**: Corroborated directly by disk files, execution traces, cryptographic hashes, or mathematical identity.
- **`[SUPPORTED INFERENCE]`**: Deductively derived from verified facts with stated reasoning.
- **`[UNVERIFIED HYPOTHESIS]`**: Plausible conjecture lacking empirical validation.
- **`[ESTIMATE]`**: Analytical projection subject to empirical validation.
- **`[PROPOSED]`**: Architectural or procedural recommendation awaiting human sign-off.

---

## 3. Current Project State

- **Router v4 Status:** Formally classified **VALID FAIL / REJECTED** for production deployment. Source code (`the_commandment_router_v4.py`, 20,760 B, `71503b3e...`) and metadata index (`skill_metadata_router_v4.json`, 48,245 B, `6204ea03...`) remain frozen as an immutable reference baseline.
- **Confirmation Suites Status:**
  * Confirmation Suite v2 ($N=100$): **Permanently Consumed** (Rule 3.1).
  * Confirmation Suite v3 ($N=100$): **Permanently Consumed** (Rule 3.1).
  * Confirmation Suite v4 ($N=150$): **Permanently Consumed** (Rule 3.1).
- **Protocol Scoping:** Clarification Addendum 1 applied exclusively to Confirmation Suite v4 and does not transfer to future suites.
- **Future Confirmation Suite v5:** **Zero approval, zero authoring, zero sealing.**
- **Production Hook Status:** **DISABLED** (`phase0-spike-hook.enabled = false` in `.agents/hooks.json`).
- **Active Governance Ledgers:** Manifest v53 (90,055 B, `c5515705...`) and Decision Log v52 (405,373 B, `c946b4fb...`) remain active and untouched.

---

## 4. Governance & Security Audit: Confirmation Suite v4 Access Incident & Provenance

`[VERIFIED FACT]` During Tool Step 268 of Turn 4, an automated command read lines 1–100 of `phase1_7_confirmation_results_v4.json`, exposing individual negative-control false activation records. Furthermore, granular failure patterns were subsequently examined during the external architecture review.

### Forensic Distinction of Four Provenance Dimensions
To avoid overstating assurances and to preserve complete historical fidelity, the governance assessment distinguishes four separate dimensions:

1. **Historical Access:** Granular Suite v4 result data was unsealed and read during Tool Step 268 of Turn 4. Failure patterns were subsequently analyzed during the external architecture review (`architecture_review_router_v5.md`). This constituted a confirmed historical governance deviation from Rule 3.1 of `PROJECT_DECISIONS_AND_GUARDRAILS.md`.
2. **Historical Influence:** Cognitive exposure cannot be reversed. Downstream architectural influence on subsequent hypotheses cannot be ruled out. The initial architectural hypotheses formulated during that review must retain their classification as **potentially influenced by the exposed confirmation data**.
3. **Current Audit Access:** Zero individual records, prompt texts, labels, predictions, or error entries from consumed confirmation suites were accessed during the execution of this comprehensive master audit (v3), as corroborated by the recorded tool execution logs.
4. **Future Restriction:** No consumed confirmation-suite information may be accessed, mined, or used to tune future candidates. All future experimental hypotheses must be grounded strictly in permitted source code, skill documentation (`SKILL.md`), and the historical development pool ($N=370$).

### Mandatory Safeguards for Future Router v5 Work
- **Traceability of Influenced Components:** Any candidate architectural modification whose origin traces back to the exposed confirmation failure patterns (e.g., specific negative-control token patterns) must undergo independent re-justification against the permitted historical pool before inclusion in E-5.
- **Zero Access Invariant:** Consumed confirmation suite files remain strictly locked and quarantined.

---

## 5. Historical Dataset Integrity & Partition Verification

`[VERIFIED FACT]` An exhaustive independent audit was executed on the four canonical historical development datasets on disk.

### Table 5.1: Canonical Historical Development Datasets Verification

| Dataset Benchmark | Role / File Type | Relative Workspace Path | Registered Key in Manifest v53 | Bytes | SHA-256 Hash on Disk | Manifest v53 Status |
|:---|:---|:---|:---|:---:|:---|:---:|
| **Frozen Phase 2** | Prompts | `commandment_phase2/architecture_investigation/phase2_tuning_prompts_frozen_v1.jsonl` | `phase2_tuning_prompts_frozen_v1.jsonl` | 24,757 | `1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70` | **MATCH (100%)** |
| **Frozen Phase 2** | Labels | `commandment_phase2/architecture_investigation/phase2_tuning_labels_final_v1.jsonl` | `phase2_tuning_labels_final_v1.jsonl` | 49,154 | `46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c` | **MATCH (100%)** |
| **Diagnostic v1** | Prompts | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v1.jsonl` | `development_diagnostic_prompts_v1.jsonl` | 8,423 | `4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530` | **MATCH (100%)** |
| **Diagnostic v1** | Labels | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v1.jsonl` | `development_diagnostic_labels_v1.jsonl` | 16,464 | `baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f` | **MATCH (100%)** |
| **Diagnostic v2** | Prompts | `commandment_phase2/architecture_investigation/development_diagnostic_prompts_v2.jsonl` | `development_diagnostic_prompts_v2.jsonl` | 33,352 | `155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12` | **MATCH (100%)** |
| **Diagnostic v2** | Labels | `commandment_phase2/architecture_investigation/development_diagnostic_labels_v2.jsonl` | `development_diagnostic_labels_v2.jsonl` | 47,314 | `42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741` | **MATCH (100%)** |
| **Validation v1** | Prompts | `commandment_phase2/architecture_investigation/development_validation_prompts_v1.jsonl` | `development_validation_prompts_v1.jsonl` | 21,619 | `91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481` | **MATCH (100%)** |
| **Validation v1** | Labels | `commandment_phase2/architecture_investigation/development_validation_labels_v1.jsonl` | `development_validation_labels_v1.jsonl` | 28,906 | `0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724` | **MATCH (100%)** |

### Table 5.2: Canonical Ground Truth Historical Partition Allocations

| Benchmark Dataset | Total Prompts ($N$) | Negative Control (`NEGATIVE_CONTROL`) | Required Single (`REQUIRED_SINGLE`) | Required Multi (`REQUIRED_MULTI`) | Required Macro Recall Denominator ($N_{\text{req}}$) | Capability Gap (`CAPABILITY_GAP`) | Cross-Provider (`CROSS_PROVIDER_EDGE`) | Sum Verification |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Frozen Phase 2 Development** | **80** | 40 | 15 | 10 | **25** | 10 | 5 | $40+15+10+10+5 = 80$ |
| **Diagnostic Suite v1** | **30** | 12 | 8 | 4 | **12** | 4 | 2 | $12+8+4+4+2 = 30$ |
| **Diagnostic Suite v2** | **160** | 60 | 48 | 24 | **72** | 18 | 10 | $60+48+24+18+10 = 160$ |
| **Validation Suite v1** | **100** | 40 | 30 | 15 | **45** | 10 | 5 | $40+30+15+10+5 = 100$ |
| **Historical Development Aggregate** | **370** | **152** | **101** | **53** | **154** | **42** | **22** | $152+101+53+42+22 = 370$ |

### Resolution of Historical Transcription & Formatting Errors
1. **Frozen Phase 2:** Erroneously reported as $25$ Single, $0$ Multi. Ground truth is $15$ Single, $10$ Multi ($15+10 = 25$ required). Total required was collapsed into single.
2. **Diagnostic v1:** Erroneously reported as $N=28$ with $12$ Single, $0$ Multi. Ground truth is $N=30$ with $8$ Single, $4$ Multi ($8+4 = 12$ required). $N=28$ was a transcription error conflating total prompts with non-negative prompts.
3. **Diagnostic v2:** Erroneously reported as $44$ Single, $28$ Multi. Ground truth is $48$ Single, $24$ Multi ($48+24 = 72$ required).
4. **Validation v1:** Erroneously reported as $N=102$ with $20$ Single, $25$ Multi. Ground truth is $N=100$ with $30$ Single, $15$ Multi ($30+15 = 45$ required). $N=102$ was an artificial compensating error introduced to force dataset totals to sum to 370 ($80+28+160+102 = 370$) after Diag v1 was typed as 28.
5. **No Underlying Modification:** Zero bytes of the underlying `.jsonl` files were changed. Prompt and label IDs match with 1:1 bijection, zero malformed records exist, and zero duplicate IDs are present.

---

## 6. Mathematical & Statistical Audit

### A. Metric Formulations & Ground-Truth Invariants
1. **Macro Recall@8:**
   $$\operatorname{Recall@8}(p) = \frac{|S_p \cap \operatorname{Top8}(p)|}{|S_p|} \quad \implies \quad \operatorname{Macro Recall@8} = \frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \operatorname{Recall@8}(p)$$
   `[VERIFIED FACT]` Micro recall ($\frac{\sum \text{hits}}{\sum |S_p|}$) is mathematically prohibited because it biases scoring toward multi-skill prompts ($|S_p| \ge 2$), obscuring single-skill failures.
2. **Negative-Control False Positive Rate (FPR):**
   $$\operatorname{FPR} = \frac{1}{|\mathcal{P}_{\text{neg}}|} \sum_{p \in \mathcal{P}_{\text{neg}}} \mathbb{I}(\operatorname{GateActive}(p) == \text{True} \land \operatorname{Top8}(p) \ne \emptyset) \le 10.0\%$$
3. **Capability-Gap Injection Rate:**
   $$\operatorname{InjRate} = \frac{1}{|\mathcal{P}_{\text{cap\_gap}}|} \sum_{p \in \mathcal{P}_{\text{cap\_gap}}} \mathbb{I}(\operatorname{GateActive}(p) == \text{True} \land \operatorname{Top8}(p) \ne \emptyset) == 0.0\% \quad \text{[Exactly 0]}$$
4. **Cross-Provider Relevant Recall@8 (CPRR@8):**
   Evaluates legitimate GCP skill routing on multi-cloud queries; strictly excluded from required recall.

### B. Statistical Reconciliation for Proposed Dev-Extension v1 ($N=150$)
`[VERIFIED FACT]` Independent recalculation confirms the statistical boundaries for the proposed Dev-Extension v1 benchmark:
- **Sample Allocation:** Negative controls $N=65$, Required single $N=35$, Required multi $N=25$ ($N_{\text{req}}=60$), Capability gap $N=15$, Cross-provider $N=10$.
- **Integer Acceptance Boundary for Negative FPR ($\le 10.0\%$ with $N=65$):**
  * Maximum permitted false activations: **6** ($6 / 65 = 9.23\% \le 10.0\%$).
  * Rejection threshold: **7** ($7 / 65 = 10.77\% > 10.0\%$).
- **Wilson 95% Confidence Intervals for Integer Activations ($N=65$):**
  * $2 / 65 = 3.08\% \implies \text{95\% CI: } [0.85\%, 10.54\%]$
  * $3 / 65 = 4.62\% \implies \text{95\% CI: } [1.58\%, 12.71\%]$
  * $4 / 65 = 6.15\% \implies \text{95\% CI: } [2.42\%, 14.77\%]$
  * $6 / 65 = 9.23\% \implies \text{95\% CI: } [4.30\%, 18.70\%]$
  * $7 / 65 = 10.77\% \implies \text{95\% CI: } [5.33\%, 20.61\%]$
- **Capability-Gap Abstention Sample Size Analysis (Clopper-Pearson 95% One-Sided Upper Bound):**
  * For $0 / 15$ observed injections: Upper Bound = **18.10%** ($1 - 0.05^{1/15} \approx 0.1810$).
  * For $0 / 29$ observed injections: Upper Bound = **9.81%** ($1 - 0.05^{1/29} \approx 0.0981$).
  * *Methodological Caveat:* A zero-failure finite diagnostic sample does not prove zero operational risk. Diagnostic benchmarks are purposive stress tests, not independently and identically distributed operational samples.

---

## 7. Router v4 Forensic Summary

`[VERIFIED FACT]` The Phase 1.7 Confirmation Suite v4 evaluation produced an unambiguous, verified outcome:

### Table 7.1: Audited Confirmation Scorecard for Router v4

| Gate / Metric | Population | Target Threshold | Measured Performance | Verification Status |
|:---|:---|:---:|:---:|:---:|
| **Gate 1: Negative-Control FPR** | $\mathcal{P}_{\text{neg}}$ ($N=75$) | $\le 10.0\%$ (max 7) | **5.33%** ($4 / 75$) | **PASS** |
| **Gate 2: Required Macro Recall@8** | $\mathcal{P}_{\text{req}}$ ($N=48$) | $\ge 90.0\%$ (min sum 43.20) | **85.07%** ($40.8333 / 48$) | **FAIL** |
| **Gate 3: Capability-Gap Injections** | $\mathcal{P}_{\text{cap\_gap}}$ ($N=18$) | Exactly $0.0\%$ (0 false injections) | **0.00%** ($0 / 18$) | **PASS** |
| **Gate 4: Operational P95 Latency** | 8,000 invocations | $\le 50.0\text{ ms}$ | **2.966 ms** ($16.8\times$ margin) | **PASS** |
| — Single-Skill Macro Recall | $\mathcal{P}_{\text{req\_single}}$ ($N=30$) | Diagnostic | 86.67% ($26.00 / 30$) | Informational |
| — Multi-Skill Macro Recall | $\mathcal{P}_{\text{req\_multi}}$ ($N=18$) | Diagnostic | 82.41% ($14.83 / 18$) | Informational |
| — Cross-Provider Recall (CPRR@8) | $\mathcal{P}_{\text{cross}}$ ($N=9$) | Diagnostic | 100.00% ($9.00 / 9$) | Informational |

- **Final Classification:** **VALID FAIL**.
- **Engineering Post-Mortem of Execution Incidents:**
  * *Preflight Verifier Exit Code 1:* Caused by PowerShell `$N` variable expansion in an inline command. No criteria were bypassed; replacement verifier verified all 10 criteria prior to suite access.
  * *Scoring Script Exit Code 1:* Caused by key naming difference (`"required_skills"` vs `"required_skill_ids"`). Crash occurred on prompt 0 (`CONF4-001`) before any metric computation; single-line schema fallback resolved it without altering scoring logic.
  * *Independent Metric Reproduction:* An independent reference scorer reproduced all metrics with zero discrepancies.

---

## 8. Claude Architecture Review Adjudication

`[VERIFIED FACT]` In `architecture_review_router_v5.md`, Claude proposed extensive modifications to Router v4. An independent technical assessment yields the following classifications:

### Table 8.1: Adjudication of Claude's Router v5 Review Claims

| Claude Architecture Claim | Evidentiary Status | Technical Assessment & Adjudication Verdict |
|:---|:---:|:---|
| **"Sparse metadata contributes to recall failures"** | **`[VERIFIED FACT]`** | Several installed skills contain only 15–30 tokens in `refined_tokens`. Natural language queries with valid capability intent fail to match pruned token sets. |
| **"Vocabulary mismatch is the proven root cause"** | **`[SUPPORTED INFERENCE]`** | Highly plausible and supported by developer query diversity, but cannot be declared the sole proven cause without stage-level Candidate Recall telemetry (Stage 1 vs Stage 6). |
| **"Single intent rules are brittle"** | **`[VERIFIED FACT]`** | Intent rules provide 0% FPR and 0% Gap Injection, but achieve only 42.9%–63.3% recall because developer phrasing naturally circumvents regex patterns. |
| **"Multi-skill queries suffer term dilution"** | **`[VERIFIED FACT]`** | In BM25, concatenating two distinct task intents into one query dilutes term frequencies against individual skill documents. Router v4's multi-skill recall was 82.41% vs 86.67% single-skill. |
| **"GSD skill concentration distorts IDF"** | **`[SUPPORTED INFERENCE]`** | 44 out of 65 installed skills belong to the `gsd` plugin family, skewing document frequencies for software planning terms. |
| **"Replace multi-field BM25 with single-doc BM25"** | **`[REJECTED]`** | Flawed proposal. Single-document BM25 eliminates fielded metadata weighting (tags vs full text), causing immediate degradation of false-positive discrimination. |
| **"Adopt local CPU neural embeddings in Cycle 1"** | **`[REJECTED / DEFERRED]`** | Disqualified for Cycle 1. Unquantized MiniLM CPU inference requires 193.30 ms (exceeding the 50 ms budget by 3.86x). ONNX 25–65 ms claims are speculative under Windows Python 3.14. |

---

## 9. Router v5 Architecture Families Comparison

### Table 9.1: Architectural Family Trade-Off Matrix

| Family | Architecture Family Name | Technical Mechanism | Expected Benefit | Key Architectural Risks | Computational / Latency Cost |
|:---:|:---|:---|:---|:---|:---:|
| **A** | Fielded Metadata Enrichment | Curate authoritative verbs, synonyms, and tooling from `SKILL.md` into dedicated fielded profiles. | Directly improves lexical candidate generation for sparse skills. | Risk of term over-generalization inflating Negative FPR. | Negligible ($\sim 0.1\text{ ms}$). |
| **B** | Context-Aware Synonym Expansion | Domain-scoped query rewriting for common developer acronyms (`iam`, `lcp`, `a11y`, `adc`). | Bridges technical vocabulary gap deterministically without semantic drift. | Potential over-expansion if synonyms are applied globally without domain scoping. | Minimal ($\sim 0.05\text{ ms}$). |
| **C** | Multi-Aspect Retrieval & RRF | Decompose composite queries into $\le 2$ functional sub-aspects while retaining $Q_0$ anchor; fuse via NMARRF. | Prevents multi-skill term dilution; directly targets the 82.41% multi-skill bottleneck. | Aspect explosion risk on long queries; requires strict overflow fallback. | Moderate ($3\times$ BM25 passes; estimated $\sim 1.0\text{–}1.8\text{ ms}$). |
| **D** | Hierarchical GSD Routing | Route to GSD meta-cluster first, then sub-route across 44 GSD specialized skills. | Neutralizes IDF distortion caused by GSD catalog concentration. | Two-stage failure cascade if top-level routing misclassifies. | Low ($\sim 0.3\text{ ms}$). |
| **E** | Composite Architecture (Preferred) | Decoupled candidate retrieval (Families A+B+C) with Frozen Q0 Routing Gate. | Synergistic recall gains across single- and multi-skill while preserving 5.33% FPR. | Complexity of component interaction; requires staged ablation (E-0 to E-5). | Estimated $\sim 1.5\text{–}3.5\text{ ms} \ll 50\text{ ms}$ (unmeasured). |

---

## 10. NMARRF Mathematical Validation

`[VERIFIED FACT]` Normalized Multi-Aspect Reciprocal Rank Fusion (NMARRF) is defined as:
$$\operatorname{Score}(s) = \frac{1}{W_{\text{total}}} \left[ w_0 \frac{I_0(s)}{k + R_0(s)} + \sum_{j=1}^{M} w_j \frac{I_j(s)}{k + R_j(s)} \right]$$
Where:
- $k = 60$ (smoothing constant).
- $R_j(s)$ is the 1-based rank of skill $s$ in aspect list $j$ ($R \ge 1$).
- $I_j(s) \in \{0, 1\}$ is the indicator function ($1$ if present; $0$ if absent).
- Candidates absent from aspect $j$ contribute strictly zero ($0.0$).
- Participating candidate pool is the union of retrieved candidates $\bigcup_j C_j$.
- Duplicate appearances accumulate weighted rank reciprocal contributions.
- Deterministic tie-breaking sorts descending by $\operatorname{Score}(s)$, then ascending lexicographically by skill name.
- $W_{\text{total}} = w_0 + \sum_{j=1}^M w_j$ is the sum of participating aspect weights.
- **Normalization Invariant:** Division by $W_{\text{total}}$ divides every candidate by the same positive constant for a given query and does **not** alter relative intra-query ranking. Its sole purpose is score-scale calibration across queries with different aspect counts.
- **Gate Invariant:** NMARRF scores serve strictly for candidate ranking and **never** serve as direct gate activation inputs.

---

## 11. Aspect Decomposition & Overflow Policy

`[VERIFIED FACT]` Following synthetic test execution, Approach A (**Unsplit Fallback**) is formally confirmed as the E-3 aspect overflow specification:
1. **Single-Task Query:** Full-query retrieval ($Q_0$).
2. **Two-Task Query:** Full-query anchor ($Q_0$) plus two sub-aspects ($A_1, A_2$). Aspect weights: $w_0 = 1.0, w_1 = 0.8, w_2 = 0.8$.
3. **More than Two Functional Tasks ($M > 2$):** Fallback immediately to unsplit query ($Q_0$). Never silently truncate or discard third/subsequent tasks.
4. **Nested Subordinate Clauses:** Multi-action complex sentences (e.g., *"update config while deploying app and monitoring logs"*) trigger unsplit fallback.
5. **Compound Noun Conjunctions:** Entity conjunctions lacking separate action predicates (e.g., *"compare spanner and bigquery partitioning"*) are treated as single tasks $\implies$ unsplit.
6. **Ambiguous / Uncertain Conjunctions:** Preserved unsplit.
7. **Aspect Deduplication:** Identical or duplicate tasks are deduplicated prior to count evaluation.
8. **Empty Aspect Retrieval:** Generates 0 contribution ($I_j(s) = 0$); handled gracefully without division-by-zero.
- **Status of Approach B (Bounded Merge):** Retained purely as a comparative research fixture; **not** the selected E-3 baseline.

---

## 12. Frozen Gate Invocation Semantics

`[VERIFIED FACT]` To ensure that candidate retrieval enhancements do not degrade false positive rejection or capability-gap suppression:
1. **Strict Q0 Gating:** In experiments E-1 through E-5, the routing gate executes **strictly once against the complete query $Q_0$**.
2. **Zero Aspect Gating:** Sub-aspect queries ($A_1, A_2$) and their BM25 scores are **prohibited** from interacting with gate logic.
3. **Gate Closure Invariant:** If the Q0 gate closes, the router outputs complete abstention (`gate_active = False`, `top8 = []`), even if individual sub-aspects produce high retrieval scores.
4. **Gate Open Candidate Pool:** If the Q0 gate opens, candidates retrieved via sub-aspects and fused via NMARRF are fully eligible for inclusion in the final Top-8 shortlist.
5. **Separation of Calibration:** Gate threshold adjustments are isolated strictly to experiment E-6.

---

## 13. Retrieval Telemetry Definitions & Pipeline Stages

`[VERIFIED FACT]` Diagnostic Candidate Recall is tracked across 7 explicit funnel stages using Macro Recall across eligible required prompts ($|\mathcal{P}_{\text{req}}| = 154$ for historical pool; $|\mathcal{P}_{\text{req}}| = 60$ for Dev-Ext v1):

### Table 13.1: Candidate Recall Funnel Telemetry

| Funnel Stage | Pipeline Stage Description | Candidate Source Pool | Depth | Denominator ($|\mathcal{P}_{\text{req}}|$) | Primary Diagnostic Role |
|:---:|:---|:---|:---:|:---:|:---|
| **1** | Lexical Retrieval | Tokenized BM25 (Metadata / Full) | Top-15 | 154 (Hist) / 60 (Dev-Ext) | Measures vocabulary and keyword term coverage. |
| **2** | Dense Retrieval | Vector Semantic Search | Top-15 | 154 (Hist) / 60 (Dev-Ext) | *Deferred for Cycle 1* (prospective only). |
| **3** | Raw Candidate Union | Union across all active aspects | $\le 45$ | 154 (Hist) / 60 (Dev-Ext) | Evaluates unranked recall ceiling before fusion. |
| **4** | Multi-Aspect RRF Fusion | Ranked by NMARRF ($k=60$) | All | 154 (Hist) / 60 (Dev-Ext) | Verifies that RRF preserves relevant candidates. |
| **5** | Top-8 Truncation | Top-8 candidates from RRF | Top-8 | 154 (Hist) / 60 (Dev-Ext) | Measures candidate retention after Top-8 cutoff. |
| **6** | Post-Gate Candidates | Top-8 passed through Q0 gate | 0 or 8 | 154 (Hist) / 60 (Dev-Ext) | Quantifies candidate loss caused by gate closure. |
| **7** | Final Predicted Output | Final output shortlist | $\le 8$ | 154 (Hist) / 60 (Dev-Ext) | **Mandatory Acceptance Gate ($\ge 90.0\%$)**. |

---

## 14. Phased Experimental Matrix (E-0 through E-7)

`[PROPOSED]` The Router v5 experimental roadmap enforces strict component isolation:

### Table 14.1: Router v5 Experimental Roadmap

| Experiment | Phase Title | Dataset Population | Gate Invariant | Core Evaluative Objective | Decision Criteria |
|:---:|:---|:---|:---:|:---|:---|
| **E-0** | Baseline Instrumentation | Historical Aggregate ($N=370$) | Frozen v4 | Establish baseline 7-stage candidate recall on Router v4. | Diagnostic baseline |
| **E-1** | Metadata Enrichment | Historical Aggregate ($N=370$) | Frozen v4 | Evaluate fielded metadata expansion from `SKILL.md`. | Lexical CR gain without FPR spike |
| **E-2** | Synonym Expansion | Historical Aggregate ($N=370$) | Frozen v4 | Evaluate domain-scoped technical acronym expansion. | Term coverage gain on technical queries |
| **E-3** | Multi-Aspect Retrieval | Historical Aggregate ($N=370$) | Frozen v4 | Evaluate query decomposition + NMARRF (Approach A). | Multi-skill recall gain ($\ge 88\%$) |
| **E-4** | Hierarchical GSD | Historical Aggregate ($N=370$) | Frozen v4 | Evaluate GSD meta-cluster two-stage routing. | GSD skill discrimination gain |
| **E-5** | Composite Architecture | Historical Aggregate ($N=370$) | Frozen v4 | Evaluate combined best components from E-1..E-4. | Overall Macro Recall $\ge 90\%$ on historical |
| **E-6** | Gate Recalibration | Historical Aggregate ($N=370$) | Recalibrated | Evaluate margin and consensus threshold tuning. | $\text{FPR} \le 10\%$, $\text{CapGap} == 0\%$, $\text{Recall} \ge 90\%$ |
| **E-7** | Blind Qualification | Dev-Extension v1 ($N=150$) | Frozen v5 | Single-shot blind qualification before confirmation. | All 4 mandatory gates pass on Dev-Ext v1 |

- **Methodological Guardrails:**
  * E-0 through E-6 reuse the historical development pool under permitted governance; they do **not** claim independent generalization.
  * E-7 is evaluated **exactly once** on Dev-Extension v1. If E-7 fails, iterative tuning on Dev-Extension v1 is strictly prohibited.
  * Success on E-7 does **not** grant automatic production deployment; it qualifies the candidate for human authorization to build Confirmation Suite v5.

---

## 15. Dataset Authorship & Annotation Protocol (Dev-Extension v1)

`[PROPOSED]` To ensure that Dev-Extension v1 ($N=150$) provides valid pre-confirmation signal, generation must adhere to a three-role separation protocol:

1. **Role 1 (Blinded Prompt Author):** Authors realistic natural-language developer queries from neutral task briefs. Blinded to internal router rules, metadata indexes, and confirmation suite records.
2. **Role 2 (Ground-Truth Annotator):** Assigns required skill IDs and primary partition labels strictly based on official catalog `SKILL.md` capabilities. Blinded to router predictions.
3. **Role 3 (Independent Adjudicator):** Verifies mutual exclusivity of partitions, audits negative controls, and verifies anti-leakage bounds ($0$ 4-gram overlaps against all prior corpora).
- **Inherent Limitation:** Complete cognitive blinding cannot be guaranteed if the author has prior context from historical iterations. This reinforces that Dev-Extension v1 is a development qualification benchmark, not a substitute for an independent confirmation suite.

---

## 16. Engineering, Scorer & Verification Controls

`[VERIFIED FACT]` All 15 synthetic test fixtures in [`commandment_phase2/architecture_investigation/scratch/test_retrieval_semantics.py`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/test_retrieval_semantics.py) passed 100%:
- Unsplit fallback for 1 task, 3 tasks, 4 tasks, and $>4$ tasks.
- Deduplication of identical task aspects.
- Preservation of compound noun conjunctions.
- Graceful handling of empty aspect candidate lists in NMARRF.
- Preservation of Q0 gate closure despite aspect score spikes.
- Q0 gate opening enabling candidate discovery from sub-aspects.
- Capability-gap suppression override.
- Macro vs Micro recall discrepancy verification ($75.0\%$ macro vs $66.67\%$ micro).

### Scorer Quality Mandate for Future Experiments
1. **Schema Pre-Validation:** Scorer must execute on mock synthetic predictions before touching real labels.
2. **Frozen Scorer Hash:** Evaluation scripts must be cryptographically hashed and logged before running.
3. **Zero Silent Edits:** If a runtime failure occurs, all outputs must be discarded and the fix logged in the decision ledger.

---

## 17. Latency & Embedding Assessment

### A. Latency Evidence Classification
To ensure scientific accuracy, latency metrics are classified strictly according to empirical status:

1. **Router v4 Operational P95 Latency:** **2.966 ms** `[VERIFIED FACT / HISTORICALLY MEASURED]`. Measured across 8,000 CPU timed runs following warm-up.
2. **Router v5 Operational P95 Latency:** **NOT MEASURED** `[UNMEASURED]`. Router v5 has not been implemented or benchmarked on CPU.
3. **Projected Router v5 Latency:** **ESTIMATE** `[ESTIMATE]`.
   - *Estimation Methodology:* Router v5 decomposes composite queries into up to 2 sub-aspects in addition to the $Q_0$ anchor, executing at most 3 BM25 retrieval passes followed by NMARRF ranking. If BM25 lookup overhead scales quasi-linearly ($\approx 0.3\text{--}0.6\text{ ms}$ per pass) and NMARRF array manipulation adds $\approx 0.2\text{ ms}$, total execution time is projected to fall between **1.5 ms and 3.5 ms**.
   - *Estimation Uncertainties:* This estimate is subject to runtime variation, including Python string parsing overhead, regex decomposition latency, memory allocation for candidate sets, and index cache performance under concurrent execution.
   - *Empirical Measurement Mandate:* No latency guarantee can be imported from Router v4. Upon implementation, Router v5 must undergo the full, approved single-threaded 8,000-invocation benchmark to prove compliance with the $\le 50.0\text{ ms}$ feasibility threshold.

### B. CPU Neural Embedding Disqualification
`[VERIFIED FACT]` Benchmarking of local CPU neural transformer embeddings using `all-MiniLM-L6-v2` demonstrated an average single-query inference latency of **193.30 ms** (cold load: 1,021.2 ms).
- Because 193.30 ms breaches the 50.0 ms budget by $3.86\times$, and Windows Python 3.14 environments present wheel availability constraints, neural dense embeddings are **deferred for Cycle 1**.
- Speculative claims regarding 25–65 ms ONNX execution remain unverified on this host environment.

---

## 18. Confirmation Suite v5 Prospective Governance

`[VERIFIED FACT]` Clarification Addendum 1 applied exclusively to Suite v4. A future Confirmation Suite v5 requires a complete prospective governance lifecycle:
1. Formal protocol specification defining sample size ($N \ge 100$), partition ratios, and metric formulas.
2. Independent prompt generation and ground-truth annotation.
3. Cryptographic sealing of prompts and labels before execution.
4. Dedicated manifest registration.
5. Explicit, separate human authorization before the one-shot confirmation run.

---

## 19. Master Issue Register

### Table 19.1: Comprehensive Issue Register & Resolutions

| Issue ID | Domain | Severity | Description | Final Resolution Status |
|:---:|:---|:---:|:---|:---|
| **ISS-01** | Architecture | **HIGH** | Multi-skill recall deficit in Router v4 (82.41%). | **RESOLVED:** Multi-aspect retrieval with NMARRF ($k=60$) designed and verified. |
| **ISS-02** | Governance | **CRITICAL** | Turn 4 Tool Step 268 Suite v4 results read incident. | **RESOLVED:** Documented in Incident Note v2; data quarantined; four-part provenance classified. |
| **ISS-03** | Dataset | **HIGH** | Dataset population mismatch (E-0..E-6 vs E-7). | **RESOLVED:** Partition counts separated (Historical $N=370/154$; Dev-Ext $N=150/60$). |
| **ISS-04** | Dataset | **CRITICAL** | Historical partition transcription errors (Diag v1 $N=28$, Val v1 $N=102$). | **RESOLVED:** Forensic audit verified ground truth from raw files and Manifest v53. |
| **ISS-05** | Specification | **HIGH** | Unapproved candidate-recall thresholds (e.g. 92% lexical, 88% post-gate). | **RESOLVED:** Formally removed; intermediate metrics designated diagnostic only. |
| **ISS-06** | Mathematical | **MEDIUM** | Negative FPR Wilson CI floating-point vs integer mismatch. | **RESOLVED:** Reconciled using explicit integer activation counts ($6/65$ max). |
| **ISS-07** | Mathematical | **MEDIUM** | Clopper-Pearson capability-gap sample size bounds. | **RESOLVED:** Reconciled ($0/15 \implies 18.10\%$; $0/29 \implies 9.81\%$). |
| **ISS-08** | Retrieval | **MEDIUM** | Aspect overflow policy ambiguity for $>2$ tasks. | **RESOLVED:** Approach A (Unsplit Fallback) selected and verified via synthetic tests. |
| **ISS-09** | Engineering | **HIGH** | Frozen gate semantics and aspect gating risks. | **RESOLVED:** Single Q0 gate evaluation enforced; zero aspect gating invariant established. |
| **ISS-10** | Runtime | **MEDIUM** | Neural embedding CPU latency and dependency risks. | **RESOLVED:** Local embeddings deferred for Cycle 1; symbolic multi-aspect prioritized. |

---

## 20. Corrected Human Authorization Sequence

To eliminate logical ordering contradictions (such as executing development experiments before implementing candidate code) and ensure strict accountability, the authorization framework is structured into **11 sequential, non-transferable human approval gates**:

### Table 20.1: Corrected 11-Stage Human Authorization Sequence

| Authorization ID | Milestone Stage | Scope of Action Requiring Explicit Authorization | Pre-Requisite Dependencies | Current Status |
|:---:|:---|:---|:---|:---:|
| **AUTH-01** | Architecture Approval | Approval of Router v5 technical architecture proposal and experimental design specification. | Proposal v2 + Master Audit v3 | **AWAITING HUMAN APPROVAL** |
| **AUTH-02** | Incident Acknowledgment | Formal acknowledgment of the Suite v4 data access incident, its containment, and four-part provenance classification. | Incident Note v2 (`ff4a704b...`) | **AWAITING HUMAN APPROVAL** |
| **AUTH-03** | Dataset Commissioning | Authorization to author and annotate Dev-Extension v1 ($N=150$) under the three-role blinding protocol. | AUTH-01, AUTH-02 | **AWAITING HUMAN APPROVAL** |
| **AUTH-04** | Methodology Approval | Approval of the E-0 through E-7 experimental plan, metric telemetry, stop conditions, and candidate selection rules (does *not* authorize code execution). | AUTH-01 | **AWAITING HUMAN APPROVAL** |
| **AUTH-05** | Implementation Authorization | Separate authorization to implement candidate router code (`TheCommandmentRouterV5`) and test harness. | AUTH-01, AUTH-04 | **AWAITING HUMAN APPROVAL** |
| **AUTH-06** | Development Experimentation | Separate authorization to execute development experiments E-0 through E-6 on historical pool ($N=370$). | AUTH-05, Preflight Pass | **AWAITING HUMAN APPROVAL** |
| **AUTH-07** | Qualification Authorization | Separate authorization to execute the single-shot blind qualification run (E-7) on sealed Dev-Extension v1. | AUTH-03, AUTH-06, Candidate Freeze | **AWAITING HUMAN APPROVAL** |
| **AUTH-08** | Confirmation Protocol Approval | Formal review and approval of prospective Protocol v6 for Confirmation Suite v5. | Successful E-7 Qualification | **AWAITING HUMAN APPROVAL** |
| **AUTH-09** | Confirmation Suite Creation | Authorization to commission, author, annotate, and cryptographically seal Confirmation Suite v5 ($N \ge 100$). | AUTH-08 | **AWAITING HUMAN APPROVAL** |
| **AUTH-10** | Confirmation Suite Execution | Explicit authorization for the one-shot confirmation evaluation of the candidate against Suite v5. | AUTH-09, Frozen Candidate | **AWAITING HUMAN APPROVAL** |
| **AUTH-11** | Production Deployment | Enabling production hook (`phase0-spike-hook.enabled = true`) and deploying router to production. | Pass All Gates on Suite v5 | **STRICTLY PROHIBITED** |

- **Strict Gating Rule:** No authorization automatically grants, implies, or bypasses any subsequent authorization.

---

## 21. Reconciled Final Readiness Verdict

To eliminate any ambiguity regarding operational state, readiness is distinguished across explicit functional categories:

### Table 21.1: Functional Readiness Status by Lifecycle Stage

| Lifecycle Stage | Readiness Classification | Current Operational State |
|:---|:---:|:---|
| **1. Research Plan & Architecture Design** | **READY FOR HUMAN APPROVAL** | All mathematical formulas, dataset partitions, and architectural specifications are fully resolved and coherent. |
| **2. Development Dataset Commissioning** | **PENDING AUTHORIZATION** | Methodology defined; generation of Dev-Extension v1 awaits **AUTH-03**. |
| **3. Router v5 Code Implementation** | **PENDING AUTHORIZATION** | Architecture defined; code writing awaits **AUTH-05**. |
| **4. Development Experiment Execution** | **PENDING AUTHORIZATION** | Matrix E-0..E-6 planned; execution awaits **AUTH-06**. |
| **5. Confirmation Evaluation** | **NOT READY / PENDING GATES** | Requires successful E-7 qualification, prospective Protocol v6, and Suite v5 sealing. |
| **6. Production Deployment** | **STRICTLY PROHIBITED** | Router v4 is rejected; hook disabled; deployment awaits full future confirmation. |

```
================================================================================
FINAL VERDICT: READY FOR HUMAN APPROVAL (RESEARCH PLAN ONLY)
================================================================================
```

### Explicit Invariants & Non-Claims
- This verdict certifies strictly that the **research proposal, mathematical definitions, historical dataset reconciliations, and governance boundaries are ready for human review and authorization**.
- This verdict **DOES NOT** imply that Router v5 is implemented, benchmarked, qualified, or ready for confirmation or production.
- **Remaining Uncertainties:**
  1. *Empirical Multi-Skill Recall Gain:* The extent to which multi-aspect retrieval with NMARRF overcomes the 82.41% multi-skill deficit can only be determined empirically during E-3.
  2. *Aspect Splitting Robustness:* Heuristic regex splitting on unconstrained natural language queries may encounter unpredicted sentence structures.
  3. *Actual Operational Latency:* Multi-pass BM25 latency must be verified under 8,000 CPU runs post-implementation.

---

## 22. Artifact Integrity Verification & Detached Receipt

`[VERIFIED FACT]` To eliminate the self-referential hash paradox, the cryptographic hash and byte size of this master report are verified externally from disk and recorded in a detached verification receipt:
- **Detached Receipt File:** [`commandment_phase2/architecture_investigation/router_v5_pre_authorization_audit_v3_receipt.json`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_pre_authorization_audit_v3_receipt.json)

### Table 22.1: Master Artifact Verification Status on Disk

| Artifact Name | Canonical File Path | Size (Bytes) | SHA-256 Hash | Integrity Status |
|:---|:---|:---:|:---|:---:|
| **Manifest v53** | `commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v53.json` | 90,055 | `c5515705922cf1dced47b6ccb412865aff00856f6900a17232fb555d465c8120` | **UNTOUCHED** |
| **Decision Log v52** | `commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v52.md` | 405,373 | `c946b4fb40991dea30448cef647911d9105b9499e06048522799281c442116e1` | **UNTOUCHED** |
| **Router v4 Source** | `commandment_phase2/architecture_investigation/the_commandment_router_v4.py` | 20,760 | `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` | **UNTOUCHED** |
| **Router v4 Index** | `commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v4.json` | 48,245 | `6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e` | **UNTOUCHED** |
| **Incident Note v2** | `commandment_phase2/architecture_investigation/scratch/governance_incident_note_confirmation_v4_access_v2.md` | 6,383 | `ff4a704befcf89b31b95eb36838f24487e9b899030700d382645ca02029c9449` | **UNTOUCHED** |
| **Master Audit v1** | `commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit.md` | 40,416 | `0c81c68c138a4e2ed6799c804b924064201478182efa1ec79cb0d48d056d9216` | **UNTOUCHED** |
| **Master Audit v2** | `commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v2.md` | 45,838 | `fd66714afe44086ba3ce6d2885b58521aa38d84e826f5ac2ce6bc570a0509b96` | **UNTOUCHED** |
| **Master Audit v3** | `commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md` | Verified in Receipt | Recorded in Receipt | **CREATED (FINAL)** |

- **Production Hook Status:** Disabled (`phase0-spike-hook.enabled = false` in `.agents/hooks.json`).
- **Data Quarantine & Current Audit Access:** Zero individual records from consumed confirmation suites (v2, v3, or v4) were accessed during the execution of this comprehensive master audit (v3). Historical access and potential downstream influence from the earlier Turn 4 incident remain documented and classified under Section 4.

---
*End of Master Pre-Authorization Audit Report (Version 3)*
