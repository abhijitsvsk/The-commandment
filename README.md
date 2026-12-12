# The Commandment

**Deterministic, local-first lexical firewall and governed skill router for Google Antigravity.**

The Commandment sits between user prompts and Antigravity's agentic skill catalog to minimize irrelevant skill context exposure, prevent homonym and distractor interference, select compact relevant skill shortlists ($k \le 8$), and abstain cleanly on non-skill or unsupported prompts—using **pure Python standard library (`Python 3.14.2`)** with zero external network calls or runtime neural models.

> **Current Governance & Runtime Posture:** Production hooks (`.agents/hooks.json`) remain **disabled** (`"enabled": false`). All existing router baselines (`Router v4`, `Frozen Router v5`, `DRR B0–B2-B`), canonical scorers, decision logs (`v59`/`v61`), and quarantined evaluation datasets remain **frozen and unmodified**.

---

## Core Objectives & Qualification Gates

Every production candidate must satisfy all four non-relaxable gates before independent release ([`PROJECT_DECISIONS_AND_GUARDRAILS.md`](PROJECT_DECISIONS_AND_GUARDRAILS.md), `AMD-D8-C`):

| Metric | Target | Enforcement Rule |
|---|---|---|
| **Required-Skill Macro Recall@8** | **$\ge 90.0\%$** | Single- & multi-skill recall against canonical labels (`acceptable_alternatives` excluded from primary metric) |
| **Negative-Control FPR** | **$\le 10.0\%$** | Strict false-positive upper bound across ordinary and hard-technical negatives |
| **Capability-Gap Injection** | **$0.0\%$ (`0` injections)** | Mandatory disqualifying invariant on unsupported external tasks |
| **Router P95 Latency** | **$< 50.0\text{ ms}$** | Measured end-to-end (`perf_counter_ns`, nearest-rank $\lceil p \cdot N \rceil - 1$), fail-open on timeout/error |

---

## Architecture Overview (5-Layer Vertical Slice)

An executable offline prototype implementing all five target layers using pure stdlib is available in [`commandment_master/sprint_03/prototype/`](commandment_master/sprint_03/prototype/):

```text
[User Prompt / Hook JSON]
        │
        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L5: Platform Integration (l5_platform.py)                               │
│  Antigravity PreInvocation (injectSteps) / PreToolUse fail-open adapter │
│  + explicitly labeled MockAntigravityHost (live IDE host isolated)      │
└───────────────────────────────────▲─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┴─────────────────────────────────────┐
│ L4: Execution & Orchestration (l4_orchestration.py)                     │
│  Catalog SHA-256 binding, on-read SKILL.md integrity verify, bounded    │
│  timeout fail-open guard, session isolation, within-session dedup       │
└───────────────────────────────────▲─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┴─────────────────────────────────────┐
│ L3: Skill Intelligence (l3_intelligence.py)                             │
│  SyntheticDRRB2AAdapter (reusing untouched drr_gate + score_aware_fusion)│
│  & read-only CanonicalDRRB2APassThrough for pinned 95/97 canonical runs │
└───────────────────────────────────▲─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┴─────────────────────────────────────┐
│ L2: Skill Knowledge (l2_knowledge.py)                                   │
│  Untouched Okapi BM25 engine (k1=1.2, b=0.75, round4) over isolated     │
│  meta / full / name channels keyed to the verified catalog snapshot     │
└───────────────────────────────────▲─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┴─────────────────────────────────────┐
│ L1: Skill Infrastructure (l1_infrastructure.py)                         │
│  Managed SKILL.md discovery outside .agents/.gemini, symlink/traversal  │
│  rejection, frontmatter parse, duplicate-ID check, immutable snapshot   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Verified Baselines, Research Benchmarks & Runtime Latency

### Historical Track B Regression (`N = 370` Authorized Dev Benchmark)
Recorded under frozen Track B governance (`TRACK-B-AUTH-HIST-REG-2026-12-09`; diagnostic historical dev baseline, **not** independent confirmation):

| Config | Description | Macro Recall@8 | CMSR@8 | Negative FPR (`152`) | CapGap (`42`) | Internal P95 (`ms`) |
|---|---|---:|---:|---:|---:|---:|
| **`B0` / Router v4** | Orig gate + orig meta + RRF | `96.1039%` | `90.5660%` | `0.6579%` (`1`) | `0.0000%` (`0`) | `7.7268` |
| **`B1`** | Orig gate + v5 meta + RRF | `96.3203%` | `92.4528%` | `0.6579%` (`1`) | `0.0000%` (`0`) | `6.2882` |
| **`B2-A`** *(Preferred Historical Candidate)* | **Orig gate + orig meta + Score-aware fusion** | **`96.6450%`** | **`94.3396%`** | **`0.6579%` (`1`)** | **`0.0000%` (`0`)** | **`3.1305`** |
| **`B2-B`** | Orig gate + v5 meta + Score-aware fusion | `96.3203%` | `92.4528%` | `0.6579%` (`1`) | `0.0000%` (`0`) | `9.6791` |

### Sprint 03 End-to-End Prototype & Windows Hook Runtime Latency (`Windows 11`, `Python 3.14.2`)
Individual observations preserved in [`sprint_03_latency_observations.json`](commandment_master/sprint_03/sprint_03_latency_observations.json) (`0` non-zero exits; LLM inference excluded):

| Invocation Path | Warm Sample (`N`) | P50 (`ms`) | P95 (`ms`) | Target (`< 50 ms`) |
|---|---:|---:|---:|---|
| In-process L1–L5 (`prototype_in_process_warm_l3_to_l5`) | 500 | `1.8485` | **`3.4972`** | Pass |
| Persistent TCP loopback daemon (`persistent_loopback_tcp_daemon_client`) | 500 | `3.2355` | **`25.4908`** | Pass |
| Direct Python `-B` startup (`direct_python_default_startup`) | 100 | `36.9395` | `51.1026` | Marginal |
| Per-turn `python -B -S` hook (`direct_python_dash_S_hook`) | 100 | `49.6151` | `150.7402` | Exceeds |
| Per-turn `cmd /c python -B -S` (`cmd_c_python_dash_S_hook`) | 100 | `68.2726` | `235.5160` | Exceeds |
| Per-turn `cmd /c node` (`cmd_c_node_hook`) | 100 | `83.6219` | `242.6950` | Exceeds |

---

## Quick Start (Safe Offline Verification)

Run all standalone synthetic prototype and hardened evaluation launcher checks with **zero writes to `.agents/`, `~/.gemini/`, or datasets** (pure Python stdlib, `-B` skips `.pyc` generation):

```powershell
# 1. Execute the 5-layer vertical prototype CLI demo (temporary synthetic skills)
python -B commandment_master/sprint_03/prototype/cli_demo.py

# 2. Run 5-layer prototype integration tests (7/7 passing)
python -B -m unittest discover -s commandment_master/sprint_03/prototype -p "test_prototype_vertical.py" -v

# 3. Run hardened governed evaluation launcher v2 adversarial tests (6/6 passing)
python -B -m unittest discover -s commandment_master/sprint_03 -p "test_governed_eval_launcher_v2.py" -v

# 4. Run preserved Sprint 02 preflight & sandbox isolation suites (11/11 + 2/2 passing)
python -B -m unittest discover -s commandment_master/sprint_02 -p "test_governed_eval_launcher.py" -v
python -B -m unittest discover -s commandment_master/sprint_02 -p "test_p2_live_isolation.py" -v
```

---

## Repository Map & Governance Documents

| Path | Role |
|---|---|
| [`CHANGELOG.md`](CHANGELOG.md) | Complete chronological engineering & governance history (`Router v4` through `Sprint 03`) |
| [`PROJECT_DECISIONS_AND_GUARDRAILS.md`](PROJECT_DECISIONS_AND_GUARDRAILS.md) | Permanent charter thresholds, fail-open rules, & anti-leakage guardrails |
| [`commandment_master/`](commandment_master/) | Master architecture, `P0`–`P9` roadmap, decision index, blocker register, & Sprint `01`–`03` work packages |
| [`commandment_master/sprint_01/PRODUCT_AND_ARCHITECTURE_CONTRACT.md`](commandment_master/sprint_01/PRODUCT_AND_ARCHITECTURE_CONTRACT.md) | Consolidated `P1` product and L1–L5 interface specification |
| [`commandment_master/sprint_03/prototype/`](commandment_master/sprint_03/prototype/) | Executable five-layer vertical slice (`L1`–`L5`) & `MockAntigravityHost` |
| [`commandment_master/sprint_03/governed_eval_launcher_v2.py`](commandment_master/sprint_03/governed_eval_launcher_v2.py) | Hardened evaluation preflight (`S02-A01`–`S02-A06`: external HMAC root, SQLite `BEGIN EXCLUSIVE` anchor ledger, bound evaluator registry) |
| [`commandment_master/sprint_03/TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md`](commandment_master/sprint_03/TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md) | Actionable operator checklist & governance sign-off gates for `TRACK_B_DEV_V1` |
| [`commandment_phase2/track_b_drr/`](commandment_phase2/track_b_drr/) | Frozen Track B DRR implementation (`drr_router.py`, `drr_gate.py`, `drr_fusion.py`) & `fresh_dev_v1_rev2/` dataset readiness |
| [`commandment_phase2/router_v5/`](commandment_phase2/router_v5/) | Frozen Track A Router v5 candidate (`E6_tau_9_0_full_12_0`) & canonical `score_router_v5.py` |
| [`commandment_phase2/architecture_investigation/`](commandment_phase2/architecture_investigation/) | Immutable `Router v4` reference baseline |
| [`route6_math_engine/`](route6_math_engine/) | Standalone Route 6.1 Milestone 1 mathematical engine (`53/53` verified) |

---

## Remaining Human-Gated Blockers

1. **Isolated Host Provisioning (`P2` Live LLM Verification):** Installed Antigravity Desktop `44.9.1` resolves `os.homedir()/.gemini` directly without desktop CLI isolation flags, and `agy` CLI / `google-antigravity` SDK are not installed. Requires dedicated OS sandbox user, `agy` CLI, or isolated SDK environment before live planner tests ([`HOST_FEASIBILITY_AND_LATENCY_REPORT.md`](commandment_master/sprint_03/HOST_FEASIBILITY_AND_LATENCY_REPORT.md)).
2. **`TRACK_B_DEV_V1` Authoring & External Trust Custody (`P5` -> `P6`):** Dataset templates remain empty (`0` prompts) pending operator sign-offs and out-of-repo HMAC custody recorded in [`TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md`](commandment_master/sprint_03/TRACK_B_DEV_V1_HUMAN_DECISION_SHEET.md).
3. **Quarantine & Frozen Baseline Protection:** Suites `v1`–`v4` (`phase1_7_confirmation/*`) and `Dev-Extension v1` remain permanently restricted; production hooks remain disabled until `P8` integrated validation passes (`AUTH-11`).
