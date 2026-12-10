# THE COMMANDMENT — TRACK B DRR 2×2 FACTORIAL ANALYSIS REPORT (`B0`, `B1`, `B2-A`, `B2-B`)

**Source Data:** [drr_historical_regression_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/historical_regression/drr_historical_regression_results.json)  
**Design:** Balanced `2 × 2` factorial across **Retrieval Metadata** (`original` vs `enriched`) × **Fusion Rule** (`rrf` vs `score_aware`), holding activation gate fixed (`B0`–`B2-B` `370/370` identical gate state & reason).

---

## 1. Main Effects & Factorial Interaction `(B2-B − B1) − (B2-A − B0)`

| Metric & Stratum | `B1 − B0` (Meta under RRF) | `B2-A − B0` (Score Fusion on Orig) | `B2-B − B1` (Score Fusion on Enriched) | `B2-B − B2-A` (Meta under Score) | **Interaction Exact (`float`)** |
|---|---:|---:|---:|---:|---|
| **Overall Macro Recall (`N=154`)** | `+0.002165` | **`+0.005411`** | `0.000000` | `-0.003247` | **`-5/924` (`-0.005411`)** |
| **Overall Single Recall (`N=101`)** | `0.000000` | `0.000000` | `0.000000` | `0.000000` | `0` (`0.000000`) |
| **Overall Multi Recall (`N=53`)** | `+0.006289` | **`+0.015723`** | `0.000000` | `-0.009434` | **`-5/318` (`-0.015723`)** |
| **Overall CMSR@8 (`N=53`)** | `+0.018868` | **`+0.037736`** | `0.000000` | `-0.018868` | **`-2/53` (`-0.037736`)** |
| **Overall Req Precision@8 (`N=154`)** | `+0.000812` | **`+0.001623`** | `0.000000` | `-0.000812` | **`-1/616` (`-0.001623`)** |
| **Overall GSD Recall (`N=9`)** | `0.000000` | **`+0.055556`** | `0.000000` | `-0.055556` | **`-1/18` (`-0.055556`)** |
| **Overall Non-GSD Recall (`N=145`)** | `+0.002299` | `+0.002299` | `0.000000` | `0.000000` | `-1/435` (`-0.002299`) |
| **`rule_triggered` Macro (`N_req=112`)** | `+0.002976` | **`+0.007440`** | `0.000000` | `-0.004464` | **`-5/672` (`-0.007440`)** |
| **`rule_triggered` Multi (`N=42`)** | `+0.007937` | **`+0.019841`** | `0.000000` | `-0.011905` | **`-5/252` (`-0.019841`)** |
| **`rule_triggered` CMSR (`N=42`)** | `+0.023810` | **`+0.047619`** | `0.000000` | `-0.023810` | **`-2/42` (`-0.047619`)** |
| **`rule_triggered` GSD (`N=8`)** | `0.000000` | **`+0.062500`** | `0.000000` | `-0.062500` | **`-1/16` (`-0.062500`)** |
| **`non_rule_triggered` Macro (`N_req=42`)** | `0.000000` | `0.000000` | `0.000000` | `0.000000` | `0` (`0.000000`) |

---

## 2. Stratified Findings: Rule-Triggered (`N=121`) vs. Non-Rule-Triggered (`N=249`)

1. **`non_rule_triggered` Stratum (`42` required, `152` negative, `42` cap_gap, `13` cross-provider):**
   - Every recall metric (`Macro = 19/21 = 0.904762`, `Single = 28/31 = 0.903226`, `Multi = 10/11 = 0.909091`, `CMSR = 10/11 = 0.909091`, `CPRR = 10/13 = 0.769231`) is **100% invariant (`0.000000` change)** across ALL four configurations (`B0`, `B1`, `B2-A`, `B2-B`).
   - Why? Every non-rule miss in `B0` (`DEV-DIAG-023`, `DEV2-092`, `DEV2-156`, `VAL1-052`, `VAL1-057`) failed at the **closed raw-`Q0` gate** (`GATE_CLOSED`), so retrieval/fusion differences could not touch them; and all already-open non-rule required prompts already had `100%` Top-8 recall in `B0`.
2. **`rule_triggered` Stratum (`112` required: `70` Single, `42` Multi; `9` Cross-Provider):**
   - Notice `SPEC.md`'s warning proved empirically important: **exact score-aware fusion substantially reorders within-rule Top-8 candidates** (`97` rule-active Top-8 order changes in `B2-A vs B0`; `101` in `B2-B vs B1`), even though strict rule-first class separation (`not rule`) holds across rule vs non-rule classes.
   - All `100%` of recall variance (`DEV2-125`, `VAL1-080`, `DEV-DIAG-022`) occurred inside the `rule_triggered` Multi-Skill (`N=42`) subgroup!

---

## 3. Paired Prompt-Level Changes & Explanation of the Negative Interaction

| Contrast | Top-8 Order Changes (Rule-Active) | Top-8 Set Changes | Recall Changes | Exact Prompt Deltas |
|---|---:|---:|---:|---|
| **`B1 vs B0`** | 164 (`115`) | 121 | **3** | `+0.50` `DEV2-125` (`+gsd-execute-phase`), `+0.3333` `VAL1-080` (`+generative_ui`), **`-0.50` `DEV-DIAG-022` (`-gsd-plan-phase`)** |
| **`B2-A vs B0`** | 136 (`97`) | 57 | **2** | `+0.50` `DEV2-125` (`+gsd-execute-phase`), `+0.3333` `VAL1-080` (`+generative_ui`), **`0` regressions** |
| **`B2-B vs B1`** | 141 (`101`) | 53 | **0** | Zero recall changes (`DEV2-125` and `VAL1-080` stay recovered; `DEV-DIAG-022` stays lost) |
| **`B2-B vs B2-A`** | 167 (`119`) | 119 | **1** | **`-0.50` `DEV-DIAG-022` (`-gsd-plan-phase`)** |
| **`B2-B vs B0`** | 168 (`119`) | 123 | **3** | `+0.50` `DEV2-125`, `+0.3333` `VAL1-080`, **`-0.50` `DEV-DIAG-022`** |

### Why Interaction Is Strictly Sub-Additive (`-5/924 = -0.5411 pp`)
Both Score-Aware Fusion (`B2-A`) and Enriched Metadata (`B1`) independently recovered the secondary skills **`gsd-execute-phase`** in `DEV2-125` and **`generative_ui`** in `VAL1-080`. Combining them (`B2-B`) could not recover those two prompts twice (`+0` marginal gain over either single intervention: `B2-B - B1 = 0`). Meanwhile, enriched metadata (`B1` and `B2-B`) introduced **unweighted heading/body GSD neighbor inflation** that pushed **`gsd-plan-phase`** out of Top-8 in **`DEV-DIAG-022`** under both RRF and Score-Aware Fusion (`B2-B - B2-A = -1/2` on `DEV-DIAG-022`, i.e., `-5/924` overall macro recall). Consequently, **`B2-A` captured 100% of the positive recall upside (`+5/924`) with zero regression and zero enriched-metadata noise.**
