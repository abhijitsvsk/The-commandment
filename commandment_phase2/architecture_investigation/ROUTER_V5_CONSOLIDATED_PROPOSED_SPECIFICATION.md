# The Commandment — Router v5 Consolidated Proposed Specification (Revision 2)

**Document Status:** `PROPOSED — AWAITING HUMAN APPROVAL` (Final Corrected Candidate Specification)  
**Audit Trail:** Preserves Revision 1 verbatim at [ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md) (`SHA-256: 0d228f6beb6969e98d85131e0f8255c1f6f07f885b0d94f75f703641ebbafaf5`).  
**Authorization Posture:** **DOES NOT AUTHORIZE IMPLEMENTATION OR EXECUTION.** Active governance remains [Decision Log v56](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) and [Manifest v58](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json). Drafts [Decision Log v57](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v57.md) and [Manifest v59](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v59.json) remain unapproved proposals. `AUTH-01`..`AUTH-11` stage numbering from [Master Audit v3](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L383-L399) is strictly preserved.  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json)).  
**Governing Companion Documents:**  
- [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md)  
- [ROUTER_V5_FINAL_CORRECTION_REPORT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_FINAL_CORRECTION_REPORT.md)

---

## 1. Scope, Research Direction (`D9`), and Runtime Constraints

1. **Primary Candidate Track (`D9` / `AMD-D9-A`):** Retain the `AUTH-01`-approved Router v5 architecture (Family E.1: fielded metadata enrichment, domain-scoped synonym expansion, conservative multi-aspect BM25 + NMARRF retrieval, hierarchical GSD partitioning, and frozen Router v4 `Q_0` gating for `E-0`..`E-5`, followed by bounded scalar `Q_0` gate recalibration in `E-6`) as the sole primary experimental candidate for `E-0`..`E-7`.
2. **Separate Research Track (`Track B`):** SkillRouter-inspired architectural changes proposed in [ROUTER_V5_FEASIBILITY_AND_ARCHITECTURE_DECISION.md](file:///d:/Z_shared/Gravity%20needs/decide/ROUTER_V5_FEASIBILITY_AND_ARCHITECTURE_DECISION.md#L58-L63) (decoupled aspect-level gating, Approach C `M > 2` clause retention, open predicate parsing) remain on a separate unapproved research track outside this specification.
3. **Gate Ceiling Non-Invariance:** The historical `87.50%` gate-induced ceiling measured under Router v4 metadata (`mean = 17.87` tokens/skill) is **not mathematically invariant** once `E-1` metadata enrichment or `E-2` synonym expansion alters query-document score distributions.
4. **Hard Environment & Dependency Invariants:**
   - **Runtime:** Python `3.14` (`C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe`, verified `3.14.2` on Windows AMD64), **standard library only** at runtime and in benchmarks, single-threaded local CPU execution, zero network calls, zero external APIs, zero vector databases or runtime ML models, zero runtime file writes inside `route()`.
   - **Immutability:** [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) (`SHA-256: 71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51`) remains untouched.

---

## 2. Baseline Engine (`E-0`) & Exact Router v4 Contracts (`AMD-D1-B`)

Experiment `E-0` preserves Router v4 behavior verbatim on identical inputs, indexes, parameters, and ranking logic.

### 2.1 Tokenization & Okapi BM25 Engine
Matches [the_commandment_router_v4.py#L34-L118](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L34-L118):
- **Tokenizer (`tokenize(text)`):** Lowercase input text, extract `\b[a-zA-Z0-9_\-\.]{2,}\b`, strip `[^a-z0-9]` per token, drop `len(c) < 2` or `c in STOP_WORDS` (`174`-word closed set).
- **Okapi BM25 (`k1 = 1.2`, `b = 0.75`):**
  $$\text{IDF}(t) = \ln\!\left(1 + \frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right), \qquad \text{Score}(Q, i) = \sum_{\substack{t \in \text{set}(Q_{\text{tok}}) \\ \text{tf}_{i}(t) > 0}} \text{IDF}(t) \cdot \frac{\text{tf}_{i}(t)\,(k_1 + 1)}{\text{tf}_{i}(t) + k_1\!\left(1 - b + b\,\frac{\text{dl}_i}{\text{avgdl}}\right)}$$
  Empty/all-empty corpora never divide by zero (`tf > 0` short-circuit). Round via `round(score, 4)` before Python's stable descending sort.

### 2.2 Baseline `97/95` Corpus Asymmetry Preservation
Per [the_commandment_router_v4.py#L181-L206](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L181-L206), global unpartitioned engines use:
- `engine_full` ($N = 97$ records from [profiles.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json), retaining duplicates `contextguard` and `retrieving-developer-knowledge`),
- `engine_name` ($N = 97$ records from `profiles.json`),
- `engine_meta` ($N = 95$ deduplicated keys from [skill_metadata_router_v4.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/indexes/skill_metadata_router_v4.json)).
Experiments `E-0`, `E-1`, `E-2`, and `E-3` preserve this `97/95` asymmetry unchanged on global engines so `E-3` does **not** introduce an unintended corpus deduplication intervention alongside aspect decomposition. Only hierarchical partitioning (`D7` in `E-4`/`E-5`) operates on the disjoint `95`-skill unique partition (`68` GSD / `27` General) as part of its own explicitly specified intervention.

---

## 3. Canonical Catalog Resolution & Enriched Metadata Contract (`AMD-D5-A`)

### 3.1 Verified Duplicate & Missing-Path Inventory
Read-only audit of [profiles.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/profiles.json) (`97` entries, `95` unique IDs):

| Skill ID | Index | Category | `SKILL.md` Path | Disk Exists | Disk SHA-256 | Canonical `E-1`+ Source |
| :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| `contextguard` | `0` | `global` | `C:\Users\jithu\.gemini\config\skills\contextguard\SKILL.md` | **No** | `None` | **EXCLUDED** |
| `contextguard` | `86` | `plugin:contextguard` | `C:\Users\jithu\.gemini\config\plugins\contextguard\skills\contextguard\SKILL.md` | **Yes** | `dbbe69eb27eeaf6c5de07a97d906ceb1a140d1cd488a19ce8e370e51f6ccd16c` | **CANONICAL** |
| `retrieving-developer-knowledge` | `92` | `plugin:google-cloud-developer` | `C:\Users\jithu\.gemini\config\plugins\google-cloud-developer\skills\retrieving-developer-knowledge\SKILL.md` | **Yes** | `c3d991be534984082d6f6232b3cc213c9f94556ccee2657b527f95dc427be0a1` | **EXCLUDED** (v1.0.2) |
| `retrieving-developer-knowledge` | `93` | `plugin:google-developer-knowledge` | `C:\Users\jithu\.gemini\config\plugins\google-developer-knowledge\skills\retrieving-developer-knowledge\SKILL.md` | **Yes** | `09857614ec0d330e84b9127cf996b9718140ff5533e9c9356ad69f9d75a68a83` | **CANONICAL** (v1.0.3) |

All other `93` skill IDs are unique in `profiles.json` and exist on disk (`96 / 97` total paths; `95 / 95` canonical skills verified on disk).

### 3.2 Canonical Selection, Schema, Serialization & Anti-Leakage Rules
- **Canonical Selection (`N = 95`):** Filter duplicates to `os.path.exists(path) == True`, then match `skill_metadata_router_v4.json["skills"][sid]["category"]` (tie-break: highest index). Never modify `E-0` baseline inputs.
- **Authoring Source:** Strictly canonical `SKILL.md` files (`source_path`, `source_sha256`, `line_ranges`, `excluded_duplicate_sources`); zero historical confirmation failures or restricted datasets permitted.
- **Serialization (`skill_metadata_router_v5.json`):** Keep `v4_tokens = skill_metadata_router_v4[sid]["refined_tokens"]` verbatim as prefix, concatenate `canonical_name`, `domain_category`, `core_capabilities`, qualified `user_action_verbs` (no bare `GENERIC_STOP_VERBS`), and `technical_aliases`, tokenize via `tokenize()`, append only unseen tokens in first-seen order (`50–80` descriptive range, no padding/truncation). **`anti_triggers` remain audit-only** (never serialized or used as suppressors).
- **`E-1` Refit Isolation:** Refit **only** `engine_meta` ($N = 95$); leave `engine_full` ($N = 97$) and `engine_name` ($N = 97$) unchanged.

---

## 4. Frozen Synonym Matching & Domain-Anchored Acronym Contract (`AMD-D6-A`, `AMD-D6-B`)

### 4.1 Exact Left-to-Right Matching Policy (`v5_synonyms.json`)
Synonym rules operate on `stream = re.findall(r"[a-z0-9]+", query_text.lower())`, with `raw_toks = tokenize(query_text)` and `anchor_universe = set(stream) | set(raw_toks)`:
1. **Dictionary Preconditions:** Every rule entry requires:
   - non-empty `rule_id` and `trigger` tuple (`len >= 2`, OR in the closed `SYN-ACR-01..12` exception table),
   - non-empty `domain_anchors` set (`len >= 1`), **evaluated with OR semantics**: satisfied iff `bool(rule["domain_anchors"] & anchor_universe)`,
   - `append_tokens` list (`len <= 2`) where every token $t$ passes exact v4 tokenizer invariance: `tokenize(t) == [t]` (`len(t) >= 2`, alphanumeric, not in `STOP_WORDS`),
   - authoritative `SKILL.md` provenance (`skill_id`, `source_path`, `source_sha256`, `line_ranges`). Zero leakage-derived entries.
2. **Exact Single-Pass Scan Order (Position-Outer Left-to-Right):**
   ```python
   fired_rules = set()
   existing_set = set(raw_toks)
   appended = []
   i = 0
   n = len(stream)
   while i < n:
       eligible = [
           (len(r["trigger"]), r["rule_id"], r)
           for r in rules
           if r["rule_id"] not in fired_rules
           and i + len(r["trigger"]) <= n
           and tuple(stream[i : i + len(r["trigger"])]) == r["trigger"]
           and bool(r["domain_anchors"] & anchor_universe)  # OR semantics
       ]
       if eligible:
           eligible.sort(key=lambda x: (-x[0], x[1]))  # longest trigger, then ascending rule_id
           best_len, best_id, best_rule = eligible[0]
           fired_rules.add(best_id)
           for tok in best_rule["append_tokens"]:
               if tok not in existing_set:
                   existing_set.add(tok)
                   appended.append(tok)
           i += best_len  # consume matched span completely
       else:
           i += 1
   q_tok_expanded = raw_toks + appended  # never recursively scanned
   ```
   This guarantees: left-to-right determinism, longest-at-position selection, `rule_id` ascending tie-break, non-overlapping span consumption, at-most-once firing per `rule_id`, and zero recursive expansion of appended tokens.

### 4.2 Enumerated Single-Token Acronym Exceptions (Proposed Amendment `AMD-D6-A`)
Permitted **only** for the following 12 closed rules verified against canonical `profiles.json` descriptions, strictly gated by OR domain anchors (`append_tokens` pre-validated against `tokenize()`):

| Rule ID | Trigger | OR Domain Anchors (`>= 1` in query) | Appended (`<= 2`) | Grounded Canonical Skill |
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

### 4.3 Mandatory Synthetic Synonym Fixtures (`SYN-01`..`SYN-05`)

| ID | Input Stream / Scenario | Expected Result | Verified Invariant |
| :--- | :--- | :--- | :--- |
| `SYN-01` | Overlapping triggers (`i=0` len-2 `("foo","bar")` overlaps `i=1` len-3 `("bar","baz","qux")`, anchor `"web"`) | Fires `R01_SHORT_LEFT`, skips overlapping `R02` | Left-to-right position-outer span consumption |
| `SYN-02` | Equal-length tie at `i=1` (`("core","web")` matched by `R03_TIE_B` and `R04_TIE_A`) | Fires `R03_TIE_B` on first occurrence | Deterministic `rule_id` ascending tie-break |
| `SYN-03` | Repeated trigger (`"lcp core web core web"`) | `R03_TIE_B` fires once on first span; never twice | At-most-once firing per `rule_id` |
| `SYN-04` | Missing anchor (`"Check IAM roles"` without GCP/cloud/auth anchor) | Appends `[]`, `fired_ids == []` | Domain-anchor OR gate blocks generic trigger |
| `SYN-05` | Chained rule (`R1` appends `"accessibility"`, `R2` triggers on `"accessibility"`) | `R2` does NOT fire | Non-recursive single-pass expansion |

### 4.4 Raw-`Q0` Operational Gating (`AMD-D6-B`)
Operational external-provider suppression, intent rules, guardrails, and BM25 gate thresholds (`meta_active`, `consensus_active`) execute on **raw** `Q_0` in `E-2` baseline. Expanded `q_tok_expanded` drives retrieval passes and separate counterfactual gate telemetry (`gate_active_expanded`, `top_m_sc_expanded`, `top_f_sc_expanded`). Switching operational gating to expanded `Q_0` requires explicit subsequent approval.

---

## 5. Conservative Parser Grammar & Corrected Precedence Contract (`AMD-D2-A`)

Retains **Approach A (Unsplit Fallback)** for $M > 2$ and unresolved ambiguity, keeping original raw `Q_0` unchanged and requiring zero external NLP dependencies.

### 5.1 Closed Lexical & Contraction Tables
- **Allowed Separators:**  
  `SEPARATORS_RE = r"(?:,\s+and\s+then(?=\s|$)|,\s+and(?=\s|$)|\s+and\s+then(?=\s|$)|,\s+then(?=\s|$)|\s+as\s+well\s+as(?=\s|$)|;\s*|\s+while\s+also(?=\s|$)|\s+then(?=\s|$)|\s+and(?=\s|$)|,\s*)"`
- **Structural Rejectors (non-apostrophe):** `r'["`()\[\]{}]|https?://'`
- **Approved Apostrophe Contractions vs Actual Single-Quoted Spans:**
  - *Whitelisted intra-word contractions/possessives masked before stray-apostrophe inspection:*  
    `\b(?:i'd|we'd|let's|don't|doesn't|can't|won't|isn't|aren't|haven't|hasn't|shouldn't|wouldn't|couldn't)\b` and `\b[a-z0-9]+'s\b`.
  - *Single-quoted span detector (runs BEFORE masking):*  
    `SINGLE_QUOTED_SPAN_RE = r"(?:^|(?<=[\s(\[{,;:=]))'[^'\n]+'(?=$|[\s)\]},;:.?!])"`
  - Any string matching `SINGLE_QUOTED_SPAN_RE` **or** retaining a stray `'` after masking whitelisted contractions/possessives is rejected as `REJECT_QUOTED_SPAN`.
- **Negation / Exclusion:** `\b(?:not|never|don't|do not|doesn't|cannot|can't|won't|without|instead of|rather than|except|avoid)\b`
- **Subordinate Markers:** `\bwhile\b(?!\s+also\b)` (`SUBORDINATE_WHILE`), `\b(?:if|unless|because|since|until|before|after)\b` (`REJECT_SUBORDINATE`).
- **Lead-In Prefixes (longest-first, stripped max once per clause for parser inspection only):**
  - *Clause 1:* `could you please `, `would you please `, `can you please `, `i would like to `, `we would like to `, `i'd like to `, `we'd like to `, `help me to `, `help me `, `please `, `can you `, `could you `, `would you `, `i want to `, `i need to `, `we want to `, `we need to `, `let's `, `lets `.
  - *Clause 2:* `please `, `also `, `i need to `, `we need to `, `i want to `, `we want to `.
- **Closed Verb Table (`32` base imperatives + `32` explicit `-ing` gerunds; excludes `-ed`/`-s`):**  
  *Base:* `analyze, audit, build, check, configure, convert, create, debug, decompile, deploy, diagnose, document, extract, fix, generate, inspect, migrate, monitor, optimize, plan, profile, read, recover, review, run, scan, search, troubleshoot, update, validate, verify, write`.  
  *Gerunds:* `{analyzing, auditing, building, checking, configuring, converting, creating, debugging, decompiling, deploying, diagnosing, documenting, extracting, fixing, generating, inspecting, migrating, monitoring, optimizing, planning, profiling, reading, recovering, reviewing, running, scanning, searching, troubleshooting, updating, validating, verifying, writing}`.

### 5.2 Exact Evaluation & Reason-Code Precedence Order
1. **Preprocessing (`EMPTY`):** Strip outer whitespace; if empty -> `(UNSPLIT, M=0, "EMPTY")`. Collapse internal whitespace runs in `low = re.sub(r"[ \t\r\n]+", " ", raw.lower())`. Keep `Q_0 = raw` untouched.
2. **Non-Apostrophe Structural Guard (`REJECT_STRUCTURAL`):** Double quotes, backticks, brackets/parens, or `http(s)://` -> `(UNSPLIT, M=0, "REJECT_STRUCTURAL")`.
3. **Single-Quoted Span Guard (`REJECT_QUOTED_SPAN`):** `SINGLE_QUOTED_SPAN_RE` or unmasked `'` -> `(UNSPLIT, M=0, "REJECT_QUOTED_SPAN")`.
4. **Negation Guard (`REJECT_NEGATION`):** Positive match on `NEGATION_RE` -> `(UNSPLIT, M=0, "REJECT_NEGATION")`. (Note: `"Don't ..."` cleanly passes Step 3 and halts here!)
5. **Subordinate Guard (`SUBORDINATE_WHILE` before `REJECT_SUBORDINATE`):** Unaccompanied `while` -> `(UNSPLIT, M=0, "SUBORDINATE_WHILE")`; other conditional/causal markers -> `(UNSPLIT, M=0, "REJECT_SUBORDINATE")`.
6. **Separator Detection & Empty-Clause Check (`NO_SEPARATOR` -> `EMPTY_CLAUSE`):** No separator -> `NO_SEPARATOR`; split `parts = SEPARATORS_RE.split(low)`; if any `not p.strip()` -> `(UNSPLIT, M=0, "EMPTY_CLAUSE")`.
7. **Per-Clause Validation (`INVALID_CLAUSE`):** For every segment in `parts`: strip Clause-1 or Clause-2 prefix once, strip trailing `[.?!]+`, assert `words[0] in ALLOWED_VERB_FORMS`, `len(tokenize(c)) >= 2`, and `>= 1` non-verb token strictly *after* `words[0]`. Any failure -> `(UNSPLIT, M=0, "INVALID_CLAUSE")`.
8. **Deduplication, Approach A Overflow, & Shared Trailing Tool Guard:**
   - Deduplicate preserving first order via `frozenset(tokenize(c))`.
   - If `len(unique_clauses) <= 1` -> `(UNSPLIT, M=0, "DEDUP_SINGLE")`.
   - If `len(unique_clauses) > 2` -> `(FALLBACK_UNSPLIT, M=0, "APPROACH_A_OVERFLOW")`.
   - If `len(seps_found) == 1` and `seps_found[0].strip() == "and"` and `\b(using|with)\b` occurs in Clause 2 without appearing in Clause 1 -> `(UNSPLIT, M=0, "AMBIGUOUS_SHARED_TOOL")`. (`which`/`using`/`with` inside explicit independent clauses are preserved cleanly.)
   - Otherwise emit `(DECOMPOSED, M=2, [c1_clean, c2_clean], "TWO_INDEPENDENT_CLAUSES")`.

### 5.3 Mandatory Parser Fixtures (`D2-01`..`D2-21`)

| ID | Input Query | `M` | Exact Reason Code | Case Covered |
| :--- | :--- | :---: | :--- | :--- |
| `D2-01` | `"Audit WCAG contrast issues and optimize hero image LCP latency"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Baseline dual-imperative |
| `D2-02` | `"Compare Cloud Spanner and BigQuery partitioning"` | `0` | `INVALID_CLAUSE` | Compound noun conjunction |
| `D2-03` | `"Read and write local JSON files"` | `0` | `INVALID_CLAUSE` | Shared-object bare verbs |
| `D2-04` | `"Audit auth without changing production cookies"` | `0` | `REJECT_NEGATION` | Exclusion marker |
| `D2-05` | `"We need to audit accessibility compliance and debug heap snapshot leaks"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Subject-first construction |
| `D2-06` | `"Auditing keyboard focus traps while also debugging partitioned cookies"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Approved `-ing` gerunds + `while also` |
| `D2-07` | `"Review updated schema and configured workflows"` | `0` | `INVALID_CLAUSE` | Excluded `-ed` participle noun phrase |
| `D2-08` | `"Audit ARIA modals using Chrome DevTools, and inspect session cookies which fail SameSite"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Clauses with `using`, `, and`, `which` |
| `D2-09` | `"Build a web extension using Chrome DevTools and Manifest V3"` | `0` | `INVALID_CLAUSE` | Single task + `using` + noun conjunction |
| `D2-10` | `"Audit accessibility and optimize LCP using Chrome DevTools"` | `0` | `AMBIGUOUS_SHARED_TOOL` | Ambiguous shared trailing tool on bare `and` |
| `D2-11` | `"Audit contrast, optimize LCP, and inspect cookies"` | `0` | `APPROACH_A_OVERFLOW` | $M > 2$ Approach A fallback |
| `D2-12` | ``"Audit `a and b` and debug c"`` | `0` | `REJECT_STRUCTURAL` | Backtick / structural guard |
| `D2-13` | `"Check cookies while network panel records traffic"` | `0` | `SUBORDINATE_WHILE` | Bare subordinate `while` |
| `D2-14` | `"Check cookies and check cookies"` | `0` | `DEDUP_SINGLE` | Identical token-set dedup |
| `D2-15` | `"I'd like to audit accessibility and optimize LCP"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Contraction prefix `i'd like to` |
| `D2-16` | `"We'd like to inspect cookies and debug heap leaks"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Contraction prefix `we'd like to` |
| `D2-17` | `"Let's validate contrast and check metrics"` | `2` | `TWO_INDEPENDENT_CLAUSES` | Contraction prefix `let's` |
| `D2-18` | `"Audit 'foo and bar' and debug cookies"` / `"Audit 'unclosed and debug"` | `0` | `REJECT_QUOTED_SPAN` | Actual single quotes & stray apostrophe |
| `D2-19` | `"Don't audit accessibility and debug cookies"` | `0` | `REJECT_NEGATION` | Negation contraction `don't` |
| `D2-20` | `"Do not audit 'foo' while monitoring logs"` vs `"Do not check cookies while panel records"` | `0` | `REJECT_QUOTED_SPAN` / `REJECT_NEGATION` | Strict precedence: Structural > Quoted > Negation > While |
| `D2-21` | `"Audit cookies and "` / `"; audit cookies"` / `"Audit cookies,, optimize LCP"` | `0` | `EMPTY_CLAUSE` | Empty / dangling clause handling |

---

## 6. Routing Matrix, NMARRF Fusion, Tie-Breaking, and Rule Integration (`AMD-D1-A`, `AMD-D1-B`, `AMD-D3-A`, `AMD-D4-A`)

### 6.1 Complete Experiment Routing Matrix (`E-0`..`E-7`, `M=0` & `M=2`)
Resolves prior inconsistency between unsplit routing and hierarchy (`M=0` when hierarchy is enabled MUST retain hierarchy rather than reverting to global retrieval). Algorithmic parity holds strictly between two runs iff inputs, corpus indexes, parameters, and ranking logic are identical; no unsupported empirical zero-regression claim is made across different engines (`E-0` vs `E-1`/`E-2`/`E-4`).

| Exp | `M` | Corpus (`full/name`, `meta`) | Hierarchy Active | Candidate Depth Before Final Fusion | Duplicate ID Handling | Rule Bonus & Point of Application | Suppressor Filter Order | Score Scale (Ranking) | Public `effective_score` |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **E-0** | `0` | Global `97` / `95` | No | All `score > 0` per channel | v4 dict-comp overwrite (`rank_f`, `rank_n`) | `+0.5` inside unnormalized channel RRF | `GSD`/`emb` pre-Top8; `GCP` post-sort pre-Top8 | Unnorm channel RRF (`max ~ 3/61 + 0.5`) | Raw `Q_0` v4 semantics (`0.0` / `top_m_sc` / `max(m, 15 or f)`) |
| **E-1** | `0` | Global `97` / `95` (enriched) | No | All `score > 0` per channel | Exact v4 dict-comp | `+0.5` inside unnormalized channel RRF | Exact v4 pre-Top8 | Unnorm channel RRF | Raw `Q_0` v4 semantics (`meta` enriched) |
| **E-2** | `0` | Global `97` / `95` (syn-expanded query) | No | All `score > 0` per channel | Exact v4 dict-comp | `+0.5` inside unnormalized channel RRF (raw `Q_0` rules) | Exact v4 pre-Top8 (raw `Q_0`) | Unnorm channel RRF | Raw `Q_0` v4 gate semantics |
| **E-3** | `0` | Global `97` / `95` | No | All `score > 0` per channel (no silent `97->95` dedup) | Exact v4 dict-comp | `+0.5` inside channel RRF | Exact v4 pre-Top8 | Unnorm channel RRF (matches `E-0` iff engines match) | Raw `Q_0` v4 semantics |
| **E-3** | `2` | Global `97` / `95` | No | Per-aspect channel RRF -> Top-`15` `L_j` -> `C_union` (`<=45`) | Aspect channel dict-comp (`L_j` has `<=15` unique IDs) | **`+1/6`** (`F(1,6)`) **post-NMARRF** (`Q_0` rules injected) | Raw `Q_0` `GSD`/`emb`/`GCP` applied pre-Top8 on union+rules | Exact `Fraction` NMARRF (`max 1/61` + `1/6`) | Raw `Q_0` v4 gate semantics |
| **E-4** | `0` | Partitioned **`68` GSD / `27` Gen** (`95` total) | **Yes** | Top-`15` per active family -> disjoint family merge `S_fam` -> Top-`15` | Unique per partition (`68`, `27`) | **`+1/6`** (`F(1,6)`) **post-family-merge** (`Q_0` rules injected) | Raw `Q_0` `GSD`/`emb`/`GCP` pre-Top8 | Exact `Fraction` disjoint family RRF (`max 1/61` + `1/6`) | Global `Q_0` v4 gate semantics |
| **E-5..E-7** (if `D7` off) | `0` | Global `97` / `95` | No | All `score > 0` per channel on active `E-1`/`E-2` engines | Exact v4 dict-comp | `+0.5` inside channel RRF | Exact v4 pre-Top8 | Unnorm channel RRF | Active `Q_0` gate semantics |
| **E-5..E-7** (if `D7` on) | `0` | Partitioned **`68` / `27`** | **Yes (Retained!)** | Identical to `E-4` (`M=0` partitioned retrieval + `S_fam` Top-15; never reverts to global) | Unique per partition | **`+1/6`** post-family-merge | Raw `Q_0` pre-Top8 | Exact `Fraction` `S_fam` (`max 1/61` + `1/6`) | Active `Q_0` gate semantics |
| **E-5..E-7** (if `D7` off) | `2` | Global `97` / `95` | No | Aspect channel RRF -> Top-`15` `L_j` -> `C_union` (`<=45`) | Aspect channel dict-comp | **`+1/6`** post-NMARRF | Raw `Q_0` pre-Top8 | Exact `Fraction` NMARRF (`max 1/61` + `1/6`) | Active `Q_0` gate semantics |
| **E-5..E-7** (if `D7` on) | `2` | Partitioned **`68` / `27`** | **Yes (Retained!)** | Per-aspect partitioned channel RRF (Top-15/fam) -> `S_fam` -> Top-`15` `L_j` -> `C_union` | Unique per partition | **`+1/6`** post-NMARRF | Raw `Q_0` pre-Top8 | Exact `Fraction` NMARRF (`max 1/61` + `1/6`) | Active `Q_0` gate semantics |

*(Note: Public `effective_score` in all variants uses the gate's `Q_0` BM25 scores `[0.0, top_m_sc, max(top_m_sc, 15.0 if rule_active else top_f_sc)]`, preserving backward schema compatibility; NMARRF scores are logged internally.)*

### 6.2 Exact Rational NMARRF, `1/6` Rule Bonus, Tie-Break (`AMD-D3-A`), & Starvation (`AMD-D4-A`)
- **NMARRF ($M = 2$, $k = 60$, $w_0 = F(1)$, $w_1 = w_2 = w \in \{F(1,2), F(4,5), F(1)\}$):**
  $$\operatorname{Score}_{\text{NMARRF}}(s) = \frac{1}{W_{\text{total}}} \sum_{j=0}^{M} \frac{w_j\,\mathbb{I}_j(s)}{60 + R_j(s)} \in \left[0, \frac{1}{61}\right], \qquad \operatorname{Score}_{\text{final}}(s) = \operatorname{Score}_{\text{NMARRF}}(s) + \frac{1}{6}\mathbb{I}_{\text{rule}}(s)$$
- **`1/6` Rule Equivalence Proof:** Matches Router v4 rule-to-lexical max ratio exactly: $\frac{1/6}{1/61} = \frac{61}{6} = \frac{1/2}{3/61} \approx 10.1667\times$, guaranteeing any zero-lexical rule candidate ($\frac{1}{6}$) beats any lexical-only ceiling ($\frac{1}{61}$) by margin $\frac{55}{366} > 0$.
- **Exact Deterministic Tie-Breaking (`AMD-D3-A`, overriding MA v3#L225):**  
  Sort surviving post-filter candidates by `(-Score_final(s), R_0(s) if s in L_0 else 999999, s)` using exact `Fraction` comparison before `[:8]`. (No backfill from outside $\mathcal{C}_{\text{union}} \cup \text{intent\_skills}$.)
- **Anchor Starvation Warning (`AMD-D4-A`):** Grid `{0.5, 0.8, 1.0}` and `K_pool = 15` remain unchanged. Because $\frac{w}{61} > \frac{1}{75} \iff w > \frac{61}{75} \approx 0.81333$, rank-1 secondary-only hits score strictly below rank-15 anchor-only hits for $w \in \{0.5, 0.8\}$. Track `secondary_only_starvation_count` per $w$.

---

## 7. Corrected Hierarchical GSD Routing Contract (`AMD-D7-A`)

### 7.1 Verified Partition (`68` GSD / `27` General) & Equal-Weight Family Merge (`w_gsd = w_gen = 1.0`)
1. **Verified Disjoint Partition:** $\mathcal{F}_{\text{GSD}}$ (`68` skills, [the_commandment_router_v4.py#L129-L149](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L129-L149)) $\sqcup\; \mathcal{F}_{\text{GEN}}$ (`27` skills) $= 95$ unique canonical skills ($\mathcal{F}_{\text{GSD}} \cap \mathcal{F}_{\text{GEN}} = \emptyset$).
2. **Partition-Local BM25:** Independent `meta`, `full`, and `name` BM25 engines per family (`N=68` / `N=27`). Raw BM25 scores are never compared across partitions.
3. **Family Selection & Starvation Fix (`w_gsd = w_gen = 1.0`):**
   - `Q_0` global gate executes unchanged on global `Q_0` engines.
   - If `not has_gsd_intent(Q_0)`: query $\mathcal{F}_{\text{GEN}}$ only (`L_gen`, channel RRF `1.0/0.8/1.2`, Top-`15`).
   - If `has_gsd_intent(Q_0)`: query both $\mathcal{F}_{\text{GSD}}$ and $\mathcal{F}_{\text{GEN}}$ independently -> Top-`15` local channel-fused lists $L_{\text{gsd}}$ and $L_{\text{gen}}$ -> merge strictly by equal-weight rank reciprocal:
     $$S_{\text{fam}}(s) = \frac{1.0\,\mathbb{I}_{\text{gsd}}(s)}{60 + r_{\text{gsd}}(s)} + \frac{1.0\,\mathbb{I}_{\text{gen}}(s)}{60 + r_{\text{gen}}(s)} \in \left(0, \frac{1}{61}\right]$$
   - **Why `w_gen = 0.5` was rejected:** At `w_gen = 0.5`, weakest GSD Top-15 ($1/75$) beat strongest General rank-1 ($1/122$), admitting **0** General candidates into merged Top-15 or Top-8 when GSD returned 15 positive hits. Under **`w_gsd = w_gen = 1.0`**, rank-1 General ($\frac{1}{61}$) equals rank-1 GSD ($\frac{1}{61}$); when both families supply 15 hits, **7 General + 8 GSD** survive Top-15 and **4 General + 4 GSD** survive Top-8 cleanly (disjointness preserves upper bound $\frac{1}{61}$!).
4. **Deterministic Family Tie-Breaking:**
   On merged candidates (recording `fam_rank = r_gsd(s)` if GSD else `r_gen(s)`, `fam_priority = 0 if (has_gsd_intent and s in F_GSD) else 1`, and partition-local metadata rank `local_rm`):
   $$\texttt{key}_{\text{fam}}(s) = \bigl(-S_{\text{fam}}(s),\; \text{fam\_rank}(s),\; \text{fam\_priority}(s),\; \text{local\_rm}(s) \text{ or } 999999,\; s\bigr)$$
5. **Family-Boundary Telemetry:** Log `family_boundary_miss_count` (required GSD skills on prompts where `has_gsd_intent == False`), counterfactual GSD retrieval ranks on missed prompts, and `top8_gen_count` / `top8_gsd_count` when `has_gsd_intent == True`.
6. **Mandatory Mixed-Family Synthetic Fixtures:** Include both balanced (`15` GSD + `15` GEN -> exact `8 GSD / 7 GEN` in Top-15 and `4 GSD / 4 GEN` in Top-8) and reverse-alphabetical (`a-gsd-01..15` vs `z-required-gen`) tests proving required General skills survive Top-15 and Top-8.

---

## 8. Frozen Gate Semantics & `E-6` Bounded Scalar Grid

Matches [the_commandment_router_v4.py#L315-L374](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L315-L374) (`rule_active OR meta_active OR consensus_active`, `is_embedded_non_js` and `not has_gsd_intent` suppressors) for `E-0`..`E-5`. Sub-aspects never open a closed gate. `E-6` evaluates the exact 6-config scalar grid `tau_meta in {9.0, 8.0, 7.5} x full_consensus_min in {12.0, 8.0}` (`consensus_meta_min = 6.0` fixed; no adaptive tuning).

---

## 9. Scorer Contract (`AMD-D8-A`) & Canonical Latency Harness (`AMD-D8-B`)

### 9.1 Binding Scorer & Invariants (Protocol v5 Amendment 1 Aligned)
$$\operatorname{activation}(p) \iff \text{gate\_active}(p) \lor (|\text{top8}(p)| > 0)$$
- Applied uniformly to **Negative-Control FPR** ($\le 10.0\%$, $\le 6/65$ on `Dev-Ext v1`) and **CapGap Injection Rate** ($== 0.0\%$, $0/15$ on `Dev-Ext v1`).
- **Closed-Gate Nonempty Output Invariant:** If `not gate_active(p) and len(top8(p)) > 0`: emit **`HARD_INVARIANT_VIOLATION` (`FAIL_INVALID_RUN`)**. If `gate_active(p) and len(top8(p)) == 0`: allowed solely with `ALL_CANDIDATES_SUPPRESSED`, **counted as `activation(p) == True`**, and logged under `gate_open_empty_shortlist`.

### 9.2 Finalized Single-Thread Latency Benchmark Contract (`AMD-D8-B`)
1. **Proposed Methodology Amendments Explicitly Flagged:**
   - **Full-Pass Warmup (`80` Dev / `150` E-7 prompts):** Replaces original `Protocol v5#L284`'s `20`-query warmup (`AMD-D8-B`), aligning with `run_latency_benchmark_v4_verify.py` so every code path/pattern regex cache is warmed.
   - **Conventional Nearest-Rank Percentile Indexing (`ceil(p * N) - 1`):** Replaces legacy `int(p * N)` (`L_sorted[7600]`) and fixes the `L_sorted[8000]` IndexError erratum at `Protocol v5#L294`. Legacy indices (`int(p * N)` + `L_sorted[N-1]`) MUST still be logged as a **supplementary historical comparison** column!
   - **Dev vs Blind Qualification Schedules:**
     - *Development (`E-0`..`E-6`):* `80` frozen tuning prompts (`phase2_tuning_prompts_frozen_v1.jsonl`) $\times 100$ reps = **`N = 8,000` timed invocations** (`P50 = L[3999]`, `P90 = L[7199]`, **`P95 = L[7599]`**, `P99 = L[7919]`, `Max = L[7999]`).
     - *Proposed `E-7` Full-Population Blind Qualification (`AMD-D8-B`):* Equal-weight across all `150` `Dev-Ext v1` prompts $\times 54$ reps = **`N = 8,100` timed invocations** (`P50 = L[4049]`, `P90 = L[7289]`, **`P95 = L[7694]`**, `P99 = L[8018]`, `Max = L[8099]`).
2. **Timing Order, Isolation, & Environment Metadata:**
   - Measure Cold-Start `__init__()` (disk JSON load + BM25 index fit) + warmup separately before timed loop.
   - Inside timed loop: wrap ONLY `router.route(q)` using `time.perf_counter_ns()` -> `/ 1_000_000.0`; **exclude** disk I/O and diagnostic/stage telemetry sinks.
   - Disable Python GC with guaranteed restoration:
     ```python
     gc_was_enabled = gc.isenabled()
     gc.disable()
     try:
         for _ in range(reps):
             for q in prompts:
                 t0 = time.perf_counter_ns()
                 _ = router.route(q)
                 t1 = time.perf_counter_ns()
                 latencies_ms.append((t1 - t0) / 1_000_000.0)
     finally:
         if gc_was_enabled:
             gc.enable()
         gc.collect()
     ```
   - Receipt MUST record `sys.executable`, `sys.version`, `platform.machine()`, OS release, and CPU identifier. Strict proposed pass criterion (`AMD-D8-C`): **`P95 < 50.0 ms`** (historically bound as `<= 50.0 ms`).

---

## 10. Reconciled Experimental Decision Criteria (`AMD-D8-C`)

Reconciles [Master Audit v3 §14](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L276-L296), [Semantics Addendum §4](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_proposal_v2_semantics_and_measurement_addendum.md#L73-L96), [Partition Integrity Audit#L19](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_historical_dataset_partition_integrity_audit.md#L19), and `EXPERIMENTS.md`.

### 10.1 Three-Tier Criterion Hierarchy & Complete Experiment Table
- **Tier 1 — Component Eligibility (E-1..E-4 gate into E-5):** Config is eligible iff `CapGap == 0.0%`, `FPR <= 10.0%`, `MacroRecall@8 >= E-0_MacroRecall@8`, AND targeted ablation recall strictly improves (`> 0.0` gain vs `E-0`). No regression tolerated.
- **Tier 2 — Experimental Objectives (`MA v3` §14, Non-Blocking Diagnostics in Intermediate Runs):** Preserves all original target objectives (`E-3` multi-skill `>= 88%`, `E-4` GSD/non-GSD improvement, `E-5` overall `>= 90%`). Per `Partition Integrity Audit#L19`, intermediate Stage 1–6 thresholds remain diagnostic only (not disqualifying gates).
- **Tier 3 — Mandatory Qualification / Selection Gates (`E-6` Feasibility & `E-7` Blind Pass/Fail):** `MacroRecall@8 >= 90.0%`, `Negative FPR <= 10.0%` (`<= 6/65` on Dev-Ext v1), `CapGap Injection == 0.0%` (`0/15`), and strict `P95 < 50.0 ms` (`AMD-D8-C`; prior bound `<= 50.0 ms`).

| Exp | Target Objective (`MA v3` §14) | Component Eligibility Rule (vs `E-0`) | Deterministic Winner / Tie-Break |
| :--- | :--- | :--- | :--- |
| **E-0** | Exact v4 7-stage baseline | Bitwise identical to `TheCommandmentRouterV4` | Baseline anchor |
| **E-1** | Lexical `CR` gain without FPR spike | `CapGap==0`, `FPR<=10%`, `Macro>=E0`, `LexCR@10(meta) > E0` | Single enriched index config |
| **E-2** | Term coverage gain on tech queries | `CapGap==0`, `FPR<=10%`, `Macro>=E0`, `LexCR(expanded) > E0` | Single synonym config |
| **E-3** | **Multi-skill Macro Recall@8 $\ge 88.0\%$** | `CapGap==0`, `FPR<=10%`, `Macro>=E0`, `MultiSkillMacro > E0` | `(-Macro, FPR, -CMSR@8, w_j, config_id)` over `w in {0.5, 0.8, 1.0}` |
| **E-4** | **GSD discrimination / Non-GSD gain** without boundary-miss inflation | `CapGap==0`, `FPR<=10%`, `Macro>=E0`, `NonGSD_Macro > E0` (or `GSD_Macro` gain w/ `0` Non-GSD drop) | `w_gsd = w_gen = 1.0` config |
| **E-5** | **Overall Macro Recall@8 $\ge 90.0\%$** on Dev Pool (`N_req=154`) | Sequential steps `E1 -> +E2 -> +E3 -> +E4` across eligible winners | Rollback step if `CapGap>0` or `FPR>10%` or `Macro < prev`; fallback to `best_single` if composite `< best_single`; fallback to `E0` if **0 eligible** in `E1..E4` |
| **E-6** | **Dev Pool Feasible Candidate:** `Macro >= 90%`, `FPR <= 10%`, `CapGap == 0%`, **`P95 < 50.0 ms`** | Exact 6-config grid `{9.0, 8.0, 7.5} x {12.0, 8.0}` on frozen `E-5` winner; no adaptive tuning | `(-Macro, FPR, -CMSR@8, unchanged_v4_first, config_id)`. **INFEASIBILITY STOP:** if `0 / 6` feasible -> **STOP BEFORE `E-7` (`NO_FREEZE_DO_NOT_CONSUME_DEV_EXT`)** |
| **E-7** | **Blind Qualification (Single-Shot)** on `Dev-Ext v1` (`N=150`, `N_req=60`) | Candidate frozen from `E-6` | Pass ALL 4 Tier-3 gates simultaneously; if failed, **STOP permanently (no tuning)** |

### 10.2 Seven-Stage Candidate Recall & Supplementary Metrics Specification
All candidate-recall metrics are macro-averaged over required prompts (`N_req = 154` on Dev Pool [101S + 53M]; `N_req = 60` on Dev-Ext v1 [35S + 25M]). Cross-provider (`N=22` Dev / `10` Dev-Ext) and CapGap (`N=42` Dev / `15` Dev-Ext) are excluded from `N_req`.

| Stage | Name | Depth ($K$) | `M=0` Applicability | `M=2` Applicability | Diagnostic Role (Non-Blocking) |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **1** | `cand_recall_meta@10` / `full@10` / `name@10` | `10` | Global/active engine `Q_0` hits | Global/active engine `Q_0` hits (`&` `L_0[:15]`) | Lexical metadata/content coverage |
| **2** | `dense_retrieval` | `15` | Empty (`deferred Cycle 1`) | Empty (`deferred Cycle 1`) | Placeholder invariant (`0.0%`) |
| **3** | `cand_recall_union` | `<= 45` (`15x3`) | `L_0` positive pool (& counterfactual `L_0[:15]`) | Union $\bigcup_{j=0}^2 L_j$ (top-15/aspect) | Pre-fusion retrieval ceiling |
| **4** | `cand_recall_fused_all` & `@16` | `All` / `16` | Full channel RRF rank list | Full NMARRF + `Q_0` rule pool | Fusion rank preservation |
| **5** | `cand_recall_raw_top8` (Counterfactual) | `8` | Pre-suppressor Top-8 snapshot | Pre-suppressor Top-8 snapshot | Truncation loss before domain filters |
| **6** | `cand_recall_postgate_top8` (Counterfactual) | `0` or `8` | Zeroed iff `not gate_active(Q_0)` | Zeroed iff `not gate_active(Q_0)` | Quantifies `Q_0` gate-closed recall loss |
| **7** | `final_macro_recall_at_8` | `<= 8` | Final post-suppressor output | Final post-suppressor output | **Mandatory Tier-3 Gate ($\ge 90.0\%$)** |

**Mandatory Supplementary Diagnostics:** `Multi-Skill Macro Recall@8`, `CMSR@8` (exact fraction of multi-skill prompts with `S_p <= top8`), `Coverage@8`, `Required-Skill Precision@8`, `Non-GSD Macro Recall@8`, `GSD Macro Recall@8`, `CPRR@8` (cross-provider recall), `CPFPR` (cross-provider GCP bleed), `secondary_only_starvation_count`, `family_boundary_miss_count`, `gate_open_empty_shortlist`, and paired per-prompt deltas vs `E-0`.

### 10.3 Enumerated Methodology Departures From Earlier Protocols (Requiring Human Approval)
1. Strict **`P95 < 50.0 ms`** boundary (`AMD-D8-C`) replacing `P95 <= 50.0 ms` in `Amendment 1#L46`.
2. Full-pass warmup (**80** Dev / **150** E-7 prompts) replacing `20`-query warmup in `Protocol v5#L284`.
3. Nearest-rank percentile indexing **`ceil(p * N) - 1`** (`P95 = L[7599]` / `L[7694]`) replacing `int(p * N)` (`L[7600]`) and fixing `L[8000]` erratum at `Protocol v5#L294`.
4. Full-population `E-7` latency schedule **`150 x 54 = 8,100` runs** (`AMD-D8-B`).
5. Explicit `E-5` fixed incremental order `E1 -> +E2 -> +E3 -> +E4` with step rollback, `best_single` fallback, and `E0` no-eligible fallback (`AMD-D8-C`).
6. Bounded 6-config `E-6` scalar grid + mandatory `NO_FREEZE_DO_NOT_CONSUME_DEV_EXT` stop condition on `0/6` feasibility (`AMD-D8-C`).

---

## 11. Planned Isolated Module Layout & Public Output Contract

Upon explicit human approval of `AUTH-04` and `AUTH-05` only (standard library Python `3.14`, completely isolated from [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py)):
- Planned files: `the_commandment_router_v5.py`, `v5_decomposition.py`, `v5_retrieval.py`, `v5_metadata.py`, `v5_synonyms.py`, `v5_experiment_config.json`, `test_router_v5_synthetic.py`, `score_router_v5.py`, `benchmark_latency_v5.py`.
- Public signature `route(query_text: str) -> dict` preserves exact keys `{"decision", "top8", "effective_score", "gate_active", "reason"}`. Telemetry sinks stay separate and excluded from `route()` timing loops.
