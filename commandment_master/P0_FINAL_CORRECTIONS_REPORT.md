# The Commandment — `P0` Final Corrections Report (`P0-R01`–`P0-R05`)

**Document Identifier:** `commandment_master/P0_FINAL_CORRECTIONS_REPORT.md`  
**Task Identifier:** `MP-P0-02` (`2026-12-12`)  
**Basis:** Independent review of `COMMANDMENT_MASTER_P0_RECONCILIATION_EXPORT.zip` (`46,013` bytes, SHA-256 `10D100EE501FCF4F94096C697E08AAE9F381EE1945E0E5E10AE351E686AD4841`, `13/13` verified).

---

## 1. Item-by-Item Narrow Corrections Applied

### `P0-R01`: Historical Research Classification (`MASTER_DECISION_INDEX.md` §1–§3)
- **Defect Found:** `MASTER_DECISION_INDEX.md` Section 3 previously placed `"Unisolated Enriched Metadata (B1, B2-B, E-1)"` inside `Rejected Treatments & Alternatives (VERIFIED Closed)`, and grouped the 5 rejected `E-6` configurations in one summary row.
- **Verification Against Canonical `AUTH-06` & `Track B` Records (`[VERIFIED]`):**
  - Inspected `commandment_phase2/router_v5/experiments_auth06/router_v5_auth06_experiment_results.json` directly:
    - `E1_metadata` has `"eligible": true` in `eligibility["E-1"]`, became `E5_step_E-1`, and directly contributed (`use_enriched_meta: true`) to frozen `E6_tau_9_0_full_12_0` (`0/42 = 0.0000%` CapGap, `15/152 = 9.8684%` NegFPR, `0.969697` Macro Recall).
    - All **5** rejected relaxed `E6` configurations failed BOTH NegFPR (`> 10%`) AND CapGap (`1/42 = 0.0238095` on `PH2-075`):
      1. `E6_tau_9_0_full_8_0`: `23/152` NegFPR (`15.1316%`), `1/42` CapGap (`2.3810%`)
      2. `E6_tau_8_0_full_12_0`: `18/152` NegFPR (`11.8421%`), `1/42` CapGap (`2.3810%`)
      3. `E6_tau_8_0_full_8_0`: `25/152` NegFPR (`16.4474%`), `1/42` CapGap (`2.3810%`)
      4. `E6_tau_7_5_full_12_0`: `20/152` NegFPR (`13.1579%`), `1/42` CapGap (`2.3810%`)
      5. `E6_tau_7_5_full_8_0`: `27/152` NegFPR (`17.7632%`), `1/42` CapGap (`2.3810%`)
  - Inspected `TRACK_B_DEV_V1_EVALUATION_MATRIX_REV2.json#L30-50`: `B1` and `B2-B` remain active **proposed fresh-development comparison configurations** in the 5-cell comparison under `D-DEV-EVAL-01`.
- **Correction Applied:** Moved `E1` out of Section 3 into Section 1/Section 3 notes; moved `B1` and `B2-B` out of Section 3 into Section 2 (`D-DEV-EVAL-01`); listed all 5 rejected relaxed `E-6` configurations individually while preserving `E6_tau_9_0_full_12_0`'s `0/42` CapGap.

### `P0-R02`: Benchmark Schedule Scope (`P1_TASK_PROPOSAL.md` §2.7, `P0_RECONCILIATION_REPORT.md` §1, `MASTER_ENGINEERING_ROADMAP.md` §1)
- **Defect Found:** `P1_TASK_PROPOSAL.md#L38` generalized `(AMD-D8-C: P95 < 50.0 ms, 8,000 calls, L[7599])` across all populations.
- **Correction Applied:** Preserved strict `P95 < 50.0 ms` while explicitly tying each population to its governing benchmark protocol without modifying existing protocols:
  - Track A Dev (`E-0..E-6`): `80 x 100 = 8,000` (`L[7599]`, Spec `#L272`)
  - Track A `E-7` (`Dev-Ext v1`, `AMD-D8-B`): `150 x 54 = 8,100` (`L[7694]`, Spec `#L273`)
  - `TRACK_B_DEV_V1`: `400 x 20 = 8,000` (`L[7599]`, Matrix Rev2 `#L114-115`)
  - Prospective Confirmation Suite v3+: `80 x 100` or `100 x 80 = 8,000` (`Amendment 1#L46-48`, `<= 50.0 ms` prospectively tightened by `AMD-D8-C` to `< 50.0 ms`).

### `P0-R03`: Skill Consumption Semantics (`P1_TASK_PROPOSAL.md` §2.5)
- **Defect Found:** `P1_TASK_PROPOSAL.md#L32-33` pre-named observable predicates tying instruction loading directly to `read_file(SKILL.md)`.
- **Correction Applied:** Explicitly separated the four distinct concepts (**skill exposure**, **router selection**, **instruction delivery**, **actual skill utilization**), clarified that `read_file(SKILL.md)` is only a **potential observation** and NOT conclusive proof of planner-context delivery or actual utilization, and deferred exact measurable predicate definitions to `P1`.

### `P0-R04`: Integration Authorization Boundaries (`MASTER_ENGINEERING_ROADMAP.md` `P2`/`P8`/`P9`, `MASTER_DECISION_INDEX.md` §2, `P1_TASK_PROPOSAL.md` §2.3)
- **Defect Found:** Circular phrasing between `P8` integrated validation and `AUTH-11` production hook enablement.
- **Correction Applied:** Explicitly separated three non-overlapping authorization tiers: **(1)** disposable-workspace `P2` feasibility tests, **(2)** controlled isolated `P8` integrated validation (`prerequisite TO AUTH-11`, under isolated non-production validation authorization), and **(3)** `P9` / `AUTH-11` production deployment strictly *after* `P8` passes.

### `P0-R05`: Repository Safety & File-Level Inspection
- Inspected every individual non-ignored file across all 8 authorized directories (`114` files prior to Task C closure exports) for restricted dataset references, prompts/labels, secrets, third-party clones, and binary bundles (`0` secret or restricted findings), verified exact `0 B` size on both Rev2 `.template.jsonl` placeholders, and recorded all exclusions explicitly in `STAGED_FILE_INCLUSION_EXCLUSION_REGISTER.json`.
