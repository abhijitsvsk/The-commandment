# ERTR REV2 CLOSURE REPORT (`ERTR-R2-01`..`07`)

**Preserved Base Package:** `commandment_phase2/external_research_ertr_rev2/` (manifest `B8A7F28A3482D53AC3F91E1E6930A0C075CCCBA2B8F2A2FFC900F8D9FDDE58BD`) & [COMMANDMENT_ERTR_RESEARCH_REV2_EXPORT.zip](file:///d:/Z_shared/Gravity%20needs/decide/COMMANDMENT_ERTR_RESEARCH_REV2_EXPORT.zip) (`322A05B16B389E2C794D63AC08CB8E13D4F5F895D1D9619516087CA8AD0CFB21`) remain **100% untouched**.

---

## 1. `ERTR-R2-01` — Candidate Coherence (`candidate_gate_closure.py`)

- **Reproduced Rev2 Defect (`selective_gate_ref_rev2.py L35-44, L106-138`):** Mixing `top1_meta_id="skill-meta-winner"` (`meta=14.0`) with `top1_full_id="skill-full-different"` (`full=20.0`, `spec=0.80`) yielded **`activate=True, effective_confidence_units=10000 (1.0), consensus=False`**.
- **Closure Resolution:** Preserves the query-level comparator cleanly alongside `evaluate_candidate_conditioned_gate_r2`, which evaluates each canonical `doc_id` **strictly on same-ID `(meta, full, specific_idf, matched_idf)` evidence** and per-candidate runner-up separation `meta(q,d) - max_{d' != d} meta(q,d')`. Cross-channel bonus (`+0.14`) triggers ONLY when that same `doc_id` reaches `>= 6.0` on both `meta` and `full`. Hard exclusions override everything, and `INCREMENTAL_RECOVERY` / `VETO_FILTER` / `FULL_REPLACEMENT` remain distinct.

---

## 2. `ERTR-R2-02`..`05` — Aspect Extraction Closure (`aspect_extraction_closure.py`)

All five independent counterexamples were reproduced verbatim on Rev2 (`aspect_extraction_rev2.py`) and verified fixed in `test_ertr_rev2_closure.py`:

| Counterexample | Rev2 Output (Reproduced) | Rev2 Closure Output (`extract_aspects_ler_closure`) |
|---|---|---|
| 1. `"Review the deployment script without executing it"` | `mode=NEGATED_ONLY, pos=(), neg=('review','deployment','script','executing')` | `pos=(('review', 'deployment', 'script'),)`, `negated_terms=('executing',)` (`executing` retained in `raw_query_tokens`). |
| 2. `"Avoid pandas and NumPy"` | `pos=(('numpy',),), neg=('pandas',)` (`NumPy` leaked positive!) | `pos=()`, `negated_terms=('pandas', 'numpy')`, `mode='PROHIBITION_ONLY'`. |
| 3. `"Don't just review the code; fix it too"` | `pos=(('fix', 'too'),), neg=('don', 'just', 'review', 'code')` | Detects contrastive-additive `don't just`: preserves `review`, `code`, `fix` inside `positive_aspects`, `negated_terms=()`. |
| 4. `30` distinct tokens (`max_aspects=6`) | Covered only first `20` tokens (`token00..token19`). | Adaptive stride/window covers **`30 / 30` (`100%`) tokens** inside `<= 6` windows (`span_cover_complete=True`). |
| 5. `"__SPAN_0__"` | **`IndexError: list index out of range`** | Uses non-colliding sentinel `_fresh_sentinel_prefix` -> `(('span',),)`, zero crash even with mixed quoted `__ERTR_PROTECTED_0__`. |

- **Uncertainty / Limitations:** Heuristic English negation markers cannot resolve arbitrary nested or long-distance syntactic scope (e.g., `"do not without..."`, `"but instead..."`). On ambiguous scopes, `ambiguous_negation=True` / `fallback_to_raw_query=True` expose `raw_query_tokens` safely rather than fabricating certainty.

---

## 3. `ERTR-R2-06` — Rev2 Benchmark Scope Disclosure

Explicit record of approximations inside Rev2 `research_pipeline_benchmark_rev2.py` (NO scalability re-run needed):
1. **Constant specificity (`6.0 / 8.0 = 0.75`)** skipped per-candidate negative-IDF set intersections (`test_synthetic_...` vs actual gate lookup).
2. **Global Top-24 truncation** (`fused[:24]`) dropped lower-ranked candidates before per-aspect scoring, meaning isolated `ERTR-R2-06` component/truncated timings are **component/partial-pipeline timings**, NOT complete integrated routing timings.
3. **Uniform `token_cost = 100`**, **experimental uncalibrated gate thresholds**, and **empty `locked_ids = ()`** bypassed rule-lock budget checks in the timing path.
4. **Proposed Candidate Pool for Future Matched Experiments:** Use the **complete union of all candidates with positive score (`score > 0`) on ANY active retrieval channel plus all mandatory `locked_ids`**, eliminating Top-24 pre-truncation bias on multi-intent tail skills.

---

## 4. `ERTR-R2-07` — Exact `R1`/`R2` Isolation Sequence & `R6` Estimands

- **Four-Cell Controlled Sequence (disabling `R3` structured capability facets and `anti_terms` inside `R1`/`R2`):**
  1. **`B2-A` (Baseline):** Original `97`-entry corpus, channel-specific IDFs, post-saturation independent BM25 channels + exact score-aware fusion + frozen raw-`Q0` gate.
  2. **`R1` (Canonical Corpus Only):** Deduplicated `95`-ID canonical corpus, **unchanged channel-specific IDFs & post-saturation independent BM25**, frozen raw-`Q0` gate.
  3. **`R2-Control` (Global IDF Baseline):** `95`-ID canonical corpus, **unified global IDF**, **matched post-saturation scoring**, frozen raw-`Q0` gate.
  4. **`R2-Treatment` (`BM25F` Pre-Saturation):** Same `95`-ID canonical corpus and **same unified global IDF**, **pre-saturation weighted `BM25F`**, frozen raw-`Q0` gate.
- **`R6` Qualification Estimands & Cluster Unit Definition:** Define target estimands separately for i.i.d.-valid scenario-cluster units (**1 pre-specified primary canonical prompt per independent scenario cluster** for binomial UCB) alongside all-prompt scenario-group stratified bootstrap (`seed=20261209`), evaluated on strictly held-out scenarios under frozen gate parameters (`INCREMENTAL_RECOVERY`, `VETO_FILTER`, `FULL_REPLACEMENT`).

---

## 5. Closure Verification & Preserved Boundaries

- `test_ertr_rev2_closure.py` under `Python 3.13.5`: **`4/4` PASSED (`0.001s`, `exit code = 0`)**.
- Zero edits to `Router v4`, `Frozen v5 E6`, `DRR B0–B2-B`, canonical `score_router_v5.py`, `.agents/hooks.json`, `ERTR Rev1/Rev2`, or `TRACK_B_DEV_V1 Rev2`. Zero dataset rows authored or corpus experiments executed.
