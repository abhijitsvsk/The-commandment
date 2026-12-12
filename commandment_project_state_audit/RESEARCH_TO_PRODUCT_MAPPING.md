# Research-to-Product Mapping and Classification

**Audit Status:** Read-Only Technical Assessment (`2026-12-12`)  
**Policy Note:** Classifications below (`RETAIN`, `ADOPT`, `ADAPT`, `DEFER`, `REJECT`) are architectural recommendations grounded in inspected evidence. They are **not** governance approvals or production authorizations.

---

## 1. Classification Summary Table

| Research Component | Original Problem Addressed | Still Relevant? | Supporting Evidence | Complexity vs Constraints | Recommendation | Placement |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Multi-Aspect BM25** (`v5_decomposition.py`) | Multi-intent queries buried under dominant lexical terms | Yes (partial) | Track A (`AUTH-06`) showed single-score weakness, but naive query decomposition dropped/split phrases (`"Do not deploy; only review..."`, `"__SPAN_0__"` counterexamples) | Low compute, high brittleness in grammatical split | **`REJECT`** (naive Track A parser) / **`ADAPT`** (overlap-safe LER) | Superseded / Research (`R4`) |
| **NMARRF** (`the_commandment_router_v5.py`) | Merging metadata & full-body BM25 rankings (`k=60`) | Partially superseded | Track A hit `9.87%` NegFPR ceiling on `E-6` and rank compression lost absolute strength (`B2-A` outperformed on `N=370`: `96.65%` vs `85.07%` v4) | Pure stdlib, `< 5 ms`, but scale-blind rank-only fusion | **`DEFER`** (keep frozen v5 baseline; do not promote to core) | Frozen Track A Baseline |
| **Score-Aware Fusion (`DRR B2-A`)** (`drr_fusion.py`) | Rank-only RRF discarding lexical strength differences; frozen gate recall cap | **Yes (Core)** | `VERIFIED` on `N=370` dev (`B2-A`: `96.6450%` Macro, `0.6579%` FPR, `0%` CapGap, `3.1305 ms` P95); exact stdlib | Minimal complexity, preserves pure stdlib & `< 50 ms` engine latency | **`RETAIN`** *(primary production candidate pending fresh eval)* | Core Product Candidate |
| **BM25F** (`R2` / `r1_r2_isolated_research.py`) | Pre-saturation field weighting & global IDF vs separate post-saturation channels | Yes | Theoretical justification (Robertson et al. 2004 / Bruch et al.); isolated matched-control `R2` built (`synthetic tests only`), zero real-corpus delta yet | Moderate complexity; pure stdlib & deterministic | **`ADAPT`** *(experimental evaluation against `B2-A` on `R2`)* | Experimental Layer (`R2`) |
| **Canonical Corpus Deduplication (`R1`)** | Duplicate profiles skewing IDF & candidate slots (`97` entries vs `95` unique skills in `profiles.json`) | **Yes (Critical hygiene)** | `VERIFIED` bug in DRR failure attribution (`97` vs `95` duplicate entries in `profiles.json` skewed corpus DF/ranking) | Very low complexity; pure stdlib | **`ADOPT`** *(as `R1` matched corpus fix + catalog builder validation)* | Core Product Hygiene / `R1` |
| **Structured Capability Representation (`R3`)** | Metadata enrichment overfitting (`Track A` failed) vs action–object–tool separation | Yes | `Track A` naive enrichment harmed discrimination; `ERTR-04` structured action–object–tool fields unimplemented on real corpus | Requires curated/audited catalog extraction pipeline | **`DEFER`** *(until `R1`/`R2` baseline isolated)* | Experimental / Deferred (`R3`) |
| **Localized Evidence Retrieval (`LER / R4`)** | Compound prompts losing minority intents or failing on negation | Yes (`60` multi-intent prompts planned in `DEV_V1`) | Reproduced failures in ERTR Rev2 on negation & >20-token clauses (`ERTR-R2-02..05`), mitigated only partially in synthetic refs | Pure stdlib, bounded windows, unresolved mixed-negation edge cases | **`DEFER`** *(solve negation scope in `R4`)* | Experimental (`R4`) |
| **xQuAD & Coverage Optimization (`R5`)** | Redundant generalist slots crowding out secondary intents in Top-8 / token budget | Yes (for multi-intent) | Synthetic Rev2 fixes (`ERTR-F04/F05`) closed budget/rule-lock bypasses, zero real-corpus recall proof yet | Higher complexity (`O(K * |A| * N)`), quadratic/budget sensitivities | **`DEFER`** *(contingent on `R4` aspect reliability)* | Experimental (`R5`) |
| **Candidate-Conditioned Activation (`R6`)** | Independent gate decoupling query confidence from target skill alignment (`meta vs body split candidate`) | Yes | ERTR Rev2 proved query-level max allowed `consensus=False` activation across split skills; isolated `R6` ref has known deferred issues (`rule_active`, `0.74 > 0.72` meta-only, `O(N^2)` margins) | Moderate complexity; pure stdlib; risk of overfitting on small dev set | **`ADAPT`** *(evaluate as recovery/veto comparator in `R6`)* | Experimental (`R6`) |
| **Statistical Qualification Framework** | Clopper-Pearson misuse on correlated scenario groups & pooled CV outputs (`ERTR-F02`) | **Yes (Mandatory)** | `ERTR-F02` mathematically established estimator separation (NegFPR vs CapGap vs Conditional Risk) and correlated-scenario invalidity | Evaluation-only (zero runtime latency impact) | **`ADOPT`** *(for qualification harness)* | Qualification Infrastructure |
| **Trusted Evaluation Preflight** (`trusted_eval_preflight.py`) | Self-attested JSON hashes, omitted config hashes, reusable single-use permissions, empty screening acceptance (`FDEV-R2`, `CLOSURE-A01..04`) | **Yes (Mandatory)** | Built & verified in `controlled_engineering_transition/` (`6` synthetic closure invariants enforced fail-closed; pure stdlib) | Zero runtime overhead; secures benchmark governance | **`ADOPT`** *(for evaluation runner governance)* | Qualification Infrastructure |

---

## 2. Detailed Architectural & Constraint Assessment

### 2.1 Core Product Minimum Viable Engine vs Research Frontier
- **Key Audit Finding (`VERIFIED`):** A usable, local-first, standard-library Commandment v1 router does **NOT** depend on `R3`–`R7` (`BM25F`, `LER`, `xQuAD`, `R6`, `Route 6.1`).
- **`DRR B2-A` + Canonical Catalog Deduplication (`R1`)** already meets every core constraint on historical `N=370` (`96.6450%` Macro, `0.6579%` NegFPR, `0%` CapGap, `3.1305 ms` internal engine P95, zero external dependencies).
- The actual missing product links are **Antigravity runtime latency bridge** (solving the `406.793 ms` Python spawn cliff in `phase0_spike/benchmark_results.json`), **real Antigravity skill consumption/telemetry** (see `ANTIGRAVITY_INTEGRATION_AUDIT.md`), and **independent fresh validation (`TRACK_B_DEV_V1`)** under `trusted_eval_preflight.py`.

### 2.2 Constraint Preservation Matrix

| Component | Local-First | Python Stdlib Only | Latency `< 50 ms` (Engine Only) | Explicit Safety / Abstention |
| :--- | :--- | :--- | :--- | :--- |
| **`DRR B2-A` (`drr_router.py`)** | `VERIFIED` Yes | `VERIFIED` Yes | `VERIFIED` (`3.1305 ms` on `N=370`) | `VERIFIED` (independent `drr_gate.py`) |
| **`R1/R2` (`r1_r2_isolated_research.py`)** | `VERIFIED` Yes | `VERIFIED` Yes | `UNVERIFIED` on production hook (`synthetic tests only`) | `VERIFIED` (preserves frozen gate) |
| **`Route 6.1` (`math_engine.py`)** | `VERIFIED` Yes | `VERIFIED` Yes | `VERIFIED` (`3.89 ms` solve / `32-46 ms` math bench, excludes NL extractor) | Partially (`Support(B)>=2`, uncalibrated thresholds) |
| **`LER + xQuAD + R6` (`ERTR`)** | `VERIFIED` Yes | `VERIFIED` Yes | `UNVERIFIED` end-to-end (`R6` margin `O(N^2)` noted deferred) | Conditional (`ERTR-R2-01` & negation issues open) |

### 2.3 Rationale for Explicit Rejections / Deferrals
- **`REJECT` (Track A Rigid Grammatical Decomposition):** Empirical `AUTH-06` and synthetic counterexamples (`ERTR-R2-02..05`) demonstrated token loss and false negation when splitting compound sentences grammatically before scoring.
- **`REJECT` (Blind Metadata Enrichment):** `Track A` showed synthetic term injection inflated distractor false positives (`NegFPR`) across channels without improving precision.
- **`DEFER` (`Route 6.1` Coordinate Descent / PDN Engine):** While cleanly engineered (`53/53` math unit tests), Milestone 2 (deterministic natural-language-to-predicate extractor) was never constructed and `DRR B2-A` achieved strong historical results without combinatorial subset inference.
- **`DEFER` (`R3`, `R4`, `R5`, `R6`, `R7`):** Should remain gated behind an established `TRACK_B_DEV_V1` baseline so genuine retrieval/multi-intent deficits are measured rather than guessed.
