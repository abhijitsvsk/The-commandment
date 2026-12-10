# The Commandment — Router v5 Implementation Report

**Document Status:** `AUTH-05 IMPLEMENTATION COMPLETE — AWAITING AUTH-06`  
**Specification Reference:** [ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md) (Revision 2, SHA-256 `676aa050031189c08d97dae6f3168053702f87445efa8071487d0d09b36ff309`)  
**Decision Register Reference:** [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md) (Revision 2, SHA-256 `4845c9c33d53dd68408c8515b09635e8c5aac8e0886313aa6b082bf499b16c19`)  
**Active Governance Records:** [phase1_6_calibration_decision_log_v58.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v58.md) and [phase1_6_calibration_manifest_v60.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v60.json)  

---

## 1. Implemented Architecture & Isolation Boundaries

- **`VERIFIED` Isolated Runtime:** Router v5 is implemented completely isolated in `commandment_phase2/router_v5/` using **Python 3.14 standard library only**, single-threaded CPU execution, zero network calls, zero runtime ML models/vector DBs, and zero disk writes inside `route()`.
- **`VERIFIED` Router v4 Unchanged:** [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) retains exact SHA-256 `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` and byte length `20,760`.
- **`VERIFIED` Production Hooks Disabled:** [.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) has `phase0-spike-hook.enabled = false`.
- **`VERIFIED` Track Separation (`AMD-D9-A`):** Primary Router v5 (`E-0`..`E-7`) is implemented cleanly without SkillRouter-inspired Track B changes (decoupled aspect gating / Approach C).

---

## 2. File Inventory & Hashes

Core source, data, config, test, and harness modules live in [commandment_phase2/router_v5/](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5):
1. [the_commandment_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/the_commandment_router_v5.py) — Public router class (`route()`, `route_with_diagnostics()`, `from_experiment_config()`), routing matrix (`E-0`..`E-7`), `Q_0` frozen/scalar gates, and suppressors.
2. [v5_decomposition.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_decomposition.py) — Exact v4 `tokenize()` + conservative Approach A parser (`decompose_query()`) supporting contractions, quoted-span protection, 32 base + 32 `-ing` verbs, and shared-tool guards.
3. [v5_synonyms.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_synonyms.py) — Position-outer left-to-right domain-anchored synonym expander (`OR` anchors, v4-token validation, non-recursive single-pass).
4. [v5_metadata.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_metadata.py) — Canonical `95`-skill deduplicator (`profiles.json` `97` -> `95`), provenance-backed `SKILL.md` extractor, positive-field serializer, and validator.
5. [v5_retrieval.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_retrieval.py) — `BM25Engine`, `channel_rrf_v4_global`, `aspect_channel_fusion_top_k`, `merge_disjoint_families` (`w_gsd=w_gen=1.0`), and exact `Fraction` `nmarrf_fuse_and_filter` (`k=60`, `+1/6` rule bonus, `AMD-D3-A` tie-breaking).
6. [v5_experiment_config.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_experiment_config.json) — Independent presets for `E-0`..`E-6`, Dev/E-7 latency schedules, and `NO_FREEZE_DO_NOT_CONSUME_DEV_EXT` stop rules.
7. [skill_metadata_router_v5.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/skill_metadata_router_v5.json) — Authored `95`-skill metadata (`mean=50.83`, `min=12`, `max=128` tokens; `v4_tokens` prefixes preserved; `anti_triggers` audit-only; verified `SKILL.md` paths/hashes/lines).
8. [v5_synonyms.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_synonyms.json) — `30` authored rules (`12` acronym exceptions `SYN-ACR-01..12` + `18` domain-anchored `n>=2` phrase rules) with `SKILL.md` provenance.
9. [score_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/score_router_v5.py) — Binding scorer (`activation(p) = gate_active(p) OR len(top8(p)) > 0`), `FAIL_INVALID_RUN` invariant enforcement, 7-stage macro recall, `E-3`/`E-5`/`E-6` selection & rollback logic.
10. [benchmark_latency_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/benchmark_latency_v5.py) — Canonical Python `3.14` 8,000/8,100-run single-thread CPU harness (`ceil(p*N)-1`, `try/finally` GC restore, supplementary legacy comparison, synthetic smoke mode).
11. [test_router_v5_synthetic.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/test_router_v5_synthetic.py) — `10`-suite comprehensive stdlib verification covering all Section 7 scenarios.
12. [v5_implementation_manifest.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_implementation_manifest.json) — Canonical SHA-256 ledger for every file in `commandment_phase2/router_v5/` (check exact verified hashes inside `v5_implementation_manifest.json` and `phase1_6_calibration_manifest_v60.json`).

---

## 3. Specification-to-Code Traceability (`AMD-D1-A`..`AMD-D9-A`)

| Amendment | Spec Section | Code Implementation Location | Status |
| :--- | :--- | :--- | :--- |
| **`AMD-D1-A`** | §6.2 | [v5_retrieval.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_retrieval.py) (`aspect_channel_fusion_top_k`, `nmarrf_fuse_and_filter` `rule_bonus=Fraction(1,6)`) | `VERIFIED` |
| **`AMD-D1-B`** | §6.1, §2 | [the_commandment_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/the_commandment_router_v5.py) (`_route_core` matrix, `97/95` asymmetry preserved in `E-0`..`E-3`) | `VERIFIED` |
| **`AMD-D2-A`** | §5 | [v5_decomposition.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_decomposition.py) (`decompose_query`, contraction-safe quote detection) | `VERIFIED` |
| **`AMD-D3-A`** | §6.2 | [v5_retrieval.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_retrieval.py) (`(-tot_sc, r0 or 999999, sid)` exact `Fraction` sort) | `VERIFIED` |
| **`AMD-D4-A`** | §6.1, §6.2 | [v5_retrieval.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_retrieval.py) (`top_k=15`, `secondary_only_starved` diagnostic) | `VERIFIED` |
| **`AMD-D5-A`** | §3 | [v5_metadata.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_metadata.py) + [skill_metadata_router_v5.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/skill_metadata_router_v5.json) (`95` canonical skills) | `VERIFIED` |
| **`AMD-D6-A`** | §4.1–4.3 | [v5_synonyms.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_synonyms.py) + [v5_synonyms.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_synonyms.json) | `VERIFIED` |
| **`AMD-D6-B`** | §4.4 | [the_commandment_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/the_commandment_router_v5.py) (`gate_q_tokens = q_tok_raw`, `expanded_gate_counterfactual`) | `VERIFIED` |
| **`AMD-D7-A`** | §7 | [v5_retrieval.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_retrieval.py) + [the_commandment_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/the_commandment_router_v5.py) (`68/27`, `w_gsd=w_gen=1.0`, `M=0` retained) | `VERIFIED` |
| **`AMD-D8-A`** | §9.1 | [score_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/score_router_v5.py) (`compute_activation`, `FAIL_INVALID_RUN`) | `VERIFIED` |
| **`AMD-D8-B`** | §9.2 | [benchmark_latency_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/benchmark_latency_v5.py) (`nearest_rank_index`, `try/finally` GC, Python 3.14) | `VERIFIED` |
| **`AMD-D8-C`** | §10 | [score_router_v5.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/score_router_v5.py) + [v5_experiment_config.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/v5_experiment_config.json) | `VERIFIED` |
| **`AMD-D9-A`** | §1 | Primary track isolated; Track B excluded | `VERIFIED` |

---

## 4. Test Results, Known Limitations & Synthetic Latency

- **Synthetic Unit Suite (`VERIFIED`):** `test_router_v5_synthetic.py` passed **10 / 10** test suites (`0.551s`, exit code `0`) under Python `3.14.2`. See full trace in [ROUTER_V5_SYNTHETIC_VERIFICATION_REPORT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/router_v5/ROUTER_V5_SYNTHETIC_VERIFICATION_REPORT.md).
- **Synthetic 8,000-Invocation Latency Smoke Observation (`VERIFIED` synthetic ONLY — `UNVERIFIED` on corpus/qualification):**  
  Executed on `E-5` composite across synthetic smoke schedule (`80` prompts $\times 100$ reps, `80`-prompt warmup, `gc.disable()`, `time.perf_counter_ns()`):
  - Cold-start `__init__()`: `61.0542 ms` | Mean: `4.1059 ms` | P50 (`L[3999]`): `1.9894 ms` | **P95 (`L[7599]`): `12.2507 ms`** (`< 50.0 ms`, legacy `L[7600]`: `12.278 ms`) | P99 (`L[7919]`): `32.1574 ms` | Max (`L[7999]`): `664.2522 ms`.
  - This measures synthetic smoke throughput (`243.45 QPS`) only and does **NOT** constitute empirical Dev Pool (`E-0`..`E-6`) or `Dev-Extension v1` (`E-7`) qualification.
- **Known Limitations / Non-Defects:**
  1. `50 / 95` skills in `skill_metadata_router_v5.json` naturally fall outside `50–80` tokens (`min=12` on `gsd-join-discord`, `max=128` on `modern-web-guidance`, `mean=50.83`) because brief GSD files legitimately contain fewer distinct terms and Revision 2 forbids artificial padding (`D5`).
  2. Empirical accuracy (`MacroRecall@8`, `FPR`, `CapGap`) on historical `N=370` and blind `Dev-Extension v1` (`N=150`) is **`UNVERIFIED` / `BLOCKED`** pending `AUTH-06` and `AUTH-07`.
- **Unresolved Code Defects:** None known within approved Revision 2 specification scope (during verification, 2 initial unit-test assertion typos in `test_router_v5_synthetic.py` and 1 missing `stages` dict key on early `EXTERNAL_PROVIDER_EARLY_ABSTAIN` diagnostics were **`FIXED`** and re-verified).

---

## 5. Authorization Status

- **`AUTH-01`..`AUTH-05`:** **`VERIFIED` / ENACTED** (`v56` + `v58` Decision Logs).
- **`AUTH-06` (Dev Pool `E-0`..`E-6`):** **`BLOCKED`** — awaiting explicit human authorization.
- **`AUTH-07`..`AUTH-10`:** **`BLOCKED`**.
- **`AUTH-11` (Production Hook / Deploy):** **`BLOCKED` / STRICTLY PROHIBITED** (`.agents/hooks.json` verified `enabled = false`).
