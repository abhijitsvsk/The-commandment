# The Commandment — Router v5 Consolidated Proposed Specification

**Document Status:** `PROPOSED — AWAITING HUMAN APPROVAL` (Reconciled Candidate Revision)  
**Authorization Posture:** **DOES NOT AUTHORIZE IMPLEMENTATION OR EXECUTION.** Active governance remains [Decision Log v56](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) and [Manifest v58](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json). Drafts [Decision Log v57](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v57.md) and [Manifest v59](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v59.json) remain unapproved proposals. `AUTH-01`..`AUTH-11` stage numbering from [Master Audit v3](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L383-L399) is strictly preserved.  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json)).  
**Governing Companion Register:** [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md)

---

## 1. Scope, Research Direction (`D9`), and Runtime Constraints

1. **Primary Candidate Track (`D9`):** Retain the `AUTH-01`-approved Router v5 architecture (Family E.1: fielded metadata enrichment, domain-scoped synonym expansion, conservative multi-aspect BM25 + NMARRF retrieval, hierarchical GSD partitioning, and frozen Router v4 `Q_0` gating for `E-0`..`E-5`, followed by scalar `Q_0` gate recalibration in `E-6`) as the sole primary experimental candidate for `E-0`..`E-7`.
2. **Separate Research Track (`Track B`):** SkillRouter-inspired architectural changes proposed in [ROUTER_V5_FEASIBILITY_AND_ARCHITECTURE_DECISION.md](file:///d:/Z_shared/Gravity%20needs/decide/ROUTER_V5_FEASIBILITY_AND_ARCHITECTURE_DECISION.md#L58-L63) (decoupled aspect-level gating, Approach C `M > 2` clause retention, open predicate parsing) remain outside this specification on a separate unapproved research track.
3. **Gate Ceiling Non-Invariance:** The historical `87.50%` gate-induced ceiling measured under Router v4 metadata (`mean = 17.87` tokens/skill) is **not mathematically invariant** once `E-1` metadata enrichment or `E-2` synonym expansion modifies query-document term statistics. Primary `E-0`..`E-6` empirically resolves whether retrieval enrichment unlocks sufficient `Q_0` recall before considering any Track B amendment.
4. **Hard Environment & Dependency Invariants:**
   - **Runtime:** Python `3.14` (`C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe`, verified `3.14.2` on Windows AMD64), **standard library only** at runtime and in benchmarks, single-threaded local CPU execution, zero network calls, zero external APIs, zero vector databases or runtime ML models, zero runtime file writes inside `route()`.
   - **Immutability:** [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) (`SHA-256: 71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51`) must remain untouched. All Router v5 artifacts live in separate files.

---

## 2. Baseline Engine (`E-0`) & Exact Router v4 Parity Contract (`D1`)

Experiment `E-0` instruments Router v4 without altering its observable routing output (`decision`, `top8`, `effective_score`, `gate_active`, `reason`) on any prompt.

### 2.1 Tokenization & Okapi BM25 Engine
Exact specification matching [the_commandment_router_v4.py#L34-L118](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L34-L118):
- **Tokenizer (`tokenize(text)`):**
  1. Lowercase input text and extract regex matches: `r"\b[a-zA-Z0-9_\-\.]{2,}\b"`.
  2. Strip non-alphanumerics per token: `re.sub(r"[^a-z0-9]", "", token)`.
  3. Retain token iff `len(token) >= 2` and `token not in STOP_WORDS` (exact 174-word set in `the_commandment_router_v4.py#L34-L47`).
- **Okapi BM25 (`k1 = 1.2`, `b = 0.75`):**
  For corpus size $N$, average document length $\text{avgdl}$, document $i$ with length $\text{dl}_i$, and unique query tokens $t \in \text{set}(Q_{\text{tok}})$ with document frequency $\text{df}(t)$:
  $$\text{IDF}(t) = \ln\!\left(1 + \frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right)$$
  $$\text{Score}(Q, i) = \sum_{\substack{t \in \text{set}(Q_{\text{tok}}) \\ \text{tf}_{i}(t) > 0}} \text{IDF}(t) \cdot \frac{\text{tf}_{i}(t)\,(k_1 + 1)}{\text{tf}_{i}(t) + k_1\!\left(1 - b + b\,\frac{\text{dl}_i}{\text{avgdl}}\right)}$$
  - If $N = 0$ or all documents are empty ($\text{tf}_i(t) = 0$ identically), the inner loop never evaluates `doc_len / avgdl`, returning zero scores cleanly.
  - Round per-document scores via `round(score, 4)` **before** Python's stable descending sort (`reverse=True`), preserving insertion order on rounded ties.

### 2.2 Asymmetric `E-0` Corpus Construction (`97` vs `95`)
Verbatim preservation of [the_commandment_router_v4.py#L181-L206](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L181-L206):
- `engine_full` ($N = 97$): fitted on `[(p["id"], tokenize(p["full_profile_text"])) for p in profiles_97]`.
- `engine_name` ($N = 97$): fitted on `[(p["id"], tokenize(p["name"]) + tokenize(p["id"])) for p in profiles_97]`.
- `engine_meta` ($N = 95$): fitted on `[(sid, info["refined_tokens"]) for sid, info in skill_metadata_router_v4["skills"].items()]`.
- **Preservation rule:** `E-0` retains all 97 records in `engine_full`/`engine_name` (including duplicate IDs `contextguard` and `retrieving-developer-knowledge`) and `rank_f`/`rank_n` dict-comprehension overwrite semantics so `E-0` produces **bit-identical** decisions, shortlists, scores, and reasons to `TheCommandmentRouterV4.route(query_text)`.

---

## 3. Canonical Catalog Resolution & Enriched Metadata Contract (`D5`)

### 3.1 Verified Duplicate & Missing-Path Inventory (`profiles.json`)
Read-only audit of [profiles.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json) ($97$ records, $95$ unique IDs) and [skill_metadata_router_v4.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v4.json) ($95$ skills):

| Skill ID | `profiles.json` Index | Category | `SKILL.md` Path | Exists on Disk | Disk SHA-256 | Canonical Status for `E-1`+ Authoring |
| :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| `contextguard` | `0` | `global` | `C:\Users\jithu\.gemini\config\skills\contextguard\SKILL.md` | **No (`False`)** | `None` | **EXCLUDED** (stale moved global file) |
| `contextguard` | `86` | `plugin:contextguard` | `C:\Users\jithu\.gemini\config\plugins\contextguard\skills\contextguard\SKILL.md` | **Yes (`True`)** | `dbbe69eb27eeaf6c5de07a97d906ceb1a140d1cd488a19ce8e370e51f6ccd16c` | **CANONICAL** (matches `v4` category; identical file also at `config\sidecars\contextguard\SKILL.md`) |
| `retrieving-developer-knowledge` | `92` | `plugin:google-cloud-developer` | `C:\Users\jithu\.gemini\config\plugins\google-cloud-developer\skills\retrieving-developer-knowledge\SKILL.md` | **Yes (`True`)** | `c3d991be534984082d6f6232b3cc213c9f94556ccee2657b527f95dc427be0a1` | **EXCLUDED** (v1.0.2; 12-line frontmatter diff only) |
| `retrieving-developer-knowledge` | `93` | `plugin:google-developer-knowledge` | `C:\Users\jithu\.gemini\config\plugins\google-developer-knowledge\skills\retrieving-developer-knowledge\SKILL.md` | **Yes (`True`)** | `09857614ec0d330e84b9127cf996b9718140ff5533e9c9356ad69f9d75a68a83` | **CANONICAL** (v1.0.3, `publisher: google`; matches `v4` category) |

All remaining **93** skill IDs appear once in `profiles.json` and exist on disk (`96 / 97` total paths present; `95 / 95` canonical skills have valid on-disk `SKILL.md` files).

### 3.2 Deterministic Canonical Source Selection Rule (`E-1` Metadata Authoring)
For authoring `skill_metadata_router_v5.json` (`N = 95`, **never** altering `E-0` inputs):
1. Group `profiles.json` records by `id`.
2. Filter each ID's candidates to paths verified `os.path.exists(path) == True`.
3. If $>1$ valid entry remains, select the entry whose `category` matches `skill_metadata_router_v4.json["skills"][sid]["category"]` (tie-breaker: highest index / newest plugin version).
4. Record `source_path`, `source_sha256`, exact `source_line_ranges`, and `excluded_duplicate_sources` in the authored artifact.

### 3.3 Enriched Metadata Schema, Serialization, and Anti-Leakage Rules
- **Authoring Schema (per canonical `skill_id`, derived strictly from canonical `SKILL.md`):**
  ```json
  {
    "canonical_name": "string",
    "domain_category": "string",
    "core_capabilities": ["explicit technical capabilities from SKILL.md"],
    "user_action_verbs": ["verb noun_qualifier phrases"],
    "technical_aliases": ["canonical aliases / exact tool names in SKILL.md"],
    "anti_triggers": ["audit-only exclusions; NOT indexed and NOT runtime rules"],
    "provenance": {
      "source_path": "string",
      "source_sha256": "hex64",
      "line_ranges": ["Lx-Ly"],
      "excluded_duplicate_sources": ["optional paths"]
    }
  }
  ```
- **Deterministic Positive-Field Serialization (`E-1` `enriched_tokens`):**
  1. Preserve `v4_tokens = skill_metadata_router_v4["skills"][sid]["refined_tokens"]` verbatim as the prefix (note: v4 pre-tokenized entries retain hyphens/underscores in some tokens while `tokenize()` strips them; preserving `v4_tokens` maintains backward baseline terms while appended fields repair `tokenize()` alignment).
  2. Concatenate text fields in fixed order: `canonical_name`, `domain_category`, `core_capabilities`, `user_action_verbs` (must include qualified noun objects; never bare `GENERIC_STOP_VERBS`), `technical_aliases`. **Never include `anti_triggers`.**
  3. Tokenize the concatenated positive text strictly via `tokenize()`, retaining only tokens not already in `set(v4_tokens)`, preserving first-seen order without repetition (`enriched_tokens = v4_tokens + new_unique_v4_tokens`).
  4. Descriptive target length: `50–80` tokens per skill (no artificial padding or blind truncation; exceptions logged).
- **Index Isolation in `E-1`:** Refit **only** global `engine_meta` ($N = 95$) on `enriched_tokens`. Keep `engine_full` and `engine_name` unchanged from baseline so `E-1` isolates metadata enrichment.
- **Zero-Leakage Prohibition:** Reject any token justified solely from Confirmation Suites v2/v3/v4 or blinded test sets.

---

## 4. Domain-Scoped Synonym Expansion Contract (`D6`)

### 4.1 Execution Semantics
Synonym expansion operates strictly via an immutable, versioned, provenance-backed rule table (`v5_synonyms.json`) before query tokenization in `E-2` / `E-5`:
1. **Token Normalization for Matching:** Form an ordered normalized match stream `stream` from `query_text.lower()` extracting `[a-z0-9]+` words cleanly (preserving stopwords for contiguous phrase integrity such as `"time to first byte"`).
2. **Rule Schema:** Each rule has `rule_id`, `trigger` (tuple of $\ge 2$ words by default, or an approved single-token exception), `domain_anchors` (frozenset of required anchor words present anywhere in `set(stream)` or raw `tokenize(query_text)`), `append_tokens` ($\le 2$ canonical `tokenize()`-valid tokens), and `provenance` (`skill_id`, `line_range`).
3. **Matching Order (Deterministic, Non-Recursive, Single-Pass):**
   - Sort active rules by `(-len(trigger), rule_id)`.
   - Scan `stream` left-to-right at index `i`. Match only if `stream[i : i+len(trigger)] == trigger`, none of indices `[i, i+len(trigger)-1]` was already consumed by an earlier match, `domain_anchors` is satisfied (`len(anchor_tokens & query_word_set) >= 1`), and `rule_id` has not yet fired on this query.
   - Mark matched span consumed (`single match per rule_id`, `no overlapping matches`, `no recursive re-matching of appended tokens`).
4. **Appending:** Append `t` from `append_tokens` iff `t not in existing_query_tokens`, producing `q_tok_expanded = tokenize(query_text) + new_synonym_tokens`.

### 4.2 Enumerated Domain-Anchored Single-Token Acronym Exceptions (Proposed Amendment)
Because [Master Audit v3#L207](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L207) cites single-token technical acronyms (`iam`, `lcp`, `a11y`, `adc`) while [Proposal v2#L193](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_architecture_proposal_and_experimental_design_v2.md#L193) restricts expansions to $n \ge 2$, single-token expansion is **prohibited globally** and permitted **only** for the following closed allowlist verified against canonical `profiles.json` skill descriptions, gated strictly by non-empty domain anchors:

| Rule ID | Single Trigger | Required Domain Anchor (`>= 1` present) | Appended Tokens (`<= 2`) | Grounded Canonical Skill (`profiles.json` / `SKILL.md`) |
| :--- | :--- | :--- | :--- | :--- |
| `SYN-ACR-01` | `a11y` | `web`, `html`, `ui`, `css`, `frontend`, `aria`, `wcag`, `dom`, `component` | `accessibility`, `aria` | `a11y-debugging` |
| `SYN-ACR-02` | `wcag` | `web`, `html`, `ui`, `contrast`, `frontend`, `screen`, `aria`, `a11y` | `accessibility`, `a11y` | `a11y-debugging` |
| `SYN-ACR-03` | `lcp` | `page`, `web`, `image`, `hero`, `paint`, `render`, `performance`, `devtools` | `largest`, `contentful` | `debug-optimize-lcp`, `modern-web-guidance` |
| `SYN-ACR-04` | `cwv` | `page`, `web`, `lcp`, `inp`, `cls`, `vitals`, `latency`, `devtools` | `core`, `vitals` | `debug-optimize-lcp`, `modern-web-guidance` |
| `SYN-ACR-05` | `ttfb` | `page`, `lcp`, `server`, `latency`, `load`, `network`, `devtools`, `vitals` | `lcp`, `vitals` | `debug-optimize-lcp` |
| `SYN-ACR-06` | `inp` | `web`, `ui`, `html`, `interaction`, `paint`, `cwv`, `vitals`, `css` | `vitals`, `modern` | `modern-web-guidance` |
| `SYN-ACR-07` | `iam` | `gcp`, `google`, `cloud`, `service`, `account`, `role`, `permission`, `adc` | `auth`, `identity` | `google-cloud-recipe-auth`, `retrieving-developer-knowledge` |
| `SYN-ACR-08` | `adc` | `gcp`, `google`, `cloud`, `iam`, `credential`, `credentials`, `auth`, `token` | `application`, `credentials` | `google-cloud-recipe-auth` |
| `SYN-ACR-09` | `oidc` | `gcp`, `google`, `cloud`, `github`, `workload`, `identity`, `federation`, `iam` | `identity`, `auth` | `google-cloud-recipe-auth` |
| `SYN-ACR-10` | `chips` | `cookie`, `cookies`, `samesite`, `browser`, `iframe`, `partitioned`, `401`, `403` | `partitioned`, `cookie` | `cookie-debugging` |
| `SYN-ACR-11` | `oom` | `node`, `javascript`, `js`, `heap`, `browser`, `memory`, `v8`, `devtools` | `memory`, `heap` | `memory-leak-debugging` |
| `SYN-ACR-12` | `uat` | `gsd`, `phase`, `milestone`, `roadmap`, `plan`, `audit`, `verify` | `gsd`, `audit` | `gsd-audit-uat`, `gsd-verify-work` |

*(Standard multi-word $n \ge 2$ phrase rules — e.g., `["floating", "element"] -> ["popover"]`, `["heap", "memory"] -> ["snapshot"]` — follow the same schema alongside these explicit acronym exceptions.)*

### 4.3 Gate Input Isolation in `E-2`
1. **Operational Gate (`E-2` Baseline):** External provider suppression, high-precision intent rules, **and** operational BM25 gate (`meta_active`, `consensus_active`) execute on **raw** `Q_0` (`q_tok_raw`) so `E-2` measures retrieval recall strictly under invariant gate inputs. Expanded `q_tok_expanded` is passed to retrieval ranking once the gate opens.
2. **Counterfactual Gate Telemetry:** Simultaneously score `q_tok_expanded` on `engine_meta`/`engine_full` and log `gate_active_expanded`, `top_m_sc_expanded`, and `top_f_sc_expanded` in telemetry. Enabling `q_tok_expanded` inside operational gating requires a separate explicit human amendment (`D6b`).

---

## 5. Conservative Verb-List Query Decomposition Grammar (`D2`)

Retains **Approach A (Unsplit Fallback)** for $M > 2$, ambiguous conjunctions, or nested clauses, with zero external NLP dependencies.

### 5.1 Closed Lexical Tables
- **Allowed Separators (longest-first match outside protected spans):**  
  `", and then "`, `" and then "`, `", then "`, `"; "`, `", and "`, `" as well as "`, `" while also "`, `" then "`, `" and "`, `", "` (exact regex: `r"(?:,\s+and\s+then\s+|,\s+and\s+|\s+and\s+then\s+|,\s+then\s+|\s+as\s+well\s+as\s+|;\s*|\s+while\s+also\s+|\s+then\s+|\s+and\s+|,\s+)"`).
- **Hard Unsplit Rejectors (return `M = 0` immediately):**
  1. Empty/whitespace input.
  2. Structural protection: quotes (`"`, `'`), backticks (`` ` ``), brackets/parens (`( ) [ ] { }`), URLs (`https?://`).
  3. Negation / exclusion markers: `\b(?:not|never|don't|do not|doesn't|cannot|can't|without|instead of|rather than|except|avoid)\b`.
  4. Causal / conditional / subordinate markers: `\b(?:if|unless|because|since|until|before|after)\b` or `\bwhile\b(?!\s+also\b)`.
- **Bounded Subject-First / Request Lead-In Prefixes (longest-first, stripped max once per clause for parser inspection only; `Q_0` untouched):**
  - *Clause 1 prefixes:* `could you please `, `would you please `, `can you please `, `i would like to `, `we would like to `, `i'd like to `, `we'd like to `, `help me to `, `help me `, `please `, `can you `, `could you `, `would you `, `i want to `, `i need to `, `we want to `, `we need to `, `let's `, `lets `.
  - *Clause 2 prefixes:* `please `, `also `, `then `, `i need to `, `we need to `, `i want to `, `we want to `.
- **Closed Verb Table (`32` Base Imperatives + Exact `32` `-ing` Gerund Map):**
  - *Base forms:* `analyze, audit, build, check, configure, convert, create, debug, decompile, deploy, diagnose, document, extract, fix, generate, inspect, migrate, monitor, optimize, plan, profile, read, recover, review, run, scan, search, troubleshoot, update, validate, verify, write`.
  - *Explicit `-ing` gerunds:* `analyzing, auditing, building, configuring, converting, creating, debugging, decompiling, deploying, diagnosing, documenting, extracting, fixing, generating, inspecting, migrating, monitoring, optimizing, planning, profiling, reading, recovering, reviewing, running, scanning, searching, troubleshooting, updating, validating, verifying, writing, checking`.
  - **Explicit Inflection Exclusion Guard:** `-ed` past/passive participles (`updated`, `configured`, `audited`) and `-s` plural/3sg forms (`tests`, `builds`, `checks`) are **excluded** from `ALLOWED_VERB_FORMS` because they routinely head noun phrases (`"review updated docs and configured tests"`).

### 5.2 Exact Clauses, `using`/`with`/`which` Handling, and Pseudocode
1. `using`, `with`, and `which` are **never** treated as separators (a single clause containing them remains unsplit unless an explicit separator splits two valid independent clauses).
2. A split is accepted iff:
   - Separator produces $N_{\text{parts}} \ge 2$ non-empty segments.
   - **Every** candidate segment begins (after optional single lead-in prefix strip) with a token in `ALLOWED_VERB_FORMS`, contains $\ge 2$ `tokenize()` tokens overall, and contains $\ge 1$ non-verb object token strictly *after* the leading verb (this automatically rejects shared-object bare verb pairs like `"read and write files"`).
   - Deduplicate segments by `frozenset(tokenize(segment))`.
   - If unique valid clause count $M_{\text{valid}} > 2$: return `M = 0` (`APPROACH_A_OVERFLOW`).
   - If unique valid clause count $M_{\text{valid}} \le 1$: return `M = 0` (`DEDUP_SINGLE`).
   - **Shared Trailing Tool Guard:** If the sole separator was bare `"and"` (not explicit `", and"`, `";"`, `"then"`, `"as well as"`, `"while also"`), AND Clause 2 contains `\b(using|with)\b` while Clause 1 does not contain `\b(using|with)\b` (e.g., `"Audit A and optimize B using Chrome DevTools"`), reject split conservatively (`AMBIGUOUS_SHARED_TOOL`, `M = 0`) because `"using Chrome DevTools"` may scope over both clauses. Conversely, explicit `", and"` / `";"` or tool-equipped Clause 1 splits (`M = 2`) while `"which"` inside either clause stays attached to its local clause.
   - Note: `Clause_1` and `Clause_2` are stored after stripping lead-in prefixes (without modifying `Q_0`), keeping `which`/`using`/`with` tails intact inside their respective clause.

### 5.3 Synthetic Parser Fixture Specification (14 Mandatory Unit Cases)

| ID | Input Query | Expected `M` | Expected Status / Reason | Principle Tested |
| :--- | :--- | :---: | :--- | :--- |
| `D2-01` | `"Audit WCAG contrast issues and optimize hero image LCP latency"` | `2` | `DECOMPOSED` (`audit...`, `optimize...`) | Standard two-predicate imperative |
| `D2-02` | `"Compare Cloud Spanner and BigQuery partitioning"` | `0` | `INVALID_CLAUSE` | Compound noun phrase protection |
| `D2-03` | `"Read and write local JSON files"` | `0` | `INVALID_CLAUSE` | Shared-object bare verbs (`"read"` has 0 object tokens) |
| `D2-04` | `"Audit auth without changing production cookies"` | `0` | `REJECT_MARKER` | Negative constraint (`without`) |
| `D2-05` | `"We need to audit accessibility compliance and debug heap snapshot leaks"` | `2` | `DECOMPOSED` (`audit...`, `debug...`) | Subject-first prefix handling (`Q_0` unchanged) |
| `D2-06` | `"Auditing keyboard focus traps while also debugging partitioned cookies"` | `2` | `DECOMPOSED` | Approved `-ing` gerunds + `"while also"` |
| `D2-07` | `"Review updated schema and configured workflows"` | `0` | `INVALID_CLAUSE` | `-ed` participle noun-phrase protection |
| `D2-08` | `"Audit ARIA modals using Chrome DevTools, and inspect session cookies which fail SameSite"` | `2` | `DECOMPOSED` | Legitimate clauses with `using`, `, and`, `which` |
| `D2-09` | `"Build a web extension using Chrome DevTools and Manifest V3"` | `0` | `INVALID_CLAUSE` | Single task + `using` + noun conjunction |
| `D2-10` | `"Audit accessibility and optimize LCP using Chrome DevTools"` | `0` | `AMBIGUOUS_SHARED_TOOL` | Conservative rejection of trailing shared tool over bare `and` |
| `D2-11` | `"Audit contrast, optimize LCP, and inspect cookies"` | `0` | `APPROACH_A_OVERFLOW` | $M > 2$ Approach A unsplit fallback |
| `D2-12` | `"Audit 'foo and bar' and debug cookies"` / ``"Audit `a and b` and debug c"`` | `0` | `REJECT_MARKER` | Quotes / backticks protection |
| `D2-13` | `"Check cookies while network panel records traffic"` | `0` | `SUBORDINATE_WHILE` | Subordinate bare `while` protection |
| `D2-14` | `"Check cookies and check cookies"` | `0` | `DEDUP_SINGLE` | Identical token-set deduplication |

---

## 6. Multi-Aspect Retrieval, NMARRF, Tie-Breaking, and Rule Integration (`D1`, `D3`, `D4`)

### 6.1 Per-Aspect Channel Fusion & Top-15 Depth (`D1`, `D4`)
For any split query ($M = 2$, aspects $A = [Q_0, q_1, q_2]$ with weights $w_0 = 1.0, w_1 = w_2 = w \in \{0.5, 0.8, 1.0\}$):
1. For each aspect $j \in \{0, 1, 2\}$, run BM25 (`meta`, `full`, `name`), retaining strictly `score > 0`. Deduplicate `doc_id` by keeping its highest score / best 1-based rank within each channel (`rank_1based` unique per `skill_id`), ensuring $|L_j| \le 15$ distinct skills.
2. Compute per-aspect unnormalized channel RRF (**zero rule bonus at aspect level**):
   $$S_{\text{ch}}(j, s) = \frac{1.0\,\mathbb{I}_{j,m}(s)}{60 + r_{j,m}(s)} + \frac{0.8\,\mathbb{I}_{j,f}(s)}{60 + r_{j,f}(s)} + \frac{1.2\,\mathbb{I}_{j,n}(s)}{60 + r_{j,n}(s)}$$
3. Sort by `(-S_ch(j, s), r_{j,m}(s) or 999999, s)` and slice `L_j = sorted_aspect[:15]` (log per-channel `Top-15` too).

### 6.2 Exact Rational NMARRF, Tie-Breaking (`D3`), and Normalized Rule Bonus `1/6` (`D1`)
Let $\mathcal{C}_{\text{union}} = \bigcup_{j=0}^{M} L_j$ (at most $45$ skills). Let $W_{\text{total}} = w_0 + \sum_{j=1}^{M} w_j$ (`sum` includes empty $L_j$ weights). Express $w_j$ exactly as `Fraction`: $1 \to F(1)$, $0.5 \to F(1,2)$, $0.8 \to F(4,5)$.
1. Lexical NMARRF score (exact `Fraction` to eliminate floating-point non-ties):
   $$\operatorname{Score}_{\text{NMARRF}}(s) = \frac{1}{W_{\text{total}}} \sum_{j=0}^{M} \frac{w_j\,\mathbb{I}_j(s)}{60 + R_j(s)} \in \left[0, \frac{1}{61}\right]$$
2. **Rule Candidate Injection & Normalized Bonus `B_rule = Fraction(1, 6)`:**
   - Compute `intent_skills` strictly on **raw** `Q_0`.
   - Candidate pool for final ranking: $\mathcal{C}_{\text{final\_pool}} = \mathcal{C}_{\text{union}} \cup \text{set}(\text{intent\_skills})$.
   - For $s \in \text{intent\_skills}$: $\operatorname{Score}_{\text{final}}(s) = \operatorname{Score}_{\text{NMARRF}}(s) + \frac{1}{6}$; otherwise $\operatorname{Score}_{\text{final}}(s) = \operatorname{Score}_{\text{NMARRF}}(s)$.
   - **Mathematical Verification of `1/6` vs `0.5`:**
     - In Router v4 channel RRF, $\max \text{Lexical}_{\text{v4}} = \frac{1.0 + 0.8 + 1.2}{61} = \frac{3}{61}$, and rule bonus is $0.5 = \frac{1}{2}$, yielding rule-to-lexical dominance ratio $\frac{1/2}{3/61} = \frac{61}{6} \approx 10.1667\times$.
     - Under NMARRF, $\max \operatorname{Score}_{\text{NMARRF}} = \frac{1}{61}$. Setting $B_{\text{rule}} = \frac{0.5}{1.0+0.8+1.2} = \frac{1}{6}$ yields exact dominance ratio $\frac{1/6}{1/61} = \frac{61}{6} \approx 10.1667\times$ (**1:1 scale invariant preservation of v4**), whereas `0.5` post-NMARRF inflates dominance by $3\times$ to $\frac{61}{2} = 30.5\times$.
     - Strict hierarchy guarantee: a zero-lexical rule hit scores $\frac{1}{6}$, beating even a rank-1-across-all-aspects non-rule candidate ($\frac{1}{61}$) by exact margin $\frac{1}{6} - \frac{1}{61} = \frac{55}{366} \approx 0.15027 > 0$. Multiple rule candidates stay cleanly ordered by their lexical NMARRF rank.
3. **Rule Suppression & Pre-Top-8 Filtering Order (`D1`):**
   Filter $\mathcal{C}_{\text{final\_pool}}$ using `Q_0` guardrails **before** slicing `[:8]`, without backfilling from outside $\mathcal{C}_{\text{final\_pool}}$:
   - Drop `sid in GSD_SKILLS` if `not has_gsd_intent(Q_0)`.
   - Drop `sid == "memory-leak-debugging"` if `is_embedded_non_js(Q_0)`.
   - Drop `sid in GCP_SKILLS` if `suppress_gcp(Q_0)`.
   *(Log pre-filter counterfactual `Top-8` alongside post-filter `Top-8` per Stage 5/6 telemetry.)*
4. **Deterministic Tie-Breaking (`D3` Proposed Amendment):**
   Sort survivors using exact key:
   $$\texttt{key}(s) = \bigl(-\operatorname{Score}_{\text{final}}(s),\; R_0(s) \text{ if } s \in L_0 \text{ else } 999999,\; s\bigr)$$
   Take `top8 = sorted_ids[:8]`. If empty (`gate_active=True`), emit `ABSTAIN`, `top8=[]`, `reason="ALL_CANDIDATES_SUPPRESSED"`.

### 6.3 Exact `M = 0` Behavior Distinction (`D1`)
- **In `E-0`, `E-1`, `E-2`, `E-4`:** Decomposition is inactive; uses full-list Router v4 channel RRF (`all positive scores`, rule `+0.5`) on each experiment's target engine variant.
- **In `E-3`, `E-5`, `E-6`, `E-7` when decomposition yields `M = 0` (unsplit or Approach A overflow):**
  - **Canonical `M = 0` V4-Parity Mode (Proposed Default):** Executes Router v4 channel RRF over all positive-score candidates + `+0.5` rule bonus + `Q_0` pre-Top-8 suppressors on the current experiment's engines. Guarantees zero regression on single-skill/unsplit queries vs `E-0`/`E-1`/`E-2`. *(Stage telemetry separately logs counterfactual `L_0[:15]` truncation.)*

### 6.4 Anchor-Starvation Risk Documentation (`D4`)
- **Retained Grid:** `w in {0.5, 0.8, 1.0}` with `K_pool = 15` (no unapproved change to grid or depth).
- **Exact Inequality:** Suppose $s_{\text{sec}}$ appears **only** in secondary list $L_1$ at rank $R_1 = 1$, while anchor list $L_0$ contains 15 anchor-only skills at $R_0 = 1..15$. Then:
  $$\operatorname{Score}(s_{\text{sec}}) > \operatorname{Score}(s_{\text{anc},15}) \iff \frac{w}{61} > \frac{1}{75} \iff w > \frac{61}{75} \approx 0.81333$$
  Therefore, for **$w = 0.5$** and **$w = 0.8$**, a rank-1 secondary-only skill scores **below rank 15 in $L_0$** and is pushed outside `Top-8` whenever $\ge 8$ surviving anchor-only candidates appear in $L_0$. Only $w = 1.0$ breaks anchor rank 15 dominance (beating $L_0$ ranks $1..15$? No: $1/61 > 1/75$, matching $L_0$ rank 1 with $R_0$ tie-break favoring anchor). Mandatory `E-3` telemetry must log `secondary_only_starvation_count` per `w`.

---

## 7. Hierarchical GSD Routing Contract (`D7`)

### 7.1 Verified Catalog Partition (`68` GSD / `27` General)
Verified against `skill_metadata_router_v4.json` ($N=95$) and `TheCommandmentRouterV4.GSD_SKILLS`:
- **GSD Partition ($\mathcal{F}_{\text{GSD}}$):** Exact `68` skills (`GSD_SKILLS` lines 129–149 of `the_commandment_router_v4.py`); `0` missing from canonical catalog; `0` unassigned `gsd*` skills outside `GSD_SKILLS`.
- **General Partition ($\mathcal{F}_{\text{GEN}}$):** Exact remaining `27` skills (`N_GEN = 27`).

### 7.2 Partitioned BM25 & Cross-Partition Family Merge (`E-4` & `E-5`)
1. **Gating Invariant:** During `E-4`, the global unpartitioned `Q_0` gate (`Section 8`) runs unchanged on global indexes to isolate hierarchy from gate shifts. Family selector executes on `Q_0`: `has_gsd_intent` (v4 substring predicate at [the_commandment_router_v4.py#L350](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L350)).
2. **Independent Local Indexing (Zero Cross-Partition Raw BM25 Comparison):**
   Fit separate deduplicated `meta` ($27$/$68$), `full` ($27$/$68$), and `name` ($27$/$68$) BM25 engines per family with partition-local $N$, $\text{df}$, and $\text{avgdl}$. **Raw BM25 scores from $\mathcal{F}_{\text{GEN}}$ and $\mathcal{F}_{\text{GSD}}$ are never compared or thresholded together.**
3. **Family Selection, Flood Prevention & Merge (`E-4` Single-Aspect Mode):**
   - **If `not has_gsd_intent(Q_0)`:** Query $\mathcal{F}_{\text{GEN}}$ only ($27$ skills). Fuse positive local channel ranks with weights `1.0 / 0.8 / 1.2`.
   - **If `has_gsd_intent(Q_0)`:** Query both $\mathcal{F}_{\text{GSD}}$ and $\mathcal{F}_{\text{GEN}}$ independently to form top-15 local channel-fused lists $L_{\text{gsd}}$ (unique IDs) and $L_{\text{gen}}$ (unique IDs).
     - *Flood Prevention Formula:* Fuse $L_{\text{gsd}}$ and $L_{\text{gen}}$ strictly via weighted rank reciprocal without cross-partition BM25 comparison, using asymmetric family prior weights $w_{\text{gsd}} = 1.0,\; w_{\text{gen}} = 0.5$:
       $$S_{\text{fam}}(s) = \frac{1.0\,\mathbb{I}_{\text{gsd}}(s)}{60 + r_{\text{gsd}}(s)} + \frac{0.5\,\mathbb{I}_{\text{gen}}(s)}{60 + r_{\text{gen}}(s)}$$
       So $\mathcal{F}_{\text{GEN}}$ rank #1 ($\frac{0.5}{61} = \frac{1}{122}$) ranks below $\mathcal{F}_{\text{GSD}}$ ranks $1..62$ ($\ge \frac{1}{122}$), suppressing spurious general-skill flooding on pure GSD queries while keeping genuine multi-skill general matches recoverable below GSD hits. *(Note: rule bonus and `Q_0` suppressors follow `E-4` M=0 / `E-5` NMARRF rules.)*
4. **Irreversible Family Exclusion Telemetry:** Because `has_gsd_intent` relies on 8 substrings, `E-4`/`E-5` must log **`family_boundary_miss_count`**: any required GSD skill missed on a prompt where `has_gsd_intent(Q_0) == False` (including counterfactual partitioned GSD retrieval score).
5. **Exact `E-5` Composite Integration:**
   - Gate evaluates global `Q_0` engines (enriched metadata in `meta` if `E-1` passed, global `full`).
   - For each active aspect $j \in \{0..M\}$: build partitioned channel-fused $L_{j,\text{gen}}$ (and $L_{j,\text{gsd}}$ if `has_gsd_intent(Q_0)`), merge into a single **per-aspect ranked `Top-15` list $L_j$** using `S_fam(s)` (`w_gsd=1.0, w_gen=0.5`), then feed `L_0..L_M` into Section 6 NMARRF (`+ 1/6` `Q_0` rule bonus) + `Q_0` suppressors.

---

## 8. Frozen Gate Semantics & `E-6` Recalibration (`E-0`..`E-6`)

Matches [the_commandment_router_v4.py#L315-L374](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L315-L374):
1. Check `suppress_gcp(Q_0)` and `intent_skills = _detect_intent_rules(Q_0.lower())`. If `suppress_gcp and not [s for s in intent_skills if s not in GCP_SKILLS]`: return `ABSTAIN` (`EXTERNAL_PROVIDER_UNSUPPORTED`).
2. Score `Q_0` against global `meta` and `full` engines:
   - `rule_active = len(intent_skills) > 0`
   - `meta_active = (top_m_sc >= tau_meta)` (`9.0` frozen in `E-0`..`E-5`)
   - `consensus_active = (top1_m == top1_f) and (top_m_sc >= 6.0) and (top_f_sc >= full_consensus_min)` (`12.0` frozen in `E-0`..`E-5`)
3. Apply `Q_0` guardrails (`is_embedded_non_js` on `top1_m == "memory-leak-debugging"`, `not has_gsd_intent` on `top1_m in GSD_SKILLS`) disabling `meta_active` and `consensus_active`.
4. `gate_active = rule_active or meta_active or consensus_active`. If `False`: return `ABSTAIN`, `top8=[]`, `reason="GATE_CLOSED"`. **Sub-aspects never open a closed gate.**
5. **`E-6` Bounded Scalar Grid (6 Configs Total):**  
   `tau_meta` $\in \{9.0, 8.0, 7.5\} \times$ `full_consensus_min` $\in \{12.0, 8.0\}$; `consensus_meta_min` fixed at `6.0`. No adaptive expansion and no aspect gating in primary `E-6`.

---

## 9. Scorer, Metrics, Stage Telemetry & Canonical Latency Harness (`D8`)

### 9.1 Binding Scorer & Invariant Contract (Aligned with Protocol v5 Amendment 1)
For any evaluated prompt $p$:
$$\operatorname{activation}(p) \iff \text{gate\_active}(p) \lor (|\text{top8}(p)| > 0)$$
- **Mandatory Gates:**
  1. **Macro Recall@8:** $\frac{1}{|\mathcal{P}_{\text{req}}|} \sum_{p \in \mathcal{P}_{\text{req}}} \frac{|\mathcal{S}_p \cap \text{top8}(p)|}{|\mathcal{S}_p|} \ge 90.0\%$ (exact arithmetic; on `Dev-Ext v1` $N_{\text{req}}=60$).
  2. **Negative-Control FPR:** $\frac{|\{p \in \mathcal{P}_{\text{neg}} \mid \operatorname{activation}(p)\}|}{|\mathcal{P}_{\text{neg}}|} \le 10.0\%$ (`<= 6 / 65` on `Dev-Ext v1`).
  3. **Capability-Gap Injection Rate:** $\frac{|\{p \in \mathcal{P}_{\text{cap\_gap}} \mid \operatorname{activation}(p)\}|}{|\mathcal{P}_{\text{cap\_gap}}|} == 0.0\%$ (`0 / 15` on `Dev-Ext v1`).
  4. **Latency (`P95`):** `<= 50.0 ms` under binding Protocol v5 (`< 50.0 ms` strict proposed boundary in Amendment `D8c`).
- **Contractual Invariant Checks:**
  - `not gate_active(p) and len(top8(p)) > 0` $\implies$ **`HARD_INVARIANT_VIOLATION` (`FAIL_INVALID_RUN`)**.
  - `gate_active(p) and len(top8(p)) == 0`: Permitted only when `reason == "ALL_CANDIDATES_SUPPRESSED"`; **counted as `activation(p) == True` in both FPR and CapGap**, and logged under diagnostic counter `gate_open_empty_shortlist`.
- **Supplementary Metrics & Diagnostics:** `CMSR@8`, `Coverage@8`, `CPRR@8` (cross-provider, excluded from `P_req`), `CPFPR`, per-stage recall (`1_lexical`, `2_dense_empty`, `3_raw_union`, `4_full_fused_union`, `5_raw_top8_counterfactual`, `6_gated_counterfactual`, `7_final_top8`), `secondary_only_starvation_count`, `family_boundary_miss_count`, and raw vs expanded `Q_0` gate telemetry. Stage monotonicity across Stages 5–7 is **not** asserted because `Q_0` pre-Top-8 suppressors intentionally recover lower-ranked un-suppressed skills.

### 9.2 Frozen Canonical 8,000-Invocation Latency Harness
Reconciles [Protocol v5#L280-L295](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md#L280-L295), [benchmark_latency_v2.py#L96-L144](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/benchmark_latency_v2.py#L96-L144), and [run_latency_benchmark_v4_verify.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/scratch/run_latency_benchmark_v4_verify.py):
- **Executable & Host:** `C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe` (Python `3.14.x`), Windows AMD64, single thread.
- **Cold-Start Init:** Time `__init__()` (disk JSON loads + BM25 index fit) separately; excluded from per-query timings.
- **Warmup:** 1 full untimed pass over all 80 prompts of `phase2_tuning_prompts_frozen_v1.jsonl` (80 warmup calls).
- **Timed Loop:** Call `gc.disable()`, execute 100 consecutive passes $\times 80$ prompts = `8,000` timed `router.route(q)` calls wrapped with `t0 = time.perf_counter_ns(); ...; t1 = time.perf_counter_ns()`, store `(t1 - t0) / 1_000_000.0`, then call `gc.enable()` and `gc.collect()`.
- **Exact 0-Based Quantiles on Sorted Array `L_sorted` (length `8000`, fixing `L_sorted[8000]` erratum):**
  `P50 = L_sorted[4000]`, `P90 = L_sorted[7200]`, `P95 = L_sorted[7600]`, `P99 = L_sorted[7920]`, `Max = L_sorted[7999]`.

---

## 10. Phased Experimental Procedure (`E-0` through `E-7`) & Selection Rules

| Run | Dataset | Fixed Gate | Independent Variable | Proposed Selection / Tie-Break (`PROPOSED`) |
| :--- | :--- | :--- | :--- | :--- |
| **E-0** | Dev Pool (`N=370`, `N_req=154`) | Frozen v4 | Instrumented v4 baseline | Zero behavioral diff vs `TheCommandmentRouterV4` |
| **E-1** | Dev Pool (`N=370`) | Frozen v4 | Enriched `engine_meta` (95 skills) | Keep iff `CapGap==0`, `FPR<=10%`, `Macro>=E0`, `LexCR_macro` improves |
| **E-2** | Dev Pool (`N=370`) | Frozen v4 (raw `Q_0`) | Synonym table (`Q_0` expanded ranking) | Same safety + `Macro>=E0` + `LexCR_macro` improves (log expanded gate separately) |
| **E-3** | Dev Pool (`N=370`) | Frozen v4 | `D2` parser + NMARRF `w in {0.5, 0.8, 1.0}` | Same safety + `Macro>=E0` + multi-skill macro improves; tie: `Macro desc, FPR asc, CMSR desc, w asc` |
| **E-4** | Dev Pool (`N=370`) | Frozen v4 | `D7` 2-family partitioned BM25 | Same safety + `Macro>=E0` + non-GSD macro improves |
| **E-5** | Dev Pool (`N=370`) | Frozen v4 | Incremental composition in order `E1->E2->E3->E4` | Reject composite if worse than best eligible single candidate |
| **E-6** | Dev Pool (`N=370`) | Tuned scalar | `{9.0, 8.0, 7.5} x {12.0, 8.0}` | Among feasible configs: `Macro desc, FPR asc, CMSR desc, unchanged_first, config_id asc` |
| **E-7** | `Dev-Ext v1` (`N=150`, `N_req=60`) | Frozen from E-6 | Single-shot blind qualification | Pass all 4 mandatory gates simultaneously; stop immediately if failed (no tuning) |

---

## 11. Planned Module Layout & Public Output Contract

Upon `AUTH-04` + `AUTH-05` approval only (isolated from v4):
`the_commandment_router_v5.py`, `v5_decomposition.py`, `v5_retrieval.py`, `v5_metadata.py`, `v5_synonyms.py`, `v5_experiment_config.json`, `test_router_v5_synthetic.py`, `score_router_v5.py`, `benchmark_latency_v5.py`. Public `route(query_text: str) -> dict` preserves exact keys `{"decision", "top8", "effective_score", "gate_active", "reason"}`; structured telemetry emits via optional separate `diagnostics` argument/sink so hook schema remains identical.
