# THE COMMANDMENT — TRACK B DRR DATA READINESS & REMAINING DECISIONS REPORT

**Scope:** Track B DRR Governance, Data Separation & Remaining Human Approvals (`PROTOCOL.md`, `DECISIONS.md`)  
**Current Execution State:** **STOPPED FOR HUMAN REVIEW** after isolated `B0`–`B2` synthetic completion.

---

## 1. Decision & Approval Status Matrix (`D-B1` through `D-B7`)

| Decision ID | Description | Status | Blocking Requirements / Notes |
|---|---|---|---|
| **D-B1** | Independent frozen gate & isolated `B0`–`B2` implementation | **ENACTED (SYNTHETIC ONLY)** | Verified via [DRR_SYNTHETIC_VERIFICATION_REPORT.md](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/DRR_SYNTHETIC_VERIFICATION_REPORT.md). Corpus execution NOT authorized. |
| **D-B2** | Last-positive duplicate policy, exact normalized fusion, rule priority, tie order | **ENACTED (SYNTHETIC ONLY)** | Verified against `reference.py` oracle across all edge fixtures. |
| **D-B3** | Optional canonical BM25F (`95` deduplicated docs, `1, 0.8, 1.2`) | **DEFERRED** | Requires separate implementation approval after `B0`–`B2` review. |
| **D-B4** | Human-reviewed `SKILL.md` capability tuples (`B3`, `1/4` feature weight) | **DEFERRED / UNREVIEWED** | Offline capability tuple extraction has NOT been authored or human-reviewed; `SPEC.md` forbids unreviewed or LLM/prompt-mined rows. |
| **D-B5** | `B5` Coverage selection & MMR diagnostic (`lambda=1/4` / `0.5`) | **DEFERRED** | Dependent on validated `B3` capability feature. |
| **D-B6** | Fresh `N=400` development population, dual annotation, selection thresholds, bootstrap intervals | **UNAPPROVED / NOT BUILT** | Fresh `400`-prompt dataset (`120` neg including `60` hard-technical, `100` single, `100` multi with `>=40` 3+ tasks, `50` gaps, `30` cross-provider) does not yet exist; requires separate external authoring + dual annotation + adjudication + overlap screen vs permitted dev before sealing. |
| **D-B7** | Fresh latency schedule (`400 x 20 = 8,000`) & independent blind qualification design | **UNRESOLVED / PENDING** | Qualification population sizing and fresh blind design remain unresolved. |

---

## 2. Dataset & Quarantine Readiness Audit

1. **Historical Development Pool (`N=370`, `N_req=154`):** Preserved intact and **unexecuted** under Track B. Per `PROTOCOL.md`, it cannot serve as Track B independent selection evidence and may only be run as a secondary regression/diagnostic check if separately authorized.
2. **Fresh `N=400` Development Dataset (`PROTOCOL.md`):** **NOT READY (`BLOCKED`)** — Requires separate authoring charter, two independent human annotators using the frozen 95-skill catalog, adjudication of disagreements, exact/trigram Jaccard `>= 0.8` overlap check against historical dev, and scenario-group grouping before seal.
3. **Quarantined Confirmation Datasets (`v1`–`v4`) & `Dev-Extension v1` (`AUTH-07`):** **UNTOUCHED & ISOLATED**. Neither accessed nor consumed during `B0`–`B2` implementation or testing.
4. **Canonical `AUTH-01` through `AUTH-11` Alignment:** Unmodified (`Decision Log v59` / `Manifest v61`). Track B retains its parallel authorization receipt ([track_b_authorization_receipt.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/track_b_authorization_receipt.json)).

---

## 3. Recommended Next Gate Before Proceeding

Human reviewer should decide among:
1. Authorize **fresh `N=400` dataset authoring/annotation (`D-B6`)** and/or optional **regression diagnostic run on historical `370`** for `B0`–`B2` factorial comparison (`RRF` vs exact score-aware fusion).
2. Defer `B2F` (`D-B3`), `B3` (`D-B4`), and `B5` (`D-B5`) until `B0`–`B2` empirical evidence and human-reviewed capability extraction readiness exist.
