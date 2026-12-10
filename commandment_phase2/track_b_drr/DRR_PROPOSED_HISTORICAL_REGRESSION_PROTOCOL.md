# THE COMMANDMENT — PROPOSED TRACK B DRR HISTORICAL REGRESSION EVALUATION PROTOCOL (`N = 370`)

**Status:** `PROPOSED — NOT AUTHORIZED FOR EXECUTION`  
**Important Governance Notice:** Per `PROTOCOL.md` (`d45a16bc...`) and human Track B conditions, this protocol defines an optional secondary **regression and diagnostic** evaluation over the historical development pool (`N = 370`). It does **not** authorize execution, does **not** constitute independent qualification evidence (which requires separate `N = 400` fresh data under `D-B6`), and **must not** touch `Dev-Extension v1` or quarantined confirmation suites.

---

## 1. Exact Dataset Manifest & Integrity Requirements (`N = 370`, `N_req = 154`)

All runs MUST verify exact file existence, exact byte/line counts, partition separation, and SHA-256 checksums before loading prompts:

| Source Partition | Prompt File & Verified SHA-256 | Label File & Verified SHA-256 | Prompts |
|---|---|---|---:|
| `Frozen_Phase2` | `phase2_tuning_prompts_frozen_v1.jsonl` (`1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70`) | `phase2_tuning_labels_final_v1.jsonl` (`46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c`) | 80 |
| `Diagnostic_v1` | `development_diagnostic_prompts_v1.jsonl` (`4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530`) | `development_diagnostic_labels_v1.jsonl` (`baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f`) | 26 |
| `Diagnostic_v2` | `development_diagnostic_prompts_v2.jsonl` (`155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12`) | `development_diagnostic_labels_v2.jsonl` (`42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741`) | 164 |
| `Validation_v1` | `development_validation_prompts_v1.jsonl` (`91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481`) | `development_validation_labels_v1.jsonl` (`0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724`) | 100 |

- **Category Strata:** `Negative Controls = 152`, `Single-Skill = 101`, `Multi-Skill = 53` (`154` required-skill evaluation prompts total), `Capability Gaps = 42`, `Cross-Provider Edge = 22`.
- **Hard Exclusion Check:** Explicitly assert zero overlap by prompt ID and normalized text against `Dev-Extension v1` and all quarantined confirmation files prior to scoring.

---

## 2. Configuration Matrix Under Evaluation

| Config ID | Gate | Retrieval Metadata | Fusion Method | Role in Factorial Design |
|---|---|---|---|---|
| `B0` | Frozen v4 raw `Q0` | Original v4 (`95` docs) | Legacy RRF (`k=60`, `+0.5` rule) | Parity anchor (`E-0` / Router v4) |
| `B1` | Frozen v4 raw `Q0` | Enriched v5 (`95` docs) | Legacy RRF (`k=60`, `+0.5` rule) | Metadata effect under fixed RRF (`B1` vs `B0`) |
| `B2-A` | Frozen v4 raw `Q0` | Original v4 (`95` docs) | Exact rational score-aware fusion (`S`) | Score-fusion effect on v4 meta (`B2-A` vs `B0`) |
| `B2-B` | Frozen v4 raw `Q0` | Enriched v5 (`95` docs) | Exact rational score-aware fusion (`S`) | Interaction effect: enriched meta + score-aware (`B2-B` vs `B1`, `B2-B` vs `B2-A`) |

---

## 3. Mandatory Parities, Invariants & Hard Stop Conditions

1. **Exact `B0` Baseline Parity (`370 / 370`):** `B0.route(q)` MUST match both `TheCommandmentRouterV4.route(q)` and existing Track A `AUTH-06` `E0_baseline` telemetry across all 5 public keys (`decision`, `top8`, `effective_score`, `gate_active`, `reason`) on all `370` prompts (`0` mismatches allowed).
2. **Cross-Cell Per-Prompt Activation Parity (`370 / 370`):** Using canonical scorer activation `activation(p) = gate_active(p) OR (len(top8(p)) > 0)`, every prompt $p \in \{1..370\}$ MUST produce identical `gate_active(p)` and `gate_reason(p)` across `B0`, `B1`, `B2-A`, and `B2-B`.
3. **Closed-Gate Invariant:** Any prompt with `not gate_active` and `len(top8) > 0` invalidates the run immediately.
4. **Frozen Input Hashes:** Runtime SHA-256 verification of `profiles.json` (`fd1001c1...`), `v4` metadata (`6204ea03...`), and `v5` metadata (`d1831b34...`) prior to run; `.agents/hooks.json` must remain `enabled=false`.

---

## 4. Required Metrics & Factorial Paired Comparisons

Report exact numerators, denominators, unrounded ratios, and percentages to 4 decimal places for all 4 cells using the approved `score_router_v5.py` metric definitions:

- **Primary & Supplementary Recall Metrics:**
  - `Macro Recall@8` (`N = 154`)
  - `Single-Skill Macro Recall@8` (`N = 101`)
  - `Multi-Skill Macro Recall@8` (`N = 53`)
  - `Complete Multi-Skill Recovery (CMSR@8)` (`N = 53`)
  - `Coverage@8` (`N = 154`), `Required Precision@8` (`N = 154`), `GSD Recall@8` (`N = 9` open required GSD prompts), `Non-GSD Macro Recall@8`
- **Safety & Cross-Provider Metrics (Verify Identical Expected Activation FPR & CapGap Under Frozen Gate):**
  - `Negative-Control FPR` (`N = 152` — expected `1 / 152 = 0.6579%` across all 4 cells under frozen original gate; report actual)
  - `Capability-Gap Injection Rate` (`N = 42` — expected `0 / 42 = 0.0000%` across all 4 cells; report actual)
  - `Cross-Provider Required Recall (CPRR@8)` (`N = 22`) and `cross_provider_gcp_bleed` (`early` abstention vs multi-cloud recovery)
- **Paired Factorial Contrasts (`B2-A vs B0`, `B1 vs B0`, `B2-B vs B1`, `B2-B vs B2-A`):**
  - Enumerate every prompt with changed recall, changed Top-8 set, or changed Top-8 rank ordering.
  - Isolate within-rule vs non-rule re-ordering caused by `rule_priority` + continuous score normalization `S` (vs RRF `+0.5` flat bonus + rank reciprocals).
- **Candidate Ranking & Failure Attribution (Track A Benchmark Targets):**
  - Track explicitly whether score-aware fusion recovers any of the 4 Track A non-gate multi-skill misses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`) without decomposition, since all missing skills were in the lexical union (`3_raw_union`).
  - Quantify how isolating the frozen raw-`Q0` gate from enriched retrieval in `B1` and `B2-B` compares against `AUTH-06` `E1_metadata` (`96.9697%` recall, `15/152 = 9.8684%` FPR) and `E6_tau_9_0_full_12_0` (identifying whether keeping the frozen `Q0` gate suppresses the `14` `E-1` metadata false positives while preserving `DEV2-125` / `VAL1-080` Top-8 ranking gains, without losing `DEV-DIAG-022`). Do not predict outcome prior to authorized run.

---

## 5. Latency Schedule & Comparison Against `AUTH-06`

- **Latency Contract:** Single-thread Python 3.14.2, `perf_counter_ns()`, GC disabled inside timed loop and restored in `finally`, inter-config `gc.collect()`, zero diagnostic telemetry/IO in `route()`. Proposed historical regression latency schedule: `80` warmups + `370 x 22 = 8,140` (or `370 x 20 = 7,400` — specify fixed count before run, conventional nearest-rank `ceil(p * N) - 1`), retaining all max outliers and checking strict `P95 < 50 ms`.
- **Direct Historical Baseline Comparison Matrix:** Compare all 4 DRR cells side-by-side against logged `AUTH-06` metrics (`E0_baseline`: `96.1039% / 0.6579% / 0% / 0.9086 ms`; `E1_metadata` & `E6_tau_9_0_full_12_0`: `96.9697% / 9.8684% / 0% / 1.2807 ms`), clearly labeling results as **Historical Regression Only — Not Independent Selection or Qualification**.

---

## 6. Governance & Authorization Gate

- Execution of this protocol requires explicit human authorization referencing its exact file hash.
- Do not reuse historical regression numbers to promote `B1`, `B2-A`, or `B2-B` to `AUTH-07`; fresh `N = 400` data (`D-B6`) remains required for Track B model selection.
