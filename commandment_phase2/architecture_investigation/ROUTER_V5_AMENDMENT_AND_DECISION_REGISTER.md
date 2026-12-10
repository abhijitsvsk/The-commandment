# The Commandment — Router v5 Amendment, Decision Register, and Implementation-Readiness Checklist (Revision 2)

**Document Status:** `PROPOSED AMENDMENT & DECISION REGISTER — NO HUMAN APPROVAL ENACTED`  
**Audit Trail:** Preserves Revision 1 verbatim at [ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER_REV1_ARCHIVE.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_AMENDMENT_AND_DECISION_REGISTER_REV1_ARCHIVE.md) (`SHA-256: 2922c40d2bbc65cdfedf94adb5a204c35c2259eb2fdda531184dc691faf386f9`).  
**Controlling Governance Records:** [Decision Log v56](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) (`AUTH-01`, `AUTH-02`, `AUTH-03` enacted) and [Manifest v58](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json).  
**Draft Governance Records (Unapproved):** [Decision Log v57](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v57.md) and [Manifest v59](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v59.json).  
**Target Specification:** [ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_CONSOLIDATED_PROPOSED_SPECIFICATION.md) (Revision 2)  
**Correction Report:** [ROUTER_V5_FINAL_CORRECTION_REPORT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/ROUTER_V5_FINAL_CORRECTION_REPORT.md)  
**Production Hook State:** **DISABLED** (`phase0-spike-hook.enabled = false` in [.agents/hooks.json](file:///d:/Z_shared/Gravity%20needs/decide/.agents/hooks.json)).

---

## 1. Itemized Amendment & Decision Register (13 Items — Requires Explicit Human Approval)

None of these amendments are enacted. Engineering track recommendations distinguish the **7 items unchanged from Revision 1 (`RECOMMEND ACCEPT`)** and the **6 items revised in Revision 2 (`REVISED — READY FOR BALLOT`)**.

### 1.1 Seven Items Recommended Unchanged (`AMD-D1-A`, `AMD-D3-A`, `AMD-D4-A`, `AMD-D5-A`, `AMD-D6-B`, `AMD-D8-A`, `AMD-D9-A`)

| Amendment ID | Area | Prior Canonical / Handoff Position | Proposed Contract in Consolidated Spec (Rev 2) | Track Rec | Human Ballot |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`AMD-D1-A`** | **D1** Channel Integration & `1/6` Rule Bonus | [v4#L394-L398](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/the_commandment_router_v4.py#L394-L398) adds `+0.5` inside unnormalized channel RRF; [MASTER_SPEC#L14](file:///C:/Users/jithu/.gemini/antigravity/brain/567aa6e5-7874-4e7b-952c-1dc0a5ed466f/scratch/handoff_extract/v5_handoff/MASTER_SPEC.md#L14) proposed `+0.5` post-NMARRF | Per-aspect fusion uses `1.0 / 0.8 / 1.2` with **no** aspect rule bonus, truncated to Top-15 (`L_j`); post-NMARRF adds **`B_rule = 1/6`** (`Fraction(1, 6)`) for raw `Q_0` `intent_skills` (preserving v4's `61/6` ratio), then runs `Q_0` suppressors before Top-8 | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D3-A`** | **D3** Deterministic Tie-Breaking Override | Approved [MA v3#L225](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L225): `Score desc -> skill_id asc` | **Override MA v3#L225:** Exact `Fraction` sort by `(-Score_final, anchor_rank_or_999999, skill_id)` | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D4-A`** | **D4** Top-15 Depth & Starvation Telemetry | [MA v3#L266](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L266) Top-15 vs [Tech Recon#L103](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_proposal_v2_technical_reconciliation_addendum.md#L103) Top-20 | Standardize `K_pool = 15` post-channel fusion (`union <= 45`); retain `{0.5, 0.8, 1.0}` grid; document & log anchor starvation (`w <= 61/75`) | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D5-A`** | **D5** Canonical 95-Skill Dedup & `E-1` Plan | `profiles.json` has `97` records (`2` duplicates; missing `contextguard` global path); no `E-1` index authored | Author `skill_metadata_router_v5.json` (`95` skills) strictly from verified on-disk `SKILL.md` (`idx=86` `plugin:contextguard`, `idx=93` v1.0.3); append `tokenize()` positive fields after preserved `v4_tokens`; `anti_triggers` audit-only; `E-0` untouched | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D6-B`** | **D6** Raw-`Q0` Gate Isolation (`E-2`) | [MASTER_SPEC#L26](file:///C:/Users/jithu/.gemini/antigravity/brain/567aa6e5-7874-4e7b-952c-1dc0a5ed466f/scratch/handoff_extract/v5_handoff/MASTER_SPEC.md#L26) proposed expanded `Q_0` inside frozen BM25 gate | Operational `E-2` gate evaluates **raw `Q_0`**; expanded `Q_0` gate scores logged strictly as counterfactual telemetry | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D8-A`** | **D8** Scorer Activation & Invariant Flag | [EXPERIMENTS#L6](file:///C:/Users/jithu/.gemini/antigravity/brain/567aa6e5-7874-4e7b-952c-1dc0a5ed466f/scratch/handoff_extract/v5_handoff/EXPERIMENTS.md#L6) used `nonempty output` | Enforce binding [Protocol v5 Amendment 1#L25, L39](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/phase2_protocol_v5_amendment_1_approved.md#L25-L39): `activation(p) = gate_active(p) OR len(top8(p)) > 0` for Negative FPR and CapGap; closed-gate nonempty `top8` emits `HARD_INVARIANT_VIOLATION` (`FAIL_INVALID_RUN`) | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D9-A`** | **D9** Research Track Discipline | `AUTH-01` vs post-`AUTH-01` feasibility conditional overhauls | Retain original Router v5 as sole primary candidate; isolate SkillRouter-inspired changes (`Track B`); historical `87.50%` gate ceiling is non-invariant under altered retrieval | `RECOMMEND ACCEPT` | `[ ] ACCEPT / [ ] REJECT` |

---

### 1.2 Six Items Revised in Revision 2 (`AMD-D1-B`, `AMD-D2-A`, `AMD-D6-A`, `AMD-D7-A`, `AMD-D8-B`, `AMD-D8-C`)

| Amendment ID | Area | Revision 1 Defect Fixed | Revised Contract in Consolidated Spec (Rev 2) | Track Rec | Human Ballot |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`AMD-D1-B`** | **D1** Routing Matrix & `M=0` / `E-4` / `E-5` Parity | Contradiction between `M=0` v4 fallback (§6.3) and hierarchy (§7.2); unsupported empirical zero-regression claim; needed explicit corpus/scale/depth rules for `E-3` | Explicit matrix across `E-0`..`E-7` & `M=0`/`M=2` (Spec §6.1): when `D7` hierarchy is enabled (`E-4`/`E-5`), `M=0` retains hierarchy rather than reverting to global; `E-3` preserves global `97/95` corpus without silent dedup; specifies depth, dedup, rule bonus (`+0.5` vs `+1/6`), suppressors, score scale & `effective_score`; guarantees algorithmic parity strictly when inputs/indexes/params match | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D2-A`** | **D2** Parser Contraction / Quote Precedence & Empty Clauses | Global `'` rejection conflicted with `"i'd like to"`, `"we'd like to"`, `"let's"`, `"don't"`; trailing whitespace stripped before `SEPARATORS_RE` caused dangling `"Audit X and "` -> `NO_SEPARATOR` instead of `EMPTY_CLAUSE` | Explicit precedence order (Spec §5.2): Empty -> Structural (non-apos) -> Single-Quoted / Stray Apostrophe (masking approved contractions BEFORE `'` check so `"i'd/we'd/let's"` split and `"don't"` hits Negation while `'foo'` rejects!) -> Negation -> `SUBORDINATE_WHILE` -> Other Subordinates -> Separator & Empty-Clause (`(?=\s\|$)` lookahead) -> Clause Validation -> Dedup -> Approach A Overflow -> Shared Trailing Tool Guard; `21` fixtures verified | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D6-A`** | **D6** Position-Outer Synonym Semantics & Fixtures | Rule-outer sorting could match overlapping right-shifted longer rule before earlier left rule; OR anchor & token validation needed formal pseudocode & fixtures | Position-outer left-to-right scan (Spec §4.1): at each position `i`, select longest eligible trigger whose OR `domain_anchors` hit and has not yet fired, tie-break ascending `rule_id`, consume matched span `[i, i+L)`, zero recursive expansion; all appended tokens pre-validated against `tokenize()`; `SYN-01..05` fixtures + `SKILL.md` provenance mandate; raw-`Q_0` operational gating preserved | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D7-A`** | **D7** Equal-Weight Partitioned GSD Merge (`w_gsd = w_gen = 1.0`) | Rev 1 `w_gsd=1.0, w_gen=0.5` caused structural starvation: weakest GSD Top-15 (`1/75`) > strongest General (`1/122`) -> `0` General candidates survived merged Top-15/Top-8 | Set equal family weights **`w_gsd = w_gen = 1.0`** (`S_fam <= 1/61` via disjointness `68 ∩ 27 = ∅`), deterministic tie-break `(-S_fam, fam_rank, fam_priority, local_rm, skill_id)`, `family_boundary_miss` & `top8_gen/gsd` telemetry, + balanced & reverse-alphabetical mixed-family fixtures proving both families survive Top-15 and Top-8 | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D8-B`** | **D8** Warmup Amendment, Nearest-Rank Percentiles & `E-7` `8,100`-Run Schedule | Used `int(p * N)` (`L[7600]`) without nearest-rank formula; lacked distinct full-population `E-7` schedule, `try/finally` GC restoration, and explicit warmup amendment flag | Propose methodology amendment (`AMD-D8-B`, Spec §9.2): full-pass warmup (`80` Dev / `150` E-7 vs legacy `20`), conventional nearest-rank **`ceil(p * N) - 1`** (`P95` = `L[7599]` on `8,000` Dev runs; `150 x 54 = 8,100` equal-weight `E-7` runs with `P95` = `L[7694]`), legacy indices retained purely as supplementary comparison, `try/finally` GC restoration, telemetry/I-O excluded, Cold-Start + env/executable metadata recorded | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |
| **`AMD-D8-C`** | **D8** Three-Tier Experimental Criteria, Rollback & `E-6` Stop Rules | Condensed §10 omitted `E-3 >= 88%` objective, `E-5` rollback rules, `no-eligible` fallback, `E-6` `0/6` infeasibility stop, and enumerated protocol departures | Complete three-tier criteria (Spec §10): Eligibility vs `MA v3 §14` objectives (`E-3 >= 88%`, `E-4` GSD/non-GSD gain, `E-5 >= 90%`, `E-6` 4-gate feasibility, `E-7` single-shot) vs Tier-3 pass/fail gates + strict `P95 < 50 ms`; full 7-stage table (`154`/`60` denoms, `M=0`/`M=2`); supplementary metrics; `E-5` incremental rollback/`E-0` no-eligible fallback; `E-6` 6-config grid + `NO_FREEZE_DO_NOT_CONSUME_DEV_EXT` stop rule; 6 enumerated departures | `REVISED — BALLOT READY` | `[ ] ACCEPT / [ ] REJECT` |

---

## 2. Final 13-Item Human Approval Ballot Summary

Check one disposition per item before recording decisions into a successor Decision Log / Manifest (never mutate [Decision Log v56](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md) or [Manifest v58](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_manifest_v58.json) directly without formal governance update):

1. `[ ] ACCEPT / [ ] REJECT` **`AMD-D1-A`** — Post-NMARRF normalized rule bonus `1/6`, Top-15 aspect channel RRF, `Q_0` suppressor ordering
2. `[ ] ACCEPT / [ ] REJECT` **`AMD-D1-B`** — Complete routing matrix, `M=0` hierarchy retention in `E-4`/`E-5`, `E-3` non-dedup, algorithmic parity rule
3. `[ ] ACCEPT / [ ] REJECT` **`AMD-D2-A`** — Contraction-safe parser precedence, `32` base + `32` `-ing` verbs, Approach A & 21 fixtures
4. `[ ] ACCEPT / [ ] REJECT` **`AMD-D3-A`** — Deterministic tie-break override (`-Score_final`, `R_0 or 999999`, `skill_id`)
5. `[ ] ACCEPT / [ ] REJECT` **`AMD-D4-A`** — `K_pool = 15` post-channel fusion, `{0.5, 0.8, 1.0}` grid, anchor-starvation telemetry
6. `[ ] ACCEPT / [ ] REJECT` **`AMD-D5-A`** — Canonical 95-skill deduplication (`idx=86`, `idx=93`), `E-1` schema & audit-only `anti_triggers`
7. `[ ] ACCEPT / [ ] REJECT` **`AMD-D6-A`** — Position-outer longest synonym scan, OR domain anchors, 12 acronym rules, `SYN-01..05`
8. `[ ] ACCEPT / [ ] REJECT` **`AMD-D6-B`** — Raw-`Q_0` operational gate in `E-2` + counterfactual expanded-`Q_0` telemetry
9. `[ ] ACCEPT / [ ] REJECT` **`AMD-D7-A`** — Equal-weight `68/27` GSD partition merge (`w_gsd = w_gen = 1.0`), tie-break & mixed fixtures
10. `[ ] ACCEPT / [ ] REJECT` **`AMD-D8-A`** — Binding `activation(p) = gate_active(p) OR len(top8(p)) > 0` + closed-gate violation abort
11. `[ ] ACCEPT / [ ] REJECT` **`AMD-D8-B`** — Full-pass warmup, `ceil(p*N)-1` nearest-rank percentiles (`7599`/`7694`), `8,100`-run E-7 benchmark
12. `[ ] ACCEPT / [ ] REJECT` **`AMD-D8-C`** — Strict `P95 < 50 ms`, restored `MA v3` criteria, `E-5` rollback & `E-6` infeasibility stop rules
13. `[ ] ACCEPT / [ ] REJECT` **`AMD-D9-A`** — Primary Router v5 track first, Track B separate, non-invariant gate ceiling acknowledgment
14. `[ ] GRANT / [ ] HOLD` **`AUTH-04`** — Approve consolidated methodology, scorer, and benchmark contracts *(required before `AUTH-05`)*
15. `[ ] GRANT / [ ] HOLD` **`AUTH-05`** — Authorize isolated Router v5 code implementation & synthetic harness *(blocked until `AUTH-04`)*

---

## 3. Authorization & Governance Status Matrix (`AUTH-01`..`AUTH-11`)

Preserving canonical numbering from [Master Audit v3#L383-L399](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/architecture_investigation/router_v5_comprehensive_pre_authorization_audit_v3.md#L383-L399) (noting draft [Decision Log v57#L3144-L3145](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v57.md#L3144-L3145) misnumbered `AUTH-04`/`AUTH-05..07` and must be corrected if ever enacted):

| Stage | Canonical Scope | Current Status | Controlling Record |
| :--- | :--- | :--- | :--- |
| **AUTH-01** | Architecture & Research Plan Approval | **APPROVED** | `v56` §93 ([#L2936-L2967](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md#L2936-L2967)) |
| **AUTH-02** | Incident Acknowledgment & Quarantine | **APPROVED / ACKNOWLEDGED** | `v56` §94 ([#L2969-L3000](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md#L2969-L3000)) |
| **AUTH-03** | Dev-Extension v1 Commissioning (External) | **APPROVED (NOT YET DELIVERED)** | `v56` §96 ([#L3051-L3096](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase1/phase1_6_gate_calibration/phase1_6_calibration_decision_log_v56.md#L3051-L3096)) |
| **AUTH-04** | Methodology & Spec Amendments Approval | **NOT APPROVED / BLOCKED** | `MA v3` #L390 |
| **AUTH-05** | Router v5 Implementation & Synthetic Tests | **NOT AUTHORIZED / BLOCKED** | `v56` #L3040, #L3085 |
| **AUTH-06** | Development Experiments (`E-0`..`E-6`) | **NOT AUTHORIZED / BLOCKED** | `v56` #L3041, #L3086 |
| **AUTH-07** | Blind Qualification (`E-7` on Dev-Ext v1) | **NOT AUTHORIZED / BLOCKED** | `v56` #L3087 |
| **AUTH-08..10** | Confirmation Protocol & Suite v5 | **NOT AUTHORIZED / BLOCKED** | `v56` #L3088 |
| **AUTH-11** | Production Hook Enablement & Deploy | **STRICTLY PROHIBITED** | `v56` #L3089–L3090 |

---

## 4. Explicit Implementation-Readiness Checklist

- **Gate 1 (`AUTH-04` Prerequisites):**
  - [ ] Record human decisions on all 13 Register items (`AMD-D1-A`..`AMD-D9-A`).
  - [ ] Enact updated Decision Log & Manifest beyond `v56`/`v58` fixing `v57` numbering before any enactment.
  - [ ] Grant explicit `AUTH-04`.
- **Gate 2 (`AUTH-05` Implementation Prerequisites):**
  - [ ] Grant explicit `AUTH-05`.
  - [ ] Author `skill_metadata_router_v5.json` (`95` skills from `idx=86`, `idx=93`, verified disk paths, `anti_triggers` audit-only, zero restricted data) and `v5_synonyms.json` (`SKILL.md` provenance, OR anchors, v4-tokenizer validated `append_tokens`).
  - [ ] Implement stdlib-only isolated v5 modules (`the_commandment_router_v4.py` SHA-256 unchanged; `.agents/hooks.json` `enabled: false`).
  - [ ] Pass all synthetic unit suites under Python `3.14` (`test_math.py`, `D2-01`..`D2-21`, `SYN-01`..`SYN-05`, `D7` balanced & reverse-alphabetical mixed fixtures, `D1`/`D3`/`D4` tests, `D8` activation/violation & nearest-rank tests, `E-0` synthetic v4 parity).
- **Gate 3 (`AUTH-06` -> `AUTH-07` Execution Prerequisites):**
  - [ ] Explicit `AUTH-06` before running `E-0`..`E-6` on Dev Pool (`N=370`, `N_req=154`).
  - [ ] Require `E-6` feasible candidate (`0/6` triggers `NO_FREEZE_DO_NOT_CONSUME_DEV_EXT` stop); verify `AUTH-03` external `Dev-Extension v1` (`N=150`) delivery & hashes; obtain `AUTH-07` before single-shot `E-7` (`150 x 54 = 8,100` latency run).
