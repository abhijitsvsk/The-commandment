# THE COMMANDMENT — ROUTER V5 TRACK A RESEARCH CLOSURE AND FAILURE ATTRIBUTION REPORT

**Status:** RESEARCH TRACK CLOSED (POST-HOC ATTRIBUTION COMPLETE)  
**Authorization Basis:** Human Review — AUTH-06 Research Closure and Failure Attribution (Track A)  
**Governing Records:** Decision Log v59 (`b24a55c9e910d9d6e103e84b5ee91a7a9bc8f7e9d1898d28ac8ed6fbb782e267`), Calibration Manifest v61 (`ec3cc8aac435a5e96517b693de1f359912d7c0f72a26b075c1d540ab9a04571e`)  
**Frozen Candidate Preserved:** `E6_tau_9_0_full_12_0` ([candidate_freeze_manifest_v5.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/candidate_freeze_manifest_v5.json), SHA-256 `4ed04983698e14b5ae6e42a130713fbdcbe2c829204a2de827b99ed2a4c53743`)  
**Machine-Readable Failure Taxonomy:** [router_v5_auth06_failure_taxonomy.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_failure_taxonomy.json) (`115,733 B`, SHA-256 `777fa2123ab8c7906819c20ed8195a6d48e64a8f107d3f954c908acf05d36d7f`)

---

## 1. Executive Closure Summary

- **Overall Finding:** `[VERIFIED]` Across the preregistered 14-configuration AUTH-06 development campaign (`E-0` through `E-6`, $N=370$ prompts, $N_{\text{req}}=154$), original Router v5 (Track A) produced only a **+0.8658 percentage-point** Macro Recall@8 improvement (`96.1039% -> 96.9697%`) while increasing Negative-Control False Positive Rate by **+9.2105 percentage points** (`1/152 = 0.6579%` -> `15/152 = 9.8684%`), leaving only **0.1316 percentage points** of headroom below the mandatory `10.0%` FPR cap.
- **Frozen Candidate Status:** `[VERIFIED]` `E6_tau_9_0_full_12_0` (which reduces mechanically to **Baseline + `E-1` Enriched Metadata only**, with frozen `(9.0, 6.0, 12.0)` gate thresholds) passes the four development feasibility targets on the historical pool, but its marginal recall benefit over Router v4 is not statistically or practically convincing given a `15x` increase in negative-control false activations.
- **AUTH-07 Posture:** `[BLOCKED]` `AUTH-07` (`E-7` / `Dev-Extension v1`) is **NOT authorized** and was **NOT executed**. Production hooks remain disabled (`enabled: false`), and Router v4 (`71503b3e...`) remains byte-identical.

---

## 2. Research Hypotheses and Experimental Design

### 2.1 Track A Research Hypotheses

1. **H1 (`E-1`, Metadata Enrichment):** Enriching sparse v4 metadata cards (`avgdl = 17.8737`) to `50–80` authoritative `SKILL.md` tokens (`avgdl = 50.8316`) will close lexical vocabulary gaps, open false abstentions, and raise single- and multi-skill recall without breaching the `<= 10%` negative-control FPR or `0%` capability-gap constraints.
2. **H2 (`E-2`, Synonym Expansion):** Deterministic, non-recursive domain-scoped acronym and phrase expansion (`v5_synonyms.json`) will bridge phrase mismatches on natural prompts while keeping operational gating on raw $Q_0$ for safety.
3. **H3 (`E-3`, Multi-Aspect Query Decomposition + NMARRF):** Conservative clause splitting ($M \in \{0,2\}$) paired with Top-15 per-aspect retrieval and exact rational NMARRF ($k=60$, $w \in \{0.5, 0.8, 1.0\}$, rule bonus `1/6`) will isolate independent intents in compound queries and lift multi-skill recall $\ge 88\%$ without query dilution.
4. **H4 (`E-4`, Hierarchical 68/27 GSD Partitioning):** Splitting BM25 into disjoint GSD (`68` skills) and General (`27` skills) indexes with equal rank-based merge (`w_gsd = w_gen = 1.0`) on `has_gsd_intent` queries will eliminate cross-family IDF distortion and prevent General skills from losing representation or displacing GSD skills.
5. **H5 (`E-5` / `E-6`, Composite & Gate Recalibration):** Composing eligible interventions (`E-5`) and searching the 6-point `(tau_meta, full_consensus_min)` grid (`E-6`) will recover gate-blocked prompts safely.

### 2.2 Experimental Population and Protocol

- **Authorized Pool ($N=370$, $N_{\text{req}}=154$):** `Negative Controls = 152`, `Single-Skill = 101`, `Multi-Skill = 53`, `Capability Gaps = 42`, `Cross-Provider Edge = 22` ([router_v5_auth06_experiment_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json)).
- **Latency Protocol:** `8,000` warm invocations (`80` warmup, GC disabled during timing) with conventional nearest-rank P95 indexing ($\lceil 0.95 \times 8000 \rceil - 1 = 7599$) and strict `P95 < 50 ms` requirement.

---

## 3. Verified Empirical Outcomes & Eligibility Decisions

| Config ID | Stage | Macro Recall@8 | Single Recall | Multi Recall | CMSR@8 | GSD Recall | Neg FPR (`N=152`) | CapGap (`N=42`) | CPRR@8 | P95 (ms) | Outcome / Eligibility |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `E0_baseline` | E-0 | 96.1039% | 97.0297% | 94.3396% | 90.5660% | 81.4815% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 0.9086 | `[VERIFIED]` `370/370` parity with v4 |
| `E1_metadata` | E-1 | 96.9697% | 98.0198% | 94.9686% | 92.4528% | 81.4815% | 9.8684% (`15`) | 0.0000% (`0`) | 90.9091% | 1.0847 | `ELIGIBLE` (Accepted with caution) |
| `E2_synonyms` | E-2 | 96.1039% | 97.0297% | 94.3396% | 90.5660% | 81.4815% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 1.4702 | `REJECTED` (`0.0000` delta) |
| `E3_nmarrf_w_0_5` | E-3 | 96.1039% | 97.0297% | 94.3396% | 90.5660% | 81.4815% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 1.1269 | `REJECTED` (`0.0000` delta) |
| `E3_nmarrf_w_0_8` | E-3 | 96.1039% | 97.0297% | 94.3396% | 90.5660% | 81.4815% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 1.1496 | `REJECTED` (`0.0000` delta) |
| `E3_nmarrf_w_1_0` | E-3 | 96.1039% | 97.0297% | 94.3396% | 90.5660% | 81.4815% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 1.1713 | `REJECTED` (`0.0000` delta) |
| `E4_hierarchy` | E-4 | 95.4545% | 97.0297% | 92.4528% | 86.7925% | 70.3704% | 0.6579% (`1`) | 0.0000% (`0`) | 86.3636% | 1.8046 | `REJECTED` (`-11.11 pp` GSD regression) |
| `E5_step_E-1` | E-5 | 96.9697% | 98.0198% | 94.9686% | 92.4528% | 81.4815% | 9.8684% (`15`) | 0.0000% (`0`) | 90.9091% | 1.0820 | `ELIGIBLE` (Sole eligible intervention) |
| `E6_tau_9_0_full_12_0` | E-6 | **96.9697%** | **98.0198%** | **94.9686%** | **92.4528%** | **81.4815%** | **9.8684% (`15`)** | **0.0000% (`0`)** | **90.9091%** | **1.2807** | **SELECTED FREEZE (`1/6` feasible)** |
| `E6_tau_9_0_full_8_0` | E-6 | 96.9697% | 98.0198% | 94.9686% | 92.4528% | 81.4815% | 15.1316% (`23`) | 2.3810% (`1`) | 90.9091% | 1.2781 | `INFEASIBLE` (`NegFPR + CapGap`) |
| `E6_tau_8_0_full_12_0` | E-6 | 96.9697% | 98.0198% | 94.9686% | 92.4528% | 81.4815% | 11.8421% (`18`) | 2.3810% (`1`) | 90.9091% | 1.2319 | `INFEASIBLE` (`NegFPR + CapGap`) |
| `E6_tau_8_0_full_8_0` | E-6 | 96.9697% | 98.0198% | 94.9686% | 92.4528% | 81.4815% | 16.4474% (`25`) | 2.3810% (`1`) | 90.9091% | 1.2964 | `INFEASIBLE` (`NegFPR + CapGap`) |
| `E6_tau_7_5_full_12_0` | E-6 | 97.6190% | 99.0099% | 94.9686% | 92.4528% | 81.4815% | 13.1579% (`20`) | 2.3810% (`1`) | 90.9091% | 1.2958 | `INFEASIBLE` (`NegFPR + CapGap`) |
| `E6_tau_7_5_full_8_0` | E-6 | 97.6190% | 99.0099% | 94.9686% | 92.4528% | 81.4815% | 17.7632% (`27`) | 2.3810% (`1`) | 90.9091% | 1.2722 | `INFEASIBLE` (`NegFPR + CapGap`) |

---

## 4. Hypothesis Verdict Summary

| Hypothesis | Verdict | Empirical Summary |
|---|---|---|
| **H1 (`E-1` Metadata)** | **PARTIALLY SUPPORTED / NET FRAGILE** | Improved Macro Recall by `+0.8658 pp` (`VAL1-057`, `DEV2-125`, `VAL1-080`, `DEV2-156` recovered; `DEV-DIAG-022` regressed `-0.5`), but added **`+14` negative-control FPs** (`+9.2105 pp` FPR). |
| **H2 (`E-2` Synonyms)** | **UNSUPPORTED (NULL EFFECT)** | Fired on `33` prompts, changed `12` Top-8 orderings and `6` Top-8 sets, but yielded **`0.0000` change** across all recall and gate metrics because `31/31` required prompts already saturated `E-0`. |
| **H3 (`E-3` Decomp + NMARRF)** | **UNSUPPORTED ON REAL DEV PROMPTS** | All `4` non-gate multi-skill misses failed the closed 32-verb allowlist (`INVALID_CLAUSE`), reverting to unsplit $Q_0$; only `7/333` (`2.10%`) split to $M=2$ (`0.0000` recall change). |
| **H4 (`E-4` Hierarchical GSD)** | **REFUTED** | Equal-weight partition merge (`w_gsd = w_gen = 1.0`) caused General skills to surge from `5/72` to `34/72` Top-8 slots, dropping GSD Recall by **`-11.1111 pp`** (`81.48% -> 70.37%`). |
| **H5 (`E-5` / `E-6` Gate)** | **REFUTED FOR RELAXATION** | All `5` relaxed threshold pairs violated BOTH safety constraints (`11.84%–17.76%` NegFPR and `1/42 = 2.38%` CapGap on `PH2-075`). |

---

## 5. Post-Hoc Failure Attribution (Direct Evidence vs. Inferred Causation)

### 5.A Metadata-Induced False Positives (`E-0` $\to$ `E-1`: All `14` Newly Activated Negative Controls)

Enriching the 95 metadata cards expanded mean metadata length from `avgdl = 17.8737` (`E-0`) to `avgdl = 50.8316` (`E-1`). Direct inspection reveals **two distinct, verified mechanisms** across the `14` new false positives (`4 META` + `10 CONSENSUS`):

1. **Generic-Terminology Expansion (`12/14` prompts, `DIRECT_MEASURED`):** Adding common programming terms from authoritative `SKILL.md` headings/bodies (`host`, `paths`, `compute`, `python`, `os`, `path`, `nodejs`, `schedule`, `cron`, `author`, `test`, `start`, `detect`, `explicit`, `tailwind`, `css`) enabled single or pairwise unigram overlap to clear `tau_meta=9.0` (`3 META`) or `consensus_meta_min=6.0` with pre-existing high full-body BM25 scores (`12.1246–16.8748`, `9 CONSENSUS`).
2. **BM25 Length-Normalization (`avgdl`) Inflation (`2/14` prompts — `DEV2-017`, `PH2-003`, `DIRECT_MEASURED` + `MATHEMATICAL`):** Both prompts matched **zero newly enriched tokens (`new_toks = []`)** on responsible skill `modern-web-guidance`. Because `modern-web-guidance` already had a long v4 metadata card (`E0_dl = 121` vs `avgdl = 17.8737`, a `6.77x` length penalty) and grew minimally to `E1_dl = 128` while global `avgdl` jumped `2.84x` to `50.8316` (`2.52x` relative length), Okapi BM25 boosted its raw score on identical token matches (`5.7412 -> 9.2263` on `DEV2-017`; `7.3206 -> 9.7938` on `PH2-003`).

| Prompt ID | Dataset | Telemetry Ref | Branch | Responsible Skill (`meta` / `full`) | E-0 `m` Score | E-1 `m` Score | Full Score | `v4` Tokens Matched | Newly Enriched Tokens Matched | Authoritative Provenance (`SKILL.md`) | Direct Mechanism |
|---|---|---|---|---|---:|---:|---:|---|---|---|---|
| `DEV-DIAG-004` | Diagnostic_v1 | `telemetry_E1_metadata.jsonl#L84` | `META` | `migrate-workflows` / `troubleshooting` | 4.1665 (`antigravity-guide`) | **10.0202** | 9.4434 | `legacy` | `host`, `paths` | `builtin/skills/migrate-workflows/SKILL.md` (`L1-L4,L6,L22,L27,L75,L100,L124`, `ee8b18d8...`) | Generic terms (`host`, `paths`) -> `META` |
| `DEV-DIAG-007` | Diagnostic_v1 | `telemetry_E1_metadata.jsonl#L87` | `META` | `google-cloud-recipe-auth` / self | 5.0701 | **9.1457** | 10.7229 | `access` | `compute` | `google-cloud-developer/.../google-cloud-recipe-auth/SKILL.md` (`L1-L7,...`, `3415b145...`) | Generic term (`compute`) -> `META` |
| `DEV2-010` | Diagnostic_v2 | `telemetry_E1_metadata.jsonl#L120` | `CONSENSUS` | `graphify` / self | 4.5635 | **6.1100** | 12.1246 | `graph` | `python` | `skills/graphify/SKILL.md` (`L1-L5,L7,L11,...`, `988c8730...`) | Generic language token (`python`) -> `CONSENSUS` |
| `DEV2-017` | Diagnostic_v2 | `telemetry_E1_metadata.jsonl#L127` | `CONSENSUS` | `modern-web-guidance` / self | 5.7412 | **9.2263** | 14.0491 | `dark, mode, css, custom` | *(none)* `[]` | `plugins/modern-web-guidance/.../SKILL.md` | **BM25 `avgdl` shift** (zero new tokens) -> `CONSENSUS` (& `>=9.0`) |
| `PH2-003` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L3` | `META` | `modern-web-guidance` / `google-cloud-recipe-auth` | 7.3206 | **9.7938** | 21.9864 | `python, etc, system` | *(none)* `[]` | `plugins/modern-web-guidance/.../SKILL.md` | **BM25 `avgdl` shift** (zero new tokens) -> `META` |
| `PH2-005` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L5` | `META` | `migrate-workflows` / `graphify` | 4.8568 (`gsd-remove-workspace`) | **9.8991** | 20.7631 | `scans` | `os`, `path` | `builtin/skills/migrate-workflows/SKILL.md` (`ee8b18d8...`) | Generic OS tokens (`os`, `path`) -> `META` |
| `PH2-017` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L17` | `CONSENSUS` | `memory-leak-debugging` / self | 4.2206 (`gsheets`) | **7.3254** | 13.7468 | `javascript` | `nodejs` | `chrome-devtools-plugin/.../memory-leak-debugging/SKILL.md` | Generic runtime token (`nodejs`) -> `CONSENSUS` |
| `PH2-028` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L28` | `CONSENSUS` | `automation` / self | 4.8568 (`gsd-cleanup`) | **7.3080** | 14.6008 | *(none)* | `schedule`, `cron` | `builtin/skills/automation/SKILL.md` | Generic terminology (`schedule`, `cron`) -> `CONSENSUS` |
| `PH2-032` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L32` | `META` | `automation` / `a11y-debugging` | 4.8568 (`gsd-remove-workspace`) | **9.2249** | 7.9247 | `automated` | `author`, `test` | `builtin/skills/automation/SKILL.md` | Generic tokens (`author`, `test`) -> `META` |
| `PH2-034` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L34` | `CONSENSUS` | `automation` / self | 5.2916 | **7.7348** | 16.8748 | `every` | `start` | `builtin/skills/automation/SKILL.md` | Generic stopword-like verb (`start`) -> `CONSENSUS` |
| `PH2-036` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L36` | `CONSENSUS` | `graphify` / self | 4.5635 | **8.4320** | 15.2120 | `graph` | `detect`, `python` | `skills/graphify/SKILL.md` (`988c8730...`) | Generic tokens (`detect`, `python`) -> `CONSENSUS` |
| `PH2-040` | Frozen_Phase2 | `telemetry_E1_metadata.jsonl#L40` | `CONSENSUS` | `gcloud` / self | 5.2188 (`gsd-ship`) | **6.4920** | 12.6516 | `syntax` | `explicit` | `google-cloud-developer/.../gcloud/SKILL.md` | Generic adjective (`explicit`) -> `CONSENSUS` |
| `VAL1-010` | Validation_v1 | `telemetry_E1_metadata.jsonl#L280` | `CONSENSUS` | `graphify` / self | 4.5635 | **8.3180** | 12.4804 | `graph` | `path`, `python` | `skills/graphify/SKILL.md` (`988c8730...`) | Generic tokens (`path`, `python`) -> `CONSENSUS` |
| `VAL1-011` | Validation_v1 | `telemetry_E1_metadata.jsonl#L281` | `CONSENSUS` | `generative_ui` / self | 3.4045 (`agy-customizations`) | **6.3830** | 12.3108 | *(none)* | `tailwind`, `css` | `builtin/skills/generative_ui/SKILL.md` | Generic web tokens (`tailwind`, `css`) -> `CONSENSUS` |

*Attribution note:* `[DIRECT_MEASURED]` Token matches, scores, gate branches, `SKILL.md` paths/lines, and `avgdl` shifts are directly measured. `[INFERRED]` Standard unigram Okapi BM25 without a negative-corpus term penalty or idf floor makes `SKILL.md` documentation vocabulary structurally toxic when exposed on unweighted metadata fields paired with a static `tau_meta=9.0 / consensus=6.0` gate.

---

### 5.B Decomposition and NMARRF (`4` Multi-Skill Misses & Parser Reconciliation)

#### Parser Telemetry Denominator Reconciliation (`N=370`, `E3_nmarrf_w_1_0`)
- **Total Pool:** `370` prompts.
- **Pre-Decomposition Early Abstain:** `37` (`EXTERNAL_PROVIDER_EARLY_ABSTAIN` bypassed `decompose_query` in `the_commandment_router_v5.py`).
- **Reached `decompose_query` (Diagnostic Collection):** `333` (`187` open-gate + `146` closed-gate counterfactual). Note: in `E-0` and `E-4` (`use_decomposition=False`), these `333` prompts logged `DISABLED`.
- **`E-3` Breakdown across `333` Prompts:**
  - `INVALID_CLAUSE` ($M=0$): `159` (`111` open, `48` closed)
  - `NO_SEPARATOR` ($M=0$): `132` (`38` open, `94` closed)
  - `TWO_INDEPENDENT_CLAUSES` ($M=2$): **`7`** (`7` open, `0` closed — `2.10%` of `333`, `0` recall changes)
  - `SUBORDINATE_WHILE`: `11` | `REJECT_NEGATION`: `9` | `REJECT_STRUCTURAL`: `8` | `REJECT_SUBORDINATE`: `4` | `REJECT_QUOTED_SPAN`: `1` | `AMBIGUOUS_SHARED_TOOL`: `1` | `APPROACH_A_OVERFLOW`: `1`
  - **Check:** $37 + (159 + 132 + 7 + 11 + 9 + 8 + 4 + 1 + 1 + 1) = 37 + 333 = 370$. Exact reconciliation.

#### Analysis of All `4` Multi-Skill Misses in `E-0` / `E-3`

| Prompt ID | Telemetry Refs (`E0`/`E3`) | Required Skills | Missing from `E0`/`E3` Top-8 | Actual Top-8 (`[:4]...`) | Parser Reason | Exact Clause Head Failure (`ALLOWED_VERB_FORMS` 32-verb closed table) | In `3_raw_union`? | In `4_fused_top16`? | Loss Stage (`DIRECT_MEASURED`) |
|---|---|---|---|---|---|---|---|---|---|
| `DEV2-125` | `E0#L235` / `E3#L235` | `['gsd-execute-phase', 'gsd-plan-phase']` | `['gsd-execute-phase']` | `['gsd-plan-phase', 'gsd-undo', 'gsd-add-tests', 'gsd-workstreams', ...]` | `INVALID_CLAUSE` | `c0`: `'formulate'` (`False`), `c1`: `'dispatch'` (`False`) | **Yes (`True`)** | **Yes (`True`)** | Parser fallback -> unsplit `Q0` Top-8 truncation |
| `DEV2-127` | `E0#L237` / `E3#L237` | `['gsd-new-milestone', 'gsd-plan-phase']` | `['gsd-plan-phase']` | `['gsd-new-milestone', 'gsd-add-phase', 'gsd-complete-milestone', ...]` | `INVALID_CLAUSE` | `c0`: `'kick'` (`False`), `c1`: `'formulate'` (`False`), `c2`: `'draft'` (`False`) | **Yes (`True`)** | **No (`False`)** | Parser fallback -> unsplit `Q0` ranking below 16 |
| `DEV2-132` | `E0#L242` / `E3#L242` | `['gsd-code-review', 'gsd-execute-phase', 'gsd-plan-phase']` | `['gsd-code-review', 'gsd-plan-phase']` | `['gsd-execute-phase', 'run-workflow', 'gsd-quick', 'gsd-add-todo', ...]` | `INVALID_CLAUSE` | `c0`: `'structure'` (`False`), `c1`: `'launching'` (`False`), `c2`: `'inspecting'` (`True`) | **Yes (`True, True`)** | **No (`False, False`)** | Parser fallback -> unsplit `Q0` ranking below 16 |
| `VAL1-080` | `E0#L350` / `E3#L350` | `['generative_ui', 'google-antigravity-sdk', 'plugin']` | `['generative_ui']` | `['google-antigravity-sdk', 'antigravity-guide', 'ui-plugin-navigation', ...]` | `INVALID_CLAUSE` | `c0`: `'construct'` (`False`), `c1`: `'manage'` (`False`), `c2`: `'display'` (`False`) | **Yes (`True`)** | **Yes (`True`)** | Parser fallback -> unsplit `Q0` Top-8 truncation |

- *(Plus `4` gate-closed misses in `E-0`/`E-3`: `DEV-DIAG-023` [`INVALID_CLAUSE`], `DEV2-092` [`NO_SEPARATOR`], `VAL1-052` [`INVALID_CLAUSE`], `VAL1-057` [`INVALID_CLAUSE`] — all required skills were present in counterfactual `5_raw_top8` but blocked by the frozen `Q0` gate).*
- **Structural Takeaway:** `[DIRECT_MEASURED]` On all 4 multi-skill Top-8 misses, **zero** skills were missing from retrieval (`3_raw_union` recall was 100%). The brittle 32-verb closed allowlist in `v5_decomposition.py` rejected ordinary imperative/gerund verbs (`formulate`, `dispatch`, `kick`, `draft`, `structure`, `launching`, `construct`, `manage`, `display`), forcing `M=0` Approach A fallback and leaving NMARRF completely idle. Note that **3 of the 4** (`DEV2-127`, `DEV2-132`, `VAL1-080`) actually had **3 clauses**, so even without the verb rejector, `M>2` Approach A overflow rules (`AMD-D2-A`) would ALSO have collapsed them to $M=0$.

---

### 5.C Hierarchical GSD (`E-0` $\to$ `E-4`: All `9` Open GSD-Intent Prompts)

- **Population Breakdown:** `10` total prompts had `has_gsd_intent=True`: `9` open required prompts (`DEV-DIAG-016`, `DEV-DIAG-022`, `DEV2-125`, `DEV2-126`, `DEV2-127`, `DEV2-132`, `PH2-049`, `PH2-062`, `VAL1-083`) plus `1` closed negative control (`VAL1-008`, `E0#L278`, `ABSTAIN`).
- **Family Representation Shift (`9 x 8 = 72` Top-8 Slots):**
  - `E-0` Global Unpartitioned: **`67 / 72`** GSD-family slots, **`5 / 72`** General-family slots.
  - `E-4` Equal-Weight (`w_gsd = w_gen = 1.0`): **`38 / 72`** GSD-family slots (`-29` slots!), **`34 / 72`** General-family slots (`+29` slots!).
- **Family Boundary Misses:** `0` (`E4_boundary_misses = 0`).
- **Required Skills Lost (`2` prompts, causing exact `-11.1111 pp` GSD Recall drop `22/27 = 81.4815%` $\to$ `19/27 = 70.3704%`):**
  1. **`DEV-DIAG-022`** (`E4#L102`, `req=['gsd-plan-phase', 'gsd-execute-phase']`): Equal-weight General list (`L_gen` = `['google-antigravity-sdk', 'modern-web-guidance', 'run-workflow', 'gcloud', ...]`) injected `3` General skills (`modern-web-guidance`, `run-workflow`, `gcloud`) into Top-8, displacing `['gsd-plan-phase', 'gsd-map-codebase', 'gsd-fast']` and causing **required skill `gsd-plan-phase` (ranked `#6` in `L_gsd`, losing rule bonus suppression vs interleaved General Top-3) to fall out of Top-8**. (`-0.5` prompt recall).
  2. **`VAL1-083`** (`E4#L353`, `req=['gsd-execute-phase', 'gsd-plan-phase']`): General list injected `['run-workflow', 'gcloud', 'modern-web-guidance']`, displacing `['gsd-execute-phase', 'gsd-add-phase', 'gsd-autonomous']` and pushing **required skill `gsd-execute-phase` (`#5` in `L_gsd`) out of Top-8**. (`-0.5` prompt recall).
- Across the other `7` open GSD prompts (`DEV-DIAG-016`, `DEV2-125`, `DEV2-126`, `DEV2-127`, `DEV2-132`, `PH2-049`, `PH2-062`), `E-4` injected `2–4` non-required General skills per prompt (`modern-web-guidance`, `google-cloud-recipe-onboarding`, `debug-optimize-lcp`, `gcloud`, `migrate-workflows`, `agy-customizations`, `chrome-extensions`, `google-antigravity-sdk`, `plugin`, `ui-plugin-navigation`, `automation`, `troubleshooting`, `run-workflow`), cutting GSD Top-8 density nearly in half.
- **Root Cause (`DIRECT_MEASURED`):** Partitioning BM25 into a tiny `27`-skill General corpus gave unaligned General skills artificial rank `1..4` slots even when their global lexical match was weak; equal `w_gsd = w_gen = 1.0` interleaved `1/(61..64)` General ranks ahead of ranks `#5–#8` inside the `68`-skill GSD family.

---

### 5.D Synonym Expansion (`E-2`: All `33` Synonym-Triggered Prompts)

- **Population Breakdown (`33` fired prompts across `12` fired rules):** `17` `REQUIRED_SINGLE`, `14` `REQUIRED_MULTI`, `2` `CROSS_PROVIDER_EDGE`. Rules fired: `SYN-ACR-07` (`12`), `SYN-ACR-08` (`6`), `SYN-PHR-09` (`6`), `SYN-ACR-03` (`4`), `SYN-ACR-02` (`3`), `SYN-PHR-02` (`3`), `SYN-PHR-10` (`3`), `SYN-PHR-12` (`3`), `SYN-PHR-05` (`2`), `SYN-PHR-03` (`1`), `SYN-PHR-11` (`1`), `SYN-PHR-13` (`1`).
- **Measured Behavior & Why Recall Did Not Move:**
  - `31 / 31` (`100%`) of required (`SINGLE`/`MULTI`) prompts where synonyms fired **already had open gates in `E-0` and already had 100% of their required skills inside `E-0` Top-8**.
  - Top-8 order changed on `12/33` prompts; Top-8 set changed on `6/33` prompts (`DEV2-064`, `DEV2-086`, `DEV2-122`, `DEV2-129`, `VAL1-076`, `VAL1-097`) — every single added/swapped skill (`gsheets` in 4 cases, `troubleshooting`, `memory-leak-debugging`, `retrieving-developer-knowledge`, `a11y-debugging`, `reverse-engineer-anything`) was **non-required**, shifting distractors without touching any missed required skill.
  - Even under counterfactual expanded-query gate evaluation, **`0 / 33` prompts flipped gate state**. None of the `E-0` baseline misses (`DEV-DIAG-023`, `DEV2-092`, `VAL1-052`, `VAL1-057`, `DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`) received actionable lexical lift from `v5_synonyms.json`.

---

### 5.E Gate Calibration (`E-6`: Why All `5` Relaxed Grid Configurations Failed Both Safety Constraints)

- **The `1/42` (`2.3810%`) Capability-Gap Collapse (`PH2-075`):** `[DIRECT_MEASURED]` Across ALL FIVE relaxed configurations (`E6_tau_9_0_full_8_0`, `E6_tau_8_0_full_12_0`, `E6_tau_8_0_full_8_0`, `E6_tau_7_5_full_12_0`, `E6_tau_7_5_full_8_0`), the exact same single `CAPABILITY_GAP` prompt **`PH2-075`** triggered false activation:
  - In `E-0`, `PH2-075` had `top1_meta = gsd-intel (5.2188)` and `top1_full = retrieving-developer-knowledge (11.6776)` -> `GATE_CLOSED` (disjoint channels + low meta).
  - Under `E-1` enriched metadata (inherited into `E-5`/`E-6`), adding the generic word **`query`** into `retrieving-developer-knowledge`'s metadata card (via `google-developer-knowledge/.../SKILL.md` lines `L1-L14,L16,L20,L36,L40,L46,L103`) alongside `v4` tokens `server, api` pushed **`retrieving-developer-knowledge` to `top1_meta = 8.6554`**, creating exact top-1 cross-channel consensus (`top1_meta == top1_full`, `full = 11.6776`).
  - Under baseline `(9.0, 6.0, 12.0)`: `8.6554 < 9.0` and `11.6776 < 12.0` kept `PH2-075` narrowly closed.
  - Lowering `tau_meta` to `8.0` or `7.5` (`8.6554 >= tau_meta`) immediately opened `META`; lowering `full_consensus_min` to `8.0` (`11.6776 >= 8.0`) immediately opened `CONSENSUS`!
- **Simultaneous Negative-Control FPR Collapse:** Because `E-1` already left `15/152` negatives open (`9.8684%`, just `0.1316 pp` below the `10%` ceiling), ANY relaxation (`tau_meta <= 8.0` or `full_consensus_min = 8.0`) immediately swept `3–12` additional negative controls over the threshold (`18/152 = 11.8421%` up to `27/152 = 17.7632%`), while unlocking only `1` required skill (`DEV2-092` at `tau_meta=7.5`).

---

## 6. Remaining Architectural Limitations & Qualification Assessment

1. **BM25 Length-Normalization & Vocabulary Coupling:** Enriching static `SKILL.md` metadata creates a zero-margin trade-off under unigram BM25 + scalar gating: improving recall by `< +0.9 pp` consumed `93%` of the remaining FPR budget (`0.66% -> 9.87%`) via generic vocabulary and corpus `avgdl` rescaling (`17.87 -> 50.83`).
2. **Structural Fragility of Hand-Crafted Syntactic Decomposition:** Requiring a 32-verb closed table plus strict `<= 2` clause caps misses `~98%` of reachable non-suppressed queries (`326/333` stayed $M=0$) and fails on every 3-task multi-skill prompt (`DEV2-127`, `DEV2-132`, `VAL1-080`).
3. **Partitioned BM25 Score Distortion Without Cross-Family Calibration:** Rank-based `1.0:1.0` merging of unequal-size partitions (`68` vs `27`) turns low-evidence matches from the small partition into Top-8 spoilers against secondary intents in the large partition.
4. **Development Feasibility vs. Independent Qualification:**
   - Passing development feasibility on `N=370` (`E6_tau_9_0_full_12_0`) **is NOT independent qualification**.
   - First, Baseline `E-0` (`v4`) ALREADY scored `96.10%` Macro Recall@8 on this historical dev pool (contrast `85.07%` on unseen Confirmation Suite v4), meaning this dev pool exhibits strong historical saturation (`31/31` synonym hits saturated, `0.13 pp` FPR margin left on `E6_tau_9_0_full_12_0`).
   - Second, a candidate operating at `9.8684%` dev FPR with documented single-prompt `PH2-075` consensus fragility carries high risk of exceeding `10%` FPR or failing `0%` capability-gap injection under distribution shift on unseen `Dev-Extension v1` or future blind suites.

---

## 7. Evidence-Backed Research Questions for Track B

Based strictly on Track A failure evidence, future Track B (e.g., `SkillRouter`-inspired or alternative local-first architectures) should investigate:

1. **Corpus-Anchored Negative Contrastive Weighting (`E-1` FP Attribution):** Instead of naive BM25 over unweighted `SKILL.md` prose (`12/14` generic-token FPs + `2/14` `avgdl` shifts), can calibrated log-odds / discriminative term weighting (penalizing terms frequent in negative coding prompts while holding BM25 length-norm invariant on long cards) recover sparse skills **without** raising negative FPR above `2–3%`?
2. **Joint Abstention Calibration vs. Single-Channel Consensus (`PH2-075` Attribution):** Why did `top1_meta == top1_full` fail on `PH2-075` (`8.66 / 11.68`) and `10/14` negative controls? Can calibrated confidence modeling (margin over runner-up, negative-background likelihood ratio, or capability-gap entropy rather than unnormalized scalar BM25 thresholds) enforce strict out-of-domain rejection?
3. **Open-Vocabulary / Sub-Span Intent Factorization Beyond Closed Verb Lists (`DEV2-125/127/132`, `VAL1-080`):** Without brittle regex/32-verb allowlists and without an artificial `M <= 2` cliff, how can deterministic local retrieval extract **3+ distinct skill aspects** without fragmenting coherent single-skill prompts into spurious unigrams?
4. **Globally Normalized Multi-Skill Set Selection vs. Arbitrary Partition Interleaving (`DEV-DIAG-022`, `VAL1-083`):** Rather than merging disjoint `68/27` rank lists that strip calibrated evidence magnitude, can set-cover / submodular MMR selection over globally comparable relevance scores preserve multi-intent coverage across both GSD and General families without displacing required secondary GSD skills?
5. **Independent Blind Validation Discipline:** Any Track B candidate must demonstrate `< 5%` FPR upper confidence bound and `0%` capability-gap injection with comfortable score margins before requesting `AUTH-07` (`Dev-Extension v1`) evaluation.
