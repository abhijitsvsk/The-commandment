# The Commandment — Adjudication of Router v5 Architecture Review and Revised Experimental Design

**Document Version:** 1.0.0  
**Date:** 2026-10-30T08:58:00+05:30  
**Status:** Advisory Architecture & Experimental Specification (Pre-Implementation)  
**Governing Protocols:** Protocol v5, Protocol Amendment 1 Approved, Rule 3.1 (Suite Retirement)  
**Target Candidate:** Router v5 Architecture Investigation  

---

## 1. Claude Review Adjudication

A rigorous review of the advisory proposal `architecture_review_router_v5.md` reveals a combination of valid diagnostic insights, flawed mathematical formulations, and governance oversights.

### 1.1 Valid Insights
1. **Primary Bottleneck Identification:** Claude correctly recognized that the failure of Router v4 on Confirmation Suite v4 was driven by **retrieval recall**, specifically in the multi-skill subgroup (82.41%) and overall Macro Recall@8 (85.07% vs. $\ge 90.0\%$ requirement), while Negative-Control FPR (5.33%), Capability-Gap Injections (0.00%), and Latency (2.966 ms) comfortably met operational gates.
2. **Metadata Sparsity:** Claude correctly identified that the metadata index (`skill_metadata_router_v4.json`) is sparse, averaging only 19 tokens per skill, which creates vulnerability to vocabulary divergence.
3. **Local-First & Dependency Discipline:** Claude appropriately rejected heavy LLM rerankers and external APIs, prioritizing local deterministic execution.

### 1.2 Critical Deficiencies & Inaccuracies
1. **Unsubstantiated "Root Cause" Proclamation:** Claude asserted that "vocabulary mismatch is the primary cause" without stage-level evidence. In a cascaded router with scalar thresholds (`tau_meta=9.0`, `full_consensus_min=12.0`), zero recall can just as easily stem from **gate threshold suppression** or **intent rule non-coverage** as from lexical BM25 emptiness.
2. **Mathematically Defective "Focused BM25" Rescoring:** Claude proposed rescoring candidates against their individual documents to "eliminate IDF dilution." As proven in Section 6 below, evaluating BM25 on a single-document collection sets $IDF \equiv \ln(4/3) \approx 0.2877$ for all matched terms and collapses document length normalization, destroying cross-candidate comparability and reducing BM25 to a crude term match count.
3. **Dataset Governance Contradiction:** Claude recommended holding out `Validation v1 (N=100)` as an "untouched check" for Router v5. In reality, `Validation v1` was already utilized and scored during Router v4 development (achieving 94.81% Macro Recall and 2.5% FPR). It is already contaminated for architecture selection.
4. **Baseless Numerical Projections:** Claude projected arbitrary performance leaps ($+8\text{--}12\%$, $+6\text{--}10\%$, $+10\text{--}14\%$) without empirical calibration or confidence bounds.
5. **Unrealistic Latency Assumptions:** Claude assumed MiniLM CPU inference would require only $5\text{--}10\text{ ms}$, ignoring project empirical measurements from Phase 2 architecture records documenting $25\text{--}65\text{ ms}$ on CPU, as well as Python 3.14 Windows AMD64 wheel incompatibility.

---

## 2. Governance Deviation Assessment

### 2.1 The Inspection Event
During the prior session, tool step 268 executed a direct read of `commandment_phase1/phase1_7_confirmation/phase1_7_confirmation_results_v4.json`, pulling lines 20–85 into active memory. This snippet exposed granular record-level details of Gate 1 negative-control activations (`false_positives_details`), including internal confirmation prompt identifiers and specific candidate shortlists.

### 2.2 Protocol Violation Assessment
Under **Rule 3.1** and **Protocol v5 Section 3.1**, Confirmation Suite v4 is permanently consumed. While aggregate summary metrics (FPR, Macro Recall, Cap Gap, P95) are recorded in the decision log, the individual prompt records, labels, and granular failure traces are strictly quarantined to prevent adaptive overfitting in downstream router designs.

### 2.3 Containment Actions Taken
1. A separate proposed incident report has been authored: [`governance_incident_note_confirmation_v4_access.md`](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/governance_incident_note_confirmation_v4_access.md).
2. **Strict Quarantining:** Zero prompt IDs, individual query texts, or specific prediction outcomes from Confirmation Suite v4 are incorporated into this proposal or any Router v5 designs.
3. **Ledger Invariant:** Active Manifest v53 (`c5515705...`) and Active Decision Log v52 (`c946b4fb...`) remain untouched.

---

## 3. Verified Router v4 Architectural Observations

An audit of `the_commandment_router_v4.py`, `skill_metadata_router_v4.json`, and `profiles.json` reveals the following:

| Architectural Component | Verified Implementation Detail | Empirical Fact |
| :--- | :--- | :--- |
| **Skill Profiles (`profiles.json`)** | 97 total entries, 95 unique skill IDs (2 duplicates: `contextguard`, `retrieving-developer-knowledge`). | Description length: 30 to 1,016 chars.<br>Full profile text: 280 to 34,213 chars. |
| **Token Statistics (Cleaned)** | - Full-Text Engine: min 28, max 2,938, **avg 214 tokens**.<br>- Metadata Engine: min 5, max 122, **avg 19 tokens**.<br>- Name Engine: min 2, max 2, **avg 2 tokens**. | Metadata engine is extremely sparse; full-text engine is heavily skewed by long-form documentation skills (`graphify`, `chrome-extensions`). |
| **BM25 Parameterization** | Standard Okapi BM25 ($k_1=1.2$, $b=0.75$) with standard stopwords removed and length filtering ($\ge 2$ chars). | Identical parameters across all three engines. |
| **Intent Rules** | 18 hardcoded rule groups covering ~20 specific skills. | Firing triggers an immediate bypass score of `effective_score = 15.0` and an additive bonus of `+0.5` in RRF. |
| **RRF Fusion** | Reciprocal Rank Fusion ($k=60$):<br>$\text{Score} = \frac{1.0}{60 + r_m} + \frac{0.8}{60 + r_f} + \frac{1.2}{60 + r_n} + [0.5 \text{ if rule}]$. | Intent rule bonus ($+0.5$) overwhelmingly dominates rank reciprocal scores (where max single rank score is $1.2 / 61 \approx 0.0197$). |
| **Gating Mechanism** | `gate_active = rule_active or meta_active or consensus_active`<br>- `meta_active`: $\text{top\_m\_sc} \ge 9.0$<br>- `consensus_active`: $\text{top1\_m} == \text{top1\_f} \land \text{top\_m\_sc} \ge 6.0 \land \text{top\_f\_sc} \ge 12.0$. | If the gate is closed, the router emits `ABSTAIN` with an empty shortlist (`top8: []`). |
| **GSD Clustered Skills** | 55 out of 95 skills are prefixed with `gsd-*`. Guardrail: if no GSD marker appears in query, all 55 GSD skills are suppressed. | The GSD cluster comprises 57.9% of the catalog, but shares identical procedural vocabulary ("phase", "milestone", "audit", "plan"). |

---

## 4. Failure Hypotheses and Empirical Distinctions

To avoid leaping to unverified conclusions, we must distinguish between what is verified, what is supported by inference, and what remains an unverified hypothesis.

```mermaid
flowchart TD
    Q["User Query"] --> CG["Stage 1: Candidate Generation\n(BM25 Engines & Intent Rules)"]
    CG --> |"Zero candidates or low scores"| H1["Hypothesis 1:\nLexical Mismatch"]
    CG --> |"Candidates generated"| GT["Stage 2: Gating Thresholds\n(tau_meta=9.0, consensus)"]
    GT --> |"Gate Closes (top8=[])"| H2["Hypothesis 2:\nGate Suppression"]
    GT --> |"Gate Opens"| RF["Stage 3: RRF Rank Fusion & Shortlisting"]
    RF --> |"Skill displaced past Rank 8"| H3["Hypothesis 3:\nRank Displacement / Dilution"]
    RF --> |"One skill dominates multi-intent"| H4["Hypothesis 4:\nMulti-Aspect Starvation"]
```

### 4.1 Categorization of Evidence

#### Verified Observations (Directly Measured from Permitted Data)
- Macro Recall@8 on Confirmation Suite v4 was 85.07% (40.8333 / 48 sum).
- Multi-skill recall (82.41%, 14.8333 / 18) was substantially lower than single-skill recall (86.67%, 26 / 30).
- Coverage rate was 87.5% (42 / 48), meaning exactly 6 required queries returned zero relevant skills.
- The metadata index contains only 19 tokens per skill on average.

#### Supported Inferences (Logically Derived from Architecture & Permitted Data)
- If a query produces zero relevant skills in `top8`, it occurred either because the gate closed (`gate_active = False`), or the relevant skill failed to enter the top 8 during RRF.
- For queries that trigger no intent rules, BM25 score must reach $\ge 9.0$ on metadata alone, or achieve dual consensus ($\ge 6.0$ on metadata and $\ge 12.0$ on full-text). If natural phrasing yields metadata score 8.5 and full-text score 11.5, the router abstains and outputs `top8 = []` despite having found the skill at rank 1.
- GSD intent suppression strictly suppresses all 55 GSD skills if marker words are absent, which protects FPR but guarantees zero recall if a user requests a GSD capability using novel phrasing without explicit GSD keywords.

#### Unverified Hypotheses (Requiring Stage-Level Experimental Instrumentation)
- **Hypothesis H-1 (Lexical Mismatch Dominance):** Zero recall is caused primarily by BM25 scoring zero for the target skill.
- **Hypothesis H-2 (Gate Cutoff Dominance):** Zero recall is caused primarily by BM25 retrieving the target skill in the top 3, but the gate closing due to conservative thresholds.
- **Hypothesis H-3 (IDF Multi-Aspect Starvation):** In multi-skill queries, terms from one skill dominate IDF, pushing the second skill beyond rank 8.

### 4.2 Required Instrumentation
To conclusively differentiate H-1, H-2, and H-3 without mining confirmation data, Router v5 development must introduce an **Instrumented Diagnostic Mode** that logs intermediate pipeline states on development corpora:
1. `raw_candidates_m`: Top-10 metadata engine candidates and raw scores.
2. `raw_candidates_f`: Top-10 full-text engine candidates and raw scores.
3. `gate_decision`: Boolean status and exact firing reason.
4. `post_gate_candidates`: Shortlist before truncation.
5. `final_top8`: Truncated shortlist.

---

## 5. Comparison of Five Architecture Families

| Dimension | Family A: Metadata Enrichment | Family B: Context-Aware Synonym Expansion | Family C: Multi-Aspect Retrieval | Family D: Hierarchical GSD Routing | Family E: Combined Architecture (A + C + Gating) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Mechanism** | Expands skill index tokens from 19 to 50–80 via structured capabilities, actions, and aliases. | Expands query tokens using a domain-scoped, phrase-level synonym map at runtime. | Decomposes complex queries into distinct sub-clauses, retrieves per aspect, and merges via RRF. | Splits catalog into GSD and General sub-collections, dynamically routing based on intent classifier. | Enriched metadata + multi-aspect clause splitting + decoupled consensus gating. |
| **Recall Impact** | High on vocabulary gap; directly increases lexical match surface for all engines. | High on known phrasing variants; vulnerable to unmapped synonyms. | Very High on multi-skill queries; prevents single-concept term dominance. | Moderate; cleans IDF distribution for general and GSD skills separately. | **Maximum Potential Gain**; addresses lexical, multi-skill, and gating bottlenecks simultaneously. |
| **Negative FPR Risk** | Low to Moderate; mitigated by strict domain scoping and excluding generic verbs. | Moderate; synonym drift can trigger false activations on negative queries. | Low; aspects are still evaluated against global collection statistics. | Low; isolates GSD false triggers from general queries. | **Low**; gate thresholds remain calibrated; no arbitrary scalar drops. |
| **Capability-Gap Risk** | Negligible; external platforms remain strictly unindexed. | Low; external provider rules run prior to expansion. | Negligible; unmapped capabilities still score zero. | Negligible; external provider guardrail preserved. | **Zero Invariant Preserved**; explicit suppression blocks gap queries. |
| **Latency Impact** | Negligible ($< 0.2\text{ ms}$ increase; index is precomputed). | Negligible ($< 0.1\text{ ms}$; dictionary lookup in memory). | Low ($+ 0.5\text{--}1.0\text{ ms}$; 2 BM25 passes on sub-queries). | Negligible ($< 0.1\text{ ms}$; reduces collection size per query). | **Very Low** ($1.5\text{--}3.5\text{ ms}$ total P95; well within 50 ms budget). |
| **Implementation Complexity** | Low; offline data enrichment of `skill_metadata.json`. | Low to Medium; requires curation of synonym dictionary. | Medium; requires clause parsing, multi-pass retrieval, and deduplication. | Medium; requires two-stage router and fallback coordination. | **Medium**; clean modular stages in pure Python. |
| **Overfitting Risk** | Low; metadata is authored from official skill documentation, not query text. | High if tuned to specific failed queries; Low if derived from general documentation. | Low; syntactic clause decomposition is domain-agnostic. | Low; domain boundary (GSD vs. non-GSD) is structurally distinct. | **Controlled**; components are decoupled and preregistered. |

---

## 6. Mathematical Correction of the "Focused BM25" Proposal

Claude proposed computing a "focused BM25 score" for each candidate by rescoring the query against that candidate's document in isolation. This proposal is mathematically flawed.

### 6.1 Mathematical Proof of Invalidation
Recall the standard Okapi BM25 scoring formula for document $D$ and query $Q$:
$$\text{Score}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{f(t, D) \cdot (k_1 + 1)}{f(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

where the Robertson-Spärck Jones IDF is defined over collection size $N$ and document frequency $n(t)$:
$$\text{IDF}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right)$$

If each candidate document $D_i$ is evaluated as its own isolated collection:
1. **Degeneration of Collection Size:** $N = 1$.
2. **Degeneration of Document Frequency:** For any query term $t$ that appears in $D_i$, $n(t) = 1$.
3. **Collapse of IDF to an Identical Constant:**
   $$\text{IDF}_{\text{focused}}(t) = \ln\left(1 + \frac{1 - 1 + 0.5}{1 + 0.5}\right) = \ln\left(1 + \frac{0.5}{1.5}\right) = \ln\left(\frac{4}{3}\right) \approx 0.287682$$
   The IDF term becomes a static constant across **every** matching term, completely stripping away term specificity. A generic word (e.g., "command", "task") receives the exact same weight as a distinctive identifier (e.g., "spanner", "lcp").
4. **Collapse of Document Length Normalization:** Since the collection consists of only $D_i$, $|D_i| = \text{avgdl}$, which means $\frac{|D_i|}{\text{avgdl}} \equiv 1$.
   The length penalty term simplifies to:
   $$1 - b + b \cdot (1) = 1$$
   The denominator reduces to $f(t, D_i) + k_1$.
5. **Resulting Degenerate Formula:**
   $$\text{Score}_{\text{focused}}(D_i, Q) = 0.2877 \cdot (k_1 + 1) \sum_{t \in Q \cap D_i} \frac{f(t, D_i)}{f(t, D_i) + k_1}$$
   This is not BM25; it is a **saturated raw term-matching counter**. It invalidates cross-document score comparability because documents with higher term repetitions accumulate higher scores without any IDF discounting or relative collection length normalization.

### 6.2 Mathematically Sound Alternatives

Instead of per-document isolated BM25, Router v5 must employ one of the following mathematically sound retrieval formulations:

#### Option 1: Multi-Aspect Query Decomposition with Aspect-Level RRF (Preferred)
Decompose query $Q$ into distinct functional sub-clauses $\{q_1, q_2\}$ based on syntactic conjunctions ("and", "as well as", "then") or intent transitions.
- Retrieve candidates for each aspect $q_j$ against the **entire global corpus** using standard collection statistics.
- Let $R_j(s)$ be the rank of skill $s$ in aspect $j$.
- Merge candidate pools using Multi-Aspect RRF:
  $$\text{Score}_{\text{MARRF}}(s) = \sum_{j=1}^{M} \frac{\mathbb{I}(s \in \text{TopK}(q_j))}{k_{\text{rrf}} + R_j(s)}$$
- **Mathematical Validity:** Preserves global collection IDF and true relative document length penalties across all candidates.

#### Option 2: Field-Weighted BM25 (BM25F)
Rather than scoring multiple engines independently and heuristically fusing them, score against a unified document with field weights ($w_{\text{name}}, w_{\text{meta}}, w_{\text{desc}}, w_{\text{full}}$):
$$\tilde{f}(t, D) = \sum_{c \in \text{Fields}} w_c \cdot \frac{f(t, D_c)}{1 - b_c + b_c \cdot \frac{|D_c|}{\text{avgdl}_c}}$$
$$\text{Score}_{\text{BM25F}}(D, Q) = \sum_{t \in Q} \text{IDF}_{\text{global}}(t) \cdot \frac{\tilde{f}(t, D)}{k_1 + \tilde{f}(t, D)}$$
- **Mathematical Validity:** Grounded in formal information retrieval theory; maintains single global IDF while appropriately weighting title, metadata, and body fields.

---

## 7. Metadata and Synonym Strategy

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

## 8. Preregistered Experimental Matrix

To ensure rigorous scientific discipline, the following experimental sequence is preregistered. No hyperparameters may be retroactively altered after observing test results.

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

### Detailed Experiment Specifications

| Exp ID | Name | Independent Variable | Controlled Conditions | Success Gate (on Dev Corpus) | Invalidation / Rejection Condition |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **E-0** | Instrumented Baseline | Instrument Router v4 with stage-level logging. | Router v4 source and indices unchanged. | Diagnostic trace completed for all $N=370$ dev queries. | Discrepancy with known baseline metrics ($FPR=0.66\%$, $Recall=96.1\%$). |
| **E-1** | Metadata Enrichment | Replace sparse metadata with structured schema (avg 60 tokens). | Base Router v4 logic, thresholds, and intent rules unchanged. | Macro Recall@8 on Dev $\ge 97.0\%$; single-skill misses reduced by $\ge 50\%$. | Negative-Control FPR increases by $> 1.0\%$, or CapGap $> 0\%$. |
| **E-2** | Synonym Expansion | Add domain-scoped phrase expansion table. | Original metadata index; base Router v4 logic. | Recall gain on lexical edge cases. | Any activation on Negative-Control or Cap-Gap queries ($FPR > \text{baseline}$). |
| **E-3** | Multi-Aspect Retrieval | Implement syntactic clause splitting and aspect RRF. | Original metadata index; base thresholds. | Multi-skill recall completeness (CMSR@8) improves by $\ge 5.0\%$. | P95 latency increases past $10.0\text{ ms}$, or single-skill recall drops. |
| **E-4** | Hierarchical GSD Routing | Route query through GSD Intent Filter to partitioned indices. | Original metadata index; base thresholds. | Macro Recall improves on general skills through reduced IDF dilution. | GSD false routing rate $> 1.0\%$, or pipeline complexity introduces state bugs. |
| **E-5** | Composite Pipeline | Combine E-1 with winning components from E-2/E-3/E-4. | Fixed thresholds ($\tau_{\text{meta}}=9.0$, consensus=12.0). | Macro Recall@8 $\ge 97.5\%$ on Dev Pool ($N=370$). | Negative FPR $> 2.0\%$ on Dev Pool. |
| **E-6** | Decoupled Gating | Calibrate consensus gating to allow multi-aspect agreement. | E-5 pipeline architecture. | Balance Gate: $FPR \le 2.0\%$ and Recall $\ge 98.0\%$ on Dev. | Lowering $\tau_{\text{meta}}$ below 7.0 or any CapGap leakage. |
| **E-7** | Blind Dev Validation | Evaluate E-6 candidate on newly authored `Dev-Extension v1` ($N=100$). | Candidate frozen; zero tuning against new set. | **Macro Recall@8 $\ge 92.0\%$**, **FPR $\le 5.0\%$**, **CapGap $= 0.0\%$**, **P95 $\le 50\text{ ms}$**. | Failure of any mandatory gate disqualifies candidate for Suite v5. |

---

## 9. Dataset Governance & Independent-Validation Strategy

### 9.1 Historical Dataset Contamination Audit

| Dataset ID | Sample Size ($N$) | Historical Role | Current Contamination Status for Router v5 | Permitted Usage in Router v5 |
| :--- | :---: | :--- | :--- | :--- |
| **Frozen Phase 2** | 80 | Initial Phase 1/2 development & gating | **Contaminated** (repeatedly tuned against) | Regression baseline checking only. |
| **Diagnostic v1** | 30 | Early error diagnosis | **Contaminated** (influenced Router v2/v3) | Diagnostic ablation only. |
| **Diagnostic v2** | 160 | Gate calibration & candidate testing | **Contaminated** (influenced Router v4 gating) | Diagnostic ablation only. |
| **Validation v1** | 100 | Pre-confirmation validation for v4 | **Contaminated** (used to greenlight v4) | Aggregate benchmark only; **NOT a holdout**. |
| **Suite v2, v3, v4** | 100, 100, 150 | Sealed confirmation evaluations | **PERMANENTLY CONSUMED (RULE 3.1)** | **STRICTLY PROHIBITED. ZERO ACCESS.** |

### 9.2 Strategy for Uncontaminated Validation
Because all existing $N=370$ development queries have directly influenced the evolution of Routers v1 through v4, testing Router v5 solely on them guarantees adaptive overfitting. The project must implement a **Two-Tier Blind Strategy**:

1. **Tier 1: Newly Authored Development Extension (`Dev-Extension v1`, $N=100$)**
   - Authored prior to composite tuning (before E-5/E-6).
   - Authored by an independent prompt author with zero access to Router v4 intent rules or candidate indices.
   - Partitioned strictly: 50 Negative Controls, 30 Single-Skill, 10 Multi-Skill, 10 Capability-Gap.
   - Used exclusively for Experiment E-7 pre-confirmation validation.
2. **Tier 2: Fresh Confirmation Suite (`Confirmation Suite v5`, $N \ge 120$)**
   - Authored, hashed, manifested, and sealed independently under a new confirmation governance decision.
   - Executed strictly one-shot only after human approval.

---

## 10. Latency and Dependency Assessment

### 10.1 Hardware & Runtime Environment
- **Operating System:** Windows 11 Enterprise (x64)
- **Processor:** Intel Core Ultra / 14th Gen Intel64 (GenuineIntel)
- **Runtime:** Python 3.14.2 (Standard CPython build, 64-bit)

### 10.2 Empirical Reality of Embedding Models on CPU
Claude suggested adding a local embedding model (e.g., `all-MiniLM-L6-v2`) with an estimated latency of $5\text{--}10\text{ ms}$. This claim must be rejected based on technical constraints:
1. **Python 3.14 Wheel Availability:** Official pre-built wheels for PyTorch and ONNX Runtime for Python 3.14 on Windows AMD64 are either non-existent or experimental nightly builds, requiring C++ build tools and introducing severe stability risks.
2. **Cold-Start Latency:** Loading `torch`, `tokenizers`, and model weights into memory incurs a cold-start penalty of $800\text{--}2,500\text{ ms}$, severely degrading CLI responsiveness.
3. **Empirical CPU Inference Latency:** Historical benchmark documentation in `commandment_phase2/architecture_investigation/phase2_architecture_investigation_v1.md` (line 197) records that CPU embedding inference for sequence length 64 requires **$25\text{ to }65\text{ ms}$**, consuming 80–120 MB of RAM. Under multi-aspect execution, 2 embedding passes would require $50\text{--}130\text{ ms}$, directly breaching the mandatory $\le 50.0\text{ ms}$ P95 budget.
4. **Conclusion:** Pure Python lexical retrieval currently achieves **$1.14\text{ ms}$ P50 and $2.97\text{ ms}$ P95**. An embedding hybrid introduces massive dependency and latency risk for unverified recall gain. Router v5 must remain **100% pure Python standard library**.

---

## 11. Recommended Router v5 Architecture

### Preferred Architecture: Family E.1 (Enriched-Metadata Multi-Aspect Hybrid with Decoupled Gating)

```mermaid
flowchart TD
    UserQuery["User Query"] --> ExtCheck{"External Provider\nGuardrail"}
    ExtCheck --> |"Pure External (AWS/Azure/etc.)"| SuppressExt["ABSTAIN\n(UNSUPPORTED_PLATFORM)"]
    ExtCheck --> |"Valid or GCP/Migration"| ClauseSplit["Syntactic Clause Decomposition\n(Aspect 1, Aspect 2)"]
    
    ClauseSplit --> EngineMeta["Enriched Metadata BM25\n(Global Stats, avg 60 tokens)"]
    ClauseSplit --> EngineFull["Full-Text Documentation BM25\n(Global Stats)"]
    ClauseSplit --> EngineName["Name/ID BM25 Engine"]
    ClauseSplit --> ContextRules["Context-Aware Intent Rules\n(High-Precision N-Grams)"]
    
    EngineMeta --> AspectRRF["Multi-Aspect RRF Fusion\n(k=60, Aspect-Weighted)"]
    EngineFull --> AspectRRF
    EngineName --> AspectRRF
    ContextRules --> AspectRRF
    
    AspectRRF --> GateCheck{"Decoupled Gating Engine\n- Intent Rule Active?\n- Aspect Consensus (top_m >= 7.0)?\n- Global Consensus (m >= 5.5, f >= 11.0)?"}
    
    GateCheck --> |"Gate Closed"| GateAbstain["ABSTAIN\n(GATE_CLOSED)"]
    GateCheck --> |"Gate Open"| GSDGuard{"GSD Domain Guardrail\n(GSD terms present?)"}
    
    GSDGuard --> |"No GSD intent"| StripGSD["Filter out unprompted GSD skills"]
    GSDGuard --> |"GSD intent confirmed"| KeepAll["Retain candidate pool"]
    
    StripGSD --> DivDedupe["Diversity & Deduplication Filter"]
    KeepAll --> DivDedupe
    
    DivDedupe --> FinalShortlist["Emit Top-8 Shortlist\n(ROUTE, effective_score, reason)"]
```

### Architectural Component Specifications:
1. **Pre-Retriever Guardrails (Unchanged):** Deterministic regex screening for external platform capability gaps.
2. **Syntactic Clause Splitter:** Detects multi-intent query conjunctions (`and`, `as well as`, `then`, `while also`). Splits query into at most 2 functional aspects. Single-intent queries pass through as $M=1$.
3. **Enriched Metadata Store:** `skill_metadata_router_v5.json` providing structured capability tokens (40–80 tokens per skill) derived strictly from offline skill profiles.
4. **Global Lexical Engines:** Three Okapi BM25 engines ($k_1=1.2$, $b=0.75$) evaluated over the global corpus, preserving authentic IDF and document length normalization.
5. **Aspect-Aware RRF:** Rank-based fusion across all active aspects and engines with $k=60$.
6. **Decoupled Consensus Gating:** Replaces rigid scalar threshold $\tau_{\text{meta}}=9.0$ with a compound check:
   - Rule active $\rightarrow$ Gate OPEN.
   - Any aspect reaches $\text{score}_m \ge 7.5 \land \text{score}_f \ge 8.0 \rightarrow$ Gate OPEN.
   - Dual-engine #1 consensus reaches $\text{score}_m \ge 5.5 \land \text{score}_f \ge 11.0 \rightarrow$ Gate OPEN.
7. **Post-Gate Domain Filters:** Preserves embedded non-JS memory leak suppression and unprompted GSD skill suppression.

---

## 12. Decisions Requiring Human Approval

Before any code authoring or experimental runs begin, the following governance decisions must be formally reviewed and approved by the human overseer:

1. **Adjudication Acceptance:** Approval of this adjudication report and formal rejection of the ungrounded "focused BM25" formulation and embedding proposals.
2. **Governance Incident Disposition:** Review of proposed report `GOV-INC-20261030-01` and formal confirmation that Confirmation Suite v4 data remains unmined and quarantined.
3. **Preregistered Experimental Matrix Authorization:** Approval of Experiments E-0 through E-7 as the binding development protocol for Router v5.
4. **Dataset Authoring Authorization:** Formal authorization to commission and author `Dev-Extension v1` ($N=100$) under double-blind protocols prior to running composite experiments.
5. **Manifest & Decision Log Update:** Authorization to record these approvals into Manifest v54 and Decision Log v53.

---
*End of Router v5 Architecture Proposal & Experimental Design. Execution halted awaiting human review.*
