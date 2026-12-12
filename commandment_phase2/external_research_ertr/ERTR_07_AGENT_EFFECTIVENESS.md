# ERTR-07 — REAL-WORLD AGENT EFFECTIVENESS

**Scope:** Execution-level task completion, context token efficiency, skill utilization (`ReadFile`/invocation telemetry), skill quality, and a proposed **4-arm matched evaluation protocol** comparing `No skills`, `Native Antigravity`, `The Commandment`, and `Expert-selected skills`, with an honest technical feasibility assessment of experimental controls.

---

## 1. External Execution-Level Evidence Synthesis

Router benchmarks measure offline *retrieval* (`Recall@K`, `NDCG@K`), which is necessary but **not sufficient** to guarantee end-to-end coding agent task completion:

1. **`SkillsBench v4` (`arXiv:2602.12670v4`, `01_pareto_vector.py`):**
   - `[VERIFIED FACT]` Curated expert skills lift mean agent pass rate from **`33.9%` -> `50.5%` (`+16.6 pp`)** across verified tasks/harnesses.
   - `[VERIFIED FACT]` **Optimal Module Count & Quality:** Providing **`2–3` focused skills** maximizes pass rate; injecting **`4+` skills** degrades performance due to attention dilution and token overhead.
2. **`Skill-Usage` (`arXiv:2604.04323v1`, `check_skill_usage.py`, `calculate_results.py`):**
   - `[VERIFIED FACT]` Instrumenting actual `ReadFile` tool invocations inside agent execution traces proves that **retrieval noise actively suppresses skill usage**:
     - `force_loaded` (expert skill directly in context): **`55.4%`** pass rate.
     - `curated` (relevant metadata exposed): **`51.2%`** pass rate (`49%` genuine skill read rate).
     - `curated_w_distractors` (relevant + distractor metadata exposed): **`43.5%`** pass rate (`31%` skill read rate).
   - `[MATHEMATICAL DEDUCTION]` Simply putting `Top-8` into system context when only `1` skill is needed (`Required Precision@8 = 0.1688` in `B2-A` -> 7 distractors!) creates an unnecessary context-pollution hazard unless paired with tight activation gating (`ERTR-03`) and parsimonious adaptive `K <= 3..4` shortlist trimming (`ERTR-05`).
3. **`SkillFlow` (`arXiv:2504.06188v3`, `analysis/results/t3,t5..t20`, `benchmark/agents/gemini_injection_agent.py`):**
   - `[VERIFIED FACT]` On challenging skill benchmarks, closed-loop 2-pass retrieval + selection lifted pass rate **`9.2% -> 16.4%` (`+78.3%` relative)** vs zero net improvement on uncalibrated retrieval (still trailing the `84.1%` oracle upper bound, and showing **`70.1%` usage with `+0` gain** on mismatched Terminal-Bench tasks).
4. **`skillsbench/docs/harnesses/skill-invocation-surfaces.md`:**
   - `[VERIFIED FACT]` Documents concrete heterogeneity across harnesses (`claude-code` `Skill()`, `opencode` `skill()`, `openhands` `invoke_skill()`, `codex-cli` prompt surfaces, `gemini-cli` `.gemini/skills`). Progressive discovery behavior depends heavily on host tool schemas and UI system prompts.

---

## 2. Proposed 4-Arm Matched Execution Evaluation (`[UNTESTED PROPOSAL]`)

To test whether deterministic pre-routing via **The Commandment** improves real coding outcomes over native discovery without hurting unrelated tasks:

### 2.1 Experimental Design Matrix (Paired Within-Task Block Design)

Hold model family/version, temperature (`0.0` or fixed seed where supported), max turn budget, Docker sandbox image, workspace repo snapshot, and deterministic verifier suite **100% identical** across all 4 arms:

| Arm | Condition Name | Context / Skill Injection Mechanism | Purpose / Role |
|---|---|---|---|
| **Arm A** | `No Skills` | `<skills>` catalog stripped (`0` skills exposed; hooks disabled). | Zero-skill task baseline; measures raw LLM competency & token floor. |
| **Arm B** | `Native Antigravity` | Default host `<skills>` frontmatter metadata list exposed (progressive disclosure; model decides when to call `read_file(SKILL.md)`), **Commandment hooks disabled**. | Baseline native host discovery (`ReadFile` invocation miss vs overload rate). |
| **Arm C** | `The Commandment` | Deterministic pre-turn Commandment router scores prompt (`< 5 ms`); **only if gate opens**, injects `Top-K` (`K <= 3..4` or `B2-A/B5` shortlist) metadata or `SKILL.md` pointers into turn context; **if gate closes**, injects zero skills (mirrors Arm A cleanly!). | Evaluates deterministic routing recall, distractor reduction, and safety vs Arm B. |
| **Arm D** | `Expert-Selected` | Human-curated ground-truth required `SKILL.md` module(s) pre-injected directly (oracle `1–3` skills for positive tasks; `0` skills for negative controls). | Empirical upper ceiling (`SkillsBench` / `Skill-Usage` `force_loaded` benchmark). |

### 2.2 Stratified Task Panel (`N_exec = 60` Reproducible Docker/Harbor Verifier Tasks)
1. **`Single-Skill Execution` (`20` tasks):** Ground-truth verifier requires 1 non-trivial Commandment skill (e.g., `pdf`, `xlsx`, `gsd-plan-phase`, `ast-grep`, `webapp-testing`).
2. **`Multi-Skill Execution` (`15` tasks):** Requires `2–3` distinct skills working cleanly together.
3. **`Hard Negative / Non-Skill Coding Tasks` (`15` tasks):** Real debugging/refactoring tasks near skill vocabulary (e.g., generic Python AST refactor, C firmware memory issue) where injecting irrelevant skills harms token budget or misleads the agent.
4. **`Capability Gap Tasks` (`10` tasks):** Tasks touching external unsupported platforms (`AWS SAM`, `Terraform Cloud`), where correct behavior is abstaining from irrelevant local skills.

### 2.3 Primary & Secondary Execution Metrics
- **Primary:** Verifier Binary **Task Pass Rate (%)** (`paired McNemar's test` across Arm C vs Arm B & Arm A) and **Negative/CapGap Unnecessary Token Tax** (tokens wasted by spurious skill loads on the 25 non-skill tasks).
- **Secondary:**
  1. **Skill Utilization Rate:** Parsed via `transcript.jsonl` / Harbor trajectory inspection (`read_file(.../SKILL.md)` counts, adapted from `Skill-Usage/scripts/check_skill_usage.py`).
  2. **Total Input/Output Tokens & Wall-Clock Turn Latency** (measuring whether Commandment saves failed discovery turns vs upfront prompt overhead).
  3. **Precision-to-Outcome Correlation:** Regressing task pass rate against distractor ratio in injected shortlist (`2-3` vs `4+` threshold check).

---

## 3. Technical Control Feasibility Assessment (Critical & Honest!)

| Experimental Control Requirement | Feasibility Verdict | Technical Explanation & Honest Constraint |
|---|---|---|
| **Arm A (`No Skills`), Arm C (`The Commandment`), Arm D (`Expert Oracle`) in Containerized Harbor / Headless Runner** | **FEASIBLE (Automated)** | Standard containerized Harbor harness (`SkillsBench` / `Skill-Usage`) easily swaps `.gemini/skills/` directories cleanly (`0` skills, pre-routed `Top-K`, or oracle `1–3`), logs every `read_file` call, and executes deterministic pytest/bash verifiers reproducibly. |
| **Arm B (`Native Antigravity` Automated Matched Control)** | **PARTIALLY FEASIBLE / PROPRIETARY UI GAP** | **`[VERIFIED FACT]`** Unlike open-source CLI harnesses (`claude-code`, `opencode`, `codex-cli`, `gemini-cli`), **Google Antigravity IDE's built-in host agent loop, exact internal `<skills>` budget truncation heuristics, and desktop UI orchestration are closed/interactive**. Harbor contains no headless `antigravity-ide` CLI driver (`harnesses/skill-invocation-surfaces.md`). |
| **Practical Mitigation Options for Arm B** | **2 Controlled Modes (State Explicitly!)** | **Option B1 (Fully Automated Approximate Surrogate):** Run `gemini-cli` (open harness using `.gemini/skills` frontmatter discovery) inside Harbor Docker; **explicitly report surrogate validity gap** (same Gemini model + `.gemini/skills`, NOT proprietary Antigravity IDE system orchestrator). **Option B2 (Bounded Interactive Host Trial, `N=20..24` paired tasks):** Execute matched workspace copies inside real Antigravity desktop with Commandment hook `enabled: false` (Arm B) vs `enabled: true` (Arm C — strictly in a post-approval gated test branch!), extracting exact `transcript.jsonl` tool calls & verifier pass/fail. **Never claim Option B1 equals native Antigravity IDE identically without disclosing the proxy gap.** |
| **Pre-Hook Timing & Determinism Audit** | **FEASIBLE** | `.agents/hooks.json` confirms Commandment hook architecture targets `PreInvocation` (`spike_hook.py` style JSON stdin/stdout); isolated router timing (`< 5 ms`) adds `< 0.2%` to multi-second LLM turns. |
