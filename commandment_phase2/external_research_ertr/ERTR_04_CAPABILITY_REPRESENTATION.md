# ERTR-04 — CAPABILITY REPRESENTATION

**Scope:** Structured skill representations, action–object–tool relationships, full-body procedural signals, discriminative metadata, anti-triggers, confusable skills (`gsd-*`), and avoiding Track A `E-1` enrichment failures.

---

## 1. Empirical Evidence: Why Shallow Summaries Fail, Yet Blind Prose Enrichment Poisoned `E-1`

- `[VERIFIED FACT]` **External Confirmation That Body Content Matters:**
  - `SkillRouter` (`arXiv:2603.22455v5`): Ablating full `SKILL.md` down to metadata-only costs **`37–44 pp`** in skill retrieval performance.
  - `SkillFlow` (`arXiv:2504.06188v3`, `retriever/splitter.py`, `section_searcher.py`): Splits YAML frontmatter, instructional headings, and fenced code examples, lifting downstream task pass rate (`9.2% -> 16.4%`) over unsplit lexical retrieval.
  - `Tool-DE` (`arXiv:2510.22670v1`, `tool_de/ToolRank.py`, `config.py`): Improves both BM25 and neural tool retrieval by structuring tool profiles into concise discriminative facets:
    1. `function_description` ($\le 20$ words, crisp action+object verb phrase)
    2. `when_to_use` (explicit positive trigger scenarios)
    3. `limitations` (explicit negative scope boundaries / non-applicable tasks)
    4. `tags` (high-precision technical entities/APIs)
- `[VERIFIED FACT]` **Why Track A `E-1` Failed Despite Using Real `SKILL.md` Signals (`ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md §5.A`):**
  1. **Unstructured Lexical Dumping:** `E-1` appended raw prose unigrams directly onto `meta` cards, nearly **tripling mean metadata length (`avgdl 17.8737 -> 50.8316`)**.
  2. **`avgdl` Coupling Bug (`DEV2-017`, `PH2-003`):** Untouched long cards like `modern-web-guidance` (`dl: 121 -> 128`) suddenly became **2.52x shorter relative to `avgdl`**, boosting their raw BM25 score (`5.74 -> 9.23`) on identical pre-existing tokens with **zero new tokens matched**!
  3. **Toxic Generic Documentation Vocabulary (`12/14` FPs):** Including narrative words from examples/prerequisites (`python`, `nodejs`, `host`, `paths`, `os`, `start`, `explicit`, `css`, `tailwind`) inside the same unweighted field caused routine coding queries to trip the `9.0 / 6.0` gate.
  4. **Within-Family Interference (`DEV-DIAG-022`):** Adding overlapping `SKILL.md` boilerplate across sibling `gsd-*` files (`gsd-forensics`, `gsd-fast`, `gsd-stats`, `gsd-insert-phase`) inflated runner-up GSD neighbors in `B1`/`B2-B`, pushing required `gsd-plan-phase` out of Top-8!

---

## 2. Structural Remedies (`ADAPT` from `Tool-DE`, `SkillFlow`, `Skill-Usage`)

### 2.1 Strictly Separated Capability Schema (`4` Orthogonal Fields Under `BM25F`)
Instead of modifying `v4` metadata or concatenating prose into one field:

| Field (`f`) | Source Content | Proposed `w_f` | Length Norm `b_f` | Role |
|---|---|---:|---:|---|
| `name` | Canonical ID, hyphen-split & exact phrase | `1.20` | `0.50` | Exact command/skill anchoring |
| `core_action` | Concise `<=20w` action–object–tool card (`v4` `core_meta`) | `1.00` | `0.55` | High-precision core capability trigger (frozen clean baseline) |
| `when_triggers` | Disambiguated positive use-cases & distinct API/format nouns | `0.55` | `0.25` | Closes vocabulary gaps without dominating `name`/`core_action` |
| `body_section` | Filtered `SKILL.md` workflow headings (prose code boilerplate stripped) | `0.35` | `0.15` | Recovers deep procedural phrasing with heavy length damping (`b=0.15`) |

- `[MATHEMATICAL DEDUCTION]` Keeping `b_body <= 0.25` and separate `avgdl_f` per field prevents boilerplate expansion in `body_section` from ever distorting `core_action` length normalization (`TestBM25FReference.test_unrelated_field_avgdl_isolation`). Meanwhile, pre-saturation BM25F (`tf_tilde`) stops a generic token repeated across `core_action`, `when_triggers`, and `body_section` from accumulating `3x` score.

### 2.2 Negative Scope Boundaries (`Tool-DE` `limitations` -> Anti-Trigger Penalty)
- `[VERIFIED FACT]` `Tool-DE` encodes explicit `limitations` text (e.g., *"Use `gsheets` for Google Sheets, NOT local `.xlsx` openpyxl editing"*).
- `[UNTESTED PROPOSAL]` In offline profile compilation, skills within confusable clusters (`gsd-*`, `xlsx` vs `gsheets`, `memory-leak-debugging` vs embedded C, `deploy` vs `bluegreen`) can carry structured **contrastive `anti_terms`** (terms that negatively distinguish siblings: e.g., `gsd-plan-phase` vs `gsd-execute-phase`, `gsd-milestone-summary`). Subtracting a bounded negative penalty $-\alpha_{\text{neg}} \sum_{t \in Q \cap \text{anti}(D)} \text{idf}(t)$ (clamped $\ge 0$) separates confusable skills without touching external provider hard blocks!

### 2.3 Corpus Deduplication & Hygiene Finding
- `[VERIFIED FACT]` Inspection of `drr_gate.py` (`L6`) and Track A files confirmed **`97` profiles (`profiles.json`) mapping to `95` distinct canonical IDs** (`contextguard` and `retrieving-developer-knowledge` appear twice from dual plugin installs). Additionally, `gsd-*` forms **68 of 95 skills** (`71.6%` of catalog!) with shared boilerplate vocabulary (`phase`, `roadmap`, `plan`, `milestone`, `verify`).
- `[MATHEMATICAL DEDUCTION]` Any future offline capability extraction (`B4`) MUST:
  1. Canonicalize to **1 record per unique `skill_id`** (eliminating DF bias from duplicate plugin entries).
  2. Strip boilerplate headers (`"when to use"`, `"prerequisites"`, `"run python"`, generic runtime names `python`/`node`/`bash` unless skill IS language-specific runtime tooling) using **within-catalog TF-IDF / mutual-information filtering** (`Skill-Usage` `query_agnostic_refinement.py` concept executed **purely offline**, deterministic output checked into version-pinned JSON).
  3. Keep frozen raw `Q0` gate (`ImmutableGateEngine`) untouched until `B4` statistical gate calibration passes SGR safety checks (`ERTR-03`).
