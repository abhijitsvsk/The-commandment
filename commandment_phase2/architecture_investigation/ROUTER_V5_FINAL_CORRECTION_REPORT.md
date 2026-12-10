# The Commandment — Router v5 Final Specification Correction Report

**Document Status:** `FINAL TARGETED CORRECTION REPORT — NO IMPLEMENTATION OR EXECUTION ENACTED`  
**Audit Posture:** Revision 1 baseline files are preserved verbatim on disk; Revision 2 updated specifications resolve all six requested amendments while retaining the seven unchanged engineering recommendations (`AMD-D1-A`, `AMD-D3-A`, `AMD-D4-A`, `AMD-D5-A`, `AMD-D6-B`, `AMD-D8-A`, `AMD-D9-A`). Zero corpus experiments were executed, zero restricted datasets were opened, Router v4 remains unchanged, and [.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json) has `phase0-spike-hook.enabled = false`.

---

## 1. File Preservation, Deliverable Inventory, and SHA-256 Hashes

| Artifact | Role | Bytes | Lines | Verified SHA-256 |
| :--- | :--- | :---: | :---: | :--- |
| [ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md) | Preserved Rev 1 Spec baseline | `38,817` | `314` | `0d228f6beb6969e98d85131e0f8255c1f6f07f885b0d94f75f703641ebbafaf5` |
| [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER_REV1_ARCHIVE.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER_REV1_ARCHIVE.md) | Preserved Rev 1 Register baseline | `18,554` | `71` | `2922c40d2bbc65cdfedf94adb5a204c35c2259eb2fdda531184dc691faf386f9` |
| [ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md) | **Revised Spec (Rev 2)** | `42,138` | `346` | `676aa050031189c08d97dae6f3168053702f87445efa8071487d0d09b36ff309` |
| [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER.md) | **Revised Register & 13-Item Ballot (Rev 2)** | `17,028` | `97` | `4845c9c33d53dd68408c8515b09635e8c5aac8e0886313aa6b082bf499b16c19` |
| [the_commandment_router_v4.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py) | Unmodified Router v4 reference | `20,760` | `433` | `71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51` |

---

## 2. Exact Before / After Contracts for All Six Revised Amendments

### 2.1 `AMD-D7-A` — Structural Family Starvation Fixed (`w_gsd = w_gen = 1.0`)
- **Before ([Spec Rev 1 #L245-L251](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L245-L251)):** Used `w_gsd = 1.0`, `w_gen = 0.5`. Weakest GSD Top-15 candidate ($1/75 \approx 0.01333$) strictly exceeded strongest General candidate ($1/122 \approx 0.00820$), causing **0** General skills to survive merged Top-15 or Top-8 when GSD returned 15 positive candidates.
- **After ([Spec Rev 2 #L235-L253](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L235-L253)):** Sets equal family merge weights **`w_gsd = w_gen = 1.0`** over disjoint partitions ($68 \cap 27 = \emptyset \implies S_{\text{fam}}(s) \le 1/61$), deterministic tie-break `(-S_fam(s), fam_rank(s), fam_priority(s) [0 if has_gsd_intent and GSD else 1], local_rm(s) or 999999, s)`, `family_boundary_miss_count` / `top8_gen_count` telemetry, and mandatory balanced & reverse-alphabetical mixed-family synthetic fixtures (`15` GSD + `15` GEN -> **7 GEN / 8 GSD** in Top-15, **4 GEN / 4 GSD** in Top-8; `z-required-gen` survives reverse-alphabetical bias). No empirical superiority is claimed before authorized experiments.

### 2.2 `AMD-D1-B` — Unsplit Routing & `M=0` / Hierarchy Contradiction Resolved
- **Before ([Spec Rev 1 #L218-L222](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L218-L222) vs `#L242-L252`):** Claimed `E-4` and `E-5` unsplit `M=0` reverted to full-list v4 global channel RRF ("Guarantees zero regression on single-skill/unsplit queries vs `E-0`/`E-1`/`E-2`"), directly contradicting §7.2 hierarchical partitioning. Also lacked explicit `97/95` non-dedup proof for `E-3` and complete score/depth/`effective_score` semantics per branch.
- **After ([Spec Rev 2 #L207-L223](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L207-L223)):**
  - Complete routing matrix across `E-0`..`E-7` (`M=0` and `M=2`).
  - Whenever `D7` hierarchy is enabled (`E-4`, `E-5..E-7` with `D7` on), `M=0` **retains partitioned `68/27` hierarchical retrieval + `1/6` rule bonus** instead of silently reverting to global retrieval.
  - `E-3` explicitly retains global `97` (`full`/`name`) / `95` (`meta`) via v4 dict-comprehension channel mapping — introducing zero separate corpus deduplication intervention.
  - Removed unsupported empirical zero-regression guarantees; algorithmic parity is stated strictly for identical inputs, indexes, parameters, and ranking logic. Public `effective_score` remains raw `Q_0` v4 gate score semantics across every branch.

### 2.3 `AMD-D2-A` — Parser Precedence & Contraction / Quoted-Span Resolution
- **Before ([Spec Rev 1 #L141-L182](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L141-L182)):** Single regex `["\'`()\[\]{}]` rejected apostrophes inside approved lead-in contractions (`"i'd like to"`, `"we'd like to"`, `"let's"`) and `"don't"`, while `SEPARATORS_RE` missed dangling end-of-string `"Audit cookies and "` after `.strip()` (producing `NO_SEPARATOR` instead of `EMPTY_CLAUSE` when tested synthetically).
- **After ([Spec Rev 2 #L139-L202](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L139-L202)):**
  - Exact 8-step order: `EMPTY` -> `REJECT_STRUCTURAL` (non-apostrophe) -> `REJECT_QUOTED_SPAN` (runs `SINGLE_QUOTED_SPAN_RE` BEFORE masking whitelisted intra-word contractions/possessives, then rejects any stray `'`) -> `REJECT_NEGATION` -> `SUBORDINATE_WHILE` -> `REJECT_SUBORDINATE` -> `NO_SEPARATOR` / `EMPTY_CLAUSE` (with `(?=\s|$)` lookahead in `SEPARATORS_RE`) -> `INVALID_CLAUSE` -> `DEDUP_SINGLE` / `APPROACH_A_OVERFLOW` / `AMBIGUOUS_SHARED_TOOL`.
  - Expanded mandatory fixtures from `14` to `21` (`D2-01`..`D2-21`), preserving `D2-13 -> SUBORDINATE_WHILE`, `"i'd/we'd/let's"` -> `M=2`, `"Audit 'foo and bar'..."` -> `REJECT_QUOTED_SPAN`, `"Don't..."` -> `REJECT_NEGATION`, overlapping precedence, and empty clauses (`EMPTY_CLAUSE`).

### 2.4 `AMD-D6-A` — Left-to-Right Position-Outer Synonym Semantics
- **Before ([Spec Rev 1 #L102-L106](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L102-L106)):** Sorted rules outer-loop by `(-len(trigger), rule_id)`, which could match a downstream overlapping longer phrase before an earlier left-aligned match, and lacked explicit overlapping/repeated/missing-anchor/non-recursive fixtures.
- **After ([Spec Rev 2 #L68-L137](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L68-L137)):**
  - Position-outer left-to-right scan (`i = 0 .. n-1`): at each position `i`, evaluate eligible rules matching `stream[i:i+L] == trigger`, OR domain-anchor check (`bool(anchors & anchor_universe)`), and `rule_id not in fired_rules`; choose `max L` then `min rule_id`; consume `[i, i+L)`; append only unseen tokens; never recursively scan appended tokens; validate all `append_tokens` against `tokenize() == [tok]`; require canonical `SKILL.md` provenance (`SYN-ACR-01..12` grounded); added `SYN-01..05` fixtures while preserving raw-`Q_0` operational gating (`AMD-D6-B`).

### 2.5 `AMD-D8-B` — Warmup Amendment, Conventional Nearest-Rank Percentiles, & `E-7` Schedule
- **Before ([Spec Rev 1 #L285-L293](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L285-L293)):** Used 80-prompt warmup without marking departure from [Protocol v5 #L284](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_architecture_experiment_protocol_v5.md#L284)'s 20-query warmup, used legacy `int(p * N)` (`L[7600]`), lacked distinct full-population `E-7` schedule, and lacked `try/finally` GC restoration.
- **After ([Spec Rev 2 #L267-L294](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L267-L294)):**
  - Explicitly flags full-pass warmup (`80` Dev / `150` E-7 prompts) as proposed methodology amendment `AMD-D8-B`.
  - Adopts conventional nearest-rank formula `ceil(p * N) - 1`: **Dev `N=8,000`** (`80 x 100`, **`P95 = L[7599]`**); **Proposed `E-7` Blind `N=8,100`** (`150 x 54`, **`P95 = L[7694]`**, equal prompt weight `1/150`). Retains legacy `int(p * N)` + `L[N-1]` as supplementary historical comparison.
  - Enforces `try/finally` GC state restoration, Cold-Start `__init__` separation, exclusion of disk I/O and diagnostic/telemetry sinks inside timed `route(q)`, and `sys.executable`/`sys.version`/`platform.machine()`/CPU reporting.

### 2.6 `AMD-D8-C` — Complete Experimental Decision Criteria & `E-6` Stop Rules
- **Before ([Spec Rev 1 #L296-L308](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION_REV1_ARCHIVE.md#L296-L308)):** Condensed matrix omitted explicit `E-3 >= 88%` multi-skill objective, explicit `E-5` rollback / `no-eligible` fallback rules, `E-6` `0/6` infeasibility stop rule, 7-stage `M=0/M=2` denominators, and enumerated protocol departures.
- **After ([Spec Rev 2 #L297-L339](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md#L297-L339)):** Restores [Master Audit v3 §14](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L276-L296) objectives (`E-3 >= 88%`, `E-4` GSD/non-GSD gain, `E-5 >= 90%`, `E-6` 4-gate feasibility, `E-7` single-shot) cleanly separated from Tier-1 eligibility and Tier-3 qualification gates; specifies full 7-stage table (`154` Hist / `60` Dev-Ext denominators, `M=0`/`M=2` behavior); formalizes `E-5` step rollback / `best_single` / `E-0` fallbacks; formalizes 6-config `E-6` grid + **`NO_FREEZE_DO_NOT_CONSUME_DEV_EXT`** halt on `0/6` feasibility; and enumerates all 6 methodology departures.

---

## 3. Verbatim Synthetic Verification Evidence (Python `3.14.2`, Stdlib Only)

**Command 1 (Correction verification suite — 6 test methods covering `AMD-D1-B`, `AMD-D2-A`, `AMD-D6-A`, `AMD-D7-A`, `AMD-D8-B`, `AMD-D8-C`):**
```text
> C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe "C:\Users\jithu\.gemini\antigravity\brain\567aa6e5-7874-4e7b-952c-1dc0a5ed466f\scratch\verify_adjudication_math.py"
test_amd_d1_b_e5_m0_retains_hierarchy_and_d1_rule_ratio (__main__.TestFinalCorrections.test_amd_d1_b_e5_m0_retains_hierarchy_and_d1_rule_ratio) ... ok
test_amd_d2_a_contractions_quotes_precedence_empty (__main__.TestFinalCorrections.test_amd_d2_a_contractions_quotes_precedence_empty) ... ok
test_amd_d6_a_position_outer_longest_nonrecursive (__main__.TestFinalCorrections.test_amd_d6_a_position_outer_longest_nonrecursive) ... ok
test_amd_d7_a_no_starvation_equal_weights (__main__.TestFinalCorrections.test_amd_d7_a_no_starvation_equal_weights) ... ok
test_amd_d8_b_nearest_rank (__main__.TestFinalCorrections.test_amd_d8_b_nearest_rank) ... ok
test_amd_d8_c_rollback_and_infeasible_stop (__main__.TestFinalCorrections.test_amd_d8_c_rollback_and_infeasible_stop) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.001s

OK
(exit_code=0)
```

**Command 2 (Exact rational NMARRF & discrete math oracle — 14 test methods):**
```text
> C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe "C:\Users\jithu\.gemini\antigravity\brain\567aa6e5-7874-4e7b-952c-1dc0a5ed466f\scratch\handoff_extract\v5_handoff\test_math.py"
test_accumulation (__main__.Math.test_accumulation) ... ok
... (14 tests) ...
Ran 14 tests in 0.001s

OK
(exit_code=0)
```

---

## 4. Remaining Blocker Checklist Before Implementation (`AUTH-05`)

- [ ] **Human Ballot on 13 Register Items:** Record explicit human decisions on `AMD-D1-A`, `AMD-D1-B`, `AMD-D2-A`, `AMD-D3-A`, `AMD-D4-A`, `AMD-D5-A`, `AMD-D6-A`, `AMD-D6-B`, `AMD-D7-A`, `AMD-D8-A`, `AMD-D8-B`, `AMD-D8-C`, `AMD-D9-A`.
- [ ] **Governance Enactment (`AUTH-04`):** Enact updated Decision Log & Manifest beyond [Decision Log v56](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) / [Manifest v58](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json) (correcting `v57` §97 numbering erratum if enacted) and grant **`AUTH-04`**.
- [ ] **Implementation Authorization (`AUTH-05`):** Grant explicit **`AUTH-05`** before authoring `skill_metadata_router_v5.json`, `v5_synonyms.json`, or writing isolated v5 Python modules.
- [ ] **Downstream Gates Preserved:** Keep **`AUTH-06`** (Dev Pool `E-0`..`E-6`), **`AUTH-07`** (external `Dev-Extension v1` intake & `E-7`), **`AUTH-08..10`** (Confirmation), and **`AUTH-11`** (production hook enablement) strictly blocked; retain Router v4 immutable (`71503b3e...`).
