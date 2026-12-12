# ERTR PROPOSED EXPERIMENTAL PROTOCOL (`TRACK B B3–B6` & `ERTR-07`)

**Status:** `UNTESTED PROPOSAL — AWAITING INDEPENDENT HUMAN RESEARCH REVIEW & AUTHORIZATION`  
**Governance Alignment:** Strictly adheres to `E-0`–`E-7` separation, `TRACK_B_DEV_V1` Rev2 controls (`D-DEV-AUTH-01`..`D-DEV-EVAL-01`), dataset quarantine boundaries, and disabled `.agents/hooks.json` (`enabled: false`). Zero evaluations below were executed.

---

## 1. Governance Prerequisite Sequence (No Bypass Permitted)

1. **Human Review of ERTR Package & Rev2 Amendments (`DEC-08`):** Approve `Rev2-A1`..`Rev2-A5` (Clopper–Pearson UCB safety reporting, graded `NDCG@8` diagnostic metric, `D-DEV-CLARIFY-01` schema split, `HARD_TECHNICAL` domain stratification, catalog versioning).
2. **Execute Approved `TRACK_B_DEV_V1` Baseline (`D-DEV-AUTH-01` -> `D-DEV-EVAL-01`):** Populate, blindly dual-annotate, adjudicate, seal (`--mode seal` `exit 0`), and run the pre-frozen 5-cell comparison (`B0`/`v4`, `B1`, `B2-A`, `B2-B`, `Frozen Router v5`).
   - *Reason:* New candidate mechanisms (`B3`–`B6`) MUST compare against fresh uncontaminated `B2-A` baselines rather than overfitting to the saturated `N=370` dev pool.

---

## 2. Pre-Registered Staged Development Ladder (`B3` -> `B6`)

Every candidate configuration MUST remain pure Python standard library (`3.14.2` target / `3.13.5` tested), deterministic (0 order sensitivity), `P95 < 50.0 ms`, and strictly zero regressions on gate safety constraints.

| Phase | Candidate | Intervention Scope | Gate Status | Primary Evaluation Slice & Pre-Registered Pass Bar |
|---|---|---|---|---|
| **Stage 1 (`B3`)** | `BM25F` + Exact Active-Denom `TMM` | Field-isolated pre-saturation `BM25F` (`name`, `core_meta`, `when_triggers`, `body` w/ `b_body <= 0.25`) over canonical deduped 95-skill IDs + exact integer `TMM-CC` (fixed active denominator). | **Frozen raw-`Q0` `v4` Gate** (`ImmutableGateEngine`) | Beats or ties `B2-A` on `Macro Recall@8`, `Multi Recall`, `GSD Recall` on sealed `TRACK_B_DEV_V1` (`0` single-skill regressions > `1` item); **Identical `Neg FPR` & `CapGap = 0`**, `P95 < 10.0 ms`. |
| **Stage 2 (`B4`)** | `B3` + `Tool-DE` Faceted Schema + Selective Gate $\kappa(q)$ | Offline structured profile JSON (`<=20w core`, `when_to_use`, `limitations` anti-terms, stripped boilerplate) + **contrastive $\kappa(q)$ gate** calibrated via nested/cross-validated **SGR Binomial UCB**. | **Contrastive $\kappa(q)$ + SGR Threshold $\theta^*$** | Must achieve **`ClopperPearsonUCB(NegFPR, N=120, delta=0.05) <= 5.0%`** AND **`HardTech FPR <= 6.7%`** (`<= 4/60`) AND **`0 / 50 CapGap`**, while recovering valid gate-blocked prompts (`+>= 2 pp` Recall vs frozen gate). **Hold if `0/50 CapGap` or `UCB <= 5%` fails!** |
| **Stage 3 (`B5`)** | `B3` + Soft Aspects + Greedy `xQuAD` | Open-vocabulary clause/window aspects ($M \le 4$, zero verb allowlist) + **Submodular `xQuAD`** shortlist builder ($\lambda \in \{0.4, 0.55, 0.70\}$ on dev calibration fold) + rule-lock seed $S_0$. | Frozen raw-`Q0` (isolated `xQuAD` ablation) | Lift **`REQUIRED_MULTI (3+ tasks)` `CMSR@8` by `>= +3.0 pp`** over `B3` without degrading `REQUIRED_SINGLE` Recall by `> 0.5 pp`; `P95 < 15.0 ms`. |
| **Stage 4 (`B6`)** | Unified Candidate (`B3 + B4 + B5`) | Joint composition of best verified `B3`, `B4`, and `B5` parameters, frozen into manifest before confirmation. | Calibrated $\kappa(q)$ | Strictly dominates `B2-A` and `Frozen v5 E6` across **every** axis (`Macro Recall@8`, `CMSR@8`, `Neg FPR UCB <= 5%`, `CapGap = 0/50`, `GCP Bleed = 0`, `P95 < 15.0 ms`). |

### Critical Non-Leakage Rule for `B4` Threshold & Negative Dictionary Calibration
- **`[MATHEMATICAL DEDUCTION]`** Never fit negative IDF vocabulary $\mathcal{V}_{\text{spec}}$ or SGR threshold $\theta^*$ on the full `400`-prompt `TRACK_B_DEV_V1` pool and report pass/fail on the same `400` prompts!
- **Required Guardrail:** Derive generic coding vocabulary strictly from public offline Python/doc/negative corpora OR inside **5-fold scenario-group cross-validation** on `TRACK_B_DEV_V1` (scoring every prompt out-of-fold) so SGR upper bounds remain unbiased.

---

## 3. Quarantine & Independent Qualification Gate (`AUTH-07+`)

- **Only after `B6` passes Stage 4 AND receives explicit signed human authorization (`AUTH-07+`):**
  1. Freeze `B6` code & dictionaries with cryptographic SHA-256 manifest.
  2. Evaluate blind on quarantined `Dev-Extension v1` and independent Confirmation suites under existing governance.
  3. Zero threshold tuning permitted once `B6` freeze is signed.

---

## 4. Matched Real-World Execution Protocol (`ERTR-07` Validation)

Once `B6` clears blind qualification:
1. Run containerized Harbor matched 4-arm block experiment (`N_exec = 60` verified Docker tasks: `20 Single`, `15 Multi`, `15 Hard Negative Coding`, `10 CapGap`) comparing:
   - **Arm A:** `No Skills`
   - **Arm B:** `Native Surrogate (gemini-cli .gemini/skills progressive discovery)` + explicitly scoped `N=20..24` interactive Antigravity Desktop paired trial for host-fidelity check
   - **Arm C1 / C2:** `The Commandment B6` at **`Top-K = 8`** vs **`xQuAD Adaptive K <= 3..4`** (testing `Skill-Usage` distractor hypothesis directly!)
   - **Arm D:** `Expert-Selected` oracle `1–3` skills
2. Record verifier pass rate, `ReadFile(SKILL.md)` activation rate (`check_skill_usage.py` trace check), token usage, and wall-clock latency, evaluating paired `Arm C` vs `Arm A/B` via McNemar's exact test.
