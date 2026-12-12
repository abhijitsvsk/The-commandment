# R1 / R2 MATHEMATICAL AND MATCHED-CONTROL SPECIFICATION

**Document Purpose:** Pre-implementation formal specification for Workstream B isolated research (`r1_r2_isolated_research.py`). Grounded directly in inspected production/DRR code ([drr_gate.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_gate.py), [drr_fusion.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_fusion.py), [drr_router.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_router.py), and [profiles.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json)).  
**Disabled Scope (Explicit):** `R3` (structured capability enrichment / `anti_terms`), `R4` (localized evidence aspect extraction), `R5` (xQuAD / diversification), and `R6` (activation gate changes) are **100% disabled**. Uses synthetic catalogs only.

---

## 1. Pre-Implementation Baseline Conventions & Corpus Facts (`[VERIFIED FACT]`)

### 1.1 Actual Per-Channel Document Populations & Duplicate-ID Provenance
Inspecting `drr_gate.py L240–257` and `commandment_phase1/profiles.json`:
- **Original Historical Corpus (`B2-A`):**
  - `full` channel: **`97` documents** from `profiles_97` (`tokenize(p["full_profile_text"])`).
  - `name` channel: **`97` documents** from `profiles_97` (`tokenize(p["name"]) + tokenize(p["id"])`).
  - `meta` channel: **`95` documents** from `skill_metadata_router_v4.json` (`list(info["refined_tokens"])`).
- **Canonical Duplicate-ID Provenance in `profiles.json` (`97` entries across `95` unique `id`s):**
  1. `contextguard` (2 entries): index `0` (`C:\Users\jithu\.gemini\config\skills\contextguard\SKILL.md`, `2,075` chars) and index `86` (`C:\Users\jithu\.gemini\config\plugins\contextguard\skills\contextguard\SKILL.md`, `1,764` chars).
  2. `retrieving-developer-knowledge` (2 entries): index `92` (`...\plugins\google-cloud-developer\skills\retrieving-developer-knowledge\SKILL.md`, `3,330` chars) and index `93` (`...\plugins\google-developer-knowledge\skills\retrieving-developer-knowledge\SKILL.md`, `3,330` chars).
- **How `B2-A` Handles Duplicates Today (`drr_fusion.py L193–199`):** Inside `ImmutableBM25Engine`, both entries enter the `N=97` corpus (inflating `df(t)` and `avg_doc_len` for `full` and `name`), while inside `score_aware_fusion` iterating over ordered results retains the **last positive occurrence per `doc_id`** (`m[sid] = v`). Canonical deduplication (`R1+`) enforces **strictly unique canonical `doc_id`s (`N_unique`)** sorted lexically by `doc_id`, rejecting duplicates cleanly at corpus construction.

### 1.2 Tokenization & Term-Frequency Conventions
- **Tokenizer (`drr_gate.py L94–102`):** Extract lowercase `\b[a-zA-Z0-9_\-\.]{2,}\b`, strip `[^a-z0-9]`, keep `len(c) >= 2 and c not in STOP_WORDS`. Same stopword tuple (`STOP_WORDS` in `drr_gate.py L25–38`) preserved identically across `B2-A`, `R1`, `R2-Control`, and `R2-Treatment`.
- **Document TF:** Exact raw multiset counts `Counter(doc_tokens)` per field/channel.
- **Query TF (`drr_gate.py L146–148`):** Unique query terms `tuple(dict.fromkeys(query_tokens))` (binary query-term incidence, identical to `for term in q_freq.keys()`).

### 1.3 Field Weights, Length Normalization (`k1, b`), & Empty Fields
- **Channel / Field Weights (`drr_fusion.py L26`):** `meta = 1` (`Fraction(1, 1)`), `full = 4/5` (`Fraction(4, 5)`), `name = 6/5` (`Fraction(6, 5)`).
- **Okapi Parameters (`drr_gate.py L120, L255–257`):** $k_1 = 1.2$, $b_f = 0.75$ (constant `b = 0.75` preserved across `B2-A`, `R1`, `R2-Control`, and `R2-Treatment` to isolate corpus & saturation order strictly without confounding by tuning `b_f`!).
- **Empty-Field Behavior:** If a field/channel has zero total tokens across all documents ($\sum_D dl_f(D) = 0$), set $\text{avgdl}_f = 1.0$ to prevent division-by-zero; if an individual doc has $dl_f(D) = 0$ and $\text{avgdl}_f > 0$, $(1 - b_f) + b_f \cdot 0 = 1 - b_f = 0.25$ and $tf_f = 0 \implies$ zero score contribution.

### 1.4 Channel-Specific vs Global Document Frequency (`df` / `idf`)
- **Channel-Specific `df` (`B2-A`, `R1`):** Each channel $c \in \{\text{meta}, \text{full}, \text{name}\}$ computes its own $df_c(t) = |\{D \in \mathcal{D}_c : tf_c(t, D) > 0\}|$ and $\text{idf}_c(t) = \ln\!\left(1 + \frac{N_c - df_c(t) + 0.5}{df_c(t) + 0.5}\right)$.
- **Global `df` (`R2-Control`, `R2-Treatment`):** Computed once across the unified canonical document set ($N = |\mathcal{D}_{\text{canon}}|$) for all fields $f$ with weight $w_f > 0$:
  $$df_{\text{global}}(t) = \bigl|\{D \in \mathcal{D}_{\text{canon}} : \exists f,\; w_f > 0 \wedge tf_f(t, D) > 0\}\bigr|, \qquad \text{idf}_{\text{global}}(t) = \ln\!\left(1 + \frac{N - df_{\text{global}}(t) + 0.5}{df_{\text{global}}(t) + 0.5}\right).$$

### 1.5 Numerical Precision & Quantization
- **BM25 / BM25F Float Boundary:** Score accumulation and Okapi saturation run in **IEEE-754 float64**, rounded deterministically to 4 decimals (`round(score, 4)`) and converted via exact decimal scaling `int(Decimal(str(score)) * 10000)` (`to_exact_units` matching `drr_fusion.py L29–38`). Notice this is IEEE-754 float64 *prior* to fixed-point unit quantization, NOT end-to-end exact rational arithmetic.
- **Downstream Fusion Quantization (`B2-A`, `R1`, `R2-Control`):** Exact bigint integer common-denominator numerator $N_{\text{int}}(d)$ over `(1, 4/5, 6/5)` and per-channel positive maxima `mx0, mx1, mx2`, identically reproducing `drr_fusion.py L204–226`.

### 1.6 Candidate Eligibility, Rule Priority, Tie-Breaking & Frozen Gate Preservation
- **Frozen Gate (`ImmutableGateEngine` equivalent):** Evaluated once on raw `Q_0` using ONLY the frozen baseline control index (`meta`/`full` on raw `Q_0`), never altering thresholds `(9.0, 6.0, 12.0)` or rule triggers across `B2-A`, `R1`, `R2-Control`, `R2-Treatment`!
- **Eligibility Filtering Applied AFTER Scoring/Normalization:** Suppresses GSD skills when `not has_gsd_intent`, suppresses `memory-leak-debugging` when `is_embedded_non_js`, suppresses `GCP_SKILLS` when `suppress_gcp`. Emits up to Top-8 unique IDs.
- **Deterministic Sort & Rule Priority (`drr_fusion.py L220–225`):** `(sid not in intent_skills_set, -score_key, primary_meta_rank_or_999999, sid)`. Ensures rule-matched skills sort strictly first, ties break deterministically, and zero input-order leakage exists.

---

## 2. Exact Mathematical Differences Across Matched Controls (`4`-Cell Design)

| Cell ID | Retrieval Corpus | IDF Scope | Normalization & Saturation Order | Fusion / Aggregation | Frozen Gate | Single-Factor Delta Measured |
|---|---|---|---|---|---|---|
| **`B2-A`** *(Historical Control)* | Original `N_meta=95`, `N_full=97`, `N_name=97` (un-deduped) | Channel-specific (`df_meta`, `df_full`, `df_name`) | **Post-saturation** independent BM25 per channel (`k1=1.2, b=0.75`) | Exact observed-max integer fusion `(1, 4/5, 6/5)` | Preserved raw-`Q0` | Baseline anchor |
| **`R1`** *(Corpus Dedup Control)* | Canonical deduped `N` unique `doc_id`s across all 3 channels | **Channel-specific** (`df_meta`, `df_full`, `df_name` over deduped `N`) | **Post-saturation** independent BM25 (`k1=1.2, b=0.75`) | Identical exact integer fusion `(1, 4/5, 6/5)` | Identical frozen raw-`Q0` | **Isolates duplicate-ID cleanup effect (`97 -> 95`) ONLY** |
| **`R2-Control`** *(Global-IDF Post-Sat)* | Canonical deduped `N` unique `doc_id`s | **Unified Global IDF** (`df_global` across fields) | **Post-saturation** linear combination: $\sum_{f\in\{m,f,n\}} w_f \sum_t \text{idf}_{\text{glob}}(t)\frac{tf_f(k_1+1)}{tf_f + k_1 B_f}$ | Linear weighted sum directly (`round4 -> int*10000`) with identical `(sid not in rule, -units, meta_rank, sid)` | Identical frozen raw-`Q0` | **Isolates channel normalization + global IDF shift cleanly before changing saturation** |
| **`R2-Treatment`** *(BM25F Pre-Sat)* | Same canonical deduped `N` unique `doc_id`s | **Same Unified Global IDF** (`df_global` across fields) | **Pre-saturation BM25F:** $\sum_t \text{idf}_{\text{glob}}(t)\frac{\widetilde{tf}(t)(k_1+1)}{k_1+\widetilde{tf}(t)}$, $\widetilde{tf}=\sum_f w_f \frac{tf_f}{B_f}$ | Unified BM25F score (`round4 -> int*10000`) with identical `(sid not in rule, -units, meta_rank, sid)` | Identical frozen raw-`Q0` | **Isolates pure pre-saturation vs post-saturation effect (`R2-Treatment` vs `R2-Control`)!** |

*(Notice: `R2-Control` vs `R1` separates IDF/post-fusion changes from saturation order, so comparing `R2-Treatment` directly against `R2-Control` isolates ONLY $\text{pre-saturation } \widetilde{tf}$ vs $\text{post-saturation } \sum w_f \text{BM25}_f$ with zero confounded factors!)*
