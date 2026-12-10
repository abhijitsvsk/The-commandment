# THE COMMANDMENT — PROPOSED TRACK B DRR HISTORICAL REGRESSION EVALUATION PROTOCOL (REVISION 2, FROZEN FOR CONDITIONALLY AUTHORIZED RUN)

**Status:** `FROZEN REVISION 2 — CONDITIONALLY AUTHORIZED FOR HISTORICAL REGRESSION ONLY`  
**Supersedes (Non-Destructively):** [DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL.md) (Rev1 preserved untouched at SHA-256 `8bfca2da8a87f884181afe488d31fb879702f122042a4796782550461380411b`)  
**Important Governance Notice:** Historical evaluation over $N=370$ is strictly a **regression and diagnostic** evaluation under `TRACK-B-AUTH-HIST-REG-2026-12-09`. It does **not** authorize `AUTH-07`, `Dev-Extension v1`, quarantined confirmation suites, fresh `N=400` data creation (`D-B6`), `BM25F` (`D-B3`), `B3` (`D-B4`), `B5` (`D-B5`), production hook activation, or candidate freezing.

---

## 0. Mandatory Pre-Execution Corrections Applied vs Revision 1

| Correction Item | Revision 1 Defect | Revision 2 Corrected Contract | Justification |
|---|---|---|---|
| **1. Constituent Dataset Counts** | Erroneously transcribed `Diagnostic_v1 = 26` and `Diagnostic_v2 = 164`. | Corrected to canonical **`Frozen_Phase2 = 80`**, **`Diagnostic_v1 = 30`**, **`Diagnostic_v2 = 160`**, **`Validation_v1 = 100`** (Total `370`, $N_{\text{req}} = 154$). | Reconciled directly against disk JSONL files, `router_v5_historical_dataset_partition_integrity_audit.md` (`80, 30, 160, 100`), and `AUTH-06` `telemetry_E0_baseline.jsonl` (`{'Diagnostic_v1': 30, 'Diagnostic_v2': 160, 'Frozen_Phase2': 80, 'Validation_v1': 100}`). |
| **2. Quarantine-Boundary Rule** | Instructed active overlap checks reading `Dev-Extension v1` and quarantined confirmation files. | Replaced with strict **allowlist-only dataset intake + verification against pre-existing authorized partition-integrity records** ([router_v5_historical_dataset_partition_integrity_audit.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_historical_dataset_partition_integrity_audit.md) and `AUTH-06` `dataset_hashes`). Never open, load, hash, or compare restricted files. | Conditional authorization strictly prohibits reading restricted files. Existing SHA-256 allowlist & partition audit suffice cleanly. |
| **3. Fixed Latency Schedule & Outlier Instrumentation** | Left schedule choice open (`370x22` vs `370x20`) and did not mandate per-call tuple capture. | Frozen at: **Python 3.14.2**, **`80` warmup calls**, **`370 × 22 = 8,140` timed calls** per configuration, **nearest-rank P95 index `7732`** ($\lceil 0.95 \times 8140 \rceil - 1$), GC disabled during timed calls and restored via `finally`, recording `(prompt_id, rep_idx, elapsed_ns)` in memory with reporting outside timed loops, retaining all outliers, strict `P95 < 50 ms`, zero unsupported causation claims. | Satisfies exact Section 3 & Section 9 conditions of the conditional authorization. |

---

## 1. Canonical Dataset Manifest & Allowlist (`N = 370`, `N_req = 154`)

Only these 8 allowlisted files under `commandment_phase2/architecture_investigation/` may be opened; exact SHA-256 verification and `1:1` prompt–label key & category (`primary_partition`) parity are mandatory before any routing call:

| Constituent Partition | Prompt File & Pinned SHA-256 | Label File & Pinned SHA-256 | $N$ | Neg | Single | Multi | CapGap | Cross | $N_{\text{req}}$ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Frozen_Phase2` | `phase2_tuning_prompts_frozen_v1.jsonl` (`1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70`) | `phase2_tuning_labels_final_v1.jsonl` (`46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c`) | **80** | 40 | 15 | 10 | 10 | 5 | **25** |
| `Diagnostic_v1` | `development_diagnostic_prompts_v1.jsonl` (`4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530`) | `development_diagnostic_labels_v1.jsonl` (`baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f`) | **30** | 12 | 8 | 4 | 4 | 2 | **12** |
| `Diagnostic_v2` | `development_diagnostic_prompts_v2.jsonl` (`155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12`) | `development_diagnostic_labels_v2.jsonl` (`42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741`) | **160** | 60 | 48 | 24 | 18 | 10 | **72** |
| `Validation_v1` | `development_validation_prompts_v1.jsonl` (`91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481`) | `development_validation_labels_v1.jsonl` (`0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724`) | **100** | 40 | 30 | 15 | 10 | 5 | **45** |
| **Aggregate Pool** | **4 Allowlisted Prompt Files** | **4 Allowlisted Label Files** | **370** | **152** | **101** | **53** | **42** | **22** | **154** |

- **Partition-Integrity Provenance:** Verified via existing authorized audit [router_v5_historical_dataset_partition_integrity_audit.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_historical_dataset_partition_integrity_audit.md) and `AUTH-06` `router_v5_auth06_experiment_results.json` (`dataset_hashes`). Zero access to restricted datasets or `Dev-Extension v1`.

---

## 2. Configuration Matrix Under Evaluation (Sealed Implementations)

| Config ID | Gate | Retrieval Metadata | Fusion Method | Role |
|---|---|---|---|---|
| `B0` | Frozen v4 raw `Q0` | Original v4 (`95` docs) | Legacy RRF (`k=60`, `+0.5` rule) | Baseline parity (`v4` / `E-0`) |
| `B1` | Frozen v4 raw `Q0` | Enriched v5 (`95` docs) | Legacy RRF (`k=60`, `+0.5` rule) | Metadata effect under RRF (`B1 - B0`) |
| `B2-A` | Frozen v4 raw `Q0` | Original v4 (`95` docs) | Exact integer score-aware (`N_int` / $S$) | Score fusion effect on v4 meta (`B2-A - B0`) |
| `B2-B` | Frozen v4 raw `Q0` | Enriched v5 (`95` docs) | Exact integer score-aware (`N_int` / $S$) | Joint factorial + interaction `(B2-B - B1) - (B2-A - B0)` |

No parameter tuning, threshold edits, metadata modifications, retries, or extra configurations are permitted.

---

## 3. Mandatory Parities & Hard Safety Invariants

1. **B0 Exact Parity (`370 / 370`):** Every prompt's 5-key public output from `B0.route(q)` must match both `TheCommandmentRouterV4.route(q)` AND logged `AUTH-06` `E0_baseline` output (`0` mismatches).
2. **Cross-Cell Activation & Internal Gate Parity (`370 / 370`):** Across `B0`, `B1`, `B2-A`, `B2-B`, every prompt must yield identical `gate_active`, identical internal `gate_reason` (`EXTERNAL_PROVIDER_UNSUPPORTED`, `GATE_CLOSED`, `RULE`, `CONSENSUS`, `META`), and identical canonical `activation = gate_active OR (len(top8) > 0)`.
3. **Output & Suppression Invariants:** Closed gate (`not gate_active`) implies `top8 == []` and `decision == "ABSTAIN"`; gate-open empty shortlist implies `decision == "ABSTAIN"`, `reason == "ALL_CANDIDATES_SUPPRESSED"`, `gate_active == True`; `top8` contains `<= 8` unique cataloged skill IDs; early provider & candidate suppressions preserved identically. Any violation invalidates the run.

---

## 4. Required Metrics & Factorial Analysis

- **Metrics (report exact numerators, denominators, unrounded values, and 4-decimal percentages):**
  `Macro Recall@8` (`N=154`), `Single-Skill Recall` (`N=101`), `Multi-Skill Recall` (`N=53`), `CMSR@8` (`N=53`), `Required Precision@8` (`N=154`), `Coverage@8` (`N=154`), `Negative-Control FPR` (`N=152`), `Capability-Gap Injection` (`N=42`), `Cross-Provider Required Recall (CPRR@8)` (`N=22`) & `GCP Bleed`, `GSD Recall` & `Non-GSD Recall`.
- **Factorial & Subgroup Decomposition:**
  - Compute paired deltas: `B1 - B0`, `B2-A - B0`, `B2-B - B1`, `B2-B - B2-A`, and factorial interaction `(B2-B - B1) - (B2-A - B0)` across all primary/supplementary metrics.
  - Stratify results cleanly into **rule-triggered** (`rule_active == True`) vs **non-rule-triggered** (`rule_active == False`) required prompts because score-aware fusion permits within-rule reordering alongside non-rule differences.
  - Inspect all changed shortlists, gained/lost required skills, the 4 Track A non-gate multi-skill misses (`DEV2-125`, `DEV2-127`, `DEV2-132`, `VAL1-080`), the Track A metadata gains/regressions (`VAL1-057`, `DEV2-125`, `VAL1-080`, `DEV2-156`, `DEV-DIAG-022`), and the 14 Track A `E-1` negative-control FPs.
  - Compare directly against archived `AUTH-06` `E-0`, `E-1`, and frozen `E6_tau_9_0_full_12_0`.

---

## 5. Frozen Latency Measurement Contract (`N = 8,140` per Config)

- **Runtime:** Python `3.14.2`, single-thread CPU, `time.perf_counter_ns()`.
- **Warmup:** First `80` prompts (`Frozen_Phase2`), unrecorded.
- **Timed Loop:** `370` historical dev prompts × `22` repetitions = **`8,140` timed calls** per configuration, calling public `.route(prompt)` (no file I/O or diagnostic serialization inside timed section).
- **GC & Recording:** `gc.disable()` before timed loop and restored via `finally`; inter-config `gc.collect()` outside timed loops. Record `(prompt_id, rep_idx, elapsed_ns)` per call in pre-allocated Python memory lists for outside-the-loop outlier inspection (top outliers with prompt ID, category, gate state, rep index).
- **Percentiles & Pass Rule:** Nearest-rank `ceil(p * 8140) - 1` (`P50` idx `4069`, `P90` idx `7325`, **`P95` idx `7732`**, `P99` idx `8058`), retaining ALL outliers, verifying `P95 < 50.0 ms`. Report `cold_start_ms`, `mean`, `P50`, `P90`, `P95`, `P99`, `max`, hardware, and interpreter without attributing unmeasured OS scheduling or GC causation.
